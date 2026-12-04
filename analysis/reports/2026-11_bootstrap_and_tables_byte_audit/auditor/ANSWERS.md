# Answers to the auditor's review of 2026-11-29 (requests R1-R7, findings F10 / F11)

Measured 2026-11-29 by the lead, one image process at a time: R4-R7 on the corpus (`corpus.lst`, 129 images: 120
verified volumes, 4 relaxed captures, 5 not ReFS) with our walker; R1 on the four public samples with our raw page scan;
R2 and R3 on the images you named. Every census was tried on the development set first. The decision page shows
the consequences item by item (`../../decision_report/`).

## The scripts

`auditor_scripts_1.14.2/` was run unchanged on the 17 development-set images (`run_auditor_scripts.sh`,
`devset_runs/`, 14:24:11-14:33:33Z). On our copies of the four public samples, `x18base.py`, `ctflags.py` and
`ctflags3.py` print your outputs line for line (`compare_auditor_outputs.py`: 12 of 12 blocks equal); `wit.py` finds the
127 witness SHA-256 (`devset_runs/wit.txt`). `load()` stops on the 3.4, 3.7, 3.9 and also the 3.10 development volume
(`win1123h2test`: its checkpoint does not use the root-table form) -- so our own walker (`../../census/rawwalk.py`)
gives the corpus figures below. In `x18base.py` the loop takes the last entry of an inner node, which the driver leaves
out (`CheckIndexHeaderRecurse` 26100.8115 :710-721: on an inner node the loop runs to count - 1, and the last row must
carry flag 0x2); the 2 "failing" rows of your output are those entries, and they hold 0xFFFF as the driver requires.

## R5 (3.1): the key base on the corpus

`../../census/node_keybase_census.py`, `../../census/keybase/keybase_corpus_summary.txt` (13:31:31-13:42:07Z). The 120
verified volumes, 163,790 pages:

- 1,583 pages with bit 0x8, all with bit 0x4: the driver's test holds on 1,583 of 1,583 -- 5,139 of 5,139 keyed rows,
  the last entry of the 80 inner pages 0xFFFF. By format: 3.14 1,519 pages (4,965 rows), 3.4 52 (156), the hand-edited
  3.15 / 6.66 captures 12 (18); no page with bit 0x8 on the 5 volumes at 3.7, 3.9, 3.10. +0x18 = the smallest key - 1
  on 1,401, lower on 78; 0 on 104 (the "bit 0x8 alone" pages: a base of 0, a key 0 on each).
- The 11 "+0x18 alone" pages: allocator leaves (schema 0xE010) on 3.4 (5), 3.9 (4), 3.10 (2) volumes; upper halves
  0xFFFF but four entries of one 3.4 page (`win10refs2tspecials` root 2), which hold distances from that page's +0x18.
  Their keys are not all within 0xFFFF of +0x18. Listed with their halves in the summary.
- Without bit 0x8: 0xFFFF on every entry of the unflagged tables but an inner node's last; on the flagged tables 434
  entries of 99 pages keep distances from one base each (98 on 3.14 with +0x18 = 0: 94 an earlier base, 4 a base of 0;
  1 on a 3.4 page that kept its +0x18).
- Embedded nodes (tables in row values of 0x50 bytes or more, `../../census/embedded_node_census.py`): 974,471 nodes;
  bit 0x4 exactly on the flagged schemas 0x1A0 and 0x200; bit 0x8 on 155,679 (schema 0x200, all on 3.14): 356,924 of 356,924 keyed entries.
- An inner node's last entry (`../../census/node_inner_last_census.py`, and the embedded census): 0 only on a tree's
  root node -- a root page (2,865 of 2,865 zeros) or an embedded table's root (528 of 528) -- of a volume at 3.10 or
  later, 0xFFFF everywhere else -- so the docs' "version marker" is a rule of the node's place and the volume's format.
- The extent maps' index word (master :1217-1221, E151) is the same field: on an extent-map node with bit 0x8 it is the
  row's file VCN minus +0x18 (the VCN itself on 155,575 of the 155,679, whose +0x18 is 0), 0xFFFF without the bit; so
  E84's refutation of GN_TREE_RP_002 holds for the page-level slots it measured, not for these nodes.
- The 4 relaxed captures: 216 pages, 640 of 640 rows.

The lead's reading of the checker (three builds) and of the writers (26100.9818): `../../audit_node_header/KEYBASE_READING.md`.
The writers keep bit 0x8 while every key satisfies key - (+0x18) < 0xfffe and clear it (with +0x18 = 0) otherwise, leaving
the entries' distances in place.

## R6 (3.4): the container flags against the allocators

`../../census/container_alloc_census.py` (your two tests on our walker), `../../census/container_alloc/ca_corpus_summary.txt`
(13:43:25-13:59:11Z):

- 0x2000 / 0x4000 against the Medium allocator, the 111 verified volumes at 3.7 or later: 696,446 of 696,446 rows of
  root 7; in root 8 all but 135 rows, which carry neither bit -- all on the three volumes upgraded from 3.4. No 3.4
  volume carries either bit. The relaxed captures: 4,000 of the 4,016 rows testable in each root (60,752 per root not testable); 4 containers (0xC2-0xC5) flagged 0x2000 in
  both copies with 2,840 to 16,376 of 16,384 clusters allocated.
- Root 7, the rows whose real range the Medium allocator covers (every row on 3.7 and later, all but 286 on 3.4):
  0x0200 on exactly the containers a Container allocator row covers (2,405 of 2,405, none other); 0x0001 on every
  container a Small allocator row covers (374 of 374) and on 975 others.

## R2 (8.5): `labM_after_rebuilt`

`../../census/container_count_vs_alloc.py`, `../../census/container_alloc/r2_labM_after_rebuilt.txt` (both copies'
rows whole): container 0x3 carries 0x4000 with 16,384 of 16,384 clusters allocated (one compact Medium row, free 0) and a
stored count of 12; container 0x11 carries neither bit with 633 of 16,384 allocated (a bitmap row) and a stored count of
0. Root 7 and root 8 hold the same bytes for both. The flags agree with the allocator; the stored count is what
disagrees. Your `ctflags.py` on that image (`devset_runs/ctflags.txt`): root 7 31 of 31 agree; root 8 6 agree, and 25
carry neither bit -- as our census finds.

## R4 (A4): the Medium summary's entries

`../../census/allocator_zone_entries_census.py`, `../../census/allocator/zone_entries_corpus_summary.txt`: the entries
of every volume, the 14 with four entries in full (10 verified, the 4 relaxed captures) and one volume of each two-entry
form. Three forms: (0,2,1) (1,2,1) on 98 volumes; (0,2,1) (0,2,2) on the 12 formatted at 3.4 (9, and 3 upgraded from
3.4); four entries, the last two one range as (0,2,2) and (2,2,1), on 14. From 0 to the volume's end, sorted by start, on
124 of 124. The driver (`../../audit_allocator/ZONE_ENTRIES_READING.md`, 26100.9818, one reading): b is replaced at load
by the range's storage tier (`GetStorageTierForRange`); an entry with a = 1 loads as two zones on one range (c = 1, c =
2), and the store folds them back into one entry; zones of one start are ordered by (tier, a, c). a and c not decoded.

## R7 (5.2): +0x06 by schema

`../../census/table_root_x06_census.py`, `../../census/table_root/x06_corpus_summary.txt`: a constant per schema on
89,337 of 89,337 root pages -- 1 on 0x130-0x160 (87,067), 0xE010 on 0xE010 (360), 0 on every other schema (1,910).

## R3 (F7): the log blocks of `win11refs2tmillionsofactions`

`../../census/log_block_holes.py`, `../../census/mlog_holes/r3_holes.jsonl`: of blocks 0x31c1-0xa0b4 (data area from LCN
0x8000), 28,404 of 28,404 lie in holes of the image file on all four captures; no data extent meets the range. Our
copies were made with `cp --sparse=always` (2026-10-14), which stores written zeros as holes; the check of 2026-09-26,
on the files before that copy, found the same non-hole ranges on all four (`../../../_runlogs/f5_verify_2026-09-26.txt`
:1212-1216). The golden: the four captures' `mlog` and `timeline` rows are exit 2
in the 1.14.1 golden already (another reason), so their exit codes do not move; the new statement is accounted at the
gate (decision item 9.1), and the Known issue gains one sentence.

## R1 / F11: the E182 counts

Our scan (`../../postpub_1141/data50_rawscan.py`): every cluster-aligned MSB+ page of the image file, holes skipped
(`SEEK_DATA`); a copy is your signature (u32 0x80000002 at value - 0x20, u16 0x80 at value - 0x1C, the value starting
`88 00 00 00 28 00 01 00`); "listed" when it lies in a row its page's key index lists. It read 176 of the 191 pages of
`wininsiderrefs8gtest2` twice: each data extent was started at the start of its cluster, so on 64 KiB clusters a page
holding a hole was met again from its next data extent. Read once each (`data50_rawscan_v2.py`,
`data50_rawscan_v2.jsonl`), per sample -- pages, matches, fragments, listed, unlisted 0 (sizes zero), unlisted 1:

| Sample | Pages | Matches | Fragments | Listed | Unlisted, 0 | Unlisted, 1 |
|---|---:|---:|---:|---:|---:|---:|
| win11refstestmftecmd | 702 | 3,131 | 4 | 1,516 | 611 (608) | 1,000 |
| win11refs2tspecials | 1,451 | 2,709 | 4 | 1,243 | 631 (625) | 831 |
| win11refs2tsnapshots | 1,144 | 1,326 | 0 | 730 | 266 (266) | 330 |
| wininsiderrefs8gtest2 | 191 | 1,014 | 0 | 444 | 570 (570) | 0 |
| Total | 3,488 | 8,180 | 8 | 3,933 | 2,078 (2,069) | 2,161 |

Your figures, on every count. Your `ctflags3.py` finds the same 191 pages on our copy of the image. The records that
carry the old counts (errata E182's amendment, master :1506, register MD_DATA_RA_011, `DATA.md` :203) are decision
item DA1.

## F10: `integrity --scan-range` on log blocks

Reproduced on published 1.14.1 and dev 1.14.2 (`win11refstestmftecmd`, LCNs 0x8001-0x8002: 4 warnings, exit 2; a tree
page, exit 0). The default `integrity` checks the pages the trees reach, which are not log blocks. Decision item 3.6.

## The method

Your seven points are in `../../BOOTSTRAP_AUDIT_METHOD.md` section 9 as proposals. Point 5's check is run once:
`../../decision_report/check_reading_citations.py` (the quote matched across the export's lines: 27 quoted lines, all in
one reading -- 15 at the cited line, 12 at other lines; the citations that quote nothing are not checked, and no range
test was run); point 6's list is on the decision page ("Every blind result").
