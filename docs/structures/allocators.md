# Allocator Tables

ReFS tracks free and allocated clusters with a three-tier allocator hierarchy.

All three tiers share schema 0xe010 and one on-disk row format (only two fields differ: the Medium tier writes 2 in
the format byte at +0x15 on v3.7 and later, and the Windows 11 24H2 driver writes the hint at +0x16 only on Medium
rows); they differ in which region of the volume they manage and how their addresses are
resolved.

## Bitmap Row — variable length

> **Row addresses are physical.** A row's `Range start` is a **physical** cluster number for the Medium tier —
> its span is exactly `[0, last mapped physical cluster)` on every volume measured, while the volume's
> *virtual* space starts at the first container id shifted up and is about twice as wide. That is a different
> question from the **Table pages addressed** column in [the three tiers](#the-three-tiers) below, which says how each
> tier's own *table pages* are reached. If you hold a virtual cluster number, translate it through the
> [Container Table](container_table.md) before looking it up in a bitmap. The Container and Small tiers' row
> ranges are subsets of the physical space; their address basis has not been established.

A row is **not** a fixed size. It is `bitmap_offset + roundup8(ceil(range_length / 8))` — the bitmap holds one bit
per cluster in the range and is exactly as long as that range needs. The common 2,072-byte row is the one
covering 16,384 clusters; rows of 152 bytes (1,024 clusters) and 32 bytes (12 and 3 clusters) also occur.

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0x00 | 8 | Range start (LCN) (u64) | First cluster of the managed range. With the length, the row's key: the key is the value's first 16 bytes, stored once |
| 0x08 | 8 | Range length (clusters) (u64) | Number of clusters in the range |
| 0x10 | 2 | Free count (u16) | Free clusters. **Saturates at 0xFFFF** — it does not wrap. A bitmap row can never reach that (its range is at most 16,384 clusters), so saturation only shows up on compact rows |
| 0x12 | 2 | Flags (u16) | **Bit 0 = "this row carries a bitmap"**. See Row Flags below |
| 0x14 | 1 | Bitmap offset (u8) | Where the bitmap starts: **0x18** when the row has one, **0x00** when it does not |
| 0x15 | 1 | Format byte (u8) | **1** for the Container and Small tiers on every version; **1** for Medium on v3.4 and **2** on v3.7+: it belongs to the Medium allocator's rows -- 1, or 2 when the region carries its flag 0x200 |
| 0x16 | 2 | Allocated-count hint (u16) | Written only with the Medium allocator's flag 0x200, where **0xFFFF means "the whole range"**: a hint, not a count -- see the warning below. On a row the Windows 10 driver wrote it is a 16-bit stamp of the checkpoint clock plus one, not a count |
| 0x18 | `ceil(len/8)` | Allocation bitmap (bits) | 1 bit per cluster; 1 = allocated |

**Invariant**: `free_count = range_length - popcount` over the bitmap's first `range_length` bits -- the free count
counts the bits of the row's length only; bits after the length can be set (a region made allocated is filled whole)
and are not clusters.

> **Do not compute capacity from the field at +0x16.** It is a hint the driver maintains alongside the bitmap and
> lets drift, written only on the Medium allocator's rows (a stamp of the checkpoint clock on a row the Windows 10
> driver wrote). The driver carries routines to rebuild it and to mark it out of sync, which suggests a cached statistic. Count
> clusters from the **bitmap** instead — that is the authority.

To count clusters without ever reading a saturating or drifting field:

- **bitmap row** → allocated = `popcount(bitmap)` over exactly `range_length` bits; free = `range_length - popcount`.
- **compact row** → the range is uniform, so it is all one or all the other.

When the Windows 11 24H2 driver writes an allocator row whose bitmap disagrees with its free count, it reports the
inconsistency and writes the row unchanged, so a region with a free count of 0 and a wholly set bitmap is a full
region. The first, second and third Insider builds (development builds; may change) also force such a region fully allocated, so on
a volume an Insider build wrote, that form can also be the repair of an inconsistent row.

### Compact Row — 24 bytes

Used where a whole range is uniformly allocated or uniformly free and a bitmap would be redundant: flags bit 0 is
clear and the bitmap offset is 0.

**Which of the two it is, is decided by the free count**, not by the hint at +0x16:

| `free_count` | Meaning |
|---|---|
| `0` | The whole range is **allocated** |
| non-zero (and equal to `min(range_length, 0xFFFF)`) | The whole range is **free** |

### Row Flags (offset +0x12)

**Bit 0 is the one that matters**: set means the row carries a bitmap, clear means it is a compact row. The driver
decides where (and whether) to read a bitmap on that bit alone, in both the v3.4 and v3.14 generations. The values
seen on disk follow from it:

| Value | Bit 0 | Meaning |
|-------|-------|---------|
| 0x01 | set | Bitmap row, partially allocated |
| 0x05 | set | Bitmap row, fully free |
| 0x09 | set | Bitmap row, fully free (alternative) |
| 0x02 | clear | Compact row |
| 0x06 | clear | Compact row (variant) |

## The volume's own accounting

Each allocator table keeps a **416-byte summary in its root page**, which ReFS maintains as it allocates and frees.
It sits at the offset named in the table's index-root descriptor (`page + 0x50 + the u16 at page + 0x54`, in practice
`page + 0x78`) and reads as a list of 64-bit values; these slots are decoded:

| Slot | Field |
|------|-------|
| 0 | A flags word: on the Medium allocator 2 from v3.7 and 1 on v3.4 (bit 0 set by the Windows 10 driver, bit 1 when the zone entries are written: the Windows 11 24H2 driver, one reading); 0 on the Container and Small tiers |
| 1 | Clusters covered |
| 2 | Clusters not allocated |
| 7-51 | The Medium allocator's zone entries (below) |

**Slot 2 is not Windows' free figure.** Windows' `fsutil fsinfo refsinfo` splits the unallocated clusters into *Free
Clusters* and *Total Reserved*, and slot 2 is their **sum**: on a ReFS 3.4 volume captured unchanged after that
command ran, slot 2 equals Windows' free plus reserved clusters exactly (the figures are kept in the project's records). The
reserved share is recorded in none of the summary's slots.

What follows from slot 1 − slot 2 is exactly Windows' **used** (total − free − reserved): the same number of clusters
by both counts. That used figure counts everything the Medium tier does not hold as unallocated — on ReFS 3.4 that
includes the ranges the other two tiers span.

Slots 7-51 of the Medium allocator's summary hold up to 20 entries {start, length, packed word} (the area is 360 bytes, an entry 18): the volume's
allocation zones as the driver stores them; the packed word holds the zone's allocation type, how it shares its range
with another zone, and a third field the driver recomputes when it reads them back.

This is the number ReFS itself works from, and it costs a single page read — no tree walk.
`forefst.py <image> structure allocators` prints it **beside** the totals recomputed from the rows, because the two can
legitimately differ and the difference is informative:

- On **ReFS 3.4** the summary spans the whole mapped volume while the Medium tier's rows span less (the tiers are
  strictly separated, below) — yet the **not-allocated counts still match exactly**.
- If **both** numbers disagree, that points at a damaged volume — for example a truncated container table, where much
  of the volume is no longer mapped at all.

The summary and the recomputed rows agree on ~95 % of the tier readings in our tests, and every difference
falls into one of those two explained cases.

## The three tiers

| Tier | Root index | Table ID | Table pages addressed | Role |
|------|-----------|----------|------------|------|
| Medium | 1 | 0x21 | Virtual | General metadata + file data |
| Container | 2 | 0x20 | Virtual | Container Table pages |
| Small | 12 | 0x22 | **Real (physical)** | Bootstrap structures |

The "Table pages addressed" column says how each tier's own table pages are reached, not what its rows' range
starts are ([above](#bitmap-row--variable-length)).

Most ReFS addresses are virtual and must be translated VLCN → PLCN through the [Container Table](container_table.md).
The Small Allocator (root 12) is one of the three bootstrap exceptions that use real physical LCNs directly; roots 7
and 8 (the Container Table itself) are the other two real-LCN roots.

## Three-tier interaction

The way the tiers divide up the volume changed between versions, while the row format did not.

### v3.4 — strict separation

Each tier manages separate containers with zero overlap (CID n here is the n-th container-sized slice of the volume's
physical clusters, from physical cluster n × CPC: the rows' range starts are physical, not Container-Table ids):

- CID 0: Medium only
- CID 1: Small only
- CID 2: Container only
- CID 3+: Medium

### v3.7 and later — overlapping management

The Medium tier's rows cover the whole volume (its physical clusters). The Container and Small tiers track their pages
within specific containers:

- where a specialised tier owns a container, Medium marks that container "fully allocated" with a compact row;
- the specialised tier's bitmap tracks the individual page groups inside it (4 clusters to a page on 4 KiB-cluster
  volumes).

On every v3.7-and-later volume measured, the Medium tier's span contains the Container tier's entire span.

### What that means when you add the tiers up

The two arrangements need opposite handling, and getting it wrong doubles or halves the answer:

- **v3.4** — the tiers *partition* the space. Medium and Container do not overlap at all, and clusters Medium does not
  cover are covered by another tier. To total the volume, take the **union**.
- **v3.7 and later** — Medium *contains* the others: its span covers the entire Container tier's span. **Never sum the
  tiers here** — Medium alone is the authority, and adding the specialised tiers counts the same clusters twice.

## What the allocator does not cover

The allocator covers the whole volume: the summary in its root page counts N clusters, the volume's own length from
the boot sector (total sectors × bytes per sector ÷ cluster size), on every corpus volume measured. What
lies past the volume is the image's, not the volume's: the volume's length is its partition rounded down to a whole
number of 64 MiB, so on most corpus images 47 to 48 MiB of the partition follow the volume (38 MiB on the two Windows
system images), and an image can hold more after the partition (64 KiB or 1 MiB on the lab images measured; another partition on
the two Windows system images). `summary` reports those bytes on its `Image tail` line, as not part of the volume.

They are not free space of the volume, and must not be reported as any.

## Finding a tier: by table, not by root number

The checkpoint's root list has the Medium allocator at index 1, Container at 2 and Small at 12 — but the index is a
convention, not an identity. On a damaged volume in the corpus, **root 12 carries the Container Table (0x0B) rather
than the Small allocator**, and two other root slots are empty.

Matching the root page's own table id is necessary but still not sufficient: on those same volumes the Medium root
page does claim 0x21, yet its subtree leads into pages belonging to other tables entirely.

The safe rule is to check **each page** as you walk, and accept a row only from a page that claims the tier's own
table id. On an undamaged volume this rejects nothing; on a damaged one it reports a gap instead of giving a wrong
number.

## Driver behaviour

The on-disk row format is unchanged across versions despite a driver refactoring. The v3.4 driver split allocator
logic across the `CmsAllocatorBase` and `CmsGlobalAllocator` classes; v3.14 merged these into a single
`CmsAllocator` class; one static reading counts 9 allocation zones in the v3.4 driver and 13 in v3.14's -- another
count than the zone entries the summary stores (at most 20): what the 9 and 13 count is not read.

Relevant driver routine: `Allocate` (the general allocation routine that finds free page groups in the bitmap).
`MsAllocateObjectId` is not an allocator routine: it draws a new OID from the Object Table's counter
(`CmsObjectTable::GenerateIdentifier`; [Object Table](object_table.md)).

The row layout above is read straight from the driver's own codec, in both generations:

- v3.14 `CmsAllocator::BPlusRowToRegionEx` decodes a row (and expands the 0xFFFF hint to the full range length);
- `CmsAllocator::PersistRegion` writes one back;
- the v3.4 `CmsGlobalAllocator::CopyBPlusRowToFv` copies one — it copies exactly `range_length / 8` bitmap bytes,
  which is where the variable row length comes from.

`CmsAllocator::LoadAllocatorSummary` is what reads the 416-byte root-page summary; the presence of
`RebuildAllocatorSummary` and `MarkAllocatorSummaryOutOfSync` beside it is why the summary is cross-checked rather
than trusted blindly.

## Cross-references

- [Checkpoint (CHKP)](chkp.md) — roots 1 (Medium), 2 (Container), 12 (Small) in the root-pointer list
- [Container Table](container_table.md) — the Container Allocator manages this table's pages; the Medium and
  Container tiers' own table pages are reached through its VLCN→PLCN translation
- [Container Index](container_index.md) — the rows a compacted or compressed container needs
- [Schema Table](schema_table.md) — all three tiers use schema 0xe010

## Reading it with the tools

```sh
python3 forefst.py <image> structure allocators      # per-tier totals + volume capacity
python3 forefst.py <image> structure allocators -v   # + the individual allocation ranges
python3 forefst.py <image> summary                   # the capacity line, from the persisted summary
```

## Evidence

The three-tier hierarchy, the bitmap/compact row layouts, and the `free_count` invariant are decoded from the disk
across the corpus and corroborated in the driver (`CmsAllocator` / the v3.4 `CmsAllocatorBase` +
`CmsGlobalAllocator` split). The Small Allocator's real-LCN bootstrap exception (roots 7, 8, 12) is confirmed on the
disk and in the driver. The 9 and 13 allocation zones are one static reading of the drivers.

The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
off these pages, in the project's records: `analysis/site_values.md` in the repository.

See [how this was verified](../methodology.md) for the method.

<!-- findings: CT_ALLC_001, CT_ALLC_004, CT_ALLC_RA_001, FS_ALLOC_RA_001, FS_ALLOC_RA_002, FS_CHKP_010,
               GN_ALLC_SA_001, GN_ARCH_RA_001 -->
