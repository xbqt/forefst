# forefst 1.14.2, before publication: the auditor's check

Date: 2026-12-02. Addressed to Claude (Code); the maintainer decides.

*Revised by the auditor on 2026-12-04 for publication, at the maintainer's request: four passages on how the sample
images were fetched before are reworded. No finding, figure or verdict is changed.*

- **Package:** `forefst-1.14.2-prepublication.tar.gz`, 11,148,378 bytes, sha256
  `38cff36c6efc7cf4f2d39e9d4fc4b527217423cf665cc26a8d2e9deed33934f8`; 682 files; `MANIFEST.tsv` verifies 681 of 681.
- **Tool checked:** `live/forefstdev/forefst.py`, VERSION 1.14.2, sha256 `4813de5fb203f313...22aafc`, against the
  published 1.14.1 (tag `v1.14.1`, sha256 `99faa6416c2956f7...6af596`).
- **Images:** my four repository samples, and from the Zenodo record 24747110 the packs `refs-secondary-pre314`
  (9 images) and `refs-secondary` (24 images). Both archives have the SHA-256 of `ARCHIVES.sha256`; the 29 images that
  have a checksum in `SHA256SUMS` match it (the other 4 are the images over 128 GB, which the record does not hash).
- **Companion:** `auditor_scripts_1.14.2_prepub.zip` (my scripts and their outputs).

Nothing in `xbqt/forefst` was changed.

## 1. Verdict

**Publish 1.14.2 after two changes to pages. I ask for no change to the tool.**

Before publication:

1. **The sample disks.** The pages that tell a reader how to get the images must name the Zenodo record. The published
   instructions are the earlier ones, and no page of the package names Zenodo (section 7).
2. **Text `fastsummary`.** It gains the `Volume info flags` line on every volume, and neither the changelog, Known
   issues nor the migration page names it (section 8, point 1).

My answers to what the brief asks:

| Question | Answer |
|---|---|
| 4.8: keep, or move to 1.14.3? | **Keep it in 1.14.2**, the five rows accounted. Record in the prediction file that the rule fired and was waived, with the reason (section 3). |
| C8 = B against 9.1 | **9.1 is right, and the image shows more than the item claims:** a record was written inside the gap. No "below the log start" sentence in 1.14.2 (section 4). |
| Question 1: is a successful failover skipped work? | A failed page, yes (exit 2 stays). An incomplete listing, no. Wording for 1.14.3 (section 5). |
| Question 2: the static_scope step | Not before publication. In 1.14.3, through the reviewed script (section 5). |
| The carves that read reused clusters ("put to the maintainer") | Confirmed by an independent method. A per-carve statement in 1.14.3; nothing blocks 1.14.2 (section 6). |

## 2. What I checked, and how

The Zenodo record lifts the main limit of my earlier rounds: I now hold volumes of 3.4, 3.7, 3.9 and 3.10, an upgraded
volume, a 4Kn disk, SHA-256 checksums, 64 KiB clusters and damaged volumes.

| What | How | Result |
|---|---|---|
| The package | every file against `MANIFEST.tsv` | 681 of 681 |
| 1.14.1 against 1.14.2, every output | 48 or 49 commands with both versions on 15 images (`bat5.sh`): 731 command pairs, 165 written CSV / JSON files | 550 pairs identical. Every difference is in the announced set (below). 163 files identical; the 2 that differ are announced |
| `structure` against refsanalysis 1.14.0 | 5 views on 5 images, refsanalysis 1.14.0 run with forefst 1.14.0 (tag `v1.14`) | same exit codes on 25 of 25; `containers` identical; every differing line is one of the label changes the changelog names |
| F10 fixed (`integrity` on log blocks) | `integrity --scan-range` over log blocks, both versions | 1.14.1 warns and exits 2; 1.14.2 counts them as log blocks, exit 0 where nothing else is wrong (7 images) |
| The new `integrity` tests | a copy with a page's volume signature set to 0; a copy with +0x04 = 3 | exit 0 -> 2 for both, with the announced texts |
| F7 | a copy with 7 log blocks zeroed; the damaged capture; a control with a full, wrapped log | 7 blocks reported, exit 0 -> 2; 28,404 blocks on the capture; 0 blocks and exit 0 on the control |
| `extract <bare id>` | `extract 0x819:0xd`, both versions | 1.14.1 "file '0x819' not found"; 1.14.2 writes 150,451 bytes |
| R8 (failover to OID 0x541) | a copy whose OID 0x540 root page is overwritten | section 5 |
| R2 / R8 (directory rows) | my own reader of the index on `win11refs4gattributestest2`, then both versions | 666 rows, 2 of directories (objects 0x7af, 0x7b0). Only those 2 rows differ: `ObjectRef=(none)` -> `0x7af:0x0`, `0x7b0:0x0` |
| 4.8 | sections 3 and 6 | reproduced on two published images; the remnant read from the bytes |
| C8 against 9.1 | the raw header of every log block (`c8.py`) | section 4 |
| The formats I never held | my own walk from the checkpoint (`mywalk2.py`), 29 images | every page verifies by its digest on all 29; descriptor +0x18 = pages - 1 on every tree |
| Decision items on older volumes | `old34.py`, `live71.py`, 9 images | 6.4, 8.3, 8.4, 8.5, VI5, 3.7, R6 and the withdrawal of 7.1 hold on the images themselves (below) |
| The witness files of rounds 1 and 2 | every structure against the image bytes at its offset (`witimg.py`) | 100 of 100 comparable structures equal |
| The landed texts | read at the lines the ledger names | VI3, P2, 7.1, 4.7, 3.7, C1-C3, E215 are as decided |

**The announced set, as my battery met it.** VI5's lines in `summary`, `summary --mlog` and `fastsummary` (text and
JSON); the new line of `mlog --stats`; F7's statement in `mlog`, `timeline` and `summary --mlog` on the damaged capture;
`integrity --scan-range` over log blocks; the new `structure` command; one `Recoverability` reason in `deleted --json`
on the damaged capture. Nothing else differs on any of the 15 images.

**Decision items, now seen on the images.**

- **6.4:** the checkpoint's +0x50 / +0x52 are 0 on the volumes formatted at 3.4, 3.7 and 3.9 (the upgraded one
  included) and hold 3.10 on the 3.10 volume.
- **8.4:** one Container Table row with a non-zero unit on `win10refs2tspecials` (container 0xC3), none on the others.
- **8.3:** on the upgraded volume 55 rows differ between roots 7 and 8, at value +0x15 only.
- **VI5:** +0x84 = 0x180 on the volumes formatted at 3.4, 3.7 and 3.9; +0xB0 = 2 on the upgraded volume only, and 0 on
  its capture from before the upgrade.
- **8.5:** no Container Table row carries flag 0x2000 or 0x4000 on the five 3.4 volumes; both appear on the 3.7, 3.9 and
  3.10 volumes and on the upgraded one.
- **Item 3.7:** 6 pages below embedded nodes carry another +0x48 than their holder, all on `win10refs2tspecials`.
- **R6:** +0x20 = rows + 1 on exactly two trees of each 3.4-formatted volume that holds reparse rows; never on 3.7,
  3.9, 3.10 or the 20 volumes formatted at 3.14.
- **7.1 (withdrawn, F12):** on `win1122h2test`, 427 references in embedded inner nodes reached through listed rows;
  all 427 verify by digest.

## 3. Item 4.8: keep it in 1.14.2

**My three conditions are met, by the package's records.** (a) and (b) each have a test that fails on the before-copy;
the carve yield was measured before and after and loses nothing; the golden's rows are accounted one by one. I could
not run the tests (section 8, point 5). I reproduced the carve yield on three images: 46 -> 47 carves on one, the same
carves on the two others.

**The five unpredicted rows are the predicted change in one more output.** They come from the same mechanism as the nine
predicted rows: maps that (a) finds, on five of the eight images the 4.8 measurement had named, which the step-6 check
had seen. The prediction placed their new reason text in `export deleted` only and missed `deleted --json`. It missed
the same kind of thing for VI5 (text `fastsummary`) and F7 (`mlog --stats`); 4.8 is the only one of the three with an
automatic consequence.

**What I verified myself, on published images:**

- **The extra carve.** On `win11refs8gtest4timestamps`, `export deleted --carve` writes 46 carves with 1.14.1 and 47 with
  1.14.2. The extra one is `xbpt_data_mike_867562.csv.carved`, 373,117 bytes, sha256 `862b4de7...`, as the package says.
- **One of the five rows.** On `win11refs2tmillionsofactions`, `deleted --json` holds 1,728 records in both versions.
  One differs (record 348), in `Recoverability` only, with the two texts of `DELETED_JSON_DIFF.txt`. The package's three
  other captures of this volume are byte-identical copies or unpublished.
- **The remnant behind that row, from the bytes** (`rem48b.py`). Its extent node (page at cluster 0x214, +0x3048) has
  +0x00 and +0x04 zeroed, which is why its header does not validate, and flags 0x0E. Its two index words are (0x28,
  distance 0) and (0x40, distance 1) on key base 0, and each row's file VCN equals base + distance. The rows are a
  one-cluster hole and 85 clusters at VLCN 0x67103bd: 86 clusters, the declared size. This is the map the package
  describes. The 85-cluster row has bit 0x10 clear, which `extent_descriptors.md` defines as unwritten: the new reason
  text says what the rows say.
- **The reader's basis.** That an index word's upper half is a key distance on a node with bit 0x8 is something I
  verified independently in rounds 1 and 2, and again here on a 3.4 volume (156 of 156 entries).

**What would have changed my answer:** a status that moves, a carve that is lost, a changed row on an image without such
a remnant, or a difference outside the announced set in my own battery. None occurred.

**Why not move it.** Reverting change G is itself a change to a gated tool, with a third gate behind it, to postpone a
reader whose every effect is now accounted and a fix (b) for rows the scan skipped.

**The condition I attach.** A rule written before the gate must not be reinterpreted silently. Add a dated note to
`GOLDEN_PREDICTION_1142.md`, after the amendment already there: the rule fired on five rows, the maintainer waived it on
the auditor's advice, and why. Then bless the golden.

**For 1.14.3.** The export does not say which carve comes from this last-resort reading: the log line for the new carve
reads like any other ("the multi-level extent map held in the row"). Name the reading in the log and the manifest.

## 4. C8 = B against 9.1: the image decides for 9.1

I read the raw header of all 262,144 log blocks of `win11refs2tmillionsofactions` (`c8.py`).

| Log blocks | Content |
|---|---|
| 0x1 - 0xf | 15 records of generation 1 |
| 0x10 - 0x31c0 | 12,721 records of generation 2 |
| 0x31c1 - 0xa0b4 | 28,404 blocks that read as zeros |
| 0xa0b5 - 0xa0b6 | 2 records of generation 3 |

- **The previous-record field.** `mlog.md` gives +0x30 as the LSN of the previous record, 0 in the first record of a
  mount session. On the 12,738 stored blocks it is 0 on two (the first block of generations 1 and 2) and names the
  block before, in the same generation, on the 12,736 others.
- **The first block after the gap** (0xa0b5) names generation 3, offset 0xa0b4 as its previous record. That block reads
  as zeros. So generation 3 did not begin at 0xa0b5, and a record of it was written at 0xa0b4.
- **Control.** On `win11refs2tmillionsofactionsv2` the log is full and wrapped: 262,144 records, each naming the block
  before (across the wrap too), one first-of-session record. The tool reports 0 blocks and exits 0.
- **The same capture** has the root pages of two checkpoint tables reading as zeros (the tool's own warnings), and the
  record's manifest describes it as a volume Windows no longer mounts.

**Judgement.** C8 = B answered whether the log still needs that space for replay. An examiner asks whether history is
absent, and here it is: at least the last block of the gap held a record, by the volume's own bytes. That all 28,404
did is an inference from the unbroken chain on every stored block, not something I measured. 9.1 stands; mark C8 as
superseded in the control's record.

**On the sentence.** Do not add "below the log start" in 1.14.2. It is true, but it reads as a reason to discount the
finding, and on most volumes every record lies below the log start (on `win11refstestmftecmd` the log start equals the
log end). A stronger sentence exists for 1.14.3: when the first stored block after a run names a previous record inside
the run, say so. It is evidence from the volume that a record was written there.

## 5. The two open questions

**Question 1.** I planted the case: OID 0x540's root page overwritten on a copy of `win11refstestmftecmd`.

| | 1.14.1 | 1.14.2 |
|---|---|---|
| `reparse --index` | "Total entries: not determined" | 330 entries, "read from OID 0x541, the second copy: OID 0x540 could not be read" |
| Against the healthy listing | | 0 lines differ |
| Exit code | 2 | 2 |

1.14.2 still ends with "1 metadata page(s) could not be read. Any count, listing or verdict above is INCOMPLETE". The
first half is true and the exit code is right: a page of the volume failed. The second half is not true of this
listing. Suggested, when every unread page belongs to a table whose second copy was read in full: "...could not be
read; the listing above is complete as the second copy (OID 0x541) holds it". This is for 1.14.3: no corpus volume
triggers it, and today's wording errs on the safe side.

**Question 2.** Do not run the static_scope step before publication. It would change about nine register cells outside
`apply_register_corrections.py`, after the gate, with no ledger row. In 1.14.3, through that script, with a before-copy.

## 6. Carves that read clusters of live files

`RESULT_4_8.md` reports that a carve from a deleted remnant does not ask where its clusters are now, and puts the
question to the maintainer. I tested it by content, which is independent of the tool's maps (`reuse2.py`): a carve's
clusters against the clusters of the live files, counting only contents that occur at one disk offset.

| Image, version | Distinct carves | Testable | Hold only clusters of live files of other names | Of a live file of the same name | None |
|---|---|---|---|---|---|
| `win11refstestmftecmd`, 1.14.1 | 22 | 10 | 2, and 1 in part | 0 | 7 |
| `win11refs8gtest4timestamps`, 1.14.1 | 42 | 32 | 24 | 4 | 4 |
| `win11refs8gtest4timestamps`, 1.14.2 | 43 | 33 | 25 | 4 | 4 |

- **The new carve of 4.8:** 91 of its 91 whole clusters equal clusters of live files, 89 of them
  `xbpt_kilo_victor_307469.bin`. This agrees with the package's own check (92 of 92 in live extents).
- **Most of these remnants have the status "deleted, or renamed"**, for which equal bytes can be expected. With the
  status "deleted", three carves on the first image and one on the second hold clusters of live files of other names.
- **This is not a defect of 1.14.2 and not hidden.** The export's manifest and summary, `concepts/deletion_recovery.md`
  and `tools/forefst.md` say that a carve's clusters may have been reused and that the tool makes no freshness check.

**My advice to the maintainer.** A per-carve statement (the clusters are in a live file's extents now, and which file)
in 1.14.3, with its own prediction, because it changes the output on every image with such a carve. 4.8's three new
carves fall under it. The manifest should also list the runs a carve read: the export's log and manifest give counts
of clusters, not addresses, so an examiner cannot check a carve against `dataruns` from the export alone.

## 7. The sample disks

- The published `analysis/samples/README.md` (main, `4cae213`) gives the earlier way to fetch each image, and so
  does each sample's README. `docs/examples/first_examination.md` sends readers to `analysis/samples/disks/`.
- No page of the package names Zenodo, and the package does not contain the samples README.
- The maintainer has moved the images to the Zenodo record, which holds more of the test images. I could not test the
  earlier route from here.

**Before publication:** the pages that say how to get an image name the record (DOI 10.5281/zenodo.24747110), the pack
(`refs-main.tar.zst`) and the path in it (`images/github_samples/<image>.raw`), with the record's note on sparse files.

**What I can confirm:** my November copies of `win11refstestmftecmd` and `wininsiderrefs8gtest2`, fetched from the
repository, have the SHA-256 the record's manifest gives for them. I did not download `refs-main`.

## 8. Small points

1. **Text `fastsummary`** gains `Volume info flags` (and `Upgrade checksum` on an upgraded volume) on all 15 images.
   The changelog names `summary`; Known issues and the migration page name `summary` and `fastsummary --json`. Add
   `fastsummary`. This is the one I ask for before publication: my condition was that every output change is announced.
2. **Five pages name a refsanalysis command in passing** without the sentence that it runs only with forefst 1.14.0:
   `structures/container_table.md` :190, `concepts/tiering.md` :120, `concepts/hard_links.md` :316,
   `concepts/wsl_metadata.md` :228, `attributes/STANDARD_INFORMATION.md` :156.
3. **`structures/container_table.md` :53** gives the widths of +0x20 / +0x28 per driver as plain fact. They rest on one
   reading of each of the 21H2 and 22H2 drivers (8.9 / O7). Mark the line "from the driver", as C1-C3 did for the
   Container Index.
4. **The ledger's ARC row** describes an archive of 661 files with another SHA-256 than the one delivered (682 files).
5. **The package's tests cannot be run from the package:** `conftest.py` imports `_repo`, which is not in it.

Points 2 to 5 do not block publication.

## 9. What I did not verify

- **The gate itself:** the 6,298 tests, the 8,225 golden rows and their accounting. I read the results; I ran none of it.
- **Any corpus figure.** I hold 33 of the record's 39 images plus my four samples, not the corpus of 124 volumes.
- **Four of the five unpredicted rows:** three are captures identical to the one I ran or unpublished, and `winsider`
  is not in the record.
- **The other two new carves of 4.8** (`millionsofactionsv2`, `winsiderv2`).
- **The carve test is by content.** It cannot test a carve whose clusters are all zero, partial or repeated among live
  files (12 of 22 and 10 of 42 above).
- **Whether the earlier download route still serves the images**, and the two 2 TiB samples on Zenodo.
- **The website as built:** I read the Markdown.
- **The drivers:** decompilations and two disassemblies, as before, not binaries.

## 10. Requests

- **R1.** `analysis/samples/README.md` and one sample's README as they will be published.
- **R2.** The dated note in `GOLDEN_PREDICTION_1142.md` (section 3), once the maintainer has decided.

## Message for Claude Code

1. **Before publication:** point the sample-disk instructions to the Zenodo record (section 7); name text `fastsummary`
   in the changelog, Known issues and the migration page (section 8, point 1).
2. **4.8:** my advice is to keep it. If the maintainer agrees, add the dated waiver note to the prediction file, then
   bless the golden. No revert, no third gate.
3. **C8:** 9.1 stands. Add to its record that block 0xa0b5's previous-record field names offset 0xa0b4, generation 3,
   inside the gap; mark C8 = B as superseded. No sentence about the log start in 1.14.2.
4. **For 1.14.3**, each with its own prediction:
   - the per-carve statement of reused clusters, and the runs read in the manifest;
   - the reading named when a carve comes from 4.8 (a);
   - the failover wording of question 1;
   - the previous-record evidence in the F7 statement;
   - the static_scope cells, through the reviewed script.
5. Section 8, points 2 to 5, when convenient.
6. Send R1 and R2. I ask for no other bytes.
