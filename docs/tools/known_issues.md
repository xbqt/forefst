# Known issues in 1.15.0

These are the known limits of this release that can change what an examiner reports: what the tools do not read or
do not check.

Each item says what the output shows and what to do.

**Outputs that differ from 1.14.3**

- **A file's identity has one name: `FileRef`.** Every output names a file by its `FileRef` (`HomeOID:FileOrdinal`,
  a directory `OID:0x0`), and gives `WindowsFileId128` beside it, the same value in the form Windows prints as a file
  ID. The columns and keys renamed: those that named a file by `ObjectRef` or `FileID` read `FileRef` or
  `FileOrdinal`; an `OID` column that named a table or a directory reads `TableOID` or `ParentOID`.

  What to do: read the new names; join outputs on `FileRef` ([migration](migration.md)).

- **Every JSON document is an object.** A `--json` document holds its rows under `Rows` (or its own keys) and what the
  command says beside them under `Statements`; `files`, `search`, `ads`, `specials`, `dataruns`, `deleted` and
  `recyclebin` wrote a bare list.

  What to do: read `doc["Rows"]`, and the statements before citing a count ([migration](migration.md)).

- **`mlog` and `timeline`: a row is one operation.** A row is a log row: the log's transactions that belong
  together, read in the log's own order. 1.14.3 gave one row per log payload, so the rows, their count, their order
  and their times differ from a 1.14.3 output on every volume. The grouping is derived, by a rule the
  [tool page](forefst.md#mlog--mlog-durable-transaction-log) states with its limits: two operations whose
  transactions alternate in the log are told apart only by their times and their directories.

  What to do: do not compare a 1.15.0 output with a 1.14.3 output row by row; read `--json` `Records` (each record
  names its row) where the grouping matters ([migration](migration.md)).

- **`mlog` and `timeline`: the time of a rename, a move or a deletion.** The records of a name change carry the
  object's earlier times, so such a row takes the time of the updates that follow it in the same row (`TimeSource`
  `the updates that follow it`), or has no time. A deletion has no time. No time is taken from another row (1.14.3
  took the next log record's `$SI` update of the same object). A row without a time gives `TimeBefore` and
  `TimeAfter`, the times of the rows in order around it: they are read from other rows and are not a proof of an
  interval.

  What to do: read a row's `TimeSource` by name before citing its time; for a row without a time, cite the two
  times as the rows around it, not as the moment of the change ([migration](migration.md)).

- **`timeline`: a rename or a move shows the old name only.** A `RENAME`, `MOVE`, `MOVE_AND_RENAME` or
  `MOVE_OR_RENAME` row shows the name it removed (`FileName`) and that name's directory (`ParentOID`, with its path
  today); the new name and directory are not in the timeline.

  What to do: read the row in `mlog --csv` or `--json`, which give the new name and both directories (`NewFileName`,
  `ParentOID`, `NewParentOID`, with each directory's path today). A path today is where the directory is now, not
  where it was at the event.

- **`mlog` and `timeline`: records past the log end.** Records an older log generation left past the log end, as after
  a power-off, are marked: a label on the `--parse` row, the `PastLogEnd` column in the CSV and JSON, a statement,
  and the end of `timeline`'s Event. They are listed at their log position, before the newer generations' rows, and
  are not part of the current log.

  What to do: read `PastLogEnd` by name, and do not read those rows as part of the current log
  ([migration](migration.md)).

- **`timeline`: every log row is listed.** A log row without a time, or whose time is behind or ahead of the log's
  order, is in the timeline, placed by the log's order with its own time kept (1.14.3 left out the rows without a
  time).

  What to do: read `TimeSource` before citing a row's place in time ([migration](migration.md)).

- **`usn`: the parent's path, not a joined path.** `usn --csv` and `--json` give `ParentPathToday`, the path today of
  the record's parent directory, where 1.14.3 gave `FullPath`, that path joined to the record's name. A path today is
  where the directory is now, not where it was when the record was written.

  What to do: read `FileName` and `ParentPathToday` as two values ([migration](migration.md)).

- **`deleted`: the rows of files that still exist are not listed.** An older row of a file that is still on the
  volume, under its name or another, is counted on the `Not listed` line and listed only with `--with-live`. The
  statuses read `deleted or renamed` and `live under another name or place`.

  What to do: add `--with-live` to see those rows; read `Status` by its new words ([migration](migration.md)).

- **`deleted`: what a row says of its content.** `Content` (`exact`, `best-effort`, `none`) and `ContentReason`
  replace `Recoverability` and `Reliability`. Where a deleted file's clusters are now decides `Content`: a row whose
  clusters other live files hold at another offset, in a file of another size, or shared with another modification
  time is `none`, and no carve is written, where 1.14.3 carved it; a row whose clusters are free, never written by
  their owner, or shared with a file of its size and modification time is `best-effort`; where the row stores a
  checksum for each cluster, the checksums decide.

  What to do: read `Content` and its reason by name before citing a carve; do not cite a carve 1.14.3 wrote for a row
  that is `none` now ([migration](migration.md)).

- **`timeline` needs more memory than in 1.14.3.** It gathers every event before it writes them, and every log row
  is now an event. On a large volume it can need several GiB, more with `--json` than with `--jsonl`; on a machine
  with less free memory the system can stop it before it ends.

  What to do: run `timeline` on a machine with several GiB of free memory, or use `--jsonl`, which needs less.

**Coverage of the checks**

- **`export recyclebin` does not write the files inside a recycled folder.** It writes each recycled file and its
  named streams; a recycled folder is named, with how many files it holds, and the command exits 2 when it holds any.
  No test volume holds a recycled folder with files in it, so the writer is not there yet.

  What to do: list the folder's files with `files` (their paths are under the folder's `$R` name in `$RECYCLE.BIN`)
  and write each with `export file <path>`.

- **Compressed and compacted containers are not read.** A container whose Container Table row marks it compressed
  or compacted, or that is mapped by more than one range, is listed with the reason (`summary`, `integrity`,
  `structure containers`). Every read into it is a recorded skip: the command says what it could not read and
  exits 2. Its clusters are never read as if they held the data.

  What to do: report the files whose data lies in such a container as not examined by the tool.

- **On a 64 KiB-cluster volume an integrity stream's data checksums are not verified.** There a row carries four
  checksums per cluster, one per 16 KiB (CRC64 on a CRC64 volume, SHA-256 on a SHA-256 volume); the tool verifies
  one CRC-32C per cluster only. `integrity --checksums` counts those clusters on `Other checksums` and names each
  such file as not examined, with the reason; `extract` writes the file's bytes, says its clusters were not
  verified, and exits 2.

  What to do: report those files' data as not verified by the tool.

- **A metadata page below a table's root page is checked only on request.** Every command checks the root page of
  each table it reads against the digest recorded for it: the checkpoint's tables when it opens the volume, each
  object's when it reads the object. A page below a root is checked against its parent's digest only with
  `--verify-pages` (the pages the command reads) or `integrity --fullchecksums` (every page of every object B-tree).
  Without them an altered page below a root is read as found, unchecked.

  What to do: run `integrity --fullchecksums` once on the volume, or the command you report from with
  `--verify-pages`.

- **The log is not replayed.** On a volume that was not dismounted, every listing shows the tree of the checkpoint it
  is read from. The log payloads after that checkpoint's log reference, which Windows would replay at the next mount,
  are not applied by the tool, and the tree can hold some of their changes and lack others: on a lab volume captured
  before a reboot, some files created after the reference were listed and others were not. The commands that read
  the tree say how many payloads lie after the checkpoint, and `mlog` lists them (`AfterCheckpoint`).

  What to do: read those operations with `mlog --parse` (or `timeline`), and report each one as present in the
  listing or not, by its FileRef.

- **The MLog is checked from its oldest record to the log end the control area recorded at its last write.** `mlog`,
  `timeline` and `summary --mlog` (its MLog section) report as a finding (exit 2) records missing between the newest
  record and the log end, and blocks without a record between the oldest record and the newest; `mlog --stats` gives
  that count. Records written after the control area's last write, and records older than the oldest one left, are not
  looked for, so their loss is not seen. A block that reads as zeros in the image counts as a block without a record:
  the image alone does not tell whether the volume lost those records or the capture did not store those blocks.
  When the record after such a run names a block inside the run as its previous record, the statement says so: that
  is the volume's own evidence that a record of the log was written there.

  What to do: read a clean result as "no record of this log is missing between its oldest record and the recorded log
  end", not as proof that the log is complete.

**Deleted files**

- **A carve is what its clusters hold now.** After a deletion, ReFS can give the file's clusters to other files.
  `deleted` reads every live file's extents and says, in `ContentReason`, where a row's clusters are now; a row
  whose clusters other live files all hold, at another offset or with another size, reads `none` and is not carved.
  Except where the row stores a checksum for each cluster, the tool does not compare a cluster's bytes with what the
  file held: a live file of the row's size and modification time that took its clusters at the same offsets, or a
  copy written in place since, reads as shared and is carved; a clone or a copy with another modification time is
  not carved (the reason names it); a range of the file cloned to another offset reads as another file's. Stream
  snapshots and metadata pages are not checked.

  What to do: take a carve's content from `export deleted --carve`, read `ContentReason` and the carve's `WhereNow`
  before citing it, and corroborate the content (a hash known from elsewhere, the file's format).

- **An earlier version of a live file is not carved.** When `deleted` finds an earlier row of a file that is still
  live (`LIVE UNDER ANOTHER NAME OR PLACE`, `SAME FILE, OTHER CREATION TIME`, `STILL PRESENT`: rows listed with `--with-live`), it offers no carve of that row's extent map and
  does not write the bytes the row holds inline; `extract` gives the live file's current content.

  The entry says so (`metadata + extent map, not carved` / `metadata + N B inline, not written`). For a map it says
  where the map's clusters are now: for example in the live file's extents, in another live file's (named), or in no
  live file's, where they may still hold the earlier version.

  What to do: where the entry says the clusters lie in no live file's extents, report the earlier version as not
  recovered by the tool, not as absent.

**USN journal and timestamps**

- **`mlog --id` and `timeline --id` are not measured for completeness.** They keep the log rows whose records
  name the object by its table, its FileRef or one of its names. Whether that finds every row that changed the
  object has not been measured against a known list of the operations made on a volume.

  What to do: read an `--id` result as the rows found, not as the object's whole history; `mlog --parse` around
  the object's times shows the rows next to them.

- **A file's journal pointer is checked per file only by `details`.** `usn --info`, `timeline` and `timestomp`
  compare the highest `LastUsn` the files hold with the journal's last record. A `LastUsn` inside the journal's range
  that names no record, or names another object's record, draws no warning there; `details` checks the record at the
  file's USN and says when it is another file's or missing. `files` lists the USN without that check.

  What to do: before citing a file's `LastUsn` as its last journal event, read it with `details`, or find that USN in
  `usn --csv` and check that the record's `FileRef` is the file's.

- **A restarted numbering is seen only through what survives of the earlier one.** `usn`, `timeline` and
  `timestomp` state a numbering restart or a new journal id from the journal's own numbering, from records of the
  earlier numbering still in `$J`, or from files that still carry an earlier id. A restart that left none of these
  reads as one journal: `createjournal` over the journal keeps the id, and once its new records cover the old ones
  nothing of them is left.

  What to do: do not read a clean result as proof that the numbering never restarted. Where an earlier image or
  collection of this volume recorded its `Journal ID`, compare it with the one `usn --info` prints, and compare the id
  with the journal file's creation time ([USN journal](../structures/usn_journal.md#why-the-numbering-restarts-or-the-id-changes)).

- **An MLog row's time is a time its records wrote into the metadata, not the moment the log was written.** A record
  is dated by the times its value holds (a `$SI`, an index entry, the volume information), and a `mlog --parse` or
  `timeline` MLog row takes a time its own records carry. The driver stamps the present time on most changes, so it
  is usually the moment of the operation. It is not always:
  - a record that rewrites a row without changing its times carries the row's earlier times (a copy, a security
    change, a call that sets a file's times): such a row reads **behind the log's order**, and both outputs say so
    and give the two times around it;
  - a time a program set forward is the row's time; it reads **ahead of the log's order** when the rows after it
    carry earlier times;
  - operations stamped within the same second are logged in either order, so a row behind by less than a second is
    ordinary;
  - the order of times is the longest run of rows whose times go forward. Times set to values that go forward with
    the log are not told apart from true ones, and where most of a log's dated rows carry such times the order can
    be theirs;
  - a row whose time is earlier than the volume's creation is shown with that time and marked. Why the time is old
    is not told by the log;
  - a record that writes only part of a row (a file's inline bytes, its sizes) carries no time.

  What to do: do not date an operation from its MLog row alone; corroborate it with the file's `$SI` times or its USN
  records.
