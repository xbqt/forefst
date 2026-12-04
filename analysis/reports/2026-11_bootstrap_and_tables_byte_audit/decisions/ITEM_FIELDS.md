# The decision items' added fields: structure, impact level, records, docs, evidence

Written 2026-11-29 on the maintainer's word of the same day: for each item "add clearly the structure related", "the
reference documentation" besides the master, "when it is possible or needed to consolidate, analyze deeper", "a space
for the auditor", and "a level of impact for each element (related to the whole knowledge and tools)". These fields do
not change the items' own text (`DECISIONS.md`, `DECISIONS_TABLES.md`); `build_decisions_html.py` shows them in each
item's card. **Nothing in the reference, the register, the docs or the tools has been changed.**

> **Reviewed** (11:08:11-11:33:18Z) by an independent reader: `REVIEW_OF_ITEM_FIELDS.md`, 50 findings (6 wrong, 35
> imprecise, 9 notes). Each was checked against its source and applied (by 11:40:19Z): five impact levels raised by the rule
> (2.2, 2.8-2.11, 4.6, B1, R7), the rule's examples written out; seven evidence states corrected (5.2's, 6.4's, 8.3's
> and A2's next steps named; 8.5, 8.8, S1, R8 to Consolidate, O7 to Analyse deeper, R1 to Settled); the docs and record lines
> it found added, marked (new). Three errors were in the reports' own text and are corrected there: `bootedit read` (a
> refsanalysis command) named as a forefst output (`DECISIONS.md` :67, 2.9), 8.8's "two readings" (the lead's alone),
> R1's register column. The copy before: `ITEM_FIELDS.md.before_review`.
>
> **After the auditor's review** (2026-11-29; before: `ITEM_FIELDS.md.before_auditor_review`): fields for the five new
> items (3.6, 4.7, 4.8, 9.1, DA1); states changed by the new measurements -- 4.5 to Consolidate (its writer rule one
> reading), 5.2 to Consolidate (the value settled, the writer not read), 8.4 and 8.5 kept Consolidate with their new
> evidence, B5 to Settled, A4 and A7 to Analyse deeper; 4.5's level raised to Medium (the field decoded). The review of
> these changes (`REVIEW_OF_AUDITOR_CHANGES.md`, 35 findings) was checked against its sources and applied (before:
> `ITEM_FIELDS.md.before_changes_review`). The docs lines of the new items were found by search (`rg` over `forefstdev/docs`
> for each field), not by `gather_docs_impact.py`.

> **Round 2** (2026-11-29 evening; before: `ITEM_FIELDS.md.before_round2`): the evidence state of every "Consolidate"
> and "Analyse deeper" item after its named step (`../consolidation/`); fields for the new items 3.7 and 7.1 (and the new
> tables' items in `DECISIONS_TABLES.md`); and a new field, **Website text**, on every item that changes a docs page: the
> wording the site's page would take under the maintainer's rule of 2026-11-29 -- the rule and its known exceptions in
> words, no counts, image names or build lists, which stay in the master, the register, the errata and the reports.
> The round-2 changes had two independent reviews: `REVIEW_OF_ROUND2.md` (35 findings, all applied:
> `REVIEW_OF_ROUND2_APPLIED.md`; before: `*.before_review_round2`) and `REVIEW_OF_ROUND2_FOLLOWUP.md` of the edits after
> it (25 findings, all applied; before: `*.before_followup`); each finding checked at its source first.
>
> **Round 2b and the auditor's review of it** (2026-11-30): the completions of 2026-11-30 (`REVIEW_OF_COMPLETION.md`, 25
> findings, all applied: `REVIEW_OF_COMPLETION_APPLIED.md`; before: `*.before_completion`, `*.before_review_completion`); then
> the auditor's round-2b review (`../auditor/review_1142/round2b/`; our answers `../auditor/review_1142/ANSWERS_ROUND2B.md`):
> 7.1 withdrawn (free-area bytes), the embedded figures restated by class, his wording points applied (before:
> `*.before_round2b`; the builder's before-copy already held the merge of his notes -- the copy without it is
> `build_decisions_html.py.before_review_completion`); and an independent review of those answers
> (`REVIEW_OF_ROUND2B_ANSWERS.md`, 20 findings, all applied: `REVIEW_OF_ROUND2B_ANSWERS_APPLIED.md`; before:
> `*.before_review_round2b`).

> **After the maintainer's first decisions** (2026-11-30, 32 of 94; before: `*.before_maintainer_notes`): each of their
> nine notes answered on its card (`REPLIES_TO_NOTES.md`); 2.7's master cell and docs cell and 4.6's website text lose
> their corpus values; the auditor's final note applied (4.8's condition, VI3's "indication"); 8.9 and O7 read a second
> time on the 21H2 / 22H2 / 23H2 drivers (`../consolidation/second_reading_older_drivers/READING.md`), both now Settled;
> a triage of the 62 open items (`TRIAGE.tsv`; DECISIONS.md "Where to spend your time").

- **Docs** lists the lines of the dev docs (`forefstdev/docs/`) that the proposal changes, as found by
  `gather_docs_impact.py` (output `docs_hits.md`: every line naming the field, read one by one) and by the independent
  review of these fields (`REVIEW_OF_ITEM_FIELDS.md`, 50 findings, applied): a search, not a proof that no other line
  exists. A line marked **(new)** is not in the item's own Impact text. The website (`docs/website/`) is generated from
  these pages by `build.py`, so it follows; the dated `changelog.md` is not changed. A tool change is also documented in
  `tools/internals.md` (decision 40) with a changelog line. refsanalysis is not changed (1.14.0 is its last release).
- **Records** lists the master (`structure_reference.md`), the register (`reference_table.csv`), the errata and the open
  questions the proposal changes, an erratum it amends included.
- **Impact level**, over the whole knowledge base and the tools:
  - **High**: what an examiner reads or concludes changes -- a tool output changes in value or meaning on corpus
    volumes, or a live statement is wrong in a way that can mislead the reading of evidence (an object misidentified,
    driver memory read as a field, a field believed always 0, a check believed off, what a mount does to a volume);
  - **Medium**: a field's meaning is corrected or newly decoded in the records, or a stated rule of the driver (a bound,
    a life cycle) is corrected with no corpus case, without changing an examiner's reading of a corpus output; or the
    tool reads differently only on volumes the corpus does not hold (no corpus output change); or an output changes in
    form only (the values the same; the golden change accounted);
  - **Low**: counts re-measured, a width with the same values on every corpus row, a label or wording, a driver detail
    or scope; no reading of any corpus byte changes.
  A tool item takes the level of what its output says.
- **Evidence**:
  - **Settled**: two independent driver readings (or a reading and the blind reader) agree and the census holds on its
    whole population -- or the item is a count or a docs fix whose source is a census;
  - **Consolidate**: the proposal holds on the evidence held, but part of it rests on one reading or on a narrow
    population, or a few rows are unexplained; the step that would strengthen it is named (cheap, with what is held);
  - **Analyse deeper**: a part stays open (a cause, a meaning) and the proposal says so; the next step is named (often a
    lab volume, an image or a driver build not held: an open question of class P3).
  A field constant on the corpus is marked so: the disk shows the value, not its meaning. A tool item takes the state of
  the items it rests on.

---

## Bootstrap structures (`DECISIONS.md`, 1.14.2)

### boot-2.1
- **Structure.** Boot sector (VBR): +0x2A, the checksum selector; +0x2B.
- **Impact level.** Medium -- knowledge: low (the same values on every corpus volume; a width); tools: `structure boot`
  shows `02` for `02 00` and gains a +0x2B row on the 129 images' outputs (golden, accounted).
- **Records.** Master A.1 :25 (+ a row 0x2B), A.1b's values; errata: one; register: none (FS_VBR_012 already says it).
- **Docs.** `structures/vbr.md` :35 (the width), the selector table :83-88 (its values as bytes), :213 (the example
  cell `02 00`); **(new)** the worked examples that read it as a u16: `examples/identify_native_vs_upgraded.md` :140,
  :149 and their output :174, :180, `examples/decode_vbr_by_hand.md` :90 and its output :107, :183; **(new)** `tools/refsanalysis.md` :17-19 and `tools/migration.md` :18 (`structure` "prints what" refsanalysis 1.14.0 printed, "with the same options": no longer so once its cells or texts change);
  `tools/internals.md` (the byte read). The value written `0x0000` / `0x0002` stands on about twenty other lines (e.g.
  `vbr.md` :94, :100, :179; `page_references.md` :130-133; `version_detection.md` :55-56): the same value as a byte;
  whether they become `0x00` / `0x02` is the erratum's choice (the list: `REVIEW_OF_ITEM_FIELDS.md` finding 1). No sample
  captures `structure boot`; refsanalysis's captures (`docs/examples/vbr_win10.txt`, `vbr_win11.txt`,
  `analysis/samples/corpus/*/boot_*.txt`) are dated outputs of that tool and stay.
- **Website text.** `+0x2A` is one byte, the checksum algorithm selector (its values given as bytes); `+0x2B` is not
  decoded: the driver neither reads nor writes it.
- **Evidence.** Settled: two readings of `InitializeVcbFromBootSector` (the lead and the second reading on 26100.9818 and
  Insider 29574; 29683 the lead's alone) and 124 of 124 boot sectors; +0x2B constant (0) on the corpus: its meaning is
  not decoded.

### boot-2.2
- **Structure.** Boot sector (VBR): +0x2C, flag bit 1 (0x02).
- **Impact level.** High -- knowledge: a new meaning (bit 1 gates bit 0, break on corruption, at mount); tools: what
  `structure boot -v` says the bit means changes on the 123 volumes that carry it (through 2.9).
- **Records.** Master A.1c :63; errata: none (an addition).
- **Docs.** `structures/vbr.md` :108 (the bit 1 row) and **(new)** :107 (bit 0's row may cite it); `tools/internals.md`
  (the text). refsanalysis's `boot` / `bootedit read` keep their own table (refsanalysis.py :448).
- **Website text.** Bit 1 decides break-on-corruption at mount: with bit 0 clear it turns it off, with both clear the
  driver keeps its own setting; a mount that finds bit 1 clear sets it, and bit 0 too when the driver's setting is on.
- **Evidence.** Settled: two readings on 17134, 26100.8115 / .9818 and Insider 29574; disk: bit 1 on 123 of 124
  volumes, clear only on the `refsutil fixboot` volume.

### boot-2.3
- **Structure.** Boot sector (VBR): +0x28 / +0x29, the version, as `RefsMountVolume` tests it.
- **Impact level.** Medium -- a stated bound of the driver is corrected (Insider accepts minor 15); tools: none unless
  2.11.
- **Records.** Master A.1 Validity :103; errata: one.
- **Docs.** **(new)** `concepts/version_detection.md` :50-52 ("a minor of at most 4 on refs.sys 17134, at most 0xE on
  26100.9444 (one driver reading)" -> the three bounds, read twice); `structures/vbr.md` :156 stays (true);
  `concepts/windows_file_systems.md` :152 (the 17134 and 26100.9444 bounds) stays true and may take Insider's.
- **Website text.** A driver refuses a volume whose version is above its own: major 3, minor at most 14 for the
  Windows 11 24H2 driver, 4 for the Windows 10 (1803) driver. Insider builds (development builds; may change): the drivers read accept minor 15.
- **Evidence.** Settled: two readings; no corpus volume can test a driver bound (the one 3.15 boot sector is hand-edited,
  E96).

### boot-2.4
- **Structure.** Boot sector (VBR): the size of one copy, the backup at the last sector, and the checksum's extent.
- **Impact level.** Low -- closes part (a) of an open question; nothing an examiner reads changes.
- **Records.** Master A.1 (A.1d, as Q38's own "Changes" names it, `open_questions.md` :60) and the boot-sector rows of
  the driver matrix; open questions: Q38 (a) to the resolved index.
- **Docs.** None needed: `structures/vbr.md` :8-10 already say the driver writes the last sector, then sector 0.
- **Evidence.** Settled: two readings of `RefsWriteBootSector` (the lead on 26100.9818; the second reading on 17134,
  26100.9818 and Insider 29574, `INDEPENDENT_READING_VBR.md` :194); 26100.9444 is the earlier single reading (A110); the
  4Kn captures hold a whole 4096-byte backup sector (2.5). The checksum's extent (bytes 3 to N - 1, N the u16 at +0x14):
  `RefsIsBootSectorOurs` 26100.9818 :23-33, read by the auditor and the lead.

### boot-2.5
- **Structure.** Boot sector (VBR): bytes 0x200 to the end of a 4Kn sector.
- **Impact level.** Medium -- new for examiners: text inside a 4Kn boot sector is not ReFS data; no tool change.
- **Records.** Master A.1: one row (0x200, NOT_TESTED); register FS_VBR_RA_010 stays true.
- **Docs.** `structures/vbr.md`, the 4Kn section (:43-51): one sentence.
- **Website text.** On a 4Kn volume the bytes after the length the boot sector declares at `+0x14` (0x200 as
  formatted) are outside its checksum: the driver does not check or interpret them, and writes the sector whole when it
  rewrites the boot sector; they can hold unrelated data (not decoded).
- **Evidence.** Analyse deeper, not possible with what is held: disk only, one volume in two captures; the writer is
  not in refs.sys and why the bytes are there is not known. Proposed: format a second 4Kn volume at the lab of the
  week of 30 November and capture it (P3: a lab).

### boot-2.6
- **Structure.** Boot sector (VBR): +0x48 (Extended GUID), the A.1b selector counts, the checksum count.
- **Impact level.** Low -- counts re-measured (124 volumes).
- **Records.** Master :30, :51, :96; register FS_VBR_RA_012; open questions Q38 :52 (16 -> 17).
- **Docs.** None: no page carries these counts (checked: "16 volumes", "93/113", "110+" as boot-sector counts occur on no
  page). Not proposed by any item, found by the review: `concepts/redundancy.md` :53, :228-230 ("the boot-sector copies
  differ on 10 of 117 ...") is stale against the boot-sector census (11 of 124, `AUDIT_VBR.md` :14): a count to bring.
- **Evidence.** Settled: the boot-sector census (124 of 124).

### boot-2.7
- **Structure.** Boot sector (VBR): +0x00, the jump bytes.
- **Impact level.** Low -- wording.
- **Records.** Master :15 (one cell).
- **Docs.** `structures/vbr.md` :24 ("no x86 jump, also on the corpus's Insider 29574 boot volume"): the corpus and the
  build go (the maintainer's note of 2026-11-30).
- **Website text.** `00 00 00` -- no x86 jump, also on a volume an Insider build boots from.
- **Evidence.** Settled: 124 of 124 (a count for the register's disk notes, not for the field's text).

### boot-2.8-2.11
- **Structure.** Boot sector (VBR): the tool's view, `structure boot` (its +0x2A read, its flag texts, `--verify`'s
  checks, the version message).
- **Impact level.** High for 2.9 / 2.10 -- what `structure boot -v` says of bit 0x04 ("meaning not decoded" -> the
  schema set, E169) changes on the 122 volumes that carry it, and of bit 0x02 on 123; `--verify` stops calling three
  rows refs.sys tests; Medium for 2.8 (a read width, no value changes) and 2.11 (a message, on the one 3.15 image).
- **Records.** None (the tool follows 2.1-2.3); a changelog line each.
- **Docs.** `tools/internals.md` (each change); **(new)** `tools/refsanalysis.md` :17-19 and `tools/migration.md` :18 (`structure` "prints what" refsanalysis 1.14.0 printed, "with the same options": no longer so once its cells or texts change); `tools/forefst.md` :1201 shows the command only. No
  sample captures `structure boot`. refsanalysis's `bootedit read` has its own flag table (refsanalysis.py :448) and does
  not change.
- **Website text.** `tools/internals.md`: what each change does, in words.
- **Evidence.** Settled with 2.1-2.3.

### boot-3.1
- **Structure.** Common page header: +0x04, the version (and +0x05..+0x07).
- **Impact level.** Medium -- knowledge: low (the value 2 everywhere; a width); tools: `structure chkp` shows `02` and a
  reserved row on the 129 images' outputs (golden, accounted).
- **Records.** Master A.2 :137 (one row split in two); register GN_PAGE_002; errata: one.
- **Docs.** `structures/page_header.md` :16 (split into +0x04 and +0x05); **(new)** `tools/refsanalysis.md` :17-19 and `tools/migration.md` :18 (`structure` "prints what" refsanalysis 1.14.0 printed, "with the same options": no longer so once its cells or texts change); `tools/internals.md` (the
  read).
- **Website text.** `+0x04` is a one-byte page-header version (2); `+0x05`..`+0x07` are reserved: zeroed when the
  header is made and never assigned.
- **Evidence.** Settled: two readings (writer and `CheckPage`, 26100.9818 and 17134); 163,790 of 163,790 pages; +0x05..+0x07
  constant (0): reserved.

### boot-3.2
- **Structure.** Common page header: the address check (`CheckPage`).
- **Impact level.** High -- the docs tell an examiner the check is off by default; it is on: a page copied to another
  address fails the driver's read (0xC0000518), which decides what a planted or moved page can do.
- **Records.** Master A.2 :143 (one sentence); errata: one.
- **Docs.** `structures/page_header.md` :70.
- **Website text.** The driver checks these bytes, with `+0x00`, `+0x04` and `+0x0C`, each time it reads a metadata
  page whose checksum verifies. The check is on by default; the registry value `RefsEnableMetadataValidation` can turn
  it off. A page copied to another address fails the read. (The builds read and the lines: the master and the
  register.)
- **Evidence.** Settled: two readings on 17134, 26100.9818 and Insider 29574; 26100.9444 (the current text's reading)
  read again by the lead after the auditor's review, the same flag and tests (its `CheckPage` the code of 26100.8972 to
  .9818 after masking constants). Not testable on the corpus (no planted page); a lab mount of a copy with one moved
  page would show the failure (optional).

### boot-3.3
- **Structure.** Common page header: the counts.
- **Impact level.** Low -- the census cited once in A.2's lead.
- **Records.** Master A.2 lead.
- **Docs.** None: `structures/page_header.md` :113-119 keep their own dated counts with their populations.
- **Evidence.** Settled: 163,790 pages on 120 volumes.

### boot-3.4-3.5
- **Structure.** Common page header: `integrity`'s page check (`_check_page`), +0x0C and +0x04.
- **Impact level.** Medium -- the tool's test changes; no corpus output changes (every page passes both).
- **Records.** None; a changelog line each; a planted-page test each; made with 3.6 in the same change.
- **Docs.** `tools/internals.md` (what the page check tests); **(new)** `tools/forefst.md` :1049-1051 name the page walk's
  `Volume sig matches` (+0x0C) and `VC within bounds` counters: they stay true on the corpus; with 3.4 a page whose +0x0C
  is 0 (none on the corpus) counts as a mismatch.
- **Website text.** `tools/internals.md`: which page-header fields `integrity`'s page check tests, in words.
- **Evidence.** Settled: the driver's tests (3.1, 3.2) and 163,790 of 163,790 pages.

### boot-3.6
- **Structure.** Common page header: `integrity --scan-range` on log blocks (`_check_page`, `_VALID_SIGS`).
- **Impact level.** High -- a tool output changes in meaning on a corpus volume: a scan of a range holding the log
  reports a volume-signature mismatch and a clock ahead of the checkpoint (signs of tampering) on healthy log blocks,
  with exit 2.
- **Records.** None; a changelog line; a log block in the tests beside the planted pages.
- **Docs.** `tools/internals.md` (what the page check tests, and that a log block is not given the page header's tests);
  `tools/forefst.md` :1049-1051 (the page walk's `Volume sig matches` / `VC within bounds` counters: header tests on
  `MSB+` / `SUPB` / `CHKP` only) and :1088 (`--scan-range`: a log block in the range is not given the page header's
  tests).
- **Website text.** `tools/internals.md` and `tools/forefst.md`: `integrity --scan-range` applies the page header's
  tests to metadata pages, not to log blocks (a log block has another header).
- **Evidence.** Settled: reproduced on published 1.14.1 and dev 1.14.2 (two healthy log blocks of
  `win11refstestmftecmd`, exit 2; a tree page, exit 0); the log block's own header (+0x04 the volume signature, +0x0C
  0x1000) is the master's MLog layout.

### boot-3.7
- **Structure.** Common page header: +0x48 (the table id), on the pages below a file's embedded table.
- **Impact level.** Medium -- knowledge: a field's reading narrowed on a page population no walk had read (an examiner
  who takes +0x48 as the page's current owner names the wrong directory on such a page); tools: none (the tool reads
  these pages through the file's row).
- **Records.** Master A.2 row 0x48 (one clause); register GN_PAGE rows naming +0x48 (to list at landing).
- **Docs.** `structures/page_header.md` :27 or :75-80 (one sentence).
- **Website text.** On a volume written by the Windows 10 (1803) driver, a page below a moved file's own table was seen
  still carrying the id of a directory that held the file before (the move does not rewrite those pages); later formats
  are not tested.
- **Evidence.** Analyse deeper, narrowed: disk only for the bytes (6 pages of one 3.4 volume, the six moved files' home
  directories on 6 of 6); the cause read twice on 17134 (the lead and
  the second reading: `RefsMoveFile` -> `CmsEmbeddedComposite::Reparent` moves the row's bytes and writes no page below,
  :174610, :226931-226958) and once on 26100.9818 (the same, with a root push-down exception); the stamp's source (the
  table that holds the page) read once, on both builds. Not possible with what is held: the 3.14 disk case -- a lab move
  of a file whose attribute table has a child page (P3).
### boot-4.1
- **Structure.** Node header (`_SmsIndexHeader`): +0x0C, the level.
- **Impact level.** Medium -- the field's meaning is decoded (the node's height); the old reading (0 = leaf) stays true;
  no tool change.
- **Records.** Master A.2a :165; register GN_IDXH_002 (notes closed, formats).
- **Docs.** `structures/btree_node.md` :83 ("Node type at +0x0C"); **(new)** :156 ("Node-type byte (header +0x0C)"),
  :198 ("the node-type byte"); :92 already says "Node level".
- **Website text.** `+0x0C` is the node's level: 0 on a leaf, its height above the leaves on an inner node; a new root
  is one level above the old root.
- **Evidence.** Settled: two readings; a child's level = its parent's - 1 on 74,453 of 74,453 pairs.

### boot-4.2
- **Structure.** Node header: +0x08, the free bytes.
- **Impact level.** Medium -- newly decoded, and an examiner's test comes with it: a page whose +0x08 exceeds the gap
  holds removed rows' bytes; no tool change.
- **Records.** Master A.2a :164 (one cell).
- **Docs.** `structures/btree_node.md` :81 (one sentence); **(new)** a +0x08 row in the node table (:90-96), which has
  none -- not asked by the item, added so that the page and the master agree.
- **Website text.** `+0x08` counts the node's free bytes: the gap between `+0x04` and `+0x10` plus the bytes that the
  removed rows still in the data area give back: a row's stored size, or, for a row without the common header, its size
  rounded up to 8. A page whose `+0x08` is larger than the gap
  holds removed rows' bytes -- what `deleted` and the slack scan recover.
- **Evidence.** Settled: two readings; = the sum on 163,790 of 163,790 walked pages (106,365 holding removed rows) and
  2,655 of 2,655 pages below embedded inner nodes.

### boot-4.3
- **Structure.** Node header: +0x0E (2 bytes).
- **Impact level.** Low -- a coverage row for 2 constant bytes.
- **Records.** Master A.2a: one row (NOT_TESTED).
- **Docs.** None (master only); the docs' node table (:90-96) lists the fields a reader needs.
- **Evidence.** Settled as a constant: written 0 by `InitializeIndexHeader`, 0 on 163,790 of 163,790 pages, no reader
  found; its meaning is not decoded.

### boot-4.4
- **Structure.** Node header: +0x0D, the flag bits 0x2, 0x4, 0x8.
- **Impact level.** Medium -- a CONFIRMED register row's "0x4 stream" is replaced by the rule it stands for; 0x2 (root)
  gains its evidence; bit 0x8 is decoded (the key base); no tool change.
- **Records.** Master A.2a :166; register GN_IDXH_003 (meanings, evidence, formats); errata: one.
- **Docs.** `structures/btree_node.md` :93; **(new)** :205-206 ("The node-flags byte's 0x2/0x4 bit meanings come from
  prior work and are not re-measured here"): both measured now.
- **Website text.** 0x2 marks a tree's root node; 0x4 is set when the node is made if the table's schema carries the
  flag 0x2 (the allocators, Block Refcount, the stream tables and a few others); 0x8 says that the key-index entries hold each row's key as its distance
  from `+0x18`.
- **Evidence.** Settled (2026-11-29 consolidation): the checker read three times (the lead on three builds, the
  auditor, the blind reader); the writers that set and clear bit 0x8 read twice (the lead and an independent second
  reading, `consolidation/second_reading_node_root/`, one coverage difference decided by the line and the disk); 0x2 /
  0x4 / 0x8 on every page walked, every embedded node and every page below an embedded inner node (2,655, the
  auditor's answer check 3.1); of the 974,471 embedded nodes found by scanning, 1,962 lie in a node's free area (the
  classed census, round 2b), the test holding in both classes.

### boot-4.5
- **Structure.** Node header: +0x18.
- **Impact level.** Medium -- the field's meaning is decoded (the page's key base) and its population corrected (leaves
  -> leaves and inner pages); no command prints it.
- **Records.** Master A.2a row 0x18 (E181's "all leaves" and "the u64 its caller passes"); errata: one (amends E181).
- **Docs.** Only through 4.6.
- **Website text.** Through 4.6.
- **Evidence.** Settled: the relation read three times; the writers (the first key - 1, the clears) read twice; the
  census on every page and embedded node with bit 0x8, the pages below embedded inner nodes included (12 of the 155,679
  bit-0x8 embedded nodes lie in a free area, the test holding on them too; the classed census, round 2b).

### boot-4.6
- **Structure.** Node header: +0x18, as the docs give it.
- **Impact level.** High -- the docs say "0 on disk"; a reader could take the 1,490 non-zero pages for damage.
- **Records.** None (the docs only).
- **Docs.** `structures/btree_node.md` :46, the node-header column. The same line's descriptor column is changed by 5.1:
  one edit of the line for both.
- **Website text.** `+0x18`: the base of the node's keys when `+0x0D` carries bit 0x8 (each key-index entry's upper
  u16 is then its row's key minus this value). Without the bit it is normally 0; the exception known: an allocator
  leaf on a volume of an older format can carry a value without the bit, whose meaning is not read (the formats where
  it was seen: the master). It is
  non-zero on pages of the allocator and Block Refcount trees, leaves and inner pages, and on some extent maps held
  inside a file's record.
- **Evidence.** Settled: the key-base test read twice (4.4) and 4.5's census; the website wording gives the rule and
  its known exception without counts.

### boot-4.7
- **Structure.** Node header: the key-index entry's upper u16 (the docs' "marker"; the extent maps' "index word").
- **Impact level.** High -- the docs present the value as a version marker ("Volumes from 3.10 onward write the 0
  there"), so an examiner could date the driver that wrote a page by it; natively formatted 3.14 volumes hold 0xFFFF
  where it says 0, and the "other values" the docs call unexplained are key distances (on extent maps, VCN distances).
- **Records.** Master A.2a :170 (row 0x20), :1289-1296 and **(new)** :1217-1221 (the extent node's index word); register
  GN_TREE_RP_003 (description, its opening clause on GN_TREE_RP_002, and disk notes); register GN_TREE_RP_002 (its verdict narrowed); errata: two -- (a) amends E84's version
  boundary and "what the other values are"; (b) amends E84's GN_TREE_RP_002 verdict and E151's "a split by format is not
  established".
- **Docs.** `structures/btree_node.md` :98-121 (the marker section) and :212-218 (its counts); **(new)**
  `structures/extent_descriptors.md` :211-215 and :398-402 (the index word).
- **Website text.** The upper u16 holds 0xFFFF, or, on a node whose header carries bit 0x8, the row key's distance
  from the node's base (`+0x18`). An inner node's last entry -- the row that points to the rightmost child -- holds
  0xFFFF, except on a table's root node: the driver writes 0 there when it creates a new root -- seen on volumes at
  3.10 or later, upgraded ones included; tables whose schema carries the flag 0x2 rewrite it as 0xFFFF later, and roots kept from an older format
  keep 0xFFFF; an embedded root can also hold 0xFFFF on a volume formatted at 3.14 for a reason not read. So the value
  says where the node is and how it was made, not which version wrote it. On an extent map
  whose node carries bit 0x8, the index word is the row's file VCN minus the node's base, so the VCN itself when the
  base is 0; without the bit it is 0xFFFF. (The counts at `btree_node.md` :212-218 move to the master.)
- **Evidence.** Settled: the slot's rule read twice -- the key distances (4.4) and the 0 of a root's last entry,
  `PushIndexRoot` 26100.9818 :222871 (found by the second reading, read again by the lead) --, and the disk in both
  directions (pages, embedded nodes, pages below; the auditor's 3.2 table); stated as open, not proposed: 17134's
  insert path for the new root's entry (not traced) and which path made the 83 embedded 0x1E0 roots with 0xFFFF; the
  earlier census's 'other values' (25 images) not re-measured; the 566 embedded leaf roots met on the salvage paths whose
  entries read 0 hold whole entry words 0x00000000 that name no row (4.8 (b)) -- the rule is stated for the live pages,
  rows and pages below.

### boot-4.8
- **Structure.** Node header: the tool's two fallback readers that test the upper u16 for 0xFFFF.
- **Impact level.** High -- the deleted view's verdict changes on 10 remnants of 8 corpus images under (a); (b) 4 rows
  on one volume reach the salvage paths.
- **Records.** None.
- **Docs.** `tools/internals.md`: the distance-aware reading (a), the salvage union (b); a changelog line each.
- **Website text.** If the changes are made: where the node header of an extent map whose node carries bit 0x8 is
  damaged, the tool reads its index words as key distances and accepts the map only when the runs cover the file's
  allocation exactly; and the salvage paths step over an empty entry word instead of stopping at it.
- **Evidence.** Settled (both measured on the corpus; the decision is the maintainer's): `consolidation/fallback_4_8/`: 10 remnant extent maps the tool
  does not recover tile the allocation when read as key distances (2 runs on 9, 6 runs on 1); the first control
  (`fb_control.py`) agrees on 16 of 16, all single-run; the second (`fb_control2.py`, the corpus): on 78,825 of the
  79,922 decodes of a header-valid bit-0x8 holder (those whose header gives a map over whole clusters; decode calls, not
  distinct nodes) a tiling distance reading equals the header's map on 77,075 of 77,075 (63,084 multi-run), never a
  different map -- so (a) rests on the corpus; the content check against ground truth cannot be run (no remnant on a
  lab volume). (b) measured (`fb_rows_b.py`, the corpus): the salvage scan skips 570 listed rows on 566 leaf roots
  (24 images; 495 keyless with values over 0x100 bytes, 263 of them marked deleted; 71 header-less; 4 keyed) besides
  5,840 child references on embedded index roots; on the 24 images, 566 of the 570 are entry words 0x00000000 (offset 0,
  no row) and 4 are rows (40-byte keys) on 2 leaf roots of one volume, hidden by a trailing zero word (`fb_rows_b3.py`);
  the output change of (a) and (b) to confirm by the golden when implemented.
  Round 2b (R4): the 566 zero-word nodes were all met by the tool's salvage parse, which runs only on remnant values
  (derived from the code path; the nodes not located in their pages).


### boot-5.1
- **Structure.** Table root descriptor (`_SmsIndexRoot`): +0x18.
- **Impact level.** Medium -- the field's meaning is corrected (pages below the root, not leaves) in a CONFIRMED register
  row; no command prints it.
- **Records.** Master A.2b :196; register GN_IDXR_003 (description, notes); errata: one; **(new)** master :836, the same
  field in an embedded table's descriptor ("Leaf-page count": its values 0 / 1 stay true, its label is the reading
  replaced).
- **Docs.** `structures/btree_node.md` :46 (with 4.6), :132, :203; **(new)** `structures/directory_entries.md` :83
  ("Leaf-page count (u64)", the embedded descriptor).
- **Website text.** `+0x18` counts every page below the root: 0 for a one-page tree, the leaves on a two-level tree,
  the leaves and the inner pages on a deeper one; the same in a table embedded in a row.
- **Evidence.** Settled: the disk decides it (89,337 of 89,337, the 76 separating trees included); static two readings
  on 17134 (the lead; an independent second reading, `consolidation/second_reading_root_counts_17134/`: every node below
  the root) and one on 26100.9818 (the table object's +0x38 kept for every page below the root, its write back to the root
  not found); disk 89,337 of 89,337 trees and 2,615 of 2,615 embedded descriptors (all 2,615 reached through listed rows; the classed census, round 2b).

### boot-5.2
- **Structure.** Table root descriptor: +0x06.
- **Impact level.** Low -- the master follows the docs; stale docs counts.
- **Records.** Master A.2b :191.
- **Docs.** `structures/btree_node.md` :43 ("nearly three root pages in four" -> 87,427 of 89,337) and **(new)** :210-211,
  the count behind it (1,042 of 1,432), with it; :43's "`0x0000` on every `0xEnnn` system table" beside "`0xE010` on
  allocator pages" -- the census (0xE010 exactly on the 360 allocator roots) words it.
- **Website text.** The upper half (`+0x06`) is a separate field: the table schema's value, stamped when the root is
  made (0xE010 on the allocator roots, 1 on the directory, security, volume-information and reparse tables, 0 on the
  others). Reading the whole u32 as the size is wrong whenever `+0x06` is not 0. (The counts at :43 and :210-211 move
  to the master.)
- **Evidence.** Settled: the writer read twice (17134 `CreateIndexRoot`: the schema definition's +0x08, i.e. the
  Schema Table's u32[8]); the disk: +0x06 = the schema's u32[8] on 89,337 of 89,337 root pages; 26100.9818's creation
  write not found by either reader (stated).

### boot-5.3
- **Structure.** Table root descriptor: +0x14 / +0x16.
- **Impact level.** Low -- "= 2" is wrong on the SHA-256 volumes; no tool change.
- **Records.** Master A.2b :195; errata: one (small).
- **Docs.** None needed: `structures/btree_node.md` :45 already gives 2 or 4; it may add "and on root pages".
- **Evidence.** Settled: 89,337 of 89,337 root pages.

### boot-5.4
- **Structure.** Table root descriptor: the counts.
- **Impact level.** Low -- counts; the 14 one-higher roots get their cause in R6.
- **Records.** Master A.2b's caveat (30 of 34,207 -> 14 of 89,337).
- **Docs.** None needed: `structures/btree_node.md` :204's "113 images / 34,207 tables" is a dated figure with its
  population (may be brought to 89,337).
- **Evidence.** Settled: the census.

### boot-6.1
- **Structure.** Checkpoint (CHKP): +0x5C, the root reference size.
- **Impact level.** Medium -- explains the superblock / checkpoint difference an examiner sees on an upgraded volume
  (0x68 against 0x30); no tool change.
- **Records.** Master A.4 :319; register FS_CHKP_RA_002; errata: one (the twin of E183).
- **Docs.** `structures/chkp.md` :29 (one clause); **(new)** the same "104 bytes on a volume formatted at 3.4 to 3.9"
  in `structures/btree_node.md` :159-160, `structures/page_references.md` :11-12 and its heading :52, `glossary.md`
  :386-387, `structures/README.md` :136 (an upgraded volume formatted at 3.4 has 48-byte root references:
  "a volume at 3.4 to 3.9"); `chkp.md` :364-365's "104 (0x68) on 32 copies" of 226 is a dated count (the census: 0x68 on
  24, 0x30 on the 8 upgraded, of 248). `page_references.md` :128-133 already show 0x30 on the upgraded volume.
- **Website text.** `+0x5C` is recomputed at every checkpoint: 0x68 (104) while the volume is at 3.4, 3.7 or 3.9, from
  3.10 the size of a page reference with its checksum (0x30 with CRC64, 0x48 with SHA-256); a volume upgraded to 3.14 carries the new size here while its
  superblock keeps 0x68.
- **Evidence.** Settled: two readings; 248 copies (0x68 on 24, 0x30 on 8 upgraded, 0x48 on 8 SHA-256).

### boot-6.2
- **Structure.** Checkpoint: the record's bytes the formatter does not write.
- **Impact level.** Medium -- new for examiners: on an upgraded volume the 3.4-era root references (the tables' LCNs
  before the upgrade) stay readable after the new ones; no tool change.
- **Records.** Master A.4 prose.
- **Docs.** `structures/chkp.md`: one paragraph (no page says it today: checked).
- **Website text.** The record is written from one buffer: the chosen copy read whole at mount and formatted in place
  at each checkpoint; bytes the formatter does not write keep the record read at mount, so a record can carry bytes of
  an earlier one.
- **Evidence.** Settled: two readings (17134, 26100.9818); disk on 5 volumes, byte for byte the source volume's record
  on `labM_after_rebuilt`.

### boot-6.3
- **Structure.** Checkpoint: the counts.
- **Impact level.** Low -- counts.
- **Records.** Master A.4 :306.
- **Docs.** None: `structures/chkp.md` :366, :372 already give 248 records of 124 volumes and 220 with flag 0x200.
- **Evidence.** Settled: 248 copies.

### boot-6.4
- **Structure.** Checkpoint: +0x50 / +0x52, the version the volume was formatted at.
- **Impact level.** Medium -- the field's name and meaning corrected (the format version, not an echo); values unchanged;
  no tool change.
- **Records.** Master A.4 :315.
- **Docs.** `structures/chkp.md` :25 (one row).
- **Website text.** `+0x50` / `+0x52`: the major / minor version the volume was formatted at, from 3.10 (0 on a volume
  formatted earlier, upgraded ones included); the driver reads them, to tell what the format supports, and does not
  write them.
- **Evidence.** Settled: refs.sys does not write +0x50 / +0x52 -- read twice on 26100.9818 (the lead and the second
  reading), once on 17134 and Insider 29574 (the second reading); the format path not read (the writer at format an
  inference); how the driver reads them (`FormattedSinceVersion`); the disk: the format version on 248 of 248 copies (0 on the volumes
  formatted before 3.10).

### boot-6.5
- **Structure.** Checkpoint: +0x98 and +0x58.
- **Impact level.** Low -- the master follows its docs.
- **Records.** Master A.4 :318, :329.
- **Docs.** None: `structures/chkp.md` :28, :39, :98-99 already say it.
- **Evidence.** Settled: three sources -- the lead, the second reading (the 17134 formula too) and the blind reader;
  248 of 248.

### boot-7.1
- **Structure.** Page references (master D.1); a node's free area (the remnants).
- **Impact level.** Low -- the proposal is withdrawn (D.1 stands, no tool change); one docs sentence on a remnant.
- **Records.** None (D.1 unchanged).
- **Docs.** `concepts/deletion_recovery.md`, where the remnants are described: one sentence.
- **Website text.** A node's free area can hold the bytes of rows the node no longer lists, including a page reference
  whose digest is all zeros; such bytes are a remnant, and a zero digest in bytes that no listed row reaches is not
  damage.
- **Evidence.** Settled (the withdrawal): the 12 zero-digest references lie in the free area of the row's own embedded
  node, 12 of 12 (read from the images, `consolidation/round2b_answers/f12_locate.txt`; the auditor's `w71b.py` output
  reproduced byte for byte); the live references, in the pages the live rows name, carry verifying digests (the
  auditor's prediction R1, 4 of 4, `consolidation/round2b_answers/r1_check.txt`). That the free-area bytes are a row's
  image from before a root push is an inference (the auditor's); the driver's order of the steps is not read.

### boot-8.1
- **Structure.** Container Table rows (roots 7 / 8): the key and the value's +0x00..+0x0F.
- **Impact level.** Medium -- the records describe 16 bytes stored twice; a parser built on them looks for a copy that is
  not there; no tool change. Part of the family with A1, P1 and B3 (one mistake on four tables).
- **Records.** Master B.1 :404, :410-411, and B.5 :719-720 (with P1); register CT_CTBL_009; errata: one.
- **Docs.** `structures/container_table.md` :19, :25-26, :243-244; **(new)** :237-238, the raw example's
  "`val+0x00 ... <- container id (echoed)`" (a second run of the same bytes). The family's other pages: A1 and B3.
- **Website text.** The key is the value's first 16 bytes, stored once: the container id, 0 and 1.
- **Evidence.** Settled: two readings; key offset = value offset = 0x10 on every row (731,365 + 731,554).

### boot-8.2
- **Structure.** Container Table rows: +0x98 and the 0x9C row.
- **Impact level.** Low -- an overlapping master row removed; a register row moves to CONFIRMED.
- **Records.** Master B.1 :423 (removed), the 0x98 cell; register CT_CTBL_008 (description, notes, status); errata: one,
  which also amends **(new)** E181's sweep (`errata.md` :3904-3906: "Container Table +0x1C / +0x9C ... are what the master
  says").
- **Docs.** None: `structures/container_table.md` :37 has no 0x9C row.
- **Evidence.** Settled: E139's driver reading and 731,554 of 731,554 rows.

### boot-8.3
- **Structure.** Container Table: the two copies' difference.
- **Impact level.** Low -- counts (7 of 124); one cause stays open.
- **Records.** Master B.1 :385 (E135's counts).
- **Docs.** None: `structures/container_table.md` :175-176 say "on some volumes".
- **Evidence.** Analyse deeper, narrowed: every write method of the failover table names both copies (read by the lead);
  a one-copy change needs a pin without its write flag or a copy marked failed. Read now (the lead, 26100.9818): the
  in-memory setter of 0x4000 is `CmsVolumeContainer::MarkContainerFullyAllocatedIfNeeded` (refs.decomp.c :228300-228306:
  sets 0x4000 and clears 0x2000 in the container's cached flags, +0x264, and sets the cache entry's +0x18 bit 0x1); how
  that cached row reaches the two copies: read now (2026-11-30, `../consolidation/static_steps_2026-11-30/READING.md`) --
  `PersistContainerCacheWorker` writes the whole row with `UpdateFailoverTableRow` (0x101) to both copies unless a copy
  is marked failed (one reading). Next: the lab that captures both copies at each step of an upgrade, and on a native
  volume (P3), decides it; left statically: a second reading, and the 17134 / Insider writers if the upgraded volumes'
  history involves them.
### boot-8.4
- **Structure.** Container Table rows: +0x50, the 16-byte units.
- **Impact level.** Medium -- the records gain the driver's statement (the buffer a container's validated ranges'
  checksums are merged into, written at the checkpoint) while the bytes on disk stay not decoded; no tool change.
- **Records.** Master B.1 :420 and **(new)** :427 (the 224-byte row: "their content is not decoded, E139"); register
  CT_CTBL_RA_006 (description, "except 1 container" -> 2, and **(new)** its raw_analysis_notes "not decoded (E139)");
  errata: one (amends E139).
- **Docs.** `structures/container_table.md` :35 and one sentence; **(new)** `concepts/cluster_page_size.md` :117-118
  ("their content is not decoded").
- **Website text.** k units of 16 bytes: the buffer the driver merges a container's checksums into at a checkpoint and
  checks a rotated container's data against; the content of a non-zero unit is not decoded.
- **Evidence.** Settled: the writer read twice; the reader read twice (the first second reading's
  `ValidateContainerRotationBuffer`, the lead's caller copy in `RotateContainers`); the census 0 on 731,552 of
  731,554; what the two non-zero 3.4 rows hold and which path wrote them stay open, and the text says so.

### boot-8.5
- **Structure.** Container Table rows: +0x14, the flag bits.
- **Impact level.** High with the tool label (the `structure containers` Type column gains "none allocated" on most rows
  of every volume formatted at 3.7 or later); Medium without it (labels without evidence replaced by their writers; 0x2000
  to CONFIRMED).
- **Records.** Master B.1a :437-444 (four rows changed, one added: 0x0400) and **(new)** its lead :433 ("INFERRED from
  co-occurrence ... no driver flag-constant has been tied"), :385's parenthetical ("0x2000 read once ... INFERRED");
  errata: one per replaced label.
- **Docs.** `structures/container_table.md` :112-117 (with :116-117, "`structure containers -v` names the four meanings
  above in its Type column"), :274-275; with the label `tools/internals.md` (the Type words) and **(new)** `tools/refsanalysis.md` :17-19 and `tools/migration.md` :18 (`structure` "prints what" refsanalysis 1.14.0 printed, "with the same options": no longer so once its cells or texts change).
- **Website text.** 0x2000: none of the container's clusters is allocated; 0x4000: every cluster is -- both follow the
  volume's allocator (on a volume upgraded from 3.4 the second copy of the table can lack them). 0x0001 and 0x0200 are
  set when the driver pre-populates the system allocators' containers (the driver's names: "stationary", "has global
  table data"); such a container is exempt from some of the driver's checks. 0x0100: a container whose data failed its
  checksums during a rotation that a repair did not cure. 0x0040 / 0x0400: set while the container is reserved.
- **Evidence.** Settled: 0x2000 / 0x4000 three readings and the allocator test (696,446 of 696,446 rows of root 7;
  root 8's 135 rows stated apart; the damaged captures counted apart); 0x0001 / 0x0200 writers read three times
  (`PrePopulateSystemAllocator`; `Extend`'s once), 0x0100 twice, their readers twice; on disk 0x0200 exactly the Container allocator's containers (2,405 of 2,405); a meaning
  beyond the driver's names stays INFERRED (stated).

### boot-8.6
- **Structure.** Container Table rows: the counts.
- **Impact level.** Low -- counts.
- **Records.** Master B.1 / B.1a counts.
- **Docs.** None needed: `structures/container_table.md` :285-287 and :289-290 give the same measures as dated figures
  with their population (797,837 rows); they may be brought to the census's.
- **Evidence.** Settled: 731,554 rows.

### boot-8.7
- **Structure.** Container Table rows: +0x18 (and +0x1C).
- **Impact level.** Low -- the same value as a u32 or a u64 on every row; the width by driver.
- **Records.** Master B.1 :414-415; errata: one, which also amends **(new)** E181's sweep (`errata.md` :3904-3906,
  "+0x1C"); **(new)** master A.1 :29 ("0x04000000 (64 MiB, invariant)") meets the size clause.
- **Docs.** `structures/container_table.md` :29-30; **(new)** :150 ("64 MiB per container") and
  `concepts/cluster_page_size.md` :50-51 ("a container is always 64 MiB"): true on the corpus; the 17134 256 MiB case
  (a volume flag) narrows "always".
- **Website text.** `+0x18` is the clusters per container: 64 MiB divided by the cluster size, unless a volume flag
  selects another size (256 MiB on the Windows 10 driver); a u64 on the Windows 10 driver, a u32 on the Windows 11 24H2 driver.
- **Evidence.** Settled: two readings (the blind reader and the lead); 16384 / 1024 on every row.

### boot-8.8
- **Structure.** Container Table rows: +0x10.
- **Impact level.** Low -- the master follows its docs.
- **Records.** Master B.1 :412; errata: one.
- **Docs.** None: `structures/container_table.md` :27 already gives one byte.
- **Evidence.** Settled: the width read twice (`RealRangeToContainerRange`), the value 1 on 731,554 of 731,554 rows;
  stated as open: which creation path made the corpus's rows (the cache path would write 0).

### boot-8.9
- **Structure.** Container Table rows: +0x20 and +0x28 (+0x2C).
- **Impact level.** Low -- widths by driver; no value changes.
- **Records.** Master B.1 :416-417; register CT_CTBL_005's notes.
- **Docs.** `structures/container_table.md` :32, :50, :56-57, :275.
- **Website text.** `+0x20` and `+0x28` are allocation counts: u32 from the Windows 11 22H2 driver on (24H2 included),
  u64 on the Windows 10 and Windows 11 21H2 drivers -- so on a row written by a driver that writes 3.4 or 3.7, `+0x2C`
  is the high half of `+0x28`; on rows written after the counts moved to the allocator they hold all ones. Insider
  builds (development builds; may change): u32, as on Windows 11 24H2.
- **Evidence.** Settled: two readings on 17134 and 26100.x; the 21H2 / 22H2 / 23H2 drivers (fetched 2026-11-30 by
  winbindex's keys: 22000.282, 22621.378, 22621.7714) read twice (the lead, `consolidation/older_drivers_2026-11-30/READING.md`;
  an independent second reading the same day, `consolidation/second_reading_older_drivers/READING.md`, which agrees on
  every width and found the writer of the all-ones value, `RealRangeToContainerRange` 22000.282 :39839-39842, read again
  by the lead): u64 on 21H2, u32 on 22H2 and 23H2 -- so the all-ones +0x2C of `win1121h2test` (3.7) is the high half of
  the 21H2 driver's u64 +0x28.
  The files served by the symbol-server keys are later updates than the keys' labels (22000.65 -> .282, 22621.317 ->
  .378, 22621.7711 -> .7714): that the code is the labelled build's is likely, not proven.

---

## Global and system tables (`DECISIONS_TABLES.md`, 1.14.3 scope, audited ahead)

### boot-9.1
- **Structure.** MLog: the dev tool's new finding (blocks without a record inside the volume's log) on the corpus.
- **Impact level.** Low -- an accounting: the finding is decided (patch B); the golden and the Known issue say where it
  fires on the corpus.
- **Records.** None (the golden at the gate).
- **Docs.** `tools/known_issues.md` :33-37 (one sentence); the tool's docstring of the check (dev forefst.py
  :14620-14621, "whose images store metadata pages as holes": log blocks).
- **Website text.** One sentence in the Known issue: "A block that reads as zeros in the image counts as a block
  without a record: the image alone does not tell whether the volume lost those records or the capture did not store
  those blocks."
- **Evidence.** Settled: the F7 census on 124 volumes; R3's holes on all four captures, today and before the sparse copy
  (the 2026-09-26 runlog, `analysis/reports/_runlogs/f5_verify_2026-09-26.txt` :1212-1216); the 1.14.1 golden's exit
  codes on the four captures (2 on every `mlog` and `timeline` row).

### tables-O1
- **Structure.** Object Table rows (roots 0 / 5): value +0x08.
- **Impact level.** Medium -- the field's label is corrected (the LSN block's offset, not a key offset); no tool output.
- **Records.** Master B.3 :626; register FS_OTBL_RA_002 (description), FS_OTBL_002 (notes); errata: one.
- **Docs.** `structures/object_table.md` :28; **(new)** :160 ("key/value offsets").
- **Website text.** `+0x08` is the offset of the {LSN, page reference} block within the value, not a key offset.
- **Evidence.** Settled: two readings; 0x18 on 87,780 of 87,780.

### tables-O2
- **Structure.** Object Table rows: value +0x0C.
- **Impact level.** Medium -- a label with no evidence is removed (no reader); no tool output.
- **Records.** Master B.3 :627; register FS_OTBL_RA_002 (description) and FS_OTBL_002 (raw_analysis_notes): "val_off=0x30";
  errata: one.
- **Docs.** `structures/object_table.md` :29; **(new)** :160 (with O1).
- **Website text.** `+0x0C` is written 0x30 by every writer and read by none.
- **Evidence.** Settled as a constant: written 0x30 by every writer, no reader (two readings and the blind reader);
  0x30 on 87,780 of 87,780.

### tables-O3
- **Structure.** Object Table rows: value +0x00.
- **Impact level.** Low -- a width (2 everywhere).
- **Records.** Master B.3 :624; **(new)** register FS_OTBL_RA_002's description and FS_OTBL_002's raw_analysis_notes
  ("8xu32 (format=2, ...)"); errata: one (with the bootstrap's widths).
- **Docs.** **(new)** `structures/object_table.md` :26 ("Record format (u32)" -> a byte; +0x01..+0x03 0) and :27.
- **Website text.** `+0x00` is a byte (the record format, 2); `+0x01`..`+0x03` are 0.
- **Evidence.** Settled: written as a byte (26100.9818, 17134); 0 in +0x01..+0x03 on every row.

### tables-O4
- **Structure.** Object Table rows: the payload.
- **Impact level.** Low -- the master follows the docs.
- **Records.** Master B.3 (an addition).
- **Docs.** None: `structures/object_table.md` :22, :144 already name the next file id.
- **Evidence.** Settled: two readings of the writer, the two readers and the 3.11 test (the second reading; the lead,
  `consolidation/LEAD_READINGS.md` O4).

### tables-O5
- **Structure.** Object Table rows: +0x18, the LSN, in redo.
- **Impact level.** Medium -- for log analysis: a redo record is applied only when the row's LSN is not above the
  record's; no tool change.
- **Records.** Master B.3, the LSN rows (E104).
- **Docs.** **(new)** `structures/object_table.md` :32-33 may add the clause (optional).
- **Website text.** (optional) The row's LSN (`+0x18`) decides whether a redo record is applied: only when the row's
  LSN is not above the record's.
- **Evidence.** Settled: found by the second reading, read again by the lead.

### tables-O6
- **Structure.** Object Table root data: bytes 0x18-0x1FF.
- **Impact level.** Low -- a coverage row for constant bytes.
- **Records.** Master B.3 (one row, NOT_TESTED).
- **Docs.** **(new)** `structures/object_table.md`, the root-data table (:95-100): the same row -- not asked by the item,
  added so that the page and the master agree.
- **Website text.** The root data's bytes 0x18-0x1FF: neither written nor read by the driver.
- **Evidence.** Settled as a constant: 0 on 120 of 120 volumes (both copies), no reader or writer (two readings).

### tables-O7
- **Structure.** Object Table rows, the legacy (pre-3.10) value: the 32 bytes after the payload.
- **Impact level.** Medium -- new for examiners: those bytes can hold kernel memory (path fragments, pointer-like
  values), not file-system data; no tool change.
- **Records.** Master B.3 legacy section (:636): one row.
- **Docs.** `structures/object_table.md`, the legacy section (:46-67): one paragraph.
- **Website text.** In the legacy value, the 32 bytes the driver does not write keep whatever its memory held (they
  are not a field).
- **Evidence.** Settled: two readings of the 17134 writer; the 21H2 and 22H2 writers (fetched 2026-11-30) read twice
  (the lead, `consolidation/older_drivers_2026-11-30/READING.md`; an independent second reading the same day,
  `consolidation/second_reading_older_drivers/READING.md`): the same record, 0xC8 + the payload written, 0x28 more
  allocated, the last 8 zeroed -- 32 bytes unwritten after the payload rounded up to 8; the 23H2 driver sizes the record
  exactly (no tail). That the bytes are memory is an inference, stated.
  The files served by the symbol-server keys are later updates than the keys' labels (22000.65 -> .282, 22621.317 ->
  .378, 22621.7711 -> .7714): that the code is the labelled build's is likely, not proven.

### tables-O8
- **Structure.** Object Table rows: the counts.
- **Impact level.** Low -- counts.
- **Records.** Register FS_OTBL_RA_002 ("34,603 rows, 114 images" -> 87,780 rows of 120 volumes) and **(new)** master B.3
  :624, which quotes it.
- **Docs.** `structures/object_table.md` :200 gives "89,231 of 89,231 rows over 113 volumes": more rows on fewer volumes
  than the census.
- **Website text.** The counts at :200 move to the master and the register (the rule stays: the four header words are
  constant).
- **Evidence.** Settled: the docs' figure was taken with the tool's reader over the image folder of 2026-09-22 (list not
  kept); the same reader today gives on every verified volume the raw census's count (87,780 on 120) and 307 on each of
  the 4 damaged captures (raw: 107, verified references only) -- the readers agree, the image sets differ
  (`../census/o8_tool_walk_count.py`, 20:44:21-20:44:50Z).

### tables-O9
- **Structure.** Object Table rows: the tool's read (`build_object_map`).
- **Impact level.** Medium -- the tool reads the layout from the row; no corpus output changes (constant on 87,780 rows).
- **Records.** None; a changelog line; a test row whose +0x08 is not 0x18 (planted).
- **Docs.** `tools/internals.md` :60 (how the Object Table is read).
- **Website text.** `tools/internals.md`: the Object Table row is read through its own offsets (`+0x08`, the
  descriptor's length byte).
- **Evidence.** Settled (O1-O3); the new read proved by the planted row (no corpus row can show it).

### tables-A1
- **Structure.** Allocator rows (roots 1, 2, 12) and Integrity State rows (root 11): the key and the value's +0x00..+0x0F.
- **Impact level.** Medium -- the family of 8.1 / P1 / B3; no tool change.
- **Records.** Master B.5 :719-720 (P1's erratum).
- **Docs.** **(new)** `structures/integrity_state.md` :25-26 ("A copy of the key" -> the key, stored once);
  `structures/allocators.md` :27-28 do not say "copy" (none).
- **Website text.** The key is the value's first 16 bytes, stored once (not a copy).
- **Evidence.** Settled: two readings; key offset = value offset = 0x10 on 5,797 of 5,797 rows.

### tables-A2
- **Structure.** Allocator rows: the bitmap's bits past the range length.
- **Impact level.** Low -- a reader that counts the length's bits only (as the docs say at :45) is not affected.
- **Records.** Master B.2 (one sentence) and **(new)** the invariant at master :514 / :517.
- **Docs.** **(new)** `structures/allocators.md` :36 ("`free_count = range_length - popcount(bitmap)`", over the bitmap
  whose size :34 gives as `ceil(len/8)`): with bits set past the length it holds over the length's bits only -- say
  so, as :45 and master :512 do.
- **Website text.** The free count counts the bits of the row's length only; bits after the length can be set (a
  region made allocated is filled whole) and are not clusters.
- **Evidence.** Settled: the setter read twice on 26100.9818 (`MakeRegion`: the lead and the second reading) with the
  whole-byte copy (two readings); the 3.4 shape's 32-bit fill rests on 17134 `CreateRegion` + `RtlSetAllBits` (read
  twice), the routine's word fill an inference (stated).

### tables-A3
- **Structure.** Allocator rows: +0x15 and +0x16, their writer.
- **Impact level.** Medium -- says when +0x16 is written at all (Medium allocator, +0x15 > 1); no tool change.
- **Records.** Master B.2 :510-511.
- **Docs.** `structures/allocators.md` :32-33 and the warning :38-41: one clause each.
- **Website text.** `+0x15` / `+0x16` belong to the Medium allocator's rows: `+0x15` = 1, or 2 when the region carries
  its flag 0x200; `+0x16` is written only with that flag (a hint, not a count).
- **Evidence.** Settled: two readings and the disk (Medium 2 on 2,606 rows, 1 on the 72 rows of the 3.4 volumes).

### tables-A4
- **Structure.** Allocator root page: the summary's slots (0, 3-6, 7-51).
- **Impact level.** Medium -- slots 7-51 are decoded as the driver's allocation-zone entries (the tier field, the paired
  entry, the order; two fields not decoded); an open question narrows; no tool change.
- **Records.** Master B.2b :548-553; open questions Q17 (to slots 3-6 and the meanings of a and c).
- **Docs.** `structures/allocators.md` :76-90 (the slots table and one paragraph). Note: :182 and :220 ("allocation zones
  from 9 to 13") give another count than the entries' (at most 20; 2 or 4 on the corpus): to reconcile before the
  paragraph is written.
- **Website text.** Slots 7-51 of the Medium allocator's summary hold up to 20 entries {start, length, packed word}:
  the volume's allocation zones as the driver stores them; the packed word holds the zone's allocation type, how it
  shares its range with another zone, and a third field the driver recomputes when it reads them back. (The figures
  and the corpus forms: the master; :182 and :220 reconciled with it.)
- **Evidence.** Settled (2026-11-29 consolidation): the store, the load (b recomputed from the range) and the zone
  creator read twice (the lead; an independent second reading, `consolidation/second_reading_allocator_zones/`, one
  difference on a = 2 decided by the line and the corpus), the order once (the lead,
  `audit_allocator/ZONE_ENTRIES_READING.md`); the
  corpus forms 124 of 124; stated as open, not proposed: which allocations type 1 and type 2 serve, and which creator
  wrote the 3.4-formatted volumes' form (17134's `UpgradeFromPreRS3` builds its shape, as does 26100.9818's, read
  2026-11-30; 17134's `CreateForFormat` can too; the 17134 format path not read).

### tables-A5
- **Structure.** Integrity State (root 11): its rows as allocator rows.
- **Impact level.** Low -- E176 found again.
- **Records.** Master B.7 (a count).
- **Docs.** None: `structures/integrity_state.md` :36, :85 count the 124 volumes (126 compact + 2 bitmap rows), the census
  the 120 verified ones.
- **Evidence.** Settled: 124 rows on 120 volumes, every allocator prediction holding.

### tables-A6
- **Structure.** Allocator rows written by 17134: +0x16.
- **Impact level.** Medium -- on a row a 3.4 driver wrote, +0x16 is a checkpoint-clock stamp, not a count; the docs call
  it a count.
- **Records.** Master B.2 :511 (an addition).
- **Docs.** **(new)** `structures/allocators.md` :33 ("A running count the driver keeps") and the warning :38-41.
- **Website text.** On a row the Windows 10 driver wrote, `+0x16` is a 16-bit stamp of the checkpoint clock plus one,
  not a count.
- **Evidence.** Settled: found by the second reading, read again by the lead; disk: a bound on 285 of 285 rows.

### tables-A7
- **Structure.** Allocator rows: the driver's consistency check, and Insider's repair.
- **Impact level.** Medium -- new for examiners: on an Insider volume a wholly-set bitmap can be the driver's repair.
- **Records.** Master B.2 (one-reading text).
- **Docs.** `structures/allocators.md`: one sentence (no page says it: checked) -- after a second reading.
- **Website text.** When the Windows 11 24H2 driver writes an allocator row whose bitmap disagrees with its free count,
  it reports the inconsistency and writes the row unchanged, so a region with a free count of 0 and a wholly set bitmap
  is a full region. Insider builds (development builds; may change): the driver also forces such a region fully allocated, so on a volume an Insider build
  wrote, that form can also be the repair of an inconsistent row.
- **Evidence.** Settled: read twice (the second reading; the lead on 26100.9818 and the three Insider builds); no
  corpus case, which the item says.

### tables-A8
- **Structure.** Allocator rows: the counts.
- **Impact level.** Low -- counts.
- **Records.** Master B.2 / B.2a counts.
- **Docs.** **(new)** `structures/allocators.md` :224-226, :232 carry the same old figures (4,634 rows of 95 images;
  1,061 compact rows; 742 of 4,634; 268 of 281).
- **Website text.** The counts at :224-226 and :232 move to the master and the register.
- **Evidence.** Settled: the census (120 volumes).

### tables-S1
- **Structure.** Schema Table rows (roots 3 / 9): the definition across volumes; u32[15] / u32[16].
- **Impact level.** Medium -- a stated invariant is wrong (the definition depends on the cluster size and the writing
  driver); a parser comparing definitions across volumes would be misled; no tool change.
- **Records.** Master B.4 :671; errata: one.
- **Docs.** `structures/schema_table.md` :20; **(new)** u32[15] / u32[16] rows in the slots table (:22-33) -- not asked by
  the item, added so that the page and the master agree.
- **Website text.** The definition is the same for a schema id on volumes of one cluster size and one format era:
  u32[15] is the page size (computed when the schema is registered), u32[16] a quarter of it on most schemas; a few
  slots on some schemas follow the driver that first wrote the row.
- **Evidence.** Settled: the disk (3,498 rows); the page-size rule and the computation each read twice now (the lead
  read both).

### tables-S2
- **Structure.** Schema Table rows: the definition's layout; u32[1]'s label.
- **Impact level.** Medium -- a label corrected (the descriptor's offset, not a size) and the layout decoded; no tool
  change.
- **Records.** Master B.4 :672 and the added slots, keeping the blind reader's reservation on u32[6]; errata: one
  (u32[1]).
- **Docs.** `structures/schema_table.md` :25 (u32[1]) and the slots table (u32[10], [12], [14]-[17]); the labels of
  u32[6] ("Value-descriptor size", :26, master :672) and u32[18] ("System flag (0x01)", :30, master :673) may change with
  the layout.
- **Website text.** A 0x18-byte head (u32[0] the definition's size, u32[1] the descriptor's offset) and a 0x38-byte
  descriptor; u32[9] and u32[10] hold the schema id; u32[8] is the value a new table root takes at +0x06.
- **Evidence.** Settled: the layout read twice; u32[9] / u32[10] read twice (the lead); u32[6]'s 'size or tag' stays
  open in the text (the driver tests equality only).

### tables-S3
- **Structure.** Schema Table rows: u32[17], the flag bits.
- **Impact level.** Medium -- newly decoded; links the node header's bit 0x4 (4.4).
- **Records.** Master B.4 (an addition, its one-reading parts marked).
- **Docs.** **(new)** `structures/schema_table.md`: no u32[17] row today -- added so that the page and the master agree.
- **Website text.** u32[17] is a flags word: 0x1 selects other key rules and another insert path, 0x2 is the flag a
  node's +0x0D bit 0x4 follows, 0x4 marks the stream tables (key rules 0xB, and 0x2 with it).
- **Evidence.** Settled: every part read twice now (`InsertMetaRow` through `CmsTable::InsertRow`, the stream
  callbacks and 0x2 added with 0x4: the lead).

### tables-S4
- **Structure.** Schema Table and table root descriptor: u32[9], u32[10], u32[13] against the root's +0x00, +0x0C, +0x10.
- **Impact level.** Medium -- three table-root fields get their source; no tool change.
- **Records.** Master A.2b and B.4 (additions).
- **Docs.** **(new)** `structures/schema_table.md` :28-29 and `structures/btree_node.md` (the descriptor's fields): one
  sentence each.
- **Website text.** A table root's +0x00 is 0x28 + the schema's u32[13] (where the node header starts), its +0x0C /
  +0x10 the schema ids the driver checks.
- **Evidence.** Settled: disk 89,337 of 89,337; the placement and the comparison read twice (the lead:
  `UpdateEmbeddedTableSchema`, `CreateIndex`, `CheckIndexRootRecurse`).

### tables-S5
- **Structure.** Schema Table: the counts.
- **Impact level.** Low -- counts found again.
- **Records.** Master B.4 (none changed).
- **Docs.** None: `structures/schema_table.md` :39-48 give the same counts.
- **Evidence.** Settled.

### tables-P1
- **Structure.** Parent-Child Table (root 4) -- and master B.5's sentence about every table.
- **Impact level.** Medium -- a master claim about all tables is wrong (the key shared with the value on four tables);
  no tool change.
- **Records.** Master B.5 :719-720; register FS_PCTB_RA_001's raw_analysis_notes (reference_table.csv :330); errata: one,
  which amends **(new)** E50 (its Evidence, `errata.md` :535: "value-overlaps-key on 238/238 PCT rows and 0 elsewhere").
  The proposed sentence lists the tables measured; the records give a partial overlap on `$OBJ_LINK` rows too (master
  :868 "Key[8:] = Value[0:]", docs `attributes/OBJ_LINK.md` :48): the sentence must not read as a complete list.
- **Docs.** None: no page repeats "unique" (checked); `structures/parent_child_table.md` :50-55, :99-103 describe this
  table's own mechanism, which stays true.
- **Evidence.** Settled (A1, B3, 8.1's censuses).

### tables-P2
- **Structure.** Parent-Child Table: links whose child has no Object Table row.
- **Impact level.** Medium -- new for examiners: a Parent-Child row does not prove its child still exists.
- **Records.** Master B.5 (an addition).
- **Docs.** `structures/parent_child_table.md`: one sentence.
- **Website text.** A Parent-Child row is not proof that its child still exists: when a directory is moved and later
  deleted, the link to the directory it was moved out of can remain. For a directory that exists, every row measured
  names the directory that lists it.
- **Evidence.** Analyse deeper, narrowed: 73 rows on 4 volumes; the paths that can leave a link read (the commit's add /
  move / remove twice, the separate reservations, the doom, the unlink); the volumes' own logs (2026-11-30,
  `consolidation/lab_reuse_2026-11-30/`; read through the tool's own log parser, checked by the lead alone) show the child
  of 58 rows, and all 58 name a directory the child was moved out of before it was deleted; a move keeps the link up to
  date in general (no child with two rows on 124 volumes; every living directory's row names its listing parent on 17
  volumes, 400 of them directories the logs show moved -- the auditor's R2, two predictions failed). Left: which condition leaves the old link on a moved directory
  that is then deleted (static, in the commit's removal branch; a hypothesis: deleted before the move's update was
  committed), or a lab that moves and deletes directories (P3).

### tables-P3
- **Structure.** Parent-Child Table: the counts.
- **Impact level.** Low -- counts.
- **Records.** Master B.5 ("31,392/31,392", "238/238"); register FS_PCTB_RA_001.
- **Docs.** None (the page carries no count).
- **Evidence.** Settled: 85,845 rows on 120 volumes.

### tables-B1
- **Structure.** Block Refcount rows (root 6): value +0x81C.
- **Impact level.** High -- the docs invite decoding 4 bytes of stack memory as a field ("Not padding ... structured
  content"); no tool reads them.
- **Records.** Master B.6 :749 and **(new)** :751 ("+ 4-byte trailing @ 0x81C = 0x820"); register CT_BKRC_RA_003,
  CT_BKRC_RA_001 ("+ 4B trailing"); errata: one, on **(new)** E150's row (the audit's form, `AUDIT_BLOCK_REFCOUNT.md`
  :27-28).
- **Docs.** `structures/block_refcount.md` :32, :37-38; **(new)** :44 ("a 4-byte trailing field @ 0x81C"), :141, and
  `concepts/deduplication.md` :50 ("a 4-byte field @0x81C that ends the value"), :52 ("the same header and trailer").
- **Website text.** The bytes at +0x81C are not a field: the driver builds the value on its stack and these bytes are
  never written (they hold stack contents).
- **Evidence.** Settled: two readings and the blind reader; that the bytes are stack contents is an inference, stated.

### tables-B2
- **Structure.** Block Refcount rows: value +0x11..+0x13.
- **Impact level.** Low -- the reason for "the other three bytes vary".
- **Records.** Master B.6 :745.
- **Docs.** `structures/block_refcount.md` :28, :130; **(new)** `concepts/deduplication.md` :48-49 ("three bytes @0x11 not
  decoded") may take the reason too.
- **Website text.** +0x11..+0x13 are not written by the driver (the value is built on the stack).
- **Evidence.** Settled: two readings (the 0x820-byte value built on the stack, these bytes written by no line).

### tables-B3
- **Structure.** Block Refcount rows: the key and the value's +0x00..+0x0F.
- **Impact level.** Medium -- the family of 8.1 / A1 / P1; no tool change.
- **Records.** Master B.6 :743-744; register CT_BKRC_RA_001 and **(new)** CT_BKRC_RA_003's raw_analysis_notes ("key
  StartLCN/BlockCount mirrored at value +0x00/+0x08"); errata: one.
- **Docs.** `structures/block_refcount.md` :26-27; **(new)** :54 ("the key's `StartLCN`/`BlockCount` mirrored") and
  `concepts/deduplication.md` :48 ("a redundant copy of the start VLCN and cluster count").
- **Website text.** The key is the value itself (its first bytes), not a redundant copy.
- **Evidence.** Settled: two readings; key offset = value offset = 0x10 on 2,752 of 2,752.

### tables-B4
- **Structure.** Block Refcount rows: the cluster count of a compact row.
- **Impact level.** Medium -- a parser assuming 0x400 on every row misreads the compact rows of other lengths (7 of 28);
  no tool change.
- **Records.** Master B.6 :735, :744; register CT_BKRC_RA_002; errata: one.
- **Docs.** `structures/block_refcount.md` :27 (:20 already gives the compact range).
- **Website text.** A long row covers 0x400 clusters; a compact row 0x400 or a multiple of it (merged neighbours, or
  what a cut leaves).
- **Evidence.** Settled: the disk (2,724 long rows 0x400; the 28 compact rows 0x400 or a multiple); the cause read
  twice (merges, the remainders of a cut: the lead).

### tables-B5
- **Structure.** Block Refcount: the counts.
- **Impact level.** Low -- counts.
- **Records.** Master B.6 (E150's 484,010).
- **Docs.** None: `structures/block_refcount.md` :138-139 give the same rows and volumes.
- **Evidence.** Settled: 483,982 non-zero entries in the long rows; E150's 484,010 adds the 28 compact rows' single
  counts (its census reads one u16 per compact row; 484,010 = 483,982 + 28 in its own output).

### tables-C1
- **Structure.** Container Index (root 10): the key and the row types, by driver.
- **Impact level.** Low -- an addition (two types more on 26100, 17134's type 4); no corpus row, no tool change.
- **Records.** Master B.8 (the rows NOT_TESTED: driver only).
- **Docs.** `structures/container_index.md` :9-12 (the types; "Like the other tables it is journaled" made exact), :18.
- **Website text.** From the driver (no volume measured holds a row): the key is the value's first 16 bytes: the
  container id, an index and a type. On the Windows 11 24H2
  driver, type 3 is the container's initial allocation bitmap and type 5 its current one, both written when a compaction
  creates a base container; type 7 holds the compression headers, and type 8 is removed with them. The Windows 10
  (1803) driver writes types 3 and 5 too, and keeps a compressed container's unit sizes as type 4 instead of 7. A volume
  holds rows only after a container was compacted or compressed.
- **Evidence.** Settled (static): read twice on 26100.9818 and 17134, compared (`consolidation/second_reading_container_index/
  COMPARISON.md`); the compare order and the type names (initial / current) are one reading and an inference; no corpus
  row can test the rows (a lab: P3).

### tables-C2
- **Structure.** Container Index: the values of types 3 / 5, 7 and (17134) 4.
- **Impact level.** Low -- the master gains the layouts; static only.
- **Records.** Master B.8 (two tables, NOT_TESTED: driver only).
- **Docs.** `structures/container_index.md`: the layouts in short (replacing "not decoded here").
- **Website text.** From the driver (no volume measured holds a row). On the Windows 11 24H2 driver, types 3 and 5: a 0x30-byte header (the key, the container's first
  virtual cluster -- as the driver computes it --, the bit count, the bitmap's offset 0x30), then one bit per cluster of
  the container. Type 7: a 0x40-byte header (the key, the
  uncompressed and the compressed span, flags, the unit count, the checksum type), then each unit's end offset in the
  compressed span and, when its flag says so, a checksum of each compressed unit that the driver verifies on read.
  Type 4 (Windows 10): a 0x30-byte header, then each unit's compressed size (0xFFFF for a unit stored raw).
- **Evidence.** Settled (static): two readings, one disagreement (type 7's +0x28) decided by the line; no corpus row.

### tables-C3
- **Structure.** Container Index: the counts and the empty root page.
- **Impact level.** Low -- counts.
- **Records.** Master B.8's notes.
- **Docs.** :15 and :29 keep the rule only (C1's last sentence), no corpus count.
- **Evidence.** Settled: 0 rows on 124 volumes; the root page against four predictions, 124 of 124.

### tables-SD1
- **Structure.** Security descriptor table (OID 0x530): the value (the 12-byte wrapper and the descriptor).
- **Impact level.** Low -- the master follows its docs.
- **Records.** Master C.12 (one table, which says the wrapper's writer was not read).
- **Docs.** None: `structures/security_descriptors.md` :21-30 already give the wrapper.
- **Evidence.** Settled: the wrapper's writer read twice (`GetSharedSecurityFromDescriptorUnsafe`: the second reading
  and the lead), the key's stored order read twice (:460778), 4,349 of 4,349 rows; the tool reads the rows (`security`);
  the blind 10 %: 0 of 2 against. Round 2b: the hash on disk, 4,349 of 4,349 (`census/security_census.py`).

### tables-SD2
- **Structure.** Security descriptor table: the counts.
- **Impact level.** Low -- counts.
- **Records.** Master C.12 :1780 (E181's "4,405 of 4,405" -> 4,349 of 4,349 on the 120 verified volumes; the populations
  differ); errata E181 (:3902) is cited, not rewritten.
- **Docs.** `structures/security_descriptors.md` :141-142 (the generation "1 on all 4,405": the same measure, re-measured
  4,349 of 4,349); :120 ("4,405 on 124 volumes", the hash recomputed) stays: this census did not repeat it.
- **Website text.** The counts at :141-142 (and :120) move to the master and the register.
- **Evidence.** Settled: the census.

### tables-R1
- **Structure.** Reparse index rows (OIDs 0x540 / 0x541): key +0x00.
- **Impact level.** Medium -- "coincidental" is wrong: the two u16 choose how the table sorts; no tool output.
- **Records.** Master C.8 :1687; register FS_REPS_RA_001 (its description: "a coincidental LE re-read of this u32");
  errata: one.
- **Docs.** `structures/reparse_points.md` :21.
- **Website text.** +0x00 is two u16 (the key's type fields), not one u32.
- **Evidence.** Settled: two readings, the blind reader, 8,126 of 8,126 -- for this table. Not proposed: whether the
  0x80000001 / 0x80000002 "markers" of other pages and the pitfalls are key types with this flag (the per-object audit,
  C.0b, tests it; until then the other pages keep "marker").

### tables-R2
- **Structure.** Reparse index rows: key +0x08 / +0x10.
- **Impact level.** High -- an examiner reads a junction's or directory symlink's own OID as "the directory it was created
  in"; with R8 (a) the tool output changes on 269 rows.
- **Records.** Master C.8 :1689-1690 and **(new)** :1692 ("the file's 128-bit reference (entry ordinal +
  home/creation-directory OID ...)"); register FS_REPS_RA_001; errata: one (narrower than the evidence; E67, about files,
  untouched).
- **Docs.** `structures/reparse_points.md` :23 (with "(2–32 observed)"), :24, :84 ("the FileRef whose home half the
  index key's 0x10 field records"); `attributes/REPARSE.md` :25-26, :41-42 and **(new)** :51 ("the creation-OID + ordinal
  identity carried in each key"); `concepts/file_ids.md` :165-166 (true for a file: add the directory case).
- **Website text.** +0x08..+0x17 are the reparse-bearing object's 16-byte reference: for a file, its id in its home
  directory and that directory's OID; for a directory (a junction, a directory symlink), 0 and its own OID. ("(2-32
  observed)" goes.)
- **Evidence.** Settled: the 16-byte reference two readings and the blind reader; the directory form {0, its OID} read
  twice (the lead: `RefsExecuteUnderOpenedDirectoryById`, the USN reader) and the disk.

### tables-R3
- **Structure.** Reparse index: the row order.
- **Impact level.** Low -- an addition (the order); no tool change.
- **Records.** Master C.8 :1681.
- **Docs.** `structures/reparse_points.md` :26 (:22 "the primary sort key" stays true).
- **Website text.** The rows are sorted in the key's binary order: the u16 at +0x00, then the tag, then the
  reference's words (low half first).
- **Evidence.** Settled: two readings and the blind reader; 118 of 118 leaf pages.

### tables-R4
- **Structure.** Reparse index: the failover pair 0x540 / 0x541.
- **Impact level.** Medium -- answers what E129 left open ("which copy the driver reads first was not read"): 0x540 is
  read first; "neither is a primary" stays true (both written, either serves); the tool's R8 (b) follows.
- **Records.** Master C.8; register FS_OTBL_RA_005; errata: E129 amended (its open sentence answered).
- **Docs.** `structures/reparse_points.md` :16 and `attributes/REPARSE.md` :8 ("neither copy is a primary": stay);
  **(new)** the mirror section :29-32 (the read order) and `structures/system_oids.md` :49-50 ("for the other two pairs,
  which copy it reads first was not read": answered for 0x540 / 0x541).
- **Website text.** Every insert and delete runs on 0x540 then 0x541; the enumeration reads 0x540 unless it fails, and
  a failed copy is rebuilt from the other when the volume allows; neither copy is a primary.
- **Evidence.** Settled: the dispatch read twice (the second reading; the lead: the order, the choice, the operation
  types).

### tables-R5
- **Structure.** Reparse index: a duplicate insert and a tag change, by build.
- **Impact level.** Medium -- a stated life cycle of the driver is corrected ("create/delete only" is wrong on Insider: a
  row can be re-keyed); no corpus case.
- **Records.** Master C.8 :1694 (its one-reading parts marked) and **(new)** :1690 ("the row is create/delete-only");
  **(new)** register FS_REPS_RA_001's description ("ONE row per reparse-bearing OBJECT (FCB), inserted by ..., deleted by
  ..."); errata: one (the Insider scope); the refusal scoped to 17134 and 26100.8115-.9818 (`RefsSetReparsePointInternal`
  not located on 26100.9974).
- **Docs.** **(new)** `attributes/REPARSE.md` :57-58 ("The row is inserted once per object by
  `RefsCreateReparsePointInternal` ..., and deleted by ..."). The tool's note under `reparse --index` (forefst.py
  :23844-23845, "inserts ONE index row per reparse-bearing OBJECT, when its reparse attribute is first created") stays
  true on 17134 and 26100 and is narrower on Insider (a re-key at a tag change): an optional text change, which would
  show in the samples' `reparse.index.txt`.
- **Website text.** A duplicate insert is deleted and inserted again on the Windows 11 24H2 driver and does nothing on
  the Windows 10 driver; a tag change is refused on both. Insider builds (development builds; may change): a caller that passes the expected old tag has the
  old row deleted and the new one inserted.
- **Evidence.** Settled: the 26100 retry and 17134's no-op read twice; Insider's conditions read twice on 29574 (once
  on 29659, stated); no corpus case (a lab on Insider could show a re-key: P3).

### tables-R6
- **Structure.** Reparse index (3.4): the root's row count +0x20.
- **Impact level.** Low -- explains a master caveat (the one-higher count).
- **Records.** Master A.2b :200 and C.8 (additions).
- **Docs.** None (no page carries the caveat).
- **Evidence.** Analyse deeper (optional): two readings of the floor (17134's counter the row count: read again by the
  lead); 14 root pages and 73 embedded descriptors, every one exactly one higher, all on volumes formatted at 3.4;
  that each table lost its last row under 17134 stays the inference -- a 17134 lab volume (one reparse point created
  and deleted) would show it (P3).

### tables-R7
- **Structure.** Reparse index: its creation at mount.
- **Impact level.** High -- the docs say 26100.9444 does not recreate a missing pair; every build read does (when bit 2
  of the mount's flags is set): what a mount does to a volume whose index was removed depends on it.
- **Records.** None (the master does not carry the claim).
- **Docs.** `structures/reparse_points.md` :63 (the website copy follows).
- **Website text.** Every driver read recreates a missing reparse index at mount when a mount condition holds (the
  page's sentence that the Windows 11 driver does not is removed).
- **Evidence.** Settled: the machine code read on two builds (26100.9818 by the second reading, 26100.9444 by the lead;
  the decompilations print a literal 0), 17134 / 26100.9974 / 29574 as they decompile, and both builds' AND re-read by
  the review (its other operand is the constant 1: the condition is bit 2 alone) and by the auditor (the stack slot's
  second write, a copy of the AND's result); the listings in `../audit_reparse_index/machine_code/`.

### tables-R8
- **Structure.** Reparse index: the tool (`reparse --index`, the directory walk, `fastsummary`'s count).
- **Impact level.** High for (a): `reparse --index -v` and `--json` change on 269 rows of 15 volumes (the text's
  "ObjectRef=(none)" and the JSON's `"ObjectRef": null` -> `OID:0x0`, and the JSON's `HomeOID` / `FileID` as `files` gives
  them; golden accounted); Medium for (b): the 0x541 fallback changes no corpus output.
- **Records.** None; a changelog line each.
- **Docs.** `tools/internals.md` (the reader, the fallback); `tools/forefst.md` :801 shows the command only; **(new)** for
  (b) :789 and :794 ("the reparse index object (OID `0x540`)"). Samples: none capture `reparse --index -v` or its JSON.
  The tool's outputs on the 15 volumes: `../auditor_1142/witness/tool/`.
- **Website text.** `tools/internals.md`: how `reparse --index` reads the pair and names a directory's own OID.
- **Evidence.** Settled: it takes R2's and R4's state (both settled now); the copies equal on 120 of 120.

### tables-R9
- **Structure.** Reparse index: the counts.
- **Impact level.** Low -- counts.
- **Records.** Master C.8 ("(2..32 observed)") and :2397 (the 0x541 row's "117/117"); register FS_OTBL_RA_005 ("117/117"
  -> 120 of 120), FS_REPS_RA_001 ("small 2..32", with R2).
- **Docs.** `structures/reparse_points.md` :23 ("(2–32 observed)", with R2); `attributes/REPARSE.md` :63 ("on 117 of 117
  corpus volumes"); **(new)** `structures/system_oids.md` :54 and :234 ("the two copies of every pair hold the same rows
  ... 117"): they cover four pairs -- change them when the other three are re-measured.
- **Website text.** The two copies of each pair hold the same rows (the counts at reparse_points.md :23, REPARSE.md
  :63 and system_oids.md :54, :234 move to the master).
- **Evidence.** Settled: the reparse pair 120 of 120 and the other three pairs 124 of 124 (the step named, done
  2026-11-29).

### tables-UP1
- **Structure.** Upcase Table (OIDs 0x8 / 0x7): the rows' roles and the in-memory array.
- **Impact level.** Low -- knowledge: a driver detail (how the array is built) beside a content measured constant;
  tools: none.
- **Records.** Master F.4 (the 0x7 / 0x8 rows, one clause).
- **Docs.** `structures/upcase_table.md` :11-18, :40-44 (one sentence).
- **Website text.** The driver reads the table in key order -- the name, the entry count, then the entries -- and
  builds a 65,536-entry array; on the Windows 11 24H2 driver any entry the table does not hold maps to itself. Insider builds (development builds; may change):
  the same.
- **Evidence.** Settled: the loader read twice on 26100.9818 (the lead; the second reading, its frame corrected); the
  content 248 of 248 copies; the 17134 / Insider sizing difference one reading (stated).

### tables-LF1
- **Structure.** Logfile Information Table (OIDs 0xA / 0x9): its rows.
- **Impact level.** Low -- knowledge: a row the master did not list (the table's name); tools: none (`mlog` reads key
  1).
- **Records.** Master E.1a (the measured line).
- **Docs.** `structures/mlog.md` or `system_oids.md` where the table is described (one clause).
- **Website text.** The table holds two rows: its name (key 0) and the log's location (key 1).
- **Evidence.** Settled: 124 of 124 volumes, both copies; the reader of key 1 read twice (master E.1a, the second
  reading); the blind 10 % disagreed on key 1's +0x18 and was decided for the records by the driver and the disk (the
  item's text).

### tables-VI1
- **Structure.** Volume Information, the 0x520 value: +0xB0.
- **Impact level.** Medium -- knowledge: a field newly decoded (the checksum type recorded at an upgrade); an examiner
  can tell an upgraded volume by it; tools: none.
- **Records.** Master F.4b (the 0x0520 row).
- **Docs.** `structures/volume_info.md` :37-44 (one row), :49-51.
- **Website text.** +0xB0 holds the volume's checksum type on a volume that was upgraded: the driver writes it when it
  rewrites the version; it is 0 on a volume that was never upgraded.
- **Evidence.** Settled: the writer read twice (the lead, the second reading); the VCB field's source one reading (the
  lead, `InitializeVcbFromBootSector`); the disk: 2 on the 4 upgraded volumes, 0 on 120.

### tables-VI2
- **Structure.** Volume Information, the 0x520 value: +0x84 (the flags word).
- **Impact level.** Medium -- knowledge: a field newly decoded in part (its setters and readers); the bits 0x80 /
  0x100 of the older formats observed, not decoded; tools: none.
- **Records.** Master F.4b (a new row).
- **Docs.** `structures/volume_info.md` :49-51.
- **Website text.** +0x84 is the volume's flags word. The driver keeps some volume settings there (scrubbing, the
  persistent volume state, a change-journal operation in progress); volumes formatted before 3.10 carry two more bits,
  0x80 and 0x100, whose meaning is not read.
- **Evidence.** Settled for the setters and readers (read twice); stated as open: who sets 0x80 / 0x100 (a 3.4-3.9
  format, not read) and what each bit means beyond the code that sets it.

### tables-VI3
- **Structure.** Volume Information: the verify block (key 0x540's cluster).
- **Impact level.** Medium -- knowledge: the docs' open "what reads the block back" answered, and the block's
  difference from the row explained (an indication that the last writable mount was the first by its driver); tools:
  none.
- **Records.** Master F.4b (the 0x0540 row, E178).
- **Docs.** `structures/volume_info.md` :66-69.
- **Website text.** The verify block holds the volume-information value as the last writable mount found it, before
  that mount wrote its own driver version; the scrub checks it. A block that differs from the row in those bytes shows
  that the last writable mount changed them: an indication that this mount was the first by its driver (after the
  format, or after another driver), not a record of the volume's mount history.
- **Evidence.** Settled: the mount's order and the scrub's reader read twice (the second reading; the lead); the disk:
  35 of 35 differing blocks fit (34 no stamp with bit 0x4, 1 the previous driver's stamp); bit 0x4 set by the format
  is an inference (stated). Round 2b: a block without the stamp <-> the last mount within 2.0 s of creation, 34 of 34;
  the 89 equal blocks have gaps of 28.7 s or more (a separate script over the census's stored output; "one mount"
  inferred).

### tables-VI4
- **Structure.** Volume Information, the 0x520 value: the zero ranges and +0x98.
- **Impact level.** Low -- knowledge: bytes with no row get one ("0, not read"); tools: none.
- **Records.** Master F.4b (rows for the ranges).
- **Docs.** `structures/volume_info.md` :49-51 (one sentence).
- **Website text.** The other bytes of the value are zero and not read by the driver, except +0x98, which the driver
  reads at mount but does not write.
- **Evidence.** Settled as a constant: 0 on 124 of 124; no reader or writer for the zero ranges and no writer of +0x98
  (two readings).

### tables-VI5
- **Structure.** Volume Information, the 0x520 value: what the tool shows of it.
- **Impact level.** Low -- tools: an optional feature (two more fields in `summary`); a golden change on every `summary`
  row if done; knowledge: none.
- **Records.** None; a changelog line if done.
- **Docs.** `tools/` reference and internals pages of `summary` (if done).
- **Website text.** None now (a feature for a later release).
- **Evidence.** Settled: the fields' meaning (VI1, VI2); the tool's reads measured (`../audit_system_tables/readmap/`).

### tables-DA1
- **Structure.** `$DATA` rows: the E182 addition's counts on the four public samples.
- **Impact level.** Low -- counts; the conclusion is unchanged.
- **Records.** Errata: E182's 2026-11-28 amendment (`errata.md` :3961-3962); master :1506; register MD_DATA_RA_011 (its
  disk notes, three copies); `PLAN_1.14.2.md` :16 (a report).
- **Docs.** `attributes/DATA.md` :203 (and its website copy).
- **Website text.** `DATA.md` :203: "The flags read 1 in every row an index lists; a copy left unlisted in a page can
  read 0, nearly always with both size fields zero." (The four samples' counts move to the master.)
- **Evidence.** Settled: two independent scans (the auditor's and ours, each page read once) agree on every count; the
  population is stated in the text.

