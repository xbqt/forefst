# The table root descriptor (`_SmsIndexRoot`): the result of its byte audit (1.14.2, the fifth structure; 2026-11-28)

Method `../BOOTSTRAP_AUDIT_METHOD.md`; the working file `WORKING.md`; the registry `../registry/table_root.tsv` (9 rows).
**No record has been changed**: the proposals are for the review.

## What was verified, and how

| Step | Done | Result |
|---|---|---|
| 1 byte map | `gen_registry.py table_root`: master A.2b | 9 rows, the 0x28 bytes covered |
| 2 driver | `../driver_export/table_root/` and the full decompilations; the lead (the +0x18 counter on 17134 and 26100.9818) and an independent reading (`../audit_node_second_reading/`, Q7-Q9) | the existing statements agree where both read; the second reading did not settle +0x06, +0x18 and +0x20 (its +0x18 reading concerned an in-memory object, which the disk refutes for the on-disk field) |
| 3 disk | `../census/node_census.py`: every tree's root page | verified 89,337 root pages (120 volumes), relaxed 440 |
| 4 predictions | size 0x28; +0x0C = +0x10; +0x14 = the reference's checksum type; +0x20 = the rows walked; +0x18 = the leaf count (the master's reading) | the first three hold on every root page; +0x20 on all but the 3.4 reparse index (the master's caveat); +0x18 fails on the 76 three-level trees, where "the tree's pages - 1" holds (89,337 of 89,337) |
| 5 tool | (the tool reads the descriptor where it reads a table's root: `_root_flag_bit`; its use of +0x08's bits: to read) | -- |
| blind 10 % | rows 0 (+0x00) and 5 (+0x10) by a seed (`BLIND_SEED.txt`), 8 root pages to the end of their node header (`../audit_table_root_blind/`) | +0x00 agrees (the offset of the node header, 8 of 8). **+0x10 disagrees: 1 of 2** -- the blind reader took +0x0C / +0x10 for "the root page's own location, a VCN/LCN pair"; its own cited lines compare both with a field of the table's schema object (`this+0x18`), and the disk refutes a location: on the 89,337 root pages of the corpus census the pair takes 16 values only, 0x130 on 86,467 distinct root pages (the directory tables), the others the registered schema ids (E168) -- one location cannot be shared by 86,467 pages (`../census/node/node_corpus_summary.txt` :7, :22): the registry stands |

## Proposals (current text -> proposed; the evidence; is the code path used)

1. **+0x18 counts the pages below the root** (a correction: an erratum after the review). Master A.2b `0x18 | 8 |
   Extent / leaf-page count | Number of leaf extents/pages the table B+-tree occupies -- 0 for a single-page table, =
   leaf-page count for multi-level`. Proposed: "the tree's page count minus one -- every page below the root: 0 for a
   one-page tree, the leaf count on two levels, the leaves and the inner pages on three". Disk: = pages - 1 on 89,337 of
   89,337 complete trees; the 76 trees with inner pages below the root tell the two readings apart (objects 0x7 and 0x8 (12 each), roots 7 and 8
   (8 each), object 0x763 (3), roots 0 and 5, 7 objects (2 each), roots 2, 4, 6 and 12 objects (1 each); found again by the
   decision report's review, 2026-11-29) (e.g. object 0x7 on win10refsmini: 12 pages, 10 leaves, +0x18 = 11). Driver (the lead; no second reading of
   this point): on 17134 the value comes from the table object's +0x40 (`CopyStateToTreeUpdateGenAndAcquireGeometryLock`
   :82621), raised by a split and a root push, lowered by a merge and a collapse; on 26100.9818 the same events change
   the table object's +0x38 -- the copy to the root not located on 26100. The master's example "oid7=10" is a leaf count
   (every object 0x7 tree with 10 leaves in the census has three levels and +0x18 = 11). Used: every table open (`CreateIndex` reads it into the table
   object, master).
2. **+0x06 is not only 0 or 1.** Master `0x06 | 2 | (not decoded) | u16 | 0 or 1; ...` (NOT_TESTED). Disk: 1 (87,067), 0
   (1,910), **0xE010 (360) -- exactly on the allocator roots 1, 2 and 12 (schema 0xE010)**. Proposed: "0 or 1, and
   0xE010 on the allocator tables' roots (roots 1, 2, 12); why: not known". Disk only.
3. **+0x14 / +0x16 measured on root pages** (the row says "on table-root pages not measured"): the u16 +0x14 = the
   checksum type of the reference that reached the page on 89,337 of 89,337 (2 or 4); +0x16: 0 (88,898), 1 (438), 2 (1).
4. **Counts** (status kept): +0x04 0x28, +0x08 1, +0x0C = +0x10 on 89,337 of 89,337; +0x20 = the rows walked on 89,323,
   the 14 others one higher, all the 3.4 reparse index (0x540 / 0x541) -- the master's caveat (it counted 30 of 34,207).

## Time

The census with the node header's (20:50:44-21:01:44Z); the lead's +0x18 reading after it; the blind reading 21:31:52-21:38:03Z; to 21:38:29Z.
