# Answers to the auditor's check of our answers (round 2, 2026-11-29 evening)

Your file: `round2/forefst-1.14.2-answers-check.md` (sha256 31c8afec...dfdab0), with `round2/auditor_scripts_1.14.2_1.zip`
(your `keybase2.py`, read before it was run: it reads the image through `mywalk.py` only). Measured 2026-11-29 by the
lead, one image process at a time, dev set first; the corpus = `corpus.lst` (129 images: 120 verified volumes, 4 relaxed
captures, 5 not ReFS). Every figure below has its script and output in the package (paths relative to
`analysis/reports/v1.14.2/`). The decision page carries your words on the items your findings made and your round-2
verdicts (`decision_report/AUDITOR_ROUND2.md`).

## 1. Your section 3.1 / message point 1: the pages below embedded inner nodes

**They were not in our censuses.** `census/rawwalk.py`'s `walk()` follows the 13 roots and the Object Table's rows only,
as you found. They are now measured apart, by `census/embedded_child_census.py` (notes and figures:
`census/embedded_child/NOTES.md`; corpus run 19:25:05-19:36:10Z; public samples `census/public_samples/round2/`):

- On the public samples: 3 embedded inner nodes, 31 pages, 108 + 27 + 30 rows, the descriptors 3 of 3 -- your figures;
  with the pages below included, our embedded counts equal yours: 6,053 nodes, 2,189 with bit 0x8, 5,444 keyed entries
  (on the walked pages alone 6,051 / 2,187 / 5,431: the 2 nodes and 13 entries are in the rows of the pages below). This
  also settles your section 5 doubt about our embedded-node definition: the counts agree on the samples.
- On the corpus: **2,627 embedded inner nodes and 2,655 pages below**, none reached by the walk, none twice. Every page-
  and node-header prediction holds on 2,655 of 2,655 (the header bytes, the slots, the signature, the clock, u32 +0x50 = 8,
  the validator, count = array / 4, leaf iff level 0, level = the parent's - 1, +0x0E and +0x24 zero, bit 0x2 clear, bit
  0x4 = the root's), except two, both explained:
  - **+0x48 (the table id) on 6 pages**: all on `win10refs2tspecials` (3.4), the pages below six files' attribute tables,
    each the OID of the file's **home** directory -- the files were moved (the tool's `files` HomeOID = the page's +0x48 on
    6 of 6). A new decision item, 3.7.
  - **The embedded descriptor's +0x20 one higher on 73** (schema 0x1A0, all on volumes formatted at 3.4): the floor of
    17134's row delete (item R6), 73 tables more.
- **Key base**: 45 pages with bit 0x8, 2,343 of 2,343 keyed entries; 139 embedded nodes in those pages' rows, 7,825 of
  7,825. **4.2 (your rounding)**: +0x08 = the gap + the bytes the removed rows give back on 2,655 of 2,655 -- the stored size,
  or for a header-less row (flag 0x40) its u16 size rounded up to 8, as `MarkIndexEntryDeleted` does (1 page needs the
  rounding); the rule is now stated with the driver's two cases. **5.1**: +0x18 = the pages below on 2,615 of 2,615
  embedded descriptors.
- **New, D.1**: 12 child references carry type 2, length 8 and a digest of zeros (4 tables of `win1122h2test`, 3.9, in its
  three captures); their pages are the object's own leaf pages. The master's "0 references carrying no digest" measured
  pages' inner rows only. A new decision item, 7.1. The witness pack adds: the embedded descriptors of these 12 tables
  hold +0x18 = 0 and +0x20 = 0 over pages that hold rows -- counts and digest both unset (`witness_round2/`).

The items whose "N of N pages" counts the walk alone gives now say so beside the count, and give the pages below where
they were measured (3.1, 3.3, 4.1, 4.2, 4.3, 4.4, 4.5, 4.7, 5.1).

## 2. Section 3.2 / point 2: the inner node's last entry in both directions

Item 4.7 now gives the table you asked for, pages and embedded roots, flagged and unflagged (corpus; the verified
volumes): 0 occurs **only on root nodes, and only on volumes at 3.10 or later** -- upgraded ones included (21 root pages of the
four upgraded volumes hold 0, the roots they kept 0xFFFF); a root does not always hold it
-- the 135 flagged roots on 3.14 hold 0xFFFF (77 with bit 0x8, 58 without), the roots four volumes kept from 3.4 / 3.9
hold 0xFFFF, and the embedded roots of schema 0x1E0 on natively formatted 3.14 volumes hold 0 on 12 (one volume) and
0xFFFF on 83 (ten). **The writer of the 0 is found**: `PushIndexRoot` writes the new root's one entry inline with upper
u16 0 (26100.9818 refs.decomp.c :222871, no version test; found by an independent second reading and read again by the
lead); on a table flagged 0x2 the key-index maintenance rewrites that entry 0xFFFF (`PopulateKeyIndex` :222636-222639,
`UpdateBucketRangeInsert` :11602-11605), which explains your 6 flagged roots with flags 0x07; 17134 inserts the new
root's entry through its insert method (refs_win10.decomp.c :67202-67219, the upper u16 there not traced). For your 2
unflagged embedded roots (schema 0x1E0, 0xFFFF): the same class as our 83; which path made them is not read. The proposed
docs text (item 4.7 (a)) replaces the "version marker" paragraph with the rule in both directions (no counts on the site,
the maintainer's rule); the docs themselves are not changed before the maintainer decides.

## 3. Section 3.3 / point 3: R3

Item 9.1 now says what is established: the 28,404 blocks read as zeros in the four captures; whether the volume held
zeros there or the capture did not store them is not known. The proposed Known-issue sentence and the proposed docstring
(item 9.1) say the first only.

## 4. Section 3.4 / point 4

1. **8.5** rests on the allocator test (696,446 of 696,446 in root 7); root 8 has its own sentence (135 rows on the three
   upgraded volumes carry neither bit); the damaged captures are counted apart and named (0xC2-0xC5). The consolidation
   added: the readers of 0x0001 / 0x0200 (two readings: `SetContainerRangeValid`, `PersistContainerCacheWorker`, the two
   delete-queue paths), and a bit with no master row, 0x0100 (`SetContainerStationaryForChecksumMismatch`, set when a
   rotation's data fails the row's checksums and a repair does not cure it; 0 corpus rows).
2. **A4** says "entries" for what is stored. "Storage tier" enters the proposed master text only now that it is read
   twice: an independent second reading of the load found the same recomputation (`GetStorageTierForRange`, 26100.9818
   :208155). The consolidation decoded a and c from the zone creator (`CreateForFormat`, read twice; the second reading
   also found the other creators, `ExtendSingleTier`, `Refresh`, `UpgradeFromPreRS3`): c is the zone's allocation type (the
   function that selects zones by it types it `_EmsAllocationType`), a how the zone shares its range (0 alone, 1 the two
   types on one range, 2 a second zone on a range another zone holds: type 1 on a type-2 zone's range, or type 2 on a
   one-zone volume with a volume flag); the corpus's three forms are its outputs.
3. **DA1**: the faulty loop (a data extent read from the start of its cluster) is `postpub_1141/data50_rawscan.py`'s only
   (a search of `analysis/reports` and `analysis/tools`: the line occurs in it and in its corrected copy alone; the tool's
   hole functions measure holes in a byte range and read no page); its figures reached only DA1's records -- dev
   `DATA.md` :203 and its site copy, master :1506, errata :3961, register MD_DATA_RA_011 -- none published.
4. **Method point 5**: the 12 quotes at other lines are re-pointed, each read at its export line, in a dated table appended
   to `audit_node_second_reading/INDEPENDENT_READING_NODE_ROOT.md`; the items resting on them: 3.2, 4.4-4.7.
5. **E84 / GN_TREE_RP_002** is now a decision of its own: item 4.7 (b).
6. Noted.

## 5. Your section 4: the items you list

- **8.4** (not answered before): the reader is now read twice. `RotateContainers` copies the row's 16·k bytes from value
  +0x50 into the buffer it then gives `ValidateContainerRotationBuffer` with the rotation's data (26100.9818 :230395-230398,
  :230478): the units are the expected checksums of a container's data, checked when it is rotated. An independent second
  reading had found that the validator itself reads no row; read through its caller, both readings agree.
- **The six small corrections of your section 3.5** were applied in round 1: 2.4 ("bytes 3 to N - 1, N the u16 at +0x14"),
  3.2 (the builds read named, 26100.9444 read again), 5.2 (now further: +0x06 is the table schema's u32[8], stamped when
  the root is made -- 17134 `CreateIndexRoot`, read twice -- equal to it on 89,337 of 89,337 root pages), 8.7 (:32199, the
  u64 store), R7 (the second store, 0x14028fda4 / 0x14028d83c, from [rsp+0x96]), B5 (settled: E150's census counts the
  compact rows' single u16).

## 6. Point 5: what the package now carries for you

`audit_node_header/KEYBASE_READING.md`, `audit_allocator/ZONE_ENTRIES_READING.md`, `census/embedded_node_census.py` and
`census/embedded_child_census.py` with their outputs on the four public samples (`census/public_samples/round2/`), the
decision items 3.6, 9.1, DA1 and the reworded 4.4-4.8, 8.4, 8.5, A4 (the page and its sources), the consolidation
(`consolidation/`: the lead's readings, five independent second readings, each compared line by line with the lead's), the
new table audits (`audit_system_tables/`), and a witness pack of the bytes the corpus-only claims rest on (`witness_round2/`).

## 7. Beyond your points (the consolidation the maintainer asked for)

Every "Consolidate" and "Analyse deeper" item was taken to its named step; the page gives each new state. Where the next
step needed only what we hold, it was taken (except three static steps not yet read: 7.1's setters of the check bit and
its repair read, 8.3's cache write-back; 5.1's second reading of 17134 was made and agrees): 3.7's cause read on 17134 (`RefsMoveFile` -> `CmsEmbeddedComposite::Reparent`
moves the row's bytes and writes none of the pages below; the lead and an independent second reading, which also read
26100.9818 -- the same, but for a root push-down -- and where a written page takes its id: the table that holds it); 7.1's reference validator and page read on 26100.9818 (the
validator tests the reference's and the digest's bounds; the page read, when it checks, requires the volume's checksum
type and length and verifies the stored digest, with no match-all value of 0 -- so the digest test fails on these
references, and the read then tries a repair read, `SmartIoReadAndRepair`, not followed; which reads skip the check was
not followed); 8.3's in-memory setter of 0x4000
(`MarkContainerFullyAllocatedIfNeeded`); 4.8's two controls and (b)'s measurement (below). Items that
cannot be settled with what we hold say so and propose the step: a lab (2.5, P2, R6, 8.3's upgrade lab, 3.7's move on
3.14), a driver not held (8.9, O7: the 21H2 / 22H2 / 23H2 refs.sys, which write 3.7, 3.9 and 3.10; 7.1: the 3.9 driver).
Notable results besides the above: 6.4 (the checkpoint's +0x50 / +0x52 are the version the volume was formatted at;
refs.sys reads them, `FormattedSinceVersion`, and does not write them -- read twice on 26100.9818, once on 17134 and
Insider 29574; the format path, outside refs.sys, not read); 4.8 measured on the
corpus (10 deleted remnants whose extent map the tool does not recover, while their index words read as key distances
tile the allocation; on 78,825 header-valid decodes a tiling distance reading equals the header's map on 77,075 of
77,075, 63,084 of them multi-run, never a different map; (b): the salvage scan skips 570 listed entries of leaf roots --
566 are entry words 0 that name no row, 4 are rows on one volume hidden by a trailing zero word); A7 read twice (Insider's repair of an inconsistent row).

## 8. The new table audits (the tables the maintainer moved into 1.14.2)

`audit_system_tables/AUDIT_SYSTEM_TABLES.md` (the census `census/system_tables_census.py`, corpus 20:20:54-20:30:42Z; the
readings: two independent second readings compared with the lead's, `consolidation/second_reading_volinfo_upcase/`,
`consolidation/second_reading_logfile_trash_heat_sd/`). The docs' and master's tables were found again (the Upcase
content one SHA-256 on 248 of 248 copies; the heat rows; the Logfile row; the pairs equal on 124 of 124). New:

- **Volume Information**, the 0x520 value byte by byte on 124 volumes: +0xB0 is the volume's checksum type, written when a
  mount rewrites the version -- 2 on exactly the 4 upgraded volumes, 0 on 120; +0x84 is a flags word (its setters and
  readers read twice) -- 0x180 on every volume formatted at 3.4, 3.7 or 3.9, 0 from 3.10; the verify block is the value
  as the last writable mount found it (`RefsMountVolume`: `InitializeVolumeInfoTable`, `InitializeVerifyBlock`, then
  `SetVolumeMounted`), which explains the docs' 35 blocks that differ from the row (34 with no driver stamp and bit 0x4,
  1 with the previous driver's stamp); its reader is the scrub (`RefsScrubVerifyBlock`); the zero ranges and +0x98 (read
  at mount, written by nothing read, 0 on 124 of 124) now have rows.
- **Logfile Information**: two rows, the table's name (key 0) and the location (key 1) -- the master listed one.
- **Upcase**: the driver builds a 65,536-entry array whatever the table holds on 26100.9818 and Insider 29574 (17134
  sizes it by the count; the 17134 / Insider difference one reading).
- **Security** (SD1): the wrapper's writer read twice (`GetSharedSecurityFromDescriptorUnsafe`: the hash a rotate-left-3
  and add over the descriptor's u32 words; the value {hash, index, length, descriptor}).
- **Container Index**: empty on every volume; the tool reads no row of it.
- **The blind 10 %** (seed `<table>-blind-2026-11-29`, 2 fields per table, rows of four volumes): 1 disagreement of 11
  fields tested -- the Logfile row's +0x18, read by the blind reader as a log block number through an in-memory
  structure's offsets; decided for the records (control copy 0's LCN) by the driver and the disk: on
  `win11refstestmftecmd` the clusters the row names, 0x18000 and 0x18001 (image offsets 0x19000000, 0x19001000), each
  begin with an "MLog" control page (the bytes: `witness_round2/win11refstestmftecmd_mlog_control.txt`). One field was not tested: the input lacked Upcase key 0's row (our input's defect).
  Table and verdicts: `audit_system_tables/AUDIT_SYSTEM_TABLES.md`; the page carries the disagreement (LF).
