# forefst.py internals

How `forefst.py` is built: the order in which a volume is read, the functions that do each step, the rule each one
follows and why, and where that rule comes from in the ReFS driver. It is written for a developer who changes the code
and for an examiner who wants to judge a result. What each command prints and how to call it is in the
[forefst reference](forefst.md); what changed in a release is in the [changelog](../changelog.md). refsanalysis 1.14.0,
the tool built during the thesis to analyse the structures and now archived, has [its own page](refsanalysis.md).

Function names below are the code's, and a documentation gate checks that each one still exists. Driver function names
(`ReadLatestCheckpoint`, `CmsRestarter::ForEachRedoInBlock`, ...) are the symbols of the `refs.sys` builds read
statically ([Driver builds](../methodology/driver_builds.md)); where a rule was read on some builds only, the text says
which.

## The shape of the code

- **One file, the Python standard library only** (Python 3.7 or later). `forefst.py` holds everything that reads a
  volume. The archived refsanalysis 1.14.0 (`archive/refsanalysis-1.14.0/`) imports the forefst 1.14.0 beside it and
  runs only with it; its views are the `structure` command (below).
- **Read-only.** `forefst` opens the image read-only and writes only the output files it is asked for.
  The archived `refsanalysis bootedit` (marked dangerous in its help) is the project's one command that can write to
  the image it is given, and only with `--inplace`; by default it writes a sparse copy.
- **One definition per rule.** A fact several commands need (which checkpoint copy is used, which superblock copy is
  read, what the exit code is) is computed by one function, listed in the single-source table of the verification
  harness; a gate fails when a second computation of the same fact appears (see the last section).
- **Findings go to one sink.** Every condition that should change the exit code is recorded with `_finding` (or one of
  the older registers `rc_escalate` reads), and the exit code is computed from that record, never from what a command
  happened to print.

## Reading a volume: `bootstrap`

`bootstrap` returns the volume view every command reads: the file, the partition start, the cluster size, the address
translator, the global roots, the object map, the version and the checkpoint list. Its steps, in order:

1. **Where the volume starts** (`find_refs_partition`): the first GPT Basic-Data partition whose boot sector carries
   the ReFS signature, or else the first one that can be read (step 2 then tests it). Without a GPT the volume's
   offset is given with `--partition-start` (0 for a bare volume image, the partition's offset on an MBR disk).
2. **The boot sector** (`boot_sector_copy`, `parse_vbr`): the primary sector when it passes its tests, otherwise a
   backup found at the end of the volume or before a container boundary, which is said and is a finding. The fields
   read are the cluster size, the version, the checksum selector and the container size.
3. **The superblock** (`parse_supb`): the copy the driver reads, and its checkpoint list. The driver keeps the first
   valid copy in slot order and lets a later valid copy replace it only when that copy's `+0x68` is strictly higher
   and the chosen copy is not the primary: a valid primary is always read, and of two valid backups the second is
   read only when its `+0x68` is higher. Reading a backup is a finding. The copies are compared on what they share
   (`_supb_payload` masks what each holds for itself: its own LCN, its self-checksum, the header clocks of its
   write), so copies that differ only there are redundancy, not divergence.
4. **The checkpoint** (`checkpoint_select`): the driver's rule, read in Windows 10 1803, Windows 11 24H2
   and the first, second and third Insider builds (`ReadLatestCheckpoint` with `ChooseCheckpointRecord`):
   - the copies are read in superblock slot order, a copy that fails validation is skipped, and a later copy replaces
     the chosen one only when its clock at `+0x60` is strictly greater; on a tie slot 0 stays chosen;
   - validation is the copy's own self-checksum, a root list that parses, and the record tests of the builds whose
     tests apply (an offset plus a length is summed as each build sums it, `_chkp_sum`: wrapping at 32 bits in Windows 10 1803
     and Windows 11 24H2; in 64 bits in the first Insider build);
   - roots 0xC, 7 and 8 are checked against the digests each copy records; a failure does not change the choice (the
     copy is read if it can be), and the output says what the Windows 11 24H2 driver's strict first pass would do.

   Every caller (`summary`, `deleted`, `structure chkp`, ...) gets its copy from this one function.
5. **The Container Table** (`container_table_copy`, `container_table_read`): root 7, or root 8 when root 7 fails, as
   the driver reads it; each row is checked once here for every reader, and overlapping or inconsistent rows are
   conditions of the view.
6. **The Object Table** (`object_table_copy`, `build_object_map`): root 0, or root 5, its second copy, when root 0's
   page cannot be read or does not match the digest the checkpoint copy in use records for it (a root whose address the
   Container Table cannot translate is not read, and is said to be unverifiable, named by its VLCN); then object id to root
   LCNs, with each object's root-page digest recorded, so that every later read of an object's root page is checked
   against it. A row is read through its own offsets, as refs.sys reads it (`object_row_block`): the LSN and the root
   reference at the offset the row's `+0x08` gives, the digest at the reference descriptor's offset byte.
7. **The checkpoint's other roots** (`_chkp_other_root_findings`): roots 1-4, 6 and 9-11, and root 5 when root 0 is
   read, each against the digest the checkpoint copy in use records for it (`_chkp_root_failures`, the test steps
   4-6 make of roots 0xC, 7, 8 and the two pairs). A page that does not match, or that cannot be verified (no
   reference, a checksum type the tool does not compute, a declared digest length the algorithm's digest does not
   have, or an address the Container Table cannot translate, which is then not read), is a condition of the view, and
   the table is read as it is; a second copy the tool does not read (root 5 while root 0 is read, root 9, the Schema
   Table's failover copy) is a redundancy condition instead (`system_table_findings`), as a backup copy's is. With
   steps 4-7 every root the
   checkpoint lists is checked when the volume is opened; a page below a root is checked against its parent's digest
   only with `--verify-pages` or `integrity --fullchecksums`.

**A new view.** The registers that describe one volume (its findings, its damaged pages, the superblock it fell
back to) are reset when its superblock is read (`_new_view`), before anything of the view is recorded, so a statement
about this volume never carries an earlier volume's state.

`structure` runs `validate_image` before each view too: a pre-flight check of the file itself (missing, a
directory, too small) and, without `--partition-start`, of what its first sectors hold (NTFS and BitLocker refused by
name, blank). When the
input is a bundle, its manifest applies to its own rehydrated image only (`_bundle_of`): another image the same run
reads, such as `files --cow-before`'s earlier image, keeps its own holes.

**Conditions of the view.** A condition that changes what every command reads — the volume read from a backup
boot sector or superblock, from a stale checkpoint copy, through overlapping containers — is said by `bootstrap` on
stderr, and every command exits 2. For the checkpoint pair, `_checkpoint_conditions` words every condition once, at
one of two levels: `view` (said through `_view_conditions`) or `redundancy`, a condition of a copy that is not read
(it fails its self-checksum, a root of it does not verify). `summary`, `fastsummary` and `integrity` list the
redundancy conditions and exit 2; the other commands keep their exit code, except one that reads that copy too:
`deleted`'s checkpoint comparison reads the other checkpoint copy, and states that copy's conditions
(`_copy_redundancy_conditions`).

`structure` shows the structures this chain reads, and the global and system tables, one per view: `cmd_structure`
takes the view from `STRUCTURE_VIEWS`, checks the image (`_st_validate_image`) and runs `_st_cmd_boot`,
`_st_cmd_supb`, `_st_cmd_chkp`, `_st_cmd_containers`, `_st_cmd_objects`, `_st_cmd_schema`, `_st_cmd_parentchild`,
`_st_cmd_allocators`, `_st_cmd_upcase` or `_st_cmd_oid30` (the `heat` view). These are refsanalysis 1.14.0's views,
their code kept as it was with each name prefixed `_st_`, but for the byte audits' corrections: in `boot` the +0x2A
byte, the +0x2B row, the flag texts and the checks refs.sys does not make; in `chkp` the page-header version; in
`containers` the flag 0x2000; the superblock's +0x68 as its generation and its self-descriptor length by its size; the
Schema Table definition's first two words as its size and the descriptor's offset. The bootstrap views read through
the functions above (`parse_vbr`, `parse_supb`, `checkpoint_select`, `container_table_read`); the table views through
`bootstrap`, the table walk (`walk_bplus`) and, for `allocators`, the allocator decoders (`alloc_decode_row`,
`alloc_row_counts`, `alloc_read_summary`, `alloc_capacity`; `summary`'s space line reads through the last two).
`_st_cmd_all` runs each view in a child process of this script, so that its section is what the view prints alone: the
per-run state (the damage list, the skip notes) would otherwise pass from one view to the next.

## Addresses: container translation (`Translator`)

Most addresses in ReFS metadata are virtual (VLCN). `Translator.tr` maps one to a physical cluster: the container
id is the VLCN shifted right by the bit length of the clusters-per-container value (the driver's
`GetContainerIdFromRealRange` adds one bit to the log2 width), the offset is the low bits, and the physical cluster
is the container's base from the Container Table plus that offset.

Container ids start at 2, so an address below the first container id is already physical. Roots 7 and 8 (the
Container Table and its copy) and 12 hold physical LCNs and are read without translation. An address past its
container's one range is read linearly from the container's start, though refs.sys refuses such an address, and is a
finding.

## Tables: the B+-tree walk

`walk_bplus` reads a table's root page and checks it against the digest the Object Table recorded for it
(`verify_object_root`), with the bytes already read: the object the caller names or, when the caller names none, the
object whose root LCNs these are (`_OBJ_ROOT_BY_LCNS`, filled with the digests by `build_object_map`), so a walk cannot
read an object's root page unchecked by leaving its name out; `_system_table_copy` tests each copy of a pair itself.
`_walk` then descends to the leaves.

- A root page that fails is a finding, and its object is kept for the view in `_OBJ_ROOT_FAILED`, so a verdict read
  from that table can say so: `security --audit` gives `UNDETERMINED` when the Security Descriptor Stream's root page
  (0x530) failed, and `usn --info` marks the journal's entry when the system metadata table's (0x520) did.
- A child page is checked against the digest its parent's reference carries when `--verify-pages` is given (it costs
  a hash per page, so it is opt-in).
- A page that cannot be read, carries no node signature, reads as all zeros or is not the page its reference names is
  recorded in the damage register (`_DamageList`, counted in distinct pages) and never read as an empty table: a
  count, a listing or a verdict over a table read in part says so and exits 2.

## Files: names, records, residency

A directory is a table. Its name rows (type 0x30) are read by `_parse_dir_entries`; `walk_directory_tree` walks the
whole tree for `files`, `summary` and the other listings, and `_analyze_dir_extents` resolves, for one directory,
every file's data: what `extract`, `export` and `recyclebin` read.

- **Identity.** A file's reference is `HomeOID:FileOrdinal`: the object id of the directory that created it (its home)
  and an ordinal within that home (`_entry_identity`). It does not change when the file is renamed or moved.
- **Record placement.** A name row either embeds the file's record or points to it: a hard link or a move to another
  directory splits the record out into a type-0x40 backing kept in the home directory. `_home_backings` reads a
  home's backings once; `_t40_record_tuple` is the one definition of what a backing says (sizes, last USN,
  security id, attributes, the reparse tag and target, its named streams). The facts of a split file come from its
  backing: the name row keeps copies of some of them (its size, for one) that the driver does not refresh on every
  update.
- **Data residency.** A file's bytes are either inline in its record or in extents (`_stream_data_form`, with
  `_resident_data_sizes` for the sizes): a property separate from record placement, so a split file can still
  keep its data inline in the backing. When a record's extent map is itself a nested node of its embedded attribute
  tree, `_embedded_data_extents` returns it only when it covers the record's whole allocation exactly, so a partial
  walk fails cleanly instead of returning part of a file.
- **The v3.4 key form.** A v3.4 volume keys a file's `$DATA` row without the instance marker later formats use, and
  a volume upgraded from 3.4 keeps that form on its old records; `_is_v34_data_key` is the one definition the
  readers of a `$DATA` row use.
- **Counting files, not names.** `_one_row_per_file` keeps a hard-linked file once, by its reference, wherever a
  count or a total is of files.
- **`IsMoved`** (`_is_moved`) is decided by a stated rule from the metadata — the record's reference, and whether
  the name sits in the directory that created the file — and refined by the change journal's moves where the journal
  can be read (`_journal_moves`). A case the metadata cannot decide (a hard-linked file's name outside its creation
  directory) is `undetermined`, never printed as true or false.
- **Volume facts.** `volume_information_fields` is the one decode of `$VOLUME_INFORMATION` (the volume's and the
  last driver's version stamps, the creation and last read-write mount times); `journal_state` gives the change
  journal's state in the three words `summary` uses (`Active`, `Inactive`, `unknown`).

## Content: extents, holes, never-written runs, integrity

`get_file_content` is the one cascade every content reader goes through: inline bytes, a snapshot-shared copy, an
inline extent map, or extents. Three rules decide what is read:

- **The read-time floor** (`_extent_never_read`): no cluster is read for a sparse hole (extent flag 0x20), for a run
  marked allocated but never written (non-zero flags without 0x10), or for VLCN 0. Those ranges come out as zeros. Reading a
  never-written run would return whatever another file left in those clusters.
- **Image holes** (`content_holes`): every producer of output bytes asks, through this one function, whether the
  clusters it is about to emit are stored as holes in the image file. Such bytes are a finding, worded with the
  cause left open: a sparse image keeps a file's own zeros the same way it keeps a range never captured. When the
  host cannot answer (no `SEEK_DATA`), `_hole_unchecked` says so once per run and records a finding. Each producer
  that reads clusters takes `_hole_mark()` (both registers, `_CONTENT_HOLES` and `_CONTENT_UNDET`) before it makes the
  bytes, so the writer sees an unchecked range as well as a hole (inline bytes come from the record and read no
  cluster); `_bulk_hole_finish` writes `holes.json` and counts the streams `--refuse-holes` withheld by cause.
- **Integrity streams** (`_verify_inline_integrity`): an integrity file's extent rows carry checksums of the volume's
  type (row flag 0x80, or 0x100; the row's declared size says how many bytes): one CRC-32C per cluster on a 4 KiB-cluster
  volume. Each checksummed cluster is read and compared. Clusters
  in rows without a CRC-32C are counted apart, by what the row says: never written (no data, nothing to verify) or
  written without a CRC-32C (not verified). A row that carries another checksum (`_extent_row_cksum_bytes`: 8 bytes per
  cluster with flag 0x100 alone, not seen on disk; 32 or 128 bytes per cluster on a volume of 64 KiB clusters, four CRC64 values or four
  SHA-256 digests, one per 16 KiB) is stepped over by its own declared size (`_extent_row_size`), and its clusters are
  counted as not verified, the size said. The rows are walked in key-index order through the same function
  extraction uses (`_extent_leaf_rows`), so a superseded row in the node is not read in place of the live one.

A large extent-mapped file is written by `_StreamedContent`, in file order and in batches, without being held in
memory; its bytes are those of the in-memory path.

## Journals: the change journal and the MLog

**The change journal** is the stream of the Change Journal object under OID 0x520 (`locate_change_journal`, which
names the object to `walk_bplus`, so the table's root page is verified before the entry is read from it).
`parse_usn_records` reads its ring of records. A record's USN, modulo the journal's allocated size, is its byte
offset in the stream; every genuine record satisfies it, and a record that breaks it is reported, never dropped. Bytes inside the written span that the image
stores as holes are a finding; ring space past the last record is not. Non-zero bytes in a `$J` that holds no record
are a recorded skip: with no record, nothing shows they are unwritten ring space rather than records that are gone.
`usn --info` reads the checkpoint's journal cursor from the copy `checkpoint_select` chooses (`_usn_checkpoint_cursor`:
the 32-byte area at +0x88 / +0x8C, {FirstUsn, NextUsn, wrap base, wrap size}) and counts the current journal's records
at or past NextUsn, the current journal being the first sequence of `_usn_journal_state` after a numbering restart
or a new id. `_usn_instance_lines` words that state by what the bytes show (two numberings, the id kept or new; a new
id with one numbering; files with an earlier id), never by a cause, since `createjournal` over the journal, a
`deletejournal` then `createjournal` and a restamp at a mount can leave the same bytes. `details` checks the record at
a file's USN with the records `_journal_moves` already reads for its `IsMoved` line (its rows to check;
`_usn_record_text`, `_usn_record_doc`): the file's own, another file's (after a restart a USN can name another file's record), or none.

**The MLog** is found where the driver finds it (`get_mlog_info`, after `InitializeVolumeRedoLog`): the row with key
1 of the Logfile Information Table, opened as the failover pair of OID 0xA and 0x9. Of its two control copies,
`mlog_control_copies` uses one whose own integrity value verifies, as `LogCoreReadControlArea` does. A record belongs
to this volume's log when its header carries the volume's signature and the control area's UUID; a record of an
earlier log left on the disk is shown only by `mlog --earlier-logs`.

The log is read in three layers. A log payload holds a chain of merged redo
blocks (`iter_redo_blocks`, after `CmsRestarter::ForEachBlockInMergedBlock`); each block's records are budgeted by
the block header's total size (`CmsRestarter::ForEachRedoInBlock`); and each record's opcode is dispatched by the
table of the volume's version (`PerformRedo`'s tables, 44 values on 3.14, 29 on 3.4). Each record carries an 8-byte
integrity value, recomputed as the driver does before replay. A control-area record found inside the data area is
not read as redo. Log payloads, transactions and rows are counted apart (`Log payloads: N; transactions: M; rows:
R`): a payload can hold more than one merged block, and a row is one operation, made of one or more transactions.

An LSN is a generation (high 32 bits) and a block offset (low 32 bits). The generation goes up by one when the
offset wraps to the start of the data area, and when a log is begun to follow an earlier one, keeping the offset
(`MlLogOpenLog`, read on Windows 11 24H2).

`mlog_tail_check` compares the tail of this log (its newest record plus that record's length) with the log end of the
control area: the forward distance between their offsets, modulo the area's blocks, is the number of 4 KiB log blocks
whose records are missing. It is exact while a record of the log is in the area, since a whole lap would have
overwritten that record's block.

When the area holds no record of the log and the log end says records were written (past block 1 of the first
generation), there is nothing to count from: that is a finding of its own, the records below the log end missing and
their number not known. Every test volume holds records of its
own log, so none is in that state. `_mlog_missing_why` words what the image says of the
blocks (written, an image hole, a range a bundle does not carry) for both statements.

A record names the table it changes by its key path, whose first component is the table's object id; its `+0x18` and
`+0x20` are the volume's virtual and allocator clocks when the record was added, not a handle.

`mlog --parse`, `--csv` and `--json` list **log rows**, one per operation. The payloads are put in the log's order
by their log positions (`_mlog_log_positions`, `mlog_payload_positions`), and the transactions are fed one at a
time to the rule (`_MlogRowRule`): a transaction that changes a name starts a row, one that changes none joins the
row before it by its time and its directories, and a row ends where a generation begins or records are missing.
`_mlog_rows_iter` makes the rows as a stream that holds the open row only; `mlog_rows` is its list form
(`_mlog_group_rows`) with the order of times added (`mlog_time_order`: the longest run of dated rows whose times go
forward; a row outside it is behind or ahead, and gets the two times around it). A row's action is named from the
records it holds (`classify_mlog_transaction`): a rename or move is the change one file's own records pair, and
records whose opcode dispatches no handler (0x12 and 0x15) do not decide the class. A transaction's time is the
latest its records carry (`_mlog_extract_timestamp`: the latest of a `$SI` update's or an inserted row's times, a
row update's volume-information write time first); a row's time is one of its own transactions' (`mlog_time_source`
names which), never one taken from another row. `_mlog_resolve_txn` gives a row its name, its directories and its
paths today, and `_mlog_row` its columns (`MLOG_CSV_COLUMNS`).
`summary`'s MLog section is built by `mlog`'s own functions (`mlog_summary`, `_print_mlog_section`), so the two state
the same facts. `mlog --json` reads the log in three passes joined by record offset (the rows, the records, the rows
again), each as a stream, so memory does not grow with the log: that assumes the source does not change between
them, which holds for an image file and would have to be checked by a reader of a live volume. When the log cannot
be streamed in its own order (a block that does not carry the expected log position), the payloads are held and the
list form is used; the document is the same.

## Comparing two images: `files --cow-before`

`cow_compare` compares this image's tree with an earlier image of the same volume (refused, exit 1, when the
superblock's volume GUID differs: `_view_volume_guid`), object by object (`_cow_objects`: a hard-linked file's names
folded into its one object); a walk that recorded damage or skipped a directory makes the comparison partial, and it
says so.

## Deleted data: `deleted` and the carve

`cmd_deleted` reads four sources and labels every entry with what decided it:

- **The Trash table** (OID 0xD): raw rows of objects deleted and not yet reclaimed (`_scan_trash_table`); a row's
  key is the object's own reference.
- **The checkpoint comparison**: the tree of the copy in use against the tree of the other checkpoint copy, object by
  object by reference, at any depth (`_tree_objects`). The other copy is the previous one, or the newer one when the
  newest copy is not the one read; its own conditions are stated, since the comparison reads it.
- **The slack scan** (`_scan_page_slack`): deleting a row removes its slot from the page's offset array and leaves
  its bytes, until a later copy-on-write rewrites the page; the scan finds the name rows that no slot references and
  that validate as rows (`_row_span_end` bounds each by its own size). `--no-slack` skips it.
- **The old-page scan** (`--full`): metadata pages the live tree no longer references, over the whole volume.

Each row found is checked against the live tree (`_LiveIndex`, built once by `_build_live_identity`) by its identity
before it is given its status (`_classify_remnants`: one entry per name, creation time and kind, every copy kept;
the rows of a live file found in a page of its own directory and those found in another directory's page are two
entries). The entries of files that still exist are dropped from every output after the classification, unless
`--with-live` is given, and counted (`_not_listed_line`; the export's manifest carries the counts).

What content can be had back is one code per entry (`_deleted_recoverability`), with one sentence of fixed words
(`_RECOVER_LABEL`) and one word (`_CONTENT_OF`: `exact`, `best-effort`, `none`, `not-applicable`). Three checks
feed it:

- the wholeness check of a row that holds bytes (`_row_not_whole`, run by the slack scan on each row and each
  type-0x40 backing): another listed row begins inside its span, or a run of 80 zero bytes or more begins exactly
  at a 4 KiB block start of its page;
- where the clusters a row names are now (`_live_map_check` against `_LiveClusterIndex`): all in live files'
  extents gives `none` and no carve;
- an earlier version (`_mark_earlier_versions`): among the rows and copies of one deleted file, every row older
  than the latest modification time found says so.

`_remnant_identity` gives a row's reference:

- a directory's own OID;
- a split row's home and ordinal;
- an embedded row's reference from the journal record its last USN names (`_journal_ref_lookup`: an embedded row holds
  no home of its own, and a page can hold another directory's rows);
- else, as a candidate only, the page's owner and the row's ordinal.

`_show_entries` prints the table of statuses first, then each entry (`_entry_block`, `_present_line`).
`--earlier-volumes` shows only the rows of pages another ReFS volume left on the disk, at the address the page itself
names (`_earlier_volumes_view`, `_page_at_own_address`); the old-page scan does not read clusters the image stores as
holes (`_scan_hole_clusters`).

A carve (`export deleted --carve`) is planned once per remnant (`_carve_plan`, kept on the entry by
`_entry_carve_plan`) and made by `_carve_extent_backed`: never-written runs are zero-filled, clusters whose row
carries a CRC-32C are checked, a live file's earlier extent map is not carved (its clusters can hold the live file's
data), and a refused carve states its reason. Which live file holds a cluster comes from `_LiveClusterIndex` (every
live stream's clusters, by holder), with each run cut at container boundaries by `_plcn_pieces`. The index is built
once per run, when the first entry needs it, and it is the run's own reading: a page of the live files it cannot
read is counted as the run's damage (exit 2) and said in the reason of each row it bears on.

## Findings and exit codes

- `_finding(kind, text)` records a finding for the run (the exit code) and for the current volume view (a statement
  about this volume never borrows an earlier view's findings). `_skip_note` records a unit of work skipped, with what
  was skipped and why; `_DamageList` holds the pages that could not be read.
- `rc_escalate` is the one exit rule, in both tools, over one list of registers (`_escalation_registers`, read also by
  `integrity`'s verdict and by the text that names the findings): a command that would exit 0 exits 2 when the run recorded a
  finding or skipped work it reports as complete. A usage error, an unreadable input or an output that could not be
  written is 1; a write that failed while the command went on is 2.
- A *held reading* (`_held_reading`) is one that only uses what it reads for a value another command states; its
  findings are kept apart, so that they are not said twice.
- A decode is reused (one decoded home tree per walk) only when `_run_state_mark`, taken before and after it, shows it
  recorded nothing: a decode that met damage is redone, so its findings are recorded each time.

## Output forms

- **One form per kind of value.** A time is `ft_iso` (UTC, seven fraction digits, ISO 8601, so it sorts as text);
  an identifier, LCN, offset or flag word is `hexid` (lower-case hex, unpadded); a flag word is `flag_text` in text
  (`0x20 (Archive|Directory)`) and two fields in CSV and JSON (`flag_cells`: the names, the hex; a bit with no name
  is written as its hex, never dropped); a reparse tag likewise (`reparse_tag_cells`); a list of names in one CSV
  cell is `csv_list_cell` (escaped, so it splits back); an absent value is null in JSON (`json_null`); an ACE is
  `ace_text` in text and `_ace_machine` in machine outputs; a USN source is `usn_source_text`. A byte count in text
  is `bytes_text`; a count and its noun are `count_noun`, which writes the noun in the number the count takes
  (`1 file`, `2 files`), at every site whose count can be 1; a value that is not a number (`None`, a `?` placeholder)
  is written as it is, with the plural.
- **Names.** `out_key` (and `out_keys`, recursively) maps an internal key to its output name: a command's own
  overrides first, then the `files` column names, then one rule for the rest; two keys that would take one name are
  a defect, raised. **Values.** `machine_forms` writes identifiers, LCNs, offsets, flag words, tags and hashes as
  lower-case hex strings in JSON, a flag word with its names beside it.
- **Files.** A machine-output file is written under `FILE.partial` and renamed when complete (`_PartialFile`): no
  file under the asked name is ever incomplete, and a failed write names the file.
- **One builder per document.** `summary_document` builds `summary`'s and `fastsummary`'s document;
  `_parse_security_descriptor` is the one parser of a security descriptor, for `security` and
  `files` alike; `read_bundle_manifest` and `bundle_manifest_document` are a bundle manifest's one reader and writer.
- **Arguments.** `_parse_args` takes the options; a word a command does not take is a usage error
  (`_stray_argument`, exit 1), never ignored.
- **The last write.** Text small enough to stay in the output buffer fails only when it is flushed at exit; the
  flush is done inside the handlers (`_exit_flushed`, `_flush_stdout`), so a full disk ends with the error line and
  exit 1, not a silent exit 0; a reader that closes the pipe early (`| head`) leaves the command's own exit code.

## The rules behind the code: static analysis

| Tool function | Driver behaviour it follows | Read on |
|---|---|---|
| `checkpoint_select` | `ReadLatestCheckpoint`, `ChooseCheckpointRecord<0>`: slot order, skip a failing copy, switch only on a strictly greater `+0x60` | Windows 10 1803, Windows 11 24H2, an Insider build |
| `parse_supb` | `CmsVolume::ReadSuperBlock`, `ChooseSuperBlock`: the first valid copy, replaced only by a later one with a strictly higher `+0x68` when the chosen copy is not the primary | Windows 10 1803, Windows 11 24H2, an Insider build |
| `Translator` | `GetContainerIdFromRealRange`, `IsValidContainerLcn` | — |
| `_system_table_copy` | `MsCreateDurableFailoverTableObject`: both object records of a pair looked up, neither copy a primary | Windows 11 24H2 |
| `iter_redo_blocks` and the record budget | `CmsRestarter::ForEachBlockInMergedBlock`, `CmsRestarter::ForEachRedoInBlock` | — |
| the opcode tables | `PerformRedo`'s dispatch | Windows 10 1803, Windows 11 24H2, the first to fourth Insider builds |
| `mlog_tail_check` | `MlLogOpenLog` (a log begun after another), the wrap of the data area | Windows 11 24H2 |
| `_parse_si_full` (`$SI+0x70`, the link count) | `RefsConvertToStandardInfoLinkCount` | — |

Each rule is a row of the project's claim register, with its static and on-disk evidence and, where the table says
"—", the builds it was read on; the corrections to the register are its errata (both are in the repository's
`analysis/` directory).

## How the rules are kept single

The verification harness (`analysis/verification/`) runs, besides the test suite and the golden outputs (a fixed set of
commands on a tier of the corpus, and every form of every command on a few small images):

- `check_single_source.py`: each computed fact of the single-source table has exactly one definition, and no
  checkpoint clock is read, compared or sorted outside `checkpoint_select` (a few display sites are listed by name).
- `check_finding_reachability.py`: no failure counter is only printed; each one reaches the exit code.
- `check_content_hole_coverage.py`: every producer of output bytes goes through `content_holes`.
- `lint_silent_skips.py`: no exception handler drops work without recording it, beyond a pinned inventory.
- `longitudinal.py`: the tools of every tagged release (kept with their hashes, checked against the public
  repository) and the development tools are run on the public samples; every output change since the last tag must
  be announced by a row of `output_changes.tsv` that points to its changelog or migration entry, and every row
  must match a change.

## Changes in 1.15.0 that change how a result is reached

| What | Where | Why |
|---|---|---|
| `deleted`: one word (`Content`) and one sentence (`ContentReason`) per entry replace the two columns that graded it | `_deleted_recoverability`, `_RECOVER_LABEL`, `_CONTENT_OF`, `_content_words` | two columns said one thing in two vocabularies |
| A deleted row whose clusters are all in live files' extents is `none` and is not carved; the export's manifest keeps the row and names the files | `_live_map_check`, `_LiveClusterIndex`, `_carve_plan`, `_carve_log_lines` | in our tests every carve of such a row held the live files' bytes |
| The index of the live files' clusters is the run's reading: what it cannot read gives exit 2, whichever entry asked for it first | `_build_live_cluster_index`, `cmd_deleted` | a row's `Content` rests on it |
| Bytes held in a row are `exact` only when the row passes the wholeness check | `_row_not_whole`, `_scan_page_slack`, `_scan_page_slack_t40` | a row in free space carries no checksum; in our tests three rows given as exact held bytes that were not the file's, each with zeros at a block start of its page |
| The older rows of one deleted file say they are an earlier version | `_mark_earlier_versions` | each row holds the bytes it held, and nothing said which was the last |
| The rows of files that still exist are left out of every output unless `--with-live` is given, and counted | `cmd_deleted`, `_not_listed_line` | most rows found are older copies of live files' rows |
| A live file's rows are split by place; a row found in a page of a directory the file is not in reads `live under another name or place` | `_classify_remnants` | the old name of a moved file read `still present` |
| The value length of an index node's separator rows is learnt from every listed row, the one without a key included | `_scan_page_slack` | on a node whose only listed row has no key, old separator rows were listed as files |
| A row of a directory that is gone has no path; `FoundInTable` gives the page's table | `_classify_remnants`, `_entry_block` | the made-up folder name read as a path |
| `mlog` and `timeline` list one row per operation: the log's transactions that belong together, read in the order of the log positions | `_MlogRowRule`, `_mlog_rows_iter`, `mlog_rows`, `_mlog_log_positions` | a row per log payload cut an operation at a payload's end and joined the operations one payload held; block order is not the log's order after a power-off or on a wrapped log |
| A row's time is a time its own records carry; a rename or a move takes the time of the updates that follow it in its row, a deletion has none, and no time is taken from another row | `_MlogRowRule`, `mlog_time_source` | the time of the next log record's update could be another object's or another operation's |
| A row whose time is behind or ahead of the log's order of times says so and gives the two times around it; so does a row without a time | `mlog_time_order`, `_mlog_row` | a record that rewrites a row keeps its earlier times, and a program can set a time forward: read alone, such a time dated the operation wrongly |
| `timeline` lists every log row; a row without a time, behind or ahead is placed by the log's order; a time earlier than the volume's creation is shown and marked | `cmd_timeline`, `_tl_placed_text`, `MLOG_BEFORE_VOLUME_LABEL` | rows without a time were left out, and an old time was hidden: it is what the records carry |
| A log payload's chain of merged redo blocks has no fixed count | `iter_redo_blocks` | the driver's walker has none; "up to 15" was the longest chain seen when it was written |
| Of several backings of one file ordinal in its home directory's tree, the one whose key names the home is taken; with several and none keyed to the home, none (the first one walked was taken) | `_home_streams`, `_home_pick` | the first one walked could be another object's; no test volume holds two backings of one ordinal |

## Changes in 1.14.3 that change how a result is reached

| What | Where | Why |
|---|---|---|
| `details` looks up the change journal's record at a file's USN and says when it is another file's or none (text; `USNRecord` in JSON) | `_journal_moves` (the rows to check), `_usn_record_text`, `_usn_record_doc` | after a journal's numbering restarted, a file's USN can name another file's record; the records were already read for `IsMoved` |
| The journal statements, the `IsMoved` line and the finding's kind worded by what the bytes show | `_usn_instance_lines`, `_journal_moves`, `_usn_instance_report` | "re-created" named a cause the bytes do not show: a restamp at a mount and `createjournal` over the journal leave a restart too |
| `usn --json` no longer reports the four 8-byte reads at the start of the `$Max` value and their slice's size | `parse_usn_journal_metadata` | the reads straddled the `$Max` fields (its parameters start at `+0x0c`, after the 12-byte header), so the numbers meant nothing |
| `structure containers` reads the compression flags word (`+0xe0`): bit 1 prints `Compression: disabled`, bit 0 marks the chunk size as the volume's default | `_st_ct_policy`, `_st_cmd_containers` | the label followed a zero chunk size, not the flag the driver keeps; a disabled compression read as format none |
| `details` adds the lowest record's USN when a file's USN with no record lies below it (`BelowLowestSurviving` in JSON) | `_journal_moves`, `_usn_record_text`, `_usn_record_doc` | on a wrapped journal the ring has overwritten what lay there; the note gives the number, not a cause |
| Each carve records the runs it read, where its clusters are now (the live-cluster index of Q-B, built once per run) and the reading that gave its map when it is the last resort | `_carve_extent_backed` (the account's runs read and map reading), `_decode_holder_extents` (its reading out), `_carve_plan`, `_emit` (where the clusters are now), `_carve_log_lines` | the auditor: a carve's clusters can be a live file's now, and the export gave counts, not addresses; the last-resort reading read like any other |
| The MLog gap statement reads the record after each run: when its previous-record field (`+0x30`) names a block inside the run, it says a record was written there | `mlog_interior_check` | a block that reads as zeros cannot tell a lost record from a block never written; the next record's own link can |
| The closing warning when every unread page is a failed copy's whose second copy was read in full | `reparse_index_walk`, `_WALK_DAMAGE_COVERED`, `_walk_damage_summary` | the listing is then complete, though a page of the volume failed (exit 2) |
| The note on a ReFS 3.7-3.10 volume and the opcode-table comment say what those drivers dispatch | `cmd_mlog`, `_redo_ops_for_version` | their dispatch was read: the 3.14 table's operations up to 0x23 (Windows 11 21H2) or 0x29 (22H2, 23H2), a few under other names, and 0x17 replayed where 3.14 refuses it |
| No extent map is read from an attribute key: the marker scan (a 0x80000002 marker, then a u32 read as a VLCN and a u64 read as a cluster count) is removed | `_find_extents_in_subrecord`, `_parse_extents_from_type40`, `_decode_holder_extents` | the marker opens a multi-instance attribute's key (marker, type, sub-stream id), so the scan read the type as a cluster address and the sub-stream id as a run length; the carve read zeros or other clusters; such a file is now metadata only |
| A transaction that destroys an object's table and opens and fills it again at the same place is `TABLE_REKEYED`, not `DELETE`, and its file is not named as removed | `_redo_rebuilt_tables`, `_mlog_entry_changes`, `classify_mlog_transaction`, `_mlog_resolve_txn` | refs.sys rebuilds an upgraded volume's old object this way (`RekeyEmbeddedTable`) when a writable mount opens it: the object stays, with new keys and a new schema id |
| An UpdateDataWithRoot (0x04) record with a second value is read as a write at that offset of the `$SI`, and gives only the time slots its bytes cover | `_mlog_extract_timestamp` | refs.sys reads value 1 as the offset in the table's root data; the 16-byte write of a file's last USN and journal id at `$SI` `+0x40` was read from offset 0, so the journal id dated the row |
| Records an older log generation left past the log end are marked, not dropped | `mlog_past_end`, `MLOG_PAST_END_LABEL`, `_mlog_row` | after a power-off a mount began a generation below the last one's records, which then followed the current log's rows in block order as ordinary rows; a wrapped log's previous lap is in order and is not marked |
| A TABLE_REKEYED row is not dated by the records that write earlier data back | `_mlog_entry_changes`, `_redo_place`, `_mlog_resolve_txn` | the rebuild writes the object's `$SI` root data back unchanged, so the row took the object's old time; measured against the labs' step logs, no row is dated outside its conversion window now |
| `timeline` marks the MLog rows left past the log end as `mlog` does | `cmd_timeline`, `mlog_past_end`, `MLOG_PAST_END_LABEL` | one piece of information in one form: `timeline` showed those rows unmarked |
| `details` reads each row's schema id from the table descriptor its value starts with | `_embedded_schema_id`, `cmd_oid_detail`, `_print_oid_detail` | the label was made from the attribute type, so it was wrong on every directory formatted at 3.7 or later, on every name and backing row, and on every system table |
| Bit 0x8 of a Container Table root's descriptor is read only on a page that carries a descriptor (its size, the u16 at page `+0x54`, is 0x28) | `_root_flag_bit`, `_system_table_copy` | a root page without a descriptor holds other bytes at `+0x58`: on an image whose checkpoint names pages that an older write left, the bit was read from those bytes |
| A path-less row's value 0 gives a name only in the `$OBJ_LINK` and named-stream key forms; a stream's name does not name the row | `parse_mlog_deep_record`, `_mlog_resolve_txn`, `cmd_mlog` | a scan took the first two printable UTF-16 units of any value: another key form printed as a name, and a stream's name was joined to its directory |
| `--earlier-logs`: an earlier volume's directories, its root included, are `<earlier volume 0x…>` | `_mlog_path_today`, `_mlog_resolve_txn`, `cmd_mlog`, `cmd_timeline` | user OIDs are issued again on a new volume, and its root is the new volume's |
| A rename-class row that shows a removed name has no path today | `_mlog_resolve_txn` | that name names nothing after the change; the row's Name and TableOID stay the old entry's |
| A row whose records change only system tables has no path today | `_mlog_resolve_txn` | a system table's entry (the change journal, `File System Metadata`) is not in the live tree; its bare name read as an entry of the root; Name and label stay |
| `usn`'s activity summary counts objects by FileRef (each record's home OID and ordinal), with the names their records carry | `_usn_stats` | keyed by name, it merged files that shared a name and split a renamed or hard-linked file |
| A type-0x40 backing looked up outside the file's home directory must carry the file's home in its key (`+0x10`) | `fetch_t40_backing` (`home`), `ea_record`, `details` | the lookup matched the ordinal only, so outside the home directory it could return another file's backing |
| An FS Metadata file's FileRef is read with `embedded_record_ref` and printed (`parentchild -v`) and given (`summary --json`, `fastsummary --json`) | `fs_metadata_read`, `_st_fs_meta_child_text` | its ordinal alone, printed as "file id" until 1.14.2, named no object: as an id, 0x501 is another object's OID |

## Changes in 1.14.2 that change how a result is reached

| What | Where | Why |
|---|---|---|
| `extract`'s target read as an id when it reads as one, as `details`' since 1.14.1 | `_ID_TARGET` (the pattern), `cmd_extract` | `extract 0x819:0xd` was read as `name:stream`, and answered that no file `0x819` exists |
| Blocks without a record inside the volume's log are a finding; `mlog --stats` counts them | `mlog_interior_check`, `MLogSplit.own` | `mlog_tail_check` covers the newest record to the log end only: with 4,096 of its 4,824 blocks zeroed below the newest record (a planted test) a log read clean |
| The boot sector's checksum selector is the byte `+0x2a` | `volume_checksum_type`, `parse_vbr`, `_st_cmd_boot` | refs.sys reads the byte; the tool read a u16 with `+0x2b` |
| The checkpoint's page-header version is the byte `+0x04` | `_st_cmd_chkp` | refs.sys tests the byte; the tool showed a u32 |
| A page's volume signature of 0 is a mismatch; its version byte is tested; an MLog block gets none of the page header's tests and is counted apart | `_check_page` (`_PAGE_HEADER_SIGS`) | refs.sys requires the signature it computes, never 0, and the version 2; an MLog block has another header (`+0x04` the signature, `+0x0c` 0x1000) |
| An Object Table row read through its own offsets | `object_row_block` (for `build_object_map`, `verify_page_references`) | refs.sys locates the LSN and the reference by the row's `+0x08` and the digest by the descriptor's offset byte; the tool read fixed offsets (the same on every test volume) |
| The reparse index read as the pair it is; a directory's row named `<oid>:0x0` | `reparse_index_walk` (for `_parse_reparse_index`, `walk_directory_tree`, the summaries' count), `_parse_reparse_index`, `cmd_reparse` (its title and total line name the copy read), `cmd_fastsummary` (the summaries' count names the copy) | refs.sys enumerates `0x540` unless it fails, then `0x541`; a directory's file reference is {0, its own OID} |
| `$VOLUME_INFORMATION`'s `+0x84` and `+0xb0` decoded | `volume_information_fields` | for `summary`'s Volume Detail: the flags word, and the checksum type an upgrade writes |
| A remnant's extent node whose header does not validate and whose `+0x0d` carries bit 0x8: its index words read as (row offset, key distance), a row kept when its file VCN is the distance plus the node's `+0x18`; run last, only where no other reading gave a map | `_parse_inline_holder_extents(..., distances=True)`, called at the end of `_decode_holder_extents` | the upper half of such a node's index word is the key's distance from the node's base, not 0xffff, so the 0xffff scan found no row |
| The salvage row scan also takes the rows a valid leaf header lists | `parse_resident_btree_rows(..., salvage=True)` | the backward scan stops at the first index word whose upper half is not 0xffff, and a zero entry word at the end stopped it before listed rows |

## Changes in 1.14.1 that change how a result is reached

| What | Where | Why |
|---|---|---|
| A redo record is dated only where its value's form holds a time: an UpdateRow of a whole row by its key (the volume-information row, a name row's record or a directory's own row, an index entry), an inserted row at the record offsets only when it holds a record | `_mlog_extract_timestamp`, `_mlog_row_key_type` | a three-value UpdateRow writes part of a row (`RedoUpdateRow` passes its third value to `UpdateInIndex` as the offset in the row), and the fixed-offset fallback read a file's inline bytes as a time |
| `details`' target read as an id when it reads as one, as a path from the root otherwise | `_ID_TARGET` (the pattern), the `details` branch of `main` | a FileRef was refused, and a path without its leading slash, which `extract` takes |
| `usn --id` filters the records shown and exported, not those the journal's state is checked over | `cmd_usn` | the state (a re-creation, records missing) is a fact of the whole journal |
| `mlog --id` / `timeline --id` keep the rows whose records name the object: its table; a file's rows keyed by its file ordinal in its home directory, or one of its names (from the live tree and its journal records) in a directory that held it | `mlog_id_matcher`, `mlog_id_setup` (a held reading: what it meets is not the run's), `_mlog_record_keys` | a record names a directory's table and, in it, a row: never the file itself |
| `export recyclebin` reads each payload's named streams as `export ads` reads one, and counts a recycled folder's files | `cmd_export_recyclebin` | the streams were not written; a folder's files keep their own names, which the `$R` rule does not take |

## Changes in 1.14.0 that change how a result is reached

| What | Where | Why |
|---|---|---|
| One checkpoint selection for every command | `checkpoint_select` | the copies were ranked by more than one rule; now the driver's rule, once |
| The MLog's missing records counted in log blocks across generations | `mlog_tail_check` | a generation is not a lap: it also goes up when a log is begun anew at the same offset |
| A log with no record left is a finding, not "none missing" | `mlog_tail_check` | with no record the count started at the log start, which equals the log end on most volumes |
| Every walk verifies its object's root page | `walk_bplus`, `_OBJ_ROOT_BY_LCNS` | a walk that did not name its object read the root page unchecked: `files` printed an altered security entry |
| A split file's snapshots read from its backing record | `_t40_record_tuple`, `_split_snapshot_entry` | the driver keeps a hard-linked or moved file's snapshot rows in its backing; `snapshots` and `SnapshotCount` skipped them |
| A per-object bundle is refused as a volume | `_bundle_open`, `_bundle_per_object` | it holds each object's pages without their addresses and read back as a volume of 0 objects |
| The checkpoint's other root tables checked when the volume is opened | `_chkp_other_root_findings` | roots 1-4, 6, 9-11 and the Object Table's second copy were read without the check: an altered allocator root page went unnamed |
| A split file's record handed to every reader | `_analyze_dir_extents` (both branches) | `extract` read the name row, which holds no data rows: integrity was not verified and a split symlink's target not named |
| The checkpoint comparison names the newer copy and states the compared copy's conditions | `cmd_deleted`, `_copy_redundancy_conditions` | the comparison reads that copy |
| `structure chkp --verify` checks every checkpoint copy's self-checksum | `_st_cmd_chkp` (refsanalysis 1.14.0's `cmd_chkp`) | a damaged copy not decoded went unsaid |
| Clusters without a CRC-32C counted by what their row says | `_verify_inline_integrity` | they are never-written runs, not unverified data |

The [changelog](../changelog.md) lists every change of the release, with the outputs it moved.
