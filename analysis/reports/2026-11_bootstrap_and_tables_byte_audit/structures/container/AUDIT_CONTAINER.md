# The Container Table rows: the result of their byte audit (1.14.2, the eighth structure; 2026-11-28)

Method `../BOOTSTRAP_AUDIT_METHOD.md`; the working file `WORKING.md`; the registry first fill
`../registry/container_row.first.tsv`. **No record has been changed**: the proposals are for the review.

## What was verified, and how

| Step | Done | Result |
|---|---|---|
| 1 byte map | `gen_registry.py container_row`: master B.1 (160-byte form) | an overlap at 0x9C-0x9F (a padding row left from before E139); a gap at 0x2C (prose-covered) |
| 2 driver | `../driver_export/container/` (15 functions x 12 builds) and the three whole decompilations; the lead (the flag writers; the in-memory entry; the 16-byte units' writer); the second reading (`../audit_container_second_reading/`, 21:42:56-22:12:21Z) | the readings agree on every point both read (`WORKING.md` step 2b); not settled: why root 8 lacks the bits on the upgraded volumes, +0x10's writer on the main creation path, the units' writer on 17134 |
| 3 disk | `../census/container_census.py` and `container_keys_census.py`, roots 7 and 8, 129 images | verified 731,554 rows on 120 volumes, relaxed 64,768 on 4 |
| 4 predictions | key / value, the tag, the row size, CPC, one range at value[len-16], its length = CPC, inside the volume, no overlaps, ids from 2 without a gap | all hold on every row of both populations |
| 5 tool | `tool_readmap.py`, one row, 4 commands | the tool reads the decoded fields only; no finding |
| blind 10 % | rows 3 (+0x14) and 4 (+0x18) by a seed (`BLIND_SEED.txt`), 8 rows of root 7 on 4 volumes, each row whole (`../audit_container_blind/`) | both agree with the registry: **disagreement 0 of 2** (`../audit_container_blind/BLIND_REDERIVATION.md`, 21:49:03-22:02:01Z). +0x14 a u32 of per-container bits: 0x2000 = the allocated count is 0 and 0x4000 = it equals +0x18 (`RefreshContainerAllocationStatusInContainerEntry`, as the lead read it), maintained on 26100.x and Insider only, 17134 having no reader or writer of either bit; 0x1 set by `SetContainerStationary`, 0x200 by `SetContainerHasGlobalTableData` (each under bit 0x8 clear; no clearer found). +0x18 the container's size in clusters, 64 MiB / the cluster size by default (`CreateNewBaseContainerForCache` from `CmsVolume+0x54`), 8 of 8 rows. The reader adds a width: on 17134 +0x18 is written and read as a u64 over +0x18..+0x1F (`RealRangeToContainerRange` :32199, the u64 store -- :32097, cited here first, is the declaration of `_Dst`, corrected 2026-11-29; `PinContainerRange` :34363) -- the lead read the lines again (proposal 7) |

## Proposals (current text -> proposed; the evidence; is the code path used)

1. **The key is stored once, as the value's first 16 bytes; its second half is two u32.** Master B.1 key `0x08 | 8 |
   Constant tag | u64 | Always 0x0000000100000000` and value `0x00 | Container ID | Redundant copy of key`, `0x08 |
   Constant tag | Redundant copy of key`. Proposed: "the key is the value's first 16 bytes, stored once (the row
   header's key offset = value offset = 0x10, key length 16): u64 container id, u32 +0x08 = 0, u32 +0x0C = 1; the
   comparator orders by +0x0C, then the id, then +0x08". Driver, two readings (`PersistNewContainer` 26100.9818
   :228691-228694 points key and value at the same bytes; `AddToIndex` :10357 stores a key inside the value once;
   `CreateNewBaseContainerForCache` :274375-274377; `MatchContainerKeys` :14-28). Disk: key offset = value offset = 0x10 on
   731,365 rows of root 7 and 731,554 of root 8 (the 120 verified volumes; root 7 has 189 fewer: the three corrupted
   images', 63 each; `../census/container/keys_corpus.jsonl`); +0x08 / +0x0C = 0 / 1 on all (the census's `tag`). Used:
   every Container Table lookup.
2. **Drop the 0x9C padding row**: the range's length is a u64 at 0x98..0x9F on a 160-byte row, 0xD8..0xDF on a 224-byte
   one (E139); it = +0x18 on 731,554 of 731,554 rows (at 0x98 on the 452,555 160-byte rows) -- also the measurement the 0x98 row defers to "the claims audit's C1". Disk.
3. **The two copies' difference, re-measured** (B.1's failover paragraph already records it over 117 volumes, E135):
   the master's figures found again exactly (`win10to11refs4g` and `_afterwin11mount` 55 of 63 rows, 46 in bit 0x2000 and
   9 in 0x4000; the four millionsofactions 1 of 16,192), and one volume more, `labM_after_rebuilt` (upgraded from 3.4):
   25 of 31 rows, 16 in 0x2000 and 9 in 0x4000, byte +0x15 alone, set in root 7 and clear in root 8. Equal copies on every
   other volume (the one upgraded from 3.9 included) but the three corrupted images (root 7 unreadable). Proposed: add lab
   M to the paragraph ("7 of the 124"). Disk (`../census/container/ct_copy_diff.jsonl`). Why root 8 lacks the bits: not
   settled -- every write applies one row buffer to the primary and then to root 8 in the same call
   (`CmsFailoverBPlusTable::InvokeTableMethodInternal`, the second reading); the paths it found that write one copy
   only (a copy marked failed, a mount that recorded one, 17134's flag fixup) are not tied to the upgrade by any line read.
4. **The 16-byte units are a parity of the clusters' checksums** (E139: "not decoded"). Proposed: "a finite-field parity
   of the container's cluster checksums, 16 words (k = 4 or 8 units), merged as ranges are validated (`SetContainerRangeValid`; the second reading adds
   `ProcessDeleteQueueEntry`, when a range is freed) and written at the checkpoint (`UpdateContainerChecksumsForCheckpoint`,
   26100.x and Insider); a container move checks the data it read against it (`ValidateContainerRotationBuffer`); 0 on
   731,552 of 731,554 corpus rows". Driver: two readings for the writer (26100.9818 :81580-81590, :81453, :232257-232262),
   the driver's own template names for the content (`MergeChecksums` of `CmsCrc32` / `CmsCrc64` with
   `PARITY_ENCODER<FINITE_FIELD | FAST_FINITE_FIELD, word>`, 17134 :231451, :231493); the reader and which checksum gives
   which k: the second reading only (not settled). Disk: the two non-zero rows are on 3.4 volumes (`win10refs110g`
   container 26, `win10refs2tspecials` container 195, flags 0); 17134 has the merge but no
   `UpdateContainerChecksumsForCheckpoint`, and the path that wrote those rows was not read. Status: the row stays
   "not decoded" for its exact layout; the prose gains the content and the writer.
5. **The flag bits, writers and meanings** (three readings: the lead, the second, the blind):
   - **0x2000 / 0x4000** are recomputed from the allocated count: 0x2000 when it is 0, 0x4000 when it equals +0x18
     (`RefreshContainerAllocationStatusInContainerEntry` 26100.9818 :46-51; `MarkContainerFullyAllocatedIfNeeded` :40-41
     sets 0x4000, clears 0x2000); 26100.x and Insider only (17134 writes the count +0x20 and no bit). B.1a's 0x2000
     INFERRED "Unallocated / available (one driver reading)" -> "no cluster of the container is allocated" CONFIRMED
     (static), as B.1a marks the bits read twice. Disk: on the 3 volumes upgraded from 3.4 (the only ones with both the
     bits and a counted +0x20) "0x2000 iff count 0, 0x4000 iff count = +0x18" holds on 155 of 157 root-7 rows (2 on
     `labM_after_rebuilt` not explained); no 3.4 volume carries either bit (`../census/container/flags_count_corpus_summary.txt`).
   - **0x1 / 0x200**: `PrePopulateSystemAllocator` sets 0x1 (`SetContainerStationary`) on a container it pre-populates
     for the allocator of kind 2 -- the one `InitializeVolumeAllocator` builds from checkpoint root 0xC, the Small
     Allocator -- and 0x200 (`SetContainerHasGlobalTableData`) for the others (26100.9818 :209633-209637, :207551-207555;
     the blind reader found the same test). B.1a's INFERRED "Contains metadata" (0x1) and "Specific allocation tier"
     (0x200) -> these writers and conditions, status kept INFERRED for a meaning beyond them (what the allocator does
     with the containers was not read).
   - **0x40 / 0x400**: `SetContainerReserved` (26100.9818 export :32-40, the lead; its callers `AddReservedContainer` /
     `RemoveReservedContainer`, the second reading). B.1a's INFERRED "Contains file data" (0x40) -> "set while the container is reserved
     (`SetContainerReserved`, with 0x400 when its param_5 is set)"; status kept INFERRED for the meaning.
6. **Counts** (status kept): flags 0x2000 (691,155), 0x0 (35,026), 0x4200, 0x4001, 0x4000, 0x1, 0x2440, 0x200, 0x2040, 0x40;
   +0x20 all-ones on 696,478; +0x2C 0xFFFFFFFF on the 63 rows of `win1121h2test` (the master's figure, found again).
7. **+0x18's width on 17134** (from the blind reading, read again by the lead): master B.1 `0x18 | 4 | Clusters per
   container (CPC) | u32` and `0x1C | 4 | Padding`. Add: "17134 writes and reads it as a u64 over +0x18..+0x1F
   (`RealRangeToContainerRange` :32199, the u64 store -- :32097, cited here first, is the declaration of `_Dst`, corrected 2026-11-29; `PinContainerRange` :34363); 26100.x and Insider as a u32
   (`CreateNewBaseContainerForCache` 26100.9818 :274401), so +0x1C is the u64's high half on rows a 3.4 driver wrote; 0
   on all 731,554 rows". The size: 64 MiB / the cluster size unless a volume flag selects another (17134
   `UpdateContainerSizeIfNeeded` :46399-46401: 256 MiB under `+0xB5C & 0x800000`); 16384 / 1024 on every corpus row. Two
   readings + disk. Used: every Container Table lookup.
8. **+0x10 is a byte**: master `0x10 | 4 | Format version | u32 | Always 1`. Proposed: `u8`, "copied from the container
   object's first byte, which its constructor sets to 1 (`RealRangeToContainerRange` 26100.9818 :41389, 17134 :32198;
   :225668); 1 on all 731,554 rows, +0x11..+0x13 0" -- and "the path that creates most rows
   (`CreateNewBaseContainerForCache`) was not seen writing it: not settled". The lead's reading (the second reading saw
   that path not write it, `WORKING.md` :74-76) + disk. (Corrected 2026-11-29 after `../decision_report/REVIEW_OF_ITEM_FIELDS.md`
   finding 24: this line said "Two readings".)
9. **+0x28's width, and +0x20's second reading**: master +0x28 "its width is not decided", +0x20 "(one reading: u32 on
   26100.x / Insider, u64 on 17134)". Proposed: both "u32 on 26100.x / Insider, u64 on 17134 (two readings)", so on rows a
   3.4 driver wrote +0x2C is +0x28's high half (17134 `AllocateDeallocateRange` :200475, `PersistContainerInfoDuringCheckpoint`
   :31690); on 26100.x / Insider no access to +0x2C was found (a pattern search). After
   `MigrateNumAllocatedToAllocationStatusFlags` (26100.9818 :228448) the counts come from the allocator and new rows get
   0xFFFFFFFF in +0x20 / +0x24 / +0x28 (:274394-274399) -- which fits the all-ones +0x20 on every row of the volumes
   formatted at 3.7 or later; no 3.7-3.10 driver was read, so the 0xFFFFFFFF +0x2C of `win1121h2test` (a 22000-formatted
   3.7 volume) stays unexplained. Two readings + disk.

## Time

The census 21:25:36-21:27:01Z (keys 21:29:33-21:30:39Z); the copy difference 21:41:53-21:41:59Z, the flags-count census 21:50:08-21:51:24Z; the blind reading 21:49:03-22:02:01Z; to 22:16:08Z.
