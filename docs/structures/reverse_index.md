# Reverse Index (Type 0x20)

Type 0x20 is the **reverse index**: per-object rows keyed by a file ordinal (object reference / child index)
that let the driver, given a file reference, recover one of two things:

- the object's **name** (Format A);
- where its record is (Format B): the record itself, for a type-0x40 backing, or the directory a move carried it
  to.

It is called reverse because it leads from a reference back to a name or a record. It is not one volume-wide index — the rows live in each index object's own B+-tree, created when
a file's record is created, split out into a backing or moved.

A Format B row names a directory: in a type-2 row the table's own OID, which is the file's **HomeOID** (its creation
directory, the upper half of its [FileRef](../concepts/file_ids.md)); in a type-1 row the directory that now holds the
record. A Format A row holds only the name. A cross-directory move inserts a Format B row rather than re-homing the
identity.

## Key format — 24 bytes

All user-OID type 0x20 keys are 24 bytes:

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0x00 | 4 | Type marker (u32) | 0x80000020 (type 0x20 with instance flag) |
| 0x04 | 4 | Reserved (u32) | Always 0 |
| 0x08 | 8 | Child index (u64) | Monotonically-increasing per-directory ordinal |
| 0x10 | 8 | Reserved (u64) | Always 0 |

The child index is NOT the child's OID — it is a sequential number assigned within the directory, from the directory's
ordinal counter (the Object Table row's payload from format 3.11; `$SI+0x58` of the directory's own row below it).
The counter only increases: an ordinal is never reused, so a deleted file leaves a gap.

## Value Format A — Filename Entry (type_flag = 0)

Variable length. Maps a child index to a UTF-16LE filename.

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0x00 | 4 | Type flag (u32) | 0x00000000 |
| 0x04 | 4 | Padding (u32) | Always 0 |
| 0x08 | 2 | Name offset (u16) | Always 0x000C (12) |
| 0x0A | 2 | Name byte length (u16) | The name's UTF-16LE length in bytes, without a terminator |
| 0x0C | var | Filename | UTF-16LE, not NUL-terminated |

A name row's value is 12 bytes and the name, rounded up to 8 bytes: 16 bytes for a name of one or two characters, 528 for 255 characters (values of 16 to at least 104 bytes have been seen). The writer
copies the name only: **the 0 to 6 bytes after the name are not cleared and are not part of it**. They often hold
leftover bytes (a few characters of an unknown string; on the journaled volumes measured, none matched an earlier
name of the file); read the name by its length at `+0x0A`.

## Value Format B — Linked Entry (24 bytes)

Fixed 24 bytes, in two kinds told apart by the type flag:

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0x00 | 4 | Type flag (u32) | 2: a backing's self-reference; 1: a moved record's forward pointer |
| 0x04 | 4 | Padding (u32) | Always 0 |
| 0x08 | 8 | File ordinal / child index (u64) | Type 2: the same value as key[0x08:0x10]. Type 1: the record's ordinal in the directory that now holds it |
| 0x10 | 8 | Directory OID (u64) | Type 2: the table's own OID. Type 1: the directory that now holds the record |

- **Type 2, a backing's self-reference.** Every file record stored as a type-0x40 backing has one, keyed by its
  ordinal and pointing at itself (`RefsLinkFileToSelf`).
- **Type 1, a forward pointer.** On a volume without hard-link support, a cross-directory move carries the whole
  record into the destination directory. The file keeps its reference (home directory : ordinal), and its home
  directory keeps a type-1 row under that ordinal, naming the directory and the ordinal where the record now is. From a
  moved file's reference, this row tells where to find it.

The type is not a format version: the Windows 10 1803 driver writes only type 1, and the Windows 11 24H2 driver
writes either, by the caller.

## Coverage

One type 0x20 row per **file record**, in the directory whose table holds it, keyed by its ordinal:

- an **embedded** record (in its name row) has a Format A row with its name;
- a **backing** (type 0x40) has a type-2 Format B row;
- a record **moved** out of its home directory (no hard-link support) leaves a type-1 Format B row in the home
  directory.

Subdirectories have none, and a multi-name file's extra names have none of their own. (No file has its own
Object-Table OID: an embedded record carries its table descriptor's flags (1) and schema id at val+0x08 (read together as one u64), while a
split record's name row carries its HomeOID there — a real *directory* OID, not an OID of its own.)

A home directory whose files were moved out keeps their type-1 rows after their names have gone, so it can hold
more type 0x20 rows than names (on two test volumes: 15 of 34 and 32 of 149 directories); elsewhere each row has a
record beside it, except 65 rows on two damaged or rebuilt test volumes.

Case-sensitive files that differ only in case get distinct file ordinals and distinct type 0x20 child indices, so they coexist as separate B+-tree entries.

## System OIDs

OIDs 0x7 and 0x8, the [Upcase Table](upcase_table.md), hold no type-0x20 rows: their 4-byte keys are row numbers, and
the row with key 0x20 is one of the table's data rows (341 bytes of the case map on a 4 KiB-cluster volume).

OID 0x520 (FS Metadata directory) uses the standard 24-byte key format for its named children ("Volume Direct IO
File", "Security Descriptor Stream", "Reparse Index"; on 3.4 and 3.7 volumes and those upgraded from them).

## Cross-references

- [Directory Entries](directory_entries.md) — the type 0x30 filename rows this index resolves back from a file ordinal
- [File references](../concepts/file_ids.md) — the FileRef identity this index resolves, and why its HomeOID is the creation directory
- [Object Table](object_table.md) — the directory OID of a Format B row (the HomeOID in a type-2 row, the directory now holding the record in a type-1 row) resolves via the Object Table

## Evidence

The type 0x20 semantics — the per-object reverse-index role, the Format A / Format B split, and the type (1 or 2) each caller passes — are read in the decompiled driver, in the creation/move routines `RefsCreateFileId2` / `RefsLinkFileToSelf` (`RefsFindFileId`); `RefsQueueTriageForDeadFileId` is only the read-time triage path, not the creator. The 24-byte key layout, the two value formats and the coverage rule are decoded from the disk across the corpus. The page's other field-level statements are registered findings, each with its own evidence tier and witness in the claim register.

See [how this was verified](../methodology.md) to trace these to the exact images and measurements in `analysis/`.

<!-- findings: FN_DTBL_003, MD_CS_RA_002, MD_DISK_RA_009 -->
