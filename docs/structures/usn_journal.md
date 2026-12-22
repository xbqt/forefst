# USN Journal

The USN (Update Sequence Number) Journal records changes to files and directories on the volume, for as long as
the volume has a journal.

ReFS uses the `USN_RECORD_V3` format with 128-bit file IDs (NTFS uses the older `USN_RECORD_V2`
form with a 64-bit file reference).

A freshly formatted data volume has **no journal**: one must be created, for example with
`fsutil usn createjournal`.

**On-disk ReFS journal records are version 3.** ReFS's 128-bit file IDs require the `USN_RECORD_V3` layout;
`fsutil usn queryjournal` on ReFS reports `Maximum record version supported : 3`.

Version 2 (NTFS's 64-bit form) and version 4 (`USN_RECORD_V4`, the NTFS-only range-tracking / extent record —
`fsutil usn enablerangetracking` refuses a ReFS volume with *"A local NTFS volume is required for this
operation"*) do **not** occur on a ReFS journal.

The parser implements only the **V3 field layout**. A V2 or V4 record (a non-ReFS journal, or crafted or damaged
input) is stepped over as a record and **not decoded** — V3 offsets would fabricate its fields — and the tool
states how many such records it refused. Only bytes laid out as a record of that version count: for V2, the name
inside the record at an even offset past its header; for V4, extents of 16 bytes inside the record; for both, a USN
equal to the record's offset in the journal. Bytes that only hold a 2 or a 4 where the version would be are
unparseable bytes, reported with the others (a journal created again can hold old bytes in the ring space it has
not written yet).

## USN_RECORD_V3 layout

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0x00 | 4 | Record length (u32) | Total record size = `pad8(0x4C + UTF-16 name byte length)`: at least 80 (0x50), every record 8-byte aligned; records of at least 408 B have been seen (see below) |
| 0x04 | 2 | Major version (u16) | 3 on every ReFS record (the 128-bit File ID requires the V3 layout) |
| 0x06 | 2 | Minor version (u16) | Always 0 |
| 0x08 | 16 | FileReferenceNumber (u128) | The file's FileRef in the long form: see the 128-bit structure below |
| 0x18 | 16 | ParentFileReferenceNumber (u128) | Same format: the parent directory **when the record was written** (see below) |
| 0x28 | 8 | USN (u64) | The record's own USN = its **virtual byte offset** in the journal (see below) |
| 0x30 | 8 | Timestamp (FILETIME) | 100 ns ticks since 1601-01-01 |
| 0x38 | 4 | Reason (u32) | See Reason codes below |
| 0x3C | 4 | Source info (u32) | The USN source flags (`USN_SOURCE_*`) a process set on its handle with `FSCTL_MARK_HANDLE`, as the driver's code reads; in our tests writes through marked handles also left **0** (see below) |
| 0x40 | 4 | Security ID (u32) | **0** in every ReFS record: refs.sys writes 0 there (`RefsPostUsnChange`) |
| 0x44 | 4 | File attributes (u32) | The file's WIN32_FILE_ATTRIBUTE flags when the record was written |
| 0x48 | 2 | File name length (u16) | In bytes |
| 0x4A | 2 | File name offset (u16) | Offset from record start |
| 0x4C | var | File name (UTF-16LE) | — |

**Record length.** The size is dominated by the name, and there is no ceiling below the 592 B that a 255-character
name gives. On the Insider boot volume measured (two captures of it) records of at least **408 B** are present and more than a
thousand records exceed 312 B in each capture. The long ones are legitimate WinSxS component names, so do not
treat a record above 312 B as malformed.

**ParentFileReferenceNumber.** Unlike the FileReferenceNumber at 0x08 — the file's fixed identity, its FileRef — it tracks where the name lives, so it
**changes when the file is moved** to another directory. Its ordinal (lower 8 bytes) is always **0**: a directory
is addressed as `OID:0`, so the parent reference reduces to the parent directory's own OID. It can be **absent**:
a record can carry an empty name AND parent OID `0x0` (seen as the second record of a deletion whose reference
to the file outlived the deleting handle: the table below), so a reader must handle a record with neither.

**USN.** Monotonic **within one numbering of the journal**, and it can far exceed the `$J` stream size because the
journal is an in-place ring (below). It is **not globally unique on the volume**: the numbering can restart at USN 0,
with or without a new journal id ([below](#why-the-numbering-restarts-or-the-id-changes)), so USNs are reused. After
a restart a file's `$SI+0x40` LastUsn may point at **another object's** record: a few files do, and a few dozen more
resolve to no record at all.

**Source info.** In the driver's code, refs.sys copies the flags from the handle into the record (`RefsMarkHandle` ->
`RefsCommonWrite` -> `RefsWriteUsnJournalChanges`, read on Windows 11 24H2 and the first Insider build), and, as
Windows 11 24H2's code reads, a record keeps only the flags all its changes had. This reading is not confirmed on
disk: in our tests, writes through handles marked with `FSCTL_MARK_HANDLE` still left 0, and no journal we read
carries a non-zero value. So a 0 shows neither that no process marked its handle nor that the field is unused.

## 128-bit File ID structure

| Component | Size | Meaning |
|-----------|------|---------|
| First 8 bytes (`+0x08`) | u64 | Per-directory entry **ordinal** — monotonically allocated, **never reused after deletion** (a deleted ordinal stays a permanent gap) |
| Second 8 bytes (`+0x10`) | u64 | For a file, the **creation (home) directory's** Object Table OID — the directory the file was born in, frozen for the life of the object. For a directory, its own OID (with ordinal 0) |

Read them in that order **on disk**: record 0 of a lab volume's journal runs
`58 00 00 00 | 03 00 | 00 00 | 00*8 | 0c 07 …`, i.e. `+0x08` is the ordinal `0` and `+0x10` is the OID `0x70c`;
the parent pair at `+0x18`/`+0x20` is likewise ordinal `0` then parent OID `0x705`.

"Upper/lower half of a u128" describes the numeric value, not the byte order, and reading the first 8 bytes as
the OID gets both fields wrong.

This 128-bit value, which Windows calls a file ID, is exactly the FileRef `HomeOID:FileOrdinal` described in [File references](../concepts/file_ids.md).
The upper 8 bytes name the creation directory and the lower 8 bytes the object's ordinal there:

- on a volume with hard-link support, that directory's [B+-tree](btree_node.md) holds the file's record — in its
  name row, or in a type-0x40 backing once a move or a hard link split the record out of it;
- on a volume without hard-link support, a moved file's record moves whole to the new directory, and the creation
  directory keeps a forwarding row (type 0x20) to it.

The FileRef is **stable in two senses**. It is *temporally* stable — the ordinal is never re-used within
its directory, so a deleted file's FileRef is never reassigned to a later file. It is also *spatially*
stable — **renaming or moving a file does not change its FileRef.** The upper half is the *creation*
directory, not the current parent, so when a file is moved the FileReferenceNumber (0x08) stays fixed while the
ParentFileReferenceNumber (0x18) changes to the new directory. Across every real cross-directory move measured on the corpus's v3.14
volumes, the FileRef was unchanged. A USN record therefore points to the same file across the whole
journal, through any number of renames and moves.

## Reason codes

Reason codes are bitmask flags. A single record can combine multiple flags (e.g.
`0x80000100` = FILE_CREATE + CLOSE).

| Code (hex) | Name | Description |
|------------|------|-------------|
| 0x00000001 | DATA_OVERWRITE | Default data stream content overwritten |
| 0x00000002 | DATA_EXTEND | Default data stream extended |
| 0x00000004 | DATA_TRUNCATION | Default data stream truncated |
| 0x00000010 | NAMED_DATA_OVERWRITE | Named data stream (ADS) overwritten |
| 0x00000020 | NAMED_DATA_EXTEND | Named data stream extended |
| 0x00000040 | NAMED_DATA_TRUNCATION | Named data stream truncated |
| 0x00000100 | FILE_CREATE | File or directory creation |
| 0x00000200 | FILE_DELETE | File or directory deleted |
| 0x00000400 | EA_CHANGE | Extended attributes changed |
| 0x00000800 | SECURITY_CHANGE | Security descriptor (ACL) changed |
| 0x00001000 | RENAME_OLD_NAME | Source name in rename operation |
| 0x00002000 | RENAME_NEW_NAME | Target name in rename operation |
| 0x00004000 | INDEXABLE_CHANGE | Content indexing attribute changed |
| 0x00008000 | BASIC_INFO_CHANGE | Timestamps or file attributes changed |
| 0x00010000 | HARD_LINK_CHANGE | Hard link count changed |
| 0x00020000 | COMPRESSION_CHANGE | Compression state changed |
| 0x00040000 | ENCRYPTION_CHANGE | EFS encryption state changed |
| 0x00080000 | OBJECT_ID_CHANGE | Object ID changed |
| 0x00100000 | REPARSE_POINT_CHANGE | Reparse point set or removed |
| 0x00200000 | STREAM_CHANGE | Named data stream added or removed |
| 0x00400000 | TRANSACTED_CHANGE | Change within a TxF transaction |
| 0x00800000 | INTEGRITY_CHANGE | Data integrity attribute changed |
| 0x80000000 | CLOSE | Handle closed (OR-ed with the final reason) |

### How a record's reasons add up

A record's reason is not one operation's. refs.sys keeps one pending record per open file and adds each operation's
reasons to it, and every record it writes carries all the reasons since the file was opened: a file created, written and
closed in one open leaves FILE_CREATE, then DATA_EXTEND + FILE_CREATE, then DATA_EXTEND + FILE_CREATE + CLOSE. The record
with CLOSE therefore sums up the whole open. A record is written when an operation completes (at once for a write that
adds a data reason), so one open can leave several records, and an operation whose reasons the pending record already
holds leaves none.

After a close the reasons start again: the next record of the file carries only the reasons of what happened after the
close (a reason it shares with the record before comes from a new operation of the same kind). Within an open only a
rename drops a reason: its new-name record no longer carries RENAME_OLD_NAME. So a file's newest record
without CLOSE means no close of the file reached the journal: in our tests, a file held open while the volume was
captured.

### Which operation leaves which reasons

What common operations leave in the journal, in order (measured in our tests; each
record also carries the reasons before it in the same open, as above):

| Operation | Records, in order |
|-----------|-------------------|
| A file or a directory created, nothing written | FILE_CREATE; FILE_CREATE + CLOSE |
| A file created and written in one open | FILE_CREATE; DATA_EXTEND + FILE_CREATE; DATA_EXTEND + FILE_CREATE + CLOSE |
| Data written into an empty file, or appended | DATA_EXTEND; DATA_EXTEND + CLOSE |
| Bytes overwritten inside the file | DATA_OVERWRITE; DATA_OVERWRITE + CLOSE |
| The file shortened | DATA_TRUNCATION; DATA_TRUNCATION + CLOSE |
| An existing file rewritten by an open that creates or overwrites it | DATA_TRUNCATION; DATA_EXTEND + DATA_TRUNCATION; DATA_EXTEND + DATA_TRUNCATION + CLOSE |
| A write through a memory mapping | DATA_OVERWRITE; DATA_OVERWRITE + CLOSE, with no write call; a second such pair can follow later, after the operation |
| A named stream created, then written | STREAM_CHANGE; STREAM_CHANGE + CLOSE; then NAMED_DATA_EXTEND; NAMED_DATA_EXTEND + CLOSE (a named stream's writes post the NAMED_DATA_* reasons) |
| A named stream shortened | NAMED_DATA_TRUNCATION; NAMED_DATA_TRUNCATION + CLOSE |
| An extended attribute set | EA_CHANGE; EA_CHANGE + CLOSE |
| The security descriptor changed | SECURITY_CHANGE; SECURITY_CHANGE + CLOSE |
| The not-content-indexed attribute set or cleared | INDEXABLE_CHANGE + BASIC_INFO_CHANGE; the same + CLOSE |
| Integrity turned on or off | INTEGRITY_CHANGE; INTEGRITY_CHANGE + CLOSE |
| EFS encryption | ENCRYPTION_CHANGE; ENCRYPTION_CHANGE + CLOSE, with no data reason although the file's bytes change; a temporary `EFS0.LOG` is created and deleted in System Volume Information |
| A symbolic link created | FILE_CREATE; FILE_CREATE + REPARSE_POINT_CHANGE; the same + CLOSE |
| A junction created | FILE_CREATE; FILE_CREATE + CLOSE; then, in its own open, REPARSE_POINT_CHANGE; REPARSE_POINT_CHANGE + CLOSE |
| A reparse point deleted | REPARSE_POINT_CHANGE; REPARSE_POINT_CHANGE + CLOSE |
| The valid data length set after an extension (`SetFileValidData`) | DATA_EXTEND; DATA_OVERWRITE + DATA_EXTEND; the same + CLOSE |
| A rename, a move, or both (a file or a directory) | RENAME_OLD_NAME with the old name and parent; RENAME_NEW_NAME with the new name and parent; RENAME_NEW_NAME + CLOSE |
| A move that replaces an existing file that has one name | the replaced file's FILE_DELETE + CLOSE, then the rename records |
| A hard link added, or one of a file's two names deleted | HARD_LINK_CHANGE + CLOSE, with the name added or removed |
| A file or an empty directory deleted | FILE_DELETE + CLOSE |
| A file deleted while a reference to it outlives the handle | HARD_LINK_CHANGE + CLOSE with the name, then FILE_DELETE + CLOSE with no name and a parent of 0 when the last reference closes. Seen once in our tests: a file stored in clusters, overwritten in place with a flush and deleted at once, the two records about 2.5 s apart; the same file deleted without the flush, or five seconds after it, gave the single FILE_DELETE + CLOSE with its name |
| A write through a hard link's second name | the DATA_OVERWRITE records under the file's first name and that name's directory. Seen once in our tests |
| `Remove-Item -Force` on a hidden file's second name | a BASIC_INFO_CHANGE pair (the attributes without the hidden bit) before the HARD_LINK_CHANGE + CLOSE. Seen once in our tests |
| Attributes set to the value a file already has | no record. Seen once in our tests |
| A file wiped by an overwrite tool that renames it many times before deleting it | the renames, then HARD_LINK_CHANGE + CLOSE, and no FILE_DELETE record up to the journal's end. Seen once in our tests; not read in the driver |
| NTFS compression or an object id requested | refused by ReFS, no record |

Setting the end of file to a smaller or equal size posts DATA_TRUNCATION, a larger one DATA_EXTEND, so even an empty file
rewritten by an open that creates it shows DATA_TRUNCATION. The record's attributes are masked: a file whose
attributes are 0x40020 (Archive and the EA bit) shows 0x20 in its records: the mask drops the EA bit. ReFS posts no
COMPRESSION_CHANGE, OBJECT_ID_CHANGE or TRANSACTED_CHANGE: no driver code posts them, and none appeared in our tests.

## Forensic patterns

An operation is identified by its combination of reason codes, not by a single flag:

| Operation | USN signature |
|-----------|---------------|
| Rename (same directory) | Two records, RENAME_OLD_NAME (0x1000) with the old name, then RENAME_NEW_NAME (0x2000) with the new; same FileRef **and** same parent, only the name differs |
| Move (to another directory) | RENAME_OLD_NAME + RENAME_NEW_NAME; **same FileRef**, but the **parent changes** (old directory → new directory) — the file's identity is preserved, only its location moves |
| Sparse flag set | Basic info change (0x8000); file attributes change from 0x20 to 0x220 |
| EFS encrypt/decrypt | Transient `EFS0.LOG` in system directory (OID 0x701); reason 0x40000 |
| $RECYCLE.BIN creation | Not a deletion signal: on a test volume captured repeatedly, `$RECYCLE.BIN` is in the root from the first capture, before any file was deleted |
| Junction creation | Reparse point change (0x100000) as a separate event |
| Symlink creation | Reparse change combined with create (0x100100) |
| ADS on symlink | No record: writing an ADS to a symlink fails on ReFS (Windows refuses it on NTFS too) |

## Storage location

The Change Journal is stored as a file entry inside OID 0x520, the **FS Metadata directory** — the
ReFS equivalent of NTFS `$Extend` (see [System OIDs](system_oids.md)). When journaling is active a
type 0x30 B+-tree row appears with key `"Change Journal"` (UTF-16LE). Fresh volumes have no such
entry — it is created by `RefsCreateUsnJournal` and removed by `RefsDeleteUsnJournal`.

### Change Journal file entry structure

The "Change Journal" filename entry in OID 0x520 carries a `stream_count` field (3 on v3.14). Its value
length is **704 B on most volumes that have one**; the other lengths measured are 856 B, 3016 B, 720 B, 800 B and
3576 B. The value holds three sub-records after the standard
directory-entry header (the embedded sub-record markers are described in
[Directory Entries](directory_entries.md)). **Their offsets are not fixed** — locate them by walking the
records, never by seeking a constant:

| Sub-record | Type | Identified by | Content |
|------------|------|---------------|---------|
| 1 | Multi-instance (0x80000002) | type `0x000E0080`, sub_id `0x8` | A 40-byte value with **no node header and no extents** — stream-set metadata, not `$J` |
| 2 | Multi-instance (0x80000002) | type `0x000E0080`, sub_id `0x1000` | **The `$J` extents** — its value *is* the extent node (hdr `0x88`, level 0) |
| 3 | Single-instance (0x80000001) | type `0xF0` | **`$Max`** — a 44-byte value, at content `+0x280` / `+0x290` / `+0x150` depending on layout |

The `$J` data stream holds the `USN_RECORD_V3` records; it is extent-backed. The
`$Max` stream holds the journal size parameters: it is the type-0xF0 attribute (single-instance marker
0x80000001) on the Change Journal file, which `RefsSetupUsnJournal` creates unnamed — not the logged utility
stream, type 0x100, which carries `$EFS`. Its place in the value varies with the layout (the table above).

The `$Max` value is 44 bytes: the 12-byte sub-record header, then four u64 fields. It is stored inline (it has no
extents), and its fields start at `+0x0C`, so a read on 8-byte boundaries from the start of the value misses every
one of them by four bytes.

**The `$Max` value** (44 bytes):

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0x00 | 4 | Padding | 0 |
| 0x04 | 4 | Data-area size | 0x20 (32): the four fields |
| 0x08 | 4 | Content offset | 0x0C, on every journal measured |
| 0x0C | 8 | MaximumSize | the journal's configured size: equal to the `$J` allocation on every journal measured (32, 64 and 128 MiB) |
| 0x14 | 8 | AllocationDelta | written 0: the driver overwrites the requested value |
| 0x1C | 8 | UsnJournalID | the system time (a FILETIME) when the journal was created, or when a mount restamped it ([below](#why-the-numbering-restarts-or-the-id-changes)); kept otherwise. Two captures of one volume can carry two ids, and on Windows 11 24H2 one id can span several numberings (`createjournal` over the journal keeps it) |
| 0x24 | 8 | LowestValidUsn | the journal's lowest valid USN: kept, or set to 0 when a mount restamps the journal; 0 on every journal measured, wrapped ones included |

`$J` is a **bounded rolling log**: it is pre-allocated to a fixed size set by `$Max` (at least 32 MiB, the
driver's floor; the corpus holds 32, 64 and 128 MiB journals) and, once full, the oldest records are overwritten
**in place** as new ones are appended (observed: the ring below) — so once it has wrapped, its records fill the
entire allocation. forefst therefore reads the **whole allocated window** (every extent),
not a shorter "logical size" — the two multi-instance markers each carry a fixed data-stream *type* tag
(`0x000E0080` = 917,632), not a byte length, and capping the read at that constant would truncate every
journal larger than ~896 KiB.

The journal does nonetheless **declare its own lengths**, in the embedded `$DATA` row whose inline-header
offset (value+0x00) is `0x88`: allocated size, stream size, valid data length and disk allocation at
`+0x30`, `+0x38`, `+0x40`, `+0x48`. On every volume measured that has a journal, exactly one row matches
and **all four equal the sum of the `$J` extents' clusters** — across 32, 64 and 128 MiB allocations, both
cluster sizes and a 4Kn volume. Reading the whole allocation is still the right thing for recovery, since
records fill it; but a declared length that *disagrees* with the allocation is evidence that the
declaration was truncated or edited, and `usn --info` reports both the declared values and any mismatch.

Each record is self-describing (a record length and its own USN).

**`$J` is framed in 4 KiB pages, and a record never straddles one.** Over the journals measured, **no
record crosses a 4 KiB boundary**. When the next record would not fit in the remaining bytes of a page, the
writer zero-pads and starts it at the next boundary: every inter-record gap measured is smaller than 4096 B and
ends exactly on a 4 KiB boundary, and in all but one the record that follows would not have fitted in the gap.

A reader that walks record-to-record by declared length alone will land in padding; skip to the next 4 KiB
boundary instead.

**The journal's allocation is not cleared.** Past its last record it can hold records of an earlier numbering (the
numbering restarts at USN 0 over the old records, [below](#why-the-numbering-restarts-or-the-id-changes)) or the
clusters' earlier contents, for example data of deleted files, which are not records. So 'the zero tail is skipped'
must not be read as 'everything after the last record is empty': on the volumes measured, every non-zero byte that is
not a record lies past the journal's last record. Apart from an earlier numbering's own records, which `usn` lists,
those bytes hold nothing with a record's shape, so carving inside `$J` finds no further record.

A record's USN is its **virtual byte offset** in `$J` (its file offset until the journal wraps), so a file's
`LastUsn` (`$SI+0x40`) names the record of that file's **last close that was not a deletion** (the driver moves the
pointer only for a record with CLOSE and without FILE_DELETE, so records written between two closes, and a deletion's
record, do not move it; a file open when the volume was captured can point at a record without CLOSE, as in our tests), and the record is found in the journal **while it is still inside the live window**; only changes older than the window's oldest surviving record have been
overwritten and are gone.

> **The journal is an in-place ring.** A record whose USN is *X* sits at byte offset *X* **modulo the allocation**,
> the extents begin at file VCN 0, and old records are overwritten where they lie — the buffer is never trimmed
> from the front.
>
> The practical consequences:
>
> - the whole allocation must be read;
> - **byte order is not time order**, because after a wrap the newest records sit at the *start* of the buffer
>   and the oldest in the middle;
> - a highest USN larger than the stream size is normal rather than a sign of damage.
>
> On the one corpus volume whose journal has wrapped, the buffer holds two generations side by side — the older
> one filling the end of the window, the newer one its start up to the write head — and every one of its records
> sits exactly at its USN modulo that window.

**The USN orders the writes; the times do not.** A record's time comes from the system clock when it is written,
and the clock can step back. On one corpus volume it stepped back six times inside one wrapped USN sequence (one step
of about an hour and five of about nine, at records written during boot), and about a third of the journal's
records are dated before the journal's own creation time. Sort a journal by USN, and read a backward step in time as
the clock's, not as a second journal: a restarted numbering starts again at USN 0 instead.

### Activation detection

| Image state | OID 0x520 row count | Change Journal entry |
|-------------|---------------------|----------------------|
| Fresh (never activated) | 1 (descriptor only) on format 3.9 and later; 3.4 and 3.7 volumes, and volumes upgraded from them, also hold three down-level children | Absent |
| Active journaling | 3+ | Present (type 0x30, "Change Journal") |
| Deactivated | Varies | `$J` stays as it was: deactivating changes only the driver's in-memory state, and deleting the journal removes its file as a file delete (Windows 11 24H2) |

### Why the numbering restarts or the id changes

On Windows 11 24H2 the journal's numbering restarts at USN 0 in three cases (read in the driver, and each
measured in labs):

| Case | The journal id | The journal file |
|---|---|---|
| `fsutil usn createjournal` over an existing journal | kept | kept |
| `fsutil usn deletejournal`, then `createjournal` | new: the new file's creation time | deleted and created again |
| A mount whose checkpoint carries no journal position | new: the mount's time | kept |

A mount where the journal's parameters (`$Max`) are missing or damaged gives a new id without a restart. The driver
writes the journal position into the checkpoint with a shutdown, a volume-snapshot flush and the last checkpoint of a
dismount; in our tests a shutdown, and usually taking the disk offline (which dismounted the volume), wrote it, so the
next mount kept the id and the numbering.
After a crash or a power loss the newest checkpoint has no position, and the next writable mount restamps the journal;
an image taken while the volume was mounted can lack it too (in our tests a flush alone, with the disk online, did not write
it either). After the first and the third case the earlier records stay in `$J` past the new journal's last record,
under the same USN numbers, until the new numbering reaches them: a 4 KiB page of `$J` the new numbering writes into
keeps only its new records, zero after them (`usn` names the survivors with the boundary); after the second they are not
in the new `$J`. On a write-protected
mount the third case's new id is not written to the volume.

On the drivers of Windows 10 version 1803 and Windows 11 21H2, 22H2 and 23H2, `createjournal` over an active journal
**keeps its numbering**: read in the driver, not measured. Windows 11 24H2 and the first three Insider builds store the
journal position unconditionally.

**Reading the id** (Windows 11 24H2). Compare the journal id, read as a FILETIME, with the journal file's creation
time (`usn --info` prints both: `Journal ID` and the Change Journal entry's `Created`). Equal, to a few milliseconds: the id was given when the file was created and kept since. Different:
the driver renewed the id at a mount without creating the file. `createjournal` over the journal changes neither, so
an equal id says nothing about such a restart. A file's own journal id (`$SI+0x48`) shows that its LastUsn belongs to
an earlier numbering after a restamp; after a `createjournal` restart nothing in the file shows it.

> **The first Insider build** (a development build). A feature switch decides: with it off, a mount without a valid
> journal position restarts the numbering and keeps the id; with it on, it gives a new id, and so does
> `createjournal` over the journal (the file kept), so the reading of the id above does not hold there.

refs.sys grows a journal to a requested size but never shrinks it, with a 32 MiB floor, at most half the volume and 4
GiB, rounded to 256 KiB, and an allocation delta of 0: a request for a 1 MiB journal with a 256 KiB allocation delta
produced a **32 MiB** journal with delta **0**. Measured on a lab volume, `createjournal` over the journal: Windows'
own `fsutil queryjournal` before and after shows the same journal id, with `Next Usn 0` after the restart; the window
never filled, nothing was lost to wrapping, and no record from before the call survived. The earlier records' bytes
can survive, though, where the new numbering has not yet written: on another of our test volumes, restarted the same
way more than once, an earlier sequence lies above the latest numbering, and `usn` names it with the boundary.

An examiner should check this early: it takes little time, and it changes what the journal can be used
for:

| What you see | What it means |
|---|---|
| USN range starts at **0** on a volume with substantial prior activity | The journal was **created after that activity, or its numbering restarted** — a first creation after use looks the same (the published sample's journal was first created after a 1,000-action replay). Records from before it are not in the current numbering, apart from any of an earlier sequence that survive above it (the tool names them); the volume is not young |
| USN range starts at a **non-zero** value, spanning about one allocation | A normal rolling window that has wrapped once or more — the oldest records aged out — unless files carry an earlier journal's id, which shows a new journal whatever its range (the tool says so) |
| USN range starts at 0 and the volume is genuinely new | Nothing to conclude |

The middle row is what a busy volume looks like: on one Insider system volume the range runs 40,906,752 →
74,459,840 across a 32 MiB allocation — a span of exactly one window. The first row is what a restarted
numbering looks like: range 0 → 3,146,304 in the same 32 MiB, under a tenth of the window used, on a lab volume
that had been in use before the `createjournal` call (none of its earlier test files' names is in the journal). On that volume nothing else tells the restart
apart — no earlier record survives and the id was kept — so `usn --info` prints no restart statement and exits
0: a clean result does not show that the numbering never restarted.

A restarted or re-created journal is not proof of intent: the driver creates a journal through one control code
only, 0x900E7 (`FSCTL_CREATE_USN_JOURNAL`, which `fsutil usn createjournal` sends), for any caller whose volume handle
passes one access check (`RefsCreateUsnJournal`, Windows 11 24H2), so the restart does not say which program asked,
and a restamp at a mount is the driver's own. It does mean **absence of a record in the journal is not evidence the
operation did not happen**, and a timeline built from it starts at the restart, not at the volume's birth, apart from
the earlier records that survive (listed under the boundary statement).

### Deleting the journal

`fsutil usn deletejournal` deactivates the journal at once: each file's change not yet written to `$J` is dropped
without being written (read in the Windows 11 24H2 driver, not measured). The journal file is then deleted like any
file, or at its last close if it is still open. Nothing in that code clears its clusters, so its old records stay in
free space until the clusters are reused (not measured: one lab found nothing of a deleted journal). Windows also
deletes the journal by itself when its self-healing must destroy the journal's own file, and never creates a journal
again by itself.

### How a record reaches the disk

refs.sys copies each record into a **4 KiB cache page of `$J`** (`RefsWriteUsnJournalChanges` ->
`RefsWriteFcbUsnRecordToJournal` -> `RefsUsnAppendData`: `CcPreparePinWrite` at a page start, otherwise
`CcPinRead`, then `CcSetDirtyPinnedData` with no LSN). **The record bytes never go through the log**: only the
file's 16-byte `$SI+0x40` pointer (LastUsn and journal id) is logged, as redo opcode 4, and only for a close record
that is not a delete. A record never straddles a 4 KiB page (the tail is zero-filled), and its time is read when it
is copied. Read on Windows 10 1803, Windows 11 24H2 and an Insider build; the cache manager's later write of
the page, a `$J` held inline and references held only in data tables were not covered.

The consequence: a volume captured before that page reached the disk can hold files whose LastUsn points past the
journal's last surviving record, and after a reboot the log replay brings the pointers in. On one lab volume
captured before a reboot the live tree points up to USN 4,084,440 and page copies outside it up to 4,462,624. A
LastUsn above the last record is therefore not by itself evidence of tampering.

## Tooling

USN Journal parsing is integrated into `forefst.py` (parsing + display).
Available via `forefst.py <image> usn`:

| Mode | Description |
|------|-------------|
| Default | An activity **summary** (record count, reason-code distribution, time span) |
| `--list` (or `-v`) | The on-screen record list with reason codes and file names |
| `--csv [FILE]` | Export as CSV (the activity summary is the text view's) |
| `--json [FILE]` | Machine-readable JSON output |
| `--info` | Journal metadata instead of records: the `$J` extents and declared lengths, `$Max`, the record count |
| `--stats` | The activity summary (what bare `usn` shows) |

Every ReFS journal record is version **3.0** (the 128-bit File ID requires the V3 layout), so the export
carries no version column.

### CSV / JSON columns

The `--csv` and `--json` exports share one field set (19 columns, in this order; a `--json` record has these keys):

| # | Column | Meaning |
|---|--------|---------|
| 1 | `USN` | The record's own USN (its virtual byte offset in the journal), decimal |
| 2 | `Timestamp` | The record's time |
| 3 | `Reason` | The reason flags' names (`FILE_CREATE\|CLOSE`) |
| 4 | `ReasonHex` | The reason bitmask in hex |
| 5 | `FileName` | The file or directory name the record carries (empty for a record that carries none) |
| 6 | `IsDirectory` | `true` when the record's own attributes carry the directory bit (0x10). A directory's file ordinal is 0; a record where the two disagree is counted and stated |
| 7 | `FileRef` | `HomeOID:FileOrdinal` — the same value as `files`' `FileRef` (a directory `OID:0x0`) |
| 8 | `WindowsFileId128` | The same reference in the long form Windows prints as a file ID: `0x` and 32 hex digits, the OID then the file ordinal, 16 digits each. Only another notation of `FileRef` |
| 9 | `HomeOID` | The creation (home) directory for a file, unchanged by a move; empty for a directory, which is pointed to by its own OID (its `FileRef` is `OID:0x0`) |
| 10 | `FileOrdinal` | The file ordinal (the second half of the FileRef); `0x0` for a directory |
| 11 | `ParentOID` | The parent directory's OID when the record was written |
| 12 | `ParentPathToday` | The path of the record's parent directory (`ParentOID`) **in the volume as it is in this image**, `.` for the root; one of the labels below in place of a parent that has no path. It is not joined to the file name. **Read the caution below before relying on it.** |
| 13 | `FileAttributes` | The attribute names |
| 14 | `FileAttributesHex` | The attribute word in hex |
| 15 | `RecordLength` | The on-disk record length |
| 16 | `SecurityId` | 0 on every ReFS record (see the layout above) |
| 17 | `SourceInfo` | The USN source flags' names (`0x0` where none is recorded; see the layout above) |
| 18 | `SourceInfoHex` | The same word in hex |
| 19 | `StreamOffset` | Where the record lies in `$J`: its byte offset in the stream, in hex |

`usn --info` checks a file's journal pointer only at the end of the journal: it compares the highest `LastUsn` the
files hold with the last record, so a `LastUsn` inside the journal's range that names no record, or another object's
record, draws no warning (after the restart described in the layout above, a few files of the lab volume point at another
object's record and a few dozen at none). Before citing a file's `LastUsn` as its last journal event, find that USN in the
export and check that the record's `FileRef` is the file's.

### Caution: `ParentPathToday` is resolved against the CURRENT volume, not against the moment of the event

The journal is a historical record; the `ParentPathToday` column is not. It is built by looking the record's
`ParentOID` up in the directory tree **as that tree exists in the image being read**. Two consequences follow,
and both matter when the column is used as evidence:

- **A parent that no longer exists cannot be resolved.** The column then shows `<oid 0x…>` — the
  directory's object is gone from the Object Table, so there is no path to give. On a real Windows
  installation this is the majority case: **more than half the records** measured on one installation. A
  freshly built lab volume shows none, so the effect shows only on a system where directories
  have been created and deleted over time.
- **A parent that was unlinked but not yet reclaimed** shows `<unlinked 0x…>`: its object is still in the
  Object Table, but no directory holds a name for it, so it has no path either. On our one real installation
  **~4 % of the records**, under about a hundred such directories. Its remaining contents can still be read —
  `deleted --orphans` reports them.
- **A parent the tool cannot look up** shows `<undetermined 0x…>` when the Object Table, or the directory tree
  the tool walks from the root, was read only in part (a page or a table could not be read, so whether the
  directory exists, or where it is, is not determined), and `<system 0x…>` for a system object (an OID below
  0x700).
- The others get a path, because their parent directory exists in the
  image; a few carry no name at all. How many of those parents were renamed or moved after the event was not measured. That path is
  where the parent is today, so it is where the event happened only if the
  parent was not renamed or moved since:
- **A parent that was renamed or moved after the event resolves to its CURRENT location.** The column
  then gives a path the directory did not have at the event. This is why the tool does not join it to the
  record's name: a present-day directory path joined to a historical file name can be a path that never
  existed at any moment.

So `ParentPathToday` gives where the parent is today, not where the file was when the event happened. For that, use `ParentOID` together with the journal's own record of
directory creates, renames and deletes. Reconstructing the tree as it stood at event time is the correct
method, and the tool does not do it yet. Rebuilt that way from the journal's own creates, renames and links, the path
at event time was found for all but one logged operation of a generated volume whose workload log gives every path
(measured once: one volume, one key). It needs a journal without a gap: a restart joins two numberings.

Directories **do** get USN records: a directory's record carries the directory attribute, which `IsDirectory` reads, and
its file ordinal is 0. `SecurityId` is 0 on every ReFS record and is kept for the record layout's completeness. The
second half of the parent reference is 0 too (a parent is a directory, addressed by its OID), so the export carries
`ParentOID` alone, and `usn` states it if a record holds another value; `SourceInfo` carries the source flags the record holds (see the layout above).

## Cross-references

- [Directory Entries](directory_entries.md) — per-file LastUsn at value offset **0x68** of the embedded record (or of a split record's type-0x40 backing); value+0x58 holds FileSize; UsnJournalId at 0x70
- [$STANDARD_INFORMATION](../attributes/STANDARD_INFORMATION.md) — per-file LastUsn at **$SI+0x40**, UsnJournalId at $SI+0x48 ($SI+0x30 is not a USN: in a file's record it holds a cached copy of the file size, and it is 0 in a directory's own row)
- [System OIDs](system_oids.md) — OID 0x520 hosts the Change Journal file entry
- [File references](../concepts/file_ids.md) — how the FileRef maps to a B+-tree location

## Evidence

The restart signal was measured in the lab: 1 MiB requested, 32 MiB and delta 0 granted, no wrap, and no
pre-call record surviving; contrasted against an Insider system volume whose range spans exactly one allocation, and
against a volume restarted the same way whose earlier sequence survives above the new numbering. The three causes of
a restart are read in the driver on Windows 11 24H2 (the mount restamp in its machine code), the first two measured in
two labs, the third on lab volumes captured before and after the mount, and which ways of leaving a volume keep the
journal position in a lab that read both checkpoint copies of each image; on the Windows 10 1803, Windows 11 21H2, 22H2
and 23H2 drivers, the create path is read in the driver only. The `$Max` fields are read in their only writer and measured on every journal of the
corpus.

The tool's journal records equal Windows' own exports (`fsutil usn readjournal`) field by field on every volume
compared. The `USN_RECORD_V3` layout and the 128-bit reference's split (upper = the creation/home directory OID, lower =
entry ordinal) are decoded from the disk across the corpus; the reason-code names are Microsoft's, and the codes
are read from the records. That the upper half is the *creation* directory and is **frozen across rename and
move** — while the ParentFileReferenceNumber at 0x18 follows the parent — is disk-proven on the cross-directory `RENAME_OLD_NAME`/`RENAME_NEW_NAME`
pairs measured on v3.14 volumes (FileRef unchanged in every case) and corroborated in the driver
(`RefsMoveFile` migrates only the reverse index, never the stored reference). The record length's
`pad8` rule is the driver's own arithmetic where it builds a record, and it holds on every record measured (minimum 80 (0x50), records of at least 408 B seen, 8-byte aligned). The
USN ↔ `$SI+0x40` LastUsn link is both decompiled and disk-proven — on a real Windows installation's volume every in-window
LastUsn of the current journal resolves to a `$J` record naming that file (after a restart at USN 0, stale
pointers do not). Journal activation, the OID 0x520 Change Journal entry,
and the type-0xF0 `$Max` attribute are corroborated in the driver
(`RefsSetupUsnJournal`, `RefsWriteFcbUsnRecordToJournal`) and verified on disk. The `$Max` layout is measured on
every volume measured that has a journal (content offset 12, MaximumSize equal to the `$J` allocation and
AllocationDelta 0); its UsnJournalID was compared with the journal id `fsutil` reports on one lab volume,
and they are equal. The in-place ring is
**observed, not assumed**: every record measured sits at its USN modulo the
allocation, and on the one volume whose journal has wrapped — a highest USN of 2.22 windows, every record's USN
past the end of the window — the buffer holds two generations cleanly split by position, which
front-trimming cannot produce. The two quantities compared there are independent: the offset comes from the
linear scan position, the USN from the record body.

See [how this was verified](../methodology.md) to trace these statements to the exact images and
measurements in `analysis/`.

The remaining field-level statements on this page are each registered with their own evidence tier and witness in
the claim register.

The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
off these pages, in the project's records: `analysis/site_values.md` in the repository.

<!-- findings: AP_CHJN_001, AP_CHJN_002, AP_CHJN_004, FS_OTBL_005, GN_ARCH_RA_002, MD_EFS_RA_001, MD_EFS_RA_002, MD_LK_RA_003, MD_LK_RA_004, MD_SF_RA_002, MD_SI_RA_013, MD_SI_RA_015, MD_USN_RA_001, MD_USN_RA_002, MD_USN_RA_003, MD_USN_RA_004, MD_USN_RA_007, MD_USN_RA_008, MD_USN_RA_009, MD_USN_RA_010, MD_USN_RA_011, MD_USN_RA_012, MD_USN_RA_016, MD_USN_RA_017, MD_USN_SA_001, MD_USN_SA_003, MD_USN_SA_004, MD_USN_SA_005, MD_USN_SA_006 -->
