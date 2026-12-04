Start (UTC): Sat Nov 28 21:42:56 UTC 2026

# Container Table rows: second, independent reading of refs.sys

Read-only reading of the driver decompilations. I opened no disk image. Every statement below cites a
build and `file:line`, and quotes the line. Function names are labels, not evidence of meaning. Where the
code does not settle a point, the text says "not settled".

Files (paths under `analysis/static/decompiled/`):

| tag | build | file |
|---|---|---|
| `9818:` | 26100.9818 | `win11_26100_9818_7113ffc2/refs.decomp.c` |
| `17134:` | 17134 (v3.4) | `win10_e38fe4ac/refs_win10.decomp.c` |
| `29574:` | Insider 29574 | `insider_67a922ae/winsider-refs.decomp.c` |

Build scope: I read whole decompilations only for 26100.9818, 17134 and 29574. For the 26100 line, the
identity tables in `analysis/reports/v1.14.2/driver_export/container/*/IDENTITY.tsv` put 26100.8115 through
.9818 in one normalised group for every exported function except `UpdateContainerRanges` (8115/8521 = A,
8972 to 9818 = B). So the exported functions are identical across 26100.8115 to .9818, but the
non-exported writers below (for example `PersistContainerCacheWorker` and `RotateContainers`) were read
on .9818 only. 26100.9974 has no symbols and was not read.

Error constants are written as the code prints them. The 32-bit value is given once for reference only
(for example -0x3fffffcc = 0xC0000034). No status names are given.

## 0. Where the row lives in memory (checking the brief's +0x264)

- 9818: the cached container (`SmsContainer`) holds the row value at entry+0x250. `CreateContainerForCache`
  copies the row value read from the table there. 9818:41093-41095: `memmove(pSVar10 + 0x250,pvVar12,`
  `(ulonglong)(uint)((*(int *)(this + 0x18c) + 5) * 0x10) +` `(ulonglong)*(uint *)((longlong)pvVar12 + 0x4c) * 0x10);`
- The write paths use the same pointer for both key and value. 9818:228693-228694 (`PersistNewContainer`):
  `local_60 = pSVar3;` `local_50 = pSVar3;`, where 9818:228683 is `pSVar3 = param_2 + 0x250;`.
- `GetNumAllocatedForContainerEntry` receives `entry+0x250` (9818:41747: `(_SmsContainerEntry *)(pSVar25 + 0x250)`).
  It then tests `+0x14` relative to that pointer (9818:43222, export line 23: `if (((*(uint *)(param_2 + 0x14) & 8) == 0) && ...`).
- So value+0x14 is entry+0x264 on 26100.9818, and the brief's statement is confirmed. Using the same
  base, value+0x18/+0x20/+0x24/+0x28/+0x3C/+0x4C/+0x50 are entry+0x268/+0x270/+0x274/+0x278/+0x28c/+0x29c/+0x2a0.
- 29574 uses the same offsets, for example 29574 export `SetContainerStationary` line 35:
  `*(uint *)(local_28[0] + 0x264) = *(uint *)(local_28[0] + 0x264) | 1;`.
- 17134 places the value at entry+0x90, so value+0x14 is entry+0xa4. 17134:31804 (`PersistContainer`):
  `local_b0 = local_res20 + 0x90;`. The flags are written at `+0xa4`, for example 17134:210061:
  `*(uint *)(pSVar2 + 0xa4) = uVar4 | 1;`.
- k (the number of 16-byte units) is `*(this+0x18c)` on 26100/29574. The final range pair is read at
  entry + k*16 + 0x2a0, for example 9818:231640: `pSVar1 = local_28[0] + (ulonglong)(uint)(*(int *)(this + 0x18c) << 4) + 0x2a0;`.
  On 17134 the unit area's byte size is `this+200 * this+0xc4` (17134:31806: `local_a8 = *(int *)(this + 200) * *(int *)(this + 0xc4) +`).
- k is set in the `CmsVolumeContainer` constructor from a virtual call on the stream-checksum object.
  9818:225715-225717: `this[0x188] = CVar1;` `uVar3 = (**(code **)(**(longlong **)(this_00 + (ulonglong)(byte)CVar1 * 8 + 0xdd8) + 0x50))();`
  `*(undefined4 *)(this + 0x18c) = uVar3;`. The target of vtable+0x50 is not resolved here, so the
  mapping from checksum type to k is **not settled**.

## Q1. Writers of value +0x14 (in-memory entry+0x264 / 17134 entry+0xa4)

### 26100.9818

Every writer I found with `rg "0x264\) ="` that touches a container entry, plus the ones that write a row
buffer's `+0x14`:

| # | writer (9818 line) | what it does to +0x14 | condition (quoted) | marks entry dirty (`[0x18] \| 1`)? |
|---|---|---|---|---|
| 1 | `SetContainerStationary` 231649 | sets 0x1 | requires bit 3 clear: 231638 `if ((*(uint *)(local_28[0] + 0x264) & 8) == 0) {`, else returns -0x3fffff45 (231654 `lVar2 = -0x3fffff45;`). Sets only if clear: 231648 `if (((*(uint *)(local_28[0] + 0x264) & 1) != 0) != true) {` | yes, 231650 |
| 2 | `SetContainerHasGlobalTableData` 231552 | sets 0x200 | bit 3 clear (231541), and bit 9 clear: 231551 `if (((*(uint *)(local_28[0] + 0x264) >> 9 & 1) != 0) != true) {` | yes, 231553 |
| 3 | `CommitUndoRecords`, case 0x22, 14644 / 14672 | sets 0x200 (kind 0) / 0x1 (kind 1) | 14628 `if ((-1 < lVar15) && ((*(uint *)(local_res18 + 0x264) & 8) == 0)) {` and 14643 `... << 0x16) >> 0x1f) != '\x01') {` (bit 9 clear); for kind 1, 14671 tests bit 0 | yes, 14645 / 14673 |
| 4 | `SetContainerReserved` 231597-231605 | param_4 = 0 clears 0x40, and also 0x400 if param_5; param_4 != 0 sets 0x40, and also 0x400 if param_5 | 231596 `if (param_4 == '\0') {` 231598 `if (param_5 != '\0') {` | yes, 231608 |
| 5 | `SetContainerStationaryForChecksumMismatch` 231682 | sets 0x100 | 231681 `if (((*(uint *)(local_18[0] + 0x264) >> 8 & 1) != 0) != true) {` | yes, 231683 |
| 6 | `MarkContainerFullyAllocatedIfNeeded` 228300-228301 | sets 0x4000, clears 0x2000 (and value+0x20 = `vol+0x54`, 228298) | skipped (goto LAB_140112f60 at 228305) when value+0x20 == 0 in "count mode": 228287 `if ((bVar2) \|\| ((*(uint *)(this + 0x78) & 8) == 0)) {` 228288 `if (*(int *)(local_res8 + 0x270) == 0) {`; in "allocator mode" (`this+0x78 & 8` and bit 3 clear) skipped when 228295 `if ((((byte)local_res8[0x19] & 0x10) == 0) && ((uVar1 & 0x2000) != 0)) goto LAB_140112f60;` | yes, 228306 (always) |
| 7 | `RefreshContainerAllocationStatusInContainerEntry` 43466 | recomputes 0x2000 = (count == 0) and 0x4000 = (count == value+0x18) | 43462-43463 `if (local_res18[0] == *(int *)(param_2 + 0x268)) { uVar4 = 0x4000;` 43465 `uVar4 = uVar2 & 0xffff9fff \| ~-(uint)(local_res18[0] != 0) & 0x2000 \| uVar4;`. The count is value+0x20 (43458) or an allocator walk when bit 3 is clear and `this+0x78 & 8` (43445-43452); stored at 43466 | only if 0x2000/0x4000 changed, 43468-43469 |
| 8 | `PersistContainerCacheWorker` 41640 | same 0x2000/0x4000 recompute | 41610 `if (((byte)SVar6 & 0x10) != 0) {` then 41632-41639 (`if (local_e8 == 0) { uVar21 = 0x2000;` ... `if (local_e8 == *(int *)(pSVar25 + 0x268)) { uVar22 = 0x4000;`) | only if changed, 41642-41643 |
| 9 | `PersistContainerCacheWorker` 41763 | sets 0x100 | 41756-41759: bit 3 clear, bit 13 (0x2000) set, integrity state on; 41761-41762 `cVar11 = RtlIsZeroMemory(this_01,*(int *)(this + 0x18c) << 4);` `if (cVar11 == '\0') {` (the k units are not all zero) | the entry is already dirty on this branch (41702 `if (((byte)*pSVar28 & 1) == 0)` is false) |
| 10 | `PersistContainerCacheWorker` 41594 | clears 0x100, and zeroes the k units (41593 `memset(pCVar23,0,...<< 4));`) | 41571-41573 `if (((((*(uint *)(pSVar25 + 0x264) >> 8 & 1) != 0) && (local_dc == 0)) && ((*(uint *)(pSVar25 + 0x264) & 8) == 0)) &&`; region `GetTotalAllocated == 0` (41586) and `ResetIntegrityState` OK (41591) | yes, 41595 |
| 11 | `CacheContainerInitialAllocationBitmap` 226520 | sets 0x880 | 226519 `if (lVar3 == -0x3fffffcc) {` (0xC0000034 from `CopyContainerAllocationBitmap`), on the branch where `Feature_ReFS_Batch_September_Fixes_1` is off (226510-226512) | only if `(vol+0xd34 & 2) == 0`, 226522-226523 |
| 12 | `CopyContainerAllocationBitmap` 227248 | sets 0x880 | 227247 `if (((param_3 == 3) && (lVar1 == -0x3fffffcc)) &&`: a `PinRow` on table `this+0x48`, key {id, u32 0, u32 param_3} (227239-227244, 227241 `uStack_50 = CONCAT44(param_3,(int)p_Var4);`), not found | if `(vol+0xd34 & 2) == 0`, 227249-227250 |
| 13 | `CompactedRangeToCompressedRange` 226747 | sets 0x880 | 226743 `if (lVar9 == -0x3ffffd8d) {` and the feature on (226746 `if ((iVar8 != 0) &&`) | if `(vol+0xd34 & 2) == 0`, 226748-226749 |
| 14 | `PinCurrentAllocationBitmapForDeleteQueue` 228892 | sets 0x80 | 228875 `if (-1 < (char)*(undefined4 *)(param_2 + 0x264)) {` (bit 7 clear); `PinRow` on `this+0x48` with key type 5 (228879 `uStack_60 = 0x500000000;`) returns -0x3fffffcc, -0x3fffff81 or -0x3ffff7f8 (228884) | yes, 228893 |
| 15 | `CreateNewBaseContainerForCache` 274391-274393 | new entry: 0x2000 iff the region has nothing allocated, 0x4000 iff it has nothing free | only when `this+0x78 & 8` (274383-274388): 274390 `uVar7 = ~-(uint)(_Var11 != 0) & 0x2000 \| ...;` 274393 `... = ~-(uint)(_Var11 != 0) & 0x4000 \| uVar7 & 0xffffbfff;`; otherwise +0x14 stays 0 from the constructor `memset(this + 0x250,0,0x58);` (152217) | the entry is created with `[0x18] \| 3` (274402) |
| 16 | `PersistCompactionExtentsNoAbort` 275014 | **assigns** 8 (all other bits cleared) to the entry at `*(param_2+8)` | 275008 `if (bVar12) {` (a new base container was created at 274880) | yes, 275047 (`*(byte *)(lVar17 + 0x18) = *(byte *)(lVar17 + 0x18) \| 1;`) |
| 17 | `PersistCompactionExtentsNoAbort` 275078 / 275087 | clears / sets 0x2 on `*plVar29` | 275077 `if (*(short *)(param_2 + 0x54) == sVar28) {` (sVar28 is 0 at this point) | not in these lines |
| 18 | `RealRangeToContainerRange` 41397 (row buffer, not an entry) | sets 0x2000 in a freshly zeroed value buffer before `InsertRow` | runs when no container maps the LCN and param_5 != 0 (41341 `if (param_5 == '\0') {` returns -0x3ffffddb at 41345 instead) | n/a (writes the table directly, 41409) |
| 19 | `RotateContainers` 230724-230769 (row buffer) | copies the whole entry value (including +0x14) into a row, replaces only the range, then `CmsTable::UpdateRow` | 230724 `memmove(pvVar20,pSVar31 + 0x250,(ulonglong)uVar16);` 230730 `lVar17 = CmsTable::UpdateRow(*(CmsTable **)(this + 0x10),...` | n/a |

Not counted as writers: `CompactAndCompressContainer` 274143 writes `this + idx*8 + 0x264` on
`CmsVolumeContainer` (an array that the constructor initialises at 225676 `pCVar4 = this + 0x260;` and 225704-225707), and `ZSTD_initStaticCCtx`
300648 belongs to another structure.

Caller chains, one per writer, with what the caller is doing:

- 1 and 2: `PrePopulateCAA` (9818:209415) and `PrePopulateSAA` (209475) call `PrePopulateSystemAllocator`.
  That function chooses between the two writers by allocator kind. 209633-209637:
  `if (param_2[0x1ec] == (CmsAllocator)0x2) {` `... SetContainerStationary(...)` `} else {` `... SetContainerHasGlobalTableData(...)`.
  `param_2[0x1ec]` is the allocator's kind byte (`CmsAllocator` constructor 261880 `this[0x1ec] = CVar1;`,
  taken from the parameter block). In `InitializeVolumeAllocator` (207548-207557) kind 1 is built from
  checkpoint root 2, kind 2 from root 0xC and kind 3 from root 1 (`local_f8[0] = 0x101` with root 2,
  `local_c0[0] = 0x202` with root 0xC, `local_88[0] = 0x103` with root 1). `PrePopulateCAA` passes
  `vol+0xca0` (209416), which is the slot of the root-0xC allocator (207580 `*(this + 0xca0) = *(this + 0xc90)`).
  The caller is pre-allocating space for a system allocator.
- 3: `PrePopulateSystemAllocator` with param_4 != 0 defers the same choice into undo record 0x22
  (209620-209630, `uStack_e8 = ...(uint)(param_2[0x1ec] == (CmsAllocator)0x2)`). So does
  `TriageAllocatorCreateRepairRegions` (215087-215097). `CommitUndoRecords` applies the change when the
  transaction commits.
- 4: `AddReservedContainer` 123624 `SetContainerReserved(this,param_1,&local_48,1,param_4);`;
  `RemoveReservedContainer` 229450 `SetContainerReserved(this,param_1,&local_28,0,1);`.
- 5: `MoveContainerToTier` (228558 `local_d0 = RotateContainers(...)`) calls `RotateContainers`. There
  230486-230498: `SmartIoReadAndRepair` returns -0x3ffffb90, then `SetContainerStationaryForChecksumMismatch`.
  This happens during a container move, when reading the source fails with that status.
- 6: lambda of `CmsAllocator::TriageGlobalAllocatorUpdateFromContainerState` (262192), at 262266.
- 7: `FindFreeContainerAndReserve` 227681; `RotateContainers` 230375/230381, where it checks the source and
  target before a move; the `PostRedoProcessing` lambda (40281 onward, after log replay).
- 8, 9, 10: `CmsBPlusTable::UpdateBoundTrees` 98306 → `CmsVolume::PersistCheckpointCaches` →
  `CmsVolumeContainer::PersistContainerCache` (55630-55631 with `'\x01'`; 55531 with `'\0'` when
  `this[0x119] != 0`) → `PersistContainerCacheWorkerCallback` (57923) → `PersistContainerCacheWorker`.
  The checkpoint flushes the container cache here. The `'\x01'` pass persists dirty entries (8 and 9);
  the `'\0'` pass is the cleanup pass (10), because `SVar5 = param_2[0x58]` takes `local_70 = param_2 != '\0'` (57871).
- 11: `CreateContainerForCache` 41134-41137 calls `CacheContainerInitialAllocationBitmap` on cache load
  when `(*(ulonglong *)param_1 & 0x18000000000) != 0` and bit 3 is set.
- 12: called from 11 (226514 / 226530).
- 13: `ReadCompressedContainerRange` and `ReadEntireCompressedContainer` (read paths).
- 14: `ProcessDeleteQueueEntryParallel`, while processing freed ranges.
- 15, 16, 17: `CompactAndCompressContainer` 274132 → `PersistCompactionExtentsNoAbort` → (15 at 274880).
- 18: `RedoAddContainer` (252789 onward) calls `RealRangeToContainerRange(..., &local_28, 1, &local_res20)`,
  which replays a container add from the log.

### 17134

Flags live at entry+0xa4. Writers found by `rg "0xa4\) = "`, plus the row-buffer writers:

| writer (17134 line) | change | condition / note |
|---|---|---|
| `SetContainerStationary` 210061, `SetContainerStationaryUnsafe` 210145 | sets 0x1 | requires bit 3 clear (210048 `if ((uVar4 & 8) == 0) {`); sets only if clear (210060) |
| `SetContainerHasGlobalTableData` 209900, `...Unsafe` 209955 | sets 0x200 | bit 3 clear; 209899 `if (((uVar4 >> 9 & 1) != 0) != true) {` |
| `SetContainerReserved` 210001-210009 | ±0x40, ±0x400 | same logic as 26100 |
| `SetContainerStationaryForChecksumMismatch` 210094 | sets 0x100 | caller `RotateContainers` |
| `PersistContainerInfoDuringCheckpoint` 31736 | clears 0x100, zeroes the units | 31733 `if (((*(uint *)(pSVar13 + 0xa4) & 0x100) != 0) && (*(ulonglong *)pSVar3 == 0)) {` (pSVar3 = value+0x20) |
| `PersistContainerInfoDuringCheckpoint` 31665 | clears 0x1000 | 31655-31656 `if ((((byte)local_58[0x18] & 0x20) != 0) && (*(longlong *)(local_58 + 0x20) <= *(longlong *)(*(longlong *)(this + 8) + 0x670))) {` |
| `PinContainerRange` 34285, `PinCompactedContainerForDelQueue` 206822 | sets 0x800 | lookup returns -0x3fffffcc |
| `UpdateCompactedAllocationBitmap` 211011 | sets 0x80 | `PinRow` on `this+0x40` with key type 5 fails |
| `CompactAndCompressContainer` 202943; `AllocateDeallocateRangeSmr` 200619 and `FreeResumeFromWriteContextLcns` 227976 | sets / clears 0x1000 | no `[0x18] \| 1` next to these lines |
| `CompactAndCompressContainer` 203048 and 203076-203077 (row buffer built from the entry value, 201616 `local_6f0 = pSVar61 + 0x90;`) | sets 8; sets 0x2 iff compression format != 0 | 203077 `-(uint)(param_3 != 0) & 2 \| *(uint *)((longlong)local_1c0 + 0x14) & 0xfffffffd;` then 203078 `CmsTable::UpdateRow(*(CmsTable **)(this + 0x10),...` |
| `FixupMinstore31_32_33_ContainerEntryFlags` lambda 198201-198224 | rewrites bits 7-11: new 7 = (7 and not 6) or 8; new 8 = 8 or 9; new 10 = 6 and 7; **clears 9**; keeps 11 | 198224 `*(uint *)(param_2 + 0x14) = uVar1 & 0xfffff07f \| uVar5 \| uVar3 \| uVar4 \| uVar1 & 0x800;` |

17134 caller chains:

- `PrePopulateCAA` (182448, passes `'\0'`) → `PrePopulateSystemAllocator` → `SetContainerStationary`.
  `PrePopulateSAA` (182499, passes `'\x01'`) → `SetContainerHasGlobalTableData`. 182664-182668:
  `if (param_3 == '\0') { ... SetContainerStationary ... } else { ... SetContainerHasGlobalTableData`.
  The deferred form is undo 0x25 (182648-182649), applied by `CommitUndoRecords` through the `...Unsafe`
  versions (34743-34752).
- `InitializeVolumeAllocator` 52963 → `FixupMinstore31_32_33_ContainerEntryFlags`. The gate is version
  `vol+0x6bc/0x6be` (52951-52958) and the container flag `this+0x70 & 4` clear (52961). The fixup then
  runs `SetContainerHasGlobalTableDataUnsafe` over the rows of another table (204554).
- `PersistContainerInfoDuringCheckpoint` is called from `PrepareBoundSetUpdate` /
  `SpecialPreProcessingForGlobalTables` (the checkpoint path).

### 29574 vs 26100.9818

- The offsets and bits are the same. The writer list (`rg "0x264\) = "`) has the same functions, with
  these differences:
  - undo case 0x23 replaces 0x22, and calls `SetContainerHasGlobalTableDataUnsafe` /
    `SetContainerStationaryUnsafe` (29574:26864-26875) instead of inlining the writes.
  - `CacheContainerInitialAllocationBitmap` no longer writes 0x880 itself (29574:293769-293772
    `if (lVar3 == -0x3fffffcc) { lVar3 = 0; }`). The 0x880 write stays in `CopyContainerAllocationBitmap`
    (29574:294531-294534, volume flag now `vol+0xd84 & 2`).
  - `MarkContainerFullyAllocatedIfNeeded` is restructured but keeps the same writes (29574 export lines 37-43).
  - `PersistContainerCacheWorker` is split into `FUN_1401f4f4a` / `FUN_1401f5057` / `FUN_1401f51a4`, with
    the same 0x100 and 0x2000/0x4000 writes (29574:468996, 469061, 469196).
- The values the brief lists (0x2000, 0x0, 0x4200, 0x4001, 0x4000, 0x1, 0x2440, 0x200, 0x2040, 0x40) are
  all combinations of bits that some writer above sets: 0x1, 0x40, 0x200, 0x400, 0x2000 and 0x4000.

Conclusion: On 26100.9818, value+0x14 is the u32 at entry+0x264. It is changed in memory by the writers in
the table: bits 0x1, 0x200, 0x40/0x400, 0x100, 0x80, 0x880, 0x2000/0x4000, 0x8 (whole-value assignment of
8 during compaction) and 0x2. Each sets or clears its bit under the quoted test, and most set the entry
dirty bit. A brand-new row gets 0x2000, or 0x2000/0x4000 computed from the region. 29574 has the same
bits and offsets with the small structural differences listed. 17134 keeps the flags at entry+0xa4. It
has extra writers (0x1000, 0x800, a one-time bit 7-11 fixup that clears 0x200), no 0x2000/0x4000 writer,
and writes 8 and 0x2 in a row buffer during compaction.

## Q2. The k units at value +0x50

Writers into the in-memory units (entry+0x2a0, k*16 bytes):

- `SetContainerRangeValid` merges per-cluster checksums into the units. 9818:81580-81584:
  `local_38 = pSVar10 + 0x2a0;` `local_30 = (ulonglong)(uint)(*(int *)(this + 0x18c) << 4);`
  `ppSVar23 = &local_38;` `CmsChecksum::MergeChecksums(local_d8,param_6 + (int)local_c0,param_7);`.
  The destination span `{entry+0x2a0, k*16}` is passed on the stack (Ghidra shows only three arguments).
  When the transaction flag bit 10 is set, it also merges into a second buffer at `*(entry+0x238)`.
  9818:81585-81590: `if ((*(uint *)param_1 >> 10 & 1) != 0) {` `local_b8 = *(SmsContainer **)(pSVar10 + 0x238);` ... `CmsChecksum::MergeChecksums(...)`.
- `MergeChecksums` (9818:228316 onward) makes one virtual call. 228342 `pcVar2 = *(code **)(*(longlong *)this + 0x40);`
  ... 228363 `(*pcVar2)(this,&local_28,&local_18,param_4,1);`. The argument shape (source span,
  destination span, ulong, bool) matches the virtual
  `CmsChecksumBase<...>::ParityEncode(span<const byte>, span<byte>, unsigned long, bool)` (9818:281090
  onward). The vtable slot itself is not resolved, so this identification is **signature-consistent, not
  proven**.
- What `ParityEncode` computes (9818:279029 onward, `<FAST_FINITE_FIELD,u64,16,0>`): 16 accumulators, and
  for each input word, 279062 `*puVar2 = *puVar2 ^ uVar1;` 279063 `uVar1 = FAST_FINITE_FIELD::Multiply(uVar1,_Var3);`
  with `_Var3 = param_1 + 1 + i` (279058). The result is then XORed into the destination under LOCK,
  279075 `*param_4 = *param_4 ^ *puVar2;`. So the units hold a 16-word finite-field parity of the cluster
  checksums. The `unsigned long` variants (278869, 278921) make 16 u32 words (64 B = 4 units) and the
  `unsigned __int64` variants make 16 u64 words (128 B = 8 units). That is consistent with k = 4 / k = 8,
  but which checksum type gives which k is **not settled** (see §0).
- `CmsIntegrityState::ProcessDeleteQueueEntry` merges again when a range is freed. 9818:284060-284064:
  `local_48 = param_4 + 0x2a0;` ... `CmsChecksum::MergeChecksums(pCVar2,uVar9,param_5 + 0x10,uVar4 << (bVar5 & 0x1f),uVar8);` (284063),
  then 284064 `param_4[0x18] = ... \| 1;`. Because the merge is an XOR (279075), merging the same
  checksums at the same position a second time cancels them out. That last point is DERIVED from the XOR,
  not stated in the code.
- Zeroing: 9818:41593 (`PersistContainerCacheWorker`, with the bit 8 clear) and 274335
  (`CreateNewBaseContainerForCache`, `memset(pSVar10 + 0x2a0,0,(ulonglong)uVar7);`).
- `PersistContainerCacheWorker` copies the units into the second buffer after persisting a row. 9818:41884-41887:
  `memmove(*(void **)(pSVar25 + 0x238),pSVar25 + 0x2a0, (ulonglong)(uint)(*(int *)(this + 0x18c) << 4));`.

`UpdateContainerChecksumsForCheckpoint` exists on every symbolled 26100 build and on 29574, 29659 and
29683; 17134 does not have it (index count 0).

- What it does (9818:232243-232264): it computes nothing. It writes the second buffer into the row at
  value offset 0x50 with length k*16:
  `CmsFailoverBPlusTable::UpdateInIndexTuActiveGen (*(CmsFailoverBPlusTable **)(this + 0x10),param_1,(_CmsKey *)&local_18,`
  `*(void **)(param_2 + 0x238),*(int *)(this + 0x18c) << 4,0x50,false);`, with the key = `param_2 + 0x250`, length 0x10 (232257-232258; call at 232260).
- `UpdateInIndexTuActiveGen` dispatches with op 0x10101 (9818:149859-149863). Its lambda finds the index
  entry and copies the bytes in place into the pinned page. 9818:224400 `CmsBPlusTable::FindFirstIndexEntry(...)`,
  224404-224406 `memmove((void *)((ulonglong)*(uint *)((longlong)param_1 + 0xc) + (ulonglong)*(ushort *)(local_38 + 10) + local_38),(void *)param_1[2], (ulonglong)*(uint *)(param_1 + 3));`
  (value offset + 0x50). There is no undo or redo record in the lambda.
- When it runs: its only caller is `SetContainerRangeValid` (9818:81450-81453), which calls it at the end
  of the range loop if `((*(uint *)param_1 >> 10 & 1) != 0) && (param_7 != (void *)0x0)`.
  `CmsVolume::Checkpoint` sets transaction flag 0x400 on its own context (9818:6375 `uVar20 = uVar20 | 0x400;`
  on `this_02 = CmsTransactionContext::MakeFromReservedPool(this)`). The callers of `SetContainerRangeValid`
  include `UpdatePageContainerChecksums` (238862), which is called from `ChecksumWritePlanPagesParallel`
  (37064), `ChecksumTreeRoot` (66635) and `ChecksumWritePlanRootsParallel` (78977), and also
  `AllocateLcnForPage`, `GenerateChecksumForRange`, `MoveRun`, `PersistFastRun*`, `StripAllChecksums` and
  `AbortUndoRecords`. So it runs when `SetContainerRangeValid` is called with checksums inside a context
  that carries 0x400. Whether only the checkpoint context carries 0x400 is **not settled** (I traced
  only the `CmsVolume::Checkpoint` setter).
- 29574 is the same: 29574:77301-77302 `if (((*(uint *)param_1 >> 10 & 1) != 0) && (param_7 != 0)) { UpdateContainerChecksumsForCheckpoint(...)`;
  `Checkpoint` sets 0x400 at 29574:138022.
- 17134 has no such function. `SetContainerRangeValid` makes a virtual call with the destination set just
  before it (17134:32597 `lVar22 = local_108 + 0xe0;` = value+0x50; 32603 `(**(code **)(*(longlong *)local_128 + 0x78))(...)`)
  and then 32606 `*(byte *)(local_108 + 0x18) = ... \| 1;`. 17134's virtual `MergeChecksums` calls
  `ParityEncode<...,16,0>` into its last argument (17134:231442-231456). The slot identity is again
  signature-consistent only. On 17134 the units reach the table only through the normal row update
  (`PersistContainer`, Q3).

Readers of the units:

- `RotateContainers` copies them out and uses them to validate data read during a container move.
  9818:230398 `memmove(local_2f0,pSVar35 + 0x2a0,(ulonglong)local_220);` (local_220 = k*16, 230395), then
  `SmartIoReadAndRepair(..., local_2f0, ...)` (230488-230493) → `ValidateContainerRotationBuffer` (232087,
  232157). That function makes a virtual call with the units as the last span: 232367
  `local_28 = param_3;` ... 232369 `(**(code **)(*plVar2 + 0x48))(plVar2,&local_18,param_4,uVar1,&local_28);`.
  The shape matches `ValidateParityChecksum(span<const byte>, _RTL_BITMAP*, unsigned __int64, span<const byte>)`
  (mangled name at 279910 onward); slot not proven.
- `PersistContainerCacheWorker` checks whether the units are all zero (41761) to set bit 0x100 (Q1 #9).
- `CreateContainerForCache` reads them from the row into the entry (41093).

Conclusion: The k units hold a 16-word finite-field parity (XOR accumulation, 279062-279075) of the
container's per-cluster checksums. It is maintained in memory by `SetContainerRangeValid` (add) and
`ProcessDeleteQueueEntry` (merge on free). `UpdateContainerChecksumsForCheckpoint` (26100.x, 29574, 29659,
29683; absent on 17134) computes nothing: it copies the second buffer at `*(entry+0x238)` in place into
value+0x50 of the row. It runs only from `SetContainerRangeValid` with transaction flag 0x400 (set by
`CmsVolume::Checkpoint`). The units have readers: `RotateContainers` → `ValidateContainerRotationBuffer`
(a parity check during a container move) and `PersistContainerCacheWorker` (zero test).

## Q3. The two copies (roots 7 and 8)

How the copies are bound:

- `InitializeVolumeAllocator` takes checkpoint roots 7 and 8 (9818:207583-207584
  `GetGlobalTableRoot(pSVar13,7,uVar16);` `GetGlobalTableRoot(pSVar13,8,uVar16);`) and passes them to
  `CmsVolumeContainer::Initialize` (207604).
- `Initialize` builds one `CmsFailoverBPlusTable` at `this+0x10` (57176) and two `CmsBPlusTable`s from
  `ppLVar9[0]` and `ppLVar9[1]` (57183-57194). It stores them in the first empty slot `+0x20`, then `+0x28`
  (57206-57213).
- So `+0x20` is root 7 and `+0x28` is root 8. `FormatCheckpointRecord` writes them back the same way:
  9818:217066-217068 `lVar2 = *(longlong *)(*(longlong *)(this + 0xcb8) + 0x10);`
  `local_80 = *(undefined8 *)(lVar2 + 0x20);` `local_78 = *(undefined8 *)(lVar2 + 0x28);` (array index 7 and 8).
- After `InitializeTables`, the primary `+0x30` is `+0x20` when both copies initialised (58793-58794
  `if ((int)local_res20 == 2) { *(undefined8 *)(this + 0x30) = *(undefined8 *)pCVar1;`).

How a change reaches each copy (26100.9818):

- Every write goes through a `CmsFailoverBPlusTable` method that calls `InvokeTableMethodInternal` with
  the same row/argument pack for both copies:
  - `UpdateFailoverTableRow` uses op 0x101 (150146-150150).
  - `AddToIndex` uses 0x101 (150020 onward, reached from `CmsTable::InsertRow` through vtable+0x58,
    8450-8456). This path serves `PersistNewContainer` and `RealRangeToContainerRange`.
  - `UpdateInIndex` uses 0x200010101 (225164-225165, reached from `CmsTable::UpdateRow` through
    vtable+0x68, 114187). This path serves `RotateContainers`.
  - `UpdateInIndexTuActiveGen` uses 0x10101 (149859-149860).
- In `InvokeTableMethodInternal` the primary is called first:
  58333 `iVar14 = (*param_4)(param_3,*(undefined8 *)(this + 0x30),param_5);`.
  The `+0x28` copy follows in the same call: 58262 `iVar15 = (*param_4)(param_3,*(undefined8 *)(this + 0x28),param_5,0x100);`.
  The status merge is 58257-58258 `if ((-1 < iVar14) && ((iVar15 < 0 \|\| ...))) { iVar14 = iVar15; }`.
- The `UpdateFailoverTableRow` lambda (112549 onward) pins the key in the given tree. It then updates in
  place when the value length is unchanged (112594-112595, vtable+0x68), else deletes and re-adds
  (112600 vtable+0x60, then 112603 vtable+0x58).
- Both copies receive the bytes from one `_CmsRow`, whose value pointer is `entry+0x250` (41853-41856).
- The Q1 flag writers change only the in-memory entry and set `[0x18] \| 1`. They do not touch either
  table. The row reaches the tables at the checkpoint, in `PersistContainerCacheWorker`:
  - for dirty entries (41702), when `[0x18] & 2` is clear: 41857 `CmsFailoverBPlusTable::UpdateFailoverTableRow(*(CmsFailoverBPlusTable **)(this + 0x10),param_1,(_CmsRow *)&local_b0);`;
  - otherwise `PersistNewContainer` (41881), which uses `InsertRow`, so `AddToIndex`, op 0x101.
  - The dirty bit is cleared only on success (41860-41862). A failure aborts the top-level action
    (41868-41870).
- When the second copy is written: in the same `InvokeTableMethodInternal` call, right after the primary,
  inside the caller's top-level action. Each copy's root goes into its own checkpoint slot (217067/217068).
  `CmsFailoverBPlusTable::UpdateTree` forwards only to `+0x20` (129548
  `lVar1 = (**(code **)(**(longlong **)(this + 0x20) + 0x40))();`). How the `+0x28` tree's pages are flushed is
  therefore **not settled** by that function. `PersistCheckpointCaches` handles both copies' page caches
  (55472-55476).
- 17134 has the same design with a parameter pack: `PersistContainer` → `CmsFailoverBPlusTable::UpdateInIndex`
  (17134:31811-31813) with mode 3 (60163 `local_b8[0] = 3;`). Mode 3 calls the primary `+0x30` (60638)
  and then `+0x28` (60663-60666 `if (*(int *)param_5 - 2U < 2) { ... UpdateInIndexAction(this,param_1,*(CmsBPlusTable **)(this + 0x28),`).
- 29574 is the same as 9818: `PersistContainer` inlines `InvokeTableMethodInternal(pCVar2,0x101,...)` with
  the `UpdateFailoverTableRow` lambda (29574:180668-180672). The primary call is at 27536 and the `+0x28`
  call at 27526.

Sequences in the code that can leave the copies different:

1. **26100.9818 / 29574: write to the primary only.** This happens when a copy is marked failed
   (`+0x38 != 0`) and the transaction has flag bit 12. 9818:58315-58324
   `if (((cVar26 != '\0') && (*(longlong *)(this + 0x38) != 0)) && ((*(uint *)param_3 >> 0xc & 1) != 0)) {`
   `*pbVar1 = *pbVar1 \| 0x10;` `local_res10 = CONCAT62(local_res10._2_6_,1);` (the second-copy byte is
   cleared). The same appears at 29574:27504-27507. On 17134 the corresponding test is ctx `+0xc & 0x20000`,
   which sets mode 1 and `\| 0x40000000` (17134:60625-60631). Who sets ctx bit 12 / 0x20000 is
   **not settled** (not traced).
2. **Mount with one copy unreadable.** `InitializeTables` records the copy that failed to initialise in
   `+0x38` (9818:58803-58807). It calls `TriageReviveFromBackup` only if
   `((vol+0xd34 & 2) == 0) && ((vol+0xd34 & 0xa00) == 0)` (58808-58809). But `InitializeVolumeAllocator`
   sets `vol+0xd34 \| 0x200` just before `CmsVolumeContainer::Initialize` (207598) and clears it afterwards
   (207723), so no revive runs at that point. A later 0x101 write with `+0x38` set and no bit 12 falls
   through 58329 to the triage path: the inner top-level action is aborted (58341) and
   `TriageRepairFromBackup(this,param_3,pCVar24,pCVar25)` runs (58452); on success
   `+0x30 = +0x20; +0x38 = 0;` and commit (58486-58488), then a retry. The failure branches go to
   `FUN_1401c6d40` / `FUN_1401c6db4`, which are not readable here (**not settled**).
3. **Secondary fails, primary succeeds.** If the secondary call returns -0x3ffffe58, the code goes to
   58266-58267 and then to the abort/triage path (58340 onward). Any other error is propagated to the
   caller (58257-58258), which aborts its top-level action (41868-41870). Whether the abort undoes the
   primary's change in its page is **not settled** (I did not read `AbortTopLevelAction`).
4. **17134 only: an in-place edit of the primary's row.** In `FixupMinstore31_32_33_ContainerEntryFlags`,
   for a container not in the cache (`GetContainerReference(...,'\x01',...)`, a cache-only lookup: 17134:34480-34482
   `if (param_4 != '\0') { ... return -0x3fffffcc; }`), the row is pinned through the failover table
   (17134:204505 `CmsTable::PinRow(this_01,param_1,(_CmsRow *)_Dst,1,(_CmsRow *)local_150,local_a8,`).
   The lambda then edits +0x14 in the returned buffer (204507 `pSVar5 = local_138;`, 204513 the lambda,
   198224 the store). In 17134's `CmsFailoverBPlusTable::PinInIndex` the caller's output row is the
   primary's: the second copy's pin uses a local row/stack (60976 `local_c8 = local_138;`) and is released
   right after the dispatch (60989-60990 `CmsBPlusTable::UnpinInIndex(*(CmsBPlusTable **)(this + 0x28),param_1,local_c0);`).
   I found no line that copies the edit into the `+0x28` copy, so on this path the lines show root 8
   keeping the old +0x14. Whether a later mechanism re-syncs it is **not settled**.
5. `UpdateInIndexTuActiveGen` (0x10101) writes both copies even when `+0x38` is set (byte 2 passes 58329).
   It touches only value+0x50..+0x50+k*16, not +0x14.

No line I read compares the two copies' row contents. `InitializeTables`' lambda only initialises each
tree and records a -0x3ffffe58 failure (126948-126958).

Conclusion: Every Container Table write goes through `CmsFailoverBPlusTable::InvokeTableMethodInternal`.
It applies one row buffer (`entry+0x250`) first to the primary (`+0x30`, which is the root-7 tree when
both copies loaded) and then to `+0x28` (the root-8 tree), in the same call and top-level action. The Q1
flag writers only dirty the cached entry; the checkpoint's `PersistContainerCacheWorker` then writes both
copies through `UpdateFailoverTableRow`. The code can leave different +0x14 values:
(a) on 26100/29574, when a copy is marked failed and the transaction has flag bit 12, only the primary is
written;
(b) after a mount that recorded a failed copy, until a triage repair succeeds;
(c) on 17134, when `FixupMinstore31_32_33_ContainerEntryFlags` edits a non-cached row in the primary's
pinned buffer only.
Whether an aborted second write rolls back the first is not settled.

## Q4. Row creation

`PersistNewContainer` (9818:228652-228718; 29574 export is the same) writes **no value field itself**.

- It inserts the entry's existing bytes. 228691 `local_58 = (*(int *)(this + 0x18c) + *(int *)(param_2 + 0x29c) + 5) * 0x10;`
  sets the value length = (k + ranges + 5) * 16. 228692 `local_68 = 0x10;` sets the key length.
  228693-228694 `local_60 = pSVar3; local_50 = pSVar3;` point both the key and the value at
  `entry+0x250` (228683). 228695 calls `CmsTable::InsertRow(*(CmsTable **)(this + 0x10),param_1,(_CmsRow *)&local_68,0x62,`.
- After success it adds `{u64 id, 1}` to the range map at `this+0x218` (228684, 228688, 228702) and clears
  the entry's bits 0 and 1: 228708 `param_2[0x18] = (SmsContainer)((byte)param_2[0x18] & 0xfc);`.
- For k = 4 and one range that gives 160 bytes; for k = 8, 224 bytes.

Who builds the bytes of a new row:

- **`CreateNewBaseContainerForCache`** (9818:274293 onward) is the only setter of entry `[0x18] \| 2` that I
  found (274402 / 274404), which is what routes an entry to `PersistNewContainer` (41767, 41881).
  - The constructor first zeroes `entry+0x250..+0x2a7` (152217 `memset(this + 0x250,0,0x58);`), and
    274335 zeroes the units and the four range slots.
  - Fields it then writes:

    | value offset | entry line | content | width |
    |---|---|---|---|
    | +0x00 | 274375 `*(__uint64 *)(pSVar10 + 0x250) = param_3;` | container id (`GetNextContainerId` if 0, 274372-274373) | u64 |
    | +0x08 | 274376 `*(undefined4 *)(pSVar10 + 600) = 0;` | 0 | u32 |
    | +0x0C | 274377 `*(undefined4 *)(pSVar10 + 0x25c) = 1;` | 1 | u32 |
    | +0x14 | 274391/274393 | Q1 #15 | u32 |
    | +0x18 | 274401 `*(undefined4 *)(pSVar10 + 0x268) = *(undefined4 *)(*(longlong *)(this + 8) + 0x54);` | volume value `+0x54` | u32 |
    | +0x20 | 274397 | `GetTotalAllocated`, or 0xffffffff when `this+0x78 & 8` | u32 |
    | +0x24 | 274399 | 0, or 0xffffffff | u32 |
    | +0x28 | 274398 | 0, or 0xffffffff | u32 |
    | +0x3C | 274407 `*(undefined4 *)(pSVar10 + 0x28c) = *(undefined4 *)(pSVar10 + 0x268);` | only on the SMR branch | u32 |
    | +0x4C | 274378 `*(undefined4 *)(pSVar10 + 0x29c) = 1;` | range count | u32 |
    | +0x50+k*16 | 274381-274382 | `{*(u64*)param_2, *(u64*)(param_2+8)}`, the region's range | u64,u64 |
  - +0x10 (byte) is not written on this path, so it stays 0 from the memset.
- **`RealRangeToContainerRange`** (9818:41253 onward) builds a row and inserts it directly.
  - It allocates a (k+6)*16 buffer and zeroes it (41369-41375).
  - Fields:
    - +0x00 = id (41378 or 41381, u64);
    - 41388 `*(undefined4 *)((longlong)_Dst + 0xc) = 1;`;
    - 41389 `*(CmsVolumeContainer *)(_Dst + 2) = *this;` (byte +0x10 = the first byte of
      `CmsVolumeContainer`, which the constructor sets to 1 at 225668 `*this = (CmsVolumeContainer)0x1;`);
    - 41390 `*(int *)(_Dst + 3) = (int)uVar17;` (+0x18, u32: the volume value `+0x54`, or the range length);
    - 41391 `+0x4c = 1`;
    - 41393-41395: +0x20/+0x28/+0x24 = 0xffffffff when `this+0x78 & 8`;
    - 41397: +0x14 `\| 0x2000`;
    - 41398-41403: range at +0x50+k*16.
  - Row: 41405-41408 `local_f8 = CONCAT44(..., 0x10);` `puStack_f0 = _Dst;` `local_e8 = uVar11;`
    `local_e0 = _Dst;`, then 41409 `CmsTable::InsertRow(..., 100, ...)`. Key and value are again one pointer.
- 17134's `RealRangeToContainerRange` (17134:32177-32212) has the same shape. Value length = unit bytes +
  0x60 (32177). Fields: +0x00 id, +0x0C = 1, +0x10 byte = `*this`, **+0x18 = u64** (32199 `_Dst[3] = uVar11;`),
  +0x4C = 1, range at +0x50+units. It does not write +0x14.

Key:

- The 16 bytes are {u64 container id, u32 0, u32 1}. The lookup key built by `CreateContainerForCache` is
  9818:40981-40985 `uStack_50 = 0x100000000;` `local_f0 = 0x10;` `local_58 = param_2;`.
- The comparator `MatchContainerKeys` (9818:112748; export lines 14-28) compares key+0xC (u32) first,
  then key+0 (u64), then key+8 (u32).

Key and value storage in the B+-tree entry:

- `CmsBPlusTable::AddToIndex` (9818:10327-10359) sets key offset 0x10 and writes
  10330 `*(undefined4 *)(p_Var16 + 8) = 0x100000;` (u16 +8 = 0 and u16 +0xA, the value offset, = 0x10).
- If the key pointer lies inside the value, it stores no separate key: 10354-10357
  `if ((uVar31 < uVar19) \|\| (uVar19 + uVar32 < uVar31)) goto LAB_14000ce5d;`
  `*(short *)(p_Var16 + 4) = ((short)uVar31 - (short)uVar19) + 0x10;`. Only the value is copied
  (10359 `memmove(p_Var16 + *(ushort *)(p_Var16 + 10),*(void **)(pSVar28 + 0x18),`).
- Its size accounting adds nothing for the key in that case (`_SmsIndexEntry::MmsLengthForIndexEntry`
  110243 onward: `if ((*(ulonglong *)(param_3 + 8) <= *(ulonglong *)(param_2 + 8)) && ...) goto LAB_14007e5e5;`).
- With key pointer == value pointer this gives key offset = value offset = 0x10 and one copy of the
  bytes. That matches the on-disk row header in the brief.

Conclusion: `PersistNewContainer` inserts the cached entry's bytes unchanged. Its key and value pointers are
the same storage (`entry+0x250`), key length 16, value length (k + ranges + 5)*16 (160 / 224 for k = 4 / 8,
one range). The value is built by `CreateNewBaseContainerForCache`:
- +0x00 id u64, +0x08 0 u32, +0x0C 1 u32;
- +0x14 flags, +0x18 the volume value `+0x54` u32;
- +0x20/+0x24/+0x28 counts u32 (or 0xffffffff), +0x3C on SMR, +0x4C range count = 1;
- the units zeroed, then the range {u64,u64} at +0x50+k*16.

`RealRangeToContainerRange` builds the same layout and also sets byte +0x10 = 1 and +0x14 |= 0x2000.
`AddToIndex` stores a key that lies inside the value only once, which gives key offset = value offset = 0x10.

## Q5. Value +0x20, +0x28 (and +0x24, +0x2C)

26100.9818 (u32 fields; 29574 the same, for example 29574 export `GetNumAllocatedForContainerEntry` 24/29):

- **+0x20 (entry+0x270), u32.** Writers:
  - `AllocateDeallocateRange` 226086 `*(uint *)(param_4 + 0x270) = *(int *)(param_4 + 0x270) + uVar1;`
    (±range length), gated by 226078 `if (((*(uint *)(param_4 + 0x264) & 8) != 0) \|\| ... (*(uint *)(this + 0x78) & 8) == 0)) {`;
  - `UpdateVolumeContainerForCompletedAllocation` 132359 `+=`, same gate (132355-132357);
  - `UpdateCurrentAllocationBitmapForDeleteQueue` 232323 `-=`;
  - `UpdateCountersForDeleteQueue` 267898 `-=` (gate 267894-267896);
  - `MarkContainerFullyAllocatedIfNeeded` 228298 `= vol+0x54`;
  - `CreateNewBaseContainerForCache` 274397;
  - `RealRangeToContainerRange` 41393 (0xffffffff);
  - `PersistCompactionExtentsNoAbort` 275015.

  Readers: `GetNumAllocatedForContainerEntry` 43234 `*param_4 = *(ulong *)(param_2 + 0x20);` (only when
  bit 3 is set or `this+0x78 & 8` is clear; otherwise it walks the allocator, 43222-43230);
  `RefreshContainerAllocationStatusInContainerEntry` 43458; `PersistContainerCacheWorker` 41626;
  `MarkContainerFullyAllocatedIfNeeded` 228288; `CanCompactCompressContainer` 273490; `DeleteContainer` 129422.
- **+0x28 (entry+0x278), u32.** Writers:
  - `AllocateDeallocateRange` 226098 `+=` when param_7 and the region's flag bit 9 is clear (226092); this
    is **not** gated by `this+0x78`;
  - `UpdateVolumeContainerForCompletedAllocation` 132370;
  - `UpdateCountersForDeleteQueue` 267904 `-=`;
  - `PersistContainerCacheWorker` 41751-41753 `if (((local_e4 < local_e0) && ((*(uint *)(pSVar25 + 0x264) & 8) == 0)) && ((*(uint *)(this + 0x78) & 8) == 0)) { *(ulong *)(pSVar25 + 0x278) = local_e4; }`
    (lowered to the +0x20 value);
  - `CreateNewBaseContainerForCache` 274398;
  - `RealRangeToContainerRange` 41394;
  - `PersistCompactionExtentsNoAbort` 275016 (= 0).

  Readers: `GetNumAllocatedForContainerEntry` 43237 `*param_5 = *(ulong *)(param_2 + 0x28);`;
  `CanCompactCompressContainer` 273491.
- **+0x24 (entry+0x274), u32** (adjacent; not asked). Written by 274399, 41395 and 275095. Read by
  `DeleteContainer` 129420, `ReadEntireCompressedContainer` 229336 and `CollectCompactedContainerExtents` 273936.
- **+0x2C (entry+0x27c).** No access found: `rg "0x27c"` on 9818 hits only a WPP constant (426112), and
  29574 has no hit. I found no value-relative `+0x2c` access in the `_SmsContainerEntry` functions I
  checked. That this is a complete absence is **not settled**: I searched these patterns, not every alias.
- `this+0x78 & 8` is set by `MigrateNumAllocatedToAllocationStatusFlags` once it has walked all rows
  (9818:228448 `*(uint *)(this + 0x78) = *(uint *)(this + 0x78) \| 8;`). After that, rows with bit 3 clear
  no longer have +0x20 updated by the allocation paths, the counts are walked from the allocator, and new
  rows get 0xffffffff in +0x20/+0x24/+0x28.

17134 (u64 fields):

- +0x20 = entry+0xb0, **u64**. Writers: `AllocateDeallocateRange` 17134:200471
  `*(longlong *)(local_res20 + 0xb0) = *(longlong *)(local_res20 + 0xb0) + lVar3;`;
  `FreeLcnsFromBitmapFastest` 98351 `-=`; `CompactAndCompressContainer` 203224/203231 (and the row buffer
  203075 `local_1c0[4] = local_1c0[4] - ...`); `MarkContainerFullyAllocatedIfNeeded` export line 26
  `*(ulonglong *)(local_res8 + 0xb0) = (ulonglong)*(uint *)(*(longlong *)(this + 8) + 0x50);` (only if it
  is non-zero, line 25).
- +0x28 = entry+0xb8, **u64**. Writers: 200475 `+=` (if param_6); 98354 `-=`; 31689-31690
  (`PersistContainerInfoDuringCheckpoint`: `if (*(ulonglong *)pSVar3 < *(ulonglong *)(pSVar13 + 0xb8)) { *(ulonglong *)(pSVar13 + 0xb8) = *(ulonglong *)pSVar3; }`).
  Readers: `CompactAndCompressContainer` 201575; `DestageContainers` 227577.
- So on 17134, +0x2C is the upper half of the u64 at +0x28.

Conclusion: On 26100.x and 29574, value+0x20 and +0x28 are u32 counters.
- +0x20 is incremented and decremented by allocate/free paths, set full by
  `MarkContainerFullyAllocatedIfNeeded`, and read by `GetNumAllocatedForContainerEntry`, Refresh and the
  compaction logic. All of these work only while bit 3 is set or `this+0x78 & 8` is clear.
- +0x28 is changed by allocate/free paths when the region's flag bit 9 is clear, and is lowered at the
  checkpoint to the +0x20 value when larger.
- Both are 0xffffffff in new rows once `this+0x78 & 8` is set.
- No access to +0x2C was found on 26100.9818 or 29574.
- On 17134 both fields are u64 with the same roles, so +0x2C is the high half of +0x28.

End (UTC): Sat Nov 28 22:12:21 UTC 2026
