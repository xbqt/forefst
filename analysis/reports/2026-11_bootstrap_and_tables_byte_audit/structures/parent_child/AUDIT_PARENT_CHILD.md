# The Parent-Child table rows: the result of their byte audit (1.14.3 scope; 2026-11-29)

Root 4. Method `../BOOTSTRAP_AUDIT_METHOD.md`; the working file `WORKING.md`; the registry `../registry/parent_child_row.tsv`.
**No record has been changed**: the proposals are for the review.

## What was verified, and how

| Step | Done | Result |
|---|---|---|
| 1 byte map | `gen_registry.py parent_child_row`: master B.5 | the 32 shared bytes complete |
| 2 driver | an independent reading (`../audit_refcount_pct_second_reading/`, 06:05:57-06:21:16Z); and the lead (`AddParentChildLink` refs.decomp.c :232528-232538: one 32-byte buffer for key and value; on 2026-11-29 the add / move / remove paths and the doom; on 2026-11-30 the readers -- a parent's children, a child's parent by a whole-table scan --, the repair unlink and 17134: `../consolidation/LEAD_READINGS.md`) | the key is the value, stored once; adds and removals at commit; the readers take the parent at +0x00 / +0x08 and the child at +0x10 / +0x18; read twice on 26100.9818 (add, delete, readers' offsets, the unlink's order) and for 17134's add; once for 17134's delete, move and unlink |
| 3 disk | `../census/parent_child_census.py`, 129 images | verified 85,845 rows on 120 volumes |
| 4 predictions | the shared 32 bytes; +0x00 / +0x10 zero; sorted within each page; unique; parents and children in the Object Table | all hold but 73 children on 4 volumes without an Object Table row |
| 5 tool | `tool_readmap.py`, two rows of win11refstestmftecmd, refsanalysis `parentchild` and forefst `files --csv` (06:25:10-06:25:19Z) | refsanalysis reads the two OIDs (+0x08, +0x18; refsanalysis.py :2841-2843); forefst `files --csv` reads no field of these rows (it checksums their page): no finding |
| blind 10 % | rows 3 (+0x18) and 0 (+0x00) by a seed (`BLIND_SEED.txt`), 9 rows of 3 volumes | both agree with the registry: **disagreement 0 of 2** (`../audit_parent_child_blind/BLIND_REDERIVATION.md`, 06:29:37-06:40:20Z): +0x00 the first u64 of the parent identifier (0 on 9 of 9; written 0 by every 26100 / Insider path), the most significant key word; +0x18 the child identifier's number (the half the counter fills), read back by the enumeration of a parent's children; +0x10 0 on all |

## Proposals (current text -> proposed; the evidence; is the code path used)

1. **B.5's "The PCT is unique on disk: value-overlaps-key on 238/238 PCT rows and 0 on every other table"** (master
   :719-720) -> "key and value share their bytes on this table and on the Container Table, the allocators (roots 1, 2, 11,
   12) and Block Refcount" (731,554 + 5,797 + 2,752 rows, the other audits). An erratum.
2. **Dangling links** (new, for examiners): 73 rows on 4 volumes (`win11refs8gcompresszstddefault` 2,
   `win11refs2tmillionsofactionsv2` 3, `winsider` 3, `winsiderv2` 65) name a child with no Object Table row; the readings
   show ways a link can outlive its child (a "doomed" Parent-Child table -- but the 4 volumes' boot sector flag 0x10 is
   clear; a table deleted with its parent flag clear; the repair order); which happened: not settled. An addition (a
   docs sentence: a Parent-Child row is not proof that its child still exists).
3. **Counts re-measured** (status kept): B.5's "31,392/31,392" and "238/238" -> 85,845 rows on 120 volumes (2026-11-29);
   register FS_PCTB_RA_001's "31392 entries on 76 images" likewise.

## Time

The census 05:46:53-05:47:43Z; the second reading 06:05:57-06:21:16Z; the blind reading 06:29:37-06:40:20Z; to 06:41:28Z.
