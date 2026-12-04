# The Schema Table rows: the result of their byte audit (1.14.3 scope; 2026-11-29)

Roots 3 and 9. Method `../BOOTSTRAP_AUDIT_METHOD.md`; the working file `WORKING.md`. **No record has been changed**: the
proposals are for the review.

## What was verified, and how

| Step | Done | Result |
|---|---|---|
| 1 byte map | the master gives the value as prose (u32 slots), not a table: the map is the census's u32[20] | key 4 bytes; value 80 bytes = a 0x18-byte head and a 0x38-byte descriptor at + u32[1] (`RegisterSchema`) |
| 2 driver | `../driver_export/schema/` (9 functions x 12 builds); the lead and an independent reading (`../audit_schema_second_reading/`): agree; new links tested on the census values | -- |
| 3 disk | `../census/schema_table_census.py`, 129 images; `schema/sc_corpus_summary.txt` | verified 3,498 rows on 120 volumes; roots 3 and 9 equal on 120 of 120 |
| 4 predictions | u32[0] = 0x50, u32[1] = 0x18, u32[6] = 0x38, u32[9] = the key, u32[7] < 0x15 | all hold on every row |
| 5 tool | `tool_readmap.py`, two rows | forefst reads no field; refsanalysis `schema` shows u32[8] and u32[9]: no finding |
| blind 10 % | rows 14 (+0x38) and 6 (+0x18) by a seed (`BLIND_SEED.txt`), 9 rows of 3 volumes | both agree: **disagreement 0 of 2** (`../audit_schema_blind/BLIND_REDERIVATION.md`, 06:37:40-06:50:44Z): +0x18 = 0x38 written by every builder, refused otherwise by 26100.9711 / .9818 `RegisterSchema` under a feature (refs.decomp.c :154958); +0x38 (u32[14], the descriptor's +0x20) a byte count that 17134 adds to the descriptor's +0x18 (u32[12]) to size an embedded table's root (refs_win10.decomp.c :3443, :3463), 26100 / Insider only in `UpdateEmbeddedTableSchema` (refs.decomp.c :224051) -- 0 on the 9 rows |

## Proposals (current text -> proposed; the evidence; is the code path used)

1. **The definition is not "byte-identical across versions"** (master B.4). Proposed: "the same for a schema id on volumes
   of one cluster size and one format era: u32[15] (+0x3C) is the page size (0x4000 on 4 KiB-cluster volumes, 0x10000 on
   64 KiB ones; `RegisterSchema` requires it, 26100.9818 export :56-61) and u32[16] (+0x40) 0x1000 / 0x4000 by the same
   split on 34 schema ids, 0xFFFFFFFF on 0x4 and 0xE070; and seven slots on six schemas follow the format era -- 0x150 u32[14], 0xE060 u32[12], 0xE080 u32[17], 0xE090
   u32[12] and u32[14], 0xE110 u32[17], 0xE120 u32[17] (values by version in `sc_corpus_summary.txt`)". Disk (3,498 rows)
   + static (the lead for +0x3C; the second reading for the computation, :96-104). An erratum.
2. **The layout**: a 0x18-byte head (u32[0] the size 0x50, u32[1] the descriptor's offset 0x18) and a 0x38-byte descriptor
   D (D+0x00 = u32[6] = 0x38 its size; D+0x04 u16 the key-rules selector = u32[7]; D+0x14 = u32[11], 0 or 0xFFFFFFFF with a
   feature on; D+0x18 / D+0x1C = u32[12] / u32[13] multiples of 8; D+0x24 = u32[15] the page size or 2; D+0x2C = u32[17]
   a flags word -- bit 0x2 refused with selector 0xF, bit 0x4 selects rules 0xB, bit 0x1 adds the secondary rules 0x13 /
   0x14; D+0x30 = u32[18] = 1 with the feature) (`RegisterSchema` 26100.9818 export :53-90, the lead). An addition
   (B.4 names u32[0], [1], [6], [7], [9], [13], [18] only); the second reading adds: u32[9] and u32[10] the schema id
   written at registration and compared with the table root's +0x10 / +0x0C; u32[13] the root data's size, the index header
   at root + 0x28 + u32[13] -- **on 89,337 of 89,337 root pages the descriptor's +0x00 = the schema's u32[13] + 0x28,
   +0x0C = u32[10] and +0x10 = u32[9]** (`../census/schema_root_link_census.py`, `schema/rootlink_corpus_summary.txt`, 129
   images 06:29:09-06:39:46Z; the table root's +0x00 / +0x0C / +0x10 rows in A.2b gain their source); u32[15] / u32[16] computed from the page size. Two readings + the census values.
3. **u32[17] bit 0x2 is the flag the node header's bit 0x4 follows** (`InitializeIndexHeader`: node +0x0D | 0x4 when the
   schema's +0x2C has 0x2 -- the descriptor's +0x2C = definition +0x44): set on 0x6, 0x120, 0x1A0, 0x200, 0xE010, 0xE050,
   0xE080, 0xE0B0, 0xE0F0; every page of the 0xE010 / 0xE080 / 0xE0B0 trees carries node bit 0x4 and no other walked page
   does (163,790 of 163,790). With the node header's 4.4 (`../decision_report/DECISIONS.md`). Disk (two censuses) +
   static (two readings for the node side). An addition.
4. **Counts** (status kept): B.4's entry counts by version found again on the 120 verified volumes -- system / object-table /
   total: 3.4 15 / 12 / 27 (9 volumes), 3.7 15 / 15 / 30 (1), 3.9 16 / 15 / 31 (2), 3.10 15 / 15 / 30 (2), 3.14 13 / 16 / 29
   (95 + the 3 hand-edited), Insider-formatted 14 / 16 / 30 (4), upgraded 17 / 18 / 35 (the 3 from 3.4) and 18 / 18 / 36 (the
   one from 3.9 opened by Insider) -- 3,498 rows, both copies equal.

## Time

The census 05:40:37-05:41:19Z; the read map 05:43:18-05:43:21Z; the blind reading 06:37:40-06:50:44Z; to 06:51:33Z.
