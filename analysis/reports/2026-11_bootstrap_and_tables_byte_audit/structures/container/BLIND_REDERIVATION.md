Start (UTC): Sat Nov 28 21:49:03 UTC 2026

# Blind re-derivation: container-table row value bytes 0x14..0x17 (R1) and 0x18..0x1B (R2)

Inputs read: `BLIND_BYTES_FULL.txt` (8 rows); the driver export `driver_export/container/<Function>/<build>.c`;
the whole decompilations `win10_e38fe4ac` (17134), `win11_26100_9818_7113ffc2` (26100.9818),
`insider_67a922ae` (29574). Nothing else was opened. Paths below: `D17` = `analysis/static/decompiled/win10_e38fe4ac/refs_win10.decomp.c`,
`D9818` = `analysis/static/decompiled/win11_26100_9818_7113ffc2/refs.decomp.c`,
`D29574` = `analysis/static/decompiled/insider_67a922ae/winsider-refs.decomp.c`, `X/` = `analysis/reports/v1.14.2/driver_export/container/`.

Search method and its limit: every access to the in-memory copy's offset (+0x264 / +0x268 on 26100/29574, +0xa4 / +0xa8 on 17134) and to the
entry pointer's +0x14 / +0x18 was listed with `rg` in the three whole decompilations and assigned to its function via the index TSV; hits in
unrelated structures (FCB, SCB, IRP context, ZSTD, dirty-table, etc.) were discarded by their function and type. The other nine builds were read only through the
15 exported functions. A write through a computed pointer, or a whole-structure copy other than the ones cited, could have been missed.

## 0. Locating the value, and the in-memory copy the driver works on

Row header, as `CreateContainerForCache` parses it (D9818:41000-41006, row flags `+8` without bit 0x40):
`+4` u16 key offset, `+6` u16 key length, `+8` u16 flags, `+0x0A` u16 value offset, `+0x0C` u32 value length.

All 8 rows: key offset 0x10, key length 0x10, flags 0, **value offset 0x10**, value length 0xA0 (rows 1-4, 176-byte rows) or 0xE0
(rows 5-8, 240-byte rows); 0x10 + value length = the row size at `+0`. The key is the first 16 bytes of the value. So
**R1 = row bytes 0x24..0x27, R2 = row bytes 0x28..0x2B.**

The value is a byte image of a region of the driver's in-memory container object (`SmsContainer`), which is how most of the code reaches it:

- 26100.x / Insider: entry = `SmsContainer + 0x250`.
  - `PersistNewContainer` inserts the row with key = value = `param_2 + 0x250` and value length `(this+0x18c + param_2+0x29c + 5) * 0x10`
    (`X/PersistNewContainer/26100.9818.c:33,41`; the same in 8115/8521/8972/9444/9549/9711 and 29574/29659/29683).
  - `PersistContainerCacheWorker` rewrites it the same way, `pSStack_a8 = local_d0 + 0x250` / `UpdateFailoverTableRow` (D9818:41853-41857).
  - `CreateContainerForCache` loads it back with `memmove(pSVar10 + 0x250, pvVar12, (N+5)*0x10 + count*0x10)` (D9818:41093).
  - So on these builds value+0x14 = `SmsContainer+0x264` and value+0x18 = `SmsContainer+0x268`.
- 17134: entry = `SmsContainer + 0x90` (`local_b0 = local_res20 + 0x90`, length `N*16 + (+0xdc + 5)*0x10`, D17:31804-31807). So value+0x14 =
  `+0xa4` and value+0x18 = `+0xa8`.
- Cross-check on the bytes: value+0x4C (row 0x5C) = 1 in all 8 rows (the range count, `+0x29c` / `+0xdc`). With the value length
  `(N + 1 + 5) * 16`, N = 4 for 0xA0 and N = 8 for 0xE0. That puts the one range at value+0x50+N*16 = value+0x90 / +0xD0 (row 0xA0 / 0xE0),
  which is where the 16-byte {start, length} pair sits in every row.

| row | vol | cluster | R1 (u32) | bits set in R1 | R2 (u32) | value+0x1C..0x1F | range at value+0x50+N*16 {start, length} | value+0x20 / +0x28 (u32) |
|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 4096 | 0x00000000 | none | 0x00004000 | 0 | {0x70000, 0x4000} | 0 / 0 |
| 2 | 1 | 4096 | 0x00000001 | 0 | 0x00004000 | 0 | {0x18000, 0x4000} | 0x4000 / 0x4000 |
| 3 | 2 | 4096 | 0x00002000 | 13 | 0x00004000 | 0 | {0x64000, 0x4000} | 0xFFFFFFFF / 0xFFFFFFFF |
| 4 | 2 | 4096 | 0x00004200 | 9, 14 | 0x00004000 | 0 | {0x20000, 0x4000} | 0xFFFFFFFF / 0xFFFFFFFF |
| 5 | 3 | 65536 | 0x00002000 | 13 | 0x00000400 | 0 | {0xE8CC00, 0x400} | 0xFFFFFFFF / 0xFFFFFFFF |
| 6 | 3 | 65536 | 0x00004001 | 0, 14 | 0x00000400 | 0 | {0x4000, 0x400} | 0xFFFFFFFF / 0xFFFFFFFF |
| 7 | 4 | 4096 | 0x00002000 | 13 | 0x00004000 | 0 | {0x70000, 0x4000} | 0xFFFFFFFF / 0xFFFFFFFF |
| 8 | 4 | 4096 | 0x00004001 | 0, 14 | 0x00004000 | 0 | {0x18000, 0x4000} | 0xFFFFFFFF / 0xFFFFFFFF |

## R1: value bytes 0x14..0x17

### (a) Width and type

R1 is a **u32 bit set**. Every access found is `*(uint *)(x + 0x264)` (26100.x, Insider) or `*(uint *)(x + 0xa4)` (17134), read-modify-written with
`|`, `&`, or recomputed and stored whole. It is also read straight off the entry: `*(uint *)(param_2 + 0x14)` in `GetNumAllocatedForContainerEntry`
(`X/GetNumAllocatedForContainerEntry/26100.9818.c:23`, the same in all 11 builds there), `*(uint *)(param_3 + 0x14)` in `UpsertHeatForUntrackedContainer`
(D9818:248831), and `*(uint *)((longlong)pvStack_120 + 0x14)` on the raw row in `CreateContainerForCache` (D9818:~41049). A new in-memory container
starts at 0: `SmsContainer::SmsContainer` does `memset(this + 0x250, 0, 0x58)` (D9818:152217); 17134 `RealRangeToContainerRange` does
`memset(_Dst, 0, uVar6)` before building the row (D17:32183).

### (b) Writers and readers, one bit at a time (only the bits seen in the 8 rows: 0, 9, 13, 14)

**Bit 0 (0x1)**: seen in rows 2, 6 and 8.
- Writer `CmsVolumeContainer::SetContainerStationary`. Only if bit 3 is clear: `if ((*(uint *)(local_28[0] + 0x264) & 8) == 0)`
  (`X/SetContainerStationary/26100.9818.c:24`). Then `*(uint *)(local_28[0] + 0x264) = *(uint *)(local_28[0] + 0x264) | 1;` (:35) and the
  dirty bit `[0x18] |= 1` (:36). Before that it passes the container's range to `CmsVolumeAnalyzer::UpdateStationaryContainersBitmap` (:31-32).
  With bit 3 set it returns -0x3fffff45 (0xC00000BB) (:40). The same body is in 17134 (`X/.../17134.c:27,39-41`, on +0xa4), all 26100 builds
  (identity group B) and 29574/29659/29683 (`X/.../29574.c:24,34-35`).
  - Unsafe variant, same test and same write: 17134 `SetContainerStationaryUnsafe` (D17:210145), 29574 (D29574:298687).
  - Inlined in undo replay: 26100.9818 `CommitUndoRecords` case 0x22, record type 1 (D9818:14656 bit-3 test, 14671-14672
    `*(uint *)(local_res8 + 0x264) = *(uint *)(local_res8 + 0x264) | 1;`). 17134 `CommitUndoRecords` case 0x25, type 1, calls
    `SetContainerStationaryUnsafe` (D17:34750-34753).
- Condition at the caller: `CmsVolume::PrePopulateSystemAllocator` walks the ranges of a system allocator (`param_2`) and, per container id, calls
  `if (param_2[0x1ec] == (CmsAllocator)0x2) SetContainerStationary(...) else SetContainerHasGlobalTableData(...)` (D9818:209633-209637).
  When it is asked to log instead, it writes an undo record 0x22 whose type field is `(param_2[0x1ec] == 2)` (D9818:209620-209629), which
  replays to bit 0 for 1 and to bit 9 for 0. The same holds in 29574 (D29574:210126-210143, undo 0x23). In 17134 it branches on `param_3 == '\0'`
  for bit 0 (D17:182664-182668). The two 26100.9818 callers pass the allocator at `CmsVolume+0xca0` (`PrePopulateCAA`, D9818:209415) and at
  `+0xca8` (`PrePopulateSAA`, D9818:209475). Which of the two carries byte `+0x1ec` == 2 was not traced (the byte is copied from the first byte of
  `SmsNewAllocatorParameters` in `CmsAllocator::CmsAllocator`, D9818:261880).
- Clearer: none found in any of the three builds (no `& 0xfffffffe` and no recompute that drops it).
- Readers (26100.9818): a set bit 0 keeps the container out of rotation (`RotateContainers`, D9818:230282-230284, status -0x3ffffdd3), out of
  compaction (`CanCompactCompressContainer`, D9818:273500), out of heat tracking (`GenerateHeatKeyAndData`, D9818:246410;
  `UpsertHeatForUntrackedContainer`, D9818:248832), and out of free-container reservation (`FindFreeContainerAndReserve`, D9818:227683). It also skips
  integrity-bitmap work (`SetContainerRangeValid`, D9818:81427; `ProcessNonCompactionDeleteQueueEntry`, D9818:63937; `ProcessDeleteQueueEntry`, D9818:284031).

**Bit 9 (0x200)**: seen in row 4.
- Writer `CmsVolumeContainer::SetContainerHasGlobalTableData`. The structure matches bit 0's: requires bit 3 clear (`X/SetContainerHasGlobalTableData/26100.9818.c:24`),
  calls `UpdateStationaryContainersBitmap` (:31-32), then `*(uint *)(local_28[0] + 0x264) = *(uint *)(local_28[0] + 0x264) | 0x200;` (:35);
  0xC00000BB if bit 3 is set (:40). Present in 17134 (`X/.../17134.c:27,41-42`, `uVar4 | 0x200` on +0xa4), all 26100 builds and 29574-29683.
  - Unsafe variant: 17134 D17:209955, 29574 D29574:298516.
  - Undo replay: 26100.9818 `CommitUndoRecords` case 0x22, type 0 (D9818:14628, 14643-14644); 17134 case 0x25, type 0 (D17:34745-34748).
- Condition at the caller: the `else` branch of the same `PrePopulateSystemAllocator` test (allocator byte `+0x1ec` != 2 on 26100.9818/29574;
  `param_3 != 0` on 17134).
- Clearer: none found.
- Readers: the same set as bit 0 (each of the cited conditions tests `(x >> 9 & 1)` next to `(x & 1)`).

**Bit 13 (0x2000)**: seen in rows 3, 5 and 7.
- Writers (26100.x, Insider). Each one sets the bit **iff the container's allocated-cluster count is 0**:
  - `CreateNewBaseContainerForCache`, only when `(*(uint *)(this + 0x78) & 8) != 0` (CmsVolumeContainer):
    `uVar7 = ~-(uint)(_Var11 != 0) & 0x2000 | *(uint *)(pSVar10 + 0x264) & 0xffffdfff;` with `_Var11 = GetTotalAllocated(region)`
    (D9818:274388-274391; D29574:337972-337974). In the other branch (bit 8 of +0x78 clear) R1 is not touched and value+0x20 receives the
    allocated count instead (D9818:274383-274386, 274397).
  - `RefreshContainerAllocationStatusInContainerEntry`: `uVar4 = uVar2 & 0xffff9fff | ~-(uint)(local_res18[0] != 0) & 0x2000 | uVar4;`
    (`X/RefreshContainerAllocationStatusInContainerEntry/26100.9818.c:50-51`). The count comes from an allocator walk when bit 3 is clear and
    `this+0x78 & 8` is set (:30), otherwise from value+0x20 (`+0x270`, :43). The same code is in all 11 builds of the export (8115-9974, 29574-29683).
  - `PersistContainerCacheWorker`: `if (local_e8 == 0) uVar21 = 0x2000;` ... `*(uint *)(pSVar25 + 0x264) = uVar22;` (D9818:41632-41640, under
    `[0x19] & 0x10`; D29574:95744-95752).
  - `CmsAllocator::MigrateNumAllocatedToMAA`: `uVar4 = ~-(uint)(_Var2 != 0) & 0x2000 | *(uint *)(param_4 + 0x14) & 0xffffdfff;` on the
    entry itself, from the allocator region's `GetTotalAllocated` (D9818:265355-265356). It is called per row by
    `MigrateNumAllocatedToAllocationStatusFlags` for rows with bit 3 clear (D9818:228424-228437), which at the end sets `this+0x78 |= 8`
    (D9818:228448). That routine runs from `PostRedoProcessing` when `(volume+0xd34 & 2) == 0`, the 16-bit value of bytes `volume+0x844:+0x845` is
    above 0x306, and `this+0x78 & 8` is still clear (D9818:68805-68808).
- Clearer: `MarkContainerFullyAllocatedIfNeeded` clears it when it sets bit 14 (`& 0xffffdfff`, `X/MarkContainerFullyAllocatedIfNeeded/26100.9818.c:41`;
  the same in all 26100 builds and in 29574/29659/29683).
- 17134: **no writer and no reader found**. No access to +0xa4 with 0x2000, `>> 0xd`, or 0xffffdfff/0xffff9fff, and its
  `MarkContainerFullyAllocatedIfNeeded` reports emptiness from value+0x20 instead (`*(bool *)param_6 = lVar2 == 0;`, `X/.../17134.c:34-36`).
- Readers (26100.9818): `MarkContainerFullyAllocatedIfNeeded` returns it as `*param_6` (:50). `RotateContainers` refreshes, then refuses when bit 13
  is set and `IsRegionDurablyFree` is false (D9818:230375-230380). `GenerateHeatKeyAndData` and `UpsertHeatForUntrackedContainer` skip a container
  with bit 13 (D9818:246409, 248831). `PersistContainerCacheWorker` sets bit 8 when bit 13 is set and the range area is not all zero (D9818:41756-41763).

**Bit 14 (0x4000)**: seen in rows 4, 6 and 8.
- Writers (26100.x, Insider). Each one sets the bit **iff allocated count == R2, or free count == 0**:
  - `CreateNewBaseContainerForCache` (same `+0x78 & 8` branch): `= ~-(uint)(_Var11 != 0) & 0x4000 | uVar7 & 0xffffbfff;` with
    `_Var11 = GetTotalFree(region)` (D9818:274392-274393; D29574:337975-337976).
  - `RefreshContainerAllocationStatusInContainerEntry`: `if (local_res18[0] == *(int *)(param_2 + 0x268)) uVar4 = 0x4000;`
    (`X/.../26100.9818.c:47-48`, all 11 builds).
  - `PersistContainerCacheWorker`: `if (local_e8 == *(int *)(pSVar25 + 0x268)) uVar22 = 0x4000;` (D9818:41636-41637; D29574:95748).
  - `MigrateNumAllocatedToMAA`: `if (_Var2 == *(__uint64 *)(pSVar5 + 8)) uVar3 = 0x4000;`, which compares the region's allocated count with region+8
    (D9818:265357-265361).
  - `MarkContainerFullyAllocatedIfNeeded` sets it unconditionally once its early exits are passed: `| 0x4000` (`X/.../26100.9818.c:40`). The early
    exits are bit 13 set with `[0x19] & 0x10` clear in allocator mode (:35), or value+0x20 == 0 in count mode (:28-29). In count mode it first stores
    value+0x20 = `CmsVolume+0x54` (:37-38). Its one caller found is a lambda of `CmsAllocator::TriageGlobalAllocatorUpdateFromContainerState` (D9818:262266).
- Clearers: the recomputations above (`& 0xffff9fff` / `& 0xffffbfff`) when the condition is false.
- 17134: **no writer and no reader found** (the same searches as for bit 13). 17134's `MarkContainerFullyAllocatedIfNeeded` writes value+0x20
  (u64 `+0xb0`) = `CmsVolume+0x50` instead of a flag (`X/.../17134.c:25-26`).

Other R1 bits have writers but are clear in all 8 rows: 0x2 (`PersistCompactionExtentsNoAbort`), 0x8 (`= 8`, same function; it gates the count source
above), 0x40/0x400 (`SetContainerReserved`), 0x80 (`PinCurrentAllocationBitmapForDeleteQueue`), 0x100 (`SetContainerStationaryForChecksumMismatch`,
`PersistContainerCacheWorker`), 0x800 (`|= 0x880`, `CacheContainerInitialAllocationBitmap` and others), 0x1000 (17134 `CompactAndCompressContainer`).
They were not analysed further.

### (c) The 8 rows against this reading

- Bit 3 is clear in all 8 rows, so the driver takes each row's allocated count from the allocator when `CmsVolumeContainer+0x78 & 8` is set, and from
  value+0x20 otherwise (`GetNumAllocatedForContainerEntry`, Refresh).
- **Volumes 2, 3 and 4 (rows 3-8)**: value+0x20, +0x24 and +0x28 are 0xFFFFFFFF. That is the value `CreateNewBaseContainerForCache` stores in the
  `+0x78 & 8` branch (D9818:274394-274399), the branch that maintains bits 13/14. Each of the six rows carries **exactly one** of bit 13 / bit 14,
  never both. Both could only appear together if R2 were 0, and the reading predicts one or none per row. Rows 3, 5 and 7 have bit 13 (allocated
  count 0). Rows 4, 6 and 8 have bit 14 (allocated == R2). The allocated counts themselves live in the allocator, not in these bytes, so empty and
  full cannot be checked against a count here.
- Rows 4, 6 and 8 also carry bit 9 (row 4) or bit 0 (rows 6, 8). The reading allows that: bits 0/9 are set per container by `PrePopulateSystemAllocator`
  independently of 13/14. None of the empty (bit 13) rows carries 0 or 9. That is an observation on 6 rows, not a rule found in the code.
- **Volume 1 (rows 1-2)**: value+0x20 holds a count (row 1: 0; row 2: 0x4000 = R2) and +0x28 likewise. This is the count-mode layout, and neither bit 13
  nor bit 14 is set. That is consistent with 17134, which has no writer of these bits and whose `MarkContainerFullyAllocatedIfNeeded` stores value+0x20 =
  clusters-per-container (row 2: 0x4000). It is also consistent with a 26100/Insider driver that never refreshed these two rows: in count mode
  `CreateNewBaseContainerForCache` leaves 13/14 alone. Had a 26100 Refresh or `PersistContainerCacheWorker` status pass run on them with these counts,
  it would have set bit 13 on row 1 and bit 14 on row 2. Row 2's bit 0 has a writer in every build read.
- Row 1 = 0: no bit set; possible under every build read.

Conclusion: R1 (value 0x14..0x17) is a u32 set of per-container flags, read and written as `uint` by every build read (17134, 26100.8115-.9974, Insider
29574/29659/29683; whole-program search only on 17134, 26100.9818 and 29574). Of the bits seen:
- **Bit 0 (0x1)** and **bit 9 (0x200)** are set once each (no clearer found) by `SetContainerStationary` and `SetContainerHasGlobalTableData` (or
  their undo replays and Unsafe variants), only while bit 3 is clear. Each also marks the container's range in the volume analyzer's stationary-containers
  bitmap. Which bit is set depends on the system allocator being pre-populated (byte `+0x1ec` == 2 gives bit 0 on 26100.9818/29574; `param_3 == 0`
  gives bit 0 on 17134). Both bits exclude the container from rotation, compaction, heat tracking and reservation.
- **Bit 13 (0x2000)** = the container's allocated-cluster count is 0, and **bit 14 (0x4000)** = the allocated count equals R2 (free count 0). Both are
  computed by `CreateNewBaseContainerForCache`, Refresh, `PersistContainerCacheWorker` and `MigrateNumAllocatedToMAA`; `MarkContainerFullyAllocatedIfNeeded`
  sets 14 and clears 13. They are maintained only on 26100.x/Insider, in the mode where `CmsVolumeContainer+0x78` bit 3 is set (entered by the migration
  at `PostRedoProcessing`). 17134 has no writer or reader of either.

The 8 rows fit this reading: 6 rows in allocator mode with exactly one of 13/14, and 2 count-mode rows with neither. Not settled:
- which allocator (CAA at +0xca0 or SAA at +0xca8) carries `+0x1ec` == 2, so whether bit 0 versus bit 9 tracks one particular system allocator;
- whether volume 1's rows were last written by 17134 or by a later driver that never refreshed them;
- whether the empty/full bits of rows 3-8 still match the allocator, which these bytes cannot show.

## R2: value bytes 0x18..0x1B

### (a) Width and type

- **26100.x and Insider: u32.** Written `*(undefined4 *)(pSVar10 + 0x268)` and read `*(uint *)` / `*(int *)(x + 0x268)` or `*(uint *)(param_3 + 0x18)`
  on the entry. No access to value+0x1C..0x1F (`+0x26c`) was found in any container function of 26100.9818 or 29574 (the `+0x26c` hits are other
  structures). The constructor zeroes it (D9818:152217 memset of +0x250..+0x2A7), and a reload copies whatever the disk holds.
- **17134: u64 over value 0x18..0x1F.** Written `_Dst[3] = uVar11;` with `_Dst` a `__uint64 *` (D17:32199). Read
  `lVar2 = *(longlong *)(local_res8 + 0xa8);` (D17:34363).
- The 8 rows have value+0x1C..0x1F = 0, so both widths give the same numbers here.

### (b) Writers and readers

Writers:
- 26100.9818 `CreateNewBaseContainerForCache`: `*(undefined4 *)(pSVar10 + 0x268) = *(undefined4 *)(*(longlong *)(this + 8) + 0x54);` (D9818:274401).
  The value is copied to `+0x28c` on the SMR path (D9818:274407). 29574 is the same: `uVar10 = *(undefined4 *)(*(longlong *)(this + 8) + 0x54);` ...
  `*(undefined4 *)(pSVar11 + 0x268) = uVar10;` (D29574:337983, 337986). No other writer of +0x268 was found in either build, apart from the
  whole-value reload `memmove` (D9818:41093).
- The source `CmsVolume+0x54` is set only by `CmsVolume::SetClustersPerContainer(param_1)`: `*(int *)(this + 0x50) = iVar1;` (the count of trailing zero
  bits of param_1) and `*(ulong *)(this + 0x54) = param_1;` (D9818:212541-212542; D29574:281676).
  - `UpdateContainerSizeIfNeeded` calls it when +0x54 is still 0, with `uVar1 = 0x4000000` unless volume flag `+0xd34 & 0x800000` is set (then the
    passed size): `SetClustersPerContainer(this,(ulong)(uVar1 / *(uint *)(this + 0x44)))` (D9818:132709-132714; D29574:188494-188498).
  - `CmsVolume+0x44 = 1 << param_2` and `+0x40 = param_2` (constructor, D9818:202335-202336). +0x40 is the shift the code uses to turn an LCN
    into bytes (e.g. D9818:248836), so +0x44 is bytes per cluster.
  - Other callers: `InitializeStorageTier`, from the SMR band size (D9818:207096), and `MsInitializeVolume`, from a passed size (D9818:196430).
- 17134 `CmsVolumeContainer::RealRangeToContainerRange`, when it creates a container row: `_Dst[3] = uVar11` (D17:32199). Here `uVar11` is
  `(ulonglong)uVar12` with `uVar12 = *(uint *)(volume + 0x50)` when no id is passed (D17:32162-32163). If an id is passed, `uVar11 = param_3[1]`, the
  requested range length (D17:32175). In both cases the same value is the length of the range written at value+0x50+N*16 (D17:32201-32207). The 17134
  `SetClustersPerContainer` stores the count at +0x50 (D17:55038-55039). Its `UpdateContainerSizeIfNeeded` passes `0x4000000` (`0x10000000` when
  `+0xb5c & 0x800000`) divided by +0x44 (D17:46399-46402).

Readers (each one uses R2 as the container's capacity in clusters):
- `RefreshContainerAllocationStatusInContainerEntry` sets bit 14 iff the allocated count `== *(int *)(param_2 + 0x268)` (`X/.../26100.9818.c:47`; all 11 builds).
  `PersistContainerCacheWorker` does the same (D9818:41636; D29574:95748), and so does its split-off tail `FUN_1401c5f26` (D9818:374288).
- `PinContainerRange`: `uVar2 = *(uint *)(pSVar13 + 0x268);` with `lVar6 = container_id << (+0x50 + 1)`, then
  `if (lVar6 + uVar2 < end) param_5[1] = (lVar6 - start) + uVar2;`. It clips a range to the container's span (D9818:14983-14992; D29574:93302-93311).
  17134 does the same with the u64 (D17:34363-34372).
- `GenerateHeatKeyAndData`: `(uint)(iVar3 * 100) / *(uint *)(lVar5 + 0x268)` (D9818:246455; D29574:313519). `UpsertHeatForUntrackedContainer`:
  `(local_res8[0] * 100) / *(uint *)(param_3 + 0x18)`, where `local_res8[0]` is the allocated count from `GetNumAllocatedForContainerEntry` (D9818:248827-248839).
  Both compute a percentage of R2.
- `CanCompactCompressContainer`: compaction is allowed only if `(int)allocated != *(int *)(lVar1 + 0x268)` (or other conditions), i.e. not full (D9818:273503; D29574:337277).

### (c) The 8 rows against this reading

- R2 = 0x4000 on the six rows of 4096-byte-cluster volumes (rows 1-4, 7, 8), and 0x400 on the two rows of the 65536-byte-cluster volume (rows 5, 6).
  0x4000 x 4096 = 0x400 x 65536 = 0x4000000 (64 MiB), the non-SMR default of `UpdateContainerSizeIfNeeded` divided by the cluster size. This holds on
  8 of 8 rows. The rows are identical within each cluster size and differ only between the two cluster sizes.
- R2 equals the length field of the row's one range (value+0x58+N*16) on 8/8 rows (0x4000 / 0x400). This matches 17134's write of the same value to both
  places, and `GetContainerRangesCountFromContainerEntry`'s sum of range lengths (`X/GetContainerRangesCountFromContainerEntry/26100.9818.c:18-25`), which
  for one range equals R2.
- Each range start is a multiple of R2 on 8/8 rows (0x70000 = 0x1C*0x4000, 0x18000 = 6*0x4000, 0x64000 = 0x19*0x4000, 0x20000 = 8*0x4000,
  0xE8CC00 = 0x3A33*0x400, 0x4000 = 0x10*0x400). This fits a container size that is a power of two: 17134 aligns the start with `(int)-uVar12 & *param_3`, D17:32164.
- R2 does not change with the fill state: it is the same in empty (bit 13 / count 0) and full (bit 14 / count 0x4000) rows. On count-mode row 2 the stored
  allocated count (value+0x20 = 0x4000) equals R2, which is the full condition of Refresh's test.

Conclusion: R2 (value 0x18..0x1B) is the container's **size in clusters**: the number of clusters the container spans, the capacity its allocated count is
compared with.
- On 26100.x/Insider it is a u32 written once, at container creation (`CreateNewBaseContainerForCache`), from `CmsVolume+0x54`, the clusters-per-container
  value that `SetClustersPerContainer` stores. It is then read as the full mark (bit 14 of R1), as the clip length of a container range (`PinContainerRange`),
  and as the denominator of the fill percentage.
- 17134 writes and reads the same quantity as a u64 at value 0x18..0x1F, equal to the length of the range written into the same row.

All 8 rows hold 0x4000000 bytes / cluster size (0x4000 at 4 KiB, 0x400 at 64 KiB), equal to their range length. Not settled:
- whether R2 can differ from 64 MiB / cluster on an SMR volume (where `+0x54` comes from the band size) or on a 17134 volume with `+0xb5c & 0x800000`
  (256 MiB), since no such row is in the input;
- whether 17134's id-supplied path, which sets R2 to the requested range length, can produce a container smaller than clusters-per-container;
- whether any writer outside the three whole decompilations (the other nine builds) changes R2 after creation.

End (UTC): Sat Nov 28 22:02:01 UTC 2026
