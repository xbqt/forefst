# The byte-range audits -- method (validated by the auditor 2026-11-28 with six changes, adopted the same day; nothing run yet)

One method for the three byte audits: **1.14.2** the bootstrap structures, **1.14.3** the global tables and the
per-object records, **1.14.4** the MLog and the USN journal (PLAN_1.14.1 sections 4.3-4.5). The file keeps its first
name so the references to it stay valid.

The maintainer's words: "Ok to check every field, each byte ranges of bootstrap structure ... Complete that with static
analysis and double check everything, don't introduce any error. Don't do assumption, proof everything. Work with the
highest precision and quality for that." (2026-11-27); "You must use a method to validate one time for all all
structure, object information, byte meanings, etc. ... If something new is not sure, we don't do assumptions, we mark it
as not sure or we don't give the information." (2026-11-28); "i think we have a very good knowledge of refs and i only
ask to verify again, validate elements, go deeper for some but i never ask that our current knowledge is not already
confirmed or has a high level quality. That is very important." (2026-11-28).

## 1. Purpose

The knowledge in the master and the register is confirmed. These audits **verify it again, byte by byte, with one
method**, go deeper where a field's meaning is open, and cover the bytes that have no row yet. The structures were
studied question by question; a byte-by-byte pass is what can reach a byte nobody wrote a row for (the superblock's
0x80-0xBF has none, section 8).

The register keeps its status words (CONFIRMED and the others). The audit adds its evidence beside each row; it does not
introduce a new status scale.

The goal (the maintainer, 2026-11-28): "The goal is not to break anything and introduce problem, the goal is to validate,
add new proof, consolidate knowledge and maybe correct some elements." So: confirmed content is not reworded; a record
or a page changes only where a measurement or the code shows it wrong; a record states what the code or the bytes show
and no more (no label taken from a function's name); no analysis beyond what a row needs.

## 2. Scope

| Release | Structures | Copies / instances read on each image |
|---|---|---|
| 1.14.2 | boot sector (primary and the backup at the volume's last sector); common page header; B+-tree node header (`_SmsIndexHeader`); table root (`_SmsIndexRoot`, page and embedded); superblock (3 copies); checkpoint (2 copies); root references (48 / 72 / 104 bytes); **the Container Table rows** (recommended here: no other table can be read before them) | every copy, every metadata page reached |
| 1.14.3 | the global tables (Object Table, Schema Table, Parent-Child, allocators, Block Refcount, Integrity State, Container Index, upcase, security, reparse index, trash, volume information, heat table); if the size allows, the per-object records (row header, type-0x10 value, name rows and index entries, resident and moved records, extent entries, FileId rows, `$SI`, `$DATA` in both forms, named streams and snapshots, `$OBJ_LINK`, `$EA`, `$EFS`, `$REPARSE`, compression, backings) | every row of every table |
| 1.14.4 | MLog: control record, record header, entry header, redo block, redo record, and the value layout of each redo opcode (44 values on 3.14, 29 on 3.4), with what `mlog` shows the user; USN: the v3 record, `$J`, `$Max`, the checkpoint's journal cursor, with what `usn` shows | every record |

Focus: 3.14 (26100.x and Insider). Older formats are recorded where the corpus and the 17134 driver allow; they do not
hold a 3.14 result back.

## 3. The field registry: one row per byte range

One machine-readable file per structure (`registry/<structure>.tsv`), one row per byte range, the single place a field
is decided. Columns:

| Column | Content |
|---|---|
| offset, size, variant | the byte range; `variant` names the layout when there is more than one (e.g. the checkpoint's root-offset table with and without flag 0x0200) |
| name, meaning | as the master states it; for a part not decoded, "not decoded" |
| register status | the register's word, unchanged |
| driver | build, function, line, the quoted line; on 17134, 26100.8115, 26100.9818, Insider 29574 at least, and each other build held where the code differs |
| disk | the census script, its output file, its **population** (every copy of a fixed structure; for rows: indexed rows only, or also rows no longer indexed and pages no longer referenced -- where two populations differ, both distributions), the counts (every value, every copy, split by format, cluster size, checksum type, volume state); **"constant on the corpus"** when the field takes one value everywhere: then the disk does not confirm its meaning, which rests on the driver alone |
| witness | image, absolute offset, bytes (a public sample when one holds it) |
| tool | the (offset, size) ranges forefst reads, from a recorded map (step 5), and how it labels them |
| why-known | "yes", or "not known" for an observed fact whose reason is not known (wording rule, section 6) |

The first fill is generated from the master's tables and the register (mechanical); the audit then re-checks each row
instead of re-deriving it.

## 3b. Two shared inputs, built once at the start of 1.14.2 (the maintainer, 2026-11-28)

- **The driver export.** From the mass decompilations, each function an audit cites, for every held build, one file
  per function per build, normalised (addresses and Ghidra labels stripped) so builds compare by diff; a table of which
  builds hold identical code per function; the per-structure list of readers and writers as the readings are made.
  Every registry row cites lines in it, and check 2 of section 5 re-finds them there. It reads no image.
- **The development set.** About 15-20 corpus images, each case once (format, cluster size, checksum, volume state,
  damage, the rare features), chosen from `test_images.tsv` without reading an image. Every census script and every
  tool change runs on it first; the final figures come from the whole corpus (census) or the full gate (tool change).
  It is never cited as evidence.

## 4. Five steps per structure

1. **Byte map.** Every byte of the structure's extent belongs to exactly one row per variant (a field, or a named range
   such as "unused"); the generator fails on a gap or an overlap. The extent itself is proven (the driver's read or write
   length, and on disk).
2. **The driver.** Every row's cited lines found again in the decompilation; every reader and writer found for rows that
   have none, with the quoted line. A row no build reads or writes is recorded so ("no reader found in the builds
   read"), never given a meaning.
3. **The disk.** The full value distribution of every row over every copy on every corpus image (`corpus.lst`, the two
   images the maintainer named left out), not only the copy the tool chooses, for a stated population (section 3). The
   bootstrap structures are located from raw bytes (fixed positions, or the positions their own fields give), not
   through the tool's `bootstrap` / `walk_bplus`, so an error in the tool's parser cannot hide in the census.
4. **Predictions that can fail.** Where the driver gives a meaning, a test on the bytes (a checksum recomputed, an LCN
   that must hold a given signature, a count that must equal a walked count, two copies that must agree), with the
   counterexamples listed in full.
5. **The tool, by measurement.** The structure's buffer is wrapped while the tool runs and every (offset, size) it
   reads is logged; the map is compared with the registry both ways: bytes the tool reads that the registry calls "not
   decoded", and fields the registry gives a meaning that the tool never reads. Every difference is a tool finding.

## 5. The checks (run by the gate, each kind first run against a planted wrong value, which must FAIL)

1. Byte coverage: no gap, no overlap, per variant.
2. Every quoted driver line is found again in that build's decompilation.
3. Every witness is read back from its image.
4. Every field table on a page and in the master equals the registry (offset, size, name, meaning).
5. The tool's labels match the registry.
6. **No corrected error comes back:** no registry row, page or tool label matches an erratum's old reading or a
   retired-claims row (gate 7j).
7. The planted-error runs of 1-6 are kept, so a check that stops failing on its planted error fails the gate.

## 6. Rules for each result

- **Records first.** Before a result is called new or a record is called wrong: the errata on the element, **and the
  report each of those errata cites for it** (the earlier context), the register and its history, the D14 grades, the
  reports, then the driver.
- **A negative statement** ("never set", "0 on every record", "no reader found") names how many cases could have shown
  the opposite (e.g. "on the 130 sparse files read"), or says "not testable on the corpus".
- **Not sure** (for NEW elements; existing knowledge keeps its status and its wording). A meaning without proof is not
  given: the row says "not decoded". A new observed fact whose reason is not known is given as observed, with "why: not
  known" (example: the driver sets bit 29 of the `$DATA` payload from the
  fourth argument of the function the PDB names `RefsChangeStreamSparsenessAndBlob`; the PDB gives no parameter names,
  so "Blob" is the function's name only -- given once every caller has been read to show the bit can be set, with
  "what it marks: not known").
- **3.14 first**: a row is decided on 3.14; older formats are added where the data allows.
- **A correction** = an erratum (it cites its report), the master cites the erratum, the pages state the corrected value
  only, a retired-claims row with a canary for the old reading. Never a silent change.
- **Double readings.** Each new driver reading is done twice: by the lead, and independently (a fresh agent given only
  the function names and the question, not the expected answer -- the "don't prime" rule of E49; or a second build
  where the code is byte-identical).
- Every figure from a kept, re-runnable script with its output file. Every census script takes the image and the
  tool directory as arguments (no path written into it), and the package carries its output on the four public
  samples, so the auditor can run it and compare.
- **Records after the second reading.** The master, the register and an erratum are written only after the second
  (independent) driver reading has returned and agrees; before that, the result lives in the audit's working file.

## 7. Validation by the auditor

Validated on 2026-11-28 (`auditor/forefst-1.14.1-postpub-check.md` section 3.3: "The method is sound ... I would start
1.14.2 with it"), with six changes, all adopted: the census population (section 3), negative statements with their
denominator (section 6), "constant on the corpus" (section 3), the bootstrap structures located from raw bytes (step 3),
step 5 by measurement (step 5), and the method's own error rate: **a seeded 10 % of the rows of each audit re-derived
blind** by a fresh agent given the bytes and the driver functions but not the registry's meaning; the disagreement
rate is reported with each audit. The bytes given are each copy's whole structure (at least every field the row's
position depends on), not the row's bytes alone: the superblock's first blind run gave the three rows' bytes only, and
the descriptor row could not be placed without +0x78 (2026-11-28, `audit_supb/WORKING.md`). Two points of procedure, adopted: records after the second reading (section 6);
scripts that take their paths as arguments, with their output on the four public samples (section 6). The package
also carries the driver export (section 3b), so the auditor can re-read the cited lines.

The auditor reviews each audit's results (after 1.14.2, 1.14.3 and 1.14.4). The docs are checked and updated after each
audit.

## 8. Size, quick wins, estimate

**Measured on the master (2026-11-28, `master_coverage_first_parse.py A.1 A.2 A.2a A.2b A.3 A.4 D.1`, a first parse of
its tables; to be replaced by the generator of step 1):** bytes with no row in the bootstrap tables: the superblock's 0x80-0xBF (64 bytes), the node
header's 0x0E-0x0F (2 bytes), and the rest of each one-cluster structure after its table's last row (the superblock after 0xD0, the checkpoint after
0xAC), where the self-descriptors, the root references and the optional areas are described in prose or in another
section, not as rows. The master's table rows per area
(they include some bit and value tables, not only byte ranges): bootstrap A.1-A.4 140, page reference D.1 21; global
tables B.1-B.6 116; per-object records C.0-C.12 266; MLog E.1-E.4 57; USN C.13 and its two tables 50.

**Quick wins** (none removes a check; they are how the steps are done): (1) the byte-coverage check runs on the master in seconds, reads no image, and shows where the new work
is; (2) the registry's first fill is generated from the master and the register, so confirmed rows are re-checked by
script, not re-derived; (3) one census script per structure reads all its rows at once (a corpus census takes minutes:
the reverse-index census of 2026-11-21 read 124 volumes in 5 minutes; the `$DATA` census of 2026-11-27, every `$DATA` row
of every file record on the 129 images, under 8 minutes, script saved 18:05:43Z, output complete 18:13:09Z), so the
final figures come from the whole corpus, as the current statements do; a small development set (every case once) is
used to try a census script before its full run; (4) the driver-line check is a script; (5) where
two builds' code is byte-identical, the second reading is a diff; (6) doc-only and record-only corrections are batched
into the next release's gate.

**Estimate (working days like 2026-11-27; to be revised after the superblock, the first structure, which gives a
measured rate):** 1.14.2 4-6 days; 1.14.3 6-8 (global tables 3-4, records 3-4); 1.14.4 4-6; the register audit 2-3; the
technical code review 3-5. About 19-28 working days before the second blind audit, plus one full gate per release (about
13-14 hours, unattended) and the auditor's reviews. Basis: 1.14.1's work took one day (2026-11-27, 07:41Z-19:25Z, then
the gate); the E182 field (four builds, a corpus census, witnesses, records) took about 1.5 hours from the go-ahead
(16:51Z) to its records (18:27Z). Unknown before the superblock is done: how many rows need a new reading, and how many
corrections appear.

## 9. Proposed changes after the auditor's review of 2026-11-29 (not adopted: the maintainer decides)

From the review's section 4 (`auditor/review_1142/forefst-1.14.2-byte-audit-review.md`), each with what this audit found
when it applied it:

1. **Coverage differences between readings are differences.** Step 2's comparison of the readings lists, besides
   contradictions, every test or writer one reader saw and the other did not, each decided. (4.4: the second reading
   quoted `CheckIndexHeaderRecurse`'s +0x18 test and the blind reader read it as "deltas from +0x18"; the lead's table
   said no validator test existed; they were not reconciled until the auditor's review.)
2. **Every count states its population** -- what was counted (pages walked or scanned, which row frame, which copies),
   on which images -- in every record that carries it. (F11: "2,559 of 4,720" on the four public samples is in four
   records -- errata, master, register, docs -- and the plan, without it.)
3. **Builds as read.** A driver statement names the builds whose lines were read ("26100.9818 and Insider 29574"), or
   the builds whose function is the same code by the export's identity table, never "26100.x" for one build. (3.2, 8.5.)
4. **The widest disk test.** Before a prediction is tested on a narrow population, the audit file asks whether another
   source of the same quantity exists, and uses the widest one. (8.5: the stored count reaches 157 rows on 3 volumes;
   the allocator reaches 696,446 rows on 111.)
5. **Quoted driver lines, checked by script.** Every `build :N` citation in a reading quotes the cited line, and
   `decision_report/check_reading_citations.py` checks each quote against the export (the first run, 2026-11-29,
   `decision_report/reading_citations.txt`, the quote matched across the export's lines: 27 quoted lines, all in one
   reading -- 15 at the cited line, 12 at other lines; the 603 other `build.c:N` citations of the readings, in 18 files,
   and the citations written `Function build :N`, quote nothing, so they cannot be checked this way; a range test
   (does the line lie in the named function) was not run). The 12 were re-pointed by hand, each read at its export line
   (a dated table appended to `audit_node_second_reading/INDEPENDENT_READING_NODE_ROOT.md`; the decision items resting on
   them: 3.2, 4.4-4.7).
6. **Every blind disagreement on the decision page**, also one the disk decided against the blind reader (the table
   root's +0x10: "a location" for the blind reader; the schema id by the disk, 711 of 711 public root pages).
7. **The seed pattern fixed in advance.** Every later blind draw uses the seed `<table>-blind-<date>`: `<table>` the
   basename of the registry table drawn from (`registry/<table>.tsv`, `.first` left out; the 13 draws so far follow it,
   but the superblock's, which used `supb` for `superblock.tsv`), the date the draw's, so a seed cannot be chosen after
   seeing a draw.

## 10. Proposed changes after the auditor's round 2b (2026-11-30; not adopted: the maintainer decides)

From the round-2b review's section 6 (`auditor/review_1142/round2b/forefst-1.14.2-round2b-review.md`); item 7.1 was
withdrawn under it (its 12 "references" were bytes in a node's free area):

8. **A scan is not a walk: every census states "reached through listed rows" or "found by scanning", with a separate
   count for each.** A census that accepts a structure wherever its bytes validate measures images, not the file
   system's state. Applied: the embedded censuses class each node they find (`census/embedded_live.py`: listed, in a
   listed row but not at its value start, in unlisted row bytes, in the free area, in the key index, outside every live
   node), and the decision items give the embedded counts by class (3.7, 4.4, 4.5, 4.7, 5.1).
9. **Locate anomalous bytes before any interpretation.** An anomaly (a value, a reference, a node that no rule
   explains) is first placed in its container -- listed, removed (an unlisted row), slack or free area -- before a driver
   reading, a docs sentence or a tool proposal is written on it. (7.1 went from 12 odd references to two static readings,
   a tool proposal and a docs sentence without the question "are these bytes live?"; the location check takes minutes:
   `consolidation/round2b_answers/f12_locate.py`.)
10. **Observations that contradict a finding are evidence against it.** A measurement reported beside a finding that
    does not fit it (7.1: the tool's full checksum pass passing and reading the four files correctly) is resolved before
    the finding is proposed, not listed next to it.
