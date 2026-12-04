# The checkpoint record: the result of its byte audit (1.14.2, the sixth structure; 2026-11-28)

Method `../BOOTSTRAP_AUDIT_METHOD.md`; the working file `WORKING.md`. **No record has been changed**: the proposals are
for the review. The root references (structure 7 of the plan) are measured here with the record that holds them.

## What was verified, and how

| Step | Done | Result |
|---|---|---|
| 1 byte map | `gen_registry.py checkpoint`: master A.4 | 20 rows for the fixed part; the rest of the cluster (offset table, root references, optional area, self-descriptor, blobs) by variant, from the census |
| 2 driver | `../driver_export/chkp/` (8 functions x 12 builds, the validation lambda cut by its definition line); the lead and an independent reading | the existing statements agree (validation, choice, strict pass); new with two readings: the record buffer is the chosen copy read at mount, formatted in place, never cleared; +0x5C recomputed at every format; +0x50's writer found by neither (not settled) |
| 3 disk | `../census/checkpoint_census.py` (raw), 248 copies of the 124 volumes | every row's distribution; the bytes no field covers mapped |
| 4 predictions | the self-checksum; +0x10 = +0x60; +0x68 <= +0x60; the version = the boot sector's; the echo; 13 roots; the offsets; every root reference's digest | all hold (the version differs only on the 6 copies of the hand-edited boot sectors; the references fail only on the damaged captures, as the page header's census found) |
| 5 tool | `tool_readmap.py`, 5 commands on the chosen record of win11refstestmftecmd | the tool reads the fixed fields, the table, the references and the self-descriptor; no finding |
| blind 10 % | rows 2 (+0x54), 9 (+0x78), 16 (+0x98) by a seed (`BLIND_SEED.txt`), each record whole (`../audit_checkpoint_blind/`) | all three agree with the registry: **disagreement 0 of 3** (`../audit_checkpoint_blind/BLIND_REDERIVATION.md`). +0x54 the format's major version (u16, from the volume object, = 3 on 6 of 6); +0x78 a flags word, its bits 0x200 (the offset table at +0x94 / +0x98, from 3.11), 0x400 (the rollback-protection fields, from 3.13) and 0x2000 (the HMAC structure at +0xA4) read as A.4a states them, 0x2 and 0x80 not settled by the reader (no writer found; A.4a: ENRICHED); +0x98 the offset table's length with 0x200. The reader adds the formatter's arithmetic: the length is (4n + 0xB) & ~7 and the self-descriptor follows the table, +0x58 = +0x94 + +0x98 -- the lead read the lines again (`FormatCheckpointRecord` 26100.9818 :54, :59, :61, :63; 29574 :52, :57-61; 17134 :53-55, the same without the field), and it holds on 248 of 248 copies (proposal 5) |

## Proposals (current text -> proposed; the evidence; is the code path used)

1. **+0x5C follows the driver that wrote the record.** Master A.4 `0x5C | Page reference size | 0x68 (v3.4), 0x30
   (CRC64), 0x48 (SHA-256)`. Proposed: "recomputed at every checkpoint from the volume's format
   (`GetCheckpointRecordLcnWithChecksumSize`): 0x68 (104) while the volume is at 3.4 / 3.7 / 3.9, the checksum's size from
   3.10 -- 0x30 (CRC64), 0x48 (SHA-256); so a volume upgraded to 3.14 carries 0x30 here (its superblock keeps 0x68, E183)".
   Disk: 0x68 on the 24 copies of the 12 volumes at 3.4 / 3.7 / 3.9, 0x30 on the 8 copies of the 4 upgraded volumes, 0x48
   on the 8 SHA-256 copies. Two readings + disk. An amendment (the old "v3.4" is narrower, not wrong). Used: every
   checkpoint.
2. **Bytes of an earlier record survive in the record.** New prose in A.4 (and one paragraph in `structures/chkp.md`
   for examiners): "the record is written from one buffer: the chosen copy read whole at mount (`ReadLatestCheckpoint`),
   formatted in place at each checkpoint (`FormatCheckpointRecord`, which clears only each root reference's slot and the
   optional area's two words); nothing clears the rest, so bytes the formatter does not write keep the record read at
   mount". Disk: on the four upgraded volumes (both copies) 113-135 bytes past the new references -- on
   `labM_after_rebuilt` its pre-upgrade 3.4 root references, byte for byte its source volume's checkpoint --, and on
   `labFbeforereboot` 2 bytes of an earlier optional area. Forensic value: an upgraded volume's checkpoint still holds
   the 3.4-era root references (the LCNs of its pre-upgrade tables). Two readings + disk (5 volumes).
3. **Counts re-measured** (status kept): the validity paragraph's "all 234 checkpoint copies of the 117 ReFS volumes
   pass every test that applies" -> 248 copies of 124 volumes (2026-11-28); root count 13 on all; 0 non-zero bytes after
   the digest in all 3,224 root references.
4. **+0x50 / +0x52** (the version echo, CONFIRMED by disk): neither reading found its writer (it is read after the
   choice); the row could say "writer not read". Disk: 0xE0003 (212), 0 (32), 0xA0003 (4) -- 0 on the volumes formatted
   before 3.10, upgraded ones included.

5. **+0x98's value and +0x58's place** (from the blind reading, read again by the lead; **already stated by the docs**,
   `structures/chkp.md` :39, :98-99, :110-117 -- found 2026-11-29 while gathering the decision report; the master's rows do
   not state it): master A.4 `0x98 | Root-offset
   table length (with flag 0x0200) | the table's length in bytes (>= 4 and >= 4n)`. Add, as the docs have it: "computed at every format as
   (4n + 0xB) & ~7 (0x38 with the 13 roots), and the self-descriptor (+0x58) follows the table: +0x58 = +0x94 + +0x98;
   the 17134 driver, which has no flag 0x200, puts it at 0x98 + the length, 26100 and Insider at 0xA8 / 0xB0 + the length
   whether the flag is set or not" (`FormatCheckpointRecord` 26100.9818 :54, :59, :61, :63; Insider 29574
   :52, :57-61; 17134 :53-55). Disk: 248 of 248 copies -- with 0x200, +0x94 0xA8 + 0x38 = 0xE0 on 210 and 0xB0 + 0x38 =
   0xE8 on 10 (Insider); without it 0x98 + 0x38 = 0xD0 on 28 (the census's `fixed` bytes, the test run 21:46:15Z). Two readings
   + disk. Used: every checkpoint.

## Time

The census 21:19:14-21:20:07Z; the second reading 21:22:30-21:33:33Z; the blind reading 21:35:10-21:44:17Z; to 21:46:15Z.
