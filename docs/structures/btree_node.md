# B+-Tree Node (MSB+ Page)

The ReFS tables — the system tables and every directory's own tree — are B+-trees whose pages carry the signature
`"MSB+"`. The boot sector, superblock, checkpoint and log have their own formats.

Each node occupies one metadata page:

- 16 KiB (4 consecutive clusters) on 4 KiB-cluster volumes;
- 64 KiB (1 cluster) on 64 KiB-cluster volumes.

An MSB+ page is built from four regions in order: the page header, a node header, the key-value data area, and a
sorted key index.

## B+-tree row header (16 bytes)

Each row in the data area begins with this header, except a row with flag `0x40` (the short-header form, below the
table). The header points to where the key and value live within the row; both are measured from the start of the
row.

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0x00 | 4 | Row size (u32) | Total byte size of the row, pad8(value offset + value length), used as the stride to the next row; the value region is always last (0x70 is a common size, not a flag) |
| 0x04 | 2 | Key offset (u16) | Byte offset from row start to key data |
| 0x06 | 2 | Key length (u16) | — |
| 0x08 | 2 | Flags (u16) | Bit `0x40`: the row has the short-header form (below). Bit `0x4`: the row was removed from the key index, by a delete or by an update that replaced it (not necessarily a deleted file). The row stays in the data area, or past its high-water when it was the last one; every unlisted row in the data areas of the test corpus carries the bit, and no listed row does. Bits `0x1` and `0x2` occur on listed rows |
| 0x0A | 2 | Value offset (u16) | Byte offset from row start to value data |
| 0x0C | 4 | Value length (u32) | In the common form (flag `0x40` clear). Every value on the test corpus is below 64 KiB, so its upper half reads 0 |

**Two row forms, chosen by row flag `0x40`.** The common form starts with the 16-byte header above. The
**short-header form**, used by the leaf rows of a file's extent map (its index rows use the common form), has no key
offset, key length or value length: its key is the 12 bytes at `+0x0C`, its value is the row itself, and the u16 at
`+0x0A` gives its length. The 24-byte extent entry is such a row ([Extent descriptors](extent_descriptors.md)).

Rows are written sequentially in insertion order (not necessarily sorted); the sorted key index below restores
order for lookups.

## The root descriptor — a second structure on the same page

A **root** page carries two structures, and confusing them is the most frequent mistake in this
area: an earlier correction refuted a prior-work claim by measuring the wrong one, and had to be retracted.

`_SmsIndexRoot` sits at a fixed **`page + 0x50`** and describes the *table*. The node header below
describes *one page* of it. They overlap in offsets and disagree in meaning:

| Offset | `_SmsIndexRoot` descriptor (page+0x50, root pages only) | the node header at `thoff` |
|--------|--------------------------------------------------------|-----------------------------|
| +0x00 | offset from here to the node header — this is what locates `thoff` | — |
| +0x04 | descriptor size, `0x28` — **a `u16`, not a `u32`** | The low half is `0x0028`, the descriptor's size; the upper half (+0x06) is a separate field: the table schema's value, stamped when the root is made (`0xE010` on the allocator roots, 1 on the directory, security, volume-information and reparse tables, 0 on the others). Reading the whole `u32` as the size is wrong whenever +0x06 is not 0 |
| +0x0C | **the table's schema id** (`0xe0c0` Container Table, `0xe030` Object Table, `0x130` directory …) | node level: 0 = leaf |
| +0x14 | a u16 the driver requires to equal the volume's checksum type (2 on most volumes; 4 on a SHA-256 volume -- on root pages and in embedded records), then at +0x16 a u16, the table's integrity-stream checksum type (0 when the table has none) | rows on **this page** |
| +0x18 | **the count of pages below the root**: 0 for a one-page tree, the leaves on a two-level tree, the leaves and the inner pages on a deeper one | the base of the node's keys when `+0x0D` carries bit 0x8 (each key-index entry's upper u16 is then its row's key minus this value). Without the bit it is normally 0; the exception known: an allocator leaf on a volume of an older format can carry a value without the bit, whose meaning is not read. It is non-zero on pages of the allocator and Block Refcount trees, leaves and inner pages, and on some extent maps held inside a file's record |
| +0x20 | **row count for the whole table** | end of the row-pointer array |

The two row counts are the clearest illustration: on a multi-level table the descriptor's `+0x20` counts
every row in the table while the node header's `+0x14` counts only the current page — measured at **387
versus 10** on one object tree, and **245,759 versus 2** on a large container table. A reader that takes
the node figure for the table total under-reports by whatever the tree's fan-out happens to be.

Read the descriptor when you want to know what a table *is* — its schema, its size — and the node header
when you are walking one page.

**Root descriptor** (`_SmsIndexRoot`, 40 bytes at page + 0x50; format 3.4 and later):

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0x00 | 4 | Offset to the node header | `thoff` = page + 0x50 + this value: the node header follows the table's root data |
| 0x04 | 2 | Descriptor size | 0x28 (40 bytes) |
| 0x06 | 2 | Schema value | the table schema's value, stamped when the root is made (0xE010 on the allocator roots); a Windows 10 driver refuses a root whose value differs from its schema's |
| 0x08 | 4 | Flags | 1; the driver maps bits 0x2, 0x4 and 0x8 into the table's state (none set on any root page measured). Bit 0x2 turns the table's checksum enforcement off (set together with the integrity type below) |
| 0x0C | 4 | Schema id | the table's schema (0xe0c0 Container Table, 0xe030 Object Table, 0x130 directory, …) |
| 0x10 | 4 | Schema id (copy) | the same value as 0x0C |
| 0x14 | 2 | Checksum type | must equal the volume's checksum type: 2 (CRC64) on most volumes, 4 (SHA-256) on a SHA-256 volume |
| 0x16 | 2 | Integrity checksum type | the table's integrity-stream checksum type, 0 when the table has none (a type, not a flag; the driver requires a value below 0xFF). On a CRC64 volume it follows the cluster size: 1 (CRC32-C) with 4 KiB clusters, 2 (CRC64) otherwise |
| 0x18 | 8 | Pages below the root | every page of the tree below the root: 0 for a one-page tree, the leaves on two levels, the leaves and the inner pages on three |
| 0x20 | 8 | Row count | the rows of the whole table, incremented at each insert. On a volume formatted at 3.4 it can read one higher than the rows: the Windows 10 driver's row delete restores the count when it was below 2 |

## Page layout

### 1. Page header (80 bytes)

The common metadata page header shared with SUPB and CHKP.

See [Page Header](page_header.md).

Key MSB+-specific header fields:

- **LCN slots 0--3** (offsets 0x20--0x38): the clusters of this page, as the reference that reached it addresses
  them (virtual LCNs for a page read through the Container Table).
  - On 4 KiB-cluster volumes all four slots are used, with consecutive values (`[self, self+1, self+2, self+3]`).
  - On 64 KiB-cluster volumes (where a page is 1 cluster) only slot 0 is used; slots 1-3 are 0.
- **Table OID** (16-byte identifier at 0x40--0x4F): the high half at 0x40 (`TableIdHigh`) is **always 0** in
  practice, because table OIDs are small integers; the numeric table OID (e.g. 0x02 = Object ID Table, 0x0B =
  Container Table) is `TableIdLow` at **0x48** — the field the driver reads and compares. It is retained on
  orphaned/CoW-discarded pages, enabling identification.

### 2. Node header

A per-page node header (`_SmsIndexHeader`) follows the page header on every node, root and non-root alike. It
describes that page's own row set:

- Data-area boundaries: the row-data high-water cursor (+0x04) and the node's free bytes (+0x08: the gap between
  +0x04 and +0x10 plus the bytes that the removed rows still in the data area give back -- a row's stored size, or, for
  a row without the common header, its size rounded up to 8). A page whose +0x08 is larger than the gap holds removed
  rows' bytes -- what `deleted` and the slack scan recover
- Row-pointer (key index) array boundaries
- The node's level at +0x0C (**0 on a leaf**, its height above the leaves on an inner node; a new root is one level
  above the old root) and node flags at +0x0D (below)
- The **per-node** row/key count at +0x14 — the number of rows on this page (children for an inner node, leaf rows
  for a leaf). This is *not* the whole-table total.

The header (40 bytes) is reached at `page + 0x50 + u32@(page + 0x50)`, and the fields a reader needs are:

| Offset | Size | Field | Notes |
|--------|------|-------|-------|
| +0x08 | 4 | Free bytes | The gap between +0x04 and +0x10 plus the removed rows' bytes (above) |
| +0x0C | 1 | Node level | 0 on a leaf; on an inner node, its height above the leaves |
| +0x0D | 1 | Node flags | Bit 0x1 marks an index page (its rows point at child pages); 0x2 marks a tree's root node; 0x4 is set when the node is made if the table's schema carries the flag 0x2 (the allocators, Block Refcount, the stream tables and a few others); 0x8 says that the key-index entries hold each row's key as its distance from +0x18 |
| +0x10 | 4 | Key-index array **start** | Offset, relative to the header, of the row-pointer array |
| +0x14 | 4 | Row count | Rows on **this page** |
| +0x18 | 8 | Key base | With bit 0x8 at +0x0D, the base of the node's keys (the table above) |
| +0x20 | 4 | Key-index array **end** | One past the last entry |

Each key-index entry is **4 bytes**: a `u16` offset to the row (relative to the header) followed by a
`u16`.

The upper u16 holds `0xFFFF`, or, on a node whose header carries bit 0x8, the row key's distance from the node's
base (`+0x18`). An inner node's last entry -- the row that points to the rightmost child -- holds `0xFFFF`, except on
a table's root node: the driver writes `0` there when it creates a new root -- seen on volumes at 3.10 or later,
upgraded ones included; tables whose schema carries the flag 0x2 rewrite it as `0xFFFF` later, and roots kept from an
older format keep `0xFFFF`; an embedded root can also hold `0xFFFF` on a volume formatted at 3.14 for a reason not
read. So the value says where the node is and how it was made, not which version wrote it, and a reader must not use
`0` as a test for "rightmost child of an index page" or to date the page.

> **Invariant — `(u32@+0x20 − u32@+0x10) / 4 == u32@+0x14`.** The array length and the row count must
> agree. Measured across the corpus: **no violation on any node page measured**, on ReFS 3.4, 3.7, 3.9, 3.10
> and 3.14, including the volumes an Insider build wrote. The driver's own check allows a longer array
> (`CheckIndexHeaderRecurse` tests `≥`), so the equality is what the volumes hold, not a driver rule. It is the
> cheapest structural check for "is this really a node page", and worth asserting before trusting any row on it.
>
> Note that a page is **not** one cluster: on a 4 KiB-cluster volume it is four, and the key-index array
> lives at the end of the *page*. Reading a single cluster leaves the array out of range and the row count
> reads as zero — a mistake that silently empties a scan rather than failing it.

On root nodes only, an **index root descriptor** (`_SmsIndexRoot`, Prade's "Index Root") precedes the node header at page+0x50, providing table-level metadata: the schema id, the count of pages below the root, and the **total row count for the whole table** (distinct from the per-node count above — on a multi-level tree they diverge cleanly). Its +0x00 is 0x28 + the schema's u32[13] (where the node header starts), its +0x0C / +0x10 the schema ids the driver checks ([Schema Table](schema_table.md)).

The same 40-byte descriptor heads every table embedded in a row: a file's record, a directory's own row, a data
stream's `$DATA` record in extent form (see [Directory Entries](directory_entries.md#embedded-record-value-key_flags--0x01)).

See the [Schema Table](schema_table.md) for how the schema id selects key comparison rules.

### 3. Data area (key-value pairs)

Contains the actual row data: each row is the 16-byte row header above followed by its key and value bytes.

### 4. Key index (sorted offsets)

An array of offsets into the data area, maintained in sorted order according to the table's key comparison rules
(defined by the [Schema Table](schema_table.md)). A binary search on this array locates a row without scanning the
entire data area.

## Inner vs leaf nodes

| Property | Inner Node | Leaf Node |
|----------|-----------|-----------|
| Contains user data | No | Yes |
| Value content | Page references to child nodes | Actual key-value data |
| Key content | Separator keys (routing) | Full keys |
| Level byte (header +0x0C) | 1 or more (the height above the leaves) | 0 |

Inner node values are [page references](page_references.md) (48 bytes with CRC64, 72 with SHA-256) that point to
child pages. The [Checkpoint](chkp.md) root pointer list holds the same structure, at the size the checkpoint
declares at +0x5C: 104 bytes while the volume is at 3.4 to 3.9.

## Tree depth

Observed depths range from 1 (a root-only leaf, for small tables) to 2+ levels (a root inner node over leaf nodes).

## Orphaned pages

When copy-on-write replaces a page, the old page becomes orphaned but retains its original Table OID (the numeric
value at header offset **0x48** = `TableIdLow`; the 0x40 high half is always 0).

This enables forensic identification of discarded pages — they belong to a known table but are no longer reachable
from the current checkpoint. Check the page's volume signature first: another volume's pages and deduplication index
content use the same page form ([Page Header](page_header.md#volume-signature-0x0c)).

## Driver functions

| Function | Purpose |
|----------|---------|
| `MsInsertRow` | Inserts a row through `CmsBPlusTable::AddToIndex`, which splits the leaf (`InsertWithBucketSplit`) when the row does not fit (Windows 11 24H2). |
| `MsDeleteRow` | Removes the row's index entry; pages are merged later, by `OptimizeTree` at checkpoint and persist time (Windows 11 24H2). |
| `MsLookupAllocation` | Maps a stream's VCN range to a container-translated LCN run, for reads and writes (Windows 11 24H2). |
| `EnumerateBPlusTable` | Iterates all entries in a B+-tree in key order. |
| `MsAllocateRowWithBuffer` | Allocates a B+-tree row with a pre-sized buffer for the value. |

## Cross-references

- [Page Header](page_header.md) — the 80-byte header shared by all metadata pages
- [Page References](page_references.md) — the format used in inner node values
- [Schema Table](schema_table.md) — defines key comparison rules per table type
- [Checkpoint (CHKP)](chkp.md) — root pointers to the top-level B+-trees

## Evidence

The B+-tree storage engine and the MSB+ page model are confirmed in the driver (the `CmsBPlusTable` / `CmsTable`
classes) and measured on the disk across the corpus (every table page walked carries the `MSB+` signature).

The row header, node header, and index-root descriptor offsets are confirmed in the decompiled driver and re-measured
on disk: the level byte and the per-node count at header +0x14 hold on every leaf/inner page measured, the
key-index array length agrees with that count on **every page measured, of every format, with no violation**, and
the index-root total-row count tracks an independent leaf-walk. The 0x40/0x48 table-OID split (always-0 high half,
numeric low half) is the same. The insert/delete/lookup/enumerate/allocate functions are PDB symbols in the driver.

The `_SmsIndexRoot` descriptor's fields (its size, the schema, the count of pages below the root and the whole-table
row count) are confirmed both in the decompiled driver and on every root page measured, as is the descriptor field
that locates the node header. The node-flags byte's bits 0x2, 0x4 and 0x8 are read in the driver and hold on every
page measured.

The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
off these pages, in the project's records: `analysis/site_values.md` in the repository.

See [how this was verified](../methodology.md) for the method.

<!-- findings: GN_ARCH_001, GN_ARCH_005, GN_BPT_RA_001, GN_IDXH_001, GN_IDXH_002, GN_IDXH_003, GN_IDXR_001,
               GN_IDXR_002, GN_IDXR_003, GN_IDXR_004, GN_IENT_001, GN_IENT_002, GN_IENT_003, GN_IENT_005,
               GN_IENT_006, GN_PAGE_007, GN_TREE_RP_003, GN_UTIL_SA_001 -->
