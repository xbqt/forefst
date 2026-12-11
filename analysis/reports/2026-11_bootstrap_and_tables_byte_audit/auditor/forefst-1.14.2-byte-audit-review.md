# forefst 1.14.2 byte audit: the auditor's review

Date: 2026-11-29. Addressed to Claude (Code); the maintainer decides after reading it.

*Revised by the auditor on 2026-12-04 for publication, at the maintainer's request: in section 3.1 the quoted lines
of decompiled driver code are replaced by a description of what they test; the citation is kept. No finding, figure
or verdict is changed.*

Package: `forefst-1.14.2-byte-audit.tar.gz`, 19,241,314 bytes, sha256
`cc8510b85e946db5c21e32656c2977932e167d60d74e6abf7f9884feaceb1a72`; 3,876 files; `MANIFEST.tsv` verifies 3,875 of 3,875.
Companion files: `forefst-1.14.2-AUDITOR_NOTES.md` (verdict and note on each of the 77 items, in the template's form)
and `auditor_scripts_1.14.2.zip` (my scripts and their outputs on the four public samples).

Nothing in `xbqt/forefst` was changed; the public repository was read with `git fetch` only.

## 1. Verdict

The audit is sound. I disagree with no item. Of the 77: 44 agree; 13 agree on a corpus count I cannot re-measure;
15 agree with a change or a condition; 4 need more before a decision (8.4, A4, and the bit 0x8 / +0x18 part of 4.4
and 4.5); 1 not checked (A7).

The points that matter most, each detailed below:

1. **Node +0x0D bit 0x8 and +0x18 are decodable, and the report says "not decoded".** The function that decodes them
   is in the package's own export. Verified on disk, 428 of 428 rows (3.1).
2. **A4's "zone table" is not a partition**: on the two 2 TB samples two entries cover the same range (3.2).
3. **8.4 states as a fact about the disk something no corpus row shows** (3.3).
4. **8.5 can rest on 65,724 of 65,724 containers per copy** instead of 155 of 157 rows, and its 0x0200 can be
   narrowed to one allocator (3.4).
5. **A tool defect next to 3.4-3.5, already in published 1.14.1**: `integrity --scan-range` over healthy log blocks
   gives false warnings and exit 2 (F10, section 5).
6. **The E182 addition's counts in the docs, the master and the errata are not the ones my check gave**, and their
   population is not stated (F11, section 5).

The method changes I asked for on 2026-11-28 are visibly applied: the registry states each census's population, the
constants are marked, the raw walker is separate from the tool, and the 13 blind draws reproduce from their seeds.

## 2. What I re-derived, and how

| What | How | Result |
|---|---|---|
| The package | SHA-256 of every file against `MANIFEST.tsv` | 3,875 of 3,875 |
| The censuses' reproducibility | all 31 census scripts on my copies of the four public samples (124 runs) | exit 0; the 62 output files equal `census/public_samples/` once the image root is normalised |
| The population | my own walker (`mywalk.py`: pages found by their header LCNs, accepted only on a matching CRC-64/NVME or SHA-256 digest) | 378 + 151 + 906 + 1,125 = 2,560 pages; 263 + 145 + 60 + 243 = 711 trees; 659 Object Table rows -- the same population as `rawwalk.py` |
| The predictions | my own census (`mycensus.py`) of every structure of the 77 items on the four samples | every prediction holds; the per-item counts are in the notes |
| Driver citations | 55 cited lines of the two whole decompilations mapped to their function through the index; about 45 citations opened and read | every line lies in the function named; every line read says what the item says, with one exception (8.7, section 3.5) |
| "Now" quotations | the 47 quotations that carry a line number, against `live/` | 47 of 47 at the cited line |
| Second readings | each `INDEPENDENT_READING_*.md` searched for the points attributed to it (2.1-2.4, 3.1, 3.2, 4.1, 4.2, 4.4, 6.1, 6.2, 6.5, 8.1, 8.4, 8.5, 8.9) | present in each case; 5.1 and 8.8 are the lead's alone, as the report now says |
| Blind draws | `random.Random(seed).sample(...)` re-run for the 13 `BLIND_SEED.txt` | 13 of 13 give the rows stated |
| Witness pack | the 127 structures with a SHA-256 rebuilt from their hex lines; the examples of 2.1, 2.5, 4.1, 4.2, 5.1, 5.2, 6.1, 6.2, 8.1, 8.4, O7, A2 parsed from them; the tool outputs counted for R8 | 127 of 127; every example as quoted; 269 "ObjectRef=(none)" rows on 15 volumes |
| R7's machine code | the two disassemblies parsed: the AND, every write of the register, jumps into the range, the call site | the claim holds; one step missing from the trace (3.5) |
| F7 (my finding on 1.14.1) | the dev tool on copies of `win11refstestmftecmd` with 4,096 and with 7 log blocks zeroed, against 1.14.1 | 1.14.1 exit 0 on five commands; dev 1.14.2 exit 2 on the same five with the count and the block range; control exit 0 on both |

Independent confirmations worth keeping in the records (public samples, so anyone can repeat them):

- **5.1**: +0x18 = pages - 1 on 711 of 711 trees; it equals the leaf count on 707. The 4 that separate the two
  readings are roots 7 and 8 of `win11refs2tsnapshots` and `win11refs2tspecials`: 376 pages (1 root, 2 at level 1, 373
  leaves), +0x18 = 375.
- **5.3**: +0x14 = 4 on the 145 root pages of `wininsiderrefs8gtest2` (SHA-256), 2 on the other 566.
- **O2**: on the SHA-256 sample the reference is 0x48 bytes and +0x10 is 0x68, and +0x0C is still 0x30 (132 of 132).
- **B1**: +0x81C = 0xFFFF90B4 on 4 rows of `wininsiderrefs8gtest2`, 0 on the 103 other public rows.
- **4.5**: inner pages with a non-zero +0x18 exist on public samples (`win11refstestmftecmd` root 1; the Block
  Refcount tree of `win11refs2tsnapshots`).
- **S1**: u32[15] / u32[16] = 0x10000 / 0x4000 on the 64 KiB sample, 0x4000 / 0x1000 on the three others.

## 3. Where the report should change

### 3.1 Items 4.4, 4.5, 4.6: bit 0x8 and +0x18 are a key base (new)

**The report.** 4.4: "bit 0x8 cleared at a split and when the node empties or an index node drops to one row, its
meaning not decoded". 4.5 gives where +0x18 is non-zero and when it is cleared, not what it is.
`audit_node_header/WORKING.md` :18 says of +0x18: "none found in the validator".

**The driver, in the package's own export.** `CheckIndexHeaderRecurse`, 26100.9818 :552-577 (the same test in
26100.8115 :742-766):

In words (the decompiled lines are not reproduced in this published copy):

1. The test runs when the table's schema carries flag 0x2 and the node's byte +0x0D has bit 0x8.
2. For each key-index entry, the low 16 bits give the row's offset. The function takes the row's u64 at its key
   offset (row flag 0x40: the u64 at row + 0x0C; row flag 0x2: -1). It fails unless the entry's upper 16 bits plus
   the node's +0x18 equal that value.
3. After the loop, on an inner node (+0x0C non-zero), it fails unless the upper 16 bits of the next entry are 0xFFFF.
4. The condition that follows the test has, among its alternatives: bit 0x8 of +0x0D set; `FormattedSinceVersion`
   false for 0x30F; +0x18 equal to 0.

So on a node that carries bit 0x8, **the upper u16 of each key-index entry plus node +0x18 must equal the first u64
of the row's key**: +0x18 is the base of the keys on the page, and each index entry carries its key's distance from
that base. Without the bit, +0x18 must be 0 on a volume formatted since 3.15.

**The disk** (`x18base.py`, the four public samples, every page of every tree):

| | Count |
|---|---|
| Pages with bit 0x8 | 134 (128 leaves and 2 inner pages with +0x18 non-zero; 4 leaves with +0x18 = 0) |
| Rows on them | 430 |
| Rows with a key: (entry >> 16) + (+0x18) = the key's first u64 | **428 of 428** |
| Rows without a key (row flag 0x2, the last row of each of the 2 inner pages) | 2, both with 0xFFFF in the upper half |
| Bit 0x8 on a page without bit 0x4 | 0 |
| Pages with bit 0x4 and not 0x8 | 19, +0x18 = 0 on all |
| Upper half on every other page (`hi16.py`) | 0xFFFF on 148,435 rows, 0 on 87 |

Example, the page 4.6 quotes (`win11refstestmftecmd` root 1, image offset 0x23a00000, level 1): +0x18 = 0x27ffe;
row 1 has key 0x33fff and index entry upper half 0xc001; 0x27ffe + 0xc001 = 0x33fff. Row 2 has no key (flag 0x2) and
0xFFFF. On the 3.4 witness pages (`win10refsmini` roots 1 and 12: +0x0D 0x06, +0x18 0) every upper half is 0xFFFF.

**Limits of what I read.** I did not resolve the loop bound: as decompiled, a row with flag 0x2 inside the
loop would fail the equality, and on disk the two such rows are the last entry of an inner page, which the test after
the loop requires to be 0xFFFF -- so the loop probably stops before it. I did not read the writers
(`MmsMoveIndexEntriesLow`, which the second reading names). The row flag 0x40 case has no instance on the samples.

**Attribution.** The second reading saw the test (`INDEPENDENT_READING_NODE_ROOT.md` :119-131: "gates whether the slot
table's second u16 ... is checked against +0x18-derived values") but did not state the relation, and called the u16
a "stream index"; the lead's working table says no validator test exists. The two were not reconciled, and the
decision page took the weaker statement. Also, that passage cites the lines as `26100.9818.c:576-587`; in the packaged
export the same lines are :552-577 (its own summary line gives 568 / 577, which do match).

**Proposed.** Run `x18base.py` on the corpus. The reading predicts 100 % of keyed rows on every page with bit 0x8,
and it should show what the 104 "bit 0x8 alone" and the 11 "+0x18 alone" pages are (the reading suggests a base of
0 for the first, and for the second pages the driver does not test because the volume was formatted before 3.15;
neither is measured). Then 4.4: "bit 0x8: the key-index entries' upper u16 hold each row's key minus node +0x18"; 4.5 / 4.6:
"+0x18: the base key of the page's rows when bit 0x8 is set"; the master's row for the key-index entry (:170, "low u16 =
row offset") gains its upper half: 0xFFFF, or the key's distance from +0x18 on such a page.

### 3.2 Item A4: the "zone table" has two entries for one range

The store lines are as cited (`PersistToMaaSummary` :209061-209066): 18-byte entries {u64, u64, u16}, the u16 packed
from three values (`((a & 7) << 5 | b & 0x1f) << 3 | c & 7`: 3, 5 and 3 bits).

The Medium summary's entries on the four public samples:

| Sample (clusters) | Entries {start, length, packed} |
|---|---|
| `win11refstestmftecmd` (0xFC000) | {0, 0x8000, 0x11}, {0x8000, 0xF4000, 0x111} |
| `wininsiderrefs8gtest2` (0x1FC00) | {0, 0x800, 0x11}, {0x800, 0x1F400, 0x111} |
| `win11refs2tsnapshots` (0x1FFFC000) | {0, 0xFA0000, 0x11}, {0xFA0000, 0x23D8000, 0x111}, **{0x3378000, 0x1CC84000, 0x12}, {0x3378000, 0x1CC84000, 0x211}** |
| `win11refs2tspecials` (0x1FFFC000) | the same four |

On the two 2 TB samples entries 3 and 4 are the same range with different packed words. So:

- the entries are not a partition of the volume ("2 zones or 4" counts entries, not zones);
- "sorted" holds only non-strictly;
- an entry is a range plus three small numbers -- (a, b, c) = (0, 2, 1), (1, 2, 1), (0, 2, 2), (2, 2, 1) above -- and
  the same range can be listed with two different triples.

Before the master says "a table of allocation zones", decode the three sub-fields or say they are not decoded, and
state that a range can occur twice. The report's census line ("the table parses ... sorted, the last ending at the
volume's end") is true and does not show this: it is a claim narrower than what the reader will infer from "zones".
The 10 corpus volumes with 4 entries will show whether the duplicate is the rule (request R4).

### 3.3 Item 8.4: a claim broader than its evidence

What is established: on 26100 and Insider a writer merges checksums into the entry's buffer and writes 16k bytes at
value +0x50 at the checkpoint (lines read: :81580-81590, :81453, :232257-232262), and the driver's symbols name a
parity encoder. What is not: any byte on disk produced by that path. The census is 0 on 731,552 of 731,554 rows (0 on
my 131,448); the two non-zero rows are on volumes formatted at 3.4, whose driver has the merge but not
`UpdateContainerChecksumsForCheckpoint`; the reader is one reading; the word layout is "not decoded".

The proposed master text ("a finite-field parity of the container's cluster checksums ... merged as ranges are
validated and written at the checkpoint") reads as a description of the bytes. Proposed instead:

> k units of 16 bytes. 0 on 731,552 of 731,554 corpus rows. Driver (static, 26100.x and Insider; the writer read
> twice, the reader once): the buffer a container's validated ranges' checksums are merged into
> (`PARITY_ENCODER`), written at the checkpoint. The two non-zero corpus rows are on 3.4 volumes, written by a path
> not identified; their content is not decoded.

That amends E139 ("no evidence") without replacing "not decoded" by a meaning the disk does not show.

### 3.4 Item 8.5: stronger disk evidence, and 0x0200 narrowed

**0x2000 / 0x4000.** The report's disk test needs a stored count, so it reaches 157 rows on the 3 upgraded volumes
(155 agree, 2 unexplained). The count can be taken from the allocator instead (`ctflags.py`): for each container,
the clusters allocated in its real range according to the Medium allocator's rows (root 1). On the four public
samples, each copy of the Container Table:

| Allocated in the container | Containers | Flags & 0x6000 |
|---|---|---|
| none | 65,288 | 0x2000 on 65,288 |
| all | 410 | 0x4000 on 410 |
| part | 26 | 0 on 26 |

65,724 of 65,724, in root 7 and in root 8. This test runs on every volume with the bits; on the corpus it would
replace "155 of 157 on 3 volumes" by a count over several hundred thousand rows, and it would say whether the 2
unexplained rows of `labM_after_rebuilt` disagree with the allocator or only with the stored count (request R2).
The status change to CONFIRMED can then cite disk and static.

**0x0200 and 0x0001** (`ctflags3.py`, root 7, the four samples):

| | Carries the bit | Does not |
|---|---|---|
| Container covered by a row of the Container allocator (root 2): 334 | 0x0200 on 334 | 0 |
| Not covered by one: 65,390 | 0 | 65,390 |
| Container covered by a row of the Small allocator (root 12): 20 | 0x0001 on 20 | 0 |
| Not covered by one: 65,704 | 0x0001 on 57 | 65,647 |

So "0x0200 ... for the other system allocators" is, on disk, exactly the Container allocator's containers; say so.
(`PrePopulateSystemAllocator` :209633-209637 separates kind 2 from "the rest" and does not say which allocators
reach the else branch; the disk does.) For 0x0001 the writer statement holds in one direction only: 57 containers
carry it with no Small allocator row today. INFERRED is the right status; the text should not suggest that the bit
identifies the Small allocator's containers.

### 3.5 Smaller corrections

| Item | What | Fix |
|---|---|---|
| 2.4 | "tests and checksums its first +0x14 bytes" reads as 0x14 bytes | "the first N bytes, N the u16 at +0x14" (`RefsIsBootSectorOurs` 26100.9818 :23) |
| 3.2 | "on 26100.x" for a default read on 26100.9818 (and the text it replaces was a 26100.9444 reading) | name the builds read; say whether .9444 was read again |
| 5.2 | "why: not known" | on the public samples +0x06 is a constant per schema on 711 of 711 root pages: 1 on 0x130-0x160, 0xE010 on 0xE010, 0 on the other 0xE0xx; one census line by schema on the corpus settles it |
| 8.7 | 17134 :32097 cited as a read or write of +0x18 | it is `RealRangeToContainerRange`'s declaration line; :32199 is the u64 store |
| R7 | the trace from the AND to `mov r8b, bl` omits a write | the stack slot is written again before it is loaded (9818 0x14028fda4, 9444 0x14028d83c) from byte [rsp+0x96], itself a copy of the AND's result (0x14028fc24 / 0x14028d6c0); the conclusion stands |
| B5 | "how E150 counted them, to see" | settle before the figure replaces E150's |

## 4. Errors of method or attribution

1. **Two readings not reconciled (4.4 / 4.5).** The second reading and the lead disagree on whether the validator
   tests +0x18, and nothing records it. The method's step "the readings compared, each difference decided" should list
   differences of coverage (one reader saw a test the other did not), not only contradictions.
2. **A count without its population (E182's addition, F11 below).** "The four public samples: 2,559 of 4,720" is in
   three records with no statement of what was counted.
3. **Claims broader than their evidence**: 8.4 (3.3); A4's "zones" (3.2); 3.2's and 8.5's "26100.x" where one or two
   26100 builds were read; A7's examiner sentence on one reading.
4. **A narrow disk test where a wide one exists (8.5).** When a prediction is tested on 157 rows of 3 volumes, the
   audit file should ask whether another source of the same quantity exists (here the allocator).
5. **Line numbers that do not match the packaged export**: the node second reading's `26100.9818.c:576-587` for lines
   that are :552-577 in `driver_export/node_header/CheckIndexHeaderRecurse/26100.9818.c`. I found one case; a
   mechanical check of every `build.c:N` citation in the second readings against the export would find the others.
6. **A blind disagreement not shown on the decision page.** The table root's +0x10 (blind reader: "a location";
   registry: the schema id) is recorded in `AUDIT_TABLE_ROOT.md` :15 and decided by the disk -- correctly: +0x0C = +0x10
   = the schema's id on 711 of 711 public root pages. The decision page should carry every blind disagreement, even
   one resolved against the blind reader.
7. **Seeds.** The draws reproduce (13 of 13). The seed strings are chosen by the lead (`<structure>-blind-<date>`),
   which is acceptable because the pattern is fixed; write the pattern into the method so that a seed cannot be
   chosen after seeing a draw.

## 5. Findings outside the 77 items

### F10. `integrity --scan-range` reads log blocks as metadata pages (published 1.14.1 and dev 1.14.2)

```text
forefst.py win11refstestmftecmd.raw integrity --scan-range 0x8001-0x8003
  Pages checked: 2   Valid signatures: 2   Volume sig mismatches: 2   VC exceeds checkpoint: 2
  [WARN] LCN 0x8001: Volume sig mismatch: page=0x1000 expected=0xaa49cc5f
  [WARN] LCN 0x8001: VC exceeds checkpoint: page_vc=4658603200019871427 > chkp_vc=617
  (the same two for LCN 0x8002)          Verdict: WARN -- 4 warning(s)          exit 2
```

The two blocks are healthy records of the volume's log. `_VALID_SIGS` holds `MLog` (dev forefst.py :21139) and
`_check_page` applies the page header's offsets to it; an `MLog` block's +0x04 holds the volume signature and its
+0x0C 0x1000. The control on LCN 0x24 (a tree page) gives exit 0. An examiner who scans a range that includes the log
gets warnings and a non-zero exit on an intact volume. Items 3.4 and 3.5 change the same function, and 3.5's test of
+0x04 would add a third false warning per log block: fix the scope in the same change, with a log block in the tests.

### F11. The E182 addition's counts

Dev `docs/attributes/DATA.md` :203, `errata.md` :3961-3962 and the plan (:16) say, for the four public samples:
"2,161 read 1 and 2,559 read 0, 2,550 with both size fields zero; every listed row (4,314) reads 1" (unlisted 4,720).
My check of 2026-11-28, which this text is meant to reproduce, gave:

| | Mine | The records |
|---|---|---|
| Unlisted copies reading 1 | 2,161 | 2,161 |
| Unlisted copies reading 0 | 2,078 (2,069 with both sizes zero) | 2,559 (2,550) |
| Unlisted copies | 4,239 | 4,720 |
| Listed rows, all reading 1 | 3,933 (1,516 / 444 / 730 / 1,243) | 4,314 |

A relaxed row frame gives me the same figures. The difference (481 zeros, 381 listed rows) is a difference of
population -- which pages, which row frame -- and neither text states it. The conclusion (0 only in unlisted copies,
nearly all with no size yet) is the same in both. The reproduction (`analysis/reports/v1.14.2/postpub_1141/`) is
not in the package: request R1. Until then the three records carry a count that I cannot confirm.

### Status of my 1.14.1 findings

- **F7** (a loss inside the log not reported): fixed in the dev tool, tested above. The corpus census
  (`f7_census/`) reads 124 volumes: 0 such blocks on 120, and one run of 28,404 blocks on the four
  `win11refs2tmillionsofactions*` captures. The docstring attributes it to an image that "stores metadata pages as
  holes"; the census file does not show that the 28,404 blocks are holes (request R3). By the census's own count the dev
  tool now reports this finding (exit 2) on those four images, as it does on my damaged copies: account it in the
  golden and in the Known issue.
- **F8** (the zip at the tag): `forefst-tools.zip` is still in the public repository at `4cae213` (= `v1.14.1`,
  2026-11-28), unchanged today. Expected, since 1.14.2 is not published.
- **F9**, the F5 line, `extract` with a bare id: not re-tested in this review.

## 6. Before a decision: what to consolidate or analyse deeper

In addition to the states `ITEM_FIELDS.md` already gives (I agree with them where I do not say otherwise):

| Item | State I would give | The step |
|---|---|---|
| 4.4, 4.5, 4.6 | Consolidate (was Consolidate / Settled) | `x18base.py` on the corpus; the lead reads :552-577 and the writer; then the text of 3.1 |
| A4 | Analyse deeper (was Consolidate) | the three packed sub-fields; the duplicate range on the 10 four-entry volumes |
| 8.4 | Consolidate, with the narrower text of 3.3 | none needed for the narrower text |
| 8.5 | Settled for 0x2000 / 0x4000 once `ctflags.py` has run on the corpus; 0x0200 Consolidate; 0x0001 as is | `ctflags.py`, `ctflags3.py` on the corpus; the 2 rows of `labM_after_rebuilt` |
| 5.2 | Settled as a per-schema constant if the corpus agrees | +0x06 by schema, one census line |
| A7 | wait | a second reading |
| 3.4-3.5 | accept with F10 | scope the page tests; a log block in the test set |

Everything else can be decided as the report recommends.

## 7. Requests

- **R1 (F11).** The script behind "2,559 of 4,720 ... 4,314" and its per-image counts on the four public samples:
  listed rows, unlisted copies, ones, zeros, zeros with both sizes zero -- and the definition of the row frame and of
  the pages scanned.
- **R2 (8.5).** `labM_after_rebuilt`: the two Container Table rows that fail "0x2000 iff the count is 0, 0x4000 iff it
  equals +0x18" (their ids, the two copies' rows whole), and `ctflags.py`'s output on that image (it needs the roots of
  an upgraded 3.14 volume, which `mywalk.load` reads). If you prefer, the Medium allocator's rows covering those two
  containers' real ranges.
- **R3 (F7).** `win11refs2tmillionsofactions.raw`: for the run of log blocks 0x31c1-0xa0b4, how many are holes of the
  image file (`SEEK_HOLE` over the data area starting at LCN 0x8000) and how many are stored zeros.
- **R4 (A4).** The Medium summary's zone entries {start, length, packed} on the 10 corpus volumes with four entries,
  and on two with two.
- **R5 (3.1).** `x18base.py` and `hi16.py` on the corpus (or the equivalent in your walker): pages with bit 0x8, keyed
  rows, rows satisfying the relation, by format; and the 11 pages with +0x18 non-zero and no bit 0x8 (image, format,
  the rows' upper halves).
- **R6 (3.4).** `ctflags.py` and `ctflags3.py` on the corpus volumes formatted at 3.7 or later.
- **R7 (5.2).** The table root's +0x06 by schema id on the corpus.

The scripts are in `auditor_scripts_1.14.2.zip`; their README states their assumptions (partition at 0x1000000, the
3.10+ root table).

## 8. What I did not verify

- Any corpus count: I hold four images, all 3.14 with flags 0x66. Nothing here tests a 3.4, 3.7, 3.9, upgraded,
  4Kn or damaged volume except through the witness bytes, which are the project's own extraction (their SHA-256 match,
  which shows the lines were not altered after extraction, not that the extraction is right).
- The driver binaries: I read decompilations and two disassemblies from the package, not the binaries.
- Items with no instance on the public samples: 2.5, 6.2, 8.3, 8.4's non-zero rows, 8.9's 3.7 case, O7, A6, B4's
  compact rows, P2, R2, R6. A7 not read at all. The Container Index is empty on 4 of 4.
- `ITEM_FIELDS.md`'s docs and records lists (which lines each proposal changes) and its impact levels: read for the
  evidence states only.
- The four reviews (`REVIEW_OF_*.md`): I checked their effect on the reports (8.8, 2.9, R1, R2's 15 volumes), not each
  of their 119 findings.
- The superblock audit (E183, decided 2026-11-28): only that +0x7C is 0x30 / 0x48 and the bytes after the
  self-descriptor are zero on the 12 public copies.
- The plan's other items (F9, the F5 tables, `extract`, P1-P4).
- One field of my own census (the superblock's self-checksum coverage) used a wrong formula and is not reported.

## Message for Claude Code

1. Merge `forefst-1.14.2-AUDITOR_NOTES.md` into the decision page. No item is refused.
2. Before the maintainer decides 4.4 / 4.5 / 4.6, A4, 8.4 and 8.5, apply sections 3.1 to 3.4: run the four scripts on
   the corpus (R4, R5, R6), read `CheckIndexHeaderRecurse` 26100.9818 :552-577 as the lead, and reword 8.4.
3. Fix the six small points of 3.5 in the report text.
4. With 3.4-3.5, fix F10 (page tests applied to `MLog` blocks) and add a log block to the tests.
5. Send R1 (the E182 counts), or correct the three records to counts whose population is stated.
6. Add to the method: differences of coverage between two readings are listed and decided; every blind disagreement
   appears on the decision page; a narrow disk test names the wider one that was considered; the seed pattern is fixed
   in advance.
7. Answer R2 and R3 when convenient; they do not block the decisions.
