# Block Refcount Table

The Block Refcount Table (root #6, table ID 0x05, schema 0xe0b0) counts, per data cluster, the references beyond
the first:

- block clones and deduplication add them;
- a hard link or a snapshot adds none.

The schema and root #6 exist from v3.4. Rows have been found only on v3.14 volumes, and not on every one: some v3.14
volumes hold an empty table, and what writes a volume's first rows is not established.

The v3.4 driver can write the table too (its block-clone path raises the counts), so an empty table on an older
volume is an observation, not a rule.

## Key — 16 bytes

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0x00 | 8 | Start VLCN (u64) | First cluster of the tracked range, a virtual cluster number |
| 0x08 | 8 | Cluster count (u64) | Range length in clusters: a long row covers **0x400 = 1,024** (one array entry per cluster); a compact row 0x400 or a multiple of it (merged neighbours, or what a cut leaves) |

## Value — 2,080 bytes (0x820, normal)

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0x00 | 8 | Start VLCN (u64) | The key: the key is the value itself (its first 16 bytes), not a redundant copy |
| 0x08 | 8 | Cluster count (u64) | The key's second half (0x400 on a long row) |
| 0x10 | 4 | Not decoded (u32) | Its first byte is **1** on every row, as the driver requires; the other three bytes are not written by the Windows 11 24H2 driver (it builds the value on its stack), and the Windows 10 driver writes zeros |
| 0x14 | 4 | Form (u32) | **1** = the long form; **0** = the compact form (both below) |
| 0x18 | 4 | **TotalRefCount (u32)** | The sum of the per-cluster counts; upper 16 bits 0 on every row measured |
| 0x1C | 2,048 | Per-cluster refcount array (u16[1024]) | Spans **0x1C..0x81B**; one entry per cluster ([bit fields](#per-cluster-refcount-entry-bit-fields-u16-one-entry-per-cluster)) |
| 0x81C | 4 | Not written | Not a field: the Windows 11 24H2 driver builds the value on its stack and never writes these bytes (they hold stack contents); the Windows 10 driver writes zeros |

One array entry covers one cluster of the volume's cluster size (4 KiB or 64 KiB): populated tables were measured on
both.

The 4 bytes at `+0x81C` are not a field: the Windows 11 24H2 driver builds the value on its stack and never writes
them, so they hold stack contents -- zero on most long rows, other values (with a high half of `0xFFFF`) on some; the
Windows 10 driver writes zeros there. They are not data. Insider builds (development builds; may change): as
Windows 11 24H2.

**TotalRefCount.** The header's `TotalRefCount@0x18` equals the sum of the counts (`entry & 0x1FFF`) across the whole
array on every long row of the corpus; bit 13 is clear on every entry measured.

**Two value forms.** The table above is the **long** form: a 28-byte header (0x00..0x1B, including
`TotalRefCount@0x18`), the **u16[1024] array @ 0x1C..0x81B** and 4 bytes @ 0x81C that are not a field, 2,080 bytes when
`BlockCount` is `0x400`.

A **32-byte compact** form also exists: the same 28-byte header followed by 4 bytes, with no per-cluster array
(28 + 4 = 32).

- The driver reads it as one count for the whole range: when bit 0 of the u32 at `+0x14` is clear, it applies the u16
  at `+0x1C` to every cluster of the range (one reading of the driver).
- The u32 at `+0x14` is 0 on every compact row measured and 1 on every long one.
- The compact rows whose header was read carry a well-formed header (the key at `+0x00`/`+0x08`, the value's first
  bytes); every compact row measured carries a count of 1 or 2 at `+0x1C`, its `TotalRefCount` is 0, and the u16 at
  `+0x1E` usually equals the count (not decoded). So the form
  is a second encoding, not damage.

Do not confuse this table with the [allocator bitmap row](allocators.md), which is a *different* structure with a
different value length.

## Per-cluster refcount entry bit fields (u16; one entry per cluster)

| Bits | Mask | Field | Notes |
|------|------|-------|-------|
| 12:0 | 0x1FFF | Reference count | The references to this cluster beyond the first (`CmsRefcountCacheEntry::Update` reads `entry & 0x1FFF`) |
| 13 | 0x2000 | — | not read |
| 14 | 0x4000 | Weak reference broken | the weak reference of bit 15 broken by a later write or checksum rewrite (`BreakWeakReferences`, redo opcode 0x28; one reading) |
| 15 | 0x8000 | Weak reference | an LCN weak reference the deduplication path sets on clusters the stream itself maps (`CreateRangeWeakReferences`; one reading) |

### Interpreting an entry

- **Shared**: a count of 1 or more — the driver's sharing test (`IsRangeSharedOrCompacted`). On the populated sample
  volume measured, block-clone pairs read 1 and triples 2 (almost every cluster measured).
- **Not counted**: a hard link adds nothing (the hard-linked file reads 0 on every one of its clusters), and a cluster
  shared with a snapshot reads 0 — neither shows in this table.
  - `IncrementRefcount`'s five callers are the block clone, the deduplication redirect, two flagged-extent paths and
    the stream-run updates.
  - Neither `RefsLinkFileToSelf` nor the snapshot path calls it.
- **Weak reference, count 0**: bit 15 set, count 0 — a cluster the deduplication path marked on a stream that maps it.
- **Example**: entry value 0x81F9 = count 505 with bit 15 set — one 4 KiB cluster with 505 references beyond the first.

Bits 15 and 14 appear only on dedup-enabled volumes (their checkpoint carries the dedup flag 0x010), and never
together. Their
names above come from one reading of the driver.

There the flagged entries were `0x4000` (a broken weak reference, count 0), `0x8000` (a weak reference, count 0) and
`0x8000 | count`.

## Population by version

| Version | State | Notes |
|---------|-------|-------|
| v3.4–v3.10 | No rows found | Root #6 exists; the v3.4 driver's block-clone path can write rows, so the empty table is an observation |
| v3.14 (no dedup) | Populated on some volumes, empty on others | Block clones raise the counts; hard links and snapshots add none |
| v3.14 (dedup) | Populated with flag bits | The deduplication path uses bits 14 and 15 |

## Implementation notes

- The Win11 driver uses a cache-based model (`LookupCacheEntry` / `PersistCacheEntry` /
  `PopulateCacheEntry`), replacing the Win10 driver's direct B+-tree manipulation (`InsertEntry` / `DeleteEntry` /
  `UpdateEntry`).
- The counts change through `AdjustRefcount`, which takes a direction:
  - on Windows 11 24H2 `IncrementRefcount` calls it to raise a count, and there is no `DecrementRefcount`; the delete
    queue (`ProcessDeleteQueueEntry`) updates the cached entries, and the undo path calls `AdjustRefcount` with the
    opposite direction;
  - the Win10 v3.4 driver (Windows 10 1803) also carries a `DecrementRefcount`. Windows 11 24H2 and an Insider build have
    `AdjustRefcount` and no `DecrementRefcount`.
- The root page's index-root descriptor carries schema 0xe0b0, like every table root.
- Root #6 has no failover pair — it is the sole copy.

## Cross-references

- [Checkpoint (CHKP)](chkp.md) — carries this table's root pointer, at index #6 in the root-pointer list
- [Schema Table](schema_table.md) — schema 0xe0b0
- [Container Table](container_table.md) — the Start VLCN values are virtual: translate them through it before reading
  the disk
- [Copy-on-Write](../concepts/copy_on_write.md) — sharing between versions, which this table does not count

## Evidence

Identity (root #6 / table ID 0x05 / schema 0xe0b0 / virtual addressing / no failover pair) is confirmed in the
driver: the `CmsBlockRefcount` class implements the table, and root #6 carries table ID 0x05 on valid MSB+ pages.

The long-form key/value layout and the `TotalRefCount@0x18 == Σ(entry & 0x1FFF)` invariant are decoded from the disk
over the populated v3.14 volumes. The compact form's meaning and the meanings of bits 13-15 come from the driver.

The driver's `CmsBlockRefcount::PopulateCacheEntry` (Windows 11 24H2) reads the range, the total at `+0x18` and the array
at `+0x1C`. It also requires the value's `+0x10` byte to be 1 and takes bit 0 of the u32 at `+0x14` as the long /
compact switch; on the corpus the byte is 1 on every row, and the u32 at `+0x14` is 1 or 0 with the form. The
other three bytes at `+0x10` are not written by the Windows 11 24H2 driver (the value is built on the stack); the
Windows 10 driver writes zeros.

The count's meaning (references beyond the first; none for a hard link or a snapshot) is measured on one populated
volume and read in the driver (Windows 11 24H2, the `0x1FFF` mask read twice); the bits 14 / 15 meanings are
one reading.

The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
off these pages, in the project's records: `analysis/site_values.md` in the repository.

See [how this was verified](../methodology.md) for the method.

<!-- findings: CT_BKRC_001, CT_BKRC_RA_001, CT_BKRC_RA_002, CT_BKRC_RA_003, GN_DEDUP_SA_001 -->
