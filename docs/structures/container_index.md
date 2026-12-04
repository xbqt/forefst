# Container Index

The Container Index (root #10, table ID 0x0E, schema 0xe100) holds, per container, what its
[Container Table](container_table.md) row does not: a compacted container's allocation bitmap and a compressed
container's compression headers.

From the driver (no volume measured holds a row): the key is the value's first 16 bytes: the container id, an index
and a type. On the Windows 11 24H2 driver, type 3 is the container's initial allocation bitmap and type 5 its current
one, both written when a compaction creates a base container; type 7 holds the compression headers, and type 8 is
removed with them. The Windows 10 (1803) driver writes types 3 and 5 too, and keeps a compressed container's unit
sizes as type 4 instead of 7. A volume holds rows only after a container was compacted or compressed.

Its changes are logged by records of its own: inserting a container's compression headers is redo opcode 0x1A
(`InsertContainerCompressionHeaders`), deleting them 0x19, and a compaction is re-run by 0x18; the generic row
records are not used for it.

## Identity and observed state

| Property | Value |
|----------|-------|
| Root number | #10 (in the CHKP root-pointer list; it has no Object-Table OID) |
| Table ID | 0x0E |
| Schema | 0xe100 |
| Addressing | Virtual (VLCN → PLCN via the Container Table) |
| Failover pair | None |
| Data rows | Only after a container was compacted or compressed (a valid MSB+ root page with no leaf row otherwise) |
| Version presence | Every format, v3.4 to v3.14 |

## Row layout (from the driver)

No volume measured holds a row, so every layout below is read in the driver (Windows 11 24H2 for format 3.14,
Windows 10 1803 for format 3.4), not measured on a disk. Each row's value begins with its key, which is stored once.

**Key** (16 bytes; format 3.4 and later):

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0x00 | 8 | Container id | the container the row describes |
| 0x08 | 4 | Index | 0 on the bitmap rows (types 3 and 5) |
| 0x0C | 4 | Type | what the row holds: 3 or 5, an allocation bitmap; 7 (format 3.14) or 4 (format 3.4), compression headers; 8 (format 3.14), removed together with the compression headers, its writer not found |

The driver's comparison of container keys orders rows by type, then container id, then index (that this table uses
that comparison is inferred).

### Types 3 and 5: the allocation bitmap

Type 3 is the container's initial allocation bitmap and type 5 its current one. A compaction that creates a base
container inserts both, with the same bitmap; refs.sys then finds a compacted container's clusters through the type-3
bitmap (see [Purpose](#purpose)).

**Types 3 and 5** (format 3.14):

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0x00 | 16 | Key | type 3 or 5, index 0 |
| 0x10 | 1 | (not decoded) | written as 1 |
| 0x11 | 3 | (not written) | the writer leaves these bytes (whether the row buffer starts zeroed was not read) |
| 0x14 | 4 | (not decoded) | written as 0 |
| 0x18 | 8 | First virtual LCN | the container's first virtual cluster, as the driver derives it from the container id |
| 0x20 | 8 | Bit count | the clusters per container: one bit each |
| 0x28 | 1 | Bitmap offset | 0x30 |
| 0x29 | 7 | (not written) | the writer leaves these bytes |
| 0x30 | var | Bitmap | one bit per cluster of the container; the value is 0x30 + bit count / 8 bytes |

The same layout; the rows in **bold** differ from format 3.14 (read in the Windows 10 driver). The other rows are as
on 3.14, not read separately in the Windows 10 driver.

**Types 3 and 5** (format 3.4):

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0x00 | 16 | Key | type 3 or 5, index 0 (the Windows 10 driver inserts type 5 first, then type 3) |
| **0x10** | **1** | **(not decoded)** | **the volume container's first byte** |
| 0x11 | 3 | (not written) | the writer leaves these bytes |
| 0x14 | 4 | (not decoded) | written as 0 |
| 0x18 | 8 | First virtual LCN | the container's first virtual cluster |
| **0x20** | **8** | **Bit count** | **taken from the container's entry at +0x18 (one reading of the Windows 10 driver)** |
| 0x28 | 1 | Bitmap offset | 0x30 |
| 0x29 | 7 | (not written) | the writer leaves these bytes |
| 0x30 | var | Bitmap | one bit per cluster of the container |

### Type 7 (format 3.14) and type 4 (format 3.4): the compression headers

A compressed container is read through these headers. The two formats store different structures under different
types, so each has its own table.

**Type 7** (format 3.14):

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0x00 | 16 | Key | type 7 |
| 0x10 | 8 | Uncompressed start | the start of the uncompressed span |
| 0x18 | 8 | Uncompressed length | the length of the uncompressed span |
| 0x20 | 8 | Compressed start | the start of the compressed span |
| 0x28 | 8 | Compressed length | the length of the compressed span |
| 0x30 | 4 | Flags | 0x2: a checksum of each compressed unit follows the unit offsets; 0x1: a short last unit is stored raw |
| 0x34 | 4 | Unit count | the number of compression units |
| 0x38 | 4 | Entries offset | 0x40 |
| 0x3C | 2 | Checksum type | the type of the per-unit checksums |
| 0x40 | var | Unit offsets and checksums | one u32 per unit, its end offset in the compressed span; then, with flag 0x2, one checksum per unit over its compressed bytes, which the driver verifies on read. The value is 0x40 + the unit count x (4 + the checksum's size) |

**Type 4** (format 3.4):

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0x00 | 16 | Key | type 4 |
| 0x18 | 8 | Start | the row's start, in clusters |
| 0x20 | 8 | Length | the row's length, in clusters |
| 0x28 | 4 | Compressed offset | where the compressed data starts |
| 0x2C | 4 | Compressed size | the size of the compressed data |
| 0x30 | var | Unit sizes | one u16 per unit, its compressed size (0xFFFF: stored raw), at most 0x400 units; no checksum. The driver sizes the value at 0x36 + 2 x the unit count |

The root page survives a version upgrade in place (its root LCN is unchanged across the v3.4 → v3.14 upgrade
measured).

## Purpose

A Container Table row locates a container. The Container Index holds what some containers need beyond it:

- for a compacted container (row flag 0x0008) refs.sys finds its clusters through the Container Index's type-3
  bitmap: a cluster's place is the count of the bits set before it;
- a compressed container (flag 0x0002) is read through its type-7 headers;
- a container that needs a row the index does not have is flagged 0x0080 | 0x0800, and refs.sys refuses a container
  with 0x0800.

A populated Container Index is therefore evidence of compaction or compression, which no corpus volume shows.

## Cross-references

- [Container Table](container_table.md) — the VLCN→PLCN map; its row flags say when a container needs this index
- [Allocators](allocators.md) — the three-tier allocator subsystem
- [Checkpoint (CHKP)](chkp.md) — root #10 of the root-pointer list
- [Schema Table](schema_table.md) — schema 0xe100

## Evidence

Identity (root #10 / table ID 0x0E / schema 0xe100 / virtual addressing / no failover pair) and the
empty-on-disk result are measured on the disk across the corpus and corroborated in the driver:
`CmsVolumeContainer::InitializeIndex` (with the salvage-path twin `CsalvVolumeContainer::InitializeIndex`)
builds the index; the table name also appears as a binary string literal.

The 0-row state was re-confirmed by reading CHKP root #10 directly on v3.4 and v3.14 images. The key, the row types
and the compacted-container lookup are a static reading of refs.sys (scopes above).

See [how this was verified](../methodology.md) for the method.

<!-- findings: CT_CNTX_001, FS_CHKP_019, GN_CROT_SA_001 -->
