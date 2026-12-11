Start (UTC): Sun Nov 29 05:53:46 UTC 2026

# Blind re-derivation: allocator row value bytes 0x08..0x0F (R1) and 0x10..0x11 (R2)

Inputs read: `analysis/reports/v1.14.2/audit_allocator_blind/BLIND_BYTES_FULL.txt`; the driver export
`analysis/reports/v1.14.2/driver_export/allocator/<Function>/<build>.c`; the whole decompilations
`analysis/static/decompiled/win10_e38fe4ac/refs_win10.decomp.c` (17134),
`analysis/static/decompiled/win11_26100_9818_7113ffc2/refs.decomp.c` (26100.9818) and
`analysis/static/decompiled/insider_67a922ae/winsider-refs.decomp.c` (Insider 29574). Nothing else was opened.
Paths below are short forms: `17134:N` = refs_win10.decomp.c line N, `9818:N` = the 26100.9818 refs.decomp.c,
`29574:N` = winsider-refs.decomp.c; `export/<Fn>/<build>.c:N` = a line of the export file.

## 0. Locating the value from each row's header

How the driver turns a leaf-page row into a `_CmsRow` (entry flags u16 at +8, bit 0x40 clear):

- 17134:72582-72586 (PinInIndex): `if ((v1[+8] (u8) & 0x40) == 0) {` /
  `[arg4] (u32) = v1[+6] (u16);` (key length) /
  `arg4[+8] (u64) = v1[+4] (u16) + v1;` (key pointer) /
  `arg4[+0x10] (u32) = v1[+0xc] (u32);` (value length) /
  `arg4[+0x18] (u64) = v1[+10] (u16) + v1;` (value pointer)
- 9818:108085-108090 (SmsTableSetLookupStack::ToRow): the same four reads (`+ 6`, `+ 4`, `+ 0xc`, `+ 10`).

So a row is: +0 u32 size, +4 u16 key offset, +6 u16 key length, +8 u16 flags, +0xA u16 value offset,
+0xC u32 value length; the `_CmsRow` keeps the value pointer at +0x18, which is what every allocator function
below dereferences (`v2 = arg2[+0x18];`).

| row | vol | root | size | key off/len | entry flags | value off/len | value ends at |
|-----|-----|------|------|-------------|-------------|---------------|---------------|
| 1 | 1 | 1  | 0x828 | 0x10/0x10 | 0 | 0x10/0x818 | 0x828 = size |
| 2 | 1 | 1  | 0x28  | 0x10/0x10 | 0 | 0x10/0x18  | 0x28 = size |
| 3 | 1 | 2  | 0x828 | 0x10/0x10 | 0 | 0x10/0x818 | 0x828 = size |
| 4 | 1 | 12 | 0x30  | 0x10/0x10 | 0 | 0x10/0x20  | 0x30 = size |
| 5 | 2 | 1  | 0x828 | 0x10/0x10 | 0 | 0x10/0x818 | 0x828 = size |
| 6 | 2 | 1  | 0x28  | 0x10/0x10 | 0 | 0x10/0x18  | 0x28 = size |
| 7 | 2 | 2  | 0x828 | 0x10/0x10 | 0 | 0x10/0x818 | 0x828 = size |
| 8 | 2 | 12 | 0x828 | 0x10/0x10 | 0 | 0x10/0x818 | 0x828 = size |

In all 8 rows the key and the value start at the same offset (0x10) and the key is 0x10 bytes long: the key is
the value's first 16 bytes. The writer does exactly that: 9818:RegionExToBPlusRow (export
`RegionExToBPlusRow/26100.9818.c`) sets `[arg3] (u64) = (tmp_52:0x10);` (key length 0x10) and
`arg3[+8] = v12;` with `arg3[+0x18] = v12;` (key pointer = value
pointer). So R1 (value 0x08..0x0F) lies inside the row's key and R2 does not.

Value fields as the code handles them, for reference (only R1 and R2 are re-derived here): +0x00 u64, +0x08 u64
(R1), +0x10 u16 (R2), +0x12 u16 flags, +0x14 u8 bitmap offset, +0x15 u8, +0x16 u16, +0x18 bitmap.

| row | value+0x00 | R1 (value+0x08) | R2 (value+0x10) | +0x12 flags | +0x14 | +0x15 | +0x16 |
|-----|-----------|-----------------|-----------------|-------------|-------|-------|-------|
| 1 | 0x0     | 0x4000 | 0x3F0C (16140) | 0x0001 | 0x18 | 1 | 0x0026 |
| 2 | 0x34000 | 0x4000 | 0x4000 (16384) | 0x0006 | 0x00 | 1 | 0x0001 |
| 3 | 0x30000 | 0x4000 | 0x4000 (16384) | 0x0001 | 0x18 | 1 | 0x0001 |
| 4 | 0x24    | 0xC    | 0x000C (12)    | 0x0001 | 0x18 | 1 | 0x0007 |
| 5 | 0x0     | 0x4000 | 0x3A24 (14884) | 0x0001 | 0x18 | 2 | 0x05DC |
| 6 | 0x18000 | 0x4000 | 0x0000 (0)     | 0x0002 | 0x00 | 2 | 0x0074 |
| 7 | 0x24000 | 0x4000 | 0x4000 (16384) | 0x0001 | 0x18 | 1 | 0x0000 |
| 8 | 0x4000  | 0x4000 | 0x4000 (16384) | 0x0001 | 0x18 | 1 | 0x0000 |

## R1: value bytes 0x08..0x0F

### (a) Width and type

8 bytes, an unsigned 64-bit integer. Every reader and writer moves it as a whole u64
(`v2[1]`, `arg2[+8] (u64)`, `[... + 8] (u64)`), compares it with u64 counts, and adds it to
the u64 at value+0x00. Where it sizes an `RTL_BITMAP`, only its low 32 bits are passed (`v12[+1] (u32)`).

### (b) Writers and readers

Row <-> in-memory conversion, 26100.x and Insider (in-memory `SmsAllocationRegionEx` keeps it at +0x08):

- Reader, BPlusRowToRegionEx, identical on 26100.8115/.8521/.8972/.9444/.9549/.9711/.9818 and 29574 (export
  `BPlusRowToRegionEx/<build>.c:20-22`; 29659/29683 differ only in a cast on another line):
  `v3 = v2[1];` ... `arg3[+8] (u64) = v3;` (9818:126405, 126407). It is also the sentinel
  replacement for +0x16: `if (v1 == 0xffff) { arg3[+0x18] (u64) = arg3[+8] (u64);` (9818:126414).
  Not located by name on 17134 or 26100.9974.
- Writer, RegionExToBPlusRow, 26100.8115-.9818 (export `RegionExToBPlusRow/<build>.c:78-80`), 29574 (29574:59961-59963),
  29659 (`:84-86`), 29683 (`:86-88`), 26100.9974 (no symbols, `func@14001722c`, matched by address and size, `:79-84`, there typed as u32 halves `v12[2] = v3; v12[3] = v4;`):
  `v3 = arg2[+8] (u64);` ... `v12[1] = v3;` (9818:18886, 18888).
  The same function reads it twice more:
  - bitmap size in the row: `v16 = arg2[+8] (u64) + 7U >> 3;` and `v10 = v16 + 7U & 0xfffffff8;`,
    value length `v9 = v10 + 0x18;` (9818:18847-18850), and `memmove(v12 + 3,arg2[+0x38],v16 & 0xffffffff);` (9818:18902);
  - bit count of the row's bitmap: `RtlInitializeBitMap(&tmp_48,v12[+0x14] (u8) + v12,v12[+1] (u32));` (9818:18903-18904),
    followed by `v16 = RtlNumberOfClearBits(&tmp_48);` (9818:18907).

In-memory readers/writers of region+0x08 on 26100.9818 (the value R1 is copied into and out of):

- MakeRegion: copies the 16-byte `_RANGE` argument into region+0x00..0x0F (`arg6[+8] (u32) = v3;`,
  9818:133627) and computes `arg6[+0x48] (u64) = [arg2] (u64) + arg2[+8] (u64);`
  (9818:133629): end = value+0x00 + R1. A new free bitmap region then gets
  `SmsAllocationRegionEx::AdjustFree(arg6,arg2[+8] (u32));` (9818:133670).
- CopyRegion: `arg3[+0x48] (u64) = [arg2] (u64) + arg2[+8] (u64);` (9818:127052);
  bitmap copy length `arg2[+8] (u64) + 7U >> 3` (export `CopyRegion/26100.9818.c`).
- TryAllocateBitsInCandidate: `RtlInitializeBitMap(&tmp_38,[arg3[+0x10] (u64) + 0x38] (u64),[arg3[+0x10] (u64) + 8] (u32));`
  (9818:106240-106241); bit index `v11 = [arg4] (u32) - *arg3[+0x10];` (9818:106243), i.e.
  request start minus region value+0x00. Insider 29574: 29574:166883-166889, same.
- AdjustFree: upper clamp `(v4 <= this[+8] (u64))` (9818:123860; 29574:182737).
- GetTotalFree / GetTotalAllocated: `v1 = this[+8] (u64);` (9818:123990) and
  `return this[+8] (u64) - v1;` (9818:128994).

17134 (no separate in-memory struct: the region is the row value itself, `SmsAllocationRegion`):

- Writer, CmsRegionFactory::CreateRegion: `v4 = arg5[+8] (u64);` (17134:108051, the `_RANGE`'s
  second u64), row size `v19 = ((v4 + 7 >> 3) + 7U & 0xfffffff8) + 0x18;` (17134:108058),
  `_Dst[+8] (u32) = v7;` / `+0xc = v8` (17134:108110-108111, the `_RANGE` copied as 4 dwords), then
  `RtlInitializeBitMap(tmp_80,_Dst + v10,_Dst[+8] (u32));` (17134:108151); the row is inserted
  with `CmsTable::InsertRow`.
- Reader/writer, CopyBPlusRowToFv and CopyFvRowToBPlus (the only builds: 17134): size
  `v5 = ((v1[1] + 7 >> 3) + 7U & 0xfffffff8) + 0x18;` (export `CopyFvRowToBPlus/17134.c:21`; 17134:97654),
  copy `v2[1] = v3;` (17134:97662, 98114), bitmap copy length `v1[1] >> 3` (17134:97667, 98126).
- Reader, FindBitmapRegionRunAndAllocate: `RtlInitializeBitMap(tmp_70,arg4 + arg4[0x14],arg4[+8] (u32));`
  (17134:96978); bit index `v15 = tmp_res20 - [arg4] (u16);` (17134:96979).
- Reader, RebuildSummaryInformation (walks the table): `v5 = v5 + tmp_30[+8] (u64);` (17134:196459),
  `v6 = v1 + tmp_30[+8] (u64);` (17134:196465) with the gap test `if (v1 != v6) v5 = v5 + (v1 - v6);`;
  the sum is stored `[this[+0x28] (u64) + 8] (u64) = v5;` (17134:196489).
- Reader, GetRegionTotalFree: `return arg1[+8] (u64);` (17134:106189).

### (c) Values in the 8 rows and tests

R1 = 0x4000 in rows 1, 2, 3, 5, 6, 7, 8 and 0xC in row 4.

1. Row length rule (RegionExToBPlusRow / CopyFvRowToBPlus / CreateRegion: value length = 0x18, plus
   round-up-8(ceil(R1/8)) when flags bit 0 is set). Rows 1, 3, 5, 7, 8: flags 1, ceil(0x4000/8) = 0x800 ->
   0x18 + 0x800 = 0x818 = declared value length. Row 4: flags 1, ceil(12/8) = 2 -> 8 -> 0x20 = declared.
   Rows 2, 6: flags bit 0 clear -> 0x18 = declared. 8/8 match.
2. R1 as the bitmap's bit count (RtlInitializeBitMap size). Counting clear bits over exactly the first R1 bits of
   each stored bitmap gives R2 in all 5 bitmap rows (see R2 (c)). Row 4 is the discriminating case: its 8-byte
   bitmap `00 f0 ff ff 00 00 00 00` has bits 12-31 set; over the first R1 = 12 bits it has 12 clear bits (= R2);
   over all 64 stored bits it would have 44. Rows 1, 3, 5, 7, 8 have no set bit beyond bit R1-1 (their bitmaps are
   exactly R1 bits).
3. R1 as a length, not an end coordinate (MakeRegion/CopyRegion end = +0x00 + R1). R1 is smaller than value+0x00
   in rows 2 (0x4000 < 0x34000), 3, 4 (0xC < 0x24), 6 and 7, so it cannot be an end bound there. Intervals
   [+0x00, +0x00 + R1): vol 1 root 1: [0, 0x4000) and [0x34000, 0x38000); vol 1 root 2: [0x30000, 0x34000);
   vol 1 root 12: [0x24, 0x30); vol 2 root 1: [0, 0x4000) and [0x18000, 0x1C000); vol 2 root 2: [0x24000, 0x28000);
   vol 2 root 12: [0x4000, 0x8000). No two rows of the same tree overlap. In rows 1-3 and 5-8 value+0x00 is a
   multiple of R1.

### (d) Conclusion

R1 is a u64 length: the number of allocation units the row covers, starting at value+0x00. The same number is the
bit count of the row's bitmap (one bit per unit; bit i = unit value+0x00 + i): it sizes the bitmap
(ceil(R1/8) bytes, padded to 8; RegionExToBPlusRow, CopyFvRowToBPlus, CreateRegion), is passed as the
RTL_BITMAP size (low 32 bits), is the upper clamp of the free count (AdjustFree), and the in-memory region end is
value+0x00 + R1 (MakeRegion, CopyRegion). Row and in-memory copies are byte-identical on every build read
(17134, 26100.8115-.9818, 26100.9974 without symbols, Insider 29574/29659/29683). It is the second half of the
row's 16-byte key. All 8 rows agree: the value lengths follow from R1, and R1 counts the bitmap bits that R2 is
counted over.
Not settled by these lines: the unit itself (whether a unit is one cluster of the 4096-byte clusters given; the
code only works in the coordinate of the `_RANGE` it is called with); whether R1 can exceed 0xFFFFFFFF (only
the low 32 bits size a bitmap); and why row 4 (vol 1, root 12) holds set bits beyond bit R1-1, which the 26100
RegionExToBPlusRow as read would leave zero (it zeroes the last 8 bytes and copies only ceil(R1/8) bytes), so a
different writer or build wrote that row.
Conclusion: R1 (value 0x08..0x0F) is a u64 region length in allocation units, counted from value+0x00, and equals
the bit count of the row's bitmap. It agrees with all 8 rows (lengths 0x4000, and 0xC in row 4). The unit (cluster
or otherwise) is not shown by the cited code.

## R2: value bytes 0x10..0x11

### (a) Width and type

2 bytes, an unsigned 16-bit integer on disk. The next u16 (value+0x12) is read separately as the flags
(`v5 = v2[+0x12] (u16);`, 9818:126409), so R2 is not the low half of a u32 on disk.
In memory it is a u32 on 26100.x and Insider (`SmsAllocationRegionEx +0x10`, read as `*`); 17134 keeps it as
the row's own u16.

### (b) Writers and readers

Row <-> in-memory conversion (26100.x, Insider):

- Reader, BPlusRowToRegionEx (all 26100 builds with names, 29574, 29659, 29683; export `BPlusRowToRegionEx/<build>.c:23`):
  `arg3[+0x10] (u32) = v2[+2] (u16);` (9818:126408): the u16 at value+0x10, zero-extended to u32.
- Writer, RegionExToBPlusRow (26100.8115-.9818 export `:81`; 26100.9974 `:85`; 29574:59964; 29659 `:87`; 29683 `:89`):
  `v12[+2] (u16) = arg2[+0x10] (u16);` (9818:18889): the low 16 bits of the in-memory u32.
  Same function, the check: when flags bit 0 is set it counts the clear bits of the bitmap it just wrote
  (`v16 = RtlNumberOfClearBits(&tmp_48);`, 9818:18907, after `MaskUnmaskRangeAvailability(...,0x22,...)`) and
  compares that with `SmsAllocationRegionEx::GetTotalFree(arg2)` (9818:18914-18916); on a mismatch it raises
  `MsKmeAllocationInconsistencyEventNotification` (code 0x4640271a9e on 26100.9818).
  On Insider the mismatch is also repaired: 29574:60019 `v2[+2] (u16) = 0;`, then `RtlSetAllBits(&tmp_78)`
  (the row bitmap) and `RtlSetAllBits(&tmp_68)` (the in-memory bitmap) (29574:60021-60025), and
  `arg2[+0x10] (u32) = 0;` (29574:60027). Same in 29659 (export `:139`, `:147`) and 29683 (`:141`, `:149`).
  No such repair on 26100.x.

In-memory writers of region+0x10 (26100.9818 unless stated):

- TryAllocateBitsInCandidate: `RtlSetBits(&tmp_38,v11,v8);` then atomically
  `*v1 = *v1 + -v8;` on `v1 = (v4 + 0x10);` (9818:106248-106253), clamped to [0, R1]
  (`if ((v10 < 0) || (v4[+8] (u64) < v10))`). 29574:166892-166900, same.
- AdjustFree (atomic add): `[v1] (u32) = [v1] (u32) + arg1;` on `v1 = this + 0x10;` (9818:123854-123856),
  result clamped to 0 or R1 (9818:123860 ff.; 29574:182731-182737). Callers: AbortAllocatedLcns after
  `RtlClearBits(&tmp_88,...)`: `SmsAllocationRegionEx::AdjustFree(tmp_50,arg2[+8] (u16));` (9818:262520-262522);
  MakeRegion (+R1, new free region, 9818:133670); CopyRegion (9818:127086); SetClearIntegrityStateBitmap (9818:123836);
  UpdateCountersForDeleteQueue (9818:267881); ResetIntegrityState (9818:284103).
- MakeRegion / CopyRegion, region without bitmap (flags bit 1): `v6 = 0xffff; if (arg6[+8] (u64) < 0xffff) v6 = ...; arg6[+0x10] (u32) = v6;`
  (9818:133673-133677; CopyRegion 9818:127089-127093), i.e. min(R1, 0xFFFF). CopyRegion then copies the source
  value: `arg3[+0x10] (u32) = arg2[+0x10] (u32);` (9818:127097).
- PersistRegion: a bitmap region whose free count is 0, or whose GetTotalFree equals R1, loses its bitmap
  (`SmsAllocationRegionEx::FreeRegionBitmap(arg2);`, 9818:18529) and becomes flags-bit-1 form
  (`arg2[+0x24] (u16) = v6 & 0xffde | 2;`, 9818:18531), keeping +0x10 as it was; then RegionExToBPlusRow.

In-memory readers (26100.9818; Insider 29574 identical at 29574:173734-173736):

- GetTotalFree: `v1 = this[+0x10] (u32); if (((this[0x24] & 2) != 0) && (v1 != 0)) { v1 = this[+8] (u64); }`
  (9818:123988-123991).
- GetTotalAllocated: the same, returning `this[+8] (u64) - v1;` (9818:128990-128994).
- PersistRegion reads it inline the same way (9818:18518-18522; export `PersistRegion/26100.9818.c:124-130`, where
  R1 - free < +0x18 resets +0x18 to GetTotalAllocated). Around 40 other GetTotalFree call sites exist on 26100.9818
  (allocation, compaction, cache); none was needed to settle the field.

17134 (the row value is the region; u16 throughout):

- Writer, CreateRegion (straight into the row it inserts): flags bit 1 clear `_Dst[+0x10] (u16) = v4;`
  (R1, 17134:108113); flags bit 1 set: min(R1, 0xFFFF) (17134:108116-108120); with a bitmap, after
  `RtlSetBits`/`RtlClearBits` of the initial range, `v19 = RtlNumberOfClearBits(tmp_80);` and
  `_Dst[+0x10] (u16) = v19;` (17134:108165-108167; capped at 0xFFFF when flags bit 1, :108171-108174);
  fully allocated: `_Dst[+0x10] (u16) = 0;` with `RtlSetAllBits(tmp_80);` (17134:108178-108179);
  caller-supplied count `*arg10` (17134:108194-108203).
- Writer, FindBitmapRegionRunAndAllocate: `RtlSetBits(tmp_70,v15,v11 & 0xffff);` then
  `arg4[+0x10] (u16) = arg4[+0x10] (u16) - v10;` (17134:96983-96984).
- Writer, AbortAllocatedLcns: `RtlClearBits(tmp_98,...,arg2[+8] (u32));` then
  `tmp_60[+0x10] (u16) = tmp_60[+0x10] (u16) + arg2[+8] (u16);` (17134:198392-198395).
- Writer, AllocateFromFilteredView (whole region allocated): `v3[+0x10] (u16) = 0;` (17134:96814).
- Writer, MigrateAllocationBitmapState: reset to R1 (capped 0xFFFF under flags bit 1) (17134:206365-206372, 233400-233407).
- Copier, CopyFvRowToBPlus / CopyBPlusRowToFv: `v2[2] = v1[2];` (value bytes 0x10..0x17 verbatim; 17134:97663, 98115).
- Reader, GetRegionTotalFree: `if (((arg1[0x12] & 2) != 0) && (arg1[+0x10] (u16) != 0)) { return arg1[+8] (u64); }`
  `return arg1[+0x10] (u16);` (17134:106188-106191).
- Reader, RebuildSummaryInformation: `v3 = GetRegionTotalFree(tmp_30); v7 = v7 + v3;` (17134:196468-196469),
  stored `[this[+0x28] (u64) + 0x10] (u64) = v7;` (17134:196490), next to the R1 sum at +8.

### (c) Values in the 8 rows and tests

Test 1, bitmap rows (flags bit 0 set): R2 vs the clear bits among the first R1 bits of the stored bitmap
(the RegionExToBPlusRow / CreateRegion rule):

| row | R1 | R2 | clear bits in bits 0..R1-1 | set bits | match |
|-----|----|----|----------------------------|----------|-------|
| 1 | 16384 | 16140 | 16140 | 244  | yes |
| 3 | 16384 | 16384 | 16384 | 0    | yes |
| 4 | 12    | 12    | 12    | 0 (plus 20 set bits beyond R1, not counted) | yes |
| 5 | 16384 | 14884 | 14884 | 1500 | yes |
| 7 | 16384 | 16384 | 16384 | 0    | yes |
| 8 | 16384 | 16384 | 16384 | 0    | yes |

6/6 bitmap rows match (rows 1, 3, 4, 5, 7, 8). Every R2 is in [0, R1], the AdjustFree clamp.

Test 2, rows without a bitmap (flags bit 0 clear, bit 1 set), read through GetTotalFree:
- Row 2: flags 0x0006, R2 = 0x4000, nonzero -> total free = R1 = 0x4000 (whole region free). The value written for
  this form is min(R1, 0xFFFF) = 0x4000 (MakeRegion/CopyRegion/CreateRegion); 0x4000 matches.
- Row 6: flags 0x0002, R2 = 0 -> total free 0, total allocated = R1 = 0x4000 (whole region allocated).
Both forms are the ones PersistRegion produces when a bitmap region is entirely allocated (R2 = 0) or entirely free
(GetTotalFree = R1).

Test 3, cross-check through value+0x16 (not one of the two ranges; on rows with +0x15 = 2 BPlusRowToRegionEx loads it
into region+0x18, and RegionExToBPlusRow reports an inconsistency if region+0x18 > GetTotalAllocated = R1 - R2):
row 5: R1 - R2 = 16384 - 14884 = 1500 = 0x5DC = value+0x16 (equal, no inconsistency); row 6: R1 - 0 = 16384 >= 0x74.
Consistent with R2 being the free count.

### (d) Conclusion

R2 is a u16 count of free units in the region. With a bitmap (flags bit 0) it is the number of clear bits among
the region's R1 bits. Allocation sets bits and subtracts the count (FindBitmapRegionRunAndAllocate on 17134,
TryAllocateBitsInCandidate on 26100.9818/29574). Abort/free clears bits and adds it (AbortAllocatedLcns). Creation
sets it to RtlNumberOfClearBits (CreateRegion on 17134). The row writer recounts the clear bits of the bitmap it
writes and treats a difference as an allocation inconsistency, and Insider 29574/29659/29683 then rewrite it as
R2 = 0 with every bit set. In memory it is clamped to [0, R1]. Without a bitmap (flags bit 1), readers use it only
as zero / nonzero: 0 = the whole region allocated, nonzero = the whole region free (total free = R1). Writers then
store min(R1, 0xFFFF). Builds read: 17134 (row-native u16), 26100.8115-.9818 and .9974 (row writer), Insider 29574,
29659, 29683. All 8 rows agree: 6/6 bitmap rows hold exactly their clear-bit count, and the two bitmap-less rows
read as wholly free (row 2) and wholly allocated (row 6).
Not settled: what the on-disk field holds for a bitmap region whose free count exceeds 0xFFFF, since the 26100
writer stores only the low 16 bits of the in-memory u32 and no row here has R1 above 0x4000; and whether the unit
is a cluster (the same open point as R1).
Conclusion: R2 (value 0x10..0x11) is a u16 free count: the number of clear bits among the bitmap's first R1 bits
when flags bit 0 is set (6/6 rows exact). When flags bit 1 is set, only zero / nonzero is read (0 = wholly
allocated, nonzero = wholly free = R1; written as min(R1, 0xFFFF)). It agrees with all 8 rows. Not settled: the
on-disk value when more than 0xFFFF units are free, and the unit.


End (UTC): Sun Nov 29 06:02:04 UTC 2026
