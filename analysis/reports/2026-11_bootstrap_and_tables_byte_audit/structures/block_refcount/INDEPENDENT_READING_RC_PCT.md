Start (UTC): Sun Nov 29 06:05:57 UTC 2026

# Independent second reading: Block Refcount rows (root 6) and Parent-Child rows (root 4)

Read-only reading of three mass decompilations. No disk image was opened. File keys used below:

- **[17134]** = `analysis/static/decompiled/win10_e38fe4ac/refs_win10.decomp.c` (refs.sys 10.0.17134.1, v3.4 driver)
- **[9818]** = `analysis/static/decompiled/win11_26100_9818_7113ffc2/refs.decomp.c` (refs.sys 10.0.26100.9818, v3.14)
- **[29574]** = `analysis/static/decompiled/insider_67a922ae/winsider-refs.decomp.c` (refs.sys 10.0.29574.1000)

Every statement cites `[build] line`. Offsets are offsets into the row **value** unless stated otherwise.
Status codes are given as the decompiler's signed value plus the hex value; no status name is used as evidence.

General notation, read from the code. The generic `_CmsRow` passed to `CmsTable::InsertRow` is
`{+0x00 u32 key length, +0x08 key pointer, +0x10 u32 value length, +0x18 value pointer}`. This layout is shown by
[9818] 10663-10681 (`*(uint *)(param_2 + 0x10)` value length, `*(param_2 + 8)` key pointer, `*(param_2 + 0x18)` value
pointer, `*(uint *)param_2` key length) and by how every caller below fills it.

Both tables are found from the checkpoint the same way. [9818] 214463-214467: `GetGlobalTableRoot(...,6,...)` then
`CmsBlockRefcount::Initialize`. [9818] 214423 / 214431-214434: `GetGlobalTableRoot(pSVar12,4,_Var34)` then
`CmsObjectTable::InitializeParentChildTable`.

---

## Q1. Block Refcount: every writer of a row value

### 1a. 26100.9818: `CmsBlockRefcount::PersistCacheEntry` builds the 0x820-byte row on the stack

The local declarations, in stack order ([9818] 235099-235104):
```
235099:  undefined8 local_868;
235100:  undefined8 local_860;
235101:  undefined1 local_858;
235102:  undefined8 local_854;
235103:  ushort local_84c [1026];
235104:  ulonglong local_48;
```
The row passed to the table ([9818] 235195-235199):
```
235195:        local_928 = 0x10;            // key length
235196:        local_920 = &local_868;      // key pointer
235197:        local_910 = &local_868;      // value pointer
235198:        local_924 = 0;
235199:        local_918 = 0x820;           // value length
```
So the value occupies stack `-0x868 .. -0x49` (0x868 - 0x820 = 0x48, where `local_48`, the security cookie, starts).
The writes into the value:

| value bytes | stack | line | width | source |
|---|---|---|---|---|
| +0x00..+0x07 | local_868 | [9818] 235189 `local_868 = *(undefined8 *)(param_2 + 0x10);` | u64 | cache entry +0x10 (its start; set to `*param_1 & 0xfffffffffffffc00` at [9818] 234649/234666) |
| +0x08..+0x0F | local_860 | [9818] 235191 `local_860 = 0x400;` | u64 | constant |
| +0x10 | local_858 | [9818] 235192 `local_858 = 1;` | u8 | constant |
| +0x11..+0x13 | -0x857..-0x855 | **no line**: no local is declared there | - | not written |
| +0x14..+0x17 | low half of local_854 | [9818] 235193 `local_854 = CONCAT44(local_854._4_4_,1);` | u32 | constant 1 |
| +0x18..+0x1B | high half of local_854 | [9818] 235194 `CmsRefcountCacheEntry::Get(param_2,(ulong *)((longlong)&local_854 + 4),local_84c);` then [9818] 234172 `*param_1 = *(ulong *)(this + 0x40);` | u32 | cache entry +0x40 |
| +0x1C..+0x81B | local_84c[0..1023] | [9818] 234174 `RtlFillMemoryNonTemporal(param_2,0x800,0,param_2);` or [9818] 234177 `RtlCopyMemoryNonTemporal(param_2,*(longlong *)(this + 0x48),0x800);` | 0x800 bytes | cache entry array at +0x48, or zeros if there is no array |
| +0x81C..+0x81F | local_84c[1024..1025] (-0x4C..-0x49) | **no line** | - | not written |

The pre-loop initialisations do not cover the two gaps. [9818] 235114 `local_858 = 0;` writes one byte. [9818] 235118
`local_854 = 0;` writes +0x14..+0x1B. No other line in the function or in `Get` ([9818] 234170-234180) writes
`-0x857..-0x855` or `-0x4C..-0x49`. The function writes the row with `CmsTable::InsertRow` ([9818] 235203), with
`DeleteRow` plus `InsertRow` ([9818] 235209-235212), or with `CmsTable::UpdateRow` ([9818] 235214). It reaches these
from `CmsBlockRefcount::Persist` ([9818] 130152 `lVar2 = PersistCacheEntry(this,param_1,this_00);`).

What the cache fields hold, as far as the cited lines show:
- Entry +0x48 is a 0x800-byte array of 1,024 u16. [9818] 233982-233988: `ExAllocateFromNPagedLookasideList(&ArraysLookasideList)` then `memset(_Dst,0,0x800)`. The lookaside size is 0x800 ([9818] 234627).
- Entry +0x40 is kept as the running sum of the low 13 bits. In `CmsRefcountCacheEntry::Update`, increment ([9818] 70034 `uVar8 = (uVar3 & 0x1fff) + 1;`, 70052 `*puVar1 = uVar3 + 1;`, 70058 `*(int *)(this + 0x40) = *(int *)(this + 0x40) + 1;`) and decrement ([9818] 70064, 70089, 70094) change the u16 and +0x40 together. Operations 0x08/0x10/0x20 change only bits 15/14 ([9818] 70106 `uVar3 | 0x8000`, 70118 `uVar3 & 0x3fff`, 70131 `uVar3 & 0x3fff | 0x4000`) and leave +0x40 alone. `PopulateCacheEntry` sets +0x40 from the row ([9818] 235407, 235417). This matches the disk fact that +0x18 = sum of `entry & 0x1FFF`.

The two 32-byte "split" rows that `PersistCacheEntry` writes are covered in Q2. Each has the same two kinds of gap.

### 1b. 26100.9818: the other writers of row values

- **`CmsBlockRefcount::OptimizeTablePage`** rewrites rows from a copy of the first 0x20 bytes of an existing row ([9818] 234908-234917). The 0x820 row is converted to 32 bytes at [9818] 234987-234995, adjacent rows are merged at [9818] 235008-235017, and a row is removed at [9818] 234958 `_SmsIndexHeader::MarkIndexEntriesDeleted(this_00,local_res8[0],1);`. Details are in Q2.
- **`CmsBlockRefcount::TriageCorruptChildRef`** inserts 32-byte rows ([9818] 235810). Details are in Q2.
- **`CmsBlockRefcount::SliceRangeOnAbort`** ([9818] 235665-235676) builds a 32-byte value in a caller-supplied buffer `param_4`. It writes +0x00/+0x08 from the range and copies four fields from the source row value (`lVar1 = *(longlong *)(param_2 + 0x18)`):
  ```
  235669:  *(undefined1 *)((longlong)param_4 + 0x10) = *(undefined1 *)(lVar1 + 0x10);
  235670:  *(undefined2 *)((longlong)param_4 + 0x1c) = *(undefined2 *)(lVar1 + 0x1c);
  235671:  *(undefined4 *)((longlong)param_4 + 0x14) = *(undefined4 *)(lVar1 + 0x14);
  235672:  *(undefined4 *)((longlong)param_4 + 0x18) = *(undefined4 *)(lVar1 + 0x18);
  ```
  It does not write +0x11..+0x13 or +0x1E..+0x1F of `param_4`. **Not settled:** who calls it. No call site appears in the decompilation text. The only `SliceRangeOnAbort` reference by name is the stream variant installed as a schema callback ([9818] 155010 `local_38 = CmsStream::SliceRangeOnAbort;` inside `RegisterSchema`). So the buffer the caller passes, and whether its gap bytes are clean, were not read.
- I found no other `CmsTable::InsertRow/UpdateRow/DeleteRow` or `MergeRowsInBucketNoAbort` call inside a `CmsBlockRefcount`/`CmsRefcountCache*` method on 9818. The only ones are [9818] 234958, 234993, 235015 (OptimizeTablePage), 235203, 235209, 235214, 235223, 235232 (PersistCacheEntry), and 235810 (TriageCorruptChildRef). `AdjustRefcount`, `IncrementRefcount`, `ModifyWeakReferences`, `ProcessDeleteQueueEntry` and redo 0x28 work on cache entries. For example, [9818] 69798 `CmsRefcountCache::UpdateEntry`, [9818] 69835 `CmsRefcountCacheEntry::Update`, and [9818] 234156-234157 `AddRedoRecord(param_1,*(CmsBPlusTable **)(this + 8),0x28,...)`.

### 1c. Insider 29574: the same design, with `Get` inlined

Declarations ([29574] 301531-301535):
```
301531:  ulonglong local_868 [2];
301532:  undefined1 local_858;
301533:  undefined8 local_854;
301534:  undefined1 local_84c [2052];
301535:  ulonglong local_48;
```
Writes ([29574] 301628-301642):
```
301628:        local_868[0] = *(ulonglong *)(param_2 + 0x10);
301630:        local_868[1] = 0x400;
301631:        local_858 = 1;
301632:        local_854 = CONCAT44(*(undefined4 *)(param_2 + 0x40),1);
301634:          RtlFillMemoryNonTemporal(local_84c,0x800,0);
301637:          RtlCopyMemoryNonTemporal(local_84c,*(longlong *)(param_2 + 0x48),0x800);
301640:        local_950 = local_868;
301642:        local_958 = 0x820;
```
The unwritten bytes are the same: +0x11..+0x13 (no local at `-0x857..-0x855`) and +0x81C..+0x81F (bytes
2048..2051 of `local_84c`, which no line writes).

### 1d. 17134: a different writer set, with every byte written

On 17134 there is no `PersistCacheEntry`. The writers are `CmsBlockRefcount::InsertEntry`, `InsertEntryArray`,
`UpdateEntry`, `OptimizeRefcountTablePage`, `TriageCorruptChildRef` and `SpliceRangeOnAbort`.

- The 0x820 row comes from `InsertEntryArray` ([17134] 212093-212111):
  ```
  212093:  local_f8[0] = 0x10;
  212094:  local_e8 = 0x820;
  212095:  local_f0 = param_2;
  212096:  local_e0 = param_2;
  212097:  lVar1 = CmsTable::InsertRow(*(CmsTable **)(this + 8),param_1,(_CmsRow *)local_f8,0x32,0x800, ...
  212107:        *puVar2 = *(undefined2 *)(param_2 + 0x1c);          // 0x400 iterations from value+0x1C
  212111:      *(uint *)(local_a0 + 0x18) = (uint)*(ushort *)(param_2 + 0x1c) << 10;
  ```
  The 5th argument 0x800 is the length of a zero-filled tail. The generic `InsertSimple` copies `value length - param_4` bytes and then zero-fills `param_4` bytes ([17134] 67979-67983 `memcpy(_Dst + *(ushort *)(_Dst + 10),*(void **)(param_2 + 0x18),(ulonglong)(*(int *)p_Var2 - param_4));` ... and [17134] 67950 `memset(_Dst + uVar12,0,(ulonglong)param_4);`). So the row gets the 0x20-byte `_SmsBlockRefcountMapEntry` followed by 0x800 zero bytes. The loop at 212104-212110 then sets 0x400 u16 entries in place.
- Every source struct is zeroed first: [17134] 211305-211308 `memset(&local_168,0,0x20);` ... `memset(&local_f8,0,0x20);` (AdjustRefcount), and [17134] 211950, 211991, 212020 `memset(&local_d0,0,0x20);` (InsertEntry). Byte +0x10 is `this[0x68]` ([17134] 211951 `local_c0 = this[0x68];`), set to 1 in the constructor ([17134] 106669 `this[0x68] = (CmsBlockRefcount)0x1;`). +0x14 is 1 for an array row ([17134] 211953 `local_bc = 1;`).
- So a 17134-written 0x820 row has +0x11..+0x13 = 0 (memset) and +0x81C..+0x81F = 0 (zero-filled tail; the in-place loops stop after 0x400 entries, [17134] 212104-212110, 211972-211981).
- `UpdateEntry` changes an array row in place: u16 entries and +0x18 together ([17134] 213009-213010, 213014-213015). It rewrites a 32-byte row through `UpdateRow` with a 0x20 copy ([17134] 213026-213064).

Conclusion: On 26100.9818 ([9818] 235099-235104, 235189-235199, 234170-234180) and Insider 29574 ([29574] 301531-301642), `PersistCacheEntry` builds the 0x820-byte value in a stack buffer. It writes +0x00 (u64 entry start), +0x08 (u64 0x400), +0x10 (u8 1), +0x14 (u32 1), +0x18 (u32 cache sum) and +0x1C..+0x81B (0x800 bytes of the cache array, or zeros). No line writes +0x11..+0x13 or +0x81C..+0x81F, so those bytes keep whatever the stack held. On 17134 the 0x820 value comes from a memset-zeroed 0x20-byte struct plus a 0x800-byte zero-filled tail ([17134] 212097, 67950, 211950/211991/212020), so both ranges are written as zero there. That 9818/29574 leaves exactly these bytes unwritten fits the disk facts (+0x11..+0x13 zero on some rows and varying on others; +0x81C zero or with high half 0xFFFF). That they are stack residue is an inference; the lines show only that no write occurs.

---

## Q2. Block Refcount: the 32-byte rows

Writers and what each puts at +0x08 (the length; key bytes 8..15 are the same bytes, see Q5).

**(1) `PersistCacheEntry` split rows** ([9818] 235163-235185, 235218-235235; same at [29574] 301602-301622, 301662-301679).
When the existing row found for the entry's range (`PinRow` with key `{start, 0x400}`, [9818] 235135-235149) starts
before the entry or ends after it, the code deletes that row, inserts the 0x820 row, and inserts up to two 32-byte rows
for the remainders:
```
235169:            local_9a0 = uVar2 - *puVar7;                               // length before
235170:            local_998 = 1;
235171:            local_994 = 0;
235172:            local_98c = *(undefined2 *)((longlong)puVar7 + 0x1c);
235173:            local_9a8 = *puVar7;                                       // start = old row start
235179:            this_00 = (CmsBPlusTable *)((puVar7[1] - uVar2) + -0x400 + *puVar7);  // length after
235180:            local_978 = 1;
235181:            local_974 = 0;
235182:            local_96c = *(undefined2 *)((longlong)puVar7 + 0x1c);
235183:            local_988 = pCVar1;                                        // start = entry start + 0x400
235221:            local_908 = 0x10;   235222: local_8f8 = 0x20;   (key len 0x10, value len 0x20, both -> &local_9a8)
```
The locals are [9818] 235058-235068: `local_9a8` u64, `local_9a0` i64, `local_998` u8, `local_994` u64, `local_98c` u16,
then `local_988`. So in the first split value +0x11..+0x13 (`-0x997..-0x995`) and +0x1E..+0x1F (`-0x98A..-0x989`) are
not written. The second split value ends at `local_968`, and its +0x11..+0x13 (`-0x977..-0x975`) and +0x1E..+0x1F
(`-0x96A..-0x969`) are not written. +0x14..+0x1B = 0 and +0x1C = the old row's u16.
Length: the distance from the old row's start to the entry start, and from entry start + 0x400 to the old row's end.

**(2) `OptimizeTablePage` conversion of an array row** ([9818] 234945-234995; [29574] 301387, 301429-301433).
An array row becomes a 32-byte row when all 1,024 u16 equal the first, and `entry[0] << 10 == +0x18`:
```
234948:  if ((uint)uVar3 << 10 == iVar9) {
234980:        if (uVar3 != *puVar13) goto LAB_14011ace8;
234981:        if ((uVar15 != 0) && ((*puVar13 & 0xc000) != 0)) break;
234986:      if (uVar11 == 0x400) {
234987:        puStack_90 = (undefined8 *)&local_78;
234988:        local_80 = (undefined8 *)&local_78;
234989:        uStack_64 = (ulonglong)(uVar17 & 0xfffffffe);
234991:        local_98 = CONCAT44(local_98._4_4_,0x10);
234992:        local_88 = 0x20;
234993:        CmsBPlusTable::MergeRowsInBucketNoAbort(... ,uVar7 - 1,1,(_CmsRow *)&local_98, ...);
```
The value is the copy taken at [9818] 234908-234917. That copy has +0x08 = the source length (`uStack_70 = local_80[1];`,
0x400), +0x10 as a u32 including +0x11..+0x13 (`local_68 = *(uint *)(local_80 + 2);`), and +0x1C as a u32
(`uStack_5c = *(undefined4 *)((longlong)local_80 + 0x1c);`, i.e. entry[0] and entry[1], equal by the loop). +0x14 has
bit 0 cleared. +0x18 is zero as the decompiler renders line 234989: an 8-byte store of a zero-extended u32 over
+0x14..+0x1B. That rests on the decompiler; no disassembly was read. `uVar15` is volume flag 0x20
([9818] 234891 `... + 0x78) & 0x20;`). That is the flag `ClearAllWeakReferencesAndEnable` sets ([9818] 234086).

**(3) `OptimizeTablePage` merge of adjacent 32-byte rows** ([9818] 235005-235017; [29574] 301454-301455):
```
235005:  if (((((uStack_44 & 1) == 0) && ((uVar17 & 1) == 0)) &&
235006:      (CONCAT44(uStack_74,local_78) == local_58 + uStack_50)) &&
235007:     ((short)uStack_3c == (short)uStack_5c)) {
235008:    uStack_50 = uStack_50 + uStack_70;
235015:    lVar10 = CmsBPlusTable::MergeRowsInBucketNoAbort(... ,uVar7 - 2,2,(_CmsRow *)&local_98, ...);
```
The previous row (`local_58..uStack_3c`) and the current row are both non-array (+0x14 bit 0 clear). The current row
starts where the previous one ends, and their +0x1C u16 are equal. The two rows are replaced by one whose +0x08 =
previous length + current length. `uStack_44 = 1` ([9818] 234893) blocks a merge before the first row.

**(4) `TriageCorruptChildRef`** ([9818] 235786-235812; [29574] 302079/302098 `0x1fef00000000`). For each 0x400 chunk
of a triaged range that `IsValidContainerLcn` accepts:
```
235788:      local_120._0_8_ = auVar19._0_8_;
235789:      local_120._8_8_ = 0x400;
235792:      local_110 = 1;
235793:      uStack_108 = 0x1fef00000000;
235804-235810:  puStack_160 = local_120; local_150 = local_120; local_168 = ...0x10; local_158 = 0x20; CmsTable::InsertRow(...)
```
All 32 bytes are written: +0x08 = 0x400; +0x10 = 1 with +0x11..+0x17 = 0; +0x18 = 0; +0x1C = 0x1FEF with +0x1E = 0.

**(5) 17134.** `InsertEntry` writes one 32-byte row over all whole 0x400 chunks of the range
([17134] 211988-212003: `local_110 = uVar4 + 0x3ff & 0xfffffffffffffc00;` ... `local_c8 = uVar7 - local_110;` ...
`CmsTable::InsertRow(... local_130 ...)`, `local_120 = 0x20`). If the insert fails with -0x3fffff82 it retries with
a shorter length ([17134] 212004-212008). `OptimizeRefcountTablePage` converts a uniform array row with
`uStack_64 = uStack_64 & 0xfffffffe; uStack_60 = 0;` ([17134] 212215-212217) and merges adjacent equal rows with
`uStack_50 = uStack_50 + CONCAT44(uStack_6c,uStack_70);` ([17134] 212232-212233). `TriageCorruptChildRef` inserts 0x400
rows with refcount 0x1FEF ([17134] 212773-212807). `SpliceRangeOnAbort` copies +0x10/+0x14/+0x18/+0x1C
([17134] 124520-124523) and is installed at table +0x58 ([17134] 106734); its caller was not traced. All 17134 32-byte
rows built by `InsertEntry` start from a memset-zeroed struct ([17134] 211991).

Why a length other than 0x400 can occur:
- Cache entries and therefore 0x820 rows are always 0x400-aligned and 0x400 long ([9818] 234649, 235191).
- A 32-byte row is longer than 0x400 when:
  - (i) OptimizeTablePage merges adjacent rows with an equal +0x1C u16 (sum of lengths: [9818] 235008, [17134] 212232);
  - (ii) PersistCacheEntry splits an existing longer 32-byte row (old start to entry, and entry+0x400 to old end: [9818] 235169, 235179);
  - (iii) on 17134, InsertEntry writes the whole aligned span as one row ([17134] 211998).
- All three start from 0x400-aligned values, so they give multiples of 0x400 (0x800, 0xC00, 0x1000 ...). Which of the three produced a given disk row cannot be told from the code.

Conclusion: The 32-byte rows come from PersistCacheEntry splits ([9818] 235218-235235), OptimizeTablePage
conversion/merge ([9818] 234987-234995, 235008-235017), TriageCorruptChildRef ([9818] 235810), and, on 17134,
InsertEntry/UpdateEntry/OptimizeRefcountTablePage/TriageCorruptChildRef. +0x08 is 0x400 for a converted or triage row.
It is the sum of the merged lengths for an OptimizeTablePage merge, the remainder lengths for a PersistCacheEntry
split, and on 17134 the whole aligned span written by InsertEntry. The PersistCacheEntry split rows on 9818/29574 also
leave +0x11..+0x13 and +0x1E..+0x1F unwritten. The SliceRangeOnAbort path is not settled (no caller read).

---

## Q3. Block Refcount: readers of +0x10, +0x14, +0x18 and +0x81C

**+0x10 (u8, compared with 1)**
- [9818] 235158 `if ((char)local_8a0[2] == '\x01') {` in PersistCacheEntry; otherwise [9818] 235244 `iVar6 = -0x3fffff45;` (0xC00000BB) and nothing is written.
- [9818] 235390 `if ((char)local_70[2] == '\x01') {` in PopulateCacheEntry; otherwise [9818] 235431 `iVar5 = -0x3fffff45;`.
- [9818] 234356 `if (*(char *)(local_140 + 0x10) != '\x01') {` in GetTotalSharedLcns, then `lVar3 = -0x3fffff45;` (234360) and the enumeration stops.
- [29574] 301597 (PersistCacheEntry), 171678 (PopulateCacheEntry, else 171697), 301095 (GetTotalSharedLcns): the same tests.
- Copied without a test: [9818] 234913 `local_68 = *(uint *)(local_80 + 2);` (OptimizeTablePage, as a u32 with +0x11..+0x13); [9818] 235669 (SliceRangeOnAbort, u8); [17134] 212190 (OptimizeRefcountTablePage, u32); [17134] 124520 (SpliceRangeOnAbort).
- On 17134 I found no comparison of +0x10 in the refcount functions read (AdjustRefcount, GetRefcountMapForRange, InsertEntry, InsertEntryArray, UpdateEntry, OptimizeRefcountTablePage). This was not searched exhaustively beyond them.

**+0x14 (u32, bit 0 used)**
- [9818] 235398 `if ((*(uint *)((longlong)local_70 + 0x14) & 1) == 0) {`: bit 0 clear means fill the cache range with the single u16 at +0x1C and set the sum to `u16 * count` ([9818] 235399-235407); set means copy the u16 array ([9818] 235411-235417).
- [9818] 234919: OptimizeTablePage scans the 0x400 entries only when bit 0 is set. [9818] 235005: a merge needs bit 0 clear on both rows. [9818] 234989 writes it back with bit 0 cleared.
- [29574] 171687: same selection as 9818's PopulateCacheEntry.
- [17134] 211746 (GetRefcountMapForRange), 211947 (InsertEntry), 212965 `if ((local_e8[5] & 1U) != 0) {` (UpdateEntry: in place versus UpdateRow), 212194/212223/212226 (OptimizeRefcountTablePage).
- Copied: [9818] 235671, [17134] 124522.

**+0x18 (u32)**
- [9818] 235411 `uVar3 = local_70[3];` and 235417 `*(int *)(param_2 + 0x40) = *(int *)(param_2 + 0x40) + (int)uVar3;`: an array row's +0x18 is added to the cache entry's sum (low 32 bits).
- [9818] 234364 `*param_1 = *param_1 + (ulonglong)*(uint *)(local_140 + 0x18);`: GetTotalSharedLcns sums +0x18 over every row it enumerates, including 32-byte rows.
- [9818] 234945-234948 `iVar9 = *(int *)(local_80 + 3);` / `if ((uint)uVar3 << 10 == iVar9) {`: OptimizeTablePage compares it with `entry[0] << 10`. If it is 0, the row is deleted ([9818] 234950-234958, 235003) unless weak-reference flag bits are present with volume flag 0x20 ([9818] 234952).
- [29574] 171689 / 301866 (passed to `Set`, added to the sum) and 301102 (GetTotalSharedLcns).
- [17134] 211768 `if ((int)local_c0[3] != 0) {` (GetRefcountMapForRange: zero means an all-zero range); 213010/213015 (UpdateEntry adjusts it); 213021 `if ((local_e8[6] & 0x3ffU) == 0) {` → `AddPageToDelayedProcessList`; 212205-212206/212223 (OptimizeRefcountTablePage).
- Copied: [9818] 235672, [17134] 124523.

**+0x81C**
- No reader found. A literal search for `0x81c` in the three files hits only decompression helpers ([17134] 236271/236360/236541, in `read_main_and_secondary_trees`, `fast_decode_verbatim_block` and `special_decode_verbatim_block`). There are no hits on 9818 or 29574.
- Every entry loop stops at 0x400 entries (+0x1C..+0x81B): [9818] 234920 `(uint)uVar12 < 0x400`, 234929 `0x3ff < (uint)uVar14`, 234985 `uVar11 < 0x400`. Copies are at most 0x800 bytes from +0x1C ([9818] 234177, 235414-235416).
- The bytes are moved only as part of the whole value by generic table code, e.g. [9818] 10801-10802 `memmove(_Dst + *(ushort *)(_Dst + 10),*(void **)(param_2 + 0x18), (ulonglong)(*(int *)(param_2 + 0x10) - param_4));`.

Conclusion: +0x10 is compared with 1 by PersistCacheEntry, PopulateCacheEntry and GetTotalSharedLcns on 26100.9818 and
29574, and any other value fails the operation with 0xC00000BB. +0x14 bit 0 selects array versus single-refcount
handling in every build read. +0x18 feeds the cache sum (PopulateCacheEntry), the total in GetTotalSharedLcns, and the
uniformity/zero test in OptimizeTablePage; 17134 also keeps it in place in UpdateEntry. No line in any of the three
builds reads +0x81C..+0x81F as a field.

---

## Q4. Parent-Child: who adds and removes rows; can a row outlive its child's Object Table row?

**Row content** (26100.9818, [9818] 232527-232538; 29574 [29574] 299521-299529; 17134 [17134] 2391-2401):
```
232532:    local_48 = *(undefined8 *)param_3;      // value +0x10
232533:    uStack_40 = *(undefined8 *)(param_3 + 8); // value +0x18
232534:    local_58 = *(undefined8 *)param_2;      // value +0x00
232535:    uStack_50 = *(undefined8 *)(param_2 + 8); // value +0x08
232538:    lVar4 = CmsTable::InsertRow(*(CmsTable **)(this + 0x30),param_1,(_CmsRow *)&local_78,0x62, ...
```
The only 9818 add caller passes `(lVar10 + 0x3b8, lVar10 + 0x178)` ([9818] 74619-74621). Here `+0x178` is the
identifier whose Object Table row `UpdateObjectTableWorkerTableDeleted` deletes ([9818] 233830-233832), and `+0x3b8`
is a copy of `+0x188` taken at commit ([9818] 25358). `+0x188` is what `SetParentObjectId` stores ([9818] 7192-7193).
`GetParentIdentifierByChildIdentifier` matches its argument against value +0x10..+0x1F and returns +0x00..+0x0F
([9818] 233186-233189, 233182-233183). `EnumerateQueryChildrenCursor` returns +0x10..+0x1F ([9818] 232940-232942).
So value +0x10..+0x1F (disk +0x18) is the object whose table carries the link, and +0x00..+0x0F (disk +0x08) is the
identifier set through `SetParentObjectId`.

**Adds (26100.9818).** Only in `CommitBoundSetUpdate`, per dirty table, when dirty-entry flag 0x200 is set and neither
0x2 nor 0x10000 is set ([9818] 74600-74621):
- `PreCowParentChildLink` pins `{old, child}` and `{new, child}` ([9818] 233578-233588, 233561-233571).
- If `{new, child}` is not found (-0x3fffffcc = 0xC0000034), `AddParentChildLink(new, child)` runs ([9818] 74615-74621).
- Then `DeleteParentChildLink(old, child)` runs if an old pointer exists and 0x200 is still set ([9818] 74629-74637).
- If `{new, child}` already exists, 0x200 is cleared and no old row is deleted ([9818] 74627).

Flag 0x200 comes from table +0xbc bit 0x10 ([9818] 25309-25311), set by `SetParentObjectId`:
- With its persist argument ([9818] 7176-7187). `OpenFileSystemFile` passes 1 ([9818] 467500 `MsSetDurableTableObjectParentId(uVar4,uVar16,pp_Var27,1);`).
- On a parent change for a table already linked in memory ([9818] 366992-367044). That path saves the old parent to desc +0x198 at 367019-367033, which becomes +0x3c8 at [9818] 25360-25363. `RefsSetRenameInfo` passes 0 ([9818] 408488).
- Also from `RedoSetParentId` ([9818] 254402) and `RefsSalvageIndexTable` ([9818] 177854).

**Removes (26100.9818).**
- (a) `CommitBoundSetUpdate` removal branch ([9818] 74644-74662). It is entered when flag 0x2 or 0x10000 is set, and it deletes only if `((*(byte *)(lVar8 + 0xd) & 2) != 0) && ((uVar38 >> 8 & 1) != 0)`. It deletes `{+0x3b8, child}`, and if that fails or is not found, `{+0x3c8 old, child}`. Flag 0x2 is table +0xc bit 7 ([9818] 25268-25271), set by `DeleteTable` ([9818] 128755). Flag 0x10000 is +0xbc bit 0x20 ([9818] 25312-25314), set by `UnlinkParentObjectId` ([9818] 223863). Flag 0x100 is composite +0xb ([9818] 25301-25304), set only by `CmsCowRootComposite::ReserveForParentChildTableUpdate` ([9818] 132663).
- (b) Move: the old row, as above ([9818] 74636).
- (c) `MsUnlinkDurableTableObject` (caller `RefsRepairDirectory`, [9818] 176030). It deletes the Object Table row first ([9818] 198338) and then the Parent-Child row ([9818] 198355, 198362).

`UnlinkParentObjectId` is reached from `MsRemoveParentChildRelationship` ([9818] 197436). That is called from:
- `DeleteDirectoryOnDisk`, on the branch that does not delete the table ([9818] 139965-139969);
- `DeleteDirectoryOnDiskLeakingADS` ([9818] 191416);
- `RefsPosixDeleteLink` ([9818] 392369);
- `RefsRemoveSupersededTarget` ([9818] 405972).

On the branch that deletes the directory table, `DeleteDirectoryOnDisk` calls `RefsDeleteObject` or `MsDeleteTable`
([9818] 139924-139946), which lead to `CmsBPlusTable::DeleteTable` ([9818] 155602, 131420).

**The Object Table row of the child** is deleted in the same commit routine, by `UpdateObjectTableWorkerTableDeleted`
([9818] 74488). It is gated differently ([9818] 233825-233832):
```
233825:  if (((byte)this[0xd] & 2) == 0) {
233829:           ((char)*(undefined4 *)(param_2 + 0x30) < '\0')) &&
233830:          (lVar1 = CmsObjectTable::DeleteIdentifier(... ,(SmsBigIdentifier *)(*(longlong *)(this + 0x48) + 0x178)),
```
Dirty flag 0x80 is composite +0xa ([9818] 25297-25299), set by `ReserveForObjectTableUpdate` ([9818] 115545
`this[10] = (CmsCowRootComposite)0x1;`). `DeleteTable` reserves the two separately ([9818] 128720-128730):
```
128721:          ((((byte)this[0xd] & 2) == 0 ||
128723:           lVar5 = CmsCowRootComposite::ReserveForObjectTableUpdate(...
128726:         ((((byte)this[0xd] & 8) == 0 ||
128728:          lVar5 = CmsCowRootComposite::ReserveForParentChildTableUpdate(...
```
Table +0xd bit 3 (0x08) is set only by `SetParentObjectId` and its cold path, and by redo ([9818] 7176, 366975/367044/367047,
253366, 254396). It is cleared by `UnlinkParentObjectId` ([9818] 223861).

**Paths I can read on which the Parent-Child row stays after the child's Object Table row is deleted:**
1. **The Parent-Child table is doomed.**
   - Any 0xC00001A8 (-0x3ffffe58) from Add, Delete, PreCow or Enumerate calls `DoomParentChild` and returns 0 ([9818] 232545-232548, 232843-232847, 233599-233603, 232933-232937). So do a failed `InitializeParentChildTable` at mount, a root 4 equal to `MsUnusedLcnTuple`, and `RefsRepairParentChildTable` ([9818] 214426-214438, 177152).
   - After that, `IsParentChildTableValid` returns 0 ([9818] 233494-233501, `AreWritesDoomed`). Add and Delete then return without writing ([9818] 232525-232526, 232825-232828), while `UpdateObjectTableWorkerTableDeleted` and `DeleteIdentifier` do not test it.
   - `DoomParentChild` sets volume flag 0x4000 and calls `MsKmeUpdateBootSector(...,0)` ([9818] 232878-232880). That sets boot sector +0x2C bit 0x10 ([9818] 170813-170815). At mount, a set volume flag 0x4000 skips `InitializeParentChildTable` ([9818] 214420). **Not settled:** how flag 0x4000 is restored from the boot sector at mount (not read).
2. **A table deleted while its in-memory +0xd bit 3 is clear.** In that case `DeleteTable` reserves the Object Table update but not the Parent-Child update ([9818] 128721-128730). At commit the Object Table row is deleted (flag 0x80), but the removal branch needs flag 0x100 ([9818] 74647), so the Parent-Child row is not deleted. **Not settled:** whether a directory with an on-disk row reaches `DeleteTable` with bit 3 clear. The open path calls `MsSetDurableTableObjectParentId` from `RefsUpdateFcbInfoFromDisk` only when `(ushort)((ushort)_Var17 - 0x38) < 2` ([9818] 473498-473507), and the decompiler dropped that call's last arguments.
3. **Repair.** `MsUnlinkDurableTableObject` deletes the Object Table row first ([9818] 198338). It then treats a failed parent lookup (-0x3ffffd8d / -0x3ffffddb) as success ([9818] 198349-198352), and `GetParentIdentifierByChildIdentifier` returns -0x3ffffddb when the table is not valid ([9818] 233167-233169).
4. **17134: errors are ignored.** `UpdateObjectTableWorkerTableDeleted` is `void`. It deletes the Object Table row under dirty flag 0x200 ([17134] 195461-195462) and the Parent-Child row under the separate flag 0x400 ([17134] 195466-195473), and ignores `DeleteParentChildLink`'s result. Flags 0x200 and 0x400 come from composite bits 8 and 9 ([17134] 82473-82479). Bit 9 is set only by `CmsCowRootComposite::ReserveForParentChildTableUpdate` ([17134] 1257); its callers are indirect (not traced).
5. **29574 has the same structure as 9818.** The Object Table delete is gated by +0xd bit 0 and dirty +0x30 bit 7 ([29574] 300695-300704). The Parent-Child delete is gated by +0xd bit 0 and dirty +0x31 bit 0 ([29574] 49457-49461).

**Not settled:** what `CommitBoundSetUpdate` does to the transaction when `AddParentChildLink`/`DeleteParentChildLink`
returns another error after the Object Table deletion ([9818] 74673 `if (lVar22 < 0) break;`, 74683). The error exit
was not followed.

Conclusion:
- Rows are added only at bound-set commit when a table's parent identifier was set with persistence or changed ([9818] 74610-74621). They are removed at that commit for a deleted or unlinked table, or for the old parent of a moved table ([9818] 74636-74661), and by `MsUnlinkDurableTableObject` during directory repair ([9818] 198355/198362).
- The child's Object Table row and its Parent-Child row are deleted under two independently set reservation flags (26100.9818: composite +0xa / +0xb, [9818] 233825-233832 versus 74647; 17134: dirty 0x200 / 0x400, [17134] 195461-195473; 29574 [29574] 300695-300704 versus 49457).
- A path on which the Parent-Child row stays while the Object Table row is deleted exists in the code: (1) once the table is doomed, every later Add/Delete is skipped ([9818] 232525, 232825, 233494-233501); (4) on 17134 a failed delete is ignored.
- Paths (2) and (3) exist in the code; whether they are reached on a real volume is not settled.

---

## Q5. How the key is formed; stored once or twice

**Generic rule (both tables).** `CmsBPlusTable::InsertSimple` ([9818] 10770-10801) starts with key offset 0x10 and
value offset 0x10 (`*(undefined2 *)(_Dst + 4) = 0x10;` 10770, `*(int *)(_Dst + 8) = 0x100000;` 10773, i.e. u16
+0x08 = 0 and u16 +0x0A = 0x10). When the key pointer lies inside `[value, value + value length]`, it sets only the key
offset and copies only the value:
```
10796:      uVar21 = *(ulonglong *)p_Var18;                // key pointer
10797:      uVar11 = *(ulonglong *)(param_2 + 0x18);       // value pointer
10798:      if ((uVar21 < uVar11) || (uVar11 + uVar12 < uVar21)) goto LAB_14000d9e8;
10799:      *(short *)(_Dst + 4) = ((short)uVar21 - (short)uVar11) + 0x10;
10801:    memmove(_Dst + *(ushort *)(_Dst + 10),*(void **)(param_2 + 0x18), ...
```
Only in the other branch is the key copied separately to +0x10 and the value placed after it ([9818] 10789-10793).
The same rule is in `MergeRowsInBucketNoAbort` ([9818] 88347-88353), `AddToIndex` ([9818] 10357), `ReplaceRangeRow`
([9818] 11195, 11402) and `MergeTwoRuns` ([9818] 89330). 17134 has the same rule (`MmsKeyIsInData`, [17134] 67965-67979).

**Block Refcount.** The key is 16 bytes `{u64 start, u64 length}` and the key pointer is the value pointer:
- 0x820 row: [9818] 235195-235197 (key length 0x10, key and value pointers both `&local_868`).
- Split rows: [9818] 235219-235222, 235228-235231.
- OptimizeTablePage: [9818] 234987-234991, 235009-235013.
- Triage: [9818] 235804-235807.
- Insider: [29574] 301639-301641, 301663-301666.
- 17134: [17134] 212093-212096, 211994-211997.

The start is a cache-entry start aligned down to 0x400 ([9818] 234649 `uVar5 = *(ulonglong *)param_1 & 0xfffffffffffffc00;`
and 234666), and the 0x820 length is 0x400 ([9818] 235191). The key compare is not settled. The SRANGE key rules accept
a 12- or 16-byte key ([9818] 123151 `(*param_3 - 0xcU & 0xfffffffb) == 0`) and match a point inside `[start, start+len)`
([9818] 115385-115399). I did not read the schema 0xe0b0 definition ([9818] 234501), so it is not shown that the
refcount table uses those rules.

**Parent-Child.** The key is 32 bytes `{SmsBigIdentifier first (16 B), SmsBigIdentifier second (16 B)}`, and the key
pointer is the value pointer: [9818] 232528-232537 (`local_70 = &local_58; local_78 = 0x20; ... local_60 = &local_58;
local_68 = 0x20;`), [29574] 299521-299529, [17134] 2391-2399. Delete and PreCow build the same 32-byte key
([9818] 232831-232838, 233561-233568). The schema is 0xe040 ([9818] 233247); its key-compare rules were not read.

Conclusion: For both tables the key bytes are the leading bytes of the value: 16 bytes for Block Refcount and all 32 bytes
for Parent-Child. Every writer read passes the same pointer as key and value
([9818] 235196-235197, 232528-232531; [17134] 212095-212096, 2393-2398; [29574] 301639-301640, 299521-299529). Given that,
the generic row writers set key offset = 0x10 + (key - value) = 0x10 = value offset and copy only the value
([9818] 10799-10801, 88351-88353; [17134] 67977-67979). The key is therefore stored once, inside the value.

End (UTC): Sun Nov 29 06:21:16 UTC 2026
