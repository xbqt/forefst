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
[9818] 10663-10681 (`arg2[+0x10] (u32)` value length, `*(arg2 + 8)` key pointer, `*(arg2 + 0x18)` value
pointer, `[arg2] (u32)` key length) and by how every caller below fills it.

Both tables are found from the checkpoint the same way. [9818] 214463-214467: `GetGlobalTableRoot(...,6,...)` then
`CmsBlockRefcount::Initialize`. [9818] 214423 / 214431-214434: `GetGlobalTableRoot(v12,4,v34)` then
`CmsObjectTable::InitializeParentChildTable`.

---

## Q1. Block Refcount: every writer of a row value

### 1a. 26100.9818: `CmsBlockRefcount::PersistCacheEntry` builds the 0x820-byte row on the stack

The local declarations, in stack order ([9818] 235099-235104):
```
235099:  tmp_868;
235100:  tmp_860;
235101:  tmp_858;
235102:  tmp_854;
235103:  ushort tmp_84c [1026];
235104:  ulonglong tmp_48;
```
The row passed to the table ([9818] 235195-235199):
```
235195:        tmp_928 = 0x10;            // key length
235196:        tmp_920 = &tmp_868;      // key pointer
235197:        tmp_910 = &tmp_868;      // value pointer
235198:        tmp_924 = 0;
235199:        tmp_918 = 0x820;           // value length
```
So the value occupies stack `-0x868 .. -0x49` (0x868 - 0x820 = 0x48, where `tmp_48`, the security cookie, starts).
The writes into the value:

| value bytes | stack | line | width | source |
|---|---|---|---|---|
| +0x00..+0x07 | tmp_868 | [9818] 235189 `tmp_868 = arg2[+0x10] (u64);` | u64 | cache entry +0x10 (its start; set to `*arg1 & 0xfffffffffffffc00` at [9818] 234649/234666) |
| +0x08..+0x0F | tmp_860 | [9818] 235191 `tmp_860 = 0x400;` | u64 | constant |
| +0x10 | tmp_858 | [9818] 235192 `tmp_858 = 1;` | u8 | constant |
| +0x11..+0x13 | -0x857..-0x855 | **no line**: no local is declared there | - | not written |
| +0x14..+0x17 | low half of tmp_854 | [9818] 235193 `tmp_854 = (tmp_854[+4] (u32):1);` | u32 | constant 1 |
| +0x18..+0x1B | high half of tmp_854 | [9818] 235194 `CmsRefcountCacheEntry::Get(arg2,(&tmp_854 + 4),tmp_84c);` then [9818] 234172 `*arg1 = this[+0x40] (u32);` | u32 | cache entry +0x40 |
| +0x1C..+0x81B | tmp_84c[0..1023] | [9818] 234174 `RtlFillMemoryNonTemporal(arg2,0x800,0,arg2);` or [9818] 234177 `RtlCopyMemoryNonTemporal(arg2,this[+0x48] (u64),0x800);` | 0x800 bytes | cache entry array at +0x48, or zeros if there is no array |
| +0x81C..+0x81F | tmp_84c[1024..1025] (-0x4C..-0x49) | **no line** | - | not written |

The pre-loop initialisations do not cover the two gaps. [9818] 235114 `tmp_858 = 0;` writes one byte. [9818] 235118
`tmp_854 = 0;` writes +0x14..+0x1B. No other line in the function or in `Get` ([9818] 234170-234180) writes
`-0x857..-0x855` or `-0x4C..-0x49`. The function writes the row with `CmsTable::InsertRow` ([9818] 235203), with
`DeleteRow` plus `InsertRow` ([9818] 235209-235212), or with `CmsTable::UpdateRow` ([9818] 235214). It reaches these
from `CmsBlockRefcount::Persist` ([9818] 130152 `v2 = PersistCacheEntry(this,arg1,obj);`).

What the cache fields hold, as far as the cited lines show:
- Entry +0x48 is a 0x800-byte array of 1,024 u16. [9818] 233982-233988: `ExAllocateFromNPagedLookasideList(&ArraysLookasideList)` then `memset(_Dst,0,0x800)`. The lookaside size is 0x800 ([9818] 234627).
- Entry +0x40 is kept as the running sum of the low 13 bits. In `CmsRefcountCacheEntry::Update`, increment ([9818] 70034 `v8 = (v3 & 0x1fff) + 1;`, 70052 `*v1 = v3 + 1;`, 70058 `this[+0x40] (u32) = this[+0x40] (u32) + 1;`) and decrement ([9818] 70064, 70089, 70094) change the u16 and +0x40 together. Operations 0x08/0x10/0x20 change only bits 15/14 ([9818] 70106 `v3 | 0x8000`, 70118 `v3 & 0x3fff`, 70131 `v3 & 0x3fff | 0x4000`) and leave +0x40 alone. `PopulateCacheEntry` sets +0x40 from the row ([9818] 235407, 235417). This matches the disk fact that +0x18 = sum of `entry & 0x1FFF`.

The two 32-byte "split" rows that `PersistCacheEntry` writes are covered in Q2. Each has the same two kinds of gap.

### 1b. 26100.9818: the other writers of row values

- **`CmsBlockRefcount::OptimizeTablePage`** rewrites rows from a copy of the first 0x20 bytes of an existing row ([9818] 234908-234917). The 0x820 row is converted to 32 bytes at [9818] 234987-234995, adjacent rows are merged at [9818] 235008-235017, and a row is removed at [9818] 234958 `_SmsIndexHeader::MarkIndexEntriesDeleted(obj,tmp_res8[0],1);`. Details are in Q2.
- **`CmsBlockRefcount::TriageCorruptChildRef`** inserts 32-byte rows ([9818] 235810). Details are in Q2.
- **`CmsBlockRefcount::SliceRangeOnAbort`** ([9818] 235665-235676) builds a 32-byte value in a caller-supplied buffer `arg4`. It writes +0x00/+0x08 from the range and copies four fields from the source row value (`v1 = arg2[+0x18] (u64)`):
  ```
  235669:  arg4[+0x10] (u8) = v1[+0x10] (u8);
  235670:  arg4[+0x1c] (u16) = v1[+0x1c] (u16);
  235671:  arg4[+0x14] (u32) = v1[+0x14] (u32);
  235672:  arg4[+0x18] (u32) = v1[+0x18] (u32);
  ```
  It does not write +0x11..+0x13 or +0x1E..+0x1F of `arg4`. **Not settled:** who calls it. No call site appears in the decompilation text. The only `SliceRangeOnAbort` reference by name is the stream variant installed as a schema callback ([9818] 155010 `tmp_38 = CmsStream::SliceRangeOnAbort;` inside `RegisterSchema`). So the buffer the caller passes, and whether its gap bytes are clean, were not read.
- I found no other `CmsTable::InsertRow/UpdateRow/DeleteRow` or `MergeRowsInBucketNoAbort` call inside a `CmsBlockRefcount`/`CmsRefcountCache*` method on 9818. The only ones are [9818] 234958, 234993, 235015 (OptimizeTablePage), 235203, 235209, 235214, 235223, 235232 (PersistCacheEntry), and 235810 (TriageCorruptChildRef). `AdjustRefcount`, `IncrementRefcount`, `ModifyWeakReferences`, `ProcessDeleteQueueEntry` and redo 0x28 work on cache entries. For example, [9818] 69798 `CmsRefcountCache::UpdateEntry`, [9818] 69835 `CmsRefcountCacheEntry::Update`, and [9818] 234156-234157 `AddRedoRecord(arg1,this[+8],0x28,...)`.

### 1c. Insider 29574: the same design, with `Get` inlined

Declarations ([29574] 301531-301535):
```
301531:  ulonglong tmp_868 [2];
301532:  tmp_858;
301533:  tmp_854;
301534:  tmp_84c [2052];
301535:  ulonglong tmp_48;
```
Writes ([29574] 301628-301642):
```
301628:        tmp_868[0] = arg2[+0x10] (u64);
301630:        tmp_868[1] = 0x400;
301631:        tmp_858 = 1;
301632:        tmp_854 = (arg2[+0x40] (u32):1);
301634:          RtlFillMemoryNonTemporal(tmp_84c,0x800,0);
301637:          RtlCopyMemoryNonTemporal(tmp_84c,arg2[+0x48] (u64),0x800);
301640:        tmp_950 = tmp_868;
301642:        tmp_958 = 0x820;
```
The unwritten bytes are the same: +0x11..+0x13 (no local at `-0x857..-0x855`) and +0x81C..+0x81F (bytes
2048..2051 of `tmp_84c`, which no line writes).

### 1d. 17134: a different writer set, with every byte written

On 17134 there is no `PersistCacheEntry`. The writers are `CmsBlockRefcount::InsertEntry`, `InsertEntryArray`,
`UpdateEntry`, `OptimizeRefcountTablePage`, `TriageCorruptChildRef` and `SpliceRangeOnAbort`.

- The 0x820 row comes from `InsertEntryArray` ([17134] 212093-212111):
  ```
  212093:  tmp_f8[0] = 0x10;
  212094:  tmp_e8 = 0x820;
  212095:  tmp_f0 = arg2;
  212096:  tmp_e0 = arg2;
  212097:  v1 = CmsTable::InsertRow(this[+8],arg1,tmp_f8,0x32,0x800, ...
  212107:        *v2 = arg2[+0x1c] (u16);          // 0x400 iterations from value+0x1C
  212111:      tmp_a0[+0x18] (u32) = arg2[+0x1c] (u16) << 10;
  ```
  The 5th argument 0x800 is the length of a zero-filled tail. The generic `InsertSimple` copies `value length - arg4` bytes and then zero-fills `arg4` bytes ([17134] 67979-67983 `memcpy(_Dst + _Dst[+10] (u16),arg2[+0x18],([v2] (u32) - arg4));` ... and [17134] 67950 `memset(_Dst + v12,0,arg4);`). So the row gets the 0x20-byte `_SmsBlockRefcountMapEntry` followed by 0x800 zero bytes. The loop at 212104-212110 then sets 0x400 u16 entries in place.
- Every source struct is zeroed first: [17134] 211305-211308 `memset(&tmp_168,0,0x20);` ... `memset(&tmp_f8,0,0x20);` (AdjustRefcount), and [17134] 211950, 211991, 212020 `memset(&tmp_d0,0,0x20);` (InsertEntry). Byte +0x10 is `this[0x68]` ([17134] 211951 `tmp_c0 = this[0x68];`), set to 1 in the constructor ([17134] 106669 `this[0x68] = (CmsBlockRefcount)0x1;`). +0x14 is 1 for an array row ([17134] 211953 `tmp_bc = 1;`).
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
235169:            tmp_9a0 = v2 - *v7;                               // length before
235170:            tmp_998 = 1;
235171:            tmp_994 = 0;
235172:            tmp_98c = v7[+0x1c] (u16);
235173:            tmp_9a8 = *v7;                                       // start = old row start
235179:            obj = ((v7[1] - v2) + -0x400 + *v7);  // length after
235180:            tmp_978 = 1;
235181:            tmp_974 = 0;
235182:            tmp_96c = v7[+0x1c] (u16);
235183:            tmp_988 = v1;                                        // start = entry start + 0x400
235221:            tmp_908 = 0x10;   235222: tmp_8f8 = 0x20;   (key len 0x10, value len 0x20, both -> &tmp_9a8)
```
The locals are [9818] 235058-235068: `tmp_9a8` u64, `tmp_9a0` i64, `tmp_998` u8, `tmp_994` u64, `tmp_98c` u16,
then `tmp_988`. So in the first split value +0x11..+0x13 (`-0x997..-0x995`) and +0x1E..+0x1F (`-0x98A..-0x989`) are
not written. The second split value ends at `tmp_968`, and its +0x11..+0x13 (`-0x977..-0x975`) and +0x1E..+0x1F
(`-0x96A..-0x969`) are not written. +0x14..+0x1B = 0 and +0x1C = the old row's u16.
Length: the distance from the old row's start to the entry start, and from entry start + 0x400 to the old row's end.

**(2) `OptimizeTablePage` conversion of an array row** ([9818] 234945-234995; [29574] 301387, 301429-301433).
An array row becomes a 32-byte row when all 1,024 u16 equal the first, and `entry[0] << 10 == +0x18`:
```
234948:  if (v3 << 10 == v9) {
234980:        if (v3 != *v13) goto label@14011ace8;
234981:        if ((v15 != 0) && ((*v13 & 0xc000) != 0)) break;
234986:      if (v11 == 0x400) {
234987:        tmp_90 = &tmp_78;
234988:        tmp_80 = &tmp_78;
234989:        tmp_64 = (v17 & 0xfffffffe);
234991:        tmp_98 = (tmp_98[+4] (u32):0x10);
234992:        tmp_88 = 0x20;
234993:        CmsBPlusTable::MergeRowsInBucketNoAbort(... ,v7 - 1,1,&tmp_98, ...);
```
The value is the copy taken at [9818] 234908-234917. That copy has +0x08 = the source length (`tmp_70 = tmp_80[1];`,
0x400), +0x10 as a u32 including +0x11..+0x13 (`tmp_68 = tmp_80[+2] (u32);`), and +0x1C as a u32
(`tmp_5c = tmp_80[+0x1c] (u32);`, i.e. entry[0] and entry[1], equal by the loop). +0x14 has
bit 0 cleared. +0x18 is zero as the decompiler renders line 234989: an 8-byte store of a zero-extended u32 over
+0x14..+0x1B. That rests on the decompiler; no disassembly was read. `v15` is volume flag 0x20
([9818] 234891 `... + 0x78) & 0x20;`). That is the flag `ClearAllWeakReferencesAndEnable` sets ([9818] 234086).

**(3) `OptimizeTablePage` merge of adjacent 32-byte rows** ([9818] 235005-235017; [29574] 301454-301455):
```
235005:  if (((((tmp_44 & 1) == 0) && ((v17 & 1) == 0)) &&
235006:      ((tmp_74:tmp_78) == tmp_58 + tmp_50)) &&
235007:     (tmp_3c == tmp_5c)) {
235008:    tmp_50 = tmp_50 + tmp_70;
235015:    v10 = CmsBPlusTable::MergeRowsInBucketNoAbort(... ,v7 - 2,2,&tmp_98, ...);
```
The previous row (`tmp_58..tmp_3c`) and the current row are both non-array (+0x14 bit 0 clear). The current row
starts where the previous one ends, and their +0x1C u16 are equal. The two rows are replaced by one whose +0x08 =
previous length + current length. `tmp_44 = 1` ([9818] 234893) blocks a merge before the first row.

**(4) `TriageCorruptChildRef`** ([9818] 235786-235812; [29574] 302079/302098 `0x1fef00000000`). For each 0x400 chunk
of a triaged range that `IsValidContainerLcn` accepts:
```
235788:      tmp_120[+0] (u64) = v19[+0] (u64);
235789:      tmp_120[+8] (u64) = 0x400;
235792:      tmp_110 = 1;
235793:      tmp_108 = 0x1fef00000000;
235804-235810:  tmp_160 = tmp_120; tmp_150 = tmp_120; tmp_168 = ...0x10; tmp_158 = 0x20; CmsTable::InsertRow(...)
```
All 32 bytes are written: +0x08 = 0x400; +0x10 = 1 with +0x11..+0x17 = 0; +0x18 = 0; +0x1C = 0x1FEF with +0x1E = 0.

**(5) 17134.** `InsertEntry` writes one 32-byte row over all whole 0x400 chunks of the range
([17134] 211988-212003: `tmp_110 = v4 + 0x3ff & 0xfffffffffffffc00;` ... `tmp_c8 = v7 - tmp_110;` ...
`CmsTable::InsertRow(... tmp_130 ...)`, `tmp_120 = 0x20`). If the insert fails with -0x3fffff82 it retries with
a shorter length ([17134] 212004-212008). `OptimizeRefcountTablePage` converts a uniform array row with
`tmp_64 = tmp_64 & 0xfffffffe; tmp_60 = 0;` ([17134] 212215-212217) and merges adjacent equal rows with
`tmp_50 = tmp_50 + (tmp_6c:tmp_70);` ([17134] 212232-212233). `TriageCorruptChildRef` inserts 0x400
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
- [9818] 235158 `if (tmp_8a0[2] == '\x01') {` in PersistCacheEntry; otherwise [9818] 235244 `v6 = -0x3fffff45;` (0xC00000BB) and nothing is written.
- [9818] 235390 `if (tmp_70[2] == '\x01') {` in PopulateCacheEntry; otherwise [9818] 235431 `v5 = -0x3fffff45;`.
- [9818] 234356 `if (tmp_140[+0x10] (u8) != '\x01') {` in GetTotalSharedLcns, then `v3 = -0x3fffff45;` (234360) and the enumeration stops.
- [29574] 301597 (PersistCacheEntry), 171678 (PopulateCacheEntry, else 171697), 301095 (GetTotalSharedLcns): the same tests.
- Copied without a test: [9818] 234913 `tmp_68 = tmp_80[+2] (u32);` (OptimizeTablePage, as a u32 with +0x11..+0x13); [9818] 235669 (SliceRangeOnAbort, u8); [17134] 212190 (OptimizeRefcountTablePage, u32); [17134] 124520 (SpliceRangeOnAbort).
- On 17134 I found no comparison of +0x10 in the refcount functions read (AdjustRefcount, GetRefcountMapForRange, InsertEntry, InsertEntryArray, UpdateEntry, OptimizeRefcountTablePage). This was not searched exhaustively beyond them.

**+0x14 (u32, bit 0 used)**
- [9818] 235398 `if ((tmp_70[+0x14] (u32) & 1) == 0) {`: bit 0 clear means fill the cache range with the single u16 at +0x1C and set the sum to `u16 * count` ([9818] 235399-235407); set means copy the u16 array ([9818] 235411-235417).
- [9818] 234919: OptimizeTablePage scans the 0x400 entries only when bit 0 is set. [9818] 235005: a merge needs bit 0 clear on both rows. [9818] 234989 writes it back with bit 0 cleared.
- [29574] 171687: same selection as 9818's PopulateCacheEntry.
- [17134] 211746 (GetRefcountMapForRange), 211947 (InsertEntry), 212965 `if ((tmp_e8[5] & 1U) != 0) {` (UpdateEntry: in place versus UpdateRow), 212194/212223/212226 (OptimizeRefcountTablePage).
- Copied: [9818] 235671, [17134] 124522.

**+0x18 (u32)**
- [9818] 235411 `v3 = tmp_70[3];` and 235417 `arg2[+0x40] (u32) = arg2[+0x40] (u32) + v3;`: an array row's +0x18 is added to the cache entry's sum (low 32 bits).
- [9818] 234364 `*arg1 = *arg1 + tmp_140[+0x18] (u32);`: GetTotalSharedLcns sums +0x18 over every row it enumerates, including 32-byte rows.
- [9818] 234945-234948 `v9 = tmp_80[+3] (u32);` / `if (v3 << 10 == v9) {`: OptimizeTablePage compares it with `entry[0] << 10`. If it is 0, the row is deleted ([9818] 234950-234958, 235003) unless weak-reference flag bits are present with volume flag 0x20 ([9818] 234952).
- [29574] 171689 / 301866 (passed to `Set`, added to the sum) and 301102 (GetTotalSharedLcns).
- [17134] 211768 `if (tmp_c0[3] != 0) {` (GetRefcountMapForRange: zero means an all-zero range); 213010/213015 (UpdateEntry adjusts it); 213021 `if ((tmp_e8[6] & 0x3ffU) == 0) {` → `AddPageToDelayedProcessList`; 212205-212206/212223 (OptimizeRefcountTablePage).
- Copied: [9818] 235672, [17134] 124523.

**+0x81C**
- No reader found. A literal search for `0x81c` in the three files hits only decompression helpers ([17134] 236271/236360/236541, in `read_main_and_secondary_trees`, `fast_decode_verbatim_block` and `special_decode_verbatim_block`). There are no hits on 9818 or 29574.
- Every entry loop stops at 0x400 entries (+0x1C..+0x81B): [9818] 234920 `v12 < 0x400`, 234929 `0x3ff < v14`, 234985 `v11 < 0x400`. Copies are at most 0x800 bytes from +0x1C ([9818] 234177, 235414-235416).
- The bytes are moved only as part of the whole value by generic table code, e.g. [9818] 10801-10802 `memmove(_Dst + _Dst[+10] (u16),arg2[+0x18], (arg2[+0x10] (u32) - arg4));`.

Conclusion: +0x10 is compared with 1 by PersistCacheEntry, PopulateCacheEntry and GetTotalSharedLcns on 26100.9818 and
29574, and any other value fails the operation with 0xC00000BB. +0x14 bit 0 selects array versus single-refcount
handling in every build read. +0x18 feeds the cache sum (PopulateCacheEntry), the total in GetTotalSharedLcns, and the
uniformity/zero test in OptimizeTablePage; 17134 also keeps it in place in UpdateEntry. No line in any of the three
builds reads +0x81C..+0x81F as a field.

---

## Q4. Parent-Child: who adds and removes rows; can a row outlive its child's Object Table row?

**Row content** (26100.9818, [9818] 232527-232538; 29574 [29574] 299521-299529; 17134 [17134] 2391-2401):
```
232532:    tmp_48 = [arg3] (u64);      // value +0x10
232533:    tmp_40 = arg3[+8] (u64); // value +0x18
232534:    tmp_58 = [arg2] (u64);      // value +0x00
232535:    tmp_50 = arg2[+8] (u64); // value +0x08
232538:    v4 = CmsTable::InsertRow(this[+0x30],arg1,&tmp_78,0x62, ...
```
The only 9818 add caller passes `(v10 + 0x3b8, v10 + 0x178)` ([9818] 74619-74621). Here `+0x178` is the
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
- With its persist argument ([9818] 7176-7187). `OpenFileSystemFile` passes 1 ([9818] 467500 `MsSetDurableTableObjectParentId(v4,v16,v27,1);`).
- On a parent change for a table already linked in memory ([9818] 366992-367044). That path saves the old parent to desc +0x198 at 367019-367033, which becomes +0x3c8 at [9818] 25360-25363. `RefsSetRenameInfo` passes 0 ([9818] 408488).
- Also from `RedoSetParentId` ([9818] 254402) and `RefsSalvageIndexTable` ([9818] 177854).

**Removes (26100.9818).**
- (a) `CommitBoundSetUpdate` removal branch ([9818] 74644-74662). It is entered when flag 0x2 or 0x10000 is set, and it deletes only if `((v8[+0xd] (u8) & 2) != 0) && ((v38 >> 8 & 1) != 0)`. It deletes `{+0x3b8, child}`, and if that fails or is not found, `{+0x3c8 old, child}`. Flag 0x2 is table +0xc bit 7 ([9818] 25268-25271), set by `DeleteTable` ([9818] 128755). Flag 0x10000 is +0xbc bit 0x20 ([9818] 25312-25314), set by `UnlinkParentObjectId` ([9818] 223863). Flag 0x100 is composite +0xb ([9818] 25301-25304), set only by `CmsCowRootComposite::ReserveForParentChildTableUpdate` ([9818] 132663).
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
233829:           (arg2[+0x30] (u32) < '\0')) &&
233830:          (v1 = CmsObjectTable::DeleteIdentifier(... ,(this[+0x48] (u64) + 0x178)),
```
Dirty flag 0x80 is composite +0xa ([9818] 25297-25299), set by `ReserveForObjectTableUpdate` ([9818] 115545
`this[10] = (CmsCowRootComposite)0x1;`). `DeleteTable` reserves the two separately ([9818] 128720-128730):
```
128721:          ((((byte)this[0xd] & 2) == 0 ||
128723:           v5 = CmsCowRootComposite::ReserveForObjectTableUpdate(...
128726:         ((((byte)this[0xd] & 8) == 0 ||
128728:          v5 = CmsCowRootComposite::ReserveForParentChildTableUpdate(...
```
Table +0xd bit 3 (0x08) is set only by `SetParentObjectId` and its cold path, and by redo ([9818] 7176, 366975/367044/367047,
253366, 254396). It is cleared by `UnlinkParentObjectId` ([9818] 223861).

**Paths I can read on which the Parent-Child row stays after the child's Object Table row is deleted:**
1. **The Parent-Child table is doomed.**
   - Any 0xC00001A8 (-0x3ffffe58) from Add, Delete, PreCow or Enumerate calls `DoomParentChild` and returns 0 ([9818] 232545-232548, 232843-232847, 233599-233603, 232933-232937). So do a failed `InitializeParentChildTable` at mount, a root 4 equal to `MsUnusedLcnTuple`, and `RefsRepairParentChildTable` ([9818] 214426-214438, 177152).
   - After that, `IsParentChildTableValid` returns 0 ([9818] 233494-233501, `AreWritesDoomed`). Add and Delete then return without writing ([9818] 232525-232526, 232825-232828), while `UpdateObjectTableWorkerTableDeleted` and `DeleteIdentifier` do not test it.
   - `DoomParentChild` sets volume flag 0x4000 and calls `MsKmeUpdateBootSector(...,0)` ([9818] 232878-232880). That sets boot sector +0x2C bit 0x10 ([9818] 170813-170815). At mount, a set volume flag 0x4000 skips `InitializeParentChildTable` ([9818] 214420). **Not settled:** how flag 0x4000 is restored from the boot sector at mount (not read).
2. **A table deleted while its in-memory +0xd bit 3 is clear.** In that case `DeleteTable` reserves the Object Table update but not the Parent-Child update ([9818] 128721-128730). At commit the Object Table row is deleted (flag 0x80), but the removal branch needs flag 0x100 ([9818] 74647), so the Parent-Child row is not deleted. **Not settled:** whether a directory with an on-disk row reaches `DeleteTable` with bit 3 clear. The open path calls `MsSetDurableTableObjectParentId` from `RefsUpdateFcbInfoFromDisk` only when `(v17 - 0x38) < 2` ([9818] 473498-473507), and the decompiler dropped that call's last arguments.
3. **Repair.** `MsUnlinkDurableTableObject` deletes the Object Table row first ([9818] 198338). It then treats a failed parent lookup (-0x3ffffd8d / -0x3ffffddb) as success ([9818] 198349-198352), and `GetParentIdentifierByChildIdentifier` returns -0x3ffffddb when the table is not valid ([9818] 233167-233169).
4. **17134: errors are ignored.** `UpdateObjectTableWorkerTableDeleted` is `void`. It deletes the Object Table row under dirty flag 0x200 ([17134] 195461-195462) and the Parent-Child row under the separate flag 0x400 ([17134] 195466-195473), and ignores `DeleteParentChildLink`'s result. Flags 0x200 and 0x400 come from composite bits 8 and 9 ([17134] 82473-82479). Bit 9 is set only by `CmsCowRootComposite::ReserveForParentChildTableUpdate` ([17134] 1257); its callers are indirect (not traced).
5. **29574 has the same structure as 9818.** The Object Table delete is gated by +0xd bit 0 and dirty +0x30 bit 7 ([29574] 300695-300704). The Parent-Child delete is gated by +0xd bit 0 and dirty +0x31 bit 0 ([29574] 49457-49461).

**Not settled:** what `CommitBoundSetUpdate` does to the transaction when `AddParentChildLink`/`DeleteParentChildLink`
returns another error after the Object Table deletion ([9818] 74673 `if (v22 < 0) break;`, 74683). The error exit
was not followed.

Conclusion:
- Rows are added only at bound-set commit when a table's parent identifier was set with persistence or changed ([9818] 74610-74621). They are removed at that commit for a deleted or unlinked table, or for the old parent of a moved table ([9818] 74636-74661), and by `MsUnlinkDurableTableObject` during directory repair ([9818] 198355/198362).
- The child's Object Table row and its Parent-Child row are deleted under two independently set reservation flags (26100.9818: composite +0xa / +0xb, [9818] 233825-233832 versus 74647; 17134: dirty 0x200 / 0x400, [17134] 195461-195473; 29574 [29574] 300695-300704 versus 49457).
- A path on which the Parent-Child row stays while the Object Table row is deleted exists in the code: (1) once the table is doomed, every later Add/Delete is skipped ([9818] 232525, 232825, 233494-233501); (4) on 17134 a failed delete is ignored.
- Paths (2) and (3) exist in the code; whether they are reached on a real volume is not settled.

---

## Q5. How the key is formed; stored once or twice

**Generic rule (both tables).** `CmsBPlusTable::InsertSimple` ([9818] 10770-10801) starts with key offset 0x10 and
value offset 0x10 (`_Dst[+4] (u16) = 0x10;` 10770, `_Dst[+8] (u32) = 0x100000;` 10773, i.e. u16
+0x08 = 0 and u16 +0x0A = 0x10). When the key pointer lies inside `[value, value + value length]`, it sets only the key
offset and copies only the value:
```
10796:      v21 = [v18] (u64);                // key pointer
10797:      v11 = arg2[+0x18] (u64);       // value pointer
10798:      if ((v21 < v11) || (v11 + v12 < v21)) goto label@14000d9e8;
10799:      _Dst[+4] (u16) = (v21 - v11) + 0x10;
10801:    memmove(_Dst + _Dst[+10] (u16),arg2[+0x18], ...
```
Only in the other branch is the key copied separately to +0x10 and the value placed after it ([9818] 10789-10793).
The same rule is in `MergeRowsInBucketNoAbort` ([9818] 88347-88353), `AddToIndex` ([9818] 10357), `ReplaceRangeRow`
([9818] 11195, 11402) and `MergeTwoRuns` ([9818] 89330). 17134 has the same rule (`MmsKeyIsInData`, [17134] 67965-67979).

**Block Refcount.** The key is 16 bytes `{u64 start, u64 length}` and the key pointer is the value pointer:
- 0x820 row: [9818] 235195-235197 (key length 0x10, key and value pointers both `&tmp_868`).
- Split rows: [9818] 235219-235222, 235228-235231.
- OptimizeTablePage: [9818] 234987-234991, 235009-235013.
- Triage: [9818] 235804-235807.
- Insider: [29574] 301639-301641, 301663-301666.
- 17134: [17134] 212093-212096, 211994-211997.

The start is a cache-entry start aligned down to 0x400 ([9818] 234649 `v5 = [arg1] (u64) & 0xfffffffffffffc00;`
and 234666), and the 0x820 length is 0x400 ([9818] 235191). The key compare is not settled. The SRANGE key rules accept
a 12- or 16-byte key ([9818] 123151 `(*arg3 - 0xcU & 0xfffffffb) == 0`) and match a point inside `[start, start+len)`
([9818] 115385-115399). I did not read the schema 0xe0b0 definition ([9818] 234501), so it is not shown that the
refcount table uses those rules.

**Parent-Child.** The key is 32 bytes `{SmsBigIdentifier first (16 B), SmsBigIdentifier second (16 B)}`, and the key
pointer is the value pointer: [9818] 232528-232537 (`tmp_70 = &tmp_58; tmp_78 = 0x20; ... tmp_60 = &tmp_58;
tmp_68 = 0x20;`), [29574] 299521-299529, [17134] 2391-2399. Delete and PreCow build the same 32-byte key
([9818] 232831-232838, 233561-233568). The schema is 0xe040 ([9818] 233247); its key-compare rules were not read.

Conclusion: For both tables the key bytes are the leading bytes of the value: 16 bytes for Block Refcount and all 32 bytes
for Parent-Child. Every writer read passes the same pointer as key and value
([9818] 235196-235197, 232528-232531; [17134] 212095-212096, 2393-2398; [29574] 301639-301640, 299521-299529). Given that,
the generic row writers set key offset = 0x10 + (key - value) = 0x10 = value offset and copy only the value
([9818] 10799-10801, 88351-88353; [17134] 67977-67979). The key is therefore stored once, inside the value.

End (UTC): Sun Nov 29 06:21:16 UTC 2026
