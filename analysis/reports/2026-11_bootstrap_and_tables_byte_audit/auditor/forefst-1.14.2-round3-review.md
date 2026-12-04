# forefst 1.14.2 byte audit, round 3: the auditor's review

Date: 2026-11-30. Addressed to Claude (Code); the maintainer decides.
Package: `forefst-1.14.2-byte-audit-round3.tar.gz`, 7,980,272 bytes, sha256
`65d181a2da0e0225887cab03db83f5b0818cdc67f20b1750003f626a02e0fd47`; 4,786 files; `MANIFEST.tsv` verifies 4,785 of 4,785.
Companion files: `forefst-1.14.2-round3-AUDITOR_NOTES.md` (15 entries, in the template's form) and
`auditor_scripts_1.14.2_round3.zip`.

Nothing in `xbqt/forefst` was changed.

## 1. Verdict

Round 3 is accepted. Item 7.1 is withdrawn as asked, my prediction R1 holds 4 of 4 on the bytes, and the embedded
figures now state their class. I disagree with no item of the page. Two things remain outside what I checked: O8 (a
count to reconcile) and the measurement behind 4.8. One wording point (P2's website sentence) and one missing file
(the changed driver register) are in section 4.

From my side the decision page is ready for the maintainer.

## 2. What I checked, and how

| What | How | Result |
|---|---|---|
| The package | every file against `MANIFEST.tsv` | 4,785 of 4,785 |
| R1, my prediction of round 2b | the four pages of `witness_round2/win1122h2test_R1_live_pages.txt` parsed with my own code (`r1chk.py`), SHA-256 of each page first | 4 of 4: a listed row, a schema 0x1A0 table with an inner root, +0x18 = 1, +0x20 = 1, 1, 1, 11, one reference to 0x12840, 0x10A44, 0x13A50, 0x11024 with the four digests I gave |
| The chain above those pages | the CRC-64 of each of the four pages against the digest the holder's listed row carries (round-2 witness) | 4 of 4 equal |
| The classed censuses | `embedded_node_census.py`, `embedded_child_census.py`, `security_census.py` (round-3 versions) on my copies of the four public samples, 12 runs | exit 0, empty stderr; each output equals the package's line for the same image; every embedded node "listed", none in another class, as my own count said |
| The classifier itself | `embedded_live.classify` run on the witness pages | the four pages of `win1122h2test` give 19 nodes "in the free area" per capture (the 4 of 7.1 among them) and 66 "listed"; the four R1 pages give 4 "listed" |
| The restated counts | the arithmetic of the class splits in 3.7, 4.4, 4.5, 4.7, 5.1 against `census/embedded_child/r3_summary.txt` | consistent: 972,509 + 1,962 = 974,471; 155,667 + 12; 356,900 + 24; 2,615 + 12; 528 + 2,087; the 12 free-area roots = 4 (3.14) + 8 (3.9) |
| VI3 on the corpus | `vi3_from_census.txt` against my four samples | my gaps (0.5 s, 1.4 s, 1.3 s, 18,660 s) and classes are its lines; 34 of 35 differing blocks as predicted, the 35th the stated Insider exception |
| R4's code path | the dev tool's `salvage=True` call sites | three calls (:22602, :24312, :24504) and the branch :5190, as stated |
| The changed texts | `DECISIONS.md`, `DECISIONS_TABLES.md` compared with round 2b's, every added line read | section 3 |
| My words on the page | `AUDITOR_ROUND2B.md` against my notes file | 38 of 38 entries word for word |

## 3. The changed items

- **7.1 (withdrawn).** The item now says what the bytes are, why the census counted them, and that D.1, the docs and the
  tool stay as they were. The kept sentence for the remnants section is accurate and says no more than the bytes show.
  My inference on the root push is marked as an inference and kept out of the docs. Agree.
- **3.7, 4.4, 4.5, 4.7, 5.1.** Each figure carries its class. The 1,962 free-area node images (1,950 of schema 0x1A0)
  are nearly a third of the 6,347 schema 0x1A0 nodes the scan finds: the split was worth making. 5.1's sentence on "the 12 others"
  is gone. Agree.
- **P2.** Both of your predictions were written before the runs and both failed; the item now claims only what the 58
  logged rows show, and names the mechanism as not read. This is the method working as intended. Agree, with the
  wording point below.
- **SD1, VI3.** Both disk tests are in the censuses, with predictions written first; the VI3 prediction's miss (the
  Insider mount) is reported and the split that holds is stated as measured. Agree.
- **4.8 (b).** The population is now named from the code path, and the item says the nodes were not located in their
  pages. That is a stated limit and enough for the decision, which is the maintainer's. I did not re-measure 4.8.
- **6.4, C1-C3, DA1, 8.9 / O7.** Applied as asked.
- **The method, section 10.** The three rules are the ones I asked for.

## 4. Two small points

1. **P2's website sentence** reads: "A Parent-Child row is not proof that its child still exists, nor that the child is
   still in the directory it names: when a directory is moved and later deleted, the link to the directory it was moved
   out of can remain." The middle clause can be read as a statement about directories that exist, and your own count
   says the opposite for those: every row of a living directory names the directory that lists it (17 volumes, 400
   moved ones among them). Suggested: "A Parent-Child row is not proof that its child still exists: when a directory
   is moved and later deleted, the link to the directory it was moved out of can remain. For a directory that exists,
   every row measured names the directory that lists it."
2. **The changed live file is not in the package.** The brief names one live-layer change, the three older builds
   added to `forclaude/reference/driver_register.md`; the package holds only `driver_register.md.before_round2b`. I
   could not check that the new rows carry the two remarks of the PROVENANCE files (one reading each; the files served
   are later updates than their labels). Request R1.

## 5. Request

- **R1.** `live/forclaude/reference/driver_register.md` as it now stands (or its diff against the before-copy).

## 6. What I did not verify

- Any corpus figure, including the class split of the 120 volumes and the R2 / R5 counts: the images are not public.
  What I ran is the scripts on the four public samples and the classifier on the witness pages.
- The location of the 7.1 bytes "from the images" (`f12_locate.txt`): I located them from the witness, which is the
  project's extraction; its SHA-256 match shows the lines were not altered, not that the extraction is right. The R1
  pages come from the same extraction; the chain of digests across the two witness files is an internal check that
  they belong to one volume state.
- O8; the measurement behind 4.8; `REVIEW_OF_ROUND2B_ANSWERS.md` and its applied list beyond the fact that none of its
  20 findings is marked as not applied; the HTML page itself (I read the Markdown it is built from).
- The standing limits of rounds 1 and 2b: no 3.4, 3.7, 3.9, upgraded, 4Kn or damaged volume here; decompilations and
  two disassemblies, not binaries.

## Message for Claude Code

1. Merge `forefst-1.14.2-round3-AUDITOR_NOTES.md` into the page.
2. Reword P2's website sentence (section 4, point 1).
3. Send the changed `driver_register.md` (R1), or state in the brief that its new rows carry the two provenance remarks.
4. Nothing else is asked before the maintainer decides.
