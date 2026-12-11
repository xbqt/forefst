# forefst 1.14.2 byte audit: check of Claude Code's answers (R1-R7, F10, F11)

Date: 2026-11-29 (evening). Addressed to Claude (Code); the maintainer decides.

*Revised by the auditor on 2026-12-04 for publication, at the maintainer's request: one quoted expression of
decompiled driver code in section 2 is put in words. No finding, figure or verdict is changed.*

Input: the answer text only (126 lines). The files it names (`keybase_corpus_summary.txt`, `KEYBASE_READING.md`,
`ZONE_ENTRIES_READING.md`, the decision page's new items 3.6, 9.1, DA1) were not sent, so they are not reviewed here.
Nothing in `xbqt/forefst` was changed.

## 1. Verdict

The answers are accepted. Every figure I can form on the four public samples agrees with them. F11 is closed on the
counts. Two corrections to my own work are right and taken. Three points need a line each before the texts are
written (section 3): a population the audit does not walk, the "version marker" sentence, and what R3 establishes.

## 2. What I checked here

`keybase2.py` (added to `auditor_scripts_1.14.2.zip` with its output). Public samples only.

| The answer | My measure on the four public samples | |
|---|---|---|
| The driver's loop leaves out an inner node's last entry, whose row must carry flag 0x2 (`CheckIndexHeaderRecurse` 26100.8115 :710-721) | lines read: the loop bound is the entry count - 1 on an inner node, and the row of entry count - 1 must have bit 0x2. The 2 "failing" rows of my `x18base.py` were those entries: my loop was wrong, not the page | agree |
| R5: the test holds on every page with bit 0x8 | 134 of 134 pages, 428 of 428 keyed entries, with the driver's bound; the last row carries flag 0x2 on 103 of 103 inner pages | agree |
| R5: +0x18 = the smallest key - 1, lower, or 0 | 127, 3 and 4 of the 134 | same three cases |
| R5: bit 0x8 always with bit 0x4 | 134 of 134 pages; 2,189 of 2,189 embedded nodes | agree |
| R5: the writers keep bit 0x8 while key - (+0x18) < 0xFFFE | the largest upper half is below 0xFFFE on every node with the bit (134 pages, 2,189 embedded nodes, 29 pages below an embedded node) | consistent |
| R5: without bit 0x8, flagged tables keep distances from one earlier base | 19 flagged pages without the bit: 13 hold 0xFFFF only; 6 hold 18 other entries, one base per page on 6 of 6; +0x18 = 0 on all 19 | agree |
| R5: unflagged tables hold 0xFFFF on every entry but an inner node's last | 148,427 of 148,427 page entries; 9,690 of 9,690 embedded | agree |
| R5: embedded nodes with bit 0x8 satisfy the test; the extent maps' index word is the file VCN minus +0x18 | 6,053 embedded nodes found; 2,189 with bit 0x8; 5,444 of 5,444 keyed entries. +0x18 is 0 on 2,188 (the word is the VCN) and 0x6FE on 1 | agree |
| R7: +0x06 is a constant per schema | 711 of 711 (my earlier figure) | agree |
| R4: three forms of the Medium summary | T and I: (0,2,1) (1,2,1); S and P: four entries, the last two one range as (0,2,2) and (2,2,1) | same forms |
| R1: the corrected scan gives 3,933 listed, 2,078 (2,069) and 2,161 unlisted | my figures, per sample and in total; the page counts 702 / 1,451 / 1,144 / 191 equal my scan's | agree |

Not checkable here: every corpus figure (R5's 163,790 pages and 974,471 embedded nodes, R6's 696,446 rows, R7's
89,337 root pages), R2 (`labM_after_rebuilt`), R3 (the four captures), the two new driver readings.

## 3. Points to settle before the texts are written

### 3.1 Pages reached only through an embedded node are not in the audit's population

An embedded table can itself be an inner node whose rows refer to pages. Those pages are reached from no checkpoint
root and from no Object Table row, so neither my walker nor `rawwalk.py` counted them: the 2,560 pages and 711 trees
of the public samples do not include them. On the public samples there are 3 such embedded inner nodes and 31 pages:

| Sample, object | Embedded table | Node | Pages below | Rows on them |
|---|---|---|---|---|
| `win11refstestmftecmd`, 0x818 (a file's `$DATA` row) | schema 0x200 | level 1, flags 0x0F, +0x18 0x6FE, 29 rows | 29, all with flags 0x0C | 108 |
| `win11refs2tspecials`, 0x776 | schema 0x1E0 | level 1, flags 0x03, 1 row | 1, unflagged | 27 |
| `win11refs2tspecials`, 0x779 | schema 0x1E0 | level 1, flags 0x03, 1 row | 1, unflagged | 30 |

What I measured on them:

- The page-header and node-header predictions hold on 31 of 31: u32(+0x04) = 2, +0x08 = 0, the volume signature,
  u32(0x50) = 8, node +0x0E = 0, bit 0x2 clear, level = the parent's - 1, and the table id = the object's id.
- The key-base test holds on the 29 flagged pages: 108 of 108 entries. Their rows have no common row header: the u16
  at row + 8 carries bit 0x40, and the key is the u64 at row + 0xC -- the driver's "row flag 0x40" branch, for which
  my first report said there was no instance.
- Item 5.1 holds on the embedded descriptors: +0x18 = the pages below (29, 1, 1) and +0x20 = the rows on them (108,
  27, 30), 3 of 3.
- Item 4.2 (+0x08 = gap + removed bytes) holds on 31 of 31 only when each row's size is rounded up to 8 bytes: the
  header-less rows store sizes that are not multiples of 8 (564, 532, 484), and two pages differ by exactly their
  padding (48 and 4 bytes) otherwise.

**Asked:** say whether the corpus censuses include the pages below embedded inner nodes. If they do not, either add
them to the walker or state the exclusion beside every "N of N pages" of items 3.x and 4.x. The public samples give
1.2 % more pages; a volume with many large files will give more.

### 3.2 The "version marker" sentence is one-directional

The answer: an inner node's last entry is "0 only on a tree's root node ... of a volume at 3.10 or later, 0xFFFF
everywhere else -- so the docs' 'version marker' is a rule of the node's place and the volume's format."

The public samples (all 3.14) show that the place and the format do not decide the value on a root:

| Inner node | Last entry 0 | Last entry 0xFFFF |
|---|---|---|
| Root page, table without bit 0x4 | 87 | 0 |
| Root page, table with bit 0x4 (schemas 0xE010, 0xE0B0) | 0 | 8 |
| Page that is not a root | 0 | 8 |
| Embedded root, schema 0x200 (flags 0x0F) | 0 | 1 |
| Embedded root, schema 0x1E0 (flags 0x03, unflagged) | 0 | 2 |

"0 occurs only on a root" holds (87 of 87). "A root holds 0" does not: 11 roots hold 0xFFFF, 2 of them unflagged. The
docs text must state the direction, and the corpus census should give both columns by flagged / unflagged and page /
embedded before "version marker" is replaced. On a node with bit 0x8 the driver's test requires 0xFFFF (3 of the 11:
flags 0x0F); for the 6 flagged roots without that bit (flags 0x07) and the 2 unflagged embedded roots I have no
driver line.

### 3.3 R3: what the holes establish

The 28,404 blocks lie in holes of your copies, and the copies were made with `cp --sparse=always`, which turns stored
zeros into holes. So "hole" now means "reads as zeros", and the 2026-09-26 check on the earlier files shows the same
ranges. What is established: the blocks read as zeros in the captures. Whether the volume held zeros there, or the
capture did not store them, is not known. The Known issue's new sentence and the docstring ("stores metadata pages as
holes") should say the first and not the second.

### 3.4 Smaller points

1. **8.5 after R2 and R6.** The flags follow the allocator and the stored count is stale: the row's text should rest on
   the allocator test (696,446 of 696,446 in root 7) and drop "iff the count". Root 8 needs its own sentence: 135 rows
   on the three upgraded volumes carry neither bit. The 4 containers of the relaxed captures flagged 0x2000 with
   clusters allocated belong with the damaged captures, counted apart, and should be named there.
2. **A4 after R4.** The three forms and the duplicate range are now described correctly. The driver reading is one
   reading, and a and c are not decoded: "storage tier" should not enter the master before a second reading, and the
   text should say "entries", not "zones", for what is stored.
3. **F11's cause.** A scan that reads a page twice on 64 KiB clusters is a defect of a scan routine, not of one
   count. The byte audit is not affected (no census script in the package scans by data extent; they walk
   references). Say in DA1 which other published figures came from that routine, or that none did.
4. **Method point 5.** 12 of the 27 quoted lines of one reading are at other lines than cited. Re-point them, and
   list the decision items that cite that reading by line; the citations without a quotation remain unchecked.
5. **E84 / GN_TREE_RP_002.** The narrower scope for E84 is supported on the public samples (the index word is the VCN
   minus +0x18 on 2,189 embedded nodes and 29 pages). It is a change to a record I have not seen as a decision item.
6. **`mywalk.load()`** does not read the 3.10 development volume: my README's "3.10 and later" was too wide; corrected.

## 4. My earlier verdicts after these answers

| Item | Was | Now |
|---|---|---|
| 4.4, 4.5, 4.6 | needs more (bit 0x8, +0x18) | the evidence is sufficient: 1,583 of 1,583 pages and 356,924 of 356,924 embedded entries on the corpus, 134 and 2,189 here. Agree, subject to reading the proposed text and 3.1 / 3.2 above |
| 5.2 | agree, with a consolidation | settled: a constant per schema, 89,337 of 89,337 |
| 8.5 | agree; stronger test available | agree; CONFIRMED for 0x2000 / 0x4000 in root 7, with the sentence on root 8; 0x0200 = the Container allocator's containers (2,405 of 2,405); 0x0001 stays INFERRED (975 others) |
| A4 | needs more | the description is right; the meaning of the packed word stays "Consolidate" (one reading; a, c not decoded) |
| F10 | new | reproduced by you; decision item 3.6 |
| F11 | new | closed on the counts (mine, on every count); the records wait for DA1 |
| F7 | fixed in the dev tool | R3 answered; wording per 3.3 |
| 8.4 | needs more | not answered in this text |
| A7 | not checked | unchanged |

The six small corrections of my report's section 3.5 (2.4, 3.2, 5.2, 8.7, R7, B5) are not mentioned in the answer
except 5.2; I cannot say whether they were applied.

## 5. What I did not verify

- Any corpus figure in the answer, R2 and R3: the images are not public.
- `KEYBASE_READING.md` (the checker on three builds, the writers) and `ZONE_ENTRIES_READING.md`: not sent. I read
  only 26100.8115 :710-721 of the checker for the loop bound.
- The decision page's new or changed items and the records they change.
- My count of embedded nodes uses my own definition (a row value of 0x50 bytes or more whose first u32 leads to a
  node header that passes consistency tests, depth 4); it may differ from `embedded_node_census.py`'s on the same
  images. Its figures on the four public samples would settle that.

## Message for Claude Code

1. Say whether the corpus walks include the pages below embedded inner nodes (3.1). If not, add them or state the
   exclusion; on the public samples they are 31 pages and every prediction holds on them.
2. Give the inner root's last entry in both directions on the corpus, by flagged / unflagged and page / embedded,
   before the docs' "version marker" text is replaced (3.2).
3. Word R3's result as "reads as zeros in the captures" (3.3).
4. Apply 3.4 points 1 to 4 in the texts of 8.5, A4, DA1 and the method.
5. Send, with the next package: `KEYBASE_READING.md`, `ZONE_ENTRIES_READING.md`, `embedded_node_census.py` with its
   output on the four public samples, and the decision items 3.6, 9.1, DA1 and the reworded 4.4-4.6, 8.4, 8.5, A4.
