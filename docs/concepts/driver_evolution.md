# Driver Evolution

The ReFS driver, `refs.sys`, changes from build to build even where the on-disk format does not. This
page says what changed between the builds read, which driver functions decide how a file is stored, and what this
means when you read a volume.

- The builds read, and how each one was read, are listed on [Driver builds analysed](../methodology/driver_builds.md).
- The changes between on-disk formats (3.4 to 3.14) are on [Version Evolution](version_evolution.md).

Across the Windows 11 24H2 updates, the changes are servicing work and the on-disk format is untouched. The first to
fourth Insider builds change how a few records are written (below).

## What changed between the builds read

Across the Windows 11 24H2 updates, the changes are servicing work, and nothing on disk changed:

- **fixes behind servicing flags**: a range check in the memory-mapped read path (a security fix: an offset must be
  non-negative, must not run past the end, and offset plus length must land exactly on the end), an access-violation
  fix; and input validation was added for schemas and for the `$EFS` stream;
- **feature flags graduated** (the flag removed, the behaviour unconditional), and a new flag under which the creation
  of a table set and of its first stream runs as one action, completed or undone together (read from machine code:
  that update's symbols are not published);
- **a mount policy for external disks**: a setting of the system, not of the volume, makes the driver warn about, or
  refuse to mount, a ReFS volume on a USB, 1394 or removable disk; it writes nothing to the volume;
- **a paced merge on deletion**: when the log is full, the merge that releases a deleted tree's references is retried
  later instead of failing; the compression library was updated;
- **renames that change no behaviour**. One update renamed "does this stream have checksums" to "does this stream use
  copy-on-write": the code is identical, and the field it reads means *uses copy-on-write*.
  `EfsSameDesKeyBlob` became `EfsSameAesKeyBlob`. `RefsUpgradeVolume` did not disappear: it was folded into its one
  caller, and volume upgrade works as before -- a diff that lists only added and removed names would report a removed
  capability, which would be wrong.

The first to fourth Insider builds (development builds, which may change) are rebuilt widely from one to the next, so
each statement was read in each build it names. The two clocks a log record carries are the same in the first to
fourth; the choice of the checkpoint copy, the checks made when the log is opened, the checkpoint's flag bits, the
hard-link switch and the boot sector's tests are the same in the first, second and third. What changed:

- **the third and fourth Insider builds log a table deletion with record number 0x2D**, where Windows 11
  24H2 and the first and second Insider builds use 0x0F; their replay is the same, and those builds refuse a 0x2D record;
- the second, third and fourth Insider builds no longer read record 0x16's value (Windows 11 24H2 and the first Insider build read it
  as a range and do not use it); the second and third also read a log record's object id from its key when they decide
  whether to replay it, and no longer replay a record of the table {0, 0x100} without testing its log position.

Which update each change came with is kept in the project's records (`analysis/site_values.md` in the repository).

See [MLog](../structures/mlog.md).

## A driver's version is not a volume's format

These are two different numbers, and they are easily confused:

- **The volume's format** — what the filesystem on the disk actually is; the newest format any released
  Windows writes is **3.14**.
- **The driver's version** — which build of `refs.sys` is doing the reading. The first Insider build
  (a preview driver) reports a *maximum supported version* of **3.15**, and the first, second and third accept a
  volume version of 3.15 at mount.

A driver also records itself on the volume: `$VOLUME_INFORMATION` keeps the driver of the last mount that wrote to
the volume, separately from the volume's own format (a mount that writes nothing, such as one through a write
blocker, leaves it, and a later writing mount by another driver replaces it). So a 3.14 volume whose last writing
mount was by a preview build carries format 3.14 and driver 3.15 — a signal that a preview build wrote to it, which
says nothing about the format.

**3.15 is a driver version (the first Insider build reports it; the first, second and third accept it at mount), not
the format of any volume measured.**

See [Volume Information](../structures/volume_info.md) for the two fields and
[Format Support](../format_support.md) for what has been measured on what.

## What this means for reading a volume

Nothing on disk changed across the Windows 11 24H2 updates. Every structure this site documents is identical in
each of them, among them:

- how a record is framed, and where a directory's flag lives;
- the limit on storing a file's bytes inside its record;
- the checksum algorithm and the journal's dispatch table;
- the way containers translate addresses, and the tree search that walks into an embedded sub-tree.

So **volumes written by the Windows 11 24H2 updates are read the same way**, and an
examiner does not need to know which servicing update wrote a volume in order to interpret it. A volume an
Insider build wrote can hold what Windows 11 24H2 does not write: Insider checkpoint records carry an attestation area
([Checkpoint](../structures/chkp.md)), and a log written by the third or fourth Insider build records a table deletion as 0x2D.

## The functions that change a file's storage

Two different things get called "making a file non-resident", and different driver code decides them:

- **Record placement**: is the object's record embedded in its name row, or split out into its own type-0x40 backing
  record? Moves and links change this, on volumes with hard-link support.
- **Data residency**: are the stream's bytes inline in that record, or in extents? Writes, snapshots and encryption
  change this; a file created under integrity starts in extents.

Neither implies the other: see [Record placement and data residency](placement_and_residency.md). The table lists the
functions that change a file's storage, what each one changes, which builds have it, and its on-disk witness.

### The functions

| Function | Changes | Builds | Confirmed on disk |
|---|---|---|---|
| `RefsMoveFile` | **placement only** (a split, on volumes with hard-link support) | all | yes — controlled before/after move |
| `RefsAddLink` / `RefsRemoveLink` / `RefsSetLinkInfo` | **placement only** | all | yes — a hard-linked pair: two names, one backing, its data inline |
| `RefsAddAllocationForResidentWrite` | **residency** — the gate itself | all | yes — the largest inline main stream read on 3.11+ volumes is 2,047 B |
| `RefsConvertToNonResident` | **residency** — inline → extents | v3.14-era only; **absent from Windows 10 1803** | — |
| `RefsCreateStreamSnapshot` | residency (snapshot) | v3.14-era | yes — 12 small snapshotted streams |
| `RefsSetEncryption` | residency (EFS) | v3.14-era | yes — 13 encrypted files, all extent-backed |
| `RefsDuplicateExtents` | residency (block clone) | v3.14-era | — |
| `RefsCascadesSetFileRemote` | residency (tiering) | v3.14-era | — |
| `RefsSetFileStrictlySequential` | residency | v3.14-era | — |
| `RefsSetAllocationInfo` / `RefsSetEndOfFileInfo` | residency, when the size set is 2 KiB or more | v3.14-era | the allocation, yes — one lab file; the end of file set before any write, no (see below) |
| `RefsReplaceDataAttribute` | residency | v3.14-era | — |
| `RefsChangeResidentStreamIntegrity` | none — enabling integrity leaves an inline stream inline | all | yes — controlled lab pair (below) |
| `RefsTelemetryUnsupportedADS` | none — reports the 128 KiB **named-stream** cap | Windows 10 1803 | — |
| `RefsCheckValidResidentDataAttribute` | none — validates a resident `$DATA` | v3.14-era only | — |

*all* in the Builds column: Windows 10 1803, Windows 11 21H2, 22H2, 23H2 and 24H2 and the first to fourth Insider
builds, each of which has the function (a name search of each build's decompilation; a build without published
symbols, by its machine code aligned with a symbolled build).

The rows marked "residency" are exactly the callers of `RefsConvertToNonResident` — the complete set, taken
from every call site in the v3.14 decompilation.

**No rename, move or link function is in it**: none of those function bodies contains a call, in Windows 11 24H2 or
Windows 10 1803, by a scan control-tested against six known callers. Nor is `RefsChangeResidentStreamIntegrity`: a stream
written first and given integrity afterwards stays inline, while a file *created* in a directory that already has
integrity on is extent-backed from the start (a creation path, not a conversion).

None of Windows 10 1803, Windows 11 21H2, 22H2, 23H2 and 24H2 and the first to fourth Insider builds has a
`ConvertToResident`: a stream converted to extents is not converted back.

### The gate

`RefsAddAllocationForResidentWrite` branches on the **volume's** format version, read from the VCB at
`+0x318`/`+0x319` and compared against `0x30b` (3.11):

```c
if (volume_format < 0x30b && 0x20000 < new_size)   // < 3.11 and > 128 KiB
    raise STATUS_FILE_SYSTEM_LIMITATION;           //   = the NAMED-STREAM cap
if (volume_format < 0x30b || new_size < 0x800)     // < 3.11, or < 2048 bytes
    stay inline;
else
    convert to extents;
```

Because the field is the volume's, a driver with this gate takes the older path on an older volume — and an
upgrade changes only future writes. On a v3.4 volume upgraded to v3.14, no pre-existing file changed
residency.

### What is measured, and what is not

**The split mechanism is measured, not explained.** That a move or a hard link forces the record split on a
volume with hard-link support is established directly: on a controlled before/after move of a whole volume, 5 files
changed placement and 0 changed residency. Without hard-link support a move keeps the record embedded and moves it
whole (measured on several volumes, a lab volume among them).

*Why* the split is required is a different claim. The usual explanation — that only the split layout has the
`value+0x08` field carrying the frozen creation-directory home — is an **inference**.

`RefsMoveFile` (Windows 11 24H2, 277 lines) calls `MsReparentChildTable`, `RefsCreateFileId2`,
`RefsDeleteFileId2`, `RefsConvertToStandardInfoExternalId` and `RefsPersistNextFileId`; it references no such
offset, and contains no call to `RefsAddLink` or `RefsRemoveLink` at all. The observation stands; the mechanism does
not yet have a driver citation.

**One trigger is measured on one file.** On format 3.11+ volumes, about half the sub-2 KiB extent-backed main
streams have no identified trigger. Their mix suggests a pattern rather than chance: ETW `.etl` loggers,
`Diagnostic.log`, browser-cache entries, and a uniform 128-byte generator series. That is what a writer that sets
the allocation *before* writing would leave.

On a lab volume, setting a file's allocation to 1 MiB before writing left a 16-byte file extent-backed while controls
of comparable size stayed inline; setting the end of file before any write (`fsutil file createnew`) does not, and an
Edge download's 128-byte `Zone.Identifier` stayed inline. In the driver both paths convert only when the size set is
2 KiB or more. Whether the unexplained streams' writers set their allocation is not shown.

## Cross-references

- [Driver builds analysed](../methodology/driver_builds.md): the builds read, and the volumes each is known to have
  written
- [Version Evolution](version_evolution.md): what changed between on-disk formats
- [Driver Interface](driver_architecture.md): what the imports, embedded codecs and class tables reveal about which
  features a build can produce, and where these functions sit
- [Record placement and data residency](placement_and_residency.md): the two properties and the format gate
- [Copy-on-Write](copy_on_write.md) and [Integrity Streams](integrity_streams.md): the snapshot trigger, and integrity
  at a file's creation
- [Hard Links](hard_links.md): what the split means for a link group
- [$DATA](../attributes/DATA.md) / [$NAMED_DATA](../attributes/NAMED_DATA.md): the descriptor forms
- [Format Support](../format_support.md): which ReFS formats each area's statements were confirmed on

## Evidence

- **Static:** `refs.sys` of Windows 10 1803 (v3.4), of Windows 11 24H2 (v3.14) and of an Insider build. The caller set
  is taken from every call site in the v3.14 decompilation (listed again on a second update), and the absence scan
  was control-tested against six known callers. The set-allocation and set-end-of-file conversions test the size set
  against 0x800 on format 3.11+.
- **On disk:** the test volumes. The controlled witnesses are a before/after cross-directory move, a hard-linked
  300-byte pair whose two names resolve to one backing, and a lab volume with three arms of 512- and 1,500-byte
  files: integrity enabled after the write (inline), created under integrity (extents, a full cluster) and a control
  (inline). The snapshot and encryption witnesses are file populations rather than controlled pairs.

The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
off these pages, in the project's records: `analysis/site_values.md` in the repository.

<!-- findings: FS_MOVE_RA_002, FS_RESD_SA_001, FS_RESD_SA_002, GN_VCB_SA_001, MD_ADS_RA_003, MD_DATA_RA_025,
               MD_EFS_RA_003, MD_SI_RA_007 -->
