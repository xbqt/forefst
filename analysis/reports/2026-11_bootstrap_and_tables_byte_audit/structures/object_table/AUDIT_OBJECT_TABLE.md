# The Object Table rows: the result of their byte audit (1.14.3 scope, the first global table; 2026-11-29)

Method `../BOOTSTRAP_AUDIT_METHOD.md`; the working file `WORKING.md`; the registry first fills
`../registry/object_table_key.first.tsv`, `object_table_value.tsv` (the 0x48 row restored by hand),
`object_table_rootdata.first.tsv`. **No record has been changed**: the proposals are for the review.

## What was verified, and how

| Step | Done | Result |
|---|---|---|
| 1 byte map | `gen_registry.py` object_table_key / _value / _rootdata: master B.3 | key complete; value complete (the generator's 0x48 "gap" is its own parse limit); **root data 0x18-0x1FF has no row** |
| 2 driver | `../driver_export/object_table/` (19 functions x 12 builds); the lead and an independent reading (`../audit_object_table_second_reading/`) | agree on every point both read; +0x08 is an offset, no reader of +0x0C or of byte +0x00 |
| 3 disk | `../census/object_table_census.py` (roots 0 and 5, every row, each object's root page read through its reference), 129 images | verified 87,780 rows on 120 volumes, relaxed 428 on 4; every prediction holds on every verified row |
| 4 predictions | the key's high half 0; the length rule; +0x00..+0x17's constants; the payload inside the value; the descriptor; zero between the digest and the payload; the root page verifies and carries the OID; the copies equal; the root data | all hold (the 4 damaged captures: 5 root pages each that read as zeros) |
| 5 tool | `tool_readmap.py`, two rows, four commands | reads +0x18..+0x3F and +0x44..+0x4F at fixed offsets; not +0x08 / +0x42 / +0x43 (constant on the corpus): a note, no output change |
| blind 10 % | rows 1 (+0x04) and 3 (+0x0C) by a seed (`BLIND_SEED.txt`) | +0x04: agrees with the registry (written 0 by an 8-byte zero store before the byte +0x00 = 2; no reader). +0x0C: the blind reader finds the constant 0x30 written by every writer and **no reader**, and rules out on the 8 rows every size or offset reading of it (the LSN + reference size would be 0x38 / 0x50, the reference 0x48 on SHA-256, the distance to the payload 0xB0 / 0x38 / 0x50) -- so it disagrees with the master's label "Value offset" and agrees with proposal 2: **1 of 2 against the record, 0 of 2 against the two readings** (`../audit_object_table_blind/BLIND_REDERIVATION.md`) |

## Proposals (current text -> proposed; the evidence; is the code path used)

1. **+0x08 is the offset of the {LSN, page reference} block, not a "key offset".** Master B.3 `0x08 | 4 | Key offset |
   u32 | 0x18`; register FS_OTBL_RA_002 / FS_OTBL_002 "key_off=0x18". Proposed: "the offset, inside the value, of the
   object's LSN (at it) and root reference (at it + 8): 0x18 on every row; the readers use it so
   (`GetObjectRecordOfIdentifier` 26100.9818 export :101-122, 17134 `GetDurableLsnFromRow` :12-18)". Two readings + disk
   (0x18 on 87,780 of 87,780). An erratum (the label). Used: every object's open.
2. **+0x0C has no reader.** Master `0x0C | 4 | Value offset | u32 | 0x30`; the register "val_off=0x30". Proposed: "(not
   decoded) | u32 | written 0x30 by every writer whatever the digest length (26100.9818 `ConstructObjectRecord` :51, 17134
   `FormatObjectRecord` :30); no reader found in 17134, 26100.9818, 29574 (two readings); 0x30 on 87,780 of 87,780". An
   erratum (the label has no evidence). Not used.
3. **+0x00 is a byte.** Master `0x00 | 4 | Record format | u32 | 2`. Proposed: `u8`, "written 2 after +0x00..+0x17 are
   zeroed (26100.9818 `ConstructObjectRecord` :46-49, 17134 `FormatObjectRecord` :23-28); no reader found (two readings)"; +0x01..+0x03 0 on all. With the bootstrap
   audit's widths (block B of `../decision_report/DECISIONS.md`).
4. **The payload is a directory's next file id.** Master B.3 gives +0x10 / +0x14 only. Add, as the docs
   (`structures/object_table.md` :144) have it: "8 bytes, set only by `SetObjectRecordPayload` (redo 0x10): the directory's
   next-file-id counter (read back by `RefsGetNextFileIdFromObjectTable`); below 3.11 the counter comes from the
   directory's $SI +0x58" (the second reading; the docs). Disk: +0x14 = 8 on 86,467 rows, 0 on 1,313 -- the system objects 0x7-0xA,
   0xD, 0x500, 0x501, 0x530, 0x540, 0x541 on each of the 120 verified volumes, 0x30 on the 108 at 3.10 and later (the 3
   hand-edited included), 0x40 on 5. An addition.
5. **+0x18 decides whether a redo record is applied**: `ShouldPerformRedo` applies a record only when the row's LSN is not
   above the record's (26100.9818 refs.decomp.c :255840-255862; the second reading, read again by the lead). An addition
   to the master's LSN row (E104).
6. **The root data's bytes 0x18-0x1FF**: a row `0x18 | 488 | (not decoded) | bytes | 0 on 120 of 120 volumes (both
   copies); no reader or writer found (two readings) | NOT_TESTED`.
7. **The legacy value's 32 unwritten bytes hold memory residue** (new; for the master and a docs paragraph): on the legacy
   form (pre-3.10, 240 / 248 bytes) the 17134 writer writes up to 0xC8 + the payload and `NewLength` zeroes the last 8
   bytes, so +0xC8..+0xE7 (+0xD0..+0xEF with a payload) are written by no code (two readings: `FormatObjectRecord` 17134
   export :18-65, refs_win10.decomp.c :37625). On the disk those bytes are non-zero on 915 of 1,050 legacy rows (16
   volumes: the 12 formatted at 3.4 / 3.7 / 3.9 and the 4 upgraded from them), the last 8 bytes 0 on 1,050 of 1,050: UTF-16
   path fragments (`\DosDevices\...`, `System32\FVEAPI.D...`), 8-byte values 0xFFFFB087xxxxxxxx, small integers. Proposed:
   a master row `0xC8 + payload | 32 | (not written) | bytes | no writer (17134); non-zero on 915 of 1,050 legacy rows --
   memory the writer did not initialise (inferred from the readings) | NOT_TESTED`, and for examiners one docs sentence (not
   file-system data; on 3.7 / 3.9 the drivers were not read). Static (two) + disk.
8. **Counts re-measured** (status kept): FS_OTBL_RA_002's "34,603 rows, 114 images" -> 87,780 rows of 120 volumes (the
   verified population, 2026-11-29); the root data's counter figures found again (99 of the 112, above on 13).

Tool (no corpus output change): `build_object_map` (forefst.py :3936-3958) takes the block at the fixed +0x18 / +0x20 and
the digest at +0x48, where the driver reads +0x08 and the descriptor's byte +0x43; on a row with other values (none on the
corpus) the tool would read the wrong bytes. Proposed: read them from the row, as the driver does.

## Time

The census 05:10:23-05:16:25Z; the read map 05:20:01-05:20:53Z; the second reading 05:11:04-05:33:29Z; the blind reading 05:42:45-05:51:54Z; to 05:52:20Z.
