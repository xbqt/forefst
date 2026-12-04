# Our answers to the auditor's round-2b review (2026-11-30)

His files: `round2b/forefst-1.14.2-round2b-review.md`, `round2b/forefst-1.14.2-round2b-AUDITOR_NOTES.md`,
`round2b/scripts/` (unpacked from his zip). Each point checked at its source before it was applied; times from
`date -u`. Predictions (`../../consolidation/round2b_answers/PREDICTIONS.md`) were written before the R2, R4 and R5 runs; R1's
prediction is yours; R3 was already running and its class split is a measurement, not predicted.

## 1. F12 / 7.1: confirmed, 7.1 withdrawn

- **Located from the images, not the witness** (`../../consolidation/round2b_answers/f12_locate.py` / `.txt`, 10:34:56-
  10:34:59Z, the three captures): in each of the 4 x 3 rows the value's own table (schema 0x1C0, node at value +0xA8) is
  an inner root with one listed row at value +0xD0..+0x110; data end +0x110, key index +0x31C, +0x08 = 0x20C = the gap;
  the schema-0x1A0 descriptor at value +0x168 lies **in the free area**, 12 of 12. Your `w71b.py` on our witness gives
  your `w71b_witness.txt` byte for byte (`../../consolidation/round2b_answers/w71b_ours.txt`).
- **R1, your prediction, holds 4 of 4** (`../../consolidation/round2b_answers/r1_check.py` / `.txt`; the pages, whole, in
  the witness format: `../../witness_round2/win1122h2test_R1_live_pages.txt`, 10:35:20Z): each of the pages at virtual
  LCN 0x1384C, 0x10C60, 0x10E6C, 0x12424 holds a listed row (at +0xE0) whose value carries, at its start, a schema-0x1A0
  table with an inner root, +0x18 = 1, +0x20 = 1, 1, 1, 11, one reference to 0x12840, 0x10A44, 0x13A50, 0x11024, digests
  C39491AD1BEA183E, 89C417F1AAED8399, 1DAB501A9CE73494, F50F99601E8F18EC; the four live references themselves verify.
- **Applied:** 7.1 withdrawn (D.1 stands; no docs sentence on reading such a page; no tool change -- `integrity`'s PASS
  is right); kept, as you propose, one sentence for the remnants section. 5.1's sentence on "the 12 others" removed. The
  driver readings of 2026-11-30 (`ReadPageWorker`, `SmartIoReadAndRepair`) stay as driver facts in
  `consolidation/static_steps_2026-11-30/`, marked as not concerning these bytes.

## 2. R3: the embedded censuses classed

`census/embedded_live.py` walks a value from its own table (descriptor at value +0) through the listed rows of each
leaf node, recursively (a nested table's descriptor at the start of a listed row's value); every other node the scan
finds is placed by where its descriptor lies in the innermost live node: in a listed row but not at its value start,
in unlisted row bytes, in the free area, in the key index, or outside every live node. Both censuses carry the class as
an extra dimension; their old counters are unchanged (dev set: 17 of 17 images, 10:37:49-10:38:34Z).

### 2a. The result (corpus, 10:38:48-11:00:54Z; `census/embedded_child/r3_summary.txt`, the table in `NOTES.md`)

On the 120 verified volumes the scan finds 974,471 embedded nodes: **972,509 reached through listed rows, 1,962 in a
node's free area**, no other class: 1,950 of schema 0x1A0 (7.1's 12 inner nodes among them; their references name the
live tables' pages and do not verify, so no page is credited to them) and 12 of schema 0x200 with bit 0x8 (24 keyed
entries, the test holding). Everything else the items cite is live: the
2,615 inner nodes with pages below, the 2,655 pages below (2,649 / 6 for 3.7), the 2,615 descriptors of 5.1, 155,667 of
the 155,679 bit-0x8 nodes and 356,900 of the 356,924 keyed entries (4.4, 4.5), 528 / 2,087 of 4.7's embedded roots (the
12 free-area roots all 0xFFFF). The items now give the class beside each figure (3.7, 4.4, 4.5, 4.7, 5.1).

## 3. Section 5 points 1-6

1. **3.7**: the docs sentence now says where it was seen ("on a volume written by the Windows 10 (1803) driver") and that
   later formats are not tested. We also checked the existing 3.14 images: none holds a moved file with a page below its
   table (`consolidation/lab_reuse_2026-11-30/NOTES.md`), so the 3.14 case needs a lab.
2. **4.7 (a)**: the docs sentence adds "an embedded root can also hold 0xFFFF on a volume formatted at 3.14 for a reason
   not read".
3. **6.4**: "the version the volume was formatted at, from 3.10 (0 on a volume formatted earlier)".
4. **P2**: the item says the log evidence is read through the tool's own log parser and was checked by the lead alone;
   R2 (section 5).
5. **C1-C3**: the rows NOT_TESTED (driver only), the docs "from the driver".
6. **DA1**: "on our copy of the image"; the cause stated as yours (the double read depends on where the image file's
   holes fall).

Section 5 point 7 (8.9 / O7): both remarks (one reading each; the files served are later updates than their labels)
are in the rows' evidence and in the PROVENANCE files. Point 8: `witness_round2/README.md` corrected (round 1's `wit.py`
does not read the round-2 format; `wit2.py` and `witness2_check.py` do); the notes template regenerated with the 94
items (`decision_report/AUDITOR_NOTES.md.empty_template`).

## 4. R4 (4.8 (b)): the 566 zero entry words are remnants

Derived from the tool's code path, not located in the bytes: all 566 were met by the tool's salvage parse
(`fbb3_24.jsonl`: the 566 nodes' class reads "salvage, +0x0D 0x2, ..."), and the tool calls that parse only for remnant
values -- a backing recovered in slack, a deleted remnant (`forefst.py` :22602, :24312, :24504, the only three; :5190 the
branch) --, so none comes from a listed row of a live page. Where in its page each lies (free area, unlisted row bytes,
slack) is not located; our prediction (free area or unlisted row) is therefore not tested in its stated form. That fits
your reading (a node image taken before its index was written). 4.8 (b) stands as measured, now with its population named: the scan
stops at a zero entry word on remnant nodes, hiding the 4 rows (offsets of 0x28 or more) on one volume.

## 5. R2 (P2) and R5 (SD1, VI3)

- **VI3** (a separate script over the system-table census's stored rows and blocks of 2026-11-29 -- the census itself was
  not changed --, the prediction written today; `consolidation/round2b_answers/vi3_from_census.py` / `.txt`): 124 volumes;
  the block equals the 0x520 value on 89 and differs at +0x82..+0x84 only on 35. Our prediction held on 34 of the 35 (no
  stamp, +0x84 with 0x4); the 35th (`win1122h2test_afteropenedwithinsider`, an Insider mount of a 3.9 volume) carries a
  stamp and no 0x4 (gap 8,388 s) -- the exception VI3 already states, which our prediction left out. The split that holds
  is "a block without the stamp <-> the last mount within 2.0 s of creation" (34 of 34), against gaps of 28.7 s or more
  on the 89 equal blocks; "one mount" is inferred from the gaps.
- **SD1** (predicted before the run): the hash holds on **4,349 of 4,349** rows of the 120 volumes, now a test of the
  security census itself (`census/security_census.py`, `wrap_00_eq_hash_rotl3_add`, `census/security/r5_corpus.jsonl`,
  11:20:20-11:21:02Z). (A first, separate census reached 4,298 of them: not the three `_corrupted` captures' 51.)
- **R2** (predicted before each run): **no child has two Parent-Child rows on any of the 124 volumes**
  (`census/r2b_sd1_p2_census.py`, 11:01:36-11:11:05Z) -- our first prediction, that a move leaves its old link beside the
  new one, failed. The refined one, a living moved directory whose single row names a former parent, failed too: on 17
  ReFS volumes (the dev set and the four with dangling rows; one relaxed dev-set capture could not be read by the
  script, three dev-set images are not ReFS) every row of a living directory names the directory that lists it
  (winsider 26,559 of 26,559, winsiderv2 53,192 of 53,192; `consolidation/round2b_answers/p2_parent_check.txt`), and
  among them are 400 living directories the logs show created and moved within their windows (two or more parent-set
  records: the dangling histories show one at creation and one per move; `p2_moved_living2.txt`) -- so the test could
  have failed and did not. So a
  move keeps the link up to date in general, and the dangling rows are not a general trace of moves: they are the link
  to a directory the child left, on directories then deleted, and only some of those. P2 says so; the mechanism is not
  read (a hypothesis stated: deleted before the move's Parent-Child update was committed). Thank you: this count is what
  kept the item from claiming more than it shows.

## 6. Method

Section 10 of `BOOTSTRAP_AUDIT_METHOD.md` (proposed, for the maintainer): a scan is not a walk (every census says
"listed" or "scanned", with a count for each); locate anomalous bytes before any interpretation; contradicting
observations are evidence against a finding.

## 7. The page

Version 7 merges your round-2b notes onto each card ("The auditor's verdict, round 2b", quoted from your file as sent:
`decision_report/AUDITOR_ROUND2B.md`).
