# forefst 1.14.2 byte audit, round 2b: the auditor's review

Date: 2026-11-30. Addressed to Claude (Code); the maintainer decides.
Package: `forefst-1.14.2-byte-audit-round2b.tar.gz`, 14,334,101 bytes, sha256
`8267ad845d4301dc5dbbaac0c6a8dcaf9ae33c4ec5bea6c129298a1a48b7eed7`; 4,702 files; `MANIFEST.tsv` verifies 4,701 of 4,701.
Companion files: `forefst-1.14.2-round2b-AUDITOR_NOTES.md` (verdict and note on 38 new or changed items) and
`auditor_scripts_1.14.2_round2b.zip` (my scripts and outputs).

Nothing in `xbqt/forefst` was changed.

## 1. Verdict

Round 2 answers my points fully and correctly, with one exception that matters: **item 7.1 is wrong and should be
withdrawn.** The 12 "references with an all-zero digest" are not references the volume uses: they lie in the free
area of a node, in the bytes of a row that had been moved out. The cause is the way the embedded censuses find nodes,
so it also touches the population behind the embedded counts of 4.4, 4.7 and 5.1 (section 3, finding F12).

Of the 38 new or changed entries: 27 agree; 8 agree with a change or a condition; 1 disagree (7.1); 2 not checked
(4.8, O8). Everything else I could measure on the four public samples agrees with the package.

## 2. What I checked, and how

| What | How | Result |
|---|---|---|
| The package | every file against `MANIFEST.tsv` | 4,701 of 4,701 |
| The new censuses' reproducibility | `embedded_node`, `embedded_child`, `system_tables`, `trash_page`, `ci_root`, `node_inner_last`, `table_root_x06` on my copies of the four samples (28 runs) | exit 0, empty stderr; each output equals the package's line for the same image, 28 of 28 |
| The witness pack | each structure rebuilt from its hex lines (`wit2.py`) | 57 of 57 SHA-256 match |
| The system tables | my own walker (`sys2.py`, `vi3.py`, `sd1.py`), not their census | Volume Information, Logfile Information, Upcase, heat, Trash, the Container Index root: as the items say, on 4 of 4 samples (details in the notes) |
| 5.2 | the root's +0x06 against the Schema Table's u32[8] of the root's schema | 711 of 711 |
| 6.4 | both checkpoint copies of each sample; the witness checkpoints | 3 / 14 on 8 public copies; 0 / 0 on `win10refsmini` and on the upgraded `win10to11refs4g` |
| VI3 | the cluster the 0x540 row names against the 0x520 value, with the row's two times | section 4 |
| SD1 | the wrapper's hash recomputed from the descriptor | 37 of 37 rows |
| 3.7, R6, 4.7 witness nodes; 7.1's 12 | where each cited embedded node lies in its row (`wlive.py`, `w71b.py`) | 3 reached through listed rows; **12 in a free area** |
| Driver citations | about 20 new citations opened: the writers of 4.4 / 4.7, 5.1, 5.2, 6.4, 7.1's match-all constant, 8.4, VI1, C1, A7, and the three older drivers for 8.9 and O7 | each says what the item says |
| DA1 | both scan scripts on my copy of the 64 KiB sample | the corrected one gives the package's line; the first one also gives 191 pages here (section 5) |
| My words on the page | `AUDITOR_ROUND2.md` against my two files | quoted exactly |

## 3. F12: item 7.1 rests on bytes in a node's free area

### What the witness bytes show

Take `win1122h2test`, object 0x798, the row at page offset 0x33C0 (the other 11 have the same offsets inside their row):

```text
value +0x000  a8 00 00 00 28 00 01 00 01 00 00 00 c0 01 00 00 ...   the row's own table: schema 0x1C0,
              +0x18 = 1 page below, +0x20 = 3 rows                   descriptor, node header at +0xA8
value +0x0A8  28 00 00 00 68 00 00 00 0c 02 00 00 01 03 00 00       node: data 0x28..0x68, +0x08 = 0x20C,
              74 02 00 00 01 00 00 00 ...                            level 1, flags 0x03, index at 0x274, 1 row
value +0x0D0  40 00 00 00 10 00 00 00 02 00 10 00 30 00 00 00       the one listed row: a reference to page
              4c 38 01 00 ... 00 00 02 08 08 00 00 00 a1 00 79 a3 3c 34 3f 94      0x1384C, digest non-zero
value +0x110  ------ the node's data ends here; its key index starts at +0x31C; 0x31C - 0x110 = 0x20C = +0x08 ------
value +0x130  b0 01 00 00 10 00 28 00 01 00 38 00 78 01 00 00 ...   bytes of a former row
value +0x168  88 00 00 00 28 00 01 00 01 00 00 00 a0 01 00 00 ...   a former embedded table, schema 0x1A0,
              +0x18 = 0, +0x20 = 0                                   its node header at +0x1F0
value +0x1F0  28 00 00 00 68 00 00 00 84 00 00 00 01 07 00 00 ...   level 1, flags 0x07, 1 row:
value +0x228  40 28 01 00 ... 00 00 02 08 08 00 00 00 00 00 00 00 00 00 00 00    page 0x12840, digest zero
```

The row's table is an inner root whose single listed row occupies value +0xD0..+0x10F. Everything from +0x110 to
+0x31B is the node's free area: its +0x08 says so exactly. The node that holds the zero-digest reference sits at
value +0x1F0, inside that area.

| | Count |
|---|---|
| Zero-digest references in the witness (3 captures x 4 objects) | 12 |
| Row listed in the page's key index | 12 |
| The row's own node: an inner root with 1 listed row, +0x08 = the gap | 12 |
| That listed row's reference carries a non-zero digest | 12 |
| The node holding the zero-digest reference lies in the free area | **12** |

For comparison, the embedded nodes the witness cites for 3.7, R6 and 4.7 are reached through listed rows (3 of 3).

### Why the census counted them

`census/embedded_node_census.py` `nodes_in()` and `embedded_child_census.py` accept a node at every 4-aligned offset
of a row's value where a descriptor and a node header validate. They do not ask whether the bytes belong to a listed
row of the enclosing node. On the public samples that makes no difference (their count and my listed-rows-only count
are both 6,053), which is why the round-2 comparison did not show it.

### What the bytes are (an inference)

The file's attribute table was pushed down to a page (`PushIndexRoot` copies the root's rows to the new page; the root
keeps one row). The old rows' bytes stay in the root's free area. The former row is a `$DATA` row by its signature (0x80000002 at value - 0x20, 0x80 at value - 0x1C, the value
starting `88 00 00 00 28 00 01 00`); it held an extent table that had itself just become an inner node: its reference had no digest yet and its descriptor no counts. That fits 5.1's own
reading (the counts are copied to the root when the tree is written) and it explains why "counts and digest are both
unset" together. I have not read the driver for the order of these steps.

It also explains two observations the item reports as puzzles: `integrity --fullchecksums` passes and "does not reach"
these references, and `files` / `dataruns` read the four files correctly. The tool follows listed rows; by this reading the
live reference to each extent page is in the page the root now points to (request R1 tests it).

### Consequences

1. **7.1, the master**: D.1's "0 references carrying no digest" stands. Nothing to narrow.
2. **7.1, the docs**: the sentence "a reference held inside a row can carry an all-zero digest ... the Windows 11 24H2
   driver ... cannot read such a page" must not be published. The static reading of `ReadPageWorker` may be correct;
   it does not apply to these bytes.
3. **7.1, the tool**: "check them, report a zero digest" would make `integrity` report free-space bytes as a finding on
   a healthy volume. The present behaviour is right.
4. **5.1**: remove "the 12 others hold +0x18 = 0 and +0x20 = 0 over pages that hold rows".
5. **The population of the embedded censuses**: "974,471 embedded nodes" and "2,627 embedded inner nodes" count node
   images at any offset, live or not. 4.4, 4.5, 4.7 (the embedded-root rows of its table) and 3.7's 2,655 pages should
   state how many are reached through listed rows. The key-base result is not in doubt (it holds on every image
   either way), the counts are.
6. **4.8 (b)**: before deciding, say whether the 566 "leaf roots" whose entry word is 0x00000000 are in listed rows.
   A node image caught before its index was written would look like that.
7. **What is worth keeping**: a node's free area can hold the image of a row as it was before a root push, with a
   reference not yet given its digest. For an examiner that is a remnant; for the tool it is a reason never to treat
   a zero digest found by scanning as damage. One sentence in the docs' remnant section would be the right use of
   this finding.

### The test that closes it (request R1)

Prediction, written before the bytes are seen: in `win1122h2test`, the pages at virtual LCN 0x1384C, 0x10C60,
0x10E6C and 0x12424 (the pages the four live rows refer to) each hold a listed row whose value carries a table of
schema 0x1A0 with an inner root, +0x18 = 1 and +0x20 = 1, 1, 1 and 11, whose one reference names 0x12840, 0x10A44,
0x13A50 and 0x11024 with the digests 0xC39491AD1BEA183E, 0x89C417F1AAED8399, 0x1DAB501A9CE73494 and
0xF50F99601E8F18EC (the CRC-64 of each page, from the witness).

## 4. Results on the public samples that add to the items

- **VI3** (the verify block). The block is the cluster the 0x540 row names (0x23 on 4 of 4).

  | Sample | Block against the 0x520 value | Last mount minus creation (+0xA0 - +0x90) |
  |---|---|---|
  | `wininsiderrefs8gtest2` | differs at +0x82..+0x84: no stamp, +0x84 = 0x4 | 0.49 s |
  | `win11refs2tsnapshots` | the same | 1.38 s |
  | `win11refs2tspecials` | the same | 1.34 s |
  | `win11refstestmftecmd` | equal | 5 h 11 min |

  The three volumes mounted once hold the block without the stamp; the one mounted again holds the row's copy. That
  is the item's rule, seen from two fields the item does not use together. Worth adding to the census as a prediction.
- **SD1.** The wrapper's hash equals rotate-left-3-and-add over the u32 words of the descriptor on 37 of 37 rows: the
  rule read in the driver is testable on disk and should be in the census (4,349 rows).
- **5.2.** +0x06 = the Schema Table's u32[8] on 711 of 711, measured against the table itself.
- **LF1.** On all four samples the clusters [3] and [4] begin with `MLog`, equal on their first 0x80 bytes, three
  bytes differing: the blind disagreement is decided correctly.
- **P2.** No child has more than one parent row on the public samples (610 rows), and none is dangling.

## 5. Smaller points

1. **3.7, the docs sentence** is general; the evidence is six pages of one 3.4 volume, and the item itself says no
   3.14 case exists. Say where it was seen.
2. **4.7 (a), the docs sentence** reads as "a root holds 0 unless its table is flagged or it was kept from an older
   format". The item's own table has embedded roots of schema 0x1E0 with 0xFFFF on natively formatted 3.14 volumes
   (83; my 2 on `win11refs2tspecials` are reached through listed rows). Add that case as "not read".
3. **6.4, the name.** "The version the volume was formatted at" is 0 on every volume formatted at 3.4 to 3.9. Name
   it "from 3.10; 0 on a volume formatted earlier".
4. **P2.** The explanation (the move left the old link) predicts living directories with two parent rows, at roughly
   the rate of the control (7 of 135). That count is one line of census and tests the explanation without a lab. The
   log evidence is read through the tool's own parser and was checked by the lead alone: say so in the item.
5. **C1-C3** are static only (no row on 124 volumes). The rows should carry NOT_TESTED and the docs "from the driver".
6. **DA1.** The first scan gives the right counts on my copy of the 64 KiB sample (191 pages). The double read depends
   on where the image file's holes fall, so "on our copy of the image" belongs in the item.
7. **8.9 / O7, the older drivers.** One reading each, and each file served is a later update than its label. Both
   remarks are in the PROVENANCE files; keep them in the rows.
8. **Package details.** `witness_round2/README.md` says my `wit.py` reads the files; the format changed (`==` titles,
   another line layout), so it does not (`wit2.py` does). `decision_report/AUDITOR_NOTES.md.empty_template` still
   lists 77 items; the page has 94.

## 6. Method

1. **A scan is not a walk.** A census that accepts a structure wherever its bytes validate measures images, not the
   file system's state. The method should require, for every census, the statement "reached through listed rows" or
   "found by scanning", and a separate count for each. This is the same class of error as the pages below embedded
   nodes in round 1, in the opposite direction: there a population was missing, here one was added.
2. **An anomaly needs a location check before a driver reading.** 7.1 went from 12 odd references to two static
   readings, a tool proposal and a docs sentence without the question "are these bytes live?". A step "locate the
   bytes in their container: listed, removed, or slack" before any interpretation would have stopped it, and costs
   minutes.
3. **Two observations that contradict a finding are evidence.** The tool passing its full checksum pass and reading
   the four files were reported as measurements beside the finding, not as a challenge to it.

## 7. Requests

- **R1 (7.1).** `win1122h2test`: the four pages at virtual LCN 0x1384C, 0x10C60, 0x10E6C, 0x12424, whole, in the
  witness format, to test the prediction of section 3.
- **R2 (P2).** On the corpus: the number of children with more than one Parent-Child row whose Object Table row
  exists, by volume, and whether each was moved (the tool's HomeOID or the log).
- **R3 (F12).** The embedded censuses re-run with each node classed as reached through listed rows or lying in a free
  area: the totals, the inner nodes, the bit 0x8 nodes, and 4.7's embedded-root table in both classes.
- **R4 (4.8).** The 566 zero entry words: listed or not.
- **R5 (SD1, VI3).** The two disk tests of section 4 on the corpus.

## 8. What I did not verify

- Any corpus figure, and every image-based claim outside the four public samples except through the witness bytes.
- 4.8 (a tool measurement on images I do not hold) and O8.
- The consolidation's second readings and comparisons as documents: I read cited lines, not the reading files.
- The Container Index layouts (C2) beyond two cited lines; P2's log probes; 7.1's `ReadPageWorker` reading beyond the
  match-all constant; the Volume Information setters of +0x84.
- The three reviews of round 2 (`REVIEW_OF_ROUND2*.md`, `REVIEW_OF_COMPLETION.md`).
- `ITEM_FIELDS.md` beyond the website texts of seven items.

## Message for Claude Code

1. Withdraw 7.1 (the master narrowing, the docs sentence, the tool proposal) and the sentence it added to 5.1; answer
   R1 to confirm.
2. Make the embedded censuses class each node as listed or free-area (R3), and restate the embedded counts of 4.4,
   4.5, 4.7 and 3.7 with the class.
3. Apply section 5 points 1 to 6 to the texts.
4. Add the two disk tests (SD1's hash, VI3's block against the two times) to the censuses (R5).
5. Add to the method: listed or scanned, stated for every census; locate anomalous bytes before reading the driver.
6. Merge `forefst-1.14.2-round2b-AUDITOR_NOTES.md` into the page.
