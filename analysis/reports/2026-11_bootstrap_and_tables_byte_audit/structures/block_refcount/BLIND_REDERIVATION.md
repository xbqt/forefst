Start (UTC): Sun Nov 29 06:23:48 UTC 2026

# Blind re-derivation: checkpoint root 6 rows, value bytes 0x1C..0x81B (R1) and 0x81C..0x81F (R2)

Inputs I used, and nothing else: `BLIND_BYTES_FULL.txt` (9 rows, 3 volumes, all 4096-byte clusters) and three
driver decompilations under `analysis/static/decompiled/`:

- **W10** = `win10_e38fe4ac/refs_win10.decomp.c` (17134)
- **W11** = `win11_26100_9818_7113ffc2/refs.decomp.c` (26100.9818)
- **INS** = `insider_67a922ae/winsider-refs.decomp.c` (Insider 29574)

Line numbers below are line numbers in those files. I tested every claim on the bytes with a stdlib script in my scratchpad.
The script parses the hex dump and reads each row's own header.

## 0. Locating the value, and the table these rows belong to

**Row header, as the code writes and reads it.**

- W10 `CmsBPlusTable::InsertSimple` writes the header:
  - 67956 `*(ulong *)_Dst = uVar14;` (+0x00 u32 entry length)
  - 67957 `*(undefined2 *)(_Dst + 4) = 0x10;` (+0x04 u16 key offset)
  - 67961 `*(undefined2 *)(_Dst + 6) = uVar3;` (+0x06 u16 key length)
  - 67960 `*(undefined2 *)(_Dst + 10) = 0x10;` (+0x0A u16 value offset)
  - 67963 `*(undefined4 *)(_Dst + 0xc) = *(undefined4 *)p_Var2;` (+0x0C u32 value length)
  - When the key lies inside the value: 67977 `*(short *)(_Dst + 4) = (*(short *)(param_2 + 8) - *(short *)(param_2 + 0x18)) + 0x10;`
- INS `PopulateCacheEntry` reads the same header back:
  - 171668 `uVar10 = *(uint *)((longlong)local_68 + 0xc);`
  - 171669 `puVar8 = (ulonglong *)((longlong)local_68 + (ulonglong)*(ushort *)((longlong)local_68 + 10))`

**Bytes.** All 9 rows have the same header, `30 08 00 00 10 00 10 00 00 00 10 00 20 08 00 00`:

- entry length 0x830
- key offset 0x10, key length 0x10
- flags 0
- value offset 0x10, value length 0x820

The key is therefore value bytes 0x00..0x0F (the key sits inside the value). The value is row bytes 0x10..0x82F. In row
offsets, R1 is 0x2C..0x82B and R2 is 0x82C..0x82F.

**Which code produces these rows.** Only two functions in the three builds give a row a 0x820-byte value:

- W10 `CmsBlockRefcount::InsertEntryArray` 212094 `local_e8 = 0x820;`
- W11 `CmsBlockRefcount::PersistCacheEntry` 235199 `local_918 = 0x820;`, and INS 301642 `local_958 = 0x820;`

Other "0x820" hits are object offsets or flag values, not value lengths. Two more facts tie the table to this code:

- `CmsBlockRefcount::Initialize` opens its table with schema 0xE0B0: W10 106700 `...GetSchema(...,0xe0b0);`, W11 234501 `GetPropertyDef(...,0xe0b0)`.
- W10 has a page check on tables of schema 0xE0B0 (`LookupAllocation` 38384..38464, the same check in `FUN_1c0024057`
  and `CleanupLookupStack`). It requires:
  - key length 0x10 (38404)
  - value length 0x20 with +0x14 = +0x18 = 0 (38443-38444), or value length 0x820 with +0x14 = 1 (38455, 38464)

The rest of the value, which the R1 test needs:

| Value bytes | Meaning, as the code shows it | Code | All 9 rows |
|---|---|---|---|
| +0x00 u64 | range start. A cache entry starts at `start & ~0x3FF` | W11 234649 `uVar5 = *(ulonglong *)param_1 & 0xfffffffffffffc00;` | 1024-aligned (start % 0x400 = 0) |
| +0x08 u64 | range length, 0x400 for these rows | W11 235191 `local_860 = 0x400;` | 0x400 |
| +0x10 u8 | readers require 1, else 0xC00000BB | W11 235390 `if ((char)local_70[2] == '\x01')`; W10 106669 `this[0x68] = (CmsBlockRefcount)0x1;` is the byte the 17134 writers copy there | 1 |
| +0x14 u32 | bit 0 = per-element array present (else one u16 count for the whole range at +0x1C) | W11 235398, W10 212965 `if ((local_e8[5] & 1U) != 0)` | 1 |
| +0x18 u32 | total of the per-element counts (see R1) | W11 234173, W10 212111 | see R1 |

---

## R1: value bytes 0x1C..0x81B (2,048 bytes)

### (a) Width and type

R1 is an array of **1024 (0x400) u16 elements**: element i sits at value + 0x1C + 2·i, for i = 0..0x3FF. Element i
belongs to unit (range start + i) of the row's range [start, start + 0x400). Every accessor computes the element index
as (unit − row start) and bounds it below 0x400.

- W10 212967 `uVar8 = iVar9 - *local_e8;` and 213000 `puVar5 = (ushort *)((longlong)local_e8 + ((ulonglong)uVar8 + 0xe) * 2);`
  (that is, value + 0x1C + 2·index)
- W11 234919-234930 and INS 301363 / 301371 `(longlong)local_90 + uVar12 * 2 + 0x1c`, with loops `< 0x400`

How a build reads each element depends on the build:

- **17134 (W10).** The whole u16 is the count.
  - Increment: 213014 `*puVar5 = uVar6 + param_4;`. Decrement: 213009 `*puVar5 = uVar6 - uVar2;`
  - Ceiling 0x1FEF: 212974 `if (0x1fef < (uint)*puVar5 + (uint)param_4) goto LAB_1c00e493f;` (returns 0xC000048C)
  - No mask is applied: no 0x1FFF, 0x4000 or 0x8000 mask exists in W10's CmsBlockRefcount code, 211150..213080.
- **26100.9818 (W11) and Insider 29574 (INS).** The element is a 13-bit count plus two flag bits.
  - Bits 0-12 are the count: W11 234289 `*param_3 = uVar1 & 0x1fff;`
  - The ceiling is the same 0x1FEF: W11 70034-70035 `uVar8 = (uVar3 & 0x1fff) + 1; if ((0x1fef < uVar8) || ...`; INS 189599
  - Bit 15 and bit 14 are returned separately: W11 234286 `*param_4 = bVar2 >> 7;`, 234287 `*param_5 = bVar2 >> 6 & 1;`
  - `CmsRefcountCacheEntry::Update` changes the element by operation code:
    - op 2: +1 to the count (70052 `*puVar1 = uVar3 + 1;`)
    - op 4: −1 to the count, and a count of 0 is an underflow (70064, 70089)
    - op 8: set bit 15 unless bit 14 is set (70101 `if ((uVar3 & 0x4000) != 0) break;`, 70106 `*puVar1 = uVar3 | 0x8000;`)
    - op 0x10: clear bits 14 and 15 (70118 `*puVar1 = uVar3 & 0x3fff;`)
    - op 0x20: only when bit 15 is set, clear it and set bit 14 (70126, 70131 `*puVar1 = uVar3 & 0x3fff | 0x4000;`)
    - op 0x40: +1 to the count only if bit 15 is set, else 0xC0000912 (70141-70171)
    - INS has the same operations: 189670, 189682, 189695, 189726.
  - Bit 13 is kept by the uniform fill (W11 235405 / INS 301841 `... & 0xe000 | ...`), but no line I found sets or tests it.

The u32 at value+0x18 is maintained as the sum of the counts. Only ops 2/4/0x40 change it, by ±1: W11 70058 / 70094 /
70155. W10 213010 / 213015 `local_e8[6] = local_e8[6] -/+ ...`.

### (b) Writers and readers

**Writers of the on-disk bytes**

- **17134 (W10)**
  - `InsertEntryArray` inserts the row with value length 0x820 and a trailing zero-fill length of 0x800: 212094
    `local_e8 = 0x820;`, 212097 `CmsTable::InsertRow(...,(_CmsRow *)local_f8,0x32,0x800,...`. That argument reaches
    `InsertSimple` (71484 `InsertSimple(this,param_1,local_2e0,(_SmsLookupStack *)&local_1a8,param_4,local_2d8);`; the split
    path also hands it on, 66335 onward). `InsertSimple` then:
    - copies value length − 0x800 = 0x20 bytes from the 0x20-byte map entry: 67979 `memcpy(_Dst + *(ushort *)(_Dst + 10),*(void **)(param_2 + 0x18),(ulonglong)(*(int *)p_Var2 - param_4));`
    - zero-fills the last 0x800 bytes: 67982 / 67950 `memset(_Dst + uVar12,0,(ulonglong)param_4);`
    - So value 0x1C..0x1F come from map entry +0x1C..+0x1F (a u16 count plus 2 bytes that `memset(&local_d0,0,0x20)`
      clears, 211950 / 212020), and value 0x20..0x81F are zero.
  - `InsertEntryArray` then, when the map count is non-zero, fills all 1024 elements and sets the total:
    - 212105 `puVar2 = (undefined2 *)(local_a0 + 0x1c);`
    - 212107 `*puVar2 = *(undefined2 *)(param_2 + 0x1c);` (0x400 iterations)
    - 212111 `*(uint *)(local_a0 + 0x18) = (uint)*(ushort *)(param_2 + 0x1c) << 10;`
  - `InsertEntry` fills the elements of a partial range:
    - 211973 `puVar5 = (undefined2 *)(local_f0 + 0x1c + (ulonglong)uVar3 * 2);`, 211976 `*puVar5 = *(undefined2 *)(param_2 + 0x1c);`
    - 212039 / 212041, the same for elements from index 0
    - The total is added at 211978 / 212043.
  - `UpdateEntry` changes elements in place: 213000, 213009, 213014 (above).
- **26100.9818 (W11), `PersistCacheEntry`.** It builds the value in a stack buffer (frame offsets from the declarations at
  235099-235104):
  - `local_868` u64 -0x868, `local_860` u64 -0x860, `local_858` u8 -0x858, `local_854` u64 -0x854,
    `ushort local_84c [1026]` -0x84C, `local_48` (cookie) -0x48
  - The value is [-0x868, -0x48) = 0x820 bytes: 235196 / 235197 `local_920 = &local_868; local_910 = &local_868;` and 235199 `local_918 = 0x820;`

  Bytes written:
  - 0x00-0x07: 235189 `local_868 = *(undefined8 *)(param_2 + 0x10);`
  - 0x08-0x0F: 235191 `local_860 = 0x400;`
  - 0x10: 235192 `local_858 = 1;`
  - 0x14-0x17: 235193 `local_854 = CONCAT44(local_854._4_4_,1);`
  - 0x18-0x1B and **0x1C-0x81B (R1)**: 235194 `CmsRefcountCacheEntry::Get(param_2,(ulong *)((longlong)&local_854 + 4),local_84c);`. `Get` does:
    - 234173 `*param_1 = *(ulong *)(this + 0x40);`
    - 234175 `RtlFillMemoryNonTemporal(param_2,0x800,0,param_2);` when the entry has no array
    - 234178 `RtlCopyMemoryNonTemporal(param_2,*(longlong *)(this + 0x48),0x800);` otherwise
    - The array is 0x800 bytes: `AllocateArray` 233987 `memset(_Dst,0,0x800);`

  The whole 0x820 bytes are written to the row by 235203 `CmsTable::InsertRow(...,(_CmsRow *)&local_928,0x32,0,...` (zero
  zero-fill: the copy at 10359-10360 is `value length − param_4`) or by 235214 `CmsTable::UpdateRow(...,(_CmsRow *)&local_928,...`.
  Every byte of R1 is written, by `Get`.
- **Insider 29574 (INS), `PersistCacheEntry`.** Same layout. Declarations 301531-301535: `ulonglong local_868 [2]`,
  `undefined1 local_858`, `undefined8 local_854`, `undefined1 local_84c [2052]`, `ulonglong local_48`. Writes:
  - 301628 / 301630 start and 0x400
  - 301631 `local_858 = 1;`
  - 301632 `local_854 = CONCAT44(*(undefined4 *)(param_2 + 0x40),1);` (+0x14 = 1, +0x18 = total)
  - **R1**: 301634 `RtlFillMemoryNonTemporal(local_84c,0x800,0);` or 301637 `RtlCopyMemoryNonTemporal(local_84c,*(longlong *)(param_2 + 0x48),0x800);`
  - Value pointer and length: 301639-301642. Insert at 301646, update at 301658.

  Every byte of R1 is written.

**Readers of the on-disk bytes**

- **W10 `GetRefcountMapForRange`**
  - 211767 `uVar7 = *(int *)param_2 - (int)*local_c0;`
  - 211768 `if ((int)local_c0[3] != 0)` (+0x18 total; when it is 0 the whole row is count 0)
  - 211769 `psVar5 = (short *)((longlong)local_c0 + ((ulonglong)uVar7 + 0xe) * 2);`
  - 211771 `for (; (uVar7 < 0x400 && (sVar1 == *psVar5)); ...)` (finds a run of equal elements)
- **W10 `UpdateEntry`**: 212965-213015 (above). If (+0x18 & 0x3FF) == 0, the page is queued for optimisation.
- **W10 `OptimizeRefcountTablePage`**
  - 212203 `p_Var5 = local_80 + 0x1c;`
  - 212205 `if (((uint)uVar1 << 10 == *(int *)(local_80 + 0x18)) && ...`
  - 212210 `p_Var5 = p_Var5 + 2;`, 212211 `} while (uVar3 < 0x400);`
  - When all 1024 elements are equal, the row is rewritten as a 0x20-byte uniform row.
- **W11 `PopulateCacheEntry`**
  - 235398 `if ((*(uint *)((longlong)local_70 + 0x14) & 1) == 0)` takes the uniform form from 235399 `uVar1 = *(ushort *)((longlong)local_70 + 0x1c);`
  - Otherwise 235411 `uVar3 = local_70[3];` and 235415 `RtlCopyMemoryNonTemporal(... + uVar7 * 2,(longlong)puVar4 + uVar7 * 4 + 0x1c,uVar8 * 2);`
  - The copy is at most 0x400 × 2 = 0x800 bytes: 235394-235396, uVar8 ≤ 0x400. On these 9 rows uVar7 = 0, because each
    row starts at its entry start. The decompiled `uVar7 * 4` source stride is not exercised and I do not rely on it.
  - 235417 adds +0x18 to the entry total.
- **W11 `OptimizeTablePage`**
  - 234919 (+0x14 bit 0)
  - 234922 `if (*(short *)((longlong)local_80 + uVar12 * 2 + 0x1c) < 0)` (bit 15)
  - 234930 `... + 0x1c) >> 0xe & 1) != 0` (bit 14)
  - 234945 `iVar9 = *(int *)(local_80 + 3);`, 234946 `puVar13 = (ushort *)((longlong)local_80 + 0x1c);`, 234948 `if ((uint)uVar3 << 10 == iVar9)`
  - 234981 `if ((uVar15 != 0) && ((*puVar13 & 0xc000) != 0)) break;`, 234985 `} while (uVar11 < 0x400);`
  - A row whose 1024 elements are equal, with no flag bit set while the volume feature (+0x6c8→+0x78 & 0x20) is on, is
    rewritten as a 0x20-byte row (234989-234992).
- **INS `PopulateCacheEntry` → `Set`**
  - 171687 `if ((*(uint *)((longlong)puVar8 + 0x14) & 1) != 0)`
  - 171689 `(param_2,0,uVar7,(ushort *)((longlong)puVar8 + 0x1c),(ulong)puVar8[3]);` with uVar7 ≤ 0x400 (171685)
  - `Set` copies: 301864 `RtlCopyMemoryNonTemporal(*(longlong *)(this + 0x48) + param_1 * 2,param_3 + param_1,param_2 * 2)`
  - `Set` adds the total: 301866 `*(ulong *)(this + 0x40) = *(int *)(this + 0x40) + param_4;`
- **INS `OptimizeTablePage`**: 301363, 301371, 301387 `if ((uint)*(ushort *)((longlong)local_90 + 0x1c) << 10 == iVar9)`, 301420, 301425 `} while (uVar11 < 0x400);`
- **W11 / INS `GetTotalSharedLcns`** reads only +0x10 and +0x18, not R1: W11 234356 / 234364, INS 301095 / 301102.

**Callers that drive the element operations** (W11). This list shows only what the calls do; the function names are not
evidence of meaning.

- `AdjustRefcount` uses op 4 for a decrement (233952), and op 2, or op 0x40 when `param_5` is set (233955).
- `CreateRangeWeakReferences` takes the unit range that `LookupAllocation` returns for a stream range (239302) and applies
  op 8 (239319-239321). It stores that range next to the stream's VCN (239328 / 239330).
- `MsClearRangeWeakReferences` applies op 0x10 (195307).
- `ProcessDeleteQueueEntry`, for units queued for deletion:
  - a non-zero count is decremented, op 4 (69796-69797), and those units are kept
  - otherwise, if bit 15 is set, op 0x20 is applied (69833-69838)

### (c) The 9 rows

| Row | Vol | start (+0x00) | +0x18 | Σ(e & 0x1FFF) | Σ e (whole u16) | elements by count | bit 15 | bit 14 | bit 13 | max count |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 0xD2800 | 0 | 0 | 33,554,432 | 0×1024 | 1024 | 0 | 0 | 0 |
| 2 | 1 | 0xC3C00 | 4 | 4 | 13,778,948 | 0×1021, 1×2, 2×1 | 419 | 3 | 0 | 2 |
| 3 | 1 | 0xDA400 | 0 | 0 | 33,554,432 | 0×1024 | 1024 | 0 | 0 | 0 |
| 4 | 2 | 0x6710400 | 203 | 203 | 203 | 0×922, 1×1, 2×101 | 0 | 0 | 0 | 2 |
| 5 | 2 | 0x6713000 | 78 | 78 | 78 | 0×947, 1×76, 2×1 | 0 | 0 | 0 | 2 |
| 6 | 2 | 0x6710C00 | 243 | 243 | 243 | 0×853, 1×99, 2×72 | 0 | 0 | 0 | 2 |
| 7 | 3 | 0x47B000 | 1 | 1 | 1 | 0×1023, 1×1 | 0 | 0 | 0 | 1 |
| 8 | 3 | 0x752400 | 6 | 6 | 6 | 0×1018, 1×6 | 0 | 0 | 0 | 1 |
| 9 | 3 | 0xA12000 | 49 | 49 | 49 | 0×976, 1×47, 2×1 | 0 | 0 | 0 | 2 |

Row 2 by u16 value: 0x0000 ×602, 0x8000 ×416, 0x4000 ×3, 0x8001 ×2, 0x8002 ×1. Rows 1 and 3 are 0x8000 in all 1024
elements. No element in any row has both bit 14 and bit 15, and none has bit 13.

Tests, row by row:

- **26100.9818 / Insider reading** (count = e & 0x1FFF, +0x18 = Σ count, count ≤ 0x1FEF, bits 14/15 flags): **9 of 9
  rows consistent.** +0x18 equals Σ(e & 0x1FFF) exactly in every row, and the largest count is 2.
- **The flag bits fit the operations.** Rows 1-3 carry bit 15 with count 0 (op 8). Row 2 also has 0x8001 / 0x8002,
  which op 0x40 would produce (bit 15 is a precondition for that increment), and 0x4000 ×3, which op 0x20 produces from
  0x8000. No element has 0xC000, which ops 8/0x20 never produce.
- **17134 reading** (whole u16 = count):
  - rows 4-9 are consistent (no flag bits, so Σ e = +0x18)
  - rows 1-3 are **not**: Σ e ≠ +0x18, and 0x8000 exceeds the 0x1FEF ceiling that W10 `UpdateEntry` enforces
  - So rows 1-3 were not maintained under 17134's rules. Which build wrote each volume is not shown by these bytes.
- **Other value bytes**: start 1024-aligned, length 0x400, +0x10 = 1 and +0x14 bit 0 = 1 in all 9 rows, as the writers
  above produce for an array row.
- **Not testable from the bytes alone**: that element i is unit (start + i) of the volume. No allocation data was given.

### (d) Conclusion

Conclusion: R1 is the row's per-unit array: 1024 u16 elements, one per unit of the row's key range [value+0x00,
value+0x00 + 0x400). Element i is at value+0x1C+2·i, and the u32 at value+0x18 holds the sum of the element counts.

- 17134 reads and writes the whole u16 as a count (ceiling 0x1FEF).
- 26100.9818 and Insider 29574 read and write bits 0-12 as the count (ceiling 0x1FEF), with:
  - bit 15 set by op 8, cleared by ops 0x10/0x20, and required by the op 0x40 increment
  - bit 14 set by op 0x20 and cleared by op 0x10
  - bit 13 kept but never set by any line I found

All 1024 elements are written by every writer: W10 `InsertEntryArray` / `InsertEntry` after `InsertSimple`'s
copy-and-zero-fill, and W11 / INS `PersistCacheEntry` via an 0x800-byte copy or fill. No byte of R1 is left unwritten.

The 9 rows are consistent with the 26100.9818 / Insider reading in 9 of 9 rows, and with the 17134 reading in rows 4-9
only. Rows 1-3 carry bit 15 / bit 14.

Not settled:

- what a "unit" is (the ranges come from `LookupAllocation`'s output for stream runs; whether those are virtual or
  physical cluster numbers is not shown by the cited lines)
- the meaning of bits 14 and 15 beyond the operations listed
- the role of bit 13
- which build wrote each volume

---

## R2: value bytes 0x81C..0x81F (4 bytes)

### (a) Width and type

These 4 bytes lie inside the 0x820-byte value, **after** the last array element (element 0x3FF ends at 0x81B). No line in
any of the three builds reads or writes them as a field, so the code gives them no width or type.

- In W11 the decompiler folds them into the stack local `ushort local_84c [1026]` (235103): elements 1024 and 1025 of a
  local that only 0x800 bytes are ever written into. In INS the local is `undefined1 local_84c [2052]` (301534).
- My inference (not shown by any line): the value's members span 0x81C bytes (u64, u64, u8, u32, u32, u16[0x400]). The
  value length 0x820 is that size rounded up to 8, which would make R2 trailing padding.

### (b) Writers and readers

**Writers**

- **17134 (W10).** At row creation, `InsertEntryArray` → `InsertRow(...,0x32,0x800,...)` (212097) → `InsertSimple`
  zero-fills value 0x20..0x81F, which includes R2: 67982 `uVar12 = (*(ushort *)(_Dst + 10) - param_4) + *(int *)p_Var2;`
  then 67950 `memset(_Dst + uVar12,0,(ulonglong)param_4);`. After that, no W10 line touches it:
  - `InsertEntryArray` writes elements 0..0x3FF (212105-212111)
  - `InsertEntry` writes indexes < 0x400 (211973-211978, 212039-212043)
  - `UpdateEntry` writes indexes inside the row's range of 0x400 (213000-213015)
  - So a row created by 17134 holds 0 there.
- **26100.9818 (W11) `PersistCacheEntry`.** **No line writes it.**
  - The only initialisations of the buffer are 235114 `local_858 = 0;` (byte +0x10) and 235118 `local_854 = 0;` (+0x14..+0x1B).
  - The value writes at 235189-235194 cover +0x00..+0x10, +0x14..+0x81B.
  - `Get` writes exactly 0x800 bytes from +0x1C (234175 / 234178).
  - Frame offsets -0x4C..-0x49 (value +0x81C..+0x81F) are never written. Neither are -0x857..-0x855 (value +0x11..+0x13).
  - The whole buffer, length 0x820, is then copied to the row:
    - by 235203 `InsertRow(...,0x32,0,...)`, whose zero-fill length is 0, so 10359-10360 `memmove(... ,(ulonglong)(*(int *)(pSVar28 + 0x10) - param_4));` copies all 0x820 bytes
    - or by 235214 `UpdateRow`
  - So R2 on disk is whatever the stack held.
- **Insider 29574 (INS) `PersistCacheEntry`.** **No line writes it.**
  - The initialisations are 301555 `local_858 = 0;` and 301556 `local_854 = 0;`.
  - The value writes at 301628-301637 cover +0x00..+0x10, +0x14..+0x81B.
  - The value pointer and length are 301639-301642.
  - Caveat: the insert at 301646 passes the decompiled argument `uVar9 = uVar8 & 0xffffff00` (301625) as InsertRow's
    5th argument. The decompiler did not resolve this register, so whether Insider's insert path zero-fills any tail is
    not settled. The update path (301658) has no such argument.

**Readers.** None.

- Every array reader stops at index 0x3FF or at a copy of ≤ 0x800 bytes from +0x1C:
  - W10 211771 `uVar7 < 0x400`, 212211 `while (uVar3 < 0x400)`
  - W11 235394-235396, 234985
  - INS 171685 / 171689, 301425
- No constant 0x81C / 0x81E in any of the three files belongs to this table:
  - W10 236271..236999 is the decompressor's `read_main_and_secondary_trees` table at `param_1 + 0x81c`
  - W10 275805 is a source line number
  - W11 and INS have no 0x81C
- The W10 0xE0B0 page check (38443-38464) reads only the value length, +0x14 and +0x18.
- Generic table code (`InsertSimple` / `AddToIndex` memmove, UpdateRow) moves the value as an opaque 0x820-byte block
  without interpreting it.

### (c) The 9 rows

| Row | Vol | R2 bytes | as u32 | the other unwritten gap, value +0x11..+0x13 |
|---|---|---|---|---|
| 1 | 1 | 00 00 00 00 | 0x00000000 | 68 60 5D |
| 2 | 1 | 00 00 00 00 | 0x00000000 | 68 CA 5B |
| 3 | 1 | 00 00 00 00 | 0x00000000 | 68 60 5D |
| 4 | 2 | 00 00 00 00 | 0x00000000 | 00 00 00 |
| 5 | 2 | 00 00 00 00 | 0x00000000 | 00 00 00 |
| 6 | 2 | 00 00 00 00 | 0x00000000 | 00 00 00 |
| 7 | 3 | 00 90 FF FF | 0xFFFF9000 | 65 41 5F |
| 8 | 3 | 00 90 FF FF | 0xFFFF9000 | 00 2F 23 |
| 9 | 3 | 00 F8 FF FF | 0xFFFFF800 | E3 98 5F |

Tests, row by row:

- **As array elements 0x400 / 0x401: not consistent.** In all 9 rows +0x18 equals the sum over the first 1024 elements
  only. Counting R2's u16s would add 0x1000 + 0x1FFF (rows 7, 8) or 0x1800 + 0x1FFF (row 9) under the masked reading. The
  u16 0xFFFF also has count 0x1FFF > 0x1FEF, above the ceiling every build enforces.
- **As bytes no line writes: consistent with all 9 rows.**
  - Volume 3's non-zero R2 sits beside non-constant bytes in the other gap that no line writes (+0x11..+0x13).
  - Volume 1 has non-zero bytes in that gap but zero R2, so a zero R2 does not show a write either way.
  - Volume 2's all-zero bytes in both gaps fit a 17134 insert (zero-fill, map entry `memset` 0x20) and equally fit zero
    stack bytes. The bytes do not decide between the two.
- **Against a 17134 writer**: rows 1-6 are consistent. Rows 7-9 are not consistent with a 17134-created row that 17134
  alone later updated, because 17134 leaves 0 there.
- **Observation, not proof**: 0xFFFF9000 and 0xFFFFF800 have the form of the upper 32 bits of x64 kernel-mode addresses.
  That fits leftover stack contents, but nothing here proves it.

### (d) Conclusion

Conclusion: R2 is not a field.

- It is the 4 bytes of the 0x820-byte value after the 1024-element array. No line in 17134, 26100.9818 or Insider 29574
  reads it.
- In 17134, the insert that creates a row zero-fills it (`InsertRow(..., 0x800)` → `InsertSimple` memset), and no later
  line writes it.
- In 26100.9818 and Insider 29574, `PersistCacheEntry` writes the value from a stack buffer where no line writes these 4
  bytes, so the row gets unspecified bytes.
- The 9 rows fit this: 0 in rows 1-6, and 0xFFFF9000 / 0xFFFF9000 / 0xFFFFF800 in rows 7-9. Those values cannot be array
  counts (+0x18 excludes them; 0x1FFF > 0x1FEF).

Not settled:

- that the 4 bytes are compiler structure padding (an inference from the member sizes)
- whether Insider's insert path zero-fills a tail (an unresolved decompiled argument)
- which build wrote each volume
- where the non-zero values came from (stack residue is the reading the code supports, not a demonstrated origin)

End (UTC): Sun Nov 29 06:36:42 UTC 2026
