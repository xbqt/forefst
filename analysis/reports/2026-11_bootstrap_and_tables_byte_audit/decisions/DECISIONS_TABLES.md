# The global tables' byte audit (1.14.3 scope): what to decide, with everything needed to decide it

> **Reviewed** 2026-11-29 (06:51:24-07:05:17Z) by an independent reader: `REVIEW_OF_DECISIONS_TABLES.md`, 28 findings
> (1 wrong, 18 imprecise, 9 notes). Each was checked against its source and applied (07:09:19-07:11:35Z); two needed a
> measurement, now made: the 7 Block Refcount rows whose length is not 0x400 are all compact (B4), and A4's zone boundary
> 0x8000 is read from the image. The copy before the review: `DECISIONS_TABLES.md.before_review`. Sections SD (security
> descriptors, added 07:32:33Z) and R (the reparse index, added by 07:49:23Z), written after it, had **their own review**
> (10:47:36-11:00:03Z): `REVIEW_OF_SD_R.md`, 18 findings (2 wrong, 8 imprecise, 8 notes). Each was checked against its
> source (the census lines, the decompilations, the machine code with r2) and applied (by 11:06:33Z); the two wrong: R2 / R8's
> "14 volumes" is 15 (two images share a file name; the summary is now keyed by path,
> `../census/reparse_index_dir_summary.py`), and R7's "(and a second condition)" -- the AND's other operand is the
> constant 1. The copy before: `DECISIONS_TABLES.md.before_sd_r_review`. The review of the added fields
> (`REVIEW_OF_ITEM_FIELDS.md`) corrected R1's register column (FS_REPS_RA_001's description, not its notes); and the
> witness pack's tool outputs gave R8 the JSON's own key names (`ObjectRef`, `HomeOID`, `FileID`) (by 11:40:35Z; before:
> `DECISIONS_TABLES.md.before_fields_review`).
>
> **The auditor's review** (2026-11-29, `../auditor/review_1142/`: the review, the notes on every item, the scripts) was
> checked point by point and applied (before: `DECISIONS_TABLES.md.before_auditor_review`): A4 rewritten from the
> driver's load and order of the entries and their corpus forms (`../census/allocator_zone_entries_census.py`); B5's 28
> settled (E150's census counts the compact rows); R7 gains the stack slot's second write; O8 states its population, O9
> its test row; A7 waits for a second reading; S2, S3, SD1 and R5 mark their one-reading parts; and a new item, DA1 (the
> E182 counts: our scan read 176 pages twice; read once, the auditor's figures).
> The changes had their own independent review (`REVIEW_OF_AUDITOR_CHANGES.md`); its findings on this file (O8's
> population, A4's builds, DA1's block and two sentences, the auditor's public-sample lines on O2, B1, S1) were checked
> and applied (before: `DECISIONS_TABLES.md.before_changes_review`).

> **Round 2** (2026-11-29 evening; before: `DECISIONS_TABLES.md.before_round2`): the consolidation the maintainer asked
> for ("Consolidate" and "Analyse deeper" items: `../consolidation/`, the lead's readings and five independent second
> readings, each compared line by line) -- O4, S1-S4, B4, R2, R4, R5, A2, A4, A7 read twice now, R6 with 73 cases more;
> and the tables the maintainer moved into 1.14.2 ("we could add these 2 analysis to the v1.14.2?"): the system tables
> reached through the Object Table (Upcase, Logfile Information, Trash, heat engine, Volume Information), the security
> table's missing steps, and the Container Index's and Parent-Child's remaining steps (`../audit_system_tables/`).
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

Written 2026-11-29 for the maintainer, on their word of the same day ("continue the next structures"); the same form as
`DECISIONS.md` (the bootstrap structures; read its "How to read an item" for the fields and the forms of a
recommendation). **Nothing in the reference, the register, the docs or the tools has been changed.** The detail of each
audit is in its `../audit_<table>/AUDIT_*.md` and `WORKING.md`; every census, reading and blind check is there with its
times. Driver lines: `Function build :N` is a line of that function's export file, `refs.decomp.c :N` (26100.9818) or
`refs_win10.decomp.c :N` (17134) a line of the whole decompilation.

The first five tables had the bootstrap structures' steps: the byte map, the driver read twice, a corpus census (129
images, the 120 verified volumes counted apart from the 4 damaged captures), predictions, the tool's reads by measurement,
and a blind 10 % (rows drawn by a seed, whole rows given to a reader who sees only the bytes and the driver). The
Parent-Child table's lead reading, first `AddParentChildLink` alone, then the add / move / remove paths and the doom,
was completed on 2026-11-30 (the readers, the repair unlink, 17134; `../consolidation/LEAD_READINGS.md`). The Container
Index, empty on every volume, had a census only until 2026-11-30: now both driver readings, predictions on its root page
(124 of 124) and the tool's step (section C).

| Table | Rows (verified) | Blind 10 % | Readings |
|---|---|---|---|
| Object Table (roots 0 / 5) | 87,780 | 0 of 2 against the readings (+0x0C against the master's label) | agree |
| Allocators (roots 1, 2, 11, 12) | 5,797 | 0 of 2 | agree |
| Schema Table (roots 3 / 9) | 3,498 | 0 of 2 | agree |
| Parent-Child (root 4) | 85,845 | 0 of 2 | agree |
| Block Refcount (root 6) | 2,752 (47 volumes) | 0 of 2 against the readings (+0x81C against the docs) | agree |
| Container Index (root 10) | 0 (empty on all 124) | not possible (no row); the root page 124 of 124 against predictions | agree, after 3 corrections to the lead (C) |
| Security descriptors (OID 0x530) | 4,349 | 0 of 2 | agree |
| Reparse index (OIDs 0x540 / 0x541) | 8,126 | 0 of 2 against the readings (both against the master's text) | agree |
| Upcase (OIDs 0x8 / 0x7) | 387 / 27 per copy (4 KiB / 64 KiB clusters) | 0 of 1 (the second field not given: the input's defect) | agree |
| Logfile Information (OIDs 0xA / 0x9) | 2 per copy | **1 of 2 against the records** (+0x18: decided by the disk and the driver for the records; LF) | agree |
| Trash (OID 0xD) | 0 listed (4 removed rows) | 0 of 2 (the key's +0x08: its value read, its meaning not found) | agree |
| Heat engine (OID 0x30) | 30,712 | 0 of 2 | agree |
| Volume Information (OIDs 0x500 / 0x501) | 3 per copy | 0 of 2 | agree |

## Found across the tables

1. **The key stored inside the value is not the Parent-Child table's exception: four of the six tables do it.** Master B.5
   (:719-720): "The PCT is unique on disk: value-overlaps-key on 238/238 PCT rows and 0 on every other table". The row
   header's key offset = value offset = 0x10 on every row of the Container Table (731,365 rows of root 7, 731,554 of root
   8), the four allocators (5,797) and Block Refcount (2,752), as on the Parent-Child table (85,845); in each the writer
   passes one buffer as key and value (two readings each). The Object Table (key at +0x10, value at +0x20) and the Schema
   Table (key at +0x10, value at +0x18) store the key apart. The master's and the docs' "redundant copy of key" rows
   (Container Table, Block Refcount) are the same mistake.
2. **Two tables carry driver memory that no code writes.**
   - The Object Table's legacy values (formats before 3.10): 32 bytes the 17134 writer leaves unwritten hold data on 915 of
     1,050 rows (16 volumes), among them UTF-16 path fragments and 8-byte kernel-range values.
   - Block Refcount (3.14): +0x11..+0x13 and the value's last 4 bytes (+0x81C) are bytes of a stack buffer no line writes;
     +0x81C is 0 on 2,500 of the 2,724 long rows and a 0xFFFFxxxx value on the other 224.

   For examiners: neither is file-system data; both are flagged here so that no one decodes them as fields. That they are
   stack or pool contents is an inference from the readings, not seen.
3. **The Schema Table explains three other structures' fields**: the table root's +0x00 = the schema's u32[13] + 0x28, its
   +0x0C / +0x10 = u32[10] / u32[9] (89,337 of 89,337 root pages); the node header's bit 0x4 = the schema's u32[17] bit 0x2
   (163,790 of 163,790 pages; `DECISIONS.md` 4.4).

## The decisions in blocks

| Block | Items | What it is | Recommendation |
|---|---|---|---|
| A. Wrong today | O1, O2, A1, S1, S2 (the label of u32[1]), P1, B1, B3, B4, R1, R2, R5, DA1 | the current statement is wrong or misleading | errata |
| B. Widths | O3 | a byte read as a u32 | erratum, with the bootstrap's widths |
| D. Additions | O4, O5, O6, O7, A2, A3, A4, A6, A7, S2, S3, S4, P2, B2, C1, C2, SD1, R3, R4, R5, R6, UP1, LF1, VI1, VI2, VI3, VI4 | true text gains a fact | additions (A4 also updates Q17) |
| N. New for examiners | O7, A7, P2, B1 | what an examiner sees and must not misread | docs paragraphs |
| E. Counts | O8, A5, A8, S5, P3, B5, C3, SD2, R9 | dated figures re-measured | accept all |
| F. Tool | O9, R8, VI5 | the tool trusts a layout the driver reads from the row; R8 a label and a missing fallback; VI5 an optional `summary` line | fix (O9, R8 (b): no corpus output change; R8 (a): 269 rows' ObjectRef); VI5 optional |
| G. Docs only | R7 | the docs wrong, the master silent | fix |

---

## O. Object Table (roots 0 / 5; `../audit_object_table/AUDIT_OBJECT_TABLE.md`)

Example (`win10refsmini`, OID 0x705, a legacy 248-byte value; the row from offset 0, the value at row +0x20):

```text
0020: 02 00 00 00 00 00 00 00 18 00 00 00 30 00 00 00    +0x00 byte 2 | +0x04 0 | +0x08 0x18 | +0x0C 0x30
0030: c8 00 00 00 08 00 00 00 39 00 00 00 01 00 00 00    +0x10 200 (the payload) | +0x14 8 | +0x18 the LSN
0040: d0 00 01 00 00 00 00 00 d1 00 01 00 00 00 00 00    +0x20.. the root's 4 LCNs
0060: 00 00 02 08 08 00 00 00 52 a2 58 21 68 0f 50 96    +0x40 the descriptor (type 2, offset 8, length 8), the digest
00e0: 00 00 00 00 00 00 00 00 02 00 00 00 00 00 00 00    +0xC8 the payload: next file id 2
00f0: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00    +0xD0..+0xEF: written by no code (17134)
0100: 01 00 06 00 01 00 00 00 28 fe 48 d9 02 dc ff ff    ... 0xFFFFDC02D948FE28
0110: 00 00 00 00 00 00 00 00                            the last 8 bytes, zeroed
```

### O1 +0x08 is the offset of the {LSN, page reference} block, not a "key offset" (block A)

- **Now.** Master :626 `| 0x08 | 4 | Key offset | u32 | 0x18 | CORRECTED |`; docs `object_table.md` :28 `| 0x08 | 4 | Key
  offset (u32) | 0x18 on every row measured |`; register FS_OTBL_RA_002 / FS_OTBL_002 "key_off=0x18".
- **Proposed.** "LSN offset | u32 | the offset inside the value of the object's LSN (at it) and root reference (at it + 8);
  0x18 on every row".
- **Why.** Two readings: every reader uses it so (`GetObjectRecordOfIdentifier` 26100.9818 export :101-122, 17134
  `GetDurableLsnFromRow` :12-18); no reader compares it. Disk: 0x18 on 87,780 of 87,780.
- **Impact.** Master one row; docs one row; FS_OTBL_RA_002's description and FS_OTBL_002's raw_analysis_notes. No tool
  output (the tool does not read it: O9).
- **Recommendation.** Accept; erratum.

### O2 +0x0C has no reader (block A)

- **Now.** Master :627 `| 0x0C | 4 | Value offset | u32 | 0x30 | CORRECTED |`; docs `object_table.md` :29 the same;
  the register "val_off=0x30".
- **Proposed.** "(not decoded) | u32 | written 0x30 by every writer, whatever the digest length; no reader found".
- **Why.** Two readings (`ConstructObjectRecord` 26100.9818 export :51, 17134 `FormatObjectRecord` :30; no reader in 17134,
  26100.9818, 29574) and the blind reader, who also ruled out every size or offset reading of 0x30 on its 8 rows (the LSN +
  reference would be 0x38 / 0x50, the reference 0x48 on SHA-256). Disk: 0x30 on 87,780 of 87,780.
- **Impact.** Master one row; docs one row; the register's label. No tool output.
- **Public samples (the auditor):** on the SHA-256 sample (`wininsiderrefs8gtest2`) the reference is 0x48 bytes and +0x10 is
  0x68, and +0x0C is still 0x30 (132 of 132): not a size or an offset of anything in the row.
- **Recommendation.** Accept; erratum (the label has no evidence).

### O3 +0x00 is a byte (block B)

Master :624 `| 0x00 | 4 | Record format | u32 | 2 ...`: written as the byte 2 after +0x00..+0x17 are zeroed (26100.9818
`ConstructObjectRecord` :46-49, 17134 `FormatObjectRecord` :23-28; no reader); +0x01..+0x03 0 on all. **Recommendation.** Accept; erratum, with
the bootstrap's widths (`DECISIONS.md` block B).

### O4 The payload is a directory's next file id (block D)

The master's rows give +0x10 / +0x14 only; the docs (`object_table.md` :144) already name it. Add to the master: "8 bytes,
set only by `SetObjectRecordPayload` (redo 0x10): the directory's next-file-id counter, read back by
`RefsGetNextFileIdFromObjectTable` (26100.9818 export :42); below 3.11 the counter comes from the directory's $SI +0x58" (the
second reading; read again by the lead, `../consolidation/LEAD_READINGS.md` O4: the writer `RefsPersistNextFileId`
refs.decomp.c :153340-153365 fills the payload on every version and, below 3.11, the directory's root data +0x58 too; the
reader at open, `RefsUpdateIndexScbFromAttribute` :484576-484614, takes $SI +0x58 below 3.11 and the payload from 3.11,
refusing a payload shorter than 8 bytes with 0xC0000518; `RefsGetNextFileIdFromObjectTable` is the repair path's
reader). The master's sentence gains: "below 3.11 the driver writes both places and reads $SI +0x58". Disk (the 120 verified volumes): +0x14 = 8 on 86,467 rows; 0 on 1,313 = the ten system objects 0x7-0xA,
0xD, 0x500, 0x501, 0x530, 0x540, 0x541 on each of the 120 (1,200), 0x30 on the 108 volumes at 3.10 and later (the 3
hand-edited included), 0x40 on 5. **Recommendation.** Accept; addition.

### O5 +0x18 decides whether a redo record is applied (block D)

`ShouldPerformRedo` applies a record only when the row's LSN is not above the record's (26100.9818 refs.decomp.c :255840,
:255862; found by the second reading, read again by the lead). An addition to the LSN rows (E104). **Recommendation.** Accept.

### O6 The root data's bytes 0x18-0x1FF (block D)

Master B.3 has rows for 0x00-0x17 only and the prose "On the 12 volumes of 3.4, 3.7 and 3.9 the 512 bytes are zero"
(:617). Proposed row: `0x18 | 488 | (not decoded) | bytes | 0 on 120 of 120 volumes (both copies); no reader or writer
found (two readings) | NOT_TESTED`. **Recommendation.** Accept; addition.

### O7 The legacy value's 32 unwritten bytes hold memory residue (blocks D and N; new)

- **Now.** Nothing: the master's legacy section (:636) gives the length and the payload extent only.
- **Proposed.** Master: a row `0xC8 + the payload length rounded up to 8 | 32 | (not written) | bytes | no writer (17134); non-zero on 915 of
  1,050 legacy rows | NOT_TESTED`; docs `object_table.md`, one paragraph: "On a volume formatted before 3.10 the Object
  Table's older rows can carry, in 32 bytes the writer leaves unwritten, fragments of what the writing system held in
  memory -- path fragments, pointer-like values. They are not file-system data."
- **Why.** Two readings: the 17134 writer stops at 0xC8 + the payload, `NewLength` zeroes the last 8 bytes
  (`FormatObjectRecord` 17134 export :18-65; refs_win10.decomp.c :37625). Disk (`../census/object_table_tail_census.py`):
  non-zero on 915 of 1,050 legacy rows of 16 volumes (the 12 formatted at 3.4 / 3.7 / 3.9 and the 4 upgraded from them),
  the last 8 bytes 0 on 1,050 of 1,050. Examples: `e6}\DosDevices\M` (`win10refsmini` OIDs 0xA, 0xD), `ystem32\FVEAPI.D`
  (`win10refs5g64k`), 0xFFFFB087xxxxxxxx (`win10refs110g`, `win10refs2tspecials`), 0xFFFFDC02D948FE28 (above). The
  Windows 11 21H2 and 22H2 drivers (fetched 2026-11-30; two readings each: the lead, `../consolidation/older_drivers_2026-11-30/`,
  and an independent second reading, `../consolidation/second_reading_older_drivers/READING.md` section 2, which agrees
  and gives the range exactly -- from the payload's end to the last 8 bytes: 32 bytes after the payload rounded up to 8,
  plus the padding bytes to that boundary):
  the same record -- the value sized at the payload rounded to 8 + 0xF0, written to 0xC8 + the payload, the last 8 bytes
  zeroed (22000.282 :89309, :89380, :48549; 22621.378 :86696-86697, :86769, :41007) -- so on the 3.7 / 3.9 volumes the
  attribution rests on the drivers' code too; the 23H2 driver sizes the record exactly (no tail; both readings). The files served by the symbol-server keys carry later FileVersions than the keys' labels (22000.65 -> .282,
  22621.317 -> .378, 22621.7711 -> .7714): that the code is the labelled build's is likely, not proven.
- **Impact.** Master one row; docs one paragraph; no tool change (the tool does not read these bytes).
- **If not changed.** An examiner who decodes these bytes could take kernel memory for file-system metadata.
- **Recommendation.** Accept; addition (and the docs paragraph).

### O8 Counts (block E)

FS_OTBL_RA_002's "34,603 rows, 114 images" -> 87,780 rows of 120 volumes (2026-11-29: every leaf row of root 0, the
Object Table, on the verified volumes -- root 5, its copy, holds the same rows on 120 of 120 --
`../census/object_table_census.py`; the register's figure does not state its population, so the two are not compared row
for row); the root data's counter figures found again (99 of
the 112, above on 13). **The docs' 89,231 rows on 113 volumes, reconciled** (`../census/o8_tool_walk_count.py`, corpus
20:44:21-20:44:50Z): that figure was taken with the tool's reader (the dev tool's bootstrap and its tree walk from the
selected Object Table root, rows with a key of 16 bytes or more and a value of 64 or more; the command in
`RC3_1.13.0/CORRECTIONS.md` K162) over the images of the disk folder on 2026-09-22, whose list was not kept. The same reader
today: 89,008 rows on 124 volumes -- on each of the 120 verified volumes the same count as the raw census (87,780 in all),
and 307 on each of the 4 damaged captures of `win11refs2tmillionsofactions`, where the raw census, which follows verified
references only, reads 107. So the readers agree; the two totals differ by their image sets, and the September set cannot
be rebuilt. **Recommendation.** Accept: the register and the master give 87,780 rows of the 120 verified volumes (and the
1,228 of the 4 damaged captures apart); the docs line keeps the rule (the four header words are constant) without a count.

### O9 Tool (block F)

`build_object_map` (forefst.py :3936-3958) reads the LSN at the fixed +0x18, the slots at +0x20, the digest length at +0x44
and the digest at +0x48; the driver takes the block from +0x08 and the digest from the descriptor's byte +0x43. On the corpus
these are constant (87,780 of 87,780), so no output changes. Proposed: read them from the row, with a test row whose
+0x08 is not 0x18 (planted), which the new read must follow -- on the corpus no row can show it (the auditor's
condition). **Recommendation.** Accept in 1.14.3 (no golden change).

---

## A. Allocators (roots 1 Medium, 2 Container, 12 Small, 11 Integrity State; `../audit_allocator/AUDIT_ALLOCATOR.md`)

Example (`win10refsmini`, the Small allocator's row 0x24, 12 clusters; value at row +0x10):

```text
0010: 24 00 00 00 00 00 00 00 0c 00 00 00 00 00 00 00    the key = the value's first 16 bytes: start 0x24, length 12
0020: 0c 00 01 00 18 01 07 00 00 f0 ff ff 00 00 00 00    +0x10 free 12 | +0x12 flags 0x1 | +0x14 0x18 | +0x15 1 |
                                                         +0x16 0x0007 (17134: the clock stamp) | bitmap: bits 0-11 free,
                                                         bits 12-31 set (padding to the 32-bit word), the rest 0
```

### A1 The key is the value's first 16 bytes (block A, with P1)

Disk: key offset = value offset = 0x10 on every row of the four tables (5,797). Two readings (`RegionExToBPlusRow` 26100.9818
export :76-77). The erratum is B.5's sentence (P1). **Recommendation.** Accept; with P1's erratum.

### A2 The bitmap's bits past the length (block D)

- **Now.** B.2 says nothing of them.
- **Proposed.** "Bits past the length are set: on a volume still at 3.4 up to the end of the first 32-bit word, on later
  volumes to the end of the last partial byte, zero after -- a region made allocated is filled whole (26100.9818
  `MakeRegion`; 17134 `CreateRegion` with `RtlSetAllBits`, the 32-bit fill inferred)." (That a reader counts the length's bits only is already in
  master :512 and docs `allocators.md` :45; the set bits are the new part.)
- **Why.** Disk (`../census/allocator_padding_census.py`): the only rows with such bits are the Small allocator's row 0x24
  (12 or 3 clusters), one per volume: 9 of 9 on the 3.4 volumes the 32-bit shape, 111 of 111 elsewhere the byte shape. The
  bitmap is copied in whole bytes from memory (two readings). Who sets the bits (the lead, 2026-11-29,
  `../consolidation/LEAD_READINGS.md` A2): 26100.9818 `CmsAllocator::MakeRegion` fills a region made allocated with 0xFF
  over the allocator's whole region buffer (refs.decomp.c :133663-133667), so the bits after the length up to the end of the
  last partial byte stay set when the row is copied in whole bytes -- the shape on the volumes at 3.7 or later; 17134
  `CreateRegion` sets the row's bitmap with `RtlSetAllBits` (refs_win10.decomp.c :108151-108179), which gives the 3.4
  shape if that ntoskrnl routine fills whole 32-bit words (an inference: the routine is not in refs.sys). Which call makes
  the Small allocator's row 0x24 allocated at format: not read.
- **Impact.** Master B.2 one sentence. The tool counts the length's bits only already (forefst.py `alloc_row_counts`
  :2744-2746).
- **Recommendation.** Accept; addition.

### A3 +0x15 / +0x16 belong to the Medium allocator (block D)

Master :510 (+0x15 "Tier-dependent ... Medium = 1 on v3.4, 2 on v3.7+") and :511 (+0x16 "NOT a usable used count");
docs `allocators.md` :32-33, :38-41. Add: "`RegionExToBPlusRow` writes +0x15 = 1 + (the region's flag 0x200) and +0x16 only
with that flag (26100.9818 export :82-91); `BPlusRowToRegionEx` sets the flag only on the allocator built from root 1 when
+0x15 > 1 (:38)". Two readings + disk (Medium 2 on 2,606, 1 on the 72 rows of the 3.4 volumes; the others 1). The hint
equals the allocated count on Container 2,297 of 2,600, Medium (+0x15 2) 1,990 of 2,606, Medium (+0x15 1) 0 of 72, Small
245 of 395. **Recommendation.** Accept; addition.

### A4 The summary's slots 7-51 hold the allocation-zone entries; the Integrity State has no summary (block D)

- **Now.** Master :548-553 (B.2b) lists slots 0, 1, 2 and "3-8 | Undecoded"; docs `allocators.md` :80-83 slots 1, 2;
  `open_questions.md` Q17 asks about slots 3-8.
- **Proposed** (the auditor's answer check, section 3.4 point 2: "entries" for what is stored; the load's reading of b
  enters the master only after a second reading). "Slots 7-51 (+0x38..+0x19F) on the Medium allocator: up to 20 entries
  of 18 bytes {u64 start, u64 length, u16 packed}, which the driver writes from its allocation zones
  (`PersistToMaaSummary`) and reads back into them (`LoadFromMaaSummary`; both read on 26100.9818): in the u16, bits 8-10
  (a), 3-7 (b) and 0-2 (c). c is the zone's allocation type (1 or 2: the type `CopyEntriesByAllocationType` selects by;
  which allocations each type serves: not read); a says how the zone shares its range -- 0 alone, 1 the two types on one
  range (stored as one entry, read back as two zones, c = 1 and c = 2), 2 a second zone on a range another zone holds:
  type 1 on a type-2 zone's range, or, on a one-zone volume with a volume flag (VCB +0xD34 bit 0x800000 or +0xD38 bit
  0x1), type 2 on the whole range (`CreateForFormat` :204432-204442, :204460-204466); b is the storage tier of the range, which the load does not take from the entry but recomputes
  from the range (`GetStorageTierForRange`) -- 2 on every corpus entry; the entries are sorted by start, then by b, a and
  c, so two entries can hold one range; which allocations type 1 and type 2 serve is not read" (the store, the load
  and the creator each read twice: the lead and an independent second reading,
  `../consolidation/second_reading_allocator_zones/COMPARISON.md`; the order one reading, 26100.9818). On the corpus they run from 0 to the volume's end on 124 of 124, in three
  forms: (0,2,1) (1,2,1) on 98 volumes; (0,2,1) (0,2,2) on the 12 formatted at 3.4 (9, and the 3 upgraded from 3.4);
  four entries, the last two one range as (0,2,2) and (2,2,1), on 14. Slot 7 is 0 because it is the first entry's start;
  slot 0 a flags word on root 1 (bit 0 set by 17134, bit 1 by 26100 / Insider when the entries are written); slots 3, 4
  root-1 counters; slots 5, 6 read by `SetupGlobalReservations`, no writer found. The Integrity State's root page holds
  no summary (0 on 124 of 124)."
- **Why.** The entries: found by the second reading, the store read again by the lead (`PersistToMaaSummary` refs.decomp.c
  :209049-209073), and after the auditor's review the load (`LoadFromMaaSummary` :208113-208208, read twice now) and the order
  (`MsMetadataRangeCompareFn` :128069-128157; one reading, 26100.9818; `../audit_allocator/ZONE_ENTRIES_READING.md`); a and
  c from the zone creator (`CreateForFormat` :204336-204478 writes, per range, a first type-1 part with a = 0, on the
  volume's own tier the pair with a = 1, the rest as type 2 with a = 0 and the same range again as type 1 with a = 2 --
  the corpus's three forms; `CopyEntriesByAllocationType` :203958-204051 selects zones by c, typed `_EmsAllocationType`;
  the lead, 2026-11-29, and the second reading of the same day, which also found the other creators -- `ExtendSingleTier`,
  `Refresh` (tier 5 to type 1, tier 9 to type 2) and `UpgradeFromPreRS3` -- and that a pair `ExtendSingleTier` makes on
  two adjacent ranges is stored as one entry and read back on one range (noted, not proposed)); `UpgradeFromPreRS3` read
  by the lead too (2026-11-30, `../consolidation/static_steps_2026-11-30/READING.md`): 26100.9818's builds the (0,2,1)
  (0,2,2) shape (:216045-216067) but runs only when the summary's first u64 is 0 (:208088-208093), never so on the corpus;
  17134 has its own copy (refs_win10.decomp.c :185732, the same literals :185799-185819) and also `CreateForFormat`
  (:180067), and which of them wrote the 3.4 volumes' entries is not read (the 17134 format path);
  17134 `PersistToSummary` the same layout (the second reading only). The slots 0, 3-6 from the second reading only.
  Disk: `../census/allocator_zone_entries_census.py` (`../census/allocator/zone_entries_corpus_summary.txt`,
  14:00:58-14:01:40Z; 120 verified volumes and the 4 relaxed captures).
- **Example.** `win11refs2tsnapshots` (0x1FFFC000 clusters), the four entries: {0, 0xFA0000, 0x11}, {0xFA0000, 0x23D8000,
  0x111}, {0x3378000, 0x1CC84000, 0x12}, {0x3378000, 0x1CC84000, 0x211} -- (a, b, c) = (0,2,1), (1,2,1), (0,2,2), (2,2,1);
  `win11refstestmftecmd` (0xFC000): {0, 0x8000, 0x11}, {0x8000, 0xF4000, 0x111}.
- **Impact.** Master B.2b: the slot rows 3-8 and slot 0's row (:550 "Format: 2 on v3.7+ Medium, 1 on v3.4 Medium, 0 on
  Container/Small" becomes a flags word; its values stay: Medium 2 on 111 volumes, 1 on 9); docs `allocators.md` (one
  paragraph); Q17 narrowed to slots 3-6 and the meanings of a and c.
- **Recommendation.** Accept; addition, and Q17 updated.

### A5 The Integrity State rows are allocator rows (block E)

B.7 (E176) found again: 124 rows (122 compact, 2 bitmap), every allocator prediction holding. **Recommendation.** Accept.

### A6 17134's +0x16 is a checkpoint-clock stamp (block D)

`CreateRegion` writes `(vol+0x670 + 1) % 0x10000` when its caller passes no value (refs_win10.decomp.c :108124-108126),
else the caller's value (:108128-108129); vol+0x670 is the checkpoint's +0x60 (refs_win10.decomp.c `ReadLatestCheckpoint`
:45475). Found by the second reading, read again by the lead. Disk: on the volumes still at 3.4, +0x16 <= the chosen
checkpoint's +0x60 + 1 on 285 of 285 rows (a bound, consistent with the reading). So on a 3.4-written row +0x16 is not a
count. **Recommendation.** Accept; addition to the +0x16 row.

### A7 The consistency check and Insider's repair (blocks D and N)

A 26100 row write that finds the bitmap's clear bits unequal to +0x10 breaks into a debugger or raises an
allocation-inconsistency event and writes the row unchanged; Insider 29574 / 29659 / 29683 also force the region fully
allocated (+0x10 = 0, every bit set) -- read twice now (the second reading; the lead, 2026-11-29,
`../consolidation/LEAD_READINGS.md` A7: `RegionExToBPlusRow` 26100.9818 export :99-131, 29574 :100-118, 29659 :135-145,
29683 :137-147); no corpus case. For examiners: on an Insider volume a wholly-set bitmap can be such a repair.
**Recommendation.** Accept: the records, and the docs sentences in words, the Windows 11 rule first and the Insider
builds' behaviour apart (the item's website text: on Windows 11 24H2 such a row is reported and written unchanged, so a
free count of 0 with a wholly set bitmap is a full region; on a volume an Insider build wrote it can also be the
repair).

### A8 Counts (block E)

B.2's "4,634/4,634 bitmap rows, 95 images" -> 4,432 bitmap rows on 120 volumes; "1,061/1,061 compact rows" -> 1,365; B.2a's
five flag values, no other; the summaries' "268 of 281" found again. **Recommendation.** Accept.

---

## S. Schema Table (roots 3 / 9; `../audit_schema/AUDIT_SCHEMA.md`)

### S1 The definition is not "byte-identical across versions" (block A)

- **Now.** Master :671 "Per-table-type definition; **byte-identical across versions** for a given schema id"; docs
  `schema_table.md` :20 the same.
- **Proposed.** "The same for a schema id on volumes of one cluster size and one format era: u32[15] (+0x3C) is the page
  size (0x4000 on 4 KiB-cluster volumes, 0x10000 on 64 KiB ones), computed when the schema is registered; u32[16] (+0x40)
  is a quarter of it (0x1000 / 0x4000) on 34 schema ids and 0xFFFFFFFF on 0x4 and 0xE070; seven slots on six schemas
  follow the driver that first wrote the row (0x150 u32[14], 0xE060 u32[12], 0xE080 u32[17], 0xE090 u32[12] and u32[14],
  0xE110 u32[17], 0xE120 u32[17])."
- **Why.** Disk: 3,498 rows of 120 volumes (`../census/schema/sc_corpus_summary.txt`: u32[15] varies by cluster size on
  36 schema ids, u32[16] on 34 -- the 36 less 0x4 and 0xE070 --, each of the 34 between 0x1000 and 0x4000). Static: the lead
  read the page-size rule for +0x3C (`RegisterSchema` 26100.9818 export :56-61: the page size or 2); the second reading the
  computation (:96-104: an input of 2 becomes the larger of the cluster and the page size, an input of 8 a quarter of
  u32[15]) and that no slot is computed from the version -- both now read twice (the lead read :96-104 and the whole
  function for a version test, 2026-11-29, `../consolidation/LEAD_READINGS.md` S1).
- **Example.** Schema 0x130 on `win11refstestmftecmd` (4 KiB) u32[15] / u32[16] = 0x4000 / 0x1000, on `win11refs5g64k`
  (64 KiB) 0x10000 / 0x4000.
- **Public samples (the auditor):** u32[15] / u32[16] = 0x10000 / 0x4000 on the 64 KiB sample, 0x4000 / 0x1000 on the three
  others (117 rows).
- **Recommendation.** Accept; erratum.

### S2 The layout (block D; the label of u32[1] block A)

A 0x18-byte head (u32[0] = 0x50, u32[1] = 0x18 -- the descriptor's offset, which master :672 calls "key-descriptor size,
constant" and the docs (`schema_table.md` :25) "Key-descriptor size" --, u32[2..5] = 0) and a 0x38-byte descriptor at +
u32[1]: u32[6] = 0x38 (its size by the lead's reading; the blind reader left "size" or "fixed tag" open), u32[7] a u16
key-rules selector, u32[12] / u32[13] sizes (multiples of 8), u32[15] / u32[16] (S1), u32[17] flags (S3), u32[18] = 1 with
a feature: the lead and the second reading (`RegisterSchema` 26100.9818 export :53-90; `CommitSchema`). u32[9] / u32[10]
the schema id, written at registration: read twice now (the lead, `RegisterSchema` export :107-108, the definition's
slots of u32[9] / u32[10] take the id; `../consolidation/LEAD_READINGS.md` S2) -- u32[10] = the key on 3,498 of 3,498 rows.
u32[6]: the driver requires 0x38 (an equality, export :65, with a feature on) -- the descriptor is 0x38 bytes long, which
fits "size"; the code does not tell a size from a tag, so the reservation stays. u32[8] is the value a new table root's
+0x06 takes (`DECISIONS.md` 5.2).
The master's text keeps the blind reader's reservation: "u32[6] = 0x38, its size by one reading (the blind reader left
'size' or 'fixed tag' open)".
**Impact.** Master B.4 (the u32[1] label at :672 and the added slots); docs `schema_table.md` :25. **Recommendation.**
Accept; addition, and an erratum for the u32[1] label (master and docs).

### S3 u32[17]'s bits (block D)

Bit 0x1 selects other key rules and sends inserts to `InsertMetaRow`; bit 0x2 is the node header's bit 0x04 (Found 3,
`DECISIONS.md` 4.4) and is refused with key rules 0xF; bit 0x4 forces key rules 0xB and installs the stream callbacks, and
`RegisterSchema` adds 0x2 whenever 0x4 is set. Disk: every row with 0x4 (0x120, 0x1A0, 0x200, 0xE050, 0xE0F0: 378) has key
rules 0xB and 0x2 (378 of 378); 0x2 alone on 0x6, 0xE010, 0xE080, 0xE0B0. Two readings for the node link, for 0x2 refused
with rules 0xF and for the key rules of 0x1 and 0x4; `InsertMetaRow` (the insert path `CmsTable::InsertRow`, refs.decomp.c
:8449-8460), the stream callbacks and the 0x2 added with 0x4 (`RegisterSchema` export :112-121) read twice now (the lead,
`../consolidation/LEAD_READINGS.md` S3).
**Recommendation.** Accept; addition.

### S4 The Schema Table and the table roots (block D)

On 89,337 of 89,337 root pages the descriptor's +0x00 = the schema's u32[13] + 0x28, +0x0C = u32[10], +0x10 = u32[9]
(`../census/schema_root_link_census.py`); the driver places the node header at root + 0x28 + u32[13] and compares the root's
+0x0C / +0x10 with u32[10] / u32[9] (the second reading; read again by the lead: `UpdateEmbeddedTableSchema` refs.decomp.c
:224060-224063, `CreateIndex` :102327-102328, `CheckIndexRootRecurse` :108431-108437 -- which also accepts a root whose
+0x0C names another registered schema). The table root's rows (A.2b) gain their source. **Recommendation.**
Accept; addition (A.2b and B.4).

### S5 Counts (block E)

B.4's counts by version found again (3.4 15 / 12 / 27, 3.7 15 / 15 / 30, 3.9 16 / 15 / 31, 3.10 15 / 15 / 30, 3.14 13 / 16 / 29,
Insider 14 / 16 / 30, upgraded 17 / 18 / 35 and 18 / 18 / 36); u32[16] = 0xFFFFFFFF on 0x4 and 0xE070 wherever they exist.
**Recommendation.** Accept.

---

## P. Parent-Child (root 4; `../audit_parent_child/AUDIT_PARENT_CHILD.md`)

### P1 B.5's "unique" sentence (block A)

Master :719-720 "The PCT is unique on disk: value-overlaps-key on 238/238 PCT rows and **0** on every other table" ->
"key and value share their bytes on this table and on the Container Table, the allocators and Block Refcount" (Found 1).
**Impact.** Master :719-720; register FS_PCTB_RA_001: its description ("Value overlaps key (key_offset==val_offset
key_length==val_length)") stays true, but its raw_analysis_notes repeat the claim being corrected ("value-overlaps-key
238/238 PCT rows, 0 on all other tables", reference_table.csv :330) and change with it. **Recommendation.** Accept;
erratum (master and the register's notes).

### P2 Dangling links (blocks D and N; new)

73 rows on 4 volumes (`win11refs8gcompresszstddefault` 2, `win11refs2tmillionsofactionsv2` 3, `winsider` 3, `winsiderv2` 65)
name a child with no Object Table row. The second reading finds paths that leave a link after its child's row is gone (a
"doomed" Parent-Child table -- but the 4 volumes' boot sector flags are 0x66, bit 0x10 clear --; a table deleted with its
parent flag clear; the repair order); the lead's completed reading (2026-11-30) reads the repair unlink a second time
(`MsUnlinkDurableTableObject`, 26100.9818 and 17134: the Object Table row first, its status not tested, then the link
{the parent given, child} directly -- the repair caller passes the parent --, or, without a parent or when that delete
fails other than 0xC00001A8, the parent found by a scan for the child). **From the volumes' own logs (2026-11-30, without a
lab; `../consolidation/lab_reuse_2026-11-30/NOTES.md`)**: the log shows the child of 58 of the 73 rows, and **all 58 name a
directory the child was moved out of before it was deleted** (e.g. `win11refs8gcompresszstddefault`: 0x74a created in
0x73d, moved to 0x744, deleted there, row {0x73d, 0x74a}); the other 15 children are older than their logs (the logs read
through the dev tool's own parser, `mlog --parse -v`; checked by the lead alone). **A move does keep the link up to date
in general** (the auditor's R2, predictions written before each run, `../consolidation/round2b_answers/PREDICTIONS.md`):
no child has two Parent-Child rows on any of the 124 volumes (`../census/r2b_sd1_p2_census.py`,
`../census/round2b/r2b_corpus.jsonl`, 11:01:36-11:11:05Z -- the first prediction, that a move leaves its old link beside
the new, failed), and on 17 ReFS volumes (the dev set and the four with dangling rows; one relaxed dev-set capture could
not be read by the script) every row of a living directory names the directory that lists it (winsider 26,559 of
26,559, winsiderv2 53,192 of 53,192; `../consolidation/round2b_answers/p2_parent_check.txt` -- the refined prediction, a
living moved directory with a stale row, failed too), among them 400 living directories the logs show created and
moved within their windows (two or more parent-set records; `p2_moved_living2.txt`), so the test had cases to fail on. So the 58 are not a general trace of moves; they are
each a link to the directory the child left, the child (a directory) having been deleted after the move -- and only for
some such children (2 of 16, 2 of 5, 2 of 105, 1 of 9 of those whose whole history the logs hold). Which condition leaves
them is not read (a hypothesis to test: the directory deleted before the move's Parent-Child update was committed -- the
commit's removal branch tries the new parent, then the old one only when +0x198 is set: `CommitBoundSetUpdate`,
26100.9818 :74606-74662, `../consolidation/LEAD_READINGS.md`, one reading). For examiners (worded as the auditor's round 3 suggests): a Parent-Child row
is not proof that its child still exists: when a directory is moved and later deleted, the link to the directory it was
moved out of can remain; for a directory that exists, every row measured names the directory that lists it.
**Recommendation.** Accept; addition (a docs sentence).

### P3 Counts (block E)

B.5's "31,392/31,392" and "238/238", FS_PCTB_RA_001's "31392 entries on 76 images" -> 85,845 rows on 120 volumes.
**Recommendation.** Accept.

---

## B. Block Refcount (root 6; `../audit_block_refcount/AUDIT_BLOCK_REFCOUNT.md`)

Example (`winsider`, a long row; value at row +0x10):

```text
0010: 00 b0 47 00 00 00 00 00 00 04 00 00 00 00 00 00    the key = the value's first 16 bytes (start, 0x400)
0020: 01 65 41 5f 01 00 00 00 01 00 00 00 ...            +0x10 = 1 | +0x11..+0x13 65 41 5f (written by no line) | +0x14 1 | +0x18 1 (the total)
0820: ... 00 00 00 00 00 00 00 00 00 00 00 00 00 90 ff ff +0x81C = 0xFFFF9000 (written by no line)
```

### B1 +0x81C is not a field (blocks A and N)

- **Now.** Master :749 `| 0x81C | 4 | Not decoded | u32 | 0 on 2,500 of the 2,724 long rows; on the other 224 ... high half
  0xFFFF`; docs `block_refcount.md` :32 "Not padding: zero on most rows, structured content on the rest", :37-38 "Their
  meaning is undetermined"; register CT_BKRC_RA_003 "a 4-byte field at 0x81C..0x81F".
- **Proposed.** "(not written) | the 4 bytes after the 1,024 entries of a stack buffer no line writes on 26100 / Insider
  (17134 zero-fills them); no reader; 0 on 2,500 of 2,724, else 0xFFFFxxxx values -- stack contents (inferred)".
- **Why.** Two readings (`PersistCacheEntry` refs.decomp.c :235103 `ushort local_84c[1026]`, `Get` writes 0x800 bytes
  :234175 / :234178) and the blind reader (no reader in 17134, 26100.9818, 29574; 0xFFFF9000 cannot be a count).
- **Impact.** Master one row; docs one row and one sentence; CT_BKRC_RA_003, and CT_BKRC_RA_001's description ("+ 4B
  trailing"). No tool change (no tool reads it).
- **Public samples (the auditor):** +0x81C is 0xFFFF90B4 on 4 rows of `wininsiderrefs8gtest2` and 0 on the 103 other
  public rows.
- **Recommendation.** Accept; erratum (and a docs sentence for examiners).

### B2 +0x11..+0x13 (block D)

+0x10 is a one-byte local (`undefined1 local_858;` refs.decomp.c :235101); the three bytes after it are written by no line: master :745 and
docs `block_refcount.md` :28 "the other three bytes vary" gain the reason. 0 on 1,390 rows. **Recommendation.** Accept;
addition.

### B3 The key is the value, not a "redundant" copy (block A)

Master :743-744 "Start LCN (redundant) = key", "Cluster count (redundant) = key"; docs `block_refcount.md` :26-27 "Redundant
copy of key"; register CT_BKRC_RA_001 "StartLCN(redundant), BlockCount(redundant)". The row header's key offset = value
offset = 0x10 on 2,752 of 2,752; one pointer for key and value (refs.decomp.c :235196-235197; two readings). **Recommendation.**
Accept; erratum (with the Container Table's `DECISIONS.md` 8.1 and P1).

### B4 The compact rows' length (block A)

Master :735 (the key: "= **0x400 = 1,024** ... disk: key+0x08 = 0x400 on all measured rows") and :744 ("= key (**0x400 =
1,024**)"), docs `block_refcount.md` :27 ("Redundant copy of key (**0x400 = 1,024**)"), register CT_BKRC_RA_002
"block_count(u64 always 0x400)". Disk: 0x400 on 2,724 of 2,724 long rows; on the 28 compact rows 0x400 on 21 and a
multiple of 0x400 on 7 (0x800 on 3, 0xC00 on 2, 0x1000 on 2; `../census/block_refcount_form_census.py`,
`../census/block_refcount/brform_review.jsonl`, the 3 volumes that hold the 7, 07:07:17-07:07:18Z) -- merges of equal
neighbours (`OptimizeTablePage` refs.decomp.c :235003-235015) and the remainders of a 0x400 cut (`PersistCacheEntry`
:235165-235181): read twice (the second reading; the lead, `../consolidation/LEAD_READINGS.md` B4). Docs :20 already gives the compact
range ("a compact row covers 1,024 to 4,096 on the corpus"). -> "0x400 on a long row; a multiple of 0x400 on a compact
one". **Impact.** Master :735 and :744; docs :27; CT_BKRC_RA_002. **Recommendation.** Accept; erratum.

### B5 Counts (block E)

2,752 rows (2,724 long, 28 compact) on 47 volumes; 483,982 non-zero entries in the long rows. E150's 484,010 counts, besides
them, one entry per compact row: its census (`analysis/reports/v1.13.2/RC1D/rc3a/u/u_census.py` :67) reads a compact
row's single u16 at +0x1C (the count, 1 or 2) as an entry -- 484,010 = 483,982 + 28 in its own output (`u_census.json`).
So the master's figure becomes "483,982 non-zero entries in the 2,724 long rows, and the 28 compact rows' counts".
**Recommendation.** Accept.

---

## C. Container Index (root 10; `../audit_container_index/WORKING.md`)

Empty on all 124 ReFS volumes (one leaf root page, 0 rows), so every row fact below is the driver's: read twice on
2026-11-30 (the lead, `../consolidation/LEAD_READINGS.md`; an independent second reading,
`../consolidation/second_reading_container_index/READING.md`; compared line by line, `COMPARISON.md`: three points of the
lead's corrected, none of the second reading's). The disk steps possible without rows: predictions on the root page
(CI-P1 to P4, written before the run: +0x48 = 0xe, schema 0xe100, one empty leaf, descriptor +0x18 = +0x20 = 0) hold on
124 of 124 (`../census/ci_root_census.py`, 08:45:22-08:46:03Z); the blind 10 % cannot draw a row. The tool's step
(2026-11-29): forefst reads no row of this table: a container flagged as needing a missing Container Index row is read
through its one range, with the driver's refusal stated, and marked unreadable only when it is also compressed, compacted
or mapped by more than one range (dev forefst.py :3268-3282); its root page is checked with the bootstrap's roots (:2860).
A lab volume with a compacted or compressed container would test the rows (P3).

### C1 The key and the row types, by driver (block D)

- **Now.** Master B.8 :786: "a compacted container's allocation bitmap (key type 3) and a compressed container's
  compression headers (key type 7); key {u64 container id, u32 index, u32 type}"; docs `container_index.md` :9-10 the
  same two types, :12 "Like the other tables it is journaled" (its changes are logged by records of its own, C2), :18
  "the key and type 7 read twice, type 3 once".
- **Proposed.** "Key {u64 container id, u32 index, u32 type}: the value's first 16 bytes, stored once (as on the Container
  Table, whose rows carry type 1); compared type first, then id, then index (one reading). Types on 26100.9818: 3, the
  container's initial allocation bitmap, and 5, its current one -- inserted together, with the same bitmap, when a
  compaction creates a base container (`InsertNewContainerAllocationIndexes` :274736-274778; the names inferred from the
  functions); 7, the compression headers (`InsertContainerCompressionHeaders` :228122-228177, redo 0x1A); 8, removed
  with them (`DeleteContainerCompressionHeaders` :227433-227436), no writer found. 17134: 3 and 5 likewise (inserted 5
  then 3), and 4 for a compressed container's unit sizes instead of 7 (`InsertCompressionUnitOffsetsForContainer`
  refs_win10.decomp.c :205505-205600). A row missing that a compacted container needs: its flags take 0x80 | 0x800 (E120)."
- **Why.** Two readings (the lead; the second reading, Q1-Q3, Q7), compared; the key's compare order from the second
  reading alone (`CmsRulesCONTAINER::CompareKeys` :108040-108057; that 0xe100 uses it, inferred).
- **Impact.** Master B.8 (the types by driver); docs `container_index.md` :9-12, :18. No tool change (the tool reads no
  row).
- **Recommendation.** Accept; addition, the rows NOT_TESTED (driver only: no volume measured holds a row), the docs
  saying "from the driver".

### C2 The values' layouts (block D)

- **Now.** Master B.8 and the docs: "the values of types 3 and 7 are not decoded here".
- **Proposed.** Master B.8 gains two tables (static; no corpus row): **types 3 / 5** (26100.9818): +0x00 the key (index
  0), +0x10 u8 1, +0x14 u32 0, +0x18 u64 the container's first virtual LCN (the id shifted left by the volume's
  container shift + 1; inferred), +0x20 u64 the bit count (clusters per container), +0x28 u8 0x30 (the bitmap's offset),
  +0x30 the bitmap; length 0x30 + the bit count / 8; +0x11..+0x13 and +0x29..+0x2F not written by
  `InsertNewContainerAllocationIndexes` (whether the row buffer is zeroed: not read; on 17134 +0x10 is the volume
  container's first byte and +0x20 the entry's +0x18, one reading). **Type 7**: +0x10 /
  +0x18 the uncompressed span (start, length), +0x20 / +0x28 the compressed span (start, length), +0x30 u32 flags (0x2 the
  per-unit checksums follow; 0x1 a short last unit stored raw), +0x34 u32 the unit count, +0x38 u32 0x40 (the entries'
  offset), +0x3C u16 the checksum type; from +0x40 one u32 per unit, its end offset in the compressed span, then with flag
  0x2 one digest per unit (over the unit's compressed bytes, verified on read); length 0x40 + n x (4 + the digest's
  size). **Type 4 (17134)**: +0x18 / +0x20 the row's start and length in clusters, +0x28 / +0x2C the compressed offset and
  size, from +0x30 one u16 per unit (0xFFFF stored raw), at most 0x400 units, length 2n + 0x36; no checksum.
- **Why.** Two readings each (types 3 / 5: `InsertNewContainerAllocationIndexes` :274755-274769, `CopyContainerAllocationBitmap`
  :227254; type 7: the constructor :225753-225766, `GetTotalSize` :227997, :227040-227041; type 4: 17134 :205540-205593);
  one disagreement on type 7's +0x28 decided by the line (`COMPARISON.md` point 1). The table's changes are logged by
  dedicated records (0x18 re-runs the compaction, 0x19 deletes the headers, 0x1A inserts one; 0x1C is a compaction
  record that touches no row of this table), the generic insert /
  delete / update records switched off for it (the second reading alone, :228101 with :10582, :20280, :7268).
- **Impact.** Master B.8 (two tables); docs `container_index.md` (the layouts in short). No tool change.
- **Recommendation.** Accept; addition, the rows NOT_TESTED (driver only: no volume measured holds a row; the auditor's
  round 2b), the docs saying "from the driver".

### C3 Counts and the empty root (block E)

- **Now.** Docs :15 "empty on every corpus volume measured"; :29 "0 on every analysed image".
- **Proposed.** The master's B.8 notes: "0 rows on the 124 ReFS volumes (2026-11-30); the root page: +0x48 = 0xe, schema
  0xe100, one empty leaf, descriptor +0x18 = +0x20 = 0 on 124 of 124". The docs keep the rule only (the website rule): a
  volume holds rows only after a container was compacted or compressed.
- **Recommendation.** Accept; count.

---

## SD. Security descriptors (OID 0x530; `../audit_security/AUDIT_SECURITY.md`)

A partial audit: the byte map, a short lead reading of the row's insert (no second reading), the corpus census and its
predictions (4,349 rows of 120 volumes, all holding); the tool's reads and the blind 10 % were not run (a standard Windows
structure in a wrapper the docs already give).

### SD1 The master gains the value's layout the docs already give (block D)

- **Now.** Master C.12 has the 16-byte key only; docs `structures/security_descriptors.md` give the value: a 12-byte
  wrapper and a self-relative SECURITY_DESCRIPTOR.
- **Proposed.** In the master: the wrapper (u32 hash = key +0x0C, u32 generation = key +0x08, u32 entry size = the value's
  length) and the SECURITY_DESCRIPTOR at +0x0C; the writer: `GetSharedSecurityFromDescriptorUnsafe` (the hash a
  rotate-left-3-and-add over the descriptor's u32 words), read twice. The key's two labels stand (+0x08 the SecurityId's
  high half, the generation; +0x0C its low half, the hash): the driver stores the SecurityId {hash, generation} with its
  halves swapped (`RefsSecurityAddDescriptorToTable`, 26100.9818 refs.decomp.c :460778; the second reading, the line
  read again by the lead) -- a sentence the master can add.
- **Why.** Disk: 4,349 of 4,349 rows (`../census/security_census.py`, `../census/security/sd_corpus_summary.txt`): the
  wrapper's three words as stated; the descriptor revision 1, self-relative, its SIDs and ACLs inside the value; the
  generation 1 on all (key +0x08 = value +0x04); a NULL SACL (offset 0, SACL-present bit set) on 275 rows. Static: the
  wrapper's writer read twice (`../consolidation/LEAD_READINGS.md` SD1; the second reading,
  `../consolidation/second_reading_logfile_trash_heat_sd/` Q4); the blind 10 % (key +0x08, value +0x00): 0 of 2 against
  (the blind reader: key +0x08 the constant 1, its meaning not found; value +0x00 = the key's +0x0C). **The hash on disk**
  (the auditor's round 2b, R5; predicted before the run): value +0x00 = rotate-left-3-and-add over the u32 words of the
  descriptor (value +0x0C to the end) on **4,349 of 4,349** rows of the 120 volumes (`../census/security_census.py`, the
  test `wrap_00_eq_hash_rotl3_add`, `../census/security/r5_corpus.jsonl`, 11:20:20-11:21:02Z), as on his 37 public rows:
  the rule rests on disk as well as on two readings.
- **Impact.** Master C.12, one table (the value's rows added, one sentence on the key); no docs or tool change.
- **Recommendation.** Accept; addition.

### SD2 Counts (block E)

E181's "4,405 of 4,405 corpus rows" (key +0x00 = the value's length; master :1780, errata :3902) -> 4,349 of 4,349 on
the 120 verified volumes (2026-11-29; the populations differ). Docs `security_descriptors.md` :141-142 ("1 on all 4,405",
the generation) is the same measure, re-measured: 4,349 of 4,349; :120's "4,405 on 124 volumes" is the hash recomputed,
which this census did not repeat: unchanged. **Recommendation.** Accept.

---

## R. Reparse index (OIDs 0x540 / 0x541; `../audit_reparse_index/AUDIT_REPARSE_INDEX.md`)

Example (two rows of the blind input: a junction's on `winsider`, a WSL FIFO's on `win11refs2gtargeted`; the row from
offset 0, the key at +0x10, no value):

```text
0000: 28 00 00 00 10 00 18 00 00 00 28 00 00 00 00 00    the row header: key at 0x10, 24 bytes; value at 0x28, 0 bytes
0010: 01 00 00 80 03 00 00 a0 00 00 00 00 00 00 00 00    +0x00 u16 1 | +0x02 u16 0x8000 | +0x04 tag 0xA0000003 | +0x08 0
0020: 77 94 00 00 00 00 00 00                            +0x10 0x9477: the junction directory's own OID
0010: 01 00 00 80 24 00 00 80 02 00 00 00 00 00 00 00    (win11refs2gtargeted) tag 0x80000024 | +0x08 2: the file's id
0020: 02 07 00 00 00 00 00 00                            +0x10 0x702: the directory its reference names
```

### R1 +0x00 is read as two u16 (block A)

- **Now.** Master :1687 `| 0x00 | 4 | Marker 0x80000001 | Single-instance embedded-subrecord marker. (A u16/u16 split
  reads 0x0001/0x8000 in LE -- coincidental, not two fields.) |`; register FS_REPS_RA_001 "the key_type=0x0001/key_flags=0x8000
  split is just a coincidental LE re-read of this u32"; docs `reparse_points.md` :21 "Instance marker (u32) | 0x80000001
  (single-instance)".
- **Proposed.** "Written as the one u32 0x80000001 by every writer; the table's comparator (key rules 9, `KEY_PAIR`, on every
  build read) reads it as two u16: +0x00 (1) compared first, and bit 15 of +0x02 (0x8000), which selects the binary
  comparison of the key's u32 words from +0x04 (a clear bit would select an upcased UTF-16 comparison); the other 15 bits
  are written 0 and never read; no reader returns these 4 bytes."
- **Why.** Two readings and the blind reader: `CmsRulesKEY_PAIR::CompareKeys` (26100.9818 refs.decomp.c :45415-45420,
  :45425, :45499-45535; 17134 refs_win10.decomp.c :111838-111845); key rules 9 = KEY_PAIR on 17134 (`AddKeyRules(9, ...)`
  :115769-115773), 26100.9818 (the .rdata table, read from the binary) and 29574. Disk: +0x02 bit 15 on 8,126 of 8,126.
- **Impact.** Master one row (or two); docs `reparse_points.md` :21; FS_REPS_RA_001's description. No tool output (the
  tool checks the u32 only).
- **If not changed.** The record keeps calling "coincidental" the two bytes the driver uses to choose how the table sorts.
- **Recommendation.** Accept; erratum. (For the per-object audit, no claim now: the directory tables' file-id rows use the
  same form, 0x80000020, so the "markers" 0x80000001 / 0x80000002 may be key types with this flag.)

### R2 +0x08 / +0x10 name the object itself: for a directory, its own OID (block A)

- **Now.** Master :1689-1690: +0x08 "Small on disk (2..32 observed)"; +0x10 "FileRef word1 = **home (creation) directory
  OID** ... ReFS files have no own OID, so this is a directory's OID, not a per-file OID"; docs `reparse_points.md` :23-24
  the same ("The OID of the directory the reparse file was created in").
- **Proposed.** "+0x08..+0x17 = the reparse-bearing object's 16-byte file reference (FileInternalInformation returns
  its packed 64-bit form, `RefsPackFileId`; the USN v3 record carries the 16 bytes): for a file, its id in its home
  directory and that directory's OID (E67); for a directory -- a junction, a directory symlink -- 0 and its own OID."
- **Why.** The 16-byte reference: two readings and the blind reader (copied from the FCB, 26100.9818 refs.decomp.c
  :500181-500182). A directory's reference is {0, its OID}: the blind reader (`RefsReadUsnWorker` :420657-420662) and the
  disk; the second reading sees the case (+0xF8 = 0, +0x100 non-zero) without naming it; the lead read the directory
  case at its source (2026-11-29, `../consolidation/LEAD_READINGS.md` R2): a directory opened by its id gets an FCB whose
  reference is {0, the id} (`RefsExecuteUnderOpenedDirectoryById` :174386-174389), the form the USN reader takes as a
  directory (:420659-420665). Disk
  (`../census/reparse_index_dir_census.py`, 07:22:31-07:23:21Z; it reads 0x540): +0x08 = 0 on 269 of 0x540's 4,063 rows, on
  15 volumes (0xA0000003 161, 0xA000000C 108; winsider 78, winsiderv2 167; two of the 15 share the name
  `win11refslasttests.raw`); on 269 of 269 the tag's 4 bytes occur in the value of the object's own row (key type 0x10) at
  +0x10; on 0 of the 3,794 other rows.
- **Impact.** Master two rows; docs `reparse_points.md` :23-24, :84, `attributes/REPARSE.md` :25-26, :41-42 (each gives
  every key the creation-directory reading), `concepts/file_ids.md` :165-166 (scoped to a file: stays true);
  FS_REPS_RA_001. Tool: R8 (a).
- **If not changed.** An examiner reads a junction's own OID as "the directory it was created in".
- **Recommendation.** Accept; erratum (narrower than the evidence; E67, about files, untouched).

### R3 The row order (block D)

Master :1681 "Indexed by reparse tag + file reference"; docs :26 "Sorting by `(tag, ...)`". Add: "in KEY_PAIR binary order:
+0x00's u16, then the u32 words at +0x04 (the tag), +0x08, +0x0C, +0x10, +0x14 -- each u64 low half first, so not a numeric
u64 order above 2^32; with the high halves 0, (tag, +0x08, +0x10)" (+0x0C is 0 on every corpus row -- the ordinal is
below 0x10000 on 8,126 of 8,126 --, and +0x14 too, +0x10 being an Object Table OID on 8,126). Two readings and the blind
reader; disk (`../census/reparse_index_order_census.py`): 118 of 118 leaf pages with two rows or more, where the byte order
fails on 22 and (tag, +0x10, +0x08) on 116. **Recommendation.** Accept; addition.

### R4 The pair: both written, 0x540 read (block D)

Master C.8 names the pair; register FS_OTBL_RA_005 "a failover pair (neither copy a primary, E129)". Add: "every insert and
delete runs on 0x540 then 0x541; the enumeration reads 0x540 unless it fails, and a failed copy is rebuilt from the other
when the volume allows" (the second reading: 26100.9818 refs.decomp.c :58255-58333, :58761-58817; 17134 :60053-60075,
:60638-60679; the lead read the pair's creation, :489642-489695, and, 2026-11-29, the choice and the dispatch: 0x540 added first
(`MsCreateDurableFailoverTableObject` export :132-139, :189-195), the first table used when both are good
(`CmsFailoverBPlusTable::InitializeTables` :58794), a failed copy marked and rebuilt from the other unless the volume's
state forbids it (:58807-58817), the method run on the table in use and, for an operation whose type names both copies,
on the other with 0x100 (`InvokeTableMethodInternal` :58333, :58262); which operations name both is the second reading's,
and the write methods' types read by the lead (`AddToIndex`, `DeleteFromIndex`, `UpdateInIndex`: 0x101 / 0x200010101,
:150092, :224482, :225164) agree -- `../consolidation/LEAD_READINGS.md` R4). Disk: 0x540 = 0x541 on 120 of 120. This answers E129's
"which copy the driver reads first was not read"; its "neither copy a primary" (FS_OTBL_RA_005, docs `reparse_points.md`
:16, `attributes/REPARSE.md` :8) stays true: both copies are written and either serves. **Recommendation.**
Accept (now two readings).

### R5 Duplicates and tag changes, by build (blocks A and D)

- **Now.** Master :1694 "Inserted once by `RefsCreateReparsePointInternal` ... An in-place tag change is rejected
  (`STATUS_IO_REPARSE_TAG_MISMATCH`), so the row is create/delete only."
- **Proposed.** "A duplicate insert does nothing on 17134 and is deleted and inserted again on 26100 / Insider; a tag change
  is refused (0xC0000277) on 17134 and 26100.8115-.9818 (`RefsSetReparsePointInternal` was not located on 26100.9974); on
  Insider 29574 / 29659 / 29683 a caller that passes the expected old tag has the old row deleted and the new one
  inserted."
- **Why.** The 26100 retry: two readings (26100.9818 `RefsCreateReparsePointInternal` :51-62). 17134's no-op (0x40000000):
  two readings now (the second reading and the lead: `AddToIndex` refs_win10.decomp.c :71198-71206 returns 0x40000000
  without inserting when the lookup finds the key, and the caller raises only on a negative status). Insider's re-key:
  the delete-then-insert read twice (29574 `RefsSetReparsePointInternal` :471-473), its conditions twice now on 29574
  (:397, :503-506, :495-498, the lead) and by the lead on 29683 (:451-453, :483); on 29659 the delete-then-create is
  there (:474-477), its condition read once (`../consolidation/LEAD_READINGS.md` R5). No corpus case can show either.
- **Impact.** Master one bullet (29659's condition marked as one reading). No tool change.
- **Recommendation.** Accept; erratum (the Insider scope) and addition.

### R6 Why the 3.4 reparse index counts one row too many (block D)

Master :200 "on the v3.4 reparse-index table (OID 0x540/0x541) `+0x20` reads one higher than the leaf-walk (4 vs 3) ... a
stored-vs-walked off-by-one on that one table type, not a field reassignment". Add the cause: "17134's row delete restores
the table's row count when its old value was below 2 (`DeleteFromIndexInternal`, refs_win10.decomp.c :70779-70790; its undo
the same), so deleting a table's last row leaves the count at 1, and the offset stays; 26100 and Insider stop at 0
(refs.decomp.c :20326-20335)". Two readings (17134's counter is the row count: it goes to the root's +0x20, refs_win10.decomp.c
:82620-82621, read by the lead 2026-11-29 -- a second reading that took it for the page count by 26100's layout is
decided against, `../consolidation/second_reading_node_root/COMPARISON.md`). Disk: the 14 root pages one higher
(`DECISIONS.md` 5.4) are all reparse indexes of volumes formatted at 3.4, each exactly one higher, as the floor predicts;
**and 73 embedded tables more** (schema 0x1A0, the descriptors of tables inside rows, on the volumes formatted at 3.4 and
on one of them after its upgrade: `../census/embedded_child/NOTES.md`), each exactly one higher, none in +0x18; that each
lost its last row under 17134 is the inference. **Recommendation.** Accept; addition (master A.2b and C.8).

### R7 "26100.9444 does not create a missing one" is a decompiler artifact (block G)

- **Now.** Docs `reparse_points.md` :63 (website copy :71): "26100.9444 does not create a missing one; 17134 and Insider
  29574 create it at mount when a mount condition holds".
- **Proposed.** "Every build read creates the missing pair at mount when bit 2 of the mount's flags is set: 17134,
  26100.9444 / .9818 / .9974, Insider 29574."
- **Why.** The 26100.8115-.9818 decompilations print a literal 0 for `InitializeReparseIndexTable`'s create argument; the
  machine code passes a computed byte. 26100.9818: `mov r8b, bl` before the call at 0x140290069, bl = ([rsp+0xbc] >> 2) &
  r13b (the second reading). 26100.9444: the same before the call at 0x14028dafb, bl from [rsp+0xd4] = ([rsp+0xb4] >> 2) &
  dil (0x14028d6aa-0x14028d6b9; the lead, with r2). r13b and dil are the constant 1 -- `lea r13d, [r14+1]` /
  `lea edi, [r14+1]` right after `xor r14d, r14d` (26100.9818 0x14028eddc / 0x14028edf4 and 0x14028f18b / 0x14028f18e;
  26100.9444 0x14028c9f0 / 0x14028ca08 and 0x14028cd98 / 0x14028cd9b), no other write before the AND and no jump into the
  range from after it (the review, read again by the lead 2026-11-29); the stack slot is written a second time before it
  is loaded into bl (26100.9818 0x14028fda4, 26100.9444 0x14028d83c), from byte [rsp+0x96], itself a copy of the same
  AND's result (0x14028fc24 / 0x14028d6c0; the auditor, read again by the lead) -- so the AND isolates bit 2, as 17134,
  26100.9974 and 29574 decompile it (the second reading). Each 26100 binary from .8115 to .9974 has one call, preceded by
  `mov r8b, bl` (the review's scan); bl was traced on .9444 and .9818 only.
- **Impact.** Docs one sentence (and its website copy). The master does not carry the claim.
- **Recommendation.** Accept; docs fix.

### R8 Tool (block F)

(a) `reparse --index -v` prints "ObjectRef=(none)" for a directory's row (`_object_ref` returns '' for an ordinal 0,
forefst.py :11075-11077), where `files` prints the same directory as `0x64e3:0x0`: 269 rows on 15 volumes (winsider 78,
winsiderv2 167). `reparse --index --json` prints those rows `"ObjectRef": null`, `"HomeOID"` the directory's own OID and
`"FileID": "0x0"` (from `object_ref` / `home_oid` / `file_id`, :21259), where `files` leaves HomeOID and FileID empty for
it (`../audit_reparse_index/readmap/winsider_files_junction_0x64e3.csv`), and the comment at :21251-21253 calls +0x10 "the
reparse file's HOME (creation) directory" (the tool's outputs on the 15 volumes: `../auditor_1142/witness/tool/`).
Proposed: print `OID:0x0` as `files` does, in the text and the JSON `ObjectRef`; for a directory's row `HomeOID` / `FileID`
as `files` gives them; the comment corrected (a golden change on those rows, to account). (b) The tool reads 0x540 only (`_parse_reparse_index` :21241; the directory walk
:10414; `fastsummary`'s count of reparse index entries :11922-11927): read 0x541 when 0x540 cannot be read, as the driver
does (no corpus output change: the copies are equal on 120 of 120); refsanalysis `summary`'s "Symlinks" (refsanalysis.py
:656-660) is left as it is (`structure` replaces refsanalysis). **Recommendation.** Accept both in 1.14.3.

### R9 Counts (block E)

8,126 rows (4,063 per table) on 120 volumes; tags 0xA000000C 7,632, 0xA0000003 322, 0x8000001B 144, 0xA000001D 16, 0x80000024
6, 0x80000023 / 0x80000025 / 0x80000026 2 each; FS_OTBL_RA_005's "117/117" (also master :2397, the 0x541 row, and docs
`attributes/REPARSE.md` :63) -> 0x540 = 0x541 on 120 of 120; the master's "(2..32 observed)" (also docs
`reparse_points.md` :23 and FS_REPS_RA_001's "small 2..32", with R2) -> 0 on 0x540's 269 directory rows (538 of the
pair's 8,126), below 0x10000 on all 8,126. **The other three pairs** (the step this item named, 2026-11-29:
`../census/system_tables_census.py`): the Upcase Table 0x8 = 0x7, the Logfile Information Table 0xA = 0x9 and the Volume
Information 0x500 = 0x501 on 124 of 124 volumes (the 4 relaxed captures included), so the sentence "the two copies of
every pair hold the same rows" (docs `system_oids.md` :54, :234) holds for every pair, and changes as a whole: the counts
move to the master (the website rule). **Recommendation.** Accept.

---

## UP. Upcase Table (OIDs 0x8 / 0x7; `../audit_system_tables/AUDIT_SYSTEM_TABLES.md`)

The census (`../census/system_tables_census.py`, 124 volumes) found the docs' table again, byte for byte: 4-byte keys 0 to
n - 1 without a gap, key 0 the name "Upcase Table", key 1 the u32 65,536, keys 2 and up the data (131,072 bytes, 973
non-identity entries, one SHA-256 on 248 of 248 copies), both copies equal on 124 of 124. Read twice: the loader skips key
0, takes the count from key 1, appends the data rows (`InitializeUpcaseTable` 26100.9818 refs.decomp.c :70525-70551; an
independent second reading, `../consolidation/second_reading_volinfo_upcase/COMPARISON.md`, whose frame -- the test on
the row's first u32 -- the lead corrected to the row's key).

### UP1 The array is 65,536 entries on the 24H2 and Insider drivers read, whatever the table holds (block D; new)

- **Now.** Docs `upcase_table.md` :11-18 (the logical table, 65,536 entries); the master F.4 rows only.
- **Proposed.** Master F.4 (the 0x7 / 0x8 rows) and the docs: "the driver reads the rows in key order: key 0 the table's
  name, key 1 the entry count, keys 2 and up the entries; 26100.9818 and Insider 29574 build an array of exactly 65,536
  entries -- the stored entries, the rest mapped to themselves (`SetUpcaseTablePointer`); 17134 sizes it by the stored
  count". Status: the 26100.9818 part read twice, the 17134 / Insider difference the second reading's (one reading).
- **Website text.** The driver reads the table in key order -- the name, the entry count, then the entries -- and builds a
  65,536-entry array; on the Windows 11 24H2 and Insider drivers read, any entry the table does not hold maps to itself.
- **Recommendation.** Accept; addition.

## LF. Logfile Information Table (OIDs 0xA / 0x9)

### LF1 The table holds two rows: its name, and the log's location (block D; new)

- **Now.** Master E.1a: "The row with the 4-byte key u32 1 ... holds six u64 values"; "Measured: one row 1 per table".
- **What the disk shows** (124 of 124, both copies): two rows -- key 0, the 25-byte name "Logfile Information Table"; key 1,
  the 48-byte value ([1] = [0] + [2], [5] = 0, [2] >= 0x50 on 124 of 124). The driver reads key 1 only
  (`InitializeVolumeRedoLog`, read twice: master E.1a and the second reading of 2026-11-29).
- **Proposed.** Master E.1a's measured line: "two rows per table: key 0 the table's name (as the Upcase Table's), key 1 the
  six values" -- an addition; the rest of E.1a found again.
- **Website text.** The table holds two rows: its name (key 0) and the log's location (key 1).
- **Recommendation.** Accept; addition.

**The blind reader disagreed on one field** (the seeded 10 %, `../audit_system_tables_blind/BLIND_REDERIVATION.md`,
"Explain 2"): it read key 1's +0x18 ([3]) as "the log's current begin block number, paired with +0x20 = begin + 1", by
the offsets of `MlLogGetLogInfo`'s in-memory begin / end pair -- a different structure, as the reader itself noted. The
records say [3] and [4] are the two control copies' LCNs. **Decided for the records**, by the driver and the disk:
`InitializeVolumeRedoLog` copies the six values into the volume object (26100.9818 refs.decomp.c :207798-207806) and
`CmsDurableLog::Start` shifts its four position arguments left by a count the volume object holds at +0x40 before the
log open (:255902-255905: units scaled to bytes, not log blocks counted); on `win11refstestmftecmd` (a public sample) the row holds [3] = 0x18000,
[4] = 0x18001, and those two clusters (image offsets 0x19000000 and 0x19001000) each begin with the control page's
signature "MLog"; their first 0x80 bytes are equal and they differ in three bytes (+0x80, +0xB0, +0xF4) -- two control
copies (the lead, 2026-11-29; the bytes:
`../witness_round2/win11refstestmftecmd_mlog_control.txt`, 21:54:36Z). The arithmetic the reader found ([4] = [3] + 1) is the
two copies' placement. No change.

## TR. Trash Table (OID 0xD)

Read twice (the docs' key {ordinal, directory} for a file, {0, OID} for a directory; the second reading of 2026-11-29
again, `../consolidation/second_reading_logfile_trash_heat_sd/COMPARISON.md`). The census: no listed row on any of the 124
volumes (the docs); the removed rows in the live root's room (`../census/trash_page_census.py`, corpus 20:32:40-20:41:45Z): 4 rows on 4 volumes
(`wininsiderrefs2t`, `lab314_main_step2`, `labL_5`, `labL_6`), keys {4, 0x600}, {5, 0x721}, {2, 0x70b} twice, values of
1,184, 1,336 and 1,136 bytes, each at node +0x28 above the data cursor (a removed last row lowers the cursor) -- KNOWLEDGE_INTAKE
A170's four, byte for byte the same keys and lengths. No proposal.

## HE. Heat engine table (OID 0x30)

Read twice (master N, E174; the second reading of 2026-11-29 found the same two rows, the root data's +0x04 and the trim).
The census, on the 120 verified volumes: present on the 108 at 3.10 or later (30,712 rows on the 92 whose table is not
empty, 16 empty), absent on the 12 at 3.4 / 3.7 / 3.9; the 4 relaxed captures: present, 468 rows. The rows are 80 and 44 bytes; the key = the value's first 16 bytes on 30,712 of 30,712 -- master N found again. No
proposal.

## VI. Volume Information (OIDs 0x500 / 0x501)

The census mapped the 0x1C0-byte value of key 0x520 byte by byte on the 124 volumes (`../audit_system_tables/
AUDIT_SYSTEM_TABLES.md`, the table there); the readings: the lead and an independent second reading
(`../consolidation/second_reading_volinfo_upcase/COMPARISON.md`), agreeing on every offset the driver touches (+0x80,
+0x82, +0x84, +0x90, +0x98, +0xA0, +0xB0; nothing else). Both copies hold the same three rows on 124 of 124.

### VI1 The 0x520 value's +0xB0 is the checksum type, written at an upgrade (block D; new)

- **Now.** Master F.4b (the 0x0520 row): "+0x80/+0x81 (vol major/minor), +0x82/+0x83 (drv major/minor), creation timestamp
  at +0x90, the time of the last mount that writes at +0xA0"; docs `volume_info.md` :37-44 (the field table), :49-51 ("nor is the rest of
  0x00-0x7F and 0xA8-0x1BF").
- **Proposed.** Add: "+0xB0 (u16): the volume's checksum type, written with +0x80 when a writable mount finds the volume's
  version different from +0x80 / +0x81 (an upgrade): `InitializeVolumeInfoTable` 26100.9818 :486180-486183, from VCB
  +0x31C, which `InitializeVcbFromBootSector` sets to 2 or to the boot sector's +0x2A when its flags carry 0x40 (:488857-488862);
  the write read twice, the VCB field's source one reading (the lead). Disk: 2 on exactly the 4 upgraded volumes, 0 on the other 120".
- **Website text.** +0xB0 holds the volume's checksum type on a volume that was upgraded: the driver writes it when it
  rewrites the version; it is 0 on a volume that was never upgraded.
- **Recommendation.** Accept; addition.

### VI2 +0x84 is the volume's flags word; bit 0x4 is cleared at the first writable mount (block D; new)

- **Now.** Master F.4b: none for +0x84; docs `volume_info.md` :49-51 ("refs.sys also writes +0x84 (`SetVolumeMounted` and
  `RefsSetClearVolumeFlag`) ... their meaning is not decoded here").
- **Proposed.** "+0x84 (u32): a flags word -- set and cleared through `RefsSetClearVolumeFlag` (26100.9818: 0x20 with the
  scrub-disabled setting, 0x200 and 0x400 by `RefsSetPersistentVolumeState`, reported by
  FSCTL_QUERY_PERSISTENT_VOLUME_STATE as its bits 0x10 and 0x80; 0x800 set once by `RefsGlobalSdUpdate`; 0x8 set and
  cleared around a change-journal delete or setup); bit 0x4 cleared by every writable mount (`SetVolumeMounted`); read
  twice. Disk: 0x180 on every volume formatted at 3.4, 3.7 or 3.9 (and kept after an upgrade), 0 on every volume formatted
  at 3.10 or later (124 of 124; who sets 0x80 and 0x100: not read); bit 0x4 on no row, and on every verify block taken
  before the first writable mount's stamp (VI3)".
- **Website text.** +0x84 is the volume's flags word. The driver keeps some volume settings there (scrubbing, the
  persistent volume state, a change-journal operation in progress); volumes formatted before 3.10 carry two more bits,
  0x80 and 0x100, whose meaning is not read.
- **Recommendation.** Accept; addition (the docs' "not decoded" for +0x84 replaced; the bits' names stay the code's).

### VI3 The verify block is the 0x520 value as the last writable mount found it (block D; new)

- **Now.** Master F.4b (0x0540, E178): "the block holds a copy of the 0x0520 blob, written at each writable mount"; docs
  `volume_info.md` :66-69 ("equal to the 0x520 row on 89, different only at +0x82 to +0x84 on 35 ... What reads the block
  back was not read").
- **Proposed.** Add: "written by `InitializeVerifyBlock` before `SetVolumeMounted` stamps the driver's version and clears
  +0x84 bit 0x4 (`RefsMountVolume` 26100.9818 :429143, :429299, :429345), with a 16-bit sum of its 0x1C0 bytes kept in
  memory; read back by the scrub (`RefsScrubVerifyBlock` :398557-398671: each copy's sum against the kept one) -- read
  twice. So where it differs from the row (+0x82..+0x84), the last writable mount was the first by its driver: on 34 of the
  35 the block holds no stamp and bit 0x4, on 1 the previous driver's stamp". The docs' counts move to the master. **The
  two times** (the auditor's round 2b pairing, R5; a separate script over the system-table census's stored rows and
  blocks of 2026-11-29, `../consolidation/round2b_answers/vi3_from_census.txt`; the prediction written 2026-11-30): of the
  35 differing blocks, 34 are as predicted (no stamp, +0x84 with 0x4) and the 35th
  (`win1122h2test_afteropenedwithinsider`, an Insider mount of a 3.9 volume) carries a stamp and no 0x4 -- the exception
  this item already states, left out of the prediction. The split that holds: a block without the stamp <-> the last
  mount (+0xA0) within 2.0 s of the creation (+0x90), 34 of 34, against a gap of 28.7 s or more on the 89 equal blocks
  (and 8,388 s on the 35th); "one mount" is inferred from those gaps, not read.
- **Website text.** The verify block holds the volume-information value as the last writable mount found it, before that
  mount wrote its own driver version; the scrub checks it. A block that differs from the row in those bytes shows that
  the last writable mount changed them: an indication that this mount was the first by its driver (after the format, or
  after another driver), not a record of the volume's mount history.
- **Recommendation.** Accept; addition.

### VI4 +0x98 and the zero ranges (block D)

- **Proposed.** Master F.4b gains the rows the census closes: "+0x00..+0x7F, +0x88..+0x8F, +0xA8..+0xAF, +0xB2..+0x1BF: 0
  on 124 of 124, no reader or writer (two readings); +0x86..+0x87, the high half of the flags word +0x84, 0 on 124 of 124; +0x98 (u64): read into the VCB at mount with +0x90 and +0xA0, written
  by nothing read, 0 on 124 of 124". Status NOT_TESTED for the zero ranges' meaning.
- **Website text.** The other bytes of the value are zero and not read by the driver, except +0x98, which the driver reads
  at mount but does not write.
- **Recommendation.** Accept; addition.

### VI5 Tool: `summary` could show +0xB0 and +0x84 (block F; new, optional)

- **Now.** The tool decodes +0x80..+0x83, +0x90, +0xA0 of the 0x520 value (dev forefst.py :12084-12102).
- **Proposed.** Optional, later: `summary` prints +0xB0 (non-zero on a volume an upgrade rewrote) beside its upgrade
  report, and +0x84 as a hex word. A golden change on every `summary` row if done.
- **Recommendation.** Not in 1.14.2 (a feature; the 1.16 list).

## DA. `$DATA` rows: the E182 addition's counts (the auditor's F11, after the review of 2026-11-29)

### DA1 The four public samples' counts, each page read once (block A; new)

- **Now.** Errata E182's amendment (`errata.md` :3961-3962) "on the four public samples 2,559 of 4,720 unlisted copies,
  2,550 with both size fields zero; every listed row, 4,314, reads 1"; the same counts in master :1506, register
  MD_DATA_RA_011, docs `attributes/DATA.md` :203 ("2,161 read 1 and 2,559 read 0, 2,550 of these with both size fields
  zero; every listed row (4,314) reads 1") and `PLAN_1.14.2.md` :16. The published 1.14.1 does not carry them.
- **Proposed.** "On the four public samples (every cluster-aligned MSB+ page of the image file, holes skipped, each page
  read once, whether or not a tree reaches it; a copy is the extent-form `$DATA` value by its signature, listed when it
  lies in a row its page's key index lists): every listed row (3,933) reads 1; of the 4,239 unlisted copies, 2,161 read 1
  and 2,078 read 0, 2,069 of these with both size fields zero." Per sample, listed / unlisted 0 (sizes zero) / unlisted 1:
  `win11refstestmftecmd` 1,516 / 611 (608) / 1,000; `win11refs2tspecials` 1,243 / 631 (625) / 831;
  `win11refs2tsnapshots` 730 / 266 (266) / 330; `wininsiderrefs8gtest2` 444 / 570 (570) / 0.
- **Why.** On our copy of the image, the first scan (`../postpub_1141/data50_rawscan.py`) read 176 of the 191 MSB+ pages
  of `wininsiderrefs8gtest2` (64 KiB clusters) twice (on the auditor's copy the same script reads each page once: the
  double read depends on where the image file's holes fall, not only on the cluster size -- his round 2b): each data extent of the file was started at the start of its cluster,
  so a page holding a hole was met again from its next data extent (367 page reads, 191 pages; on the three 4 KiB
  samples no page was met twice: 702 / 1,451 / 1,144 pages in both versions). Read once each (`../postpub_1141/data50_rawscan_v2.py`, `data50_rawscan_v2.jsonl`,
  14:34:21-14:34:37Z), the four samples give the auditor's figures on every count: 8,180 matches, 8 fragments, 3,933
  listed (1,516 / 444 / 730 / 1,243), 2,078 unlisted zeros (2,069 with no size), 2,161 unlisted ones. The auditor's own
  scan finds the same 191 pages on our copy of the image (`ctflags3.py`, "MSB+ pages scanned 191",
  `../auditor/review_1142/devset_runs/`), so his copy and ours give the same pages, and the difference was our scan's.
- **Impact.** Errata: E182's amendment (the counts); master :1506; register MD_DATA_RA_011 (its disk notes,
  through `apply_register_corrections.py`); docs `DATA.md` :203 and its website copy; `PLAN_1.14.2.md` :16. The
  conclusion is unchanged (every listed row reads 1; 0 only in unlisted copies, nearly all with no size). No tool change.
- **If not changed.** Four records carry the counts of a scan that read 176 pages twice.
- **Recommendation.** Accept; erratum (amends E182's 2026-11-28 amendment).
