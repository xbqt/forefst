# The node header (`_SmsIndexHeader`): the result of its byte audit (1.14.2, the fourth structure; 2026-11-28)

Method `../BOOTSTRAP_AUDIT_METHOD.md`; the working file `WORKING.md` (and `NOTES_FROM_DEVSET.md`); the registry
`../registry/node_header.tsv` (11 rows). **No record has been changed**: the proposals are for the review.

## What was verified, and how

| Step | Done | Result |
|---|---|---|
| 1 byte map | `gen_registry.py node_header`: master A.2a | 10 rows; one gap, +0x0E..+0x0F (2 bytes), now a registry row |
| 2 driver | `../driver_export/node_header/` (5 functions x 12 builds) and the callers in the full decompilations; the lead and an independent reading (`../audit_node_second_reading/`) | every existing statement agrees; new with two readings: +0x0C is the level, +0x08's arithmetic, +0x0D bit 0x8 cleared with +0x18 when a node empties; no disagreement |
| 3 disk | `../census/node_census.py` and `free_space_census.py` on the raw walker, 129 images | verified 163,790 pages (120 volumes), relaxed 1,696 (4 volumes) |
| 4 predictions | the validator's tests; count = array / 4; leaf iff level 0; a child's level = its parent's - 1; +0x08 = the gap + the removed rows | all hold on every page of both populations; the census's first +0x08 prediction (the gap alone) failed on 106,365 pages and led to the rule that holds |
| 5 tool | `tool_readmap.py` on 4 node headers of win11refstestmftecmd, 4 commands; the tool reads the header in one unpack, so the fields it uses are read off its code (`_walk` :3662-3665) | it uses +0x0D bit 0, +0x10 and +0x20, as the driver's validator bounds them; no finding |
| blind 10 % | rows 4 (+0x0D) and 9 (+0x20) by a seed (`BLIND_SEED.txt`), whole pages to the node header and the array region (`../audit_node_header_blind/`) | both agree with the registry: **disagreement 0 of 2** (+0x20 the array's end -- also the node region's size, the array sitting at its end, 8 of 8; +0x0D bit 0 the index flag with +0x0C). Its extra claim "bit 0x8 set exactly when +0x18 != 0" is refuted by the development set: 11 of 4,155 pages break it (8 with the bit and +0x18 = 0, the Integrity State's one-row pages; 3 the other way) |

## Proposals (current text -> proposed; the evidence; is the code path used)

1. **+0x0C is the level.** Master A.2a `0x0C | 1 | Node type | u8 | 0 = leaf, nonzero (1/2) = internal/index node`.
   Proposed: `Level | u8 | the node's height above the leaves: 0 on a leaf; a new root is given the old root's + 1
   (PushIndexRoot), a node re-made empty 0 (DeleteIndexEntry); with +0x0D bit 0 clear it must be 0, set 1..0xF7
   (CheckIndexHeaderRecurse)`, with the counts: 0 (160,025), 1 (3,689), 2 (76); a child's = its parent's - 1 on 74,453 of
   74,453. Status kept; not a correction (the old text is true), a sharper reading. Docs: `structures/btree_node.md`
   :83 "Node type at +0x0C" -> "Node level", as its own table at :92 already says. Used on every page.
2. **What +0x08 counts.** Master `0x08 | Free-space size | Shrinks as rows are added`. Add: "the node's free bytes: the
   gap between +0x04 and +0x10 plus the bytes of the removed rows still in the data area -- `AllocateIndexEntrySpace`
   takes a row's size, `MarkIndexEntryDeleted` gives it back, `RemoveOffsetEntries` gives 4 per slot; = that sum on
   163,790 of 163,790 pages (106,365 hold removed rows)". Two readings + disk.
3. **A row for +0x0E** (the coverage gap): `0x0E | 2 | (not decoded) | u16 | written 0 by InitializeIndexHeader; 0 on
   163,790 of 163,790 pages; no reader found | NOT_TESTED`.
4. **+0x0D's other bits** (meaning of bit 0 unchanged): bit 0x4 is set at init from the table schema's flag 0x2; bit 0x8
   is cleared at a split, and with +0x18 = 0 when the node empties or an index node drops to one row (`RemoveOffsetEntries`,
   26100.9818 refs.decomp.c :89480-89482); `CheckPage` takes
   another path when bit 0x2 is set -- the meanings of 0x2 and 0x8 not decoded. Values on the corpus: 0x2, 0x0, 0x3, 0xC,
   0x1, 0x4, 0xE, 0x6, 0xF, 0x7, 0x5 (counts in the registry). **Measured 2026-11-29** (`../census/node_flags_census.py`,
   `../census/node/flags_corpus_summary.txt`, 129 images 04:55:44-05:06:28Z): bit 0x2 is set on every root page (89,337)
   and no other (74,453) -- 163,790 of 163,790; bit 0x4 on every page of the schemas 0xE010, 0xE080, 0xE0B0 (2,181) and on
   no other page. So the register's GN_IDXH_003 "0x2 root" holds; its "0x4 stream" is narrower than the rule: the Schema Table
   census (`../census/schema/sc_corpus_summary.txt`) shows the flag 0x4 follows (definition +0x44 bit 0x2) on 0x6, 0x120,
   0x1A0 (the stream-set schemas), 0x200, 0xE010, 0xE050, 0xE080, 0xE0B0, 0xE0F0 -- an erratum candidate
   (`../decision_report/DECISIONS.md` 4.4).
5. **+0x18**: add "set to 0 by `RemoveOffsetEntries` when the node empties or an index node drops to one row"; and
   (measured 2026-11-29, `../census/node/x18_corpus_summary.txt`) E181's "all leaves" is wrong: of the 1,490 pages with
   +0x18 != 0, 80 are inner pages (allocators 73 at level 1; Block Refcount 6 at level 1, 1 at level 2) -- an erratum; non-zero on 1,490 of 163,790 pages, all in
   the allocators (roots 1, 2, 12) and Block Refcount (root 6) -- E181's tables, found again.

## Time

The node census 20:50:44-21:01:44Z, the free-space census 21:04:25-21:15:16Z, the readings in parallel, to 21:31:25Z.
