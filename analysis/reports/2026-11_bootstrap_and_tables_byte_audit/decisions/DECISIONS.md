# The bootstrap byte audit (1.14.2): what to decide, with everything needed to decide it

Written 2026-11-29 for the maintainer. **Nothing in the reference, the register, the docs or the tools has been changed**
for structures 2 to 8; this page lists each proposed change with its current text, the proposed text, the evidence, an
example from a corpus image, and what it would change. The detail of each audit stays in its `AUDIT_*.md`; the short
list is `../REVIEW_BOOTSTRAP_AUDIT.md`. Every "Now" quotation is the live text today (file:line); the impact lists come
from `gather_impact.py` (output `impact_hits.md`), the examples from `decision_examples.py` (output `examples.txt`, run
from `<the USB mirror>`).

**Reviewed** (2026-11-29, an independent check of every quotation, line, count and example: `REVIEW_OF_DECISIONS.md`, 23
points). Each was checked against its source; all 23 are applied here (and in the audit files that shared them), the last
after a census by level (4.5). The version before the review: `DECISIONS.md.before_review`. The review of the added
fields (`REVIEW_OF_ITEM_FIELDS.md`, 2026-11-29) found two errors in this text, corrected (by 11:40:35Z; before:
`DECISIONS.md.before_fields_review`): `bootedit read` named as a forefst output (:67 and 2.9; it is refsanalysis's, with
its own flag table, and refsanalysis is not changed), and 8.8's "two readings" (the lead's reading alone).

**The auditor's review** (2026-11-29, `../auditor/review_1142/`: the review, notes on all 77 items, six scripts) was
checked point by point and applied (before: `DECISIONS.md.before_auditor_review`). His requests R4-R7 were measured on
the whole corpus with our walker, R1 on the four public samples with our raw page scan, R2 and R3 on the images he
named; and his scripts were run unchanged on the development set: on our copies of
the four public samples, x18base, ctflags and ctflags3 print his outputs line for line (hi16 has no output of his to
compare), and wit finds the 127 witness SHA-256 he found. His notes are shown under each item; the items he
changed say so.
The changes had their own independent review (`REVIEW_OF_AUDITOR_CHANGES.md`, 35 findings: 6 wrong, 15 imprecise, 14
notes); each was checked at its source and 34 applied -- one (the 2026-09-26 hole check "on one capture") was the
review's misreading of its runlog, and the text now cites the lines that cover all four (before:
`DECISIONS.md.before_changes_review`).
The round-2 changes had two independent reviews: `REVIEW_OF_ROUND2.md` (35 findings, all applied:
`REVIEW_OF_ROUND2_APPLIED.md`; before: `*.before_review_round2`) and `REVIEW_OF_ROUND2_FOLLOWUP.md` of the edits after
it (25 findings, all applied; before: `*.before_followup`); each finding checked at its source first.
**Round 2b and the auditor's review of it** (2026-11-30): the completions of 2026-11-30 (`REVIEW_OF_COMPLETION.md`, 25
findings, all applied: `REVIEW_OF_COMPLETION_APPLIED.md`; before: `*.before_completion`, `*.before_review_completion`); then
the auditor's round-2b review (`../auditor/review_1142/round2b/`; our answers `../auditor/review_1142/ANSWERS_ROUND2B.md`):
7.1 withdrawn (free-area bytes), the embedded figures restated by class, his wording points applied (before:
`*.before_round2b`; the builder's before-copy already held the merge of his notes -- the copy without it is
`build_decisions_html.py.before_review_completion`); and an independent review of those answers
(`REVIEW_OF_ROUND2B_ANSWERS.md`, 20 findings, all applied: `REVIEW_OF_ROUND2B_ANSWERS_APPLIED.md`; before:
`*.before_review_round2b`).

## Where to spend your time (2026-11-30, after your first 32 decisions)

As of 14:56Z you had decided 32 of the 94 items: 26 accepted, 6 to discuss. Claude sorted the other 62 into three
groups, shown by the filter "Triage" (this page and the tables page):

1. **Your choice (3).** Trade-offs that no check can settle:
   - **4.8:** the carving-path change, in 1.14.2 under the auditor's two conditions or in 1.14.3;
   - **8.5's tool label:** you accepted 8.5; the label is a separate choice because it changes most rows of the golden;
   - **VI5:** an optional `summary` line, recommended for later.
2. **Worth reading (11).** The sentences an examiner will read. Read only the "Website text" field and the reply on
   the card:
   - your six "discuss" items: 2.7, 3.2, 3.6, 4.6, 4.7, R2;
   - the three new for examiners: O7, A7, P2;
   - the auditor's last wording points: VI3, 8.9.
3. **Accept in bulk (55).** Settled, and the auditor agrees; no choice is involved. Each changes records and docs only,
   or a tool output that the release plan already accounts in the golden (3.4-3.5 with 3.6; 9.1). Two of them are
   "Analyse deeper" (3.7, R6): their text states only what is measured, and the open part waits for a lab. With the filter set to this group, the button "Accept the ... undecided items
   shown" accepts them in two clicks; any item can be changed afterwards.

## How to read an item

- **Now**: where the field is stated today, verbatim (the master `forclaude/reference/structure_reference.md`, the
  register `reference_table.csv`, the dev docs `forefstdev/docs/`, the dev tool `forefstdev/forefst.py`).
- **Proposed**: the new text.
- **Why**: the evidence -- *static* (driver lines; "two readings" = the lead and an independent reader agreeing),
  *disk* (a census over corpus.lst; the counts are every copy or every row, not a sample).
- **Example**: the bytes on one corpus image.
- **Impact**: every record, page and tool line that changes, and whether any tool output changes.
- **If not changed**: what stays wrong or missing.
- **Driver lines**: `Function build :N` is a line of that function's export file (`../driver_export/<folder>/<Function>/<build>.c`);
  `refs.decomp.c :N` (or `refs_win10.decomp.c`) a line of the build's whole decompilation.
- **Recommendation** and its **form**:
  - *erratum* -- the current statement is wrong, or narrower than the evidence (as E183 for the superblock's +0x7C);
    one erratum per changed statement;
  - *addition* -- the current text is true, the new text adds to it (KNOWLEDGE_INTAKE, the master row, the register);
  - *count* -- a dated figure re-measured (status kept);
  - *tool* -- a code change, with a changelog line;
  - *docs* -- the docs page only.

## Found while preparing this page

Gathering the "Now" texts showed five things the audit files did not say:

1. **Three proposals are already in the docs; only the master lags.** The checkpoint's +0x98 formula and +0x58's place
   (6.5: `docs/structures/chkp.md` :39, :98-99, :110-117), the table root's +0x06 = 0xE010 on allocator roots (5.2:
   `btree_node.md` :43), and the Container Table's +0x10 as one byte (8.8: `container_table.md` :27). For these the
   decision is only whether the master (and the register) follow the docs.
2. **A docs error not in the audit**: `docs/structures/btree_node.md` :46 says the node header's +0x18 is "a u64, 0 on
   disk"; it is non-zero on 1,490 of 163,790 pages of the allocator and Block Refcount trees (E181). And master A.2a's own
   "all leaves" is wrong: 80 of the 1,490 are inner pages (a census by level, 2026-11-29). New item 4.6; 4.5 amended.
3. **A docs sentence that contradicts itself**: `container_table.md` :243 "the value begins immediately after the 16-byte
   key, so `key_off == value_off == 0x10`" -- if the value began after the key its offset would be 0x20. Part of 8.1.
4. **Two register rows the audit resolves**: GN_IDXH_002 (its notes: "Height encoding needs correction") by 4.1, and
   CT_CTBL_009 ("0x10-0x17: Container ID (Lee)", notes: "exact offset within row value not yet verified") by 8.1 -- its
   offsets are row-relative: row+0x10 is where the key, and the value, begin.
5. **The register's node flag meanings were tested** (4.4): GN_IDXH_003 says "0x1 inner, 0x2 root, 0x4 stream" and is
   CONFIRMED with no evidence level; the docs call 0x2 and 0x4 unconfirmed. A census of every page now decides 0x2 (the root page, exactly) and ties 0x4 to a schema flag: the node carries
   0x4 exactly when its table's schema has bit 0x2 at +0x44 -- a flag the Schema Table sets on the allocators', Integrity
   State's and Block Refcount's schemas and also on the stream-set schemas 0x120 / 0x1A0 (4.4).

## Found after the auditor's review

1. **Node bit 0x8 and +0x18 are a key base** (the auditor's section 3.1): on a node with the bit, each key-index entry's
   upper u16 is its row's key minus +0x18 -- the driver checks it (`CheckIndexHeaderRecurse`, read in three builds) and
   the corpus holds it everywhere (1,583 pages, 155,679 embedded nodes). 4.4, 4.5 and 4.6 are rewritten; the entry's
   upper u16 is a new item (4.7), which also corrects the docs' "version marker", explains the extent maps' index word
   (E151's "split by format") and narrows E84's refutation of GN_TREE_RP_002; 4.8 is a tool question it opens.
2. **`integrity --scan-range` warns on healthy log blocks** (F10): a new tool item, 3.6, beside 3.4-3.5.
3. **The dev tool's new MLog finding** fires on the four `win11refs2tmillionsofactions` captures, whose log blocks are
   holes of the image file (R3): 9.1 accounts it.
4. **Narrower or settled:** 2.4 (the checksum's extent), 3.2 (the builds read named; 26100.9444 read again), 5.2 (a
   constant per schema, the corpus), 8.4 (the auditor's text), 8.5 (the allocator test on the corpus; 0x0200 and 0x0001
   by disk; the two `labM_after_rebuilt` rows), 8.7 (the citation).
5. In `DECISIONS_TABLES.md`: A4 rewritten, B5 settled, conditions on O8, O9, A7, S2, S3, SD1, R5, R7, and a new item DA1
   (the E182 counts, F11: our scan read 176 pages twice).

## Found after the auditor's answer check, and by the consolidation (round 2, 2026-11-29 evening)

The auditor checked our answers (`../auditor/review_1142/round2/`; our answers to it: `../auditor/review_1142/ANSWERS_ROUND2.md`),
and the maintainer asked for the named step of every "Consolidate" and "Analyse deeper" item (`../consolidation/`: the
lead's readings, five independent second readings compared line by line, the measurements).

1. **The pages below embedded inner nodes** were in no census (the auditor's section 3.1): 2,655 pages below 2,615 of the
   2,627 embedded inner nodes (the other 12: item 7.1 (withdrawn in round 2b: free-area bytes, not references the volume uses; see item 7.1)), now measured apart (`../census/embedded_child_census.py`); every page and node prediction holds on
   them but two, each explained -- a new item **3.7** (+0x48 names a moved file's home directory) and 73 more cases of
   R6's floor; and a new item **7.1** (12 references with an all-zero digest (withdrawn in round 2b: free-area bytes, not references the volume uses; see item 7.1)). 4.2 gains the rounding to 8 the auditor
   found; 3.1, 3.3, 4.1, 4.2, 4.3, 4.4, 4.5, 4.7 and 5.1 give the pages below beside the walked count.
2. **4.7's 0 has its writer**: `PushIndexRoot` writes it when it makes a new root (read twice); 4.7 gives the last entry in
   both directions (the auditor's section 3.2) and makes E84 / GN_TREE_RP_002 a decision of its own, 4.7 (b).
3. **Read twice now** (each "Consolidate" before): 4.4 and 4.5 (the writers), 5.2 (+0x06 is the schema's u32[8]), 6.4
   (+0x50 / +0x52 are the version the volume was formatted at, not written by refs.sys: twice on 26100.9818, once on
   17134 and Insider 29574), 8.4 (the reader, through its caller), 8.5 (the readers of 0x0001 / 0x0200; a bit with no
   master row, 0x0100), 8.8. 5.1 read twice on 17134 (the lead and an independent second reading), once on 26100.9818, and decided by the disk.
4. **Measured**: 4.8 on the corpus -- (a) 10 deleted remnants whose extent map the tool does not recover, the distance
   reading checked on 77,075 header-valid decodes; (b) the salvage scan stops at a zero entry word, hiding 4 rows on one volume; two tool changes proposed. **Narrowed**: 8.3 (a write reaches both copies; a pin or a failed copy could reach one; the cached row's write-back read 2026-11-30: both copies).
5. **Not possible with what is held, a step proposed**: 2.5 (a 4Kn lab volume). **Closed 2026-11-30 with the drivers
   fetched that day** (21H2 22000.282, 22H2 22621.378, 23H2 22621.7714 -- by winbindex's keys; `binaries/*/PROVENANCE.md`):
   8.9 (the width is u64 on the 21H2 driver, u32 from 22H2 on; one reading each).
   **Narrowed with what is held, the part left needs a lab**: 3.7 (the move path read twice on 17134, once on 26100.9818;
   no 3.14 corpus volume holds a moved file with a page below its table -- checked 2026-11-30 -- so the 3.14 case needs a
   lab move). 7.1 withdrawn after the auditor's round 2b: its 12 references lie in a node's free area (D.1 stands). 4.8 (b)
   measured to the row (566 zero entry words, 4 rows on one volume).
6. **The website wording** (the maintainer's rule of 2026-11-29): every item that changes a page now has a "Website text"
   field -- the rule and its known exceptions in words; the counts, the image names and the build lists stay in the
   master, the register and this report.
7. **The auditor's own words** on the items his findings made (3.6, 4.7, 9.1, DA1) and his round-2 verdicts are shown on
   their cards, quoted (`AUDITOR_ROUND2.md`).

## Every blind result, disagreements included (the auditor's method point 6)

The blind 10 % gave a reader who sees only the bytes and the driver whole rows drawn by a seed. Every structure's
result, from its `../audit_*/AUDIT_*.md` (both reports):

| Structure | Rows drawn | Result | Decided by |
|---|---|---|---|
| Boot sector | 0x03, 0x18 | agree, 0 of 2; one side inference wrong (four volumes of one partition size taken for one volume), not about the rows | -- |
| Superblock | 3 rows | first run 2 of 3 (the third not placed: the input lacked +0x78; the method now gives the whole structure); re-run 3 of 3 | the protocol fix |
| Checkpoint | +0x54, +0x78, +0x98 | agree, 0 of 3 | -- |
| Page header | +0x10, +0x28 | agree, 0 of 2 | -- |
| Node header | +0x0D, +0x20 | agree, 0 of 2; its side claim "bit 0x8 set exactly when +0x18 != 0" refuted (11 of 4,155 development pages; on the corpus 104 pages with the bit and +0x18 = 0, 11 the other way); its reading of bit 0x8 ("the entries are deltas from +0x18") is 4.4's | the disk (`../audit_node_header/AUDIT_NODE_HEADER.md` :15; 4.4) |
| Table root | +0x00, +0x10 | **+0x10 disagrees, 1 of 2**: "the root page's own location, a VCN/LCN pair" | the disk: +0x0C = +0x10 = the schema id on 89,337 root pages (16 values; 0x130 on 86,467 distinct pages: no location); the auditor, 711 of 711 |
| Container Table | +0x14, +0x18 | agree, 0 of 2 | -- |
| Object Table | +0x04, +0x0C | 0 of 2 against the two readings; **+0x0C disagrees with the master's label** "Value offset" (no reader; no size or offset fits) | proposal O2 (the label goes) |
| Allocators | +0x08, +0x10 | agree, 0 of 2 | -- |
| Schema Table | +0x38, +0x18 | agree, 0 of 2 | -- |
| Parent-Child | +0x18, +0x00 | agree, 0 of 2 | -- |
| Block Refcount | +0x1C, +0x81C | 0 of 2 against the two readings; **+0x81C "not a field", against the docs' "Not padding"** | proposal B1 |
| Reparse index | +0x00, +0x10 | 0 of 2 against the readings and the censuses; **both disagree with the master's text** | proposals R1, R2 |
| Security descriptors | -- | not run (a partial audit) | -- |
| Container Index | -- | not possible: no row on any volume (its root page against four predictions, 124 of 124) | -- |

## The decisions in blocks (to take them quickly)

| Block | Items | What it is | Recommendation |
|---|---|---|---|
| A. Wrong today | 2.3, 3.2, 4.5, 4.7, 5.1, 5.3, 8.1, 8.2, 8.4 | the current statement is wrong or misleading | errata |
| B. Widths | 2.1, 3.1, 8.7, 8.8 | same values on every corpus row, a different type | errata (one per field), tool reads the driver's width |
| C. Status / meaning | 8.5 (0x2000), 4.4 (bits 0x2 / 0x4 / 0x8) | a meaning now read twice / measured; the register's "0x4 stream" replaced | erratum for 4.4; CONFIRMED (static and disk) for 0x2000 |
| D. Additions | 2.2, 2.4, 2.5, 3.7, 4.1, 4.2, 4.3, 4.7, 5.2, 6.1, 6.2, 6.4, 6.5, 7.1 (a remnant sentence; the narrowing withdrawn), 8.9 | true text gains a fact | additions (6.1 an erratum, as E183) |
| E. Counts | 2.6, 2.7, 3.3, 5.4, 6.3, 8.3, 8.6 | dated figures re-measured | accept all |
| F. Tool | 2.8-2.10, 3.4, 3.5, 3.6, 9.1 (and 2.11, 8.5's label: optional; 4.8 (a), (b)) | the tool behind the records | 2.8-2.10, 3.4-3.6 in 1.14.2, outputs accounted; 9.1 at the gate; 2.11 and 8.5's label when you accept their output change; 4.8 (a) and (b) in 1.14.2 with golden accounting (and a carve-yield check for (b)) |
| G. Docs only | 4.6, 8.1's sentence | the docs wrong, the master right | fix |

Outputs that change if everything is accepted: `structure boot` (the +0x2A cell, a +0x2B row, the flag texts),
`structure chkp` (the page header version cell), `structure containers` (a 0x2000
label, if accepted), `integrity --scan-range` over a range holding log blocks (3.6: no warning on a healthy log block), the
MLog statement on the four `win11refs2tmillionsofactions` captures (9.1, the dev tool's patch B), the version message
of 2.11 wherever it is printed (on the one 3.15 image), and `deleted` / the carve (4.8: the verdict of 10 remnants under
(a), the salvage paths under (b)); no command prints the
table root's +0x18, the node header's fields or the units. Every other change is records and pages. (refsanalysis's
`boot` and `bootedit read` keep their own flag table, refsanalysis.py :448: 1.14.0 is its last release.)

---

## 2. Boot sector

### 2.1 +0x2A is one byte (block B)

- **Now.** Master :25 `| 0x2A | 2 | Checksum algorithm selector | u16 | See Subtable A.1b | ENRICHED |`; A.1b lists the
  values as u16 (0x0000, 0x0002, 0x0004, 0x0005). Docs `vbr.md` :35 `| 0x2A | 2 | Checksum algorithm selector (u16) |`,
  :213 the example `02 00 ... 0x0002 (CRC64)`. Tool: `le16(bs, 0x2A)` (:1112 `parse_vbr`, :6833 `volume_checksum_type`),
  the `structure boot` field table `("checksum_algo", 0x2A, 2, ...)` (:28640), `<H` (:28832), two raw bytes shown
  (:28975, :29009). Register FS_VBR_012 already says "0x2A=checksum algo selector, 0x2B=reserved" ("1 byte" in its
  static notes): no change there.
- **Proposed.** `| 0x2A | 1 | Checksum algorithm selector | u8 | See Subtable A.1b |` (status kept) and a new row
  `| 0x2B | 1 | (not decoded) | u8 | 0 on 124 of 124; no reader or writer found | NOT_TESTED |`; A.1b's values as bytes.
- **Why.** Static, two readings: `InitializeVcbFromBootSector` reads `*(byte *)(+0x2a)` (26100.9818 :61, Insider 29574
  :61, 29683 :61); no reader or writer of +0x2B in the 21 boot-sector functions (searched on 26100.9818, where every function holding a
  `_REFS_BOOT_SECTOR *` is in the export; the export holds 12 builds). Disk: +0x2B = 0 on 124 of 124.
- **Example.** The boot sector's bytes 0x28-0x2F on three volumes (0x28 major, 0x29 minor, **0x2A the selector, 0x2B**, 0x2C the flags):

  ```text
  win11refstestmftecmd (CRC64):   0028: 03 0e 02 00 66 00 00 00    selector byte 0x02, +0x2B 0x00
  win11refs2g_sha256checksums:    0028: 03 0e 04 00 66 00 00 00    selector byte 0x04, +0x2B 0x00
  win10refsmini (3.4, no 0x40):   0028: 03 04 00 00 06 00 00 00    selector byte 0x00 (not read), +0x2B 0x00
  ```
- **Impact.** Master: one row changed, one added, A.1b's value column. Docs `vbr.md` :35, :213 and the selector table.
  Tool: read the byte at the five sites; on the corpus no value changes (+0x2B is 0 everywhere), but `structure boot`
  shows the cell as `02` instead of `02 00` and gains a +0x2B row: every `structure boot` row of the golden changes (129
  images), accounted.
- **If not changed.** A boot sector with a non-zero +0x2B (none on the corpus) is decoded as an unknown selector by the
  tool, where refs.sys uses the low byte.
- **Recommendation.** Accept; erratum.

### 2.2 What flag bit 1 decides (block D)

- **Now.** Master :63 `| 1 | 0x02 | Mount marker: set by a writable mount (**E5**'s amendment) | v3.4 | ENRICHED |`;
  docs `vbr.md` :108 the same; tool `structure boot` :28661 `0x02: "set by a writable mount"`.
- **Proposed.** Add: "with bit 0 clear, it turns break-on-corruption off at mount; with both clear the driver keeps its
  own setting; the mount that finds it clear sets it, and bit 0 too when the setting is on (`InitializeVcbFromBootSector`,
  `RefsMountVolume`: 17134, 26100.8115 / .9818, Insider 29574)". Status kept.
- **Why.** Static, two readings. Disk: bit 1 set on 123 of 124 volumes; clear only on the `refsutil fixboot` volume
  (flags 0x04).
- **Example.** The flags (+0x2C) with bit 1 set and clear:

  ```text
  win11refstestmftecmd:                                      002c: 66 00 00 00   0x66 = 0x40 | 0x20 | 0x04 | 0x02
  win11refs2tmillionsofactions_aftersalvage_fixboottest:     002c: 04 00 00 00   0x04: bit 1 clear (refsutil fixboot)
  ```
- **Impact.** Master A.1c row; docs `vbr.md` :108; tool: the flag text in `structure boot` (text change on the 123
  volumes with the bit).
- **If not changed.** The docs keep bit 1 a marker only; that it gates bit 0 (break on corruption) stays unsaid.
- **Recommendation.** Accept; addition.

### 2.3 The version ceiling on Insider (block A)

- **Now.** Master :103 (A.1 Validity) "`RefsMountVolume`, read once: major 3 and minor <= 14, 17134: minor <= 4)".
- **Proposed.** "major 3; minor <= 14 on 26100.x, <= 15 on Insider 29574 / 29659 / 29683, <= 4 on 17134 (read twice)".
- **Why.** Static, two readings. No corpus volume can test it: the one 3.15 boot sector is hand-edited (E96: 3.15 is the
  Insider drivers' stamp, not a format).
- **Example.** none on disk (a driver bound).
- **Impact.** Master one sentence. Docs: `vbr.md` :156 says "a version above the driver's maximum fails the mount" (true,
  unchanged). Tool: the implausible-version message (:12071) could add that Insider accepts minor 15 (2.11).
- **If not changed.** The master states 14 as the bound for every 26100-or-later driver, which is wrong for Insider.
- **Recommendation.** Accept; erratum.

### 2.4 One copy is one sector -- closes Q38 (a) (block D)

- **Now.** `open_questions.md` :49 "Q38. Which checksum does the driver use when the boot sector's flags lack 0x40? And is
  one boot-sector copy one sector?" (part (a) open).
- **Proposed.** Close (a); master A.1: "each copy is one sector of the device's sector size; the driver tests it and
  checksums bytes 3 to N - 1, N the u16 at +0x14 (more than 0x57 and at most the sector size), leaving out the checksum
  at +0x16" (`RefsIsBootSectorOurs` 26100.9818 :23-33; read on 26100.9818).
- **Why.** Static, two readings: `RefsWriteBootSector` writes VCB+0x114 bytes (the device's sector size) at the last
  sector, then sector 0, after zeroing the old last sector when it moved (26100.9444, 26100.9818).
- **Impact.** Master one sentence; open questions: (a) to the resolved index. No docs or tool change.
- **Recommendation.** Accept; addition.

### 2.5 A 4Kn sector's bytes after 0x200 (block D)

- **Now.** Master :31 `| 0x58 | 424 | Unused | bytes | All zeros | CONFIRMED |` (the table ends at 0x1FF); docs `vbr.md`
  :41 the same, and its 4Kn section (:43-51) says nothing about the rest of the sector. Register FS_VBR_RA_010 ("VBR
  0x58-0x1FF ... all-zero ... No hidden data") stays true: the bytes are after 0x200.
- **Proposed.** A master row `| 0x200 | sector size - 512 (4Kn) | (not decoded) | bytes | outside the checksum; on the
  corpus's one 4Kn volume (two captures) 516 non-zero bytes at 0x200-0x60B, the same in the backup: UTF-16 strings of the
  Windows Management Infrastructure and two COM OBJREF 'MEOW' signatures; writer not in refs.sys | NOT_TESTED |`, and one
  docs sentence: these bytes are not part of the boot sector the driver checks; on the one volume measured they hold
  Windows management strings, a locale among them (why: not known).
- **Why.** Disk only (`lab314_4kn`, `lab314_4kn_step2`).
- **Example.** `lab314_4kn`, 4096 bytes per sector; 516 non-zero bytes at 0x200-0x60B. The first 0x60 bytes, and the text read as UTF-16:

  ```text
  0200: 35 00 61 00 33 00 7d 00 5c 00 5c 00 22 00 00 00
  0210: 00 00 00 00 90 5b 1e cc a0 03 00 00 a0 03 00 00
  0220: 4d 45 4f 57 04 00 00 00 74 a6 ac 44 fc e8 d0 11     "MEOW": a COM OBJREF signature
  0230: a0 7c 00 c0 4f b6 88 20 98 66 4b 67 92 ee d0 11
  0240: ad 71 00 c0 4f d8 fd ff 00 00 00 00 70 03 00 00
  0250: 02 00 00 00 39 88 52 f2 f6 54 e0 40 93 28 e3 93
  text: ... __MI_OPERATIONOPTIONS_CHANNELVALUE ... ActivityId ... {51cd2bca-3e19-0003-ba30-cd51193edd01}
        __MI_OPERATIONOPTIONS_CLIENTIDENTITY ... WMIDCOM ... __MI_DESTINATIONOPTIONS_ ...
  ```
- **Impact.** Master one row; docs `vbr.md` one sentence in the 4Kn section. No tool change (an examiner sees the bytes in
  a hex view; the tool does not read them).
- **If not changed.** An examiner who finds text in a 4Kn boot sector has no record saying it is not ReFS data.
- **Recommendation.** Accept; addition.

### 2.6 Counts re-measured (block E)

- **Now -> proposed** (2026-11-28, 124 volumes):
  - A.1b (:51) "the 16 volumes formatted at 3.4, 3.7 or 3.9 (12), upgraded ... (3) or ... `refsutil fixboot` (1)" -> 17
    (12, 4 upgraded -- `labM_after_rebuilt` joined after the E138 census --, 1);
  - row 0x48 (:30) "93/113 ReFS images -- RE-MEASURED 2026-06-18" -> "zero exactly where the flags lack 0x40 (17 of 17),
    non-zero on the other 107"; its "never modified after format or upgrade" -> "no refs.sys writer found (the 21
    boot-sector functions); `refsutil fixboot` zeroes it (E127)"; register FS_VBR_RA_012 "93/113 images" the same;
  - the checksum (:96) "Verified on all 110+ parseable disk images" -> "recomputed = stored on 124 of 124".
- **Impact.** Master three places, FS_VBR_RA_012's description, and Q38 (`open_questions.md` :52 "the 16 corpus volumes whose
  flags lack 0x40" -> 17). No docs or tool change.
- **Recommendation.** Accept; count.

### 2.7 Row 0x00 (block E)

- **Now.** Master :15 "`00 00 00` (no x86 jump; ReFS not bootable except Insider)" -- reads as if an Insider volume had
  a jump.
- **Proposed.** "`00 00 00`: no x86 jump, also on a volume an Insider build boots from; no refs.sys reader found" (the
  rule only; the count, 124 of 124, stays in the register's disk notes, as the maintainer asked on 2026-11-30). Docs
  `vbr.md` :24 "also on the corpus's Insider 29574 boot volume" becomes "also on a volume an Insider build boots from".
- **Impact.** Master one cell; docs one cell. **Recommendation.** Accept; a wording fix.

### 2.8-2.11 Tool (block F)

| # | Now (`forefstdev/forefst.py`) | Proposed | Output change on the corpus |
|---|---|---|---|
| 2.8 | +0x2A read as a u16 (:1112, :6833, :28832) | read the byte (with 2.1); the new +0x2B row says so when the byte is not 0 ("not 0: no refs.sys build read reads or writes this byte"; the maintainer's note of 2026-11-30) | none in values; the `structure boot` cell (2.1); +0x2B is 0 on every corpus volume, so the notice prints nowhere |
| 2.9 | `structure boot`'s flag texts (`_st_VOLUME_FLAG_BITS`; forefst has no `bootedit`): 0x04 "meaning not decoded"; 0x02 "set by a writable mount"; 0x40 "reads the checksum selector" (:28661-28666) | 0x04 the schema set (master A.1c, E169, landed after this view's code); 0x02 with 2.2's sentence; 0x40 "the byte at +0x2a" | text in `structure boot -v` |
| 2.10 | `structure boot --verify` lists `jump_is_zero`, `reserved_0x0B_zero`, `fsrs_is_FSRS` as checks | mark them "not a refs.sys test" (no test on those bytes in `RefsIsBootSectorOurs` or the mount) | text in `--verify` |
| 2.11 | the implausible-version message for a minor above 14 (:12071) | add that 26100 refuses such a boot sector and Insider accepts 15 (2.3) | text, only on the one 3.15 image (the two 6.66 images get the major-version message) |

**Recommendation.** Accept 2.8-2.10 in 1.14.2; 2.11 low priority (with 2.3).

---

## 3. Common page header

### 3.1 +0x04 is a byte (block B)

- **Now.** Master :137 `| 0x04 | 4 | Page header version | u32 | Always 0x00000002 | CONFIRMED |`; docs
  `page_header.md` :16 the same; register GN_PAGE_002 "0x04-0x08: constant 0x2"; tool `structure chkp` reads `le32(raw,
  0x04)` (:29839) and shows four bytes (:29852).
- **Proposed.** `| 0x04 | 1 | Page header version | u8 | 2 |` and `| 0x05 | 3 | Reserved | bytes | zeroed and never
  assigned; 0 on the same pages |`; GN_PAGE_002 "0x04: version byte 2 (u8); 0x05-0x07 reserved".
- **Why.** Static, two readings: written as the byte 2 (`FormatPageHeaderInternal` 26100.9818 :39, `FormatSuperPageHeader`
  :26, 17134 `FormatPageHeader` :27), tested as a byte (`CheckPage` 26100.9818 :60, 17134 :23 -- the u32 load is cut to its
  low byte; `ValidateSuperBlock`); +0x05..+0x07 zeroed and never written or read. Disk (the walked pages; the 2,655 pages below
  embedded inner nodes, measured apart, the same: `../census/embedded_child/NOTES.md`): the u32 = 2 on 163,790 of 163,790
  pages.
- **Example.** The first 16 bytes of a page header (`win10refsmini`, root 0's root page): byte +0x04 = 2, +0x05..+0x07 zero.

  ```text
  0000: 4d 53 42 2b 02 00 00 00 00 00 00 00 fd a6 8d 99      "MSB+", 02 | 00 00 00, +0x08, +0x0C volume signature
  ```
- **Impact.** Master one row split in two; docs `page_header.md` :16; GN_PAGE_002's description; tool: `structure chkp`'s
  cell shows `02` and a reserved row (value unchanged: 0x2) on every `structure chkp` output (129 images), accounted.
- **If not changed.** A page with a non-zero +0x05..+0x07 (none on the corpus) would read as an unknown version in the
  tool where refs.sys accepts it.
- **Recommendation.** Accept; erratum.

### 3.2 When the driver tests the header (block A)

- **Now.** Master :143 (row 0x20) "Driver: `CmsBPlusTable::CheckPage` compares these 0x20 bytes with the page's LCN tuple
  (26100.9444, one reading; it runs only when a global flag is set)"; docs `page_header.md` :70 "(`CmsBPlusTable::CheckPage`,
  read once on 26100.9444); that check runs only when a global flag is set."
- **Proposed.** "`CheckPage` tests them, with +0x00, the byte +0x04 and +0x0C, on the read path once the page's checksum
  verifies (`MakePageResident`; 17134, 26100.9818, Insider 29574); its tests are on by default on the builds read --
  26100.9444 and 26100.9818, Insider 29574 -- unless the registry value `RefsEnableMetadataValidation` clears bit 0
  (`MsInitializeLibrary` sets it: 26100.9818 refs.decomp.c :199631, 26100.9444 :199278, 29574 :270475;
  `RefsUpdateDynamicRegistrySettings` clears it: 26100.9818 :433045-433051, 26100.9444 :430626-430632, 29574
  :534771-534777), and on 17134 always; a failure returns 0xC0000518 (26100.9818, Insider 29574) or 0xC0000470 (17134)".
- **Why.** Static, two readings (26100.9818, Insider 29574, 17134). 26100.9444, whose reading the current text gives, was
  read again by the lead after the auditor's review (2026-11-29): the same flag, set at load, tested by `CheckPage`
  (refs.decomp.c :109560), cleared by the registry value; its `CheckPage` is the code of 26100.8972 to .9818 after
  masking constants (`../driver_export/page_header/CheckPage/IDENTITY.tsv`, loose group c).
- **Impact.** Master one sentence; docs `page_header.md` :70. No tool change.
- **If not changed.** The docs tell an examiner the address check is off by default; it is on: a page copied to another
  address (planted, or moved by hand) fails the driver's read with 0xC0000518.
- **Recommendation.** Accept; erratum.

### 3.3 Counts (block E)

The census of 2026-11-28 (163,790 walked pages on 120 volumes, every row's prediction holding; the 2,655 pages below
embedded inner nodes, measured apart on 2026-11-29, hold them too but +0x48 on 6, item 3.7) cited once in A.2's lead, the rows'
dated figures kept. **Recommendation.** Accept; count.

### 3.4-3.5 Tool, `integrity`'s page check `_check_page` (:23272) (block F)

| # | Now | Proposed | Output change on the corpus |
|---|---|---|---|
| 3.4 | a page whose +0x0C is 0 counts as matching the volume signature | a 0 is a mismatch (refs.sys requires equality; the signature is never 0: `CalculateVolumeSignature` gives 1 for a zero XOR) | none (163,790 of 163,790 walked pages and the 2,655 pages below embedded inner nodes equal the volume's) |
| 3.5 | byte +0x04 not tested | test it = 2 | none (2 on every page) |

**Recommendation.** Accept in 1.14.2, each with a planted-page test, and with 3.6 in the same change (the auditor's
condition: 3.5's test of +0x04 would add a third false warning on each log block).

### 3.6 Tool, `integrity --scan-range` applies the page header's tests to log blocks (block F; new, the auditor's F10)

- **Now.** `_check_page` (dev forefst.py :23272) takes every block whose signature is in `_VALID_SIGS` = {`MSB+`, `CHKP`,
  `SUPB`, `MLog`} (:21139) and tests its +0x0C against the volume signature and its +0x10 against the checkpoint's clock.
  An `MLog` block has another header (+0x04 the volume signature, +0x0C 0x1000), so a healthy log block fails both:
  `integrity --scan-range 0x8001-0x8003` on `win11refstestmftecmd` (two healthy log blocks) prints "Volume sig mismatch:
  page=0x1000" and "VC exceeds checkpoint" for each, Verdict WARN, exit 2 (published 1.14.1 and dev 1.14.2; reproduced by
  the lead 2026-11-29); the control, LCN 0x24 (a tree page), exit 0.
- **Proposed.** The page header's tests (+0x0C, +0x10, and 3.5's +0x04) on `MSB+`, `SUPB` and `CHKP` blocks only; an
  `MLog` block keeps its valid signature and is not given the page header's tests; a log block in the tests beside the
  planted pages.
- **Output change on the corpus.** Only `integrity --scan-range` over a range that holds log blocks: their two warnings
  per block go (exit 2 -> 0 where they were the only warnings). The default `integrity` checks the pages the trees reach,
  which are not log blocks (`_walk_btree_pages`, :26895-26902).
- **If not changed.** An examiner who scans a range that holds the log gets warnings of a volume-signature mismatch and a
  clock ahead of the checkpoint -- signs of tampering -- on an intact volume.
- **Recommendation.** Accept in 1.14.2 with 3.4-3.5.

---

### 3.7 +0x48 on the pages below a moved file's embedded table can name a directory that held the file earlier (its home directory on the volume measured) (block D; new, from the auditor's answer check)

- **Now.** Master :148 (row 0x48): "**this is the numeric table OID** the driver reads and compares"; docs `page_header.md`
  :27 the same; the page-header census's prediction "on an object's pages, +0x48 equals the object's OID" holds on every
  walked page (`../census/page_header/`).
- **What the disk shows.** The pages below embedded inner nodes, which no walk had read (the auditor's answer check,
  section 3.1; `../census/embedded_child_census.py`, `../census/embedded_child/NOTES.md`): +0x48 = the OID of the object
  holding the row on 2,649 of 2,655, all 2,655 below nodes reached through listed rows (the classed census, 2026-11-30,
  `../census/embedded_child/r3_summary.txt`). The other 6 are on `win10refs2tspecials` (3.4): the pages below the attribute tables
  (schema 0x180) of six files, each carrying the OID of the file's **home (creation) directory**, not of the directory that
  holds the file now -- the six files were moved (the dev tool's `files` listing: HomeOID = the page's +0x48 on 6 of 6,
  ParentOID = the walked object; `../census/embedded_child/table_id_tool_files.csv`); +0x40 = 0 on all 6.
- **Why** (read twice on 17134 -- the lead and an independent second reading, `../consolidation/second_reading_move_path/
  READING.md` --, once on 26100.9818, the second reading): a page keeps the table id it was written with; a move carries
  the file's row, with its embedded table, to the new directory and rewrites none of the pages below. `RefsMoveFile` calls
  `MsReparentChildTable` (refs_win10.decomp.c :174610), which reaches `CmsEmbeddedComposite::Reparent`: `FindRow` and
  `DeleteRow` in the old directory's table (:226931, :226934), `InsertRow` of the row's bytes under the new key in the new
  one (:226941), then `EnqueueTreeUpdate` and a redo record (:226947, :226958) -- no line read writes a page the row
  refers to (the bodies of `AddToIndex` / `InsertRow`, `PinInIndex` and `BindToBoundTrees` not followed; that they do not
  touch those pages is an inference); the second reading adds `SetParent` (:227077). On 26100.9818 the same chain (`DirtyRoot` :223111, the redo
  record :260197, the root's bytes copied :260229, the old row deleted :260250, the new added :260259, `SetParent`
  :260296), with one exception: when the table's schema carries the flag 0x1000 and the root no longer fits beside the new key,
  `PushIndexRoot` moves its entries into a new page (:260219, :260323). When a page is written, the identifier at +0x40..+0x4F is taken from the topmost table that holds
  the page's table (`BindableUnitTable`; 17134 +0x50 -> +0x180, 26100.9818 +0x48 -> +0x178; the second reading), so --
  an inference from these lines, which the disk fits on 3.4 -- a page below a moved file keeps the id of the directory
  that held the file when the page was last written, until it is written again. No corpus page shows it on 3.14 (the 6 pages are on one 3.4 volume).
- **Proposed.** Master row 0x48 gains: "on a page below a file's embedded table it can name a directory that held the
  file earlier (when the page was last written) rather than the directory that holds it now -- on the volume measured, its
  home directory (the 6 of the 2,655 pages below embedded inner nodes whose +0x48 is not
  the holding object, all on one 3.4 volume, each below a file whose home directory differs from the directory holding it;
  whether every such page keeps the old id is not measured; the move copies the row and writes none of the pages
  below (the move path: 17134 read twice, 26100.9818 once), and a written page takes the id of the table that holds it (once
  on each build, the second reading); that the pages below keep the old id until rewritten: an inference)". Docs `page_header.md` (the rule in words; narrowed after the auditor's round 2b): "on a volume written by the
  Windows 10 (1803) driver, a page below a moved file's own table was seen still carrying the id of a directory that held
  the file before (the move does not rewrite those pages); later formats are not tested". Status kept.
- **Impact.** Master one clause; docs one sentence. No tool change (the tool reads these pages through the file's row, not
  by +0x48).
- **Recommendation.** Accept; addition.

## 4. Node header (`_SmsIndexHeader`)

### 4.1 +0x0C is the level (block D)

- **Now.** Master :165 `| 0x0C | 1 | Node type | u8 | **0 = leaf, nonzero (1/2) = internal/index node.** RD: byte 0x0C == 0
  on all 74,984 leaf pages, 1/2 on all 2,144 inner pages (113 images). | CONFIRMED |`; docs `btree_node.md` :83 "Node type at
  +0x0C (**0 = leaf, nonzero = internal/index node**)" -- while the same page's tables already say "Node level" (:44, :92);
  register GN_IDXH_002 "0x0C-0x0D: height of node" (its notes: "Height encoding needs correction").
- **Proposed.** `Level | u8 | the node's height above the leaves: 0 on a leaf; a new root is given the old root's + 1
  (PushIndexRoot), a node re-made empty 0 (DeleteIndexEntry); with +0x0D bit 0 clear it must be 0, set 1..0xF7
  (CheckIndexHeaderRecurse)`, with the counts 0 (160,025), 1 (3,689), 2 (76); docs :83 "Node level at +0x0C"; GN_IDXH_002's
  notes closed, its format_verified from "unknown" to the formats measured.
- **Why.** Static, two readings. Disk: a child's level = its parent's - 1 on 74,453 of 74,453 walked parent-child pairs,
  and on the 2,655 pages below embedded inner nodes (each at level 0 below a level-1 embedded node).
- **Example.** `win10refsmini` object 0x7: 12 pages; the root at level 2, one page at level 1, 10 leaves at level 0 (object 0x8 on the
  same volume has the same shape).
- **Impact.** Master one row; docs one line; register notes. No tool change: the tool tells an inner node by +0x0D bit 0 (`_walk`, `tbl[3] & 0x100`, forefst.py :3663), which holds.
- **Recommendation.** Accept; addition (the old text is true).

### 4.2 What +0x08 counts (block D)

- **Now.** Master :164 `| 0x08 | 4 | Free-space size | u32 | Shrinks as rows are added | CONFIRMED |`; docs `btree_node.md`
  :81 "the row-data high-water cursor and free-space size".
- **Proposed.** Add: "the node's free bytes: the gap between +0x04 and +0x10 plus the bytes the removed rows still in
  the data area give back: a row's stored size, or, for a row without the common header (row flag 0x40), its u16 size
  rounded up to 8 -- `AllocateIndexEntrySpace` takes a row's size, `MarkIndexEntryDeleted` gives it back (26100.9818
  refs.decomp.c :88600-88611), `RemoveOffsetEntries` gives 4 per slot". For the docs, the examiner's reading: **a page whose +0x08 is larger than the gap
  holds removed rows' bytes** (what `deleted` and the slack scan recover).
- **Why.** Static, two readings. Disk: = that sum on 163,790 of 163,790 walked pages (106,365 hold removed rows; the
  stored sizes added) and on 2,655 of 2,655 pages below embedded inner nodes (the auditor's answer check 3.1: rows without
  the common header store sizes that are not multiples of 8; 1 of those pages needs them rounded up to 8, as
  `MarkIndexEntryDeleted` does), so the rule is stated with the driver's two cases. The census's
  first prediction (the gap alone) failed on those 106,365 and led to the rule.
- **Example.** `win10refsmini` root 1, page [32784..32787]: +0x04 (cursor) 6544, +0x10 (array start) 15732, so the gap is 9188; +0x08 = 9348 = 9188 + the 160 bytes of 4 removed rows still in the data area.

  ```text
  0278: 28 00 00 00 90 19 00 00 84 24 00 00 00 06 00 00     +0x04 0x1990 (6544), +0x08 0x2484 (9348)
  0288: 74 3d 00 00 05 00 00 00 ...                         +0x10 0x3d74 (15732), +0x14 5 rows listed
  ```
- **Impact.** Master one cell; docs one sentence. No tool change.
- **Recommendation.** Accept; addition.

### 4.3 A row for +0x0E (block D)

- **Now.** No master row (a 2-byte gap between +0x0D and +0x10); the docs' node table (`btree_node.md` :90-96) has none.
- **Proposed.** `| 0x0E | 2 | (not decoded) | u16 | written 0 by InitializeIndexHeader; 0 on 163,790 of 163,790 walked pages and 2,655 of 2,655 pages below embedded inner nodes; no
  reader found | NOT_TESTED |`.
- **Recommendation.** Accept; addition (master only).

### 4.4 +0x0D's bits (block C)

- **Now.** Master :166 "bit 0 = keyed/index page (set on internal nodes) ..."; register GN_IDXH_003 "0x0D-0x0E: flags (0x1
  inner, 0x2 root, 0x4 stream)", CONFIRMED, evidence level "N/A", format 3.4; docs `btree_node.md` :93 "Prior work also
  assigns 0x2 = root and 0x4 = stream; only bit 0 has been re-measured here, so treat the other two as unconfirmed".
- **What the driver shows.** Bit 0x4 (two readings): set at the node's creation from the table schema's flag 0x2.
  `CheckPage` takes another path when bit 0x2 is set. **Bit 0x8** (the lead's reading of 2026-11-29, after the auditor
  found the test, `../audit_node_header/KEYBASE_READING.md`; the blind node-header reader, unprimed, read the same test
  and `MmsMoveIndexEntriesLow` and concluded that such a node's entries are deltas from +0x18,
  `../audit_node_header_blind/BLIND_REDERIVATION.md` :259-274): on a table whose definition carries flag 0x2,
  `CheckIndexHeaderRecurse` requires, on a node with the bit, that each key-index entry's upper u16 plus node +0x18 equal
  the row's key u64 -- every entry of a leaf, all but the last of an inner node, whose last entry must hold 0xFFFF
  (26100.9818 :501-508, :552-573; 26100.8115 :710-721, :742-774; Insider 29574 :357-363, :383-415); without the bit,
  +0x18 must be 0, but only on a volume formatted since 3.15 (`FormattedSinceVersion(0x30f)`, 26100.9818 :574-577: it
  compares with the version `ReadLatestCheckpoint` loads from the chosen checkpoint's +0x50 / +0x52, refs.decomp.c
  :217315-217319), so never on the corpus (that version is 3.14, 3.10 or 0 on its 248 checkpoint copies, 6.4). The writers (26100.9818; the same tests by name in 26100.8115): an insert into an empty node sets
  +0x18 to the key - 1 and the bit (`UpdateBucketRangeInsert` refs.decomp.c :11551-11565, `PopulateKeyIndex`); a new
  first key moves the base down while every key stays below base + 0xfffe; otherwise the bit is cleared and +0x18 set
  to 0, the entries keeping their distances (:11633-11634); `RemoveOffsetEntries` clears both when the node empties or
  an index node drops to one row (:89480-89482); a split or a merge sets them again under the same bound
  (`UpdateBucketRangeSplitEx` :223917-223977, `UpdateBucketRangeMergeEx` :223889-223914). **The writers are now read
  twice** (an independent second reading, 2026-11-29, `../consolidation/second_reading_node_root/READING.md`, compared in
  `COMPARISON.md`: it agrees on the set, the bound, the clears and the forced 0xFFFF on an inner node's last entry; it
  did not quote the key - 1 at :11553-11555, which the lead read again and the disk confirms). Not read on 17134 (its
  `PopulateKeyIndex` writes the same distances) or on the 3.9 / 3.10-era drivers (held since 2026-11-30: 22621.378,
  22621.7714; not read for this item).
- **What the disk shows** (new censuses, every page and every Schema Table row, 2026-11-29): on the 163,790 pages of the 120
  verified volumes (`../census/node_flags_census.py`, `../census/node/flags_corpus_summary.txt`, 04:55:44-05:06:28Z) **bit
  0x2 is set on every root page (89,337) and on no other (74,453): 163,790 of 163,790**; bit 0x4 is set on every page of the
  trees whose schema is 0xE010 (1,401 pages), 0xE080 (120) or 0xE0B0 (660) and on no other page. The Schema Table
  (`../census/schema_table_census.py`, `../census/schema/sc_corpus_summary.txt`, 3,498 rows on 120 volumes) shows why: the
  definition's u32 at +0x44 (the 0x38-byte descriptor's +0x2C, where `InitializeIndexHeader` reads its flag 0x2) carries
  bit 0x2 on schemas 0x6, 0x120, 0x1A0, 0x200, 0xE010, 0xE050, 0xE080, 0xE0B0, 0xE0F0 -- and of these only 0xE010, 0xE080
  and 0xE0B0 are trees the walk reaches; 0x1A0 and 0x200 are tables inside rows (measured below: embedded nodes). So
  bit 0x4 follows the schema flag on every page measured, and "stream" names one
  group of the schemas that carry it: `RegisterSchema` adds 0x2 to every schema flagged 0x4 (the stream callbacks: 0x120,
  0x1A0, 0x200, 0xE050, 0xE0F0 -- 378 of 378 rows), while 0x6, 0xE010, 0xE080 and 0xE0B0 carry 0x2 alone (the Schema
  Table's second reading, tested on the census values). **Bit 0x8** (`../census/node_keybase_census.py`,
  `../census/keybase/keybase_corpus_summary.txt`, 129 images, 13:31:31-13:42:07Z): set on 1,583 pages, all of them with
  bit 0x4; **the driver's test holds on 1,583 of 1,583** -- 5,139 of 5,139 keyed rows, and the last entry of the 80 inner
  pages 0xFFFF; +0x18 is the smallest key - 1 on 1,401, lower on 78, and 0 on the 104 that hold the key 0 (the "bit 0x8
  alone" pages: a base of 0). The 4 relaxed captures: 216 pages, 640 of 640 rows. **Embedded nodes** (tables inside a row's value;
  `../census/embedded_node_census.py`, `../census/embedded/embedded_corpus_summary.txt`, 14:12:23-14:23:12Z; 974,471
  nodes found by scanning the 2,979,050 leaf-row values of 0x50 bytes or more of the 120 volumes -- **972,509 reached
  through listed rows, 1,962 in a node's free area** (the classed census of 2026-11-30, the auditor's R3:
  `../census/embedded_live.py`, `../census/embedded/r3_node_corpus.jsonl`, 10:38:48-10:50:46Z, summary
  `../census/embedded_child/r3_summary.txt`; no other class occurs)): bit 0x4 on every node of the flagged schemas 0x1A0
  (6,347: 4,397 listed, 1,950 free-area) and 0x200 (156,137: 156,125 listed, 12 free-area) and on no node of another
  schema (no node of the flagged 0x6, 0x120, 0xE050 or 0xE0F0 is found); bit 0x8 on 155,679 (155,667 listed, 12
  free-area), all of schema 0x200 and all on 3.14 volumes, the driver's test holding on 155,679 of 155,679 (356,924 keyed
  entries: 356,900 listed, 24 free-area). On the 4 relaxed
  captures one root page each lacks bit 0x2: their root read without its digest (a garbage descriptor, schema 0x3c18),
  not a counterexample. **The pages below embedded inner nodes** (the auditor's answer check, section 3.1: no checkpoint
  root and no Object Table row reaches them, so the walk above leaves them out; `../census/embedded_child_census.py`,
  `../census/embedded_child/NOTES.md`, 19:25:05-19:36:10Z): 2,655 pages below 2,615 of the 2,627 embedded inner nodes of
  the 120 volumes (the 2,615 all reached through listed rows; the other 12 lie in a free area, item 7.1; classed census
  2026-11-30, 10:50:46-11:00:54Z) -- bit 0x2 clear on 2,655 of 2,655, bit 0x4 equal to the embedded root's on 2,655, bit 0x8 on 45 with the test
  holding on 2,343 of 2,343 keyed entries, and on 139 embedded nodes in those pages' rows (7,825 of 7,825).
- **Proposed.** GN_IDXH_003 and the master row 0x0D: "bit 0x1 the index (inner) node; bit 0x2 the tree's root page
  (163,790 of 163,790 walked pages); bit 0x4 set when the node is made if the table schema's flag word (definition +0x44) carries 0x2 --
  on the corpus the pages of the schemas 0xE010, 0xE080, 0xE0B0 among the trees walked and the embedded nodes of the
  schemas 0x1A0 and 0x200 (the flag is also on 0x6, 0x120, 0xE050 and 0xE0F0, of which no node is found); bit 0x8: the
  node's key-index entries hold each row's key as its distance from +0x18 (4.5, 4.7) -- tested by
  `CheckIndexHeaderRecurse` on the tables flagged 0x2 (read on 26100.8115, .9818 and Insider 29574; not located on
  17134, so on 3.4 volumes the relation is a disk result: 5,139 of 5,139 keyed rows on 1,583 pages, 356,900 of 356,900 on
  the 155,667 embedded nodes reached through listed rows -- 24 more in the 12 free-area nodes); kept while every key satisfies key - (+0x18) < 0xFFFE, cleared (with +0x18 = 0) otherwise
  and when the node empties or an index node drops to one row (the writers: 26100.9818, read twice)". Docs `btree_node.md` :93
  (the rules in words, no corpus counts -- the maintainer's website rule of 2026-11-29): "0x2 marks a tree's root node;
  0x4 is set when the node is made if the table's schema carries the flag 0x2 (the allocators, Block Refcount, the stream
  tables and a few others); 0x8 says that
  the key-index entries hold each row's key as its distance from +0x18" -- the counts stay in the master and the
  register.
- **Impact.** Master A.2a row 0x0D; register GN_IDXH_003 (its meanings, evidence, formats); docs `btree_node.md` :93. No tool
  change.
- **Recommendation.** Accept; erratum (GN_IDXH_003's "0x4 stream" is narrower than the rule it stands for; 0x1 and 0x2
  kept CONFIRMED, now with evidence: static two readings for 0x4 and for 0x8's writers, three for its checker;
  disk for 0x2 / 0x4 / 0x8, the pages below embedded inner nodes included).

### 4.5 +0x18: the base of the page's keys (block A)

- **Now.** Master A.2a row 0x18 (E181): "`InitializeIndexHeader` stores the u64 its caller passes ... Non-zero on 1,770 of
  169,316 pages walked, all leaves of the Block Refcount table (0x5) and the allocators 0x20, 0x21, 0x22 ...".
- **Proposed.** "+0x18: on a node whose +0x0D carries bit 0x8 (4.4), the base of the page's keys: each key-index entry's
  upper u16 is its row's key minus +0x18 (4.7; 5,139 of 5,139 keyed rows); set to the first key - 1 when an insert sets
  the bit (the smallest key - 1 on 1,401 of the 1,583 such pages, lower on 78, 0 on the 104 that hold the key 0), and
  to 0 when the bit is cleared, when the node empties or an index node drops to one row (`UpdateBucketRangeInsert`
  26100.9818 refs.decomp.c :11633-11634, `RemoveOffsetEntries` :89480-89482). Non-zero on 1,490 of 163,790 walked pages
  (2026-11-29): 1,410 leaves and 80 inner pages -- the allocators' (schema 0xE010: 949 leaves, 73 pages at level 1) and
  Block Refcount's (0xE0B0: 461 leaves, 6 at level 1, 1 at level 2); 1,479 of them carry bit 0x8; the other 11 are
  allocator leaves on 3.4, 3.9 and 3.10 volumes, a value left without the bit by a driver whose writers were not read
  (their keys do not all lie within 0xFFFF of it, a test wider than the driver's 0xFFFE); and on 104 embedded
  extent-map nodes (schema 0x200, with bit 0x8)"; and on 33 of the 45 pages below embedded inner nodes that carry bit 0x8
  (the smallest key - 1; 0 on the other 12: `../census/embedded_child/ec_corpus_summary.txt`). (The 104 nodes are all
  reached through listed rows, and the 45 pages all lie below listed nodes: the classed census of 2026-11-30.)
- **Why.** Disk: `../census/node_x18_census.py` (`../census/node/x18_corpus_summary.txt`, 05:26:42-05:37:24Z: the census by
  schema and level) and `../census/node_keybase_census.py` (`../census/keybase/keybase_corpus_summary.txt`,
  13:31:31-13:42:07Z: the relation). Static: 4.4 (the checker, three builds; the writers, 26100.9818, read twice).
- **Example.** `win11refstestmftecmd` root 1, a level-1 page with +0x18 = 0x27ffe (in 4.6 below): its first row's key
  0x33fff, its entry's upper u16 0xc001 = 0x33fff - 0x27ffe. The auditor finds inner pages with a non-zero +0x18 on the
  public samples too (`win11refstestmftecmd` root 1; the Block Refcount tree of `win11refs2tsnapshots`).
- **Impact.** Master A.2a one cell (E181's "all leaves", and the field's meaning). No docs or tool change beyond 4.6.
- **If not changed.** The master says the field is a leaf property with no meaning; it is the page's key base, set on
  inner pages of the same tables too.
- **Recommendation.** Accept; erratum (amends E181).

### 4.6 The docs' node +0x18 (block G, found for this page)

- **Now.** Docs `btree_node.md` :46, the node-header column of the comparison table: "+0x18 ... a u64, 0 on disk".
- **Proposed** (the docs; the maintainer's website rule of 2026-11-29: the rule and its known exception in words, the
  counts in the master and the register). "the base of the page's keys when +0x0D carries bit 0x8: each key-index
  entry's upper u16 is then its row's key minus this value. Without the bit it is normally 0; the exception known: an
  allocator leaf on a volume of an older format (seen on 3.4, 3.9 and 3.10) can carry a value without the bit, whose
  meaning is not read.
  It is non-zero on pages of the allocator and Block Refcount trees, leaves and inner pages alike, and on some extent maps
  held inside a file's record." (The figures behind it, 1,490 of 163,790 pages and the 11 older allocator leaves: 4.5, the
  master.)
- **Example.** `win11refstestmftecmd` root 1 page [141824..141827], a node header with +0x0D 0x0F and +0x18 = 0x27ffe:

  ```text
  0278: 28 00 00 00 08 01 00 00 c8 3c 00 00 01 0f 00 00
  0288: 80 3d 00 00 02 00 00 00 fe 7f 02 00 00 00 00 00     +0x18 = 0x27ffe
  ```
  The first key-index entry is 0xC00100B8: row at +0xB8, upper u16 0xC001; that row's key is 0x33FFF = 0x27FFE + 0xC001.
  The last entry, 0xFFFF0028, is the row with flag 0x2 (no key).
- **Recommendation.** Accept; docs.

### 4.7 The key-index entry's upper u16 is the key's distance from +0x18, and not a version marker (blocks A and D; new, after the auditor's review)

- **Now.** Master :1289-1296 "The index-array slot is 4 bytes: a `u16` row offset + a `u16` marker ... So `marker == 0` is
  a tendency of the rightmost-child row, not a test for it, and what the other values mean is not read"; master :170
  (row 0x20) "`count` 4-byte slots (low u16 = row offset from header)"; register GN_TREE_RP_003 (CONFIRMED) "... what the
  other values are is not read", its disk notes "Version split: v3.10/3.14/3.15/6.66 write the 0 marker (879 pages);
  v3.4/3.7/3.9 never do"; erratum E84 "Version boundary: the `0` marker is written from v3.10 onward"; docs
  `btree_node.md` :98-121 ("That marker is not a count of anything ... It is also a version marker. Volumes from 3.10
  onward write the `0` there; 3.4 through 3.9 leave `0xFFFF` on that same entry") and :212-218 (the counts).
- **What the driver shows** (two readings: the lead and an independent second reading, 2026-11-29,
  `../consolidation/second_reading_node_root/COMPARISON.md`). On a node with bit 0x8 the upper u16 is the row's key minus
  +0x18 (4.4: `PopulateKeyIndex`, `MmsMoveIndexEntriesLow`, `UpdateBucketRangeInsert`), checked by
  `CheckIndexHeaderRecurse`, and an inner node's last entry is 0xFFFF; otherwise `MmsMoveIndexEntriesLow` writes 0xFFFF
  (26100.9818 refs.decomp.c :97784-97795); clearing the bit leaves the old distances. **The 0 on an inner node's last
  entry is `PushIndexRoot`'s**: when a root splits, the new root gets one entry, written inline with upper u16 0
  (`*(undefined2 *)(param_2 + (ulonglong)uVar2 + 2) = 0;`, :222871; its row flag 0x2, :222852; the new root's +0x0D =
  the old one's without 0x8, with 0x1, :222846-222850), no version test; on a table flagged 0x2 the key-index maintenance
  later rewrites that last entry as 0xFFFF (`PopulateKeyIndex` :222636-222639, `UpdateBucketRangeInsert` :11602-11605,
  when +0x0D bit 0 is set). On 17134 `PushIndexRoot` builds the entry as a row with flag 0x2 and inserts it through the
  table's insert method (refs_win10.decomp.c :67202-67219), whose upper u16 there was not traced.
- **What the disk shows** (every entry of every page walked, of every embedded node and of every page below an embedded
  inner node: `../census/node_keybase_census.py`, `../census/embedded_node_census.py`, `../census/node_inner_last_census.py`,
  `../census/embedded_child_census.py`; summaries in `../census/keybase/`, `../census/embedded/`, `../census/inner_last/`,
  `../census/embedded_child/`):
  - on the nodes with bit 0x8 (1,583 pages, 155,679 embedded nodes -- 155,667 reached through listed rows, 12 in a free
    area --, 45 pages below embedded nodes and 139 embedded nodes in their rows, all listed) the keyed entries hold their
    key's distance from +0x18 (5,139, 356,924 -- 356,900 listed --, 2,343 and 7,825 of them) --
    likely the "other values" of the earlier census, whose population (every MSB+ page of 25 images, pages no tree
    reaches included) was not re-measured;
  - on a table without the schema flag, 0xFFFF on every entry but an inner node's last; on a flagged table without bit
    0x8, 0xFFFF but on 434 entries of 99 pages, each page's entries pointing to one base (98 on 3.14 with +0x18 = 0, the
    distances an insert left when it cleared the bit; 1 on a 3.4 volume, whose +0x18 was kept);
  - **an inner node's last entry, both directions** (the auditor's answer check, section 3.2):

    | Inner node | 0 | 0xFFFF |
    |---|---:|---:|
    | root page, unflagged table, volume at 3.10 or later | 2,863 (3.14 2,845, 3.10 12, the hand-edited 3.15 2 and 6.66 4) | 52 (roots that four volumes upgraded from 3.4 or 3.9 kept) |
    | root page, flagged table, 3.14 | 0 | 135 (77 with bit 0x8, 58 without); and 3 on the hand-edited captures |
    | root page, flagged table, 3.10 | 2 | 0 |
    | root page, 3.4 / 3.7 / 3.9 | 0 | 166 |
    | page that is not a root, every format | 0 | 544 (3.14 522, 3.4 22) |
    | embedded root, 3.10 (schema 0x1C0) | 516 | 0 |
    | embedded root, 3.14 | 12 (schema 0x1E0, one volume) | 543: on natively formatted volumes 0x1E0 83 (ten volumes) and 0x200 17; on the upgraded ones 443 (0x1C0 384, 0x1A0 49 -- 4 of them in a free area --, 0x180 10) |
    | embedded root, 3.4 / 3.7 / 3.9 | 0 | 1,556 (8 in a free area) |

    (verified volumes; the relaxed captures the same: 0 on 100 unflagged roots, 0xFFFF on 8 flagged roots and 4 other
    pages. The embedded rows by the classed census of 2026-11-30, the auditor's R3: of the 2,627 embedded inner nodes,
    2,615 are reached through listed rows -- 0 on 528, 0xFFFF on 2,087 -- and 12 lie in a free area, all 0xFFFF: the 7.1
    bytes; `../census/embedded_child/r3_summary.txt`). So, on the live pages, rows and pages below, **0 occurs only on a root node, and only on volumes at 3.10 or later -- volumes upgraded from 3.4 / 3.9
    included (21 root pages of the four upgraded volumes hold 0, the roots they kept from the older format 0xFFFF); a
    root does not always hold it** -- flagged roots on 3.14 hold 0xFFFF (the maintenance above), roots kept from an older format hold 0xFFFF,
    and embedded roots of schema 0x1E0 hold either value (which path made the 83 with 0xFFFF: not read). The value does
    not date the driver that wrote a page. (The 566 embedded leaf roots met on the salvage paths whose
    entries read 0 hold whole entry words 0x00000000, which name no row: 4.8 (b).)
- **Example** (`../census/inner_last_examples.py`, `../census/inner_last/lab314_main_examples.txt`). `lab314_main`
  (formatted at 3.14 in the lab), directory tables (schema 0x130): a root at level 1 (plcn 0x1e08,
  +0x0D 0x3, 2 rows), last entry 0x00000028 (upper u16 0); an inner page below a root (plcn 0x245c, level 1, +0x0D 0x1, 37
  rows), last entry 0xFFFF0878; both last rows carry flag 0x2 and an empty key.
- **Proposed (a), the slot.** Master row 0x20 and :1289-1296: "4-byte slots: low u16 the row's offset from the header;
  high u16 0xFFFF, or, on a node whose +0x0D carries bit 0x8, the row key's distance from +0x18 (4.4, 4.5) -- an inner
  node's last entry is then 0xFFFF; a node that lost bit 0x8 can keep distances from its earlier base; an inner node's
  last entry can hold 0 on a tree's root node: `PushIndexRoot` writes 0 there when it makes a new root (26100.9818, read
  twice), the key-index maintenance of a flagged table rewrites it 0xFFFF, and roots kept from a volume's older format
  hold 0xFFFF" with the table above as its disk note; GN_TREE_RP_003 the same. The docs (`btree_node.md` :98-121, the
  rule in words -- the maintainer's website rule): "The upper u16 holds 0xFFFF, or, on a node whose header carries bit
  0x8, the row key's distance from the node's base (+0x18). An inner node's last entry -- the row that points to the
  rightmost child -- holds 0xFFFF, except on a table's root node: the driver writes 0 there when it creates a new root -- seen on volumes at
  3.10 or later, upgraded ones included; tables whose schema carries the flag 0x2 rewrite it as 0xFFFF later, and roots kept from an
  older format keep 0xFFFF; an embedded root can also hold 0xFFFF on a volume formatted at 3.14 for a reason not read. So
  the value says where the node is and how it was made, not which version wrote it." (The clause on embedded roots added
  after the auditor's round 2b.) The
  counts at :212-218 move to the master.
- **Proposed (b), the extent maps' index word and E84's verdict on GN_TREE_RP_002** (the auditor's answer check, section
  3.4 point 5: a change to a record, made a decision of its own). Master :1217-1221, E151 and `extent_descriptors.md`
  :211-215, :398-402 call the word "not reliably the row's file VCN" with "a split by format not established"; on an
  extent-map node (schema 0x200) with bit 0x8 it is the row's file VCN minus +0x18 -- the file VCN itself where +0x18 is 0
  (155,575 of 155,679 embedded nodes on the corpus -- 155,563 of the 155,667 reached through listed rows, and the 12 in a
  free area, all with +0x18 = 0; on the public samples 2,188 of 2,189 embedded nodes, the other an
  inner node with +0x18 = 0x6FE, whose 29 pages below carry their own base -- the smallest key - 1 on 28, 0 on 1) -- and 0xFFFF without the bit; no extent-map node of a 3.4-3.10 volume carries the bit. So those three texts take
  the rule, and **E84's refutation of GN_TREE_RP_002** ("a cumulative cluster count in extent nodes, saturating at
  0xFFFF", refuted on 843,408 page-level slots) **is narrowed to the page-level slots it measured**: on 3.14 extent-map
  nodes with the bit the word is a VCN distance (GN_TREE_RP_002's "cumulative count" is not what it is either: it is the
  distance from the node's base, which is a VCN where the base is 0). The docs (`extent_descriptors.md`, the rule in
  words): "on an extent map whose node carries bit 0x8, the index word is the row's file VCN minus the node's base
  (+0x18), so the VCN itself when the base is 0; without the bit it is 0xFFFF".
- **Impact.** Master three places (:170, :1289-1296, :1217-1221); register GN_TREE_RP_003 and GN_TREE_RP_002 (its verdict
  narrowed); errata: one for (a) (amends E84: its version boundary and "what the other values are is not read") and one
  for (b) (amends E84's GN_TREE_RP_002 verdict and E151's "a split by format is not established"); docs `btree_node.md`
  two passages and `extent_descriptors.md` :211-215, :398-402. No tool change (4.8 is the tool's question).
- **If not changed.** The docs give an examiner a version marker that natively formatted 3.14 volumes contradict, and call
  unexplained values that are key distances.
- **Recommendation.** Accept (a) and (b); two errata amending E84 (and E151 for (b)).

### 4.8 Tool: a fallback reader looks for 0xFFFF-tagged entries (block F; new, a question 4.7 opens) -- measured

- **Now.** The tool reads a node's rows through its header: `_extent_node_header` (dev forefst.py :17605-17645) and
  `parse_resident_btree_rows` with a header that validates use only the entries' low u16. Two fallbacks look for 0xFFFF
  in the upper u16 instead: `_parse_inline_holder_extents` :17449-17456, for an extent node whose header does not
  validate (a remnant), takes as row pointers the words followed by 0xFFFF; `parse_resident_btree_rows` (:4428) walks
  back from the value's end while the upper u16 reads 0xFFFF (:4478-4484) whenever it is called with `salvage=True`
  (:4468: the header is then never used; the callers :5190, :5222, :5250, :24312) and, for any of its callers, when the
  header does not validate.
- **The measurement** (2026-11-29, `../consolidation/fallback_4_8/`: the dev tool loaded as a module with the two
  fallbacks and the holder decoder wrapped, the result never changed; `deleted`, the default recovery view, on the dev
  set, then the 129 corpus images, 19:56:01-20:18:36Z; `NOTES.md`):
  - **the extent-map fallback** ran on 3,598 holder nodes whose header does not validate, **92 of them with bit 0x8**; of
    the 87 decodes that reached such a node, the tool's whole decode (the later readers included) still found a map on 31
    and none on 56; on **10 of the 56 (8 images)** the node's own index words, read as key distances (the row's file VCN =
    the distance + the node's +0x18), tile the file's allocation from VCN 0 without a gap -- maps the tool does not recover
    and a distance-aware reading would (that they are the files' true maps is not checked against known content);
  - **a control** (`fb_control.py`, a copy of the census with three wrappers added; 21:08:37-21:34:25Z, on the images
    that hold such nodes): where the tool does find a map for a bit-0x8 node the scan read and the distance reading also
    tiles, the two maps are the same runs (file VCN, VLCN, clusters) on **16 of 16** (12 maps from the tool's structural
    array, 2 from the holder parser's own scan, 2 from its heuristic marker scan) -- but every one of the 16 is a
    **single run**, while the 10 unrecovered remnants' distance maps have **2 runs (9) and 6 runs (1)**: the control does
    not reach their shape. The content check proposed first cannot be run as stated: none of the 10 is on a lab volume
    with ground truth (6 are on the five millionsofactions images and `win11refs8gtest4timestamps`, 4 on the maintainer's
    own-machine volumes);
  - **a second control, multi-run maps included** (`fb_control2.py`; dev set 21:36:27-21:36:56Z, corpus 21:37:01-21:53:22Z,
    129 images, the tool's exits as in the census): of the 79,922 decodes of a header-valid bit-0x8 holder, the 78,825
    whose header gives a map over an allocation of whole clusters were compared (decode calls, not distinct nodes): the
    distance reading -- which ignores the header -- tiles the allocation on **77,075** and on **77,075 of 77,075 gives
    exactly the header's runs**: 13,991 one-run maps, 62,701 of 2-5 runs,
    383 of 6 or more; it never tiles into a different map (0), and on the other 1,750 it gives no map. So a distance
    reading that tiles is the node's map, in the shapes the 10 remnants have (2 and 6 runs);
  - **the resident-rows fallback** never met a node with bit 0x8 (0 of 351,559 scans: the extent maps are not read by
    it); where a node's header validates, the salvage scan stopped before 6,410 listed rows -- of the 391 recorded
    examples, 374 on embedded index roots whose one entry's upper u16 is the 0 `PushIndexRoot` writes (4.7; their rows
    are child references, so no attribute content is lost through them) and 17 on leaf roots whose first upper u16 is 0
    (not explained; they can hide a deleted record's attribute rows).
- **Proposed.** (a) `_parse_inline_holder_extents`: on a node whose +0x0D carries bit 0x8, read the index words as (row
  offset, key distance) and keep a word only when the row's file VCN equals the distance plus the node's +0x18 -- the
  tool's cover test then decides as today; a planted remnant with bit 0x8 in the tests; measured before release: the 10
  remnants above gain a map, no other output changes (the golden). (b) `parse_resident_btree_rows`'s salvage scan: where
  the node's header validates, take the rows the header lists as well as those the backward scan finds (the union), so a
  listed row is never skipped. **Measured** (`../consolidation/fallback_4_8/fb_rows_b.py`, a copy of the census with one
  block added; dev set 21:55:06-21:55:34Z, corpus 21:55:39-22:11:10Z, 129 images, the tool's exits as in the census): the
  scan skips 6,410 listed rows on 6,406 nodes -- 5,840 on embedded index roots (+0x0D 0x3, first and last entry upper u16
  0 -- one entry on each of the 374 recorded examples: the 0 `PushIndexRoot` writes; their rows are child references) and
  **570 on 566 leaf roots** (+0x0D 0x2; 564 whose first and last entries' upper u16 are 0 -- one entry on 16 of the 17
  recorded examples, three on 1 --, 2 whose first is 0xFFFF and last 0; 3 of the 566 on a 3.4 volume), on 24 images: 495 rows without a key and with a value
  over 0x100 bytes (263 of them marked deleted, row flag 0x4), 71 rows of the header-less form (row flag 0x40), 4 keyed
  rows. **Two more steps on the 24 images** (`fb_rows_b2.py`, 22:35:53-22:49:11Z: the kept-shape rows' bytes; `fb_rows_b3.py`,
  22:50:05-23:03:35Z: each skipped row's offset and entry word): **566 of the 570 are entry words 0x00000000** -- offset
  0, the node header itself, not a row (their "keyless" and "header-less" shapes were the header read as a row); **4 are
  rows** (offset 0x28 or more, 40-byte keys), on the 2 leaf roots whose last entry word is 0, on one volume (one of the
  maintainer's own-machine volumes: counts only): the zero word at the end stops the backward scan before them. So the
  0 that 4.7 could not explain on these leaf roots is a whole zero entry word, not an upper u16 on a row. **Where these
  nodes are** (the auditor's round 2b, R4) -- derived from the tool's code path, not located in the bytes: all 566 were
  met by the tool's salvage parse (their class in `fbb3_24.jsonl` reads "salvage, +0x0D 0x2"), which the tool calls only
  for remnant values -- a backing recovered in slack, a deleted remnant (dev forefst.py :22602, :24312, :24504, the only
  three; the branch :5190) --, so none comes from a listed row of a live page; where in its page each lies (free area,
  unlisted row bytes, slack) is not located. A node image taken before its key index was written would look like them
  (the auditor's reading, not tested further).
- **Output change on the corpus.** (a): the deleted view's recoverability verdict of up to 10 deleted remnants on 8
  images (they become carvable); none elsewhere -- to confirm by the gate's golden. (b): 4 rows on one volume reach the salvage paths; nothing
  else (the 566 zero words name no row; the child references of the index roots are dropped by the tool's row loop
  whether listed or scanned, dev forefst.py :4492).
- **Recommendation.** Accept (a) and (b) for 1.14.2 on one condition each, the auditor's (his final note, 2026-11-30: the
  one high-impact item he could not measure): its test, its golden differences accounted one by one, and the
  carve-yield check before and after; (b) narrowed: the salvage scan steps over a zero entry word instead of stopping at
  it (or takes the valid header's list) -- 4 rows on one volume; a salvage change was withdrawn once for breaking the
  carve yield (the K005 fix of 2026-09-21). A change that fails its condition moves to 1.14.3.

---

## 5. Table root descriptor (`_SmsIndexRoot`)

### 5.1 +0x18 counts the pages below the root, not the leaves (block A)

- **Now.** Master :196 `| 0x18 | 8 | **Extent / leaf-page count** | u64 | Number of leaf extents/pages the table B+-tree
  occupies -- **0 for a single-page table**, = leaf-page count for multi-level (oid7=10, oid73f=3, oid760=1, ...)`;
  register GN_IDXR_003 "Root 0x18-0x20: number of extents" (notes: "desc+0x18 = number of leaf extents/pages ... == leaf-page
  census on every clean multi-level table ... PRADE 'number of extents' CORRECT"); docs `btree_node.md` :46 "leaf-page /
  extent count for the whole table", :132 "the leaf-extent count", :203 "the leaf-page count".
- **Proposed.** "the tree's page count minus one -- every page below the root: 0 for a one-page tree, the leaf count on two
  levels, the leaves and the inner pages on three".
- **Why.** Disk: = pages - 1 on 89,337 of 89,337 complete trees of the corpus; the 76 trees with inner pages below the root are the only ones that tell the two readings apart, and every one of them
  follows pages - 1: objects 0x7 and 0x8 (12 each), roots 7 and 8 (8 each), object 0x763 (3), roots 0 and 5, objects
  0x5330, 0x5331, 0x5335, 0x258f, 0x1631, 0x15c2 and 0x70c (2 each), roots 2, 4 and 6 and 12 other objects (1 each)
  (`../census/node/node_corpus.jsonl`, the `extents_eq_walk` lists).
  Static, two readings on 17134 (the lead; an independent second reading, `../consolidation/second_reading_root_counts_17134/
  READING.md`: table +0x40 copied to the descriptor's +0x18 by `CopyStateToTreeUpdateGenAndAcquireGeometryLock` :82621 and
  `ChecksumWritePlanRoot` :76048; +1 at a split :66716, a root push :67193 and a merge's new node :66041, -1 at a collapse
  :70488, a root pop :70548 and each node a merge frees :66114, :66135 -- every node below the root) and one on 26100.9818.
  The lead on 17134 -- the value is the table object's +0x40, copied with its +0x38
  (the row count) to the state the root is written from (`CopyStateToTreeUpdateGenAndAcquireGeometryLock` :82620-82621),
  raised by a split (`InsertWithBucketSplit` :66716) and a root push (`PushIndexRoot` :67193), lowered by a merge and a
  collapse; the second reading on 26100.9818 (`../consolidation/second_reading_node_root/`) -- read into the table object's
  +0x38 at open (`CreateIndex` :102379), +1 at a split (`InsertWithBucketSplit` :142311) and a root push (`PushIndexRoot`
  :222827), -1 at a collapse (`TryToCollapseFromPage` :82392) and a sibling merge (`AttemptSiblingMerge` :83264-83266) --
  every page below the root, not only leaves. **Embedded tables too**: on the 2,615 embedded descriptors whose pages
  below were read (the auditor's answer check 3.1, `../census/embedded_child/NOTES.md`) -- all 2,615 reached through
  listed rows (the classed census of 2026-11-30, `../census/embedded_child/r3_summary.txt`) --, +0x18 = the pages below on
  2,615 of 2,615. (The sentence on "12 others" with +0x18 = +0x20 = 0 is withdrawn: those 12 descriptors lie in a node's
  free area, item 7.1.) The
  master's example "oid7=10" is a leaf count: every object 0x7 tree in the census with 10 leaves has three levels and
  +0x18 = 11 (e.g. `win10refsmini`, below).
- **Public samples (the auditor, repeatable by anyone):** +0x18 = pages - 1 on 711 of 711 trees; it equals the leaf count
  on 707; the 4 that tell the readings apart are roots 7 and 8 of `win11refs2tsnapshots` and `win11refs2tspecials` (376
  pages: 1 root, 2 at level 1, 373 leaves; +0x18 = 375).
- **Example.** `win10refsmini` object 0x7: 12 pages (the root at level 2, one inner page at level 1, 10 leaves). Its descriptor:

  ```text
  0050: 70 00 00 00 28 00 00 00 01 00 00 00 90 e0 00 00
  0060: 90 e0 00 00 02 00 00 00 0b 00 00 00 00 00 00 00     +0x18 = 0x0b = 11 = 12 pages - 1 (the leaves are 10)
  0070: 83 01 00 00 00 00 00 00                             +0x20 = 387 rows
  ```
- **Impact.** Master one row; register GN_IDXR_003 (description, notes); docs `btree_node.md` :46, :132, :203. No tool
  change: no command prints the field.
- **If not changed.** Anyone counting a table's leaves from +0x18 over-counts a three-level tree by its inner pages.
- **Recommendation.** Accept; erratum (the driver sentence on two readings of 17134 and one of 26100.9818, whose write back
  to the root was not found; the disk decides on every case that separates the readings).

### 5.2 +0x06 is 0xE010 on the allocator roots (block D; the docs already say so)

- **Now.** Master :191 `| 0x06 | 2 | (not decoded) | u16 | 0 or 1; carried with the schema id by
  MsParseEmbeddedTableInfoFromRow (E168) | NOT_TESTED |`; docs `btree_node.md` :43 already: "the upper half (+0x06) is a
  separate field that tracks the table -- 0xE010 on allocator pages, 0x0001 on the tables of schemas 0x0130 to 0x0160".
- **Proposed.** Master: "the table schema definition's u16 at +0x08 -- the Schema Table's u32[8] --, stamped when the
  root is made: 17134's `CreateIndexRoot` sets +0x06 (and +0x08 bit 0x1) on a fresh root from the definition and refuses a
  root whose +0x06 differs (refs_win10.decomp.c :65089-65097, the argument from `CreateIndex` :73075; read twice); on
  26100.9818 a schema change of an embedded table copies the old root's +0x06 (`UpdateEmbeddedTableSchema` :224064), and
  the stamp at creation was not found by either reader. On disk +0x06 equals the schema's u32[8] on 89,337 of 89,337 root
  pages (on the root pages' schemas: 1 on 0x130-0x160, 0xE010 on 0xE010, 0 on 0xE030-0xE140; each schema's u32[8] one
  value on every volume that holds it, `../census/schema/sc_corpus.jsonl`, and in the roots, `../census/table_root/x06_corpus_summary.txt`)".
  Status kept.
- **Why.** Disk: `../census/table_root_x06_census.py` (`../census/table_root/x06_corpus_summary.txt`, 14:01:40-14:12:23Z),
  every tree root page by its schema id (+0x0C): no schema carries two values; the 4 relaxed captures the same (their one
  garbage root, schema 0x3c18, reads 0). The auditor's request (R7; 711 of 711 on the public samples). Static: found by
  the second reading (`../consolidation/second_reading_node_root/READING.md` Q4), read again by the lead (`COMPARISON.md`).
- **Example.** The root 1 (allocator) descriptor, the same on `win10refsmini` and `win11refstestmftecmd`:

  ```text
  0050: 28 02 00 00 28 00 10 e0 01 00 00 00 10 e0 00 00     +0x04 0x0028, +0x06 0xe010; +0x0C the schema 0xe010
  ```
- **Also in the docs, stale:** the same cell ends "Reading the whole `u32` as the size is wrong on **nearly three root
  pages in four**"; the census gives 87,427 of 89,337 root pages (97.9 %) whose +0x06 is not 0 -> "on 87,427 of 89,337 root
  pages".
- **Recommendation.** Accept; addition (the master follows its docs), and the docs count.

### 5.3 +0x14 measured on root pages (block A)

- **Now.** Master :195 `| 0x14 | 4 | Checksum type (u16) + integrity (u16 +0x16) | u32 | = 2; CreateIndex requires the u16
  to equal the volume's checksum type ...; decoded and measured in embedded records ...` -- "= 2" is wrong on the SHA-256
  volumes, and the row says root pages were not measured.
- **Proposed.** "the u16 = the checksum type of the reference that reached the page on 89,337 of 89,337 root pages (2, and 4
  on the SHA-256 volumes); +0x16: 0 (88,898), 1 (438), 2 (1)".
- **Public samples (the auditor):** +0x14 = 4 on the 145 root pages of `wininsiderrefs8gtest2` (SHA-256), 2 on the
  other 566; = the reference's type byte on 711 of 711.
- **Impact.** Master one cell. Docs `btree_node.md` :45 already says "2 on most volumes; 4 on a SHA-256 volume" (the same table, the +0x14 row).
- **Recommendation.** Accept; erratum (small: the "= 2").

### 5.4 Counts (block E)

+0x04 0x28, +0x08 1, +0x0C = +0x10 on 89,337 of 89,337; +0x20 = the rows walked on 89,323, the 14 others one higher, all
the reparse index of a volume formatted at 3.4 (0x540 / 0x541; 5 volumes still at 3.4, 2 upgraded to 3.14) -- the master's caveat (it counted 30 of 34,207). **Recommendation.** Accept; count.

---

## 6. Checkpoint

### 6.1 +0x5C follows the driver that wrote the record (block D, an erratum as E183)

- **Now.** Master :319 `| 0x5C | 4 | Page reference size | u32 | 0x68 (v3.4), 0x30 (CRC64), 0x48 (SHA-256) |`; register
  FS_CHKP_RA_002 "0x68(3.4), 0x30(3.14/CRC64), 0x48(3.14/SHA256)"; docs `chkp.md` :29 "0x68 (formats 3.4-3.9), 0x30 (CRC64),
  0x48 (SHA-256)". FS_CHKP_RA_003 already says an upgrade changes it from 0x68 to 0x30.
- **Proposed.** "recomputed at every checkpoint from the volume's format (`GetCheckpointRecordLcnWithChecksumSize`): 0x68
  (104) while the volume is at 3.4 / 3.7 / 3.9, from 3.10 the size of a page reference with its checksum -- 0x30 with
  CRC64, 0x48 with SHA-256; so a
  volume upgraded to 3.14 carries 0x30 here while its superblock keeps 0x68 (E183)".
- **Why.** Static, two readings. Disk: 0x68 on the 24 copies of the 12 volumes at 3.4 / 3.7 / 3.9, 0x30 on the 8 copies of
  the 4 upgraded volumes, 0x48 on the 8 SHA-256 copies (248 copies).
- **Example.** `labM_after_rebuilt` (upgraded from 3.4): its checkpoint's +0x5C is 0x30 while its superblock's +0x7C is 0x68.

  ```text
  CHKP 0050: 00 00 00 00 03 00 0e 00 e0 00 00 00 30 00 00 00     +0x58 0xe0, +0x5C 0x30
  SUPB +0x7C = 0x68
  ```
- **Impact.** Master one row; FS_CHKP_RA_002's description and formats; docs `chkp.md` :29 one clause (the superblock /
  checkpoint difference on an upgraded volume). No tool change.
- **Recommendation.** Accept; erratum (the twin of E183).

### 6.2 Bytes of an earlier record survive in the record (block D)

- **Now.** Nothing in the master or the docs.
- **Proposed.** Master A.4 prose and a paragraph in `structures/chkp.md`: "the record is written from one buffer: the chosen
  copy read whole at mount (`ReadLatestCheckpoint`), formatted in place at each checkpoint (`FormatCheckpointRecord`, which
  clears only each root reference's slot and the optional area's two words); nothing clears the rest, so bytes the formatter
  does not write keep the record read at mount".
- **Why.** Static, two readings (17134 :45464; 26100.9818 :217309). Disk, 5 volumes: the four upgraded volumes (both
  copies) keep 113-135 bytes past the new references (on `win1122h2test_afteropenedwithinsider` 2 of its 113 at 0xAC-0xAD,
  before the offset table); on `labM_after_rebuilt` they are its pre-upgrade 3.4 root
  references, byte for byte its source volume's checkpoint; `labFbeforereboot` keeps 2 bytes of an earlier optional area.
- **Example.** `labM_after_rebuilt`'s chosen checkpoint copy: its own 13 references end at 0x380; bytes 0x3A0-0x647 equal those of `win10refsmini`'s checkpoint (the volume it was copied from) on 680 of 680 -- 3.4-era 104-byte root references:

  ```text
  labM_after_rebuilt  03a0: 00 00 00 00 00 00 00 00 0c 00 07 00 00 00 00 00
                      03b0: 0d 00 07 00 00 00 00 00 0e 00 07 00 00 00 00 00
  win10refsmini       03a0: 00 00 00 00 00 00 00 00 0c 00 07 00 00 00 00 00
                      03b0: 0d 00 07 00 00 00 00 00 0e 00 07 00 00 00 00 00
  ```
- **Impact.** Master prose; docs one paragraph. No tool change now (a later `structure chkp -v` could show these bytes: not
  proposed).
- **If not changed.** An examiner who sees non-zero bytes after an upgraded volume's root references has no explanation;
  with it, they are the 3.4-era root references: the LCNs of the volume's tables before the upgrade.
- **Recommendation.** Accept; addition.

### 6.3 Counts (block E)

Master :306 "all 234 checkpoint copies of the 117 ReFS volumes pass every test that applies" -> 248 copies of 124 volumes
(2026-11-28), and the same sentence's "flag 0x200 on the 206 copies of volumes recorded as 3.11 or later, on none of the
28 copies of 3.4-3.10 volumes" -> 220 and 28; 13 roots on all; 0 non-zero bytes after the digest in all 3,224 root references. **Recommendation.** Accept.

### 6.4 +0x50 / +0x52: the version the volume was formatted at (from 3.10; 0 earlier), which the refs.sys builds read do not write (block D)

- **Now.** Master :315 `| 0x50 | 4 | Version echo | u32 | packed minor<<16 | major on native v3.10+; 0 on upgraded/legacy |`.
- **Proposed** (the name qualified after the auditor's round 2b). "u16 +0x50 / +0x52, the major / minor version the
  volume was formatted at, from 3.10 (0 on a volume formatted earlier): `ReadLatestCheckpoint` requires
  each to fit a byte, keeps them (VCB +0x846 / +0x847) as the version `FormattedSinceVersion` tests, and refuses a record
  whose version is above the driver's own (26100.9818; 17134 compares +0x50 alone, else 0xC000014F); no refs.sys build read writes them
  (17134, 26100.9818, Insider 29574): `FormatCheckpointRecord` fills the buffer the chosen record was read into and writes +0x54 / +0x56 (the current
  version) but not +0x50 / +0x52 (read twice on 26100.9818: the lead and an independent second reading; on 17134 and
  Insider 29574 the second reading). No writer in refs.sys on the builds read; the format path, outside refs.sys, was
  not read (so the writer at format is an inference). Disk: 0xE0003 (3.14) on the 212 copies of volumes formatted at 3.14,
  0xA0003 (3.10) on 4, 0 on the 32 copies of volumes formatted at 3.4-3.9, upgraded ones included."
- **Why.** `../consolidation/second_reading_container_chkp/COMPARISON.md` (the CmsVolume constructor D98 :202286-202292,
  `FormattedSinceVersion` :117951-117961, `ReadLatestCheckpoint` export :149-163, `FormatCheckpointRecord` export :47-55);
  disk: the checkpoint census (248 copies).
- **Impact.** Master one row (its name and its writer); register FS_CHKP rows that name +0x50 (to list at landing); docs
  `chkp.md` :25, one row. No tool change.
- **Recommendation.** Accept; addition (the field keeps its values; its meaning and its writer are new).

### 6.5 +0x98's value and +0x58's place (block D; the docs already say so)

- **Now.** Master :329 `| 0x98 | 4 | Root-offset table length (with flag 0x0200) | u32 | the table's length in bytes (>= 4
  and >= 4n) ...`; :318 row 0x58 lists the values (0xD0 / 0xE0 / 0xE8) without saying why. Docs `chkp.md` :39, :98-99,
  :110-117 already: "(4n + 0xB) & ~7 ... 0x38 (56) for 13", "+0x58 = the table's offset + its length".
- **Proposed.** The master rows say what the docs say: "(4n + 0xB) & ~7 (0x38 with the 13 roots); the self-descriptor follows
  the table: +0x58 = +0x94 + +0x98; the 17134 driver, which has no flag 0x200, puts it at 0x98 + the length, while 26100
  and Insider put it at 0xA8 / 0xB0 + the length whether the flag is set or not" (`FormatCheckpointRecord` 26100.9818 :54,
  :59, :61, :63; Insider 29574 :52, :57-61; 17134 :53-55).
- **Why.** Static, two readings (the blind reader found it independently); disk 248 of 248 copies.
- **Example.** With flag 0x200 (`win11refstestmftecmd`, 0x682) and without (`win10refsmini`, 0x2):

  ```text
  win11refstestmftecmd  0090: 0d 00 00 00 a8 00 00 00 38 00 00 00 ...   n 13, +0x94 0xa8, +0x98 0x38; +0x58 0xe0 = 0xa8 + 0x38
  win10refsmini         0090: 0d 00 00 00 38 01 00 00 a0 01 00 00 ...   no table: +0x94.. the offsets; +0x58 0xd0 = 0x98 + 0x38
  ```
- **Recommendation.** Accept; addition (the master follows its docs).

---

## 7. Root references

Measured inside the checkpoint's census (3,224 references: every one verifies but the damaged captures'; padding after the
digest 0 on all). No proposal for the root references.

### 7.1 Zero-digest references found by scanning lie in a node's free area: D.1 stands (block D; withdrawn after the auditor's round 2b)

- **Now.** Master D.1 :1914-1918: "Measured over all inner B+-tree rows on six volumes ... **616 of 616** child pages
  match the digest in the row that points at them, with **0 references carrying no digest**". **It stands.**
- **What was proposed (round 2, 2026-11-29 / 30), withdrawn.** The census of the pages below embedded inner nodes found 12
  child references with checksum type 2, length 8 and an all-zero digest (4 tables of `win1122h2test` in its three
  captures), and this item proposed to narrow D.1, a docs sentence ("the driver cannot read such a page") and a tool
  check that reports a zero digest.
- **Why it is withdrawn (the auditor's F12, confirmed).** The 12 are not references the volume uses. In each row the
  value's own table (schema 0x1C0, node at value +0xA8) is an inner root with one listed row (value +0xD0..+0x10F) whose
  reference carries a digest that verifies; the node's data ends at +0x110 and its key index starts at +0x31C, its +0x08
  (0x20C) being exactly that gap; the schema-0x1A0 descriptor holding the zero-digest reference is at value +0x168 --
  **in that free area**, 12 of 12 (read from the images, `../consolidation/round2b_answers/f12_locate.txt`; the auditor's
  `w71b.py` on our witness gives his output byte for byte). The live references are in the pages the live rows name:
  each holds a listed row with the schema-0x1A0 table, +0x18 = 1, +0x20 = 1, 1, 1, 11, and one reference to the page the
  free-area bytes named, with a digest that verifies (his prediction R1, written before the bytes were read: 4 of 4,
  `../consolidation/round2b_answers/r1_check.txt`; the pages, `../witness_round2/win1122h2test_R1_live_pages.txt`). The
  census counted the free-area bytes because it accepts a node at every 4-aligned offset of a value where its header
  validates (`nodes_in`), listed or not -- corrected: every embedded node is now classed (`../census/embedded_live.py`,
  the auditor's R3; the restated counts in 3.7, 4.4, 4.5, 4.7, 5.1). So: D.1 unchanged; no docs sentence on reading such
  a page; no tool change -- `integrity --fullchecksums` passing these volumes is right, and the four files' extents are
  read through the live rows. The static readings of 2026-11-30 (`ReadPageWorker`, `SmartIoReadAndRepair`,
  `../consolidation/static_steps_2026-11-30/`) stay as driver facts; they do not concern these bytes.
- **What is kept (the auditor's point 7).** One docs sentence for the remnants section: "a node's free area can hold the
  bytes of rows the node no longer lists, including a page reference whose digest is all zeros; such bytes are a
  remnant, and a zero digest in bytes that no listed row reaches is not damage". That these bytes are the rows a root push
  left behind (the push copies the rows to the new page and keeps one; the extent table had just become an inner node,
  its reference without a digest yet and its descriptor without counts) is the auditor's inference, fitting 5.1's
  reading; the driver's order of these steps is not read, so it stays out of the docs sentence.
- **Impact.** No master change; docs one sentence (remnants); no tool change. The method gains two rules (listed or
  scanned, stated for every census; locate anomalous bytes before reading the driver: `../BOOTSTRAP_AUDIT_METHOD.md`).
- **Recommendation.** Withdraw the narrowing, the docs sentence and the tool proposal; accept the remnant sentence
  (addition).

---

## 8. Container Table rows

### 8.1 The key is the value's first 16 bytes, stored once (block A)

- **Now.** Master B.1 key :404 `| 0x08 | 8 | Constant tag | u64 | Always 0x0000000100000000 |`; value :410 `| 0x00 | 8 |
  Container ID | u64 | Redundant copy of key |`, :411 `| 0x08 | 8 | Constant tag | u64 | Redundant copy of key |`; docs
  `container_table.md` :19, :25-26 the same, and :243 "the value begins immediately after the 16-byte key, so `key_off ==
  value_off == 0x10`" (self-contradictory); register CT_CTBL_009 "0x10-0x17: Container ID (Lee)", notes "exact offset within
  row value not yet verified".
- **Proposed.** "the key is the value's first 16 bytes, stored once (the row header's key offset = value offset = 0x10, key
  length 16): u64 container id, u32 +0x08 = 0, u32 +0x0C = 1; the comparator orders by +0x0C, then the id, then +0x08"; the
  value rows 0x00 / 0x08 "(the key)"; docs :243 "the key and the value both begin at row+0x10: the key is the value's first
  16 bytes"; CT_CTBL_009 "row+0x10..+0x17: the container id, the key's first 8 bytes (= the value's)".
- **Why.** Static, two readings: `PersistNewContainer` points the key and the value at the same bytes (26100.9818
  :228691-228694), `AddToIndex` stores a key that lies inside the value once (:10357), `CreateNewBaseContainerForCache`
  writes {id, 0, 1} (:274375-274377), `MatchContainerKeys` compares +0x0C first (:14-28). Disk: key offset = value offset =
  0x10 on 731,365 rows of root 7 and 731,554 of root 8 (the 120 verified volumes); +0x08 / +0x0C = 0 / 1 on all.
- **Example.** A Container Table row (`win10refs110g`, container 26), from the row's offset 0:

  ```text
  0000: b0 00 00 00 10 00 10 00 00 00 10 00 a0 00 00 00     row size 0xb0; key offset 0x10, key length 0x10; value offset 0x10 (+0x0A), length 0xa0
  0010: 1a 00 00 00 00 00 00 00 00 00 00 00 01 00 00 00     the key = the value's +0x00..+0x0F: id 0x1a, u32 0, u32 1
  ```
- **Impact.** Master B.1 key table (+0x08 split into two u32) and two value rows; docs `container_table.md` :19, :25-26,
  :243; CT_CTBL_009's description and notes; **and master B.5's "value-overlaps-key on 238/238 PCT rows and 0 on every
  other table"** (structure_reference.md :719-720), which these rows contradict -- as do the allocator rows (the
  1.14.3 audit, 2026-11-29: key offset = value offset = 0x10 on 5,797 rows of roots 1, 2, 11, 12). No tool change (`ct_row` reads the id from the key).
- **If not changed.** The records describe 16 bytes stored twice; a parser built on them looks for a key copy that is not
  there.
- **Recommendation.** Accept; erratum.

### 8.2 Drop the 0x9C padding row (block A)

- **Now.** Master :423 `| 0x9C | 4 | Padding | -- | | CONFIRMED |`, overlapping `| 0x98 | 8 | Range 0: length | u64 |`
  (E139); register CT_CTBL_008 "0x98-0xA0: number of clusters (4K, Prade)", INFERRED, its notes still "0x98 holds the CPC
  trailing copy".
- **Proposed.** Remove the row; the 0x98 row: "= +0x18 on the 452,555 160-byte rows" (the measurement it defers to "the claims
  audit's C1"; on the 278,999 224-byte rows the length is at +0xD8, and = +0x18 there too: the range's length at
  value[len-8] = +0x18 on 731,554 of 731,554); CT_CTBL_008 "0x98-0x9F on a 160-byte row (0xD8-0xDF on a 224-byte one): range
  0's length (u64, clusters), = the container's clusters on every row", CONFIRMED (disk; E139's driver reading).
- **Impact.** Master: one row removed, one cell; CT_CTBL_008's description, notes and status. No docs or tool change.
- **Recommendation.** Accept; erratum.

### 8.3 The two copies' difference, re-measured (block E)

- **Now.** Master :385 (B.1's failover paragraph, E135): "the two copies hold the same rows on 111 of the 117 ReFS volumes;
  on the other 6 they differ ...".
- **Proposed.** The figures were found again exactly; one volume more: `labM_after_rebuilt` (upgraded from 3.4), 25 of 31
  rows (16 in bit 0x2000, 9 in 0x4000) -- "7 of the 124" (the three `_corrupted*` volumes not compared: their root 7 does not read). Why root 8 lacks the bits: not settled, narrowed
  (2026-11-29, `../consolidation/second_reading_container_chkp/COMPARISON.md`): every write method of the failover table
  passes an operation type naming both copies (`AddToIndex`, `UpdateFailoverTableRow` 0x101, `UpdateInIndex` /
  `DeleteFromIndex` 0x200010101, the Container Table's `PersistContainerCache` 0x101; 26100.9818 refs.decomp.c :150092,
  :150146, :225164, :224482, :57796), so a write reaches both; a change made through a pin taken without its write flag
  (`PinInIndex` :57999-58002) would reach the current copy only, and while one copy is marked failed a second copy's call
  can be dropped (`InvokeTableMethodInternal` :58314-58324) -- whether either happened on the upgraded volumes is not read.
  The bits themselves are set in memory by `MarkContainerFullyAllocatedIfNeeded` (0x4000 set, 0x2000 cleared, :228300-228306).
  **The write-back, read now** (the lead, 2026-11-30, `../consolidation/static_steps_2026-11-30/READING.md`):
  `PersistContainerCacheWorker` recomputes both bits from the allocated count when the container's +0x19 carries 0x10
  (:41609-41610, :41633-41643) and writes the whole cached row with `UpdateFailoverTableRow` (:41857), operation 0x101
  (:150146-150147), both copies -- the second copy's call dropped only while a copy is marked failed (:58315-58318); one
  reading. So the write-back does not leave the bits in one copy; the cause stays open,
  narrowed to the one-copy paths above, and the lab decides.
  (An independent second reading took the table for one tree; decided against it by the failover pair the master reads
  twice and by the two copies' different bytes.)
- **Example.** `win10to11refs4g`: 55 of 63 rows differ; container 5, value +0x10..+0x2F in each copy:

  ```text
  root 7: 0010: 01 00 00 00 01 40 00 00 00 40 00 00 00 00 00 00     flags 0x4001
  root 8: 0010: 01 00 00 00 01 00 00 00 00 40 00 00 00 00 00 00     flags 0x0001
  (+0x20, the allocated count, is 0x4000 = +0x18 in both: full)
  ```
- **Impact.** Master one paragraph's counts. No docs change (`container_table.md` :175-176 says "on some volumes"); tool
  comments only (:3023, :3172).
- **Recommendation.** Accept; count.

### 8.4 The 16-byte units: the driver's checksum-merge buffer; on disk not decoded (block A)

- **Now.** Master :420 `| 0x50 | 16k | k units of 16 bytes, before the ranges | ... their content is not decoded (the
  earlier "integrity checksum buffer" had no evidence, **E139**) | CORRECTED |`; register CT_CTBL_RA_006 "their content is
  not decoded, and no reading names them an integrity checksum buffer (E139) ... E1: zero on 80+ images except 1 container
  on win10refs2tspecials"; docs `container_table.md` :35 `| 0x50 | 64 | k = 4 units of 16 bytes | -- |`.
- **Proposed** (the auditor's narrower text, review section 3.3, narrowed on two points his sources leave open): "k
  units of 16 bytes. 0 on 731,552 of 731,554 corpus rows. Driver (static: 26100.9818, the writer read twice, the reader
  once; Insider 29574's call site, the second reading): the buffer a container's validated ranges' checksums are merged
  into (`PARITY_ENCODER`), written by `UpdateContainerChecksumsForCheckpoint` when the transaction carries flag 0x400,
  which `CmsVolume::Checkpoint` sets (26100.9818 refs.decomp.c :6375; other setters not traced). The two non-zero corpus rows
  (`win10refs110g` container 26 and `win10refs2tspecials` container 195) are on 3.4 volumes, written by a path not
  identified; their content is not decoded." The earlier proposal ("a finite-field parity of the container's cluster
  checksums ...") read as a description of bytes no corpus row written by that path shows.
- **The reader, read twice now** (2026-11-29, `../consolidation/second_reading_container_chkp/COMPARISON.md`):
  `RotateContainers` copies the row's 16k bytes (the container object's value +0x50) into a buffer (`memmove(local_2f0,
  pSVar35 + 0x2a0,(ulonglong)local_220);` with `local_220 = *(int *)(this + 0x18c) << 4;`, 26100.9818 refs.decomp.c
  :230395-230398) and has `ValidateContainerRotationBuffer` check the rotation's data against it with the range's integrity
  bitmap (:230478); a mismatch a repair (`SmartIoReadAndRepair`) does not cure sets the container's flag 0x0100 (8.5). So
  the units are the expected checksums of a container's data, checked when the container is rotated. The proposed text
  gains: "read back by `RotateContainers`, which checks a rotated container's data against them".
- **Why.** Static: the writer read twice (`SetContainerRangeValid` 26100.9818 refs.decomp.c :81580-81590 merges into the entry's buffer,
  :81453 calls `UpdateContainerChecksumsForCheckpoint`, which writes 16k bytes at value 0x50, :232257-232262); the content
  named by the driver's own symbols (`MergeChecksums` of `CmsCrc32` / `CmsCrc64` with `PARITY_ENCODER<FINITE_FIELD |
  FAST_FINITE_FIELD, word>`, 17134 :231451, :231493); the reader (`ValidateContainerRotationBuffer`) and the XOR
  accumulation: the second reading only. Disk: the census. Not settled: which 17134 path wrote the two non-zero rows (17134
  has the merge but no `UpdateContainerChecksumsForCheckpoint`).
- **Example.** `win10refs110g` container 26 (3.4): the 64 bytes at value +0x50 (row 0x60-0x9F) are non-zero:

  ```text
  0060: 2d b7 c4 16 f6 38 bb 76 c9 20 41 a3 5f 36 5a 98
  0070: b8 bb e3 d0 68 78 d8 dd 2f 50 48 0b 24 ad 5f a5
  0080: fd 16 26 99 6e 12 96 93 4f d6 c2 19 84 5b ea 34
  0090: b1 a3 60 7e ba 92 3a 0c 80 88 33 32 0c ed e5 00
  ```
- **Impact.** Master one row; CT_CTBL_RA_006 (description, the count "except 1 container" -> 2); docs `container_table.md` :35
  and one sentence; an erratum amending E139 (which said "not decoded"). No tool change (the tool does not read them).
- **If not changed.** The records say "no evidence" where the driver names the buffer's writer.
- **Recommendation.** Accept; erratum (amends E139: its "no evidence named them an integrity checksum buffer" -- the
  register's "no reading names them" -- no longer holds for the driver, its "not decoded" holds for the bytes).

### 8.5 The flag bits (blocks C and F)

- **Now.** Master B.1a: :437 `| 0 | 0x0001 | Contains metadata | INFERRED |`, :440 `| 6 | 0x0040 | Contains file data |
  INFERRED |`, :442 `| 9 | 0x0200 | Specific allocation tier | INFERRED |`, :443 `| 13 | 0x2000 | Unallocated / available (one
  driver reading: no cluster allocated) | INFERRED |`, :444 0x4000 CORRECTED (E120). Docs `container_table.md` :112-116 "one
  driver reading (26100.9444) names 0x0040 (reserved) and 0x2000 (no cluster of the container allocated); 0x0001, 0x0200 and
  0x0400 are not decoded here", :274-275. Tool `structure containers` labels 0x4000 "all allocated" (:30171), not 0x2000.
- **Proposed.**
  - **0x2000 / 0x4000** (the auditor's answer check, section 3.4 point 1: the text rests on the allocator test, not on the
    stored count): "0x2000: no cluster of the container is allocated; 0x4000: every cluster is allocated -- set and cleared
    together by the driver from its count of the container's allocated clusters (`RefreshContainerAllocationStatusIn
    ContainerEntry` 26100.9818 :46-51; `MarkContainerFullyAllocatedIfNeeded` :40-41 sets 0x4000 and clears 0x2000); read on
    26100.9818 and Insider 29574, the same code on 26100.8115 to .9818 by the export's identity table (17134 writes the count
    +0x20 and no bit). On the volumes at 3.7 or later the bits of root 7 match the Medium allocator's rows on every row
    (696,446 of 696,446). Root 8, the second copy, matches on every row but 135, which carry neither bit -- all on the three
    volumes upgraded from 3.4 (8.3: why, not settled). No volume still at 3.4 carries either bit. The row's stored count
    (+0x20) is not that count on every row (`labM_after_rebuilt` containers 0x3 and 0x11: the bits follow the allocator,
    the stored count does not)", **CONFIRMED (static and disk)** for root 7. **Counted apart, the damaged captures**: the
    four `win11refs2tmillionsofactions` captures (read in the relaxed pass), 4,000 of the 4,016 testable rows in each root;
    the other 16 are containers 0xC2-0xC5, flagged 0x2000 in both copies with 2,840 to 16,376 of 16,384 clusters allocated
    by the capture's Medium allocator rows.
  - **0x0001 / 0x0200**: "set by `PrePopulateSystemAllocator` on a container it pre-populates for the allocator of kind 2 --
    the one built from checkpoint root 0xC, the Small Allocator -- (0x0001, `SetContainerStationary`) or for the other system
    allocators (0x0200, `SetContainerHasGlobalTableData`); `Extend` also sets the containers of one range stationary
    (`SetContainersInRealRangeStationary`, :205338). Read by `SetContainerRangeValid` (no checkpoint-clock test for such a
    container, :81427-81431), `PersistContainerCacheWorker` (:41546-41547) and the two delete-queue paths (no
    re-verification, :63937-63938, :284031-284032)" (the `PrePopulateSystemAllocator` writers read three times, `Extend`'s one reading; the readers twice:
    `../consolidation/second_reading_container_chkp/COMPARISON.md`) (`PrePopulateSystemAllocator` refs.decomp.c :209633-209637; `InitializeVolumeAllocator` :207551-207555); on disk
    (root 7, the rows whose real range the Medium allocator covers: every row on 3.7 and later, all but 286 on 3.4)
    0x0200 is set on exactly the containers a Container allocator (root 2) row covers (2,405 of 2,405, on no other), and
    0x0001 on every container a Small allocator (root 12) row covers (374 of 374) and on 975 others -- so the text does not
    say that 0x0001 identifies the Small allocator's containers; status kept INFERRED for a meaning beyond the writer;
    form: an erratum for each replaced label (the old labels had no evidence).
  - **0x0040 / 0x0400**: "set while the container is reserved (`SetContainerReserved`; 0x0400 when its param_5 is set)"; status
    kept INFERRED.
  - **0x0100** (new; no master row): "set by `SetContainerStationaryForChecksumMismatch` when a rotation finds the data
    unequal to the row's checksums and a repair does not cure it (`RotateContainers` :230478-230496); cleared by
    `PersistContainerCacheWorker` once the container holds no allocated cluster" (two readings); 0 corpus rows carry it.
  - Tool: `structure containers` labels 0x2000 "none allocated" (optional).
- **Why.** Static: three readings for 0x2000 / 0x4000 (the lead, the second, the blind) and for the 0x0001 / 0x0200 writers
  in `PrePopulateSystemAllocator` (`Extend`'s one); two for their readers, for 0x0040 / 0x0400 and for 0x0100's setter. Disk (the auditor's test, `ctflags.py` / `ctflags3.py`, on our walker: `../census/container_alloc_census.py`,
  `../census/container_alloc/ca_corpus_summary.txt`, 13:43:25-13:59:11Z): each container's allocated clusters counted
  from the Medium allocator's rows over its real range. On the 111 verified volumes at 3.7 or later, 0x2000 iff none and
  0x4000 iff all of the container's clusters are allocated on 696,446 of 696,446 rows of root 7; in root 8 on all but 135
  rows, which carry neither bit, all on the three volumes upgraded from 3.4 (`win10to11refs4g`, its after-mount capture,
  `labM_after_rebuilt`); no 3.4 volume carries either bit. The 4 relaxed captures (`win11refs2tmillionsofactions`):
  4,000 of the 4,016 rows that could be tested in each root (60,752 per root not testable: their real range is not
  wholly covered by the capture's Medium allocator rows); the 16 others are 4 containers (0xC2-0xC5) flagged 0x2000 in
  both copies with 2,840 to 16,376 of 16,384 clusters allocated. The stored-count test (where a counted +0x20 exists: the 3 upgraded volumes, root
  7) holds on 155 of 157 rows; the 2 others, `labM_after_rebuilt` containers 0x3 and 0x11, agree with the allocator --
  0x3 carries 0x4000 with 16,384 of 16,384 allocated and a stored count of 12; 0x11 carries neither bit with 633 of
  16,384 allocated and a stored count of 0; both copies of each row are the same bytes
  (`../census/container_count_vs_alloc.py`, `../census/container_alloc/r2_labM_after_rebuilt.txt`): on both, the flags
  follow the allocator and the stored count is what disagrees.
- **Example.** `win10to11refs4g` container 5 (above): +0x20 = 16384 = +0x18, and root 7 carries 0x4000; containers counted 0 carry 0x2000 (47 of 47 in root 7).
- **Impact.** Master B.1a four rows changed and two added (0x0100 and 0x0400 have no row today); docs `container_table.md` :112-116, :274-275; tool label (if accepted: the Type column of
  `structure containers` on most rows of every volume formatted at 3.7 or later, a large accounted golden change).
- **Recommendation.** Accept the records; the 0x2000 status change; the tool label in 1.14.2 if you accept the golden change,
  else later.

### 8.6 Counts (block E)

Flags 0x2000 (691,155), 0x0 (35,026), 0x4200, 0x4001, 0x4000, 0x1, 0x2440, 0x200, 0x2040, 0x40; +0x20 all-ones on 696,478;
+0x2C 0xFFFFFFFF on the 63 rows of `win1121h2test` (the master's figure, found again). **Recommendation.** Accept.

### 8.7 +0x18 is a u64 on 17134 (block B)

- **Now.** Master :414 `| 0x18 | 4 | Clusters per container (CPC) | u32 | 16,384 (4 KiB) or 1,024 (64 KiB) |`, :415 `| 0x1C |
  4 | Padding |`; docs `container_table.md` :29-30 the same.
- **Proposed.** Add: "17134 writes and reads it as a u64 over +0x18..+0x1F (`RealRangeToContainerRange` :32199, the u64
  store `_Dst[3] = uVar11`; `PinContainerRange` :34363); 26100.9818 as a u32 (`CreateNewBaseContainerForCache` 26100.9818 :274401; the other builds not read for it), so +0x1C is
  the u64's high half on rows a 3.4 driver wrote; 0 on all 731,554 rows"; and the size: "64 MiB / the cluster size unless a
  volume flag selects another (17134 `UpdateContainerSizeIfNeeded` :46399-46401: 256 MiB under `+0xB5C & 0x800000`)".
- **Why.** Static, two readings (the blind reader and the lead). Disk: 16384 / 1024 on every row.
- **Example.** A row a 3.4 driver wrote (`win10refs110g`, container 26), value +0x18..+0x1F: `00 40 00 00 00 00 00 00` (row 0x28-0x2F above): 16384 as a u32 or a u64.
- **Impact.** Master two rows; docs two rows. No tool change (the tool's u32 read gives the same value).
- **Recommendation.** Accept; erratum.

### 8.8 +0x10 is a byte (block B; the docs already say so)

- **Now.** Master :412 `| 0x10 | 4 | Format version | u32 | Always 1 | CONFIRMED |`; docs `container_table.md` :27 already `|
  0x10 | 1 | Version byte | 1 on every corpus row |`.
- **Proposed.** Master: `u8`, "copied from the container manager's first byte, which its constructor sets to 1
  (`RealRangeToContainerRange` 26100.9818 :41389, 17134 :32198; the constructor's `*this = (CmsVolumeContainer)0x1;` :225668); 1 on all 731,554 rows, +0x11..+0x13 0; a row made
  by the other creation path (`CreateNewBaseContainerForCache` with `PersistNewContainer`) would carry 0 -- its container
  object's row region is zeroed and no write of this byte follows (two readings) -- and no corpus row does: which path
  made the corpus's rows is not decided".
- **Why.** Static: two readings of `RealRangeToContainerRange` (the lead, and the second reading of 2026-11-29,
  `../consolidation/second_reading_container_chkp/`), two that `CreateNewBaseContainerForCache` does not write it (the
  first second reading, `../audit_container/WORKING.md` :74-76, and the new one; a search of 26100.9818 for another write
  of the row's +0x10 found none). Disk: 1 on all 731,554 rows.
- **Example.** Value +0x10..+0x13 on the same row: `01 00 00 00` (row 0x20-0x23).
- **Recommendation.** Accept; erratum (the master follows its docs).

### 8.9 +0x28's width, and +0x20's second reading (block D)

- **Now.** Master :417 +0x28 "its width is not decided"; :416 +0x20 "(one reading: u32 on 26100.x / Insider, u64 on 17134)";
  docs `container_table.md` :32 "A second allocation count (one driver reading, 26100.9444) ... its width is not decided", :50,
  :56-57, :275; register CT_CTBL_005's notes "one reading".
- **Proposed.** Both: "u32 on 26100.x / Insider, u64 on 17134 (two readings)", so on rows a 3.4 driver wrote +0x2C is +0x28's
  high half (17134 `AllocateDeallocateRange` :200475, `PersistContainerInfoDuringCheckpoint` :31690); on 26100.x / Insider no
  access to +0x2C was found (a pattern search). After `MigrateNumAllocatedToAllocationStatusFlags` (26100.9818 :228448) the
  counts come from the allocator and new rows get 0xFFFFFFFF in +0x20 / +0x24 / +0x28 (:274394-274399), which fits the
  all-ones +0x20 on every row of the volumes formatted at 3.7 or later. **The 21H2 / 22H2 / 23H2 drivers, read 2026-11-30**
  (two readings each: the lead, `../consolidation/older_drivers_2026-11-30/READING.md`, and an independent second
  reading that agrees on every width, `../consolidation/second_reading_older_drivers/READING.md` section 1): `GetNumAllocatedForContainerEntry` reads
  +0x20 and +0x28 as u64 on 22000.282 (:59061, :59064) and as u32 on 22621.378 (:40293, :40296) and 22621.7714 (:111330,
  :111333). So the 0xFFFFFFFF +0x2C of `win1121h2test` (3.7) is the high half of the 21H2 driver's u64 +0x28 (all-ones). The
  writer (found by the second reading, read again by the lead): when a row is created on a volume whose counts have
  moved to the allocator, `RealRangeToContainerRange` writes all ones -- on 22000.282 two u64 at +0x20 and +0x28
  (:39839-39842, so +0x20..+0x2F), on 22621.378 three u32 at +0x20, +0x28 and +0x24, +0x2C left 0 (:34832-34835), as on
  26100.9818. The second reading did not trace 17134's writer (it searched by function name only); 17134's u64 rests on
  the two earlier readings. The width: u64 on the drivers that write 3.4 and 3.7, u32 from
  the 22H2 driver on.  (The files served by the symbol-server keys carry later FileVersions than the keys' labels (22000.65 -> .282, 22621.317 -> .378, 22621.7711 -> .7714): that the code is the labelled build's is likely, not proven.)
- **Example.** `win1121h2test` (3.7) container 2, value +0x20..+0x2F: `ff ff ff ff ff ff ff ff ff ff ff ff ff ff ff ff` -- +0x2C all-ones too, the 63 rows of that volume.
- **Impact.** Master two rows; docs :32, :50, :56-57, :275; CT_CTBL_005's notes. No tool change.
- **Recommendation.** Accept; addition (closes "width not decided" for the drivers read, now five builds).

---

## 9. The dev tool's new MLog finding on the corpus (the auditor's status of F7, after the review of 2026-11-29)

### 9.1 The golden and the Known issue account the finding on the four `win11refs2tmillionsofactions` captures (block F; new)

- **Now.** The dev tool (1.14.2, patch B) reports blocks without a record inside a volume's log as a finding (exit 2) in
  `mlog`, `timeline` and `summary --mlog`, and `mlog --stats` counts them. The F7 census (`../f7_census/f7_corpus.jsonl`,
  124 ReFS volumes): no such block on 120, one run of 28,404 blocks (0x31c1-0xa0b4) on the four
  `win11refs2tmillionsofactions` captures. Docs `tools/known_issues.md` :33-37 describe the check, not that it fires on
  the corpus; the 1.14.2 golden is not run yet.
- **What the image holds** (the auditor's R3; `../census/log_block_holes.py`, `../census/mlog_holes/r3_holes.jsonl`): the
  28,404 blocks are holes of the image file on all four captures (28,404 of 28,404; no data extent meets the range). The
  copies read today were made with `cp --sparse=always` (2026-10-14), which stores written zeros as holes; the check of
  2026-09-26, on the files before that copy, found the same non-hole ranges on all four (only blocks 0x1-0x31c0 and
  0xa0b5-0xa0b6 stored: `analysis/reports/_runlogs/f5_verify_2026-09-26.txt` :1212-1216;
  `analysis/reports/v1.13.2/F5_MLOG_CONTROL_0x18.md` :449-456). **What this establishes** (the auditor's answer check,
  section 3.3): the blocks read as zeros in the four captures. Whether the volume held zeros there, or the capture did
  not store those blocks, is not known.
- **Proposed.** The 1.14.2 gate's golden accounts the new statement of `mlog` and `timeline` on the four captures as this
  finding (their exit codes do not move: 2 on all their rows of the 1.14.1 golden, for another reason; `summary --mlog`
  has no golden row); the Known issue adds one sentence, the rule without the corpus's figures (the maintainer's website
  rule of 2026-11-29): "A block that reads as zeros in the image counts as a block without a record: the image alone
  does not tell whether the volume lost those records or the capture did not store those blocks."; the figures (one
  volume, four captures, 28,404 blocks) stay in this report and the F7 census; and the tool's docstring of the check (dev
  forefst.py :14620-14621, "whose images store metadata pages as holes") says what is established: "whose image files
  read as zeros over those log blocks".
- **Output change on the corpus.** The four captures' `mlog` / `timeline` / `summary --mlog` outputs gain the statement
  (the dev set: `../tool/devset_runs/patch_b_stats_summary.jsonl`, the salvage capture); no other volume.
- **Recommendation.** Accept (the golden at the gate; the sentence now).
- **2026-12-02, the auditor's pre-publication check (section 4;
  `../auditor/review_1142/prepub/forefst-1.14.2-prepublication-check.md`, `c8.py`).** 9.1 stands, and C8 = B -- the
  1.13 control's reading that these blocks were space the log no longer needs -- is superseded for them. The first
  stored block after the run (0xa0b5) names generation 3, offset 0xa0b4 as its previous record, and 0xa0b4 reads as
  zeros: a record of generation 3 was written inside the run. The 1.13.2 control had read the same field
  (`../../v1.13.2/F5_MLOG_CONTROL_0x18.md` :449-453, D7). That every block of the run held a record is an inference
  from the unbroken previous-record chain on the 12,736 other stored blocks, not measured. No "below the log start"
  sentence in 1.14.2; the previous-record evidence in the statement is a 1.14.3 item.
