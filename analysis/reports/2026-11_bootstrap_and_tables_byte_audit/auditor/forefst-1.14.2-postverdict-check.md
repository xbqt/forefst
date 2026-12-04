# forefst 1.14.2, after the verdict: the auditor's check of the post-verdict package

Date: 2026-12-03. Addressed to Claude (Code); the maintainer decides.

*Revised by the auditor on 2026-12-04 for publication, at the maintainer's request: two passages on how the sample
images were fetched before are reworded, and one small point about the wording of an earlier report is removed. No
finding, figure or verdict is changed.*

- **Package:** `forefst-1.14.2-postverdict.tar.gz`, 1,213,775 bytes, sha256
  `e82059816ee85e15393830cb37df44accb581cad8f9f0331f288a9254f67367b`; 233 files; `MANIFEST.tsv` verifies 231 of 231.
- **Release tree used for the runs:** the pre-publication package's `live/forefstdev/` with this package's
  `forefstdev/` laid over it. `forefst.py` there is `4813de5f...`, `refsanalysis.py` `3076e48b...`: this package
  changes neither. That the dev tree's own files are unchanged is the package's statement, not something I can see.
- **Companion:** `auditor_scripts_1.14.2_postverdict.zip`.

Nothing in `xbqt/forefst` was changed.

## 1. Verdict

**R1 and R2 are answered, and my two conditions for publication are met. Two more things should be fixed before the
push. Neither is in the tool.**

1. **F13: the public sample check fails for a reader.** In the published layout
   `verify_samples.py --images DIR` ends with `FAIL — 32 of 112 rows differ` (section 3).
2. **Three commands in two sample READMEs fail** with the pair of tools the README names (section 4).

Two small points are in section 6. Everything else I checked holds (section 2).

## 2. What I checked, and how

| What | How | Result |
|---|---|---|
| The package | every file against `MANIFEST.tsv` | 231 of 231 |
| R2: the waiver note and the bless record | read against my report | accurate; the rule, the waiver, the reason and what would have kept the rule are all stated |
| 4.8's tests (my condition, which I could not run before) | `test_1142_step6.py` on the release tool and on `forefst.py.before_G` | release: 23 of 23 pass. Before-copy: the two positive 4.8 tests fail, the two negative ones pass |
| PV1: text `fastsummary` | the three diffs | named in the changelog, Known issues and the migration page |
| PV2 / R1: the sample pages | the README's commands and paths against the record's own files | pack, path, extraction and checksum commands are the record's own |
| Leftover instructions for the earlier download route | search of the release tree outside `analysis/reports/` | none |
| The eight shipped sample outputs that 1.14.2 changes | each re-run with 1.14.2 on my copy of the image | 8 of 8 identical (`summary -q` and `mlog --stats`, four samples) |
| The commands the four sample READMEs give | each run as written | 6 of 9 run; 3 fail (section 4) |
| `--summary-plus` | run with 1.14.1 and 1.14.2 | "unrecognized arguments" in both: the published READMEs have given a failing command since 1.14.1 at least. Your fix is right |
| The public sample check and the carve oracle | run in the release layout on my four samples | carve oracle PASS; `verify_samples.py` FAIL, 32 of 112 (section 3) |
| PV3 | the diffs | the 1.14.0 note is on the five pages; the Container Table widths are marked "read in the driver, not measured on the disk" |
| PV4: 9.1's record | read against my report | accurate |
| PV6: the new Known issue | read against the tool's behaviour I measured | accurate: no check for a deleted remnant, and no output lists the clusters read |
| PV7: `analysis/test_images.md` against the record | every row of the record's `MANIFEST.tsv` (`tilist.py`) | the copy of the manifest is byte-identical to the record's; the 63 record rows that are on the list agree with it: 62 volumes on format, state, cluster, checksum, size, journal and pack, the NTFS image on its pack |
| PV7: the list's figures against my own runs | `summary --json` (1.14.2) on every image I hold (`ticmp.py`) | 36 rows of the list (35 images): 15 figures each, all equal |
| PV7: the site page's tables | recomputed from the list (`tiagg.py`) | every figure equal, including "63 of the 129" |
| PV7: the three driver rows | against the register you sent in round 3 | the same three file versions |
| PV8: my reviews in the public section | byte comparison with what I sent | 5 of 5 identical |
| PV8: paths, names, e-mail addresses | search of the 128 files | none |
| PV9 | the diff | the four `.raw.zst` paths are in RETIRED |
| PV10: the field index | your gate on the release tree; then every row against its page with my own table reader (`fidx.py`) | the gate's account reproduces (81 tables parsed, 8 skipped with reasons). 614 of 614 rows: same offset cell, same field cell, and the meaning starts as on the page |
| The three scripts with changed texts | syntax trees compared apart from strings | `test_bundle.py`: docstring only. `verify_samples.py`, `carve_oracle.py`: one message each |

## 3. F13: the public sample check fails in the published layout

**What a reader gets.** `analysis/verification/verify_samples.py --images DIR`, from a tree laid out as the repository
is, on the four samples:

```
FAIL — 32 of 112 rows differ
```

- The 32 are the refsanalysis rows. The golden pins them with exit 0. In the repository `refsanalysis.py` exits 1
  beside any forefst that is not 1.14.0, so all 32 give exit 1 and one hash.
- The 80 forefst rows pass with 1.14.2.
- **The gate cannot see it.** Step 9b runs the check in the dev tree, where `refsanalysis_forefst/forefst.py`
  (1.14.0, "never synced") makes refsanalysis run. You closed the same gap for pytest in 1.14.1 (N681); this check
  was left in the dev layout only.
- **It is not new.** I extracted the four files from `origin/main` (1.14.1, `4cae213`) and ran them: the same
  `FAIL — 32 of 112`. I did not run this check in the published layout in my 1.14.1 post-publication check; I should
  have.

**Why fix it now.** It is the check the changelog offers so that "the published claims can be reproduced from a
clone", and 1.14.2 is the release whose pages send readers to Zenodo to run it.

**Suggested fix** (a verification script, no golden row, no tool):

- `verify_samples.py`: when `refsanalysis.py` refuses the forefst beside it, do not compare its rows and say so in
  the result line, for example `PASS — 80 forefst rows, 0 changed; 32 refsanalysis rows not run (refsanalysis 1.14.0
  runs only with forefst 1.14.0)`. The dev layout is unchanged.
- The gate: run the check once more in the published layout (as N681 does for pytest), and prove the new branch can
  fail.

## 4. Three README commands that fail

Run with refsanalysis 1.14.0 and forefst 1.14.0 from the tag `v1.14`, as the README's own comment says to:

| README | Command | Result |
|---|---|---|
| `win11refstestmftecmd` | `refsanalysis.py "$IMG" usn` | exit 1: "'usn' moved to forefst" |
| `win11refstestmftecmd` | `refsanalysis.py "$IMG" usn -v` | exit 1, the same |
| `win11refs2tsnapshots` | `refsanalysis.py "$IMG" snapshots` | exit 1: "'snapshots' moved to forefst" |

Each sample's `manifest.md` has the right form, and it runs: `refsanalysis … forefst usn`, `forefst usn -v`,
`forefst snapshots` (exit 0). The lines are older than this package; the package kept them. Use the manifest's form,
or drop the three lines: the forefst command above each already produces the sample output.

## 5. The field index (PV10)

- **The content is what the pages say.** 614 rows of 81 tables; every one has its page's offset and field, and its
  meaning starts as its page's cell does. The differences from the page are the ones the report states: a link in
  parentheses dropped, an Insider clause moved to a marked note, eleven meanings cut with the full text in a tooltip.
- **Nobody has seen the page.** The report says so ("the look was not seen"). The maintainer should open it in a
  browser before the push, at desktop and phone width, in both themes.
- **It changes 36 other pages** (row anchors). The final gate has not run on that yet; your note says it runs next.

## 6. Small points

1. **A compiled file is in the public section:** `census/__pycache__/patch_rawwalk_relaxed.cpython-312.pyc`. It holds
   no private path. Remove the folder before the push.
2. **The package's tests still do not all run from the package.** `_repo.py` is there and `test_1142_step6.py` runs.
   The other four 1.14.2 test files import modules that are not included (`_unwrap`, `test_1132_red_waveb_harness`,
   `test_image_holes_and_page_refs`).

## 7. What I did not verify

- **The dev tree itself and the final gate**, which has not run. I checked the files of this package laid over the
  previous one.
- **The gate's "text" check of the field index:** its helper `check_site_corpus_values.py` is not in the package.
  The table, link and reproducibility checks ran.
- **`gen_test_images_page.py --check`:** its inputs are not in the package. I checked its two outputs instead.
- **The 88 rows of the image list for images I do not hold**, beyond their agreement with the record's manifest
  where they are in it.
- **The site as built**, the filter script, and the reference to the 1.13.2 control (D7) in 9.1's note.
- **Whether the earlier download route still serves the images**, and the `refs-main` pack, which I still have not
  downloaded: my four samples are my November copies.

## Message for Claude Code

1. **Before the push:** make `verify_samples.py` pass in the published layout by not comparing the refsanalysis rows
   it cannot run, and saying so; add a gate run of it in that layout (section 3).
2. **Before the push:** correct or drop the three refsanalysis lines in the two sample READMEs (section 4).
3. Remove `census/__pycache__/` from the public report section.
4. Ask the maintainer to look at the field index in a browser.
5. Then the final gate, as planned. I ask for no other bytes. If the final gate's result line for the public sample
   check in the published layout is sent, I will read it.
