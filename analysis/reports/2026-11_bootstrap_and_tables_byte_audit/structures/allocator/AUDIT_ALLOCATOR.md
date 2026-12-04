# The allocator rows: the result of their byte audit (1.14.3 scope; 2026-11-29)

Roots 1 (Medium), 2 (Container), 12 (Small) and 11 (the Integrity State, an allocator: master B.7, E176). Method
`../BOOTSTRAP_AUDIT_METHOD.md`; the working file `WORKING.md`; the registry `../registry/allocator_row.tsv`. **No record
has been changed**: the proposals are for the review.

## What was verified, and how

| Step | Done | Result |
|---|---|---|
| 1 byte map | `gen_registry.py allocator_row`: master B.2 | the 24-byte row header complete; the bitmap and the 416-byte summary measured by the census |
| 2 driver | `../driver_export/allocator/` (14 functions x 12 builds); the lead and an independent reading (`../audit_allocator_second_reading/`, 05:35:29-06:02:19Z): agree on every point both read | the key is the value's first 16 bytes; +0x15 / +0x16 are a Medium-allocator feature; 17134 copies the 24 bytes whole |
| 3 disk | `../census/allocator_census.py`, 129 images (with root 11: `al_corpus2_summary.txt`) | verified 120 volumes: Medium 2,678, Container 2,600, Small 395, Integrity State 124 rows; every prediction holds once the census counts the range only |
| 4 predictions | key = value +0x00..+0x0F; the length rule; free = length - the in-range popcount; the compact rule; +0x14 = 0x18 iff a bitmap; the summary's slots 1 / 2 | all hold (the summary: B.2b's known 9 v3.4 Medium + 4 damaged); the census's first count of the padding bits was its own error |
| 5 tool | `tool_readmap.py`, two rows, five commands | forefst decodes no row (its capacity is the Medium summary's); refsanalysis `allocators` reads each row and masks the padding: no finding |
| blind 10 % | rows 1 (+0x08) and 2 (+0x10) by a seed (`BLIND_SEED.txt`), 8 rows of roots 1, 2, 12 | both agree: **disagreement 0 of 2** (`../audit_allocator_blind/BLIND_REDERIVATION.md`, 05:53:46-06:02:04Z): +0x08 the region's length and the bitmap's bit count (u64); +0x10 a u16, the clear bits of a bitmap row, 0 or min(length, 0xFFFF) on a compact one |

## Proposals (current text -> proposed; the evidence; is the code path used)

1. **The key is the value's first 16 bytes** (the row header's key offset = value offset = 0x10, length 16) on every row
   of the four allocator tables (5,797 rows) -- and with the Container Table and Block Refcount, **master B.5's "0 on every
   other table"** (structure_reference.md :719-720) is wrong. Driver: `RegionExToBPlusRow` sets the key pointer to the
   value buffer (26100.9818 export :76-77). Disk + static (two readings). An erratum (B.5).
2. **The bitmap's bits past the length are set to 1**: on the 120 rows that have such bits (one per volume, the Small
   allocator's short row 0x24 of 12 or 3 clusters) -- on the 9 volumes still at 3.4 up to the end of the first 32-bit word,
   on the 111 others to the end of the last partial byte, zero after on all (`../census/allocator_padding_census.py`). B.2 says nothing of them; a reader must count the length's
   bits only (the tool does). Who sets them: not settled (the bitmap is copied whole bytes from memory; no 26100 code sets them on purpose -- the
   second reading). Disk. An addition.
3. **+0x15 / +0x16 belong to the Medium allocator**: `RegionExToBPlusRow` writes +0x15 = 1 + (the region's flag 0x200) and
   +0x16 only with that flag (26100.9818 export :82-91); `BPlusRowToRegionEx` gives the region the flag only on an
   allocator of kind 3 (the Medium, built from root 1) when +0x15 > 1 (:38-43). B.2's "+0x15: tier-dependent ... Medium 1
   on v3.4, 2 on v3.7+" is found again (Medium 2 on 2,606, 1 on the 72 rows of the 3.4 volumes; the others 1 on all);
   add the writer and the reader's kind test. The hint +0x16 stays "not a usable count": it equals the allocated count on
   Container 2,297 of 2,600, Medium (+0x15 2) 1,990 of 2,606, Medium (+0x15 1) 0 of 72, Small 245 of 395 -- the master's
   "742 / 4,634" re-measured. An addition.
4. **The summary**: slots past B.2b's table are not zero -- on the Medium summary slots 4, 5, 6, 8, 9, 10, 11 non-zero on
   all 120 volumes, 3 on 59, 12-15 on 10; slot 7 never; the Container and Small summaries hold nothing past slot 2; **the
   Integrity State's root page holds no summary** (the 416 bytes 0 on 124 of 124). **Slots 7-51 are decoded**: an allocation-zone table of 18-byte entries {u64 start, u64 length, u16 packed}, sorted, at
   most 20 (`PersistToMaaSummary` 26100.9818 refs.decomp.c :209063-209066; found by the second reading, the store lines
   read again by the lead; 17134 `PersistToSummary` the same layout, the second reading only); on 120 of 120 Medium summaries
   2 or 4 zones, the first at 0, the last ending at the volume's end -- slot 7 is 0 because it is the first zone's start.
   Slots 0 (flags), 3, 4 (root-1 counters) from the second reading; 5, 6 not settled. Q17 (slots 3-8): close 7-8, keep 3-6
   with what the reading found. An addition (B.2b) and a Q17 update.
5. **The Integrity State rows are allocator rows** (B.7, E176, found again): 124 rows, 122 compact and 2 bitmap rows (the
   two large 3.4 volumes), every allocator prediction holding. Counts.
6. **17134's +0x16 is a checkpoint-clock stamp**: `(vol+0x670 + 1) % 0x10000`, vol+0x670 the checkpoint's +0x60
   (`CreateRegion` refs_win10.decomp.c :108124-108126 when its caller passes no value, else the caller's value :108128-108129;
   refs_win10.decomp.c `ReadLatestCheckpoint` :45475; found by the second reading, read again by the lead); on the volumes still at 3.4, +0x16 <= the checkpoint's +0x60
   + 1 on 285 of 285 rows. So on a 3.4-written row +0x16 is not a count at all. An addition to B.2's +0x16 row.
7. **The consistency check and Insider's repair** (the second reading only): a 26100 row write that finds the bitmap's
   clear bits unequal to +0x10 breaks into a debugger or raises an allocation-inconsistency event and writes the row
   unchanged; Insider also forces the region fully allocated (+0x10 = 0, every bit set). For examiners: on an Insider
   volume a fully-set bitmap can be a repair, not real allocation (one reading; no corpus case). An addition.
8. **Counts re-measured** (status kept): B.2's "4,634/4,634 bitmap rows, 95 images" -> 4,432 bitmap rows (Medium 1,435,
   Container 2,600, Small 395, Integrity State 2) on 120 volumes; "1,061/1,061 compact rows" -> 1,365 (Medium 1,243,
   Integrity State 122); B.2a's five flag values, no other.

## Time

The census 05:17:50-05:18:40Z (root 11 05:44:49-05:45:41Z); the read map 05:21:54-05:22:25Z; the blind reading
05:53:46-06:02:04Z; the second reading 05:35:29-06:02:19Z; the stamp / zone census 06:03:35-06:04:20Z; to 06:04:52Z.
