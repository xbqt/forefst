# Known issues in 1.14.3

These are the known limits of this release that can change what an examiner reports: what the tools do not read or
do not check.

Each item says what the output shows and what to do.

**Outputs that differ from 1.14.2**

- **`structure objects`, `schema`, `parentchild`, `allocators`, `upcase`, `heat` and `all`.** New: refsanalysis
  1.14.0's views, in forefst. They print what refsanalysis printed, but for two labels: `objects` names an Object Table
  entry from 0x701 up a directory (`Directory (0x...)`; refsanalysis: `Directory/File`), and `schema -v` names a
  definition's first two values `definition_size` and `descriptor_offset` (refsanalysis: `descriptor_size`,
  `key_desc_size`).

  What to do: a script that read refsanalysis's output reads these labels instead ([migration](migration.md)).

- **refsanalysis.** It is in `archive/refsanalysis-1.14.0/`, with the forefst 1.14.0 it imports, and runs from there.

  What to do: run `python3 archive/refsanalysis-1.14.0/refsanalysis.py`.

- **`mlog` and `timeline`: `TABLE_REKEYED`.** On a volume upgraded to ReFS 3.14, a payload that rebuilds an old
  object's table with new keys is `TABLE_REKEYED`, where 1.14.2 said `DELETE` and listed its file as removed. Such a
  row takes the time of its other records, or none (then it is not on the timeline): the earlier times the rebuild
  writes back do not date it.

  What to do: read `TABLE_REKEYED` as no deletion; a script reads the class by name ([migration](migration.md)).

- **`mlog` and `timeline`: the time of a rename, a move or a deletion.** A row that carries no time of its own takes
  the time of the next log record's `$SI` update of the same object (`TimeSource` `next log record's $SI update`). On
  logs written by an Insider build this replaces the creation time 1.14.2 printed; on other logs the time stays or
  moves by less than a second, and some rows gain a time. Some lose one: a row whose next record updates another
  object (a directory's deletion, whose next record updates its parent) and an `UPDATE` row are not dated that way. A
  row whose record writes only a file's last USN and journal id is no longer dated by the journal id.

  What to do: read a row's `TimeSource` by name before citing its time ([migration](migration.md)).

- **`mlog --csv` and `timeline`: a rename or a move has no path.** A `RENAME`, `MOVE`, `MOVE_AND_RENAME` or
  `MOVE_OR_RENAME` row shows the old name and the OID of the directory that held it; its `PathToday` and
  `ParentPathToday` are empty, and `timeline` shows the bare old name. 1.14.2 printed the old name under that
  directory's path today, a path that named nothing. The new name and both directories are in `mlog --parse` (the
  row's detail) and in `mlog --json` (`Entries.Pairs`); this release does not carry them into the CSV or `timeline`.

  What to do: read the row in `mlog --json`, or join its `OID` to `files --csv`, where a directory's `ObjectRef` (its
  FileRef) is `OID:0x0`, for the directory's path today. A directory deleted since has no `files` row, the root is not a row (its path is `.`), and
  the path is the directory's path today, not at the time of the rename ([migration](migration.md)).

- **`mlog` and `timeline`: records past the log end.** Records an older log generation left past the log end, as after
  a power-off, are marked: a label on the `--parse` row, a `PastLogEnd` column in the CSV and JSON (present only when
  the log holds such records), a statement, and the end of `timeline`'s Event. They are out of the log's order and not
  part of the current log.

  What to do: read `PastLogEnd` by name, and do not order those rows with the current generation's
  ([migration](migration.md)).

- **`deleted` and `export deleted --carve`: carves that are now `metadata only`.** A deleted file whose only map was its
  `$DATA` row's key read as a cluster run is `metadata only`, where 1.14.2 carved it (zeros or other clusters): its
  carve, its `holes.json` entry and its manifest sizes go, and the counts drop.

  What to do: do not cite a carve 1.14.2 wrote for such a file; read the class by name ([migration](migration.md)).

- **`summary`, `fastsummary` and `integrity`: bit 0x8 of a Container Table root.** On a root page without a root
  descriptor there is no longer a `[WARN]` redundancy entry or a bootstrap note for bit 0x8, and `integrity`'s warning
  count drops by those entries.

  What to do: compare a warning count with 1.14.2's knowing that those entries are gone ([migration](migration.md)).

- **`details` on a directory or a system object: schema ids.** Each attribute type's header gives the schema ids its
  rows carry, read from each row (0x1f0 on a 3.14 directory's own row, where 1.14.2 printed 0x190), or none where its
  rows hold no table; in `--json`, `Schema` is a list.

  What to do: read `Schema` by name, as a list, and an entry's own `Schema` for that entry ([migration](migration.md)).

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

- **A metadata page below a table's root page is checked only on request.** Every command checks the root page of
  each table it reads against the digest recorded for it: the checkpoint's tables when it opens the volume, each
  object's when it reads the object. A page below a root is checked against its parent's digest only with
  `--verify-pages` (the pages the command reads) or `integrity --fullchecksums` (every page of every object B-tree).
  Without them an altered page below a root is read as found, unchecked.

  What to do: run `integrity --fullchecksums` once on the volume, or the command you report from with
  `--verify-pages`.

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

- **`deleted` does not say where a carve's clusters are now.** After a deletion, ReFS can give the file's clusters to
  other files. `export deleted --carve` says where they are: each carve's `Carve.RunsRead` in `recovery_manifest.json`
  lists the runs read, and `Carve.WhereNow` (and the recovery log's `clusters now:` line) says which live files'
  extents hold those clusters now. A carve whose clusters a live file holds is that file's bytes (for example
  change-journal records), unless they were never rewritten. A `carve` entry of the `deleted` listing does not say
  where those clusters lie now.

  What to do: take a carve's content from `export deleted --carve` and read `WhereNow` before citing it.

- **An earlier version of a live file is not carved.** When `deleted` finds an earlier row of a file that is still
  live (`RENAMED`, `SAME FILE, OTHER CREATION TIME`, `STILL PRESENT`), it offers no carve of that row's extent map and
  does not write the bytes the row holds inline; `extract` gives the live file's current content.

  The entry says so (`metadata + extent map, not carved` / `metadata + N B inline, not written`). For a map it says
  where the map's clusters are now: for example in the live file's extents, in another live file's (named), or in no
  live file's, where they may still hold the earlier version.

  What to do: where the entry says the clusters lie in no live file's extents, report the earlier version as not
  recovered by the tool, not as absent.

**USN journal and timestamps**

- **`mlog --id` and `timeline --id` are not measured for completeness.** They keep the log payloads whose records
  name the object by its table, its file id or one of its names. Whether that finds every payload that changed the
  object has not been measured against a known list of the operations made on a volume.

  What to do: read an `--id` result as the payloads found, not as the object's whole history; `mlog --parse` around
  the object's times shows the payloads next to them.

- **A file's journal pointer is checked per file only by `details`.** `usn --info`, `timeline` and `timestomp`
  compare the highest `LastUsn` the files hold with the journal's last record. A `LastUsn` inside the journal's range
  that names no record, or names another object's record, draws no warning there; `details` checks the record at the
  file's USN and says when it is another file's or missing. `files` lists the USN without that check.

  What to do: before citing a file's `LastUsn` as its last journal event, read it with `details`, or find that USN in
  `usn --csv` and check that the record's `ObjectRef` is the file's.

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
  `timeline` MLog row takes the latest time its log payload's records carry. So:
  - a payload can merge up to 15 redo blocks, and the row's time can belong to another operation of the same payload;
  - a record that rewrites a row without changing its times carries the row's earlier times: such a row is dated
    before rows the log holds ahead of it;
  - a time a program set forward is taken as the row's time;
  - a rename, a move or a deletion that embeds no time takes the time of the next log record's `$SI` update of the
    same object: on logs an Insider build wrote it is off by minutes or hours more often; a record that writes only part of a
    row (a file's inline bytes, its sizes) carries no time. Both outputs say so.

  What to do: do not date an operation from its MLog row alone; corroborate it with the file's `$SI` times or its USN
  records.
