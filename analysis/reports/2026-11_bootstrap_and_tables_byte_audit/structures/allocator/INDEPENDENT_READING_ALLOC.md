Start (UTC): Sun Nov 29 05:35:29 UTC 2026

# Allocator rows (roots 1, 2, 12) and the allocator summary: an independent second reading of refs.sys

What this covers: driver decompilations only. No disk image was opened. The main build is 26100.9818. 17134 is
covered as the v3.4 driver, and 29574 is read for its differences. Other builds are covered only where an export
IDENTITY group or a diff is cited.

Sources and how they are cited:

- `X/` = `analysis/reports/v1.14.2/driver_export/allocator/`. For example, `X/RegionExToBPlusRow/26100.9818.c:73`
  is line 73 of that export file. An export file's line n is decompilation line (header line + n - 2).
- `W11` = `analysis/static/decompiled/win11_26100_9818_7113ffc2/refs.decomp.c` (26100.9818)
- `W10` = `analysis/static/decompiled/win10_e38fe4ac/refs_win10.decomp.c` (17134)
- `INS` = `analysis/static/decompiled/insider_67a922ae/winsider-refs.decomp.c` (29574)

Notation: "row +N" means byte N of a row value as it is stored. "region +N" is the driver's in-memory
`SmsAllocationRegionEx` (26100 and Insider). "Slot n" is the u64 at summary offset 8n. In memory the summary is at
`this+0x18+8n` on 26100/Insider and at `*(this+0x28)+8n` on 17134.

## 0. Frame: the in-memory region, the allocator kinds and their roots

The row-to-region mapping on 26100.9818 is in `X/BPlusRowToRegionEx/26100.9818.c` (all lines quoted under Q2):
- region +0x00 and +0x08 come from row +0x00 and +0x08 (lines 20-22).
- region +0x10 (u32) comes from row +0x10 (u16) (line 23).
- region +0x24 (u16 flags) comes from row +0x12 (lines 24-25). Bit 0x200 is then derived (lines 38-44).
- region +0x18 (u64) comes from row +0x16 (u16) (lines 26-30).
- region +0x38 is a pointer to the row's bitmap (lines 31-37).

**Kinds on 26100.9818 (`this[0x1ec]`).**
- The constructor sets the kind from byte 0 of the parameter block: `CVar1 = *(CmsAllocator *)param_1;` and
  `this[0x1ec] = CVar1;` (W11:261879-261880).
- `CmsVolume::InitializeVolumeAllocator` builds three parameter blocks:
  - `local_f8[0] = 0x101;` with `local_e8 = SmsCheckpointRecord::GetGlobalTableRoot(pSVar13,2,...)` and `local_d8 = 0x20;`
  - `local_c0[0] = 0x202;` with `local_b0 = ...GetGlobalTableRoot(pSVar13,0xc,...)` and `local_a0 = 0x22;`
  - `local_88[0] = 0x103;` with `local_78 = ...GetGlobalTableRoot(pSVar13,1,...)` and `local_68 = 0x21;`
  - (W11:207548-207557)
- Each allocator is stored at vol+0xc88+(kind-1)*8: `uVar6 = *(byte *)(puVar22 + -10) - 1;` (W11:207564, 207571).
- The pointers are then copied: `*(this + 0xca0) = *(this + 0xc90)`, `*(this + 0xca8) = *(this + 0xc88)`,
  `*(this + 0xcb0) = *(this + 0xc98)` (W11:207580-207582).
- The three are initialised as `InitializeAllocator(*(this + 0xcb0), ..., local_88)` (W11:207621-207622), then
  `(..., local_c0 ...)` (W11:207652), then `0xca8` with `pSVar19 = local_f8` (W11:207653-207655).

| kind | checkpoint root | id | volume slot |
|------|-----------------|----|-------------|
| 1 | 2 | 0x20 | vol+0xca8 |
| 2 | 12 (0xc) | 0x22 | vol+0xca0 |
| 3 | 1 | 0x21 | vol+0xcb0 |

Kind 4 comes from `CmsIntegrityState::Initialize` with `GetGlobalTableRoot(...,0xb,...)`, `local_30 = 0xe080;` and
`local_58 = 0x104;` (W11:283947-283952). That is root 0xb, outside this question. Kind 4 appears below only where code
tests "kind 3 or 4".

The constructor also sets `*(uint *)(this + 0x1f0) = SVar3 == SVar2 | uVar7;`, where `uVar7 = 2` unless
`1 < (byte)(kind - 3)` (W11:261883-261889). So bit 1 of `+0x1f0` is set on kinds 3 and 4.

**17134.** The root references are taken as chkp + *(u32*)(chkp + 0x98 / 0x9c / 0xc4):
- `local_88 = ... (local_108 + 0xc4) + local_108;`
- `local_c8 = ... (local_108 + 0x98) ...;`
- `local_108 = ... (local_108 + 0x9c) ...;`
- (W10:52818-52820)

26100 indexes roots as `this + *(uint *)(this + uVar1 + param_1 * 4)` with `uVar1 = 0x94;` (W11:155284, 155289). On
that indexing, offsets +0x98, +0x9c and +0xc4 are roots 1, 2 and 12.

- The root-1 block has `local_98 = 0x100;`, so its byte 0x31 is 1 (W10:52826). `CreateOneAllocator` turns that block
  into a `CmsGlobalAllocator`: `if ((param_2[0x30] == 0) && (param_2[0x31] != 0))`,
  `CmsAllocatorBase(..., '\0','\0','\x01', ...)` and `CmsGlobalAllocator::_vftable_` (W10:53090, 53099, 53102). It is
  stored at vol+0xb08 (`pCVar7 = this + 0xb08; ... local_a8 = pCVar7;` W10:52816, 52830).
- The base constructor packs these flags: `(((param_4 & 1) * 2 | param_5 & 1) * 2 | param_3 & 1) << 2` (W10:93679).
  So on 17134, `this+0x20 & 8` identifies the root-1 allocator.
- Root 2 goes to vol+0xb10 (`local_f0[1] = this + 0xb10;` W10:52824). Root 12 goes to vol+0xb00
  (`local_68 = this + 0xb00;` W10:52823).

Conclusion: on 26100.9818, kind 1 is built from root 2, kind 2 from root 12 and kind 3 from root 1. On 17134 the root-1
allocator is the `CmsGlobalAllocator` (flag 0x8). The 17134 root-number mapping rests on the 0x94 root-offset base as
26100 indexes it (W11:155284-155289); 17134 itself uses the literal offsets.

## Q1. Writers of a row's value

### 26100.9818: `CmsAllocator::RegionExToBPlusRow` (the only row-value builder on 26100)

This is the only function that builds an allocator row value from a region. Its single caller is `PersistRegion`
(`lVar8 = RegionExToBPlusRow(this,param_1,param_2,(CmsRowWithBuffer *)this_01);` X/PersistRegion/26100.9818.c:190).

**Size.** `if (((byte)param_2[0x24] & 1) != 0) { uVar16 = *(longlong *)(param_2 + 8) + 7U >> 3; uVar10 = (int)uVar16 + 7U & 0xfffffff8; }`
then `uVar9 = uVar10 + 0x18;` (X/RegionExToBPlusRow/26100.9818.c:38-42). The value is 24 bytes, plus ceil(+0x08 / 8)
rounded up to 8 when region flag bit 0 is set.

**Pre-zeroing.** `*(undefined8 *)(((ulonglong)uVar9 - 8) + (longlong)puVar12) = 0;` (line 73). Only the last 8 bytes of
the value are zeroed:
- On a 24-byte row that is +0x10..+0x17.
- On a bitmap row it is the last 8 bytes of the bitmap area.

**Key and value pointers.** `*(ulonglong *)param_3 = CONCAT26(uStack_52,0x10); *(undefined8 **)(param_3 + 8) = puVar12;`
(lines 76-77), with `*(undefined8 **)(param_3 + 0x18) = puVar12;` (line 70). See Q3.

**+0x00, +0x08:** u64 copies of region +0x00 and +0x08: `uVar3 = *(param_2 + 8); *puVar12 = *(undefined8 *)param_2; puVar12[1] = uVar3;`
(lines 78-80).

**+0x10:** `*(undefined2 *)(puVar12 + 2) = *(undefined2 *)(param_2 + 0x10);` (line 81). This writes the low 16 bits of
the u32 at region +0x10.

**+0x12:** `*(ushort *)((longlong)puVar12 + 0x12) = *(ushort *)(param_2 + 0x24) & 0xf;` (line 90). These are the low
4 bits of the region flags.

**+0x14:** `*(undefined1 *)((longlong)puVar12 + 0x14) = 0x18;`, written only inside `if (((byte)param_2[0x24] & 1) != 0)`
(lines 92-93). On a row with no bitmap, +0x14 is never written and stays 0 from line 73.

**+0x15:** `*(char *)((longlong)puVar12 + 0x15) = ((*(ushort *)(param_2 + 0x24) & 0x200) != 0) + '\x01';` (line 91).
It is 1, or 2 when region flag 0x200 is set.

**+0x16:** written only when region flag 0x200 is set:
```
if ((*(ushort *)(param_2 + 0x24) & 0x200) != 0) {
  if (*(longlong *)(param_2 + 0x18) == *(longlong *)(param_2 + 8)) { *(...)(puVar12 + 0x16) = 0xffff; }
  else { *(...)(puVar12 + 0x16) = *(undefined2 *)(param_2 + 0x18); } }
```
(lines 82-89). The value is the low 16 bits of region +0x18, or 0xffff when region +0x18 equals region +0x08.

When 0x200 is clear, +0x16 is not written:
- On a 24-byte row it is 0 (line 73).
- On a bitmap row it keeps whatever the row buffer held. The buffer is the per-slot `CmsRowWithBuffer` at
  `param_1 + uVar15 * 0x50 + 0xb70` (X/PersistRegion/26100.9818.c:104). On exit `PersistRegion` clears only the header
  and the slot bit (lines 427-431) and leaves the heap buffer to be reused. A buffer from `operator_new`
  (X/RegionExToBPlusRow/26100.9818.c:57) is not zeroed by this code.

Where region +0x18 and 0x200 come from:
- `BPlusRowToRegionEx` (Q2).
- `MigrateNumAllocatedToMAA`: `*(ulonglong *)(this_00 + 0x18) = (ulonglong)*(uint *)(param_4 + 0x28);` and
  `... | 0x200;`, which takes the u32 at container entry +0x28 (W11:265351-265352). Its only caller passes the kind-3
  allocator: `CmsAllocator::MigrateNumAllocatedToMAA(*(CmsAllocator **)(*(longlong *)(this + 8) + 0xcb0),param_1);`
  (W11:228436-228437). That caller then sets the volume container's `+0x78 |= 8` (W11:228448).
- `Extend`: `if ((this[0x1ec] == 3) && ((*(...)(... + 0xcb8) + 0x78) & 8) != 0)) VVar4 = (Value)(uVar2 | 0x200);`
  (W11:264002-264007).
- `AdjustNonCompactibleAllocated` adds to it: `*(longlong *)pSVar1 = *(longlong *)pSVar1 + param_1;`
  (W11:121376-121379).
- It is used in place of a container counter when 0x200 is set:
  `if ((*(ushort *)(this + 0x24) >> 9 & 1) == 0) { ... (param_4 + 0x278) += ... } else { AdjustNonCompactibleAllocated(...) }`
  (W11:132368-132377; the same pattern at W11:226092-226106 and W11:267901-267909).
- `PersistRegion` caps it at the allocated count before writing:
  `if ((ulonglong)(*(longlong *)(param_2 + 8) - lVar11) < *(ulonglong *)(param_2 + 0x18)) { ... *(param_2 + 0x18) = GetTotalAllocated(param_2); }`
  (X/PersistRegion/26100.9818.c:123-131).

**Bitmap.**
- `memmove(puVar12 + 3,*(void **)(param_2 + 0x38),uVar16 & 0xffffffff);` (line 94) copies ceil(+0x08 / 8) bytes from
  the in-memory bitmap.
- `RtlInitializeBitMap(&local_48, +0x14 offset + puVar12, *(undefined4 *)(puVar12 + 1));` (lines 95-96). The bitmap
  covers exactly +0x08 bits.
- `MaskUnmaskRangeAvailability(this,param_1,(_RANGE *)param_2,0x22,(bool *)0x0,(_RTL_BITMAP *)&local_48);` (lines 97-98).
  With 0x22, `MaskUnmaskRangeAvailability` calls `CmsVolume::MaskUnmaskRecentlyDeallocatedTrim(...,param_3 | 0x10)`
  (test `if ((param_3 & 2) != 0)` at W11:132034). Because bit 0 is clear, that function reaches
  `RtlClearBits(param_5,iVar10,...)` (W11:66139). On kind 3 it also calls `MaskUnmaskContainerRangeMap` (W11:66147-66150).
- Both functions clip to the region range: `if (p_Var18 + (longlong)p_Var5 <= p_Var8) ...` and the min/max logic before
  `LAB_14004b7a4` (W11:65906-66130). So on the row being written, the code clears bits inside +0x08 only.

**The padding bits (bits past +0x08).** No 26100.9818 code sets them.
- The bits of the last partial byte are copied as they are from the in-memory bitmap (line 94).
- The bytes after ceil(+0x08 / 8), up to the 8-byte round, are 0 from line 73.

The in-memory bitmap gets its bits past +0x08 from one of these:
- `MakeRegion`: `if (param_4) { memset(*(void **)(param_6 + 0x38),0xff, this+0x1d4 >> 3); ...}`, otherwise
  `memset(...,0,...)` (W11:133663-133667). The `param_4` flag ("all allocated") gives 1s, the free case gives 0s.
- `CopyRegion`: `memset(*(void **)(param_3 + 0x38),0,...)`, then
  `memmove(..., *(param_2 + 8) + 7U >> 3 & 0xffffffff)` (X/CopyRegion/26100.9818.c:68, 85-86). This copies the
  source's last partial byte.
- A bitmap read from a row: `BPlusRowToRegionEx` points region +0x38 into the row (X/BPlusRowToRegionEx/26100.9818.c:35-37).

Which `MakeRegion` callers can create a bitmap whose +0x08 is not the full region size:
- `Extend`: flags `((this+0x1d4) < len) + 1` (W11:264002). Every caller passes `param_3 = false`
  (W11:205289, 205308, 209667, 215099, 283866), so the bitmap starts as 0s.
- `SplitIntoSubRegions`: a bitmap (flag 1) only when `len == this+0x1d4` (`(len != this+0x1d4) + 1`, W11:156550-156552).
- `TryFastRangeOnlyToBitmapConversion`: only `if (*(ulonglong *)(param_2 + 8) == (ulonglong)*(uint *)(this + 0x1d4))`
  (W11:267590).
- `` `TriageGlobalAllocatorUpdateFromContainerState`::<lambda_1> ``:
  `MakeRegion(..., local_res18[0] == '\0', bVar11, ...)` (W11:262288-262290). Its `param_4` depends on run-time state.

**After the write, the consistency check (see Q5):** lines 99-130.

### 26100: other row-value writers

- `PersistRegion` and `TryFastRangeOnlyToBitmapConversion` change region flags before the write. For example, a
  kind-3/4 bitmap region that is fully free or fully allocated is converted with `FreeRegionBitmap(param_2);` and
  `*(ushort *)(param_2 + 0x24) = uVar6 & 0xffde | 2;` (X/PersistRegion/26100.9818.c:148-163). That row is then written
  with +0x12 bit 1 and no bitmap.
- `CmsBPlusTable::AddToIndex` and `MergeRowsInBucketNoAbort` copy the value bytes into the page unchanged
  (`memmove(p_Var16 + *(ushort *)(p_Var16 + 10),*(void **)(pSVar28 + 0x18), ...)` W11:10359-10360). They do not change
  any field.

### 29574: what differs (X/RegionExToBPlusRow/29574.c)

- The buffer comes from `CmsRowWithBuffer::NewLength(param_3,0,uVar11 + 0x18,0,...)` (line 43). That function also
  zeroes the value's last 8 bytes: `*(undefined8 *)(((ulonglong)uVar8 - 8) + lVar7) = 0;` (INS:116838; NewLength begins INS:116754).
- The field writes are the same: +0x10 at line 56, +0x16 only under 0x200 at lines 57-64, +0x12 at line 65, +0x15 at
  line 66, +0x14 = 0x18 at line 68, memmove of ceil bytes at line 69.
- New: on an inconsistency (Q5) it then writes `*(undefined2 *)(puVar2 + 2) = 0;`, which is row +0x10 = 0 (line 111).
  For a bitmap region it also calls `RtlSetAllBits(&local_78)` on the row's bitmap (line 113) and
  `RtlSetAllBits(&local_68)` on the in-memory bitmap (lines 116-117), and sets `*(undefined4 *)(param_2 + 0x10) = 0;`
  (line 119).
- `local_78` was initialised with size `*(undefined4 *)(puVar2 + 1)`, which is +0x08 bits (lines 70-71). Whether
  `RtlSetAllBits` sets bits past `SizeOfBitMap` is ntoskrnl code that is not in these exports, so it is not settled here.
  (The published WRK and ReactOS implementations fill whole 32-bit words. That is outside this evidence set.)
- The 29659 and 29683 exports keep the same zero-and-set-all path (X/RegionExToBPlusRow/29659.c:139-145; X/RegionExToBPlusRow/29683.c:141-147).
  26100.9974 (no symbols, matched by address) has the same field writes (X/RegionExToBPlusRow/26100.9974.c:88-95).

### 17134: rows are written directly; there is no region object

**`CmsRegionFactory::CreateRegion`** (W10:107995-108285):
- `memset(_Dst,0,(ulonglong)uVar19);` zeroes the whole value, padding included (W10:108102).
- `*(ushort *)(_Dst + 0x12) = param_6;` writes the full u16 flags (W10:108107). +0x00 and +0x08 are copied from the range
  (W10:108103-108111).
- +0x10 is written as `*(short *)(_Dst + 0x10) = (short)uVar4;` (length) when flag 2 is clear, or as `min(len,0xffff)`
  when it is set (W10:108112-108121).
- `_Dst[0x15] = (SmsAllocationRegion)0x1;` (W10:108122).
- +0x16, when an allocator is passed: `(short)((*(longlong *)(*(longlong *)(param_1 + 0x18) + 0x670) + 1) % 0x10000)`
  or `*param_9` (W10:108123-108130).
  - vol+0x670 is loaded from the checkpoint's +0x60 (`*(undefined8 *)(this + 0x670) = *(undefined8 *)(lVar5 + 0x60);`
    W10:45475) and written back to it (`*(undefined8 *)(param_1 + 0x60) = *(undefined8 *)(this + 0x670);` W10:58299).
    So on 17134, +0x16 is a 16-bit stamp of (checkpoint +0x60) + 1.
- +0x14: `_Dst[0x14] = 0x18;`, or `DAT_1c0137b94` for an allocator with flag 8 (the root-1 global allocator, whose new
  rows go to its in-memory AVL view) (W10:108143-108150).
- Bitmap:
  - `param_7 & 1`: `*(undefined2 *)(_Dst + 0x10) = 0; RtlSetAllBits(local_80);` (W10:108178-108179).
  - Otherwise, optionally `RtlSetBits(local_80, ...)` (W10:108158) or `RtlSetAllBits(); RtlClearBits(...)` (W10:108161),
    then `uVar19 = RtlNumberOfClearBits(local_80);` and `*(short *)(_Dst + 0x10) = (short)uVar19;` (W10:108165-108167).
  - The RTL bitmap has size +0x08 bits (`RtlInitializeBitMap(local_80,_Dst + (byte)SVar10,*(undefined4 *)(_Dst + 8));`
    W10:108151).
  - Whether `RtlSetAllBits` writes the bits past +0x08 is the same open ntoskrnl point as on 29574: not settled here.
- `*(ushort *)(_Dst + 0x12) = uVar1 | 0x10;` when the row goes into an AVL view (W10:108184).

**`CmsAllocatorBase::SplitRegion`** (W10:196737-196865) builds the two halves:
- `memset(puVar2,0,(ulonglong)uVar7);` (W10:196781, 196808)
- copies the parent's 24 header bytes (`puVar2[2] = puVar1[2];`), which carries +0x12, +0x15 and +0x16 over
- rewrites +0x00 and +0x08, sets `+0x14 = 0x18`, copies bits one at a time inside the length
- sets +0x10 to the clear-bit count: `uVar6 = RtlNumberOfClearBits(local_90); *(undefined2 *)(puVar2 + 2) = uVar6;`
  (W10:196802-196803, 196830-196831)

**`CmsGlobalAllocator::CopyFvRowToBPlus`** (the root-1 rows; X/CopyFvRowToBPlus/17134.c):
- Copies all 24 header bytes from the in-memory ("Fv") row: `puVar2[2] = puVar1[2];` (line 30).
- Sets +0x14 = 0x18 (line 32).
- Copies only floor(+0x08 / 8) bitmap bytes: `memcpy(puVar2 + 3, ..., (ulonglong)puVar1[1] >> 3);` (lines 33-34). The
  buffer comes from `NewLength(param_2,0,uVar5,0,0)` (line 23), which zeroes the value's last 8 bytes
  (`*(undefined8 *)((((ulonglong)(param_2 + 7) & 0xfffffff8) - 8) + lVar3) = 0;` W10:37624-37625).
- So when +0x08 is not a multiple of 8, the last partial byte of a root-1 row is 0, including its in-range bits.
  `CopyBPlusRowToFv` uses the same floor on read (X/CopyBPlusRowToFv/17134.c:46-48).
- Its caller `PersistFilteredView` then clears in-memory flags on the new row:
  `*(ushort *)(local_108 + 0x12) = *(ushort *)(local_108 + 0x12) & 0xffcf;` (W10:98540).

**Other 17134 writers of +0x10/+0x16:**
- The free path of `AllocateFreeSimple`: `RtlClearBits(...); *(uint *)pSVar1 = *(uint *)pSVar1 + local_124;` (+0x10) and
  `*(short *)(pSVar16 + 0x16) = (short)*(... + 0x670) + 1;` (W10:90383-90389).
- `PopulateAndCreateBitmapRegionInFilteredView` (W10:98198, 98305), `AllocateFreeRangeRegion` (W10:195612) and
  `MigrateAllocationBitmapState` (W10:206374) also write +0x16 stamps.
- +0x15 is written only as 1 (W10:108122; `param_7[0x15] = (SmsAllocationRegion)0x1;` in `PinRow`, W10:207009).

Conclusion:
- **26100.9818.** `RegionExToBPlusRow` writes +0x00/+0x08 (u64), +0x10 (u16 from the u32 region count), +0x12 (u16 =
  flags & 0xf), +0x14 (0x18 only on bitmap rows, otherwise 0) and +0x15 (1 + flag 0x200).
  - It writes +0x16 only under 0x200: the low 16 bits of region +0x18, or 0xffff for "= +0x08". That count is fed from
    container entry +0x28 and maintained on kind 3.
  - Without 0x200, +0x16 is 0 on 24-byte rows and not written on bitmap rows.
  - It copies the bitmap's last partial byte from memory and leaves the rest of the round-up zero. No 26100 code sets
    the padding bits as such.
- **29574.** The same field writes, plus a fail-safe that zeroes +0x10 and sets all bitmap bits after an inconsistency.
- **17134.** +0x15 is always 1, and +0x16 is a 16-bit stamp of (checkpoint +0x60) + 1. Its root-1 Fv-to-B+ copy drops
  the last partial bitmap byte.
- **Not settled:** which code produced 1s in the padding bits. On 26100 they come only from a `memset 0xff` region or a
  row that already had them. On 17134 and 29574 it depends on how `RtlSetAllBits` treats bits past `SizeOfBitMap`.

## Q2. Readers of +0x10, +0x12, +0x14, +0x15, +0x16 and the bitmap

### 26100.9818

**Direct row readers.**
- `BPlusRowToRegionEx` (X/BPlusRowToRegionEx/26100.9818.c) is called from every `EnumerateBPlusTable<...>` instance,
  for example `BPlusRowToRegionEx(param_1,pCVar4,(_CmsRow *)&local_128,(SmsAllocationRegionEx *)&local_1a8);` at
  W11:260769 (rebuild), 260613, 261078, 201243, 201404, 217845, 283120 and 283276.
- `ReplaceRowsInBucket` has an inlined copy of the same decode (W11:150224-150246).
- `PersistRegion` reads one bit of the existing row (below).

Field by field:

**+0x10.** `*(uint *)(param_3 + 0x10) = (uint)*(ushort *)(puVar2 + 2);` (line 23). It is used through
`GetTotalFree`, all kinds:
```
_Var1 = (__uint64)*(int *)(this + 0x10);
if ((((byte)this[0x24] & 2) != 0) && (_Var1 != 0)) { _Var1 = *(__uint64 *)(this + 8); }
```
(W11:123986-123991). `GetTotalAllocated` returns `*(this + 8) - lVar1` (W11:128987-128993).
- On a bitmap row, +0x10 is the free count.
- On a row with +0x12 bit 1, a non-zero +0x10 means "all +0x08 free" and 0 means "none free".
- Readers: rebuild sums `GetTotalFree` into slot 2 (Q4); allocation decrements it
  (`*piVar1 = *piVar1 + -uVar8;` W11:106253); the checks of Q5.

**+0x12.** `*(ushort *)(param_3 + 0x24) = uVar5;` (line 25). The full u16 is kept, except for bit 0x200 (below).
- Bit 0 means a bitmap is present: `if ((uVar5 & 1) == 0) { lVar4 = 0; } else { lVar4 = +0x14 + puVar2; }` (lines 31-37).
  It also selects the write size (Q1).
- Bit 1 is the range-only meaning of +0x10 in `GetTotalFree`.
- `PersistRegion` reads the stored row's bit 1: `if ((*(byte *)(lStack_120 + 0x12) & 2) != 0) { ... DeleteFromIndex(...) ...}`.
  The old row is then deleted and re-added instead of merged (X/PersistRegion/26100.9818.c:390-400).
- Bits 2 and 3 (0x4, 0x8) are set and cleared through `ReserveRegion`, `| (ushort)param_2` / `& ~(ushort)param_2`
  (W11:266676, 266681). Its callers:
  - `CmsVolumeContainer::FindFreeContainerAndReserve` (W11:227689)
  - `PersistCompactionExtentsNoAbort` with 8 (W11:275131)
  - `UnreserveContainerAndRegion` with 0xc, false (W11:232233)
- Bits 2 and 3 are read in two places:
  - `PersistRegion`, which collapses a bitmap only when `(uVar6 & 0xc) == 0` (X/PersistRegion/26100.9818.c:148-149, 195).
  - `QueryRangeState`'s lambda: `((uVar1 >> 2 & 1) != 0 && (*(uint *)param_1[4] & 2) != 0)) || ((uVar1 >> 3 & 1) != 0 && ... & 4)`
    leads to `RtlSetBits(...)`, which reports the range as not available (W11:262156-262161).

**+0x14.** Read only when +0x12 bit 0 is set. It is the byte offset of the bitmap inside the value (line 35). The row
writer fixes it at 0x18.

**+0x15.** `if ((this[0x1ec] == (CmsAllocator)0x3) && (1 < *(byte *)((longlong)puVar2 + 0x15))) { uVar5 = uVar5 | 0x200; } else { uVar5 = uVar5 & 0xfdff; }`
(lines 38-43; the same in `ReplaceRowsInBucket`, W11:150241-150246). It matters only on kind 3 (root 1). On kinds 1
and 2 it is read and dropped.

**+0x16.** `uVar1 = *(ushort *)(puVar2 + 0x16); *(ulonglong *)(param_3 + 0x18) = (ulonglong)uVar1; if (uVar1 == 0xffff) { *(param_3 + 0x18) = *(param_3 + 8); }`
(lines 26-30). It is loaded on every kind, but every user of region +0x18 found on this build is gated on 0x200, so only
kind 3:
- The 0x200 branches of allocation and deallocation (W11:132368-132377, 226092-226106, 267901-267909).
- The `PersistRegion` cap (X/PersistRegion/26100.9818.c:123-131).
- The two checks in Q5.
- A 17134-written row has +0x15 = 1, so on 26100 its stamp in +0x16 lands in region +0x18 without 0x200 and is not used
  by those paths.

**Bitmap.** Region +0x38 points at the row's bits (line 37). It is used under region flag bit 0:
- allocation: `RtlInitializeBitMap(&local_38,*(... + 0x38), *(... + 8));` then `RtlSetBits` (W11:106240, 106248)
- `QueryRangeState` (W11:262073)
- Scrub (W11:262420)
- `AbortAllocatedLcns` (W11:262519)
- copying into a fresh buffer by `CopyRegion` (X/CopyRegion/26100.9818.c:84-87)

Each such `RtlInitializeBitMap` is sized to region +0x08.

**Gaps between rows.** On allocators with `+0x1f0 & 2` (kinds 3 and 4), `EnumerateBPlusTable` turns the gap before a row
into a region with `local_198 = 0;` (+0x10 = 0) and `local_184 = 2;` (+0x24 = 2, range-only). With container flag 8 on
kind 3 it uses `local_184 = 0x202; local_190 = pCVar8;` (+0x18 = gap length) (W11:260746-260755). A missing range
therefore reads as fully allocated.

### 17134

- **+0x10 and +0x12 bit 1.** `GetRegionTotalFree`:
  `if ((((byte)param_1[0x12] & 2) != 0) && (*(short *)(param_1 + 0x10) != 0)) { return *(__uint64 *)(param_1 + 8); } return (ulonglong)*(ushort *)(param_1 + 0x10);`
  (W10:106188-106191). Rebuild sums it (W10:196468).
- **+0x12 bit 0** chooses a bitmap in the size computations (X/CopyFvRowToBPlus/17134.c:20-21, CreateRegion W10:108056-108058).
- **+0x12 bit 0x10** marks a dirty in-memory row in `PersistFilteredView`:
  `if ((*(byte *)(local_e8 + 0x12) & 0x10) == 0) goto LAB_1c00554b2;` (W10:98534).
- **+0x14** is the bitmap offset, for example `RtlInitializeBitMap(local_68,param_2 + (byte)param_2[0x14],*(undefined4 *)(param_2 + 8));`
  (W10:91512).
- **+0x15:** no 17134 reader was found.
- **+0x16** is read in `AllocateLcnsFromRegion`: `uVar3 = (short)*(... + 0x670) + 1; uVar14 = uVar3 - *(ushort *)(param_2 + 0x16); ... if (uVar7 < 3) {`
  (W10:91515-91523). When the stamp is within 3 of the current checkpoint stamp, the allocator walks the volume's
  recently-deallocated lists (vol+0x4a0 / +0x5c8, W10:91536-91541) before it uses the bits. It does this for every
  allocator (the `this + 0x20 >> 3` test, W10:91524-91530, only picks the lock).

### 29574

`BPlusRowToRegionEx` is the same normalised text on 26100.8115 through 26100.9818 and on 29574 (IDENTITY group A;
`diff` printed nothing). 29659 and 29683 differ only in one cast (`if (v1 == 0xffff)`).

Conclusion:
- **+0x10** is the free count, or the all/none flag on range-only rows (+0x12 bit 1), on every kind and on both drivers.
- **+0x12:**
  - bit 0 = a bitmap is present, located at +0x14
  - bit 1 = range-only
  - bits 2/3 = reservation marks set by container reservation and compaction (26100), which block collapsing and are
    reported as unavailable
- **+0x15 > 1** turns on region flag 0x200, only on kind 3 (root 1) on 26100 and Insider. No 17134 reader was found.
- **+0x16:**
  - On 26100 it loads into region +0x18 (0xffff means = +0x08), which only kind-3 code with 0x200 uses: a per-region
    count kept instead of the container's +0x278 counter.
  - On 17134 it is a checkpoint-clock stamp that gates a recently-deallocated lookup.
- **The bitmap** is used in place through region +0x38, sized to +0x08 bits.

## Q3. The key

The key is formed from the region range. On 26100.9818:
- `*(ulonglong *)param_3 = CONCAT26(uStack_52,0x10);` sets the row's key length to 0x10.
- `*(undefined8 **)(param_3 + 8) = puVar12;` sets the key pointer to the value buffer.
- `*(undefined8 **)(param_3 + 0x18) = puVar12;` sets the value pointer to the same buffer.
- (X/RegionExToBPlusRow/26100.9818.c:70, 76-77)

The value then begins with region +0x00 and +0x08 (lines 78-80). So the key is the value's first 16 bytes: u64 +0x00
(the range start) and u64 +0x08 (the range length). 29574 does the same: `*(undefined4 *)param_3 = 0x10; *(undefined8 **)(param_3 + 8) = puVar2;`
(X/RegionExToBPlusRow/29574.c:51-52), with the value pointer set by `NewLength` to the same buffer.

On 17134:
- CreateRegion: `local_58[0] = 0x10; local_50 = _Dst; local_48 = uVar19; local_40 = _Dst;` (W10:108132-108135).
- `CopyFvRowToBPlus` and `SplitRegion` use `*(undefined4 *)param_2 = 0x10` / `NewLength(this_00,0,uVar7,0x10,0)`, with
  the key at the value start (X/CopyFvRowToBPlus/17134.c:23-26; W10:196778, and `NewLength`'s
  `*(longlong *)(this + 8) = lVar3;` W10:37608 and value pointer `lVar3 = ((ulonglong)uVar6 & 0xfffffff8) + lVar3;` with key length 0, W10:37622-37623).

How the B+ tree stores a key that points inside the value, on 26100.9818 (`CmsBPlusTable::AddToIndex`):
```
*(undefined2 *)(p_Var16 + 4) = 0x10;
*(undefined2 *)(p_Var16 + 6) = *(undefined2 *)pSVar28;
*(undefined4 *)(p_Var16 + 8) = 0x100000;
*(undefined4 *)(p_Var16 + 0xc) = *(undefined4 *)(pSVar28 + 0x10);
```
(W11:10327-10331). In order: key offset 0x10; key length; u16 +8 = 0 and u16 +0xa = value offset 0x10; value length.

Then, when the key pointer lies inside `[value, value + length]`:
`*(short *)(p_Var16 + 4) = ((short)uVar31 - (short)uVar19) + 0x10;` (W11:10354-10357), followed only by the value copy
`memmove(p_Var16 + *(ushort *)(p_Var16 + 10), ...)` (W11:10359-10360). The separate key copy
`memmove(p_Var16 + 0x10, key, keylen)` is on the other branch (W11:10334-10351). `MergeRowsInBucketNoAbort`, which
`PersistRegion` uses for updates, has the same branch (W11:88345-88351).

17134 `InsertSimple` does the same: `*(undefined2 *)(_Dst + 4) = 0x10; ... *(undefined2 *)(_Dst + 10) = 0x10;`, then
`if (MmsKeyIsInData(...) == 0) { ...value offset moved past a key copy... } else { *(short *)(_Dst + 4) = (key - value) + 0x10; }`
(W10:67957-67977). The entry size for that case is `(*(int *)p_Var2 + 7U & 0xfffffff8) + 0x10` (W10:67804-67810).

Conclusion: the key is u64 start, u64 length: the value's first 16 bytes, made from region +0x00 and +0x08. The row's
key pointer and value pointer are the same buffer, and the index-entry builders store a key that lies inside the value
only once: key offset = value offset = 0x10, no separate key bytes. This holds on 26100.9818 and 17134, and on 29574 for
the row build.

## Q4. The summary

**Where it is and how it is copied (26100.9818, all kinds).**
- `LoadAllocatorSummary` pins the table root (`_SmsIndexRoot`, `local_res8`) and requires
  `*(int *)local_res8 - (uint)*(ushort *)(local_res8 + 4) >= 0x1a0`; otherwise it returns `-0x3ffffefe`
  (X/LoadAllocatorSummary/26100.9818.c:85-87).
- It then copies 0x1a0 bytes from `local_res8 + *(ushort *)(local_res8 + 4)` to `this + 0x18`: three 0x80 blocks plus
  0x20 (lines 108-147).
- `CommitAllocatorSummary` copies the same 0x1a0 bytes back (X/CommitAllocatorSummary/26100.9818.c:116-160), but only
  when `(this + 0x1f0) & 8` is set and the volume is writable (lines 44-48). It then clears that 0x8 bit (lines 164-167).
- The 0x8 bit is set by `MarkAllocatorSummaryDirty(true)`: `*(uint *)(this + 0x1f0) = *(uint *)(this + 0x1f0) | 8;` (X/MarkAllocatorSummaryDirty/26100.9818.c:12).
- `InitializeResources` zeroes the in-memory copy from `memset(local_1a8,0,0x1a0)` (W11:264699-264747).
- 17134 does the same through the pointer `*(this+0x28)`: the `< 0x1a0` check is at X/LoadAllocatorSummary/17134.c:45-47
  and the copy at lines 60-100. Commit writes only when `RtlCompareMemory(...,0x1a0) != 0x1a0` and the page is dirty
  (X/CommitAllocatorSummary/17134.c:65-140).

**Slot 0.**
- 26100: written only by `CmsAllocationZones::PersistToMaaSummary`, on the kind-3 allocator
  (`this_01 = *(CmsAllocator **)(this_00 + 0xcb0);` W11:209044):
  `*(ulonglong *)(this_01 + 0x18) = *(ulonglong *)(this_01 + 0x18) | 2;` (W11:209077).
- It is read by `LoadFromMaaSummary` (W11:208088-208205):
  - `== 0` leads to `UpgradeFromPreRS3`, then `PersistToMaaSummary`.
  - `(slot0 & 3) == 0` leads to `CreateForFormat`.
  - Otherwise zones are read from slot 7 on. If bit 0 is set, it is cleared
    (`& 0xfffffffffffffffe`) and `PersistToMaaSummary` runs again, which sets bit 1.
- 17134: `**(ulonglong **)(param_2 + 0x28) = ... | 1;` in `PersistToSummary` (W10:182367) on the `CmsGlobalAllocator`.
  `LoadFromAllocatorSummary` tests `== 0` → `UpgradeFromPreRS3`, and `(& 1) == 0` → `CreateForFormat` (W10:121975-121985).
- No writer of slot 0 was found for kinds 1 and 2 (roots 2 and 12) on either build.

**Slot 1.**
- `AdjustAllocatorSummary` adds its first argument: `*(longlong *)(this + 0x20) = ... + param_1;`
  (X/AdjustAllocatorSummary/26100.9818.c:14). The only caller with a non-zero first argument is `Extend`, with the
  extended length (W11:264016-264019).
- Rebuild sets it: `*(undefined8 *)(this + 0x20) = local_res8[0];` (X/RebuildAllocatorSummary/26100.9818.c:42). That
  value is the sum of region lengths, `*(longlong *)param_1[1] = *(longlong *)param_1[1] + *(longlong *)(param_2 + 8);`
  (W11:262186).
- 17134: slot 1 is the sum of row lengths. On the global allocator, gaps and the tail up to vol+0x38 are added too
  (W10:196459-196489).
- On kind 3, at load:
  - `if (uVar2 < *(ulonglong *)(this_00 + 0x38)) { iVar7 = -0x3ffffd3c; ...}`
  - if it is larger and the volume is writable, `MsKmeUpdateBootSector(*(_VCB **)(this_00 + 0x30),uVar2)` and return
    `-0x3fffffea`
  - (X/LoadAllocatorSummary/26100.9818.c:89-106; 29574 the same, X/LoadAllocatorSummary/29574.c:75-90)
- 17134: `if (vol+0x38 < local_90[1]) FUN_1c008c2e8(...)` (X/LoadAllocatorSummary/17134.c:48-51). That function calls the
  boot-sector-update callback and prints "Failed to update volume size at boot sector" (W10 `FUN_1c008c2e8`).

**Slot 2.**
- Adjust adds its second argument (line 17). Callers:
  - `Extend` adds `(!param_3) * len` (W11:264019)
  - `AllocateFromCandidate` subtracts `*(p_Var7 + 8)` (W11:121777)
  - `AbortAllocatedLcns` adds the length (W11:262534)
  - `UpdateCountersForDeleteQueue` adds (W11:267929)
- Rebuild sets it to the sum of `GetTotalFree`: `*plVar3 = *plVar3 + _Var2;` (W11:262184), then
  `*(undefined8 *)(this + 0x28) = local_res18;` (export line 43). 17134 does the same at W10:196468 and 196490.
- `QueryFreeClusterCount` reads it: `*param_1 = *(longlong *)(this + 0x28) - *(longlong *)(this + 0x30);` (W11:114843).

**Slot 3.**
- Adjust adds its fourth argument (line 23).
- Only `AddReservationForGlobalStreamReserve` writes it, with `AdjustAllocatorSummary(*(this + 0xcb0),0,0,0,param_1)`
  (W11:203180). `RemoveReservationForGlobalStreamReserve` subtracts at most the current slot 3 (W11:211490-211494).
  Both act on kind 3.
- It is subtracted from slot 2 in `QueryFreeClusterCount` (W11:114843) and added in `ReserveForFailableOperation*`
  (W11:150402, 211649, 211727).

**Slot 4.**
- Adjust adds its third argument (line 20). Every caller is gated on kind 3:
  - `EndAllocationRequest`: `if (this[0x1ec] == 3) { if ((uVar1 & 4) != 0) { AdjustAllocatorSummary(this,0,0,lVar8,0);`
    where `uVar1` = allocation context +0x44 and `lVar8` = the sum of allocated run lengths (W11:81710-81713, 81717, 81748-81751)
  - `AbortAllocatedLcns`: minus the length when `param_4 && kind == 3` (W11:262500, 262534)
  - `ProcessDeleteQueue` and `PersistCheckpointCaches`: minus a per-table counter at +0x348, under `kind == 3`
    (W11:55365-55368, 55598-55601)
- It is returned by `MsQueryVolumeMetadataAllocatedClusterCounts`:
  `*param_2 = *(undefined8 *)(*(longlong *)(param_1 + 0xcb0) + 0x38);` (W11:197270).

**Slots 5 and 6.**
- They are read only by `CmsVolume::SetupGlobalReservations`:
  `lVar6 = *(... + 0xcb0) + 0x40); lVar4 = *(... + 0xcb0) + 0x48);` (W11:212636-212637). Slot 5 is capped by a value
  derived from vol+0xc40, and `ReserveForFailableOperation(..., lVar6 + lVar4, ...)` follows. The results are stored at
  vol+0xe50 / +0xe58 / +0xe60 / +0xe68 (W11:212638-212664).
- 17134 reads the same two slots of the root-1 summary (W10:51710-51711) and stores to vol+0xb98..+0xbb0.
- No writer was found on 26100.9818 or 17134 other than the bulk Load/Commit copy and the `InitializeResources` zeroing.
  The census covered every `CmsAllocator`-typed pointer and every pointer loaded from vol+0xc88..0xcb0 on 26100, and
  `*(X+0x28)+0x28/+0x30` on 17134.

**Slots 7-51 (bytes 0x38..0x19f), kind 3 / root 1 only: the allocation-zone table.**
- `PersistToMaaSummary` (W11:209044-209078):
  - It requires `this[0x15] == 0`, a writable volume and `VersionCheck(0x303)`.
  - `qsort(..., 0x20, MsZoneRangeOrderCompareFn)`, then `memset(this_01 + 0x50,0,0x168);` (the summary from +0x38 to its end).
  - Then, per zone:
    ```
    *(undefined8 *)(this_01 + uVar10 * 0x12 + 0x50) = zone[0];
    *(undefined8 *)(this_01 + uVar10 * 0x12 + 0x50 + 8) = zone[1];
    *(ushort *)(this_01 + uVar10 * 0x12 + 0x60) = ((zone+0x18 & 7) << 5 | zone+0x14 & 0x1f) << 3 | zone+0x10 & 7;
    ```
  - Entries are 18 bytes: u64, u64, u16. At most 20 are written (`if (0x13 < uVar8) break;`).
- 17134 `PersistToSummary` writes the same layout at `+0x38 + n*0x12` and `+0x48 + n*0x12`, also after qsort and
  `memset(... + 0x38,0,0x168)` (W10:182339-182358).
- `LoadFromMaaSummary` decodes them: `lVar2 = *plVar20; lVar5 = plVar20[1];` with the end taken as `lVar2 + lVar5`, so
  start and length. The packed u16 is `& 7`, `>> 3 & 0x1f` and `>> 8 & 7` (W11:208146-208151).
- `UpgradeFromPreRS3` reads the older layout: (u64 start, u64 length) pairs from summary +0x38, up to 8 of them
  (W11:216030-216073).

**Why slot 7 is 0.** Slot 7 is the first u64 of the first zone entry, which is that zone's start. The table is sorted
before each write by `MsZoneRangeOrderCompareFn`, which compares `*(ulonglong *)param_1 < *(ulonglong *)param_2` first
(W11:208865-208881). So slot 7 is the lowest zone start. Both format paths begin their zones at cluster 0:
- `CreateForFormatSmallVolumeOrMetadataOnly`: `*puVar3 = 0;` for zone 0 (W11:204540 and 204565).
- `CreateForFormat` walks from `local_118 = pCVar18;` (`pCVar18 = 0`, W11:204134, 204151), with
  `lStack_110 = vol+0x38` (W11:204142, 204152), and lays zones end to end (W11:204279-204288).
- `LoadFromMaaSummary` only ever extends upward: `if (maxEnd < vol+0x38) { ... Extend(this,param_1,[maxEnd, vol+0x38 - maxEnd]) }`
  (W11:208194-208197).
- Whatever else follows: slot 8 is zone 0's length; slot 9 holds zone 0's packed u16 (bytes 0x48-0x49) and the low six
  bytes of zone 1's start; and so on.

**On kinds 1 and 2 (roots 2, 12),** only slots 1 and 2 have writers: `Extend`, the allocation and free paths, and
Rebuild. Every slot-3/4 writer above is gated on kind 3 or on vol+0xcb0, and the zone table is written only through
vol+0xcb0.

**Builds.**
- `LoadAllocatorSummary`, `CommitAllocatorSummary` and `AdjustAllocatorSummary` are one normalised group across
  26100.8115-.9818 (IDENTITY group B). 29574 differs in text only: its copy and kind-3 check are at
  X/LoadAllocatorSummary/29574.c:70-131, its PersistToMaaSummary writes the same `memset(+0x50,0,0x168)`, entries and
  `| 2` (INS:278674ff, relative lines 31-53), and its Adjust is group B.
- 29659 and 29683 inline `MarkAllocatorSummaryDirty` into Adjust (the diff shows `*(this+0x1f0) |= 8`) and keep the
  same `this+0x20` / `+0x28` rebuild writes (X/RebuildAllocatorSummary/29683.c:46-47).

Conclusion:
- The summary is 0x1a0 bytes (52 u64) at the root's own offset (root +4 u16). It is copied whole on load and commit.
- **Slot 0** holds flags, only on root 1: bit 0 set by 17134, bit 1 set by 26100 and Insider when the zone table is
  written.
- **Slot 1** is the total length the rows cover; on root 1 it is checked against the volume size and can rewrite the
  boot sector.
- **Slot 2** is the free count.
- **Slots 3 and 4** are kind-3 counters, raised and lowered by the global-stream reserve and by flagged allocations /
  deferred deletes.
- **Slots 5 and 6** are read by `SetupGlobalReservations`. No writer was found on 26100.9818 or 17134: not settled
  where they are set.
- **Slots 7-51** are the root-1 allocation-zone table: 20 × 18-byte (start, length, packed type/tier) entries, sorted
  by start.
- **Slot 7** is the lowest zone start, and both format paths start the first zone at cluster 0. Slots 8-15 are zone
  bytes.

## Q5. Consistency checks on these rows

**1. On every row write, 26100.9818.**
- After the bitmap is copied and the recently-deallocated ranges are unmasked, the driver counts the clear bits:
  `uVar16 = RtlNumberOfClearBits(&local_48);` (X/RegionExToBPlusRow/26100.9818.c:99).
- It compares that count with the free count: `_Var7 = SmsAllocationRegionEx::GetTotalFree(param_2); cVar13 = '\x01'; if (_Var7 != _Var5) goto LAB_140017429;`
  (lines 104-108).
- Second test, on kind 3 only:
  `(this[0x1ec] != 3) || (checkpoint +0x78 & 8) != 0 || (flags & 0x200) == 0 || region+0x18 <= GetTotalAllocated`
  clears `cVar15` (lines 112-118). So it fails when region +0x18 is greater than the allocated count.
- On either failure: `if (*KdDebuggerEnabled_exref != ...) { swi(3) ...}`, else
  `MsKmeAllocationInconsistencyEventNotification(vcb, 0x4640271a9e, 0, 0, region+0x18, start, length, flags, region+0x10, clearbits, ...)`
  (lines 119-130).
- The function still returns 0, and the row is written as built (line 131).
- 29574, 29659 and 29683 take the same test, then force the region to "fully allocated": row +0x10 = 0, `RtlSetAllBits`
  on the row and in-memory bitmaps, region +0x10 = 0 (X/RegionExToBPlusRow/29574.c:101-119). The event code differs
  (`0x4640271abe` on 29574).

**2. Scrub, 26100.9818, kind 3 only.**
- Scrub runs only on kind 3: `if ((this[0x1ec] == 3) && ((*(uint *)(param_3 + 0x318) & 1) == 0))`, through
  `WalkAllocator<Scrub>` (W11:266721, 266735).
- For each bitmap region not flagged 0x40, the lambda counts clear bits, then adds the bits that
  `MaskUnmaskRangeAvailability(...,0x23,...)` reports (W11:262416-262431). It compares that against `GetTotalFree`, and
  repeats the kind-3 test of region +0x18 against the allocated count (W11:262432-262441).
- A mismatch calls only `MsKmeAllocationInconsistencyEventNotification(..., 0x4440271379, ...)` (W11:262442-262446). No
  correction follows.

**3. The free-count range on allocation, 26100.9818.**
- `iVar10 = iVar10 + -uVar8; if ((iVar10 < 0) || (*(ulonglong *)(lVar4 + 8) < (ulonglong)(longlong)iVar10)) {`
  → debugger break if one is attached. Otherwise the count is clamped to 0 (negative) or to +0x08 (too large)
  (W11:106255-106267).

**4. The region +0x18 range, 26100.9818.**
- `AdjustNonCompactibleAllocated`: `if (lVar2 + param_1 < 0) { FUN_1401cbb2a(pSVar1,0); ...} if (lVar2 + param_1 <= *(longlong *)(this + 8)) return; FUN_1401cbb2a(...)`
  (W11:121381-121388).
- `FUN_1401cbb2a` breaks into the debugger if one is attached, otherwise stores 0 or the length (W11:387147-387166).
- `PersistRegion` silently caps region +0x18 at `GetTotalAllocated` before every write (X/PersistRegion/26100.9818.c:123-131).

**5. Summary checks at load (Q4).**
- A summary area under 0x1a0 bytes gives `-0x3ffffefe` on all kinds and both drivers
  (X/LoadAllocatorSummary/26100.9818.c:85-87; X/LoadAllocatorSummary/17134.c:45-47).
- Kind 3, slot 1 below the volume size: `-0x3ffffd3c`.
- Kind 3, slot 1 above the volume size: boot-sector update, then `-0x3fffffea` (X/LoadAllocatorSummary/26100.9818.c:89-106).
- The summary is not otherwise checked against the rows. It is rebuilt from the rows only through
  `RebuildAllocatorSummary`, whose callers are `PersistFilteredView`, `TriageSmallAllocator` and a lambda (W11 call-site
  census), and by the 17134 `RebuildSummaryInformation`.

**6. 17134.**
- No comparison between a row's free count and its bitmap was found. The 17134 inconsistency-event function is never
  called from the allocator: the census of `AllocationInconsistency|RtlNumberOfClearBits` finds only `CreateRegion`,
  `SplitRegion` and one compaction check.
- Instead, `CreateRegion` and `SplitRegion` recompute +0x10 from the bitmap whenever they build a row
  (W10:108165-108167, 196802-196803).

Conclusion:
- On 26100.9818, each row write and each kind-3 scrub compares the bitmap's clear-bit count (after unmasking
  recently-deallocated ranges) with +0x10. On kind 3 with 0x200 they also compare region +0x18 with the allocated
  count.
- A mismatch breaks into an attached debugger or raises `MsKmeAllocationInconsistencyEventNotification`. The row is
  still written unchanged.
- 29574, 29659 and 29683 also force the region to fully allocated: +0x10 = 0 and all bits set.
- Free counts and region +0x18 are clamped to [0, +0x08] in memory.
- The summary is checked only for its size, and on root 1 against the volume size.
- 17134 has no such check. It recomputes +0x10 from the bitmap when it builds a row.

End (UTC): Sun Nov 29 06:02:19 UTC 2026
