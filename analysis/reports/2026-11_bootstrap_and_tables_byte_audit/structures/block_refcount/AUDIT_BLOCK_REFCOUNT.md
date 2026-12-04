# The Block Refcount rows: the result of their byte audit (1.14.3 scope; 2026-11-29)

Root 6. Method `../BOOTSTRAP_AUDIT_METHOD.md`; the working file `WORKING.md`; the registry
`../registry/block_refcount_value.tsv` (the array row restored by hand). **No record has been changed**: the proposals
are for the review.

## What was verified, and how

| Step | Done | Result |
|---|---|---|
| 1 byte map | `gen_registry.py block_refcount_value`: master B.6 | complete (the generator's 0x1C "gap" is its parse limit on "2,048") |
| 2 driver | the whole decompilations (17134, 26100.9818, 29574); the lead and an independent reading (`../audit_refcount_pct_second_reading/`, 06:05:57-06:21:16Z) | agree: the 0x820-byte value built on the stack by `PersistCacheEntry`, +0x11..+0x13 and +0x81C..+0x81F written by no line (26100 / Insider); 17134 zero-fills them |
| 3 disk | `../census/block_refcount_census.py`, 129 images | 2,752 rows on the 47 volumes that hold any (all 3.14); E150's figures found again |
| 4 predictions | key = value +0x00..+0x0F; +0x08 = 0x400; byte +0x10 = 1; +0x14 by form; +0x18 = the sum of (entry & 0x1FFF); bit 13 clear | all hold but +0x08 on 7 compact rows (multiples of 0x400: merges and splits, the second reading) |
| 5 tool | `tool_readmap.py`, two rows of win11refs8gdedup, `summary` and `integrity --checksums` (06:25:10-06:25:19Z) | no command decodes a row: the walk reads the key (+0x00..+0x0F), `integrity --checksums` checksums the page; neither tool has a Block Refcount row decoder: no finding |
| blind 10 % | rows 5 (+0x1C, the array) and 6 (+0x81C) by a seed (`BLIND_SEED.txt`), 9 rows of 3 volumes | +0x1C agrees (1,024 u16 counts, bits 0-12 the count -- ceiling 0x1FEF --, bits 14 / 15 set and cleared by the operations, +0x18 their masked sum on 9 of 9 rows). +0x81C: **not a field** -- no reader in 17134, 26100.9818 or 29574, zero-filled by 17134's insert, written by no line of 26100 / Insider's `PersistCacheEntry` (likewise +0x11..+0x13); the rows' 0xFFFF9000 / 0xFFFFF800 cannot be counts. **0 of 2 against the two readings**; against the docs' "Not padding" (and the master's "Not decoded" field) it is proposal 1 (`../audit_block_refcount_blind/BLIND_REDERIVATION.md`, 06:23:48-06:36:42Z) |

## Proposals (current text -> proposed; the evidence; is the code path used)

1. **+0x81C is not a field: the 4 bytes after the 1,024 entries are written by no line** (26100.9818 `PersistCacheEntry`
   builds the value on the stack, `ushort local_84c[1026]` of which `Get` writes 0x800 bytes, refs.decomp.c :235103,
   :234175 / :234178; 29574 the same; 17134 zero-fills -- two readings). Master B.6 `0x81C | 4 | Not decoded | u32 | 0 on
   2,500 of the 2,724 long rows; on the other 224 (9 volumes, all 3.14) one of 20 values, each with high half 0xFFFF (E150
   as updated)`. Proposed: "(not written) | 4 bytes no writer writes on 26100 / Insider (the stack buffer's bytes past the
   array); 0 on 2,500 of 2,724, else values of the shape 0xFFFFxxxx (0xFFFF9000, 0xFFFFE600, 0xFFFFF805, ...) -- stack
   contents (an inference from the readings); no reader". For examiners: not refcount data. The docs (`structures/block_refcount.md` :32 "Not padding: zero on most rows, structured
   content on the rest", :37-38 "Their meaning is undetermined") say the opposite of "not written": to change. An erratum
   (E150's row, the "field"; the docs row).
2. **+0x11..+0x13 likewise**: +0x10 is a one-byte local (`undefined1 local_858;` :235101), the three bytes after it are
   written by no line; master B.6's and the docs' (`block_refcount.md` :28 "the other three bytes vary") "bytes +0x11..+0x13 vary" gain
   the reason. 0 on 1,390 rows, varying on the others.
   Two readings + disk. An addition (E150's row).
3. **The key is the value's first 16 bytes** (key offset = value offset = 0x10 on 2,752 of 2,752; one pointer for key and
   value, refs.decomp.c :235196-235197; two readings) -- with the Container Table and the allocators, against master B.5's
   "0 on every other table". The master's "Start LCN (redundant) = key" / "Cluster count (redundant) = key" read as copies:
   they are the key itself. An erratum (with B.5 and the Container Table's 8.1).
4. **The compact rows' length**: key +0x08 is 0x400 on the long rows (2,724 of 2,724) but a multiple of 0x400 on compact rows
   (0x800 on 3, 0xC00 on 2, 0x1000 on 2: 7 of the 28; all 7 compact, `../census/block_refcount_form_census.py`,
   `block_refcount/brform_review.jsonl`, 07:07:17-07:07:18Z): merges of equal neighbours and the remainders of a split (refs.decomp.c :235008,
   :235169, :235179; the second reading). B.6's "= 0x400 = 1,024" -> "0x400 on a long row; a multiple of 0x400 on a compact
   one". An erratum (narrower than the disk).
5. **Counts re-measured** (status kept): 2,752 rows (2,724 long, 28 compact) on 47 volumes; 483,982 non-zero entries in the
   long rows (E150's 484,010 counts 28 more: one per compact row, to see); bit 14 on 181 entries, bit 15 on 62,233.

## Time

The census 05:48:49-05:49:34Z; the second reading 06:05:57-06:21:16Z; the blind reading 06:23:48-06:36:42Z; to 06:37:08Z.
