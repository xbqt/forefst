Start (UTC): Sun Nov 29 06:05:45 UTC 2026

# Schema Table rows (checkpoint roots 3 and 9): an independent second reading of the driver

This reading uses the driver only. No disk image was opened. It reads the per-function exports under
`analysis/reports/v1.14.2/driver_export/schema/` and the whole decompilations of 17134, 26100.9818 and 29574.

## Conventions

- `E/<Function>/<build>.c:N` is line N of a per-function export (`analysis/reports/v1.14.2/driver_export/schema/`).
  Each export's line 1 gives the whole-decompilation line of the function.
- `D17` is `analysis/static/decompiled/win10_e38fe4ac/refs_win10.decomp.c` (17134, v3.4).
  `D98` is `analysis/static/decompiled/win11_26100_9818_7113ffc2/refs.decomp.c` (26100.9818).
  `DI` is `analysis/static/decompiled/insider_67a922ae/winsider-refs.decomp.c` (29574). `Dx:N` is line N of that file.
- **value** is the 80-byte row value, with `u32[i]` = value + 4·i. **desc** is value + u32[1], the block that
  RegisterSchema reads. **def** is the in-memory `SmsInternalPropertyDef` that 26100/Insider build from desc.
  CommitSchema writes def+0x00..+0x37 to value+0x18..+0x4F (Q1 A), so **value offset = 0x18 + def offset**.
  17134 keeps the caller's whole value, and its tables point at desc (`this[+0x18] = arg3 + v1;`, D17:73514).
  The same mapping therefore holds on 17134 whenever u32[1] = 0x18.
- A "table" pointer `T` means a `CmsBPlusTable`/`CmsTable`, and `*(T+0x18)` is its def. 26100.9818 shows this
  in the `CmsBPlusTable::CmsBPlusTable(..., struct SmsInternalPropertyDef const & ...)` constructor at D98:31680:
  `this[+0x18] (u64) = arg4;`. 17134 shows it at D17:73514, quoted above.
- Status codes: -0x3ffffff3 = 0xC000000D, -0x3fffffce = 0xC0000032, -0x3ffff6f4 = 0xC000090C,
  -0x3fffff45 = 0xC00000BB, -0x3fffffcb = 0xC0000035, -0x3fffffcc = 0xC0000034, -0x3ffff6fc = 0xC0000904,
  -0x3fffff66 = 0xC000009A.
- Build groups are taken from each `IDENTITY.tsv`. RegisterSchema has these groups: 17134 | 26100.8115/.8521 |
  26100.8972/.9444/.9549 (they differ from .8115 only in one call on the insert-failure path: .8115 `MsKmeClearCascadesZoneInfo(v3)` vs `operator_delete`, per the norm diff) |
  26100.9711/.9818 (feature-gated validation added) | 29574 | 29659 | 29683.
  CommitSchema has these groups: 17134 | all 26100 | 29574 | 29659/29683 (these add `CmsVolume::EnterGlobalDrain`).
  26100.9974 has no export for these functions ("not located"), except GetKeyRulesInternal.

---

## Q1. The layout: offsets, widths, readers, writers

### A. How the 80-byte value is produced

**26100 (all 7 builds) and Insider:** RegisterSchema copies desc into a stack def. CommitSchema then builds the value and inserts it.

- The descriptor is located through u32[1]: `v7 = arg2 + arg2[+4] (u32);`
  (E/RegisterSchema/26100.9818.c:53; .8115.c:78 `v12 = arg2 + arg2[+4] (u32);`;
  29574.c:101 `v10 = arg2[+4] (u32);`).
- CommitSchema fills value+0x00..+0x17 with constants: `tmp_94 = 0x18;` `tmp_80 = 0x38;` `tmp_98 = 0x50;`
  (E/CommitSchema/26100.9818.c:47-49), and `tmp_90 = 0;` `tmp_88 = 0;` (:56-57).
- It then overwrites value+0x18..+0x4F with def+0x00..+0x37: `tmp_80 = [arg3] (u64);` (:65),
  `tmp_78 = arg3[+8] (u64);` (:66), `tmp_70 = arg3[+0x10] (u64);` (:69),
  `tmp_68 = arg3[+0x18] (u64);` (:70), `tmp_60 = arg3[+0x20] (u64);` (:73),
  `tmp_58 = arg3[+0x28] (u64);` (:74), `tmp_50 = arg3[+0x30] (u64);` (:77).
  In that frame tmp_98 is value+0, tmp_80 is value+0x18 and tmp_50 is value+0x48.
- The key is the 4-byte schema id: `tmp_b8 = 4;` `tmp_b0 = tmp_res10;` (:67-68), with `tmp_res10[0] = arg2;` (:59).
  The data length is `tmp_a8[0] = 0x50;` (:76) and the data pointer is `tmp_a0 = &tmp_98;` (:72).
- The row is inserted with `CmsTable::InsertRow([arg1],this,&tmp_b8,v4 + 0x62,...)` (:82).
  The redo record is logged with `CmsTransactionContext::AddRedoRecord (this,v5,0x11,&tmp_b8,tmp_a8,...)` (:91-92).

**17134:** RegisterSchema caches a copy of the caller's whole value, edits desc in place, and CommitSchema writes the cache.

- The copy: `memcpy(_Dst,arg2,[arg2] (u32);` (E/RegisterSchema/17134.c:61).
  The size is rounded: `*[v9] + 8 + v7 * 0x10) = [arg2] (u32) + 7U & 0xfffffff8;` (:65).
- CommitSchema takes the data length from that u32[0], `tmp_18 = (tmp_18[+4] (u32):*tmp_20[+8]);`,
  and the pointer `tmp_10 = tmp_20[+8] (u64);` (E/CommitSchema/17134.c:48-49).
  The key is the cached id at entry+0: `tmp_20 = arg1 * 0x10 + this[+0x10] (u64);` with `tmp_28[0] = 4;` (:46-47).
  The redo record uses opcode 0x11, `AddRedoRecord (v3,[this],0x11,v4,&tmp_18,...` (:62-63).

### B. Slot by slot

The "def" column is the 26100 in-memory offset, which is also the desc offset when u32[1] = 0x18. Lines are 26100.9818 unless marked.

| slot | value off | desc/def off | width the code uses | written by | read by, and what for |
|---|---|---|---|---|---|
| u32[0] | 0x00 | (header) | u32 | 26100/Ins: constant `tmp_98 = 0x50;` (CommitSchema 26100.9818.c:49). 17134: the caller's size rounded to 8 (RegisterSchema 17134.c:65, above) | 17134 CommitSchema uses it as the data length (17134.c:49). 26100.9711/.9818 gated check: `if ((((0x4f < v1) && (v1 <= arg5)) && (0x17 < arg2[+4] (u32))) &&` (RegisterSchema 26100.9818.c:144), with `v1 = [arg2] (u32);` (:143) |
| u32[1] | 0x04 | (header) | u32 | 26100/Ins: constant `tmp_94 = 0x18;` (CommitSchema :47). 17134: from the caller; every 17134 caller writes 0x18: `tmp_84 = 0x18;` (MspInitializeSchemas/17134.c:34), `tmp_64 = &tmp_50 - &tmp_68;` (D17:125783; tmp_50 lies 0x18 above tmp_68), `tmp_64 = 0x18;` (D17:123516) | locates desc in every RegisterSchema (above). 17134 also locates desc through it in `CmsBPlusTable` (D17:73513-73514 `v1 = arg3[+4] (u32); this[+0x18] = arg3 + v1;`). 26100.9711/.9818 gate: `(arg2[+4] (u32) <= v1 - 0x38)` (:145) |
| u32[2..5] | 0x08-0x17 | (header) | - | 26100/Ins: zero (`tmp_90 = 0; tmp_88 = 0;`, CommitSchema :56-57; nothing overwrites them). 17134: from the caller; the built-in callers zero them (`memset(&tmp_88,0,0x50);` MspInitializeSchemas/17134.c:32; `memset(&tmp_68,0,0x50);` D17:123512; byte loop D17:125777-125780) | no reader found |
| u32[6] | 0x18 | +0x00 | u64 together with u32[7] | RegisterSchema `v8 = [v7] (u64);` (:91) then `tmp_88 = v8;` (:111). CommitSchema copies it (:65; its initial `tmp_80 = 0x38;` (:48) is overwritten). The callers that are visible write 0x38: `tmp_50 = 0x38;` (D17:125784), `tmp_70 = 0x38;` (MspInitializeSchemas/17134.c:35), `tmp_50 = 0x38;` (D17:123517) | only the 26100.9711/.9818 feature-gated check `((([v7] (u32) == 0x38 && ...` (:65), which fails with 0xC0000032 (:136, :148). Any other use is **not settled** (no other reader found). 0x38 = 0x50 - 0x18 is arithmetic, not a code fact |
| u32[7] | 0x1C | +0x04 | **u16** (`v7[+4] (u16)`), with the u16 at +0x06 carried along in the u64 | from desc; with flag 0x4 the low u16 is set to 0xb (Q3). 17134 instead writes a whole u32: `v9[+4] (u32) = 0xb;` (RegisterSchema/17134.c:83) | key-rules selector (Q5) |
| u32[8] | 0x20 | +0x08 | u32 copied, read back as u16 | `tmp_80 = (arg1:v7[+8] (u64));` (:108; low half). 17134 values: `tmp_48 = 1;` (D17:125786); `tmp_68 = 0xe010;` / `0xe020` / `1` (MspInitializeSchemas/17134.c:52, 66, 207, 221), else 0 | 17134 CreateIndex → `CreateIndexRoot(this,tmp_70,tmp_78,[this[+0x18] (u64) + 8] (u16),` (D17:73075), which stores it in the table root, `arg2[+6] (u16) = arg3;` (D17:65092), or rejects a root whose value differs: `else if (arg2[+6] (u16) != arg3) {` (D17:65094). 26100: passed as the ushort argument of `FindIndexHeaderInPage` (D98:126265-126267); its use there was not traced. Meaning **not settled** |
| u32[9] | 0x24 | +0x0C | u32 | **overwritten with the schema id**: high half of :108 above (`arg1`); 17134 `v9[+0xc] (u32) = arg1;` (17134.c:81); 29574 `tmp_dc = arg1;` (29574.c:219) | compared with table root +0x10: `(v14[+0x10] (u32) == [this[+0x18] (u64) + 0xc] (u32))` (D98:102328) and `arg1[4] == arg3[+0xc] (u32)` (D98:108435). Written into a new root: `v2[4] = v5[+0xc] (u32);` (D98:224063) |
| u32[10] | 0x28 | +0x10 | u32 | **overwritten with the schema id**: `tmp_78 = ((v7[+0x10] (u64) >> 0x20):arg1);` (:107); 17134 `v9[+0x10] (u32) = arg1;` (17134.c:80). The built-in tables carry the id in this slot, and the caller passes it as the id: `tmp_40 = v3[2];` (MspInitializeSchemas/26100.9818.c:40) and `RegisterSchema(...,tmp_40,...)` (:60); `tmp_40 = v2[+2] (u32);` and `MsRegisterSchema(arg1,tmp_40,&tmp_68)` (InitializeRefsSchemas/26100.9818.c:41, 55) | compared with table root +0x0C: `(v14[+0xc] (u32) == [this[+0x18] (u64) + 0x10] (u32))` (D98:102327); `arg1[3] == arg3[+0x10] (u32)` (D98:108435) |
| u32[11] | 0x2C | +0x14 | u32 | copied (high half at :107). Flag 0x4 sets it to 0: `tmp_78 = arg1;` (:116); 17134 `v9[+0x14] (u32) = 0;` (17134.c:85); 29574 `tmp_d4 = 0;` (29574.c:187). 17134 values: `tmp_5c = 0xffffffff;` for ids 4, 0xe010, 6 and 0xe030 (MspInitializeSchemas/17134.c:39, 50, 64, 120), otherwise 0 | only the 26100.9711/.9818 gate `(0xfffffffd < v7[+0x14] (u32) - 1U)` (:66), which accepts only 0 and 0xFFFFFFFF. Any other use is **not settled** |
| u32[12] | 0x30 | +0x18 | u32 (copied as a u64 with u32[13]: `tmp_70 = v7[+0x18] (u64);` :93) | from desc. It must be a multiple of 8: `((v7[+0x18] (u32) & 7) == 0)` (:55); 17134 `if ([arg2 + ... + 0x18] (u32) == (... + 7 & 0xfffffffffffffff8))` (17134.c:26-28). Values: see Q2 | sets the table root size when flag 0x1000 is clear: `v2 = v1[+0x18] (u32); if (v2 == 0) { return [this[+0x10] (u64) + 0xcf4] (u32) - 0x50;` (GetMaximumRootSizeBytes, D98:121988-121990; GetMinimumRootSizeBytes D98:103976-103978 has the same form). `if (0xfffe < [this[+0x18] (u64) + 0x18] (u32)) { return -0x3ffffff3;` (CreateIndex, D98:102283-102284). New root size: `v8 = v5[+0x20] (u32) + v5[+0x18] (u32);` (UpdateEmbeddedTableSchema, D98:224051) |
| u32[13] | 0x34 | +0x1C | u32 | from desc; it must be a multiple of 8 on 26100/Ins (:55, `((v7[+0x1c] (u32) & 7) == 0)`) | see Q5 |
| u32[14] | 0x38 | +0x20 | u32 | `tmp_68 = v7[+0x20] (u32);` (:88). 17134 values: 0, except `tmp_50 = 0x100;` (id 0xe090, MspInitializeSchemas/17134.c:177) and 0x200 (id 0x150, InitializeRefsSchemas/17134.c:18 → `tmp_30 = arg7;` D17:125790) | added to u32[12] for a new root's size (D98:224051) |
| u32[15] | 0x3C | +0x24 | u32 | computed (Q2) | `tmp_190 = [this[+0x18] (u64) + 0x24] (u32) - 0x58;` (InsertWithBucketSplit D98:142198; PushIndexRoot D98:222752); shift operand in FindFirstIndexEntry / FindNextIndexEntry / AttemptSiblingMerge (D98:37635, 39379, 83022) |
| u32[16] | 0x40 | +0x28 | u32 | computed (Q2) | upper bound on a row: `if ([this[+0x18] (u64) + 0x28] (u32) + 0x10 < ((v32 + 7 & 0xfffffff8) + 0x10 + v22)) { v14 = -0x3ffff6fc;` (AddToIndex, D98:9874-9876). `v8 = ... + 0x28); if (v8 <= [arg2] (u32) + 8) { v3 = -0x3fffff45;` (InsertMetaRow, D98:18253-18255). Root size when flag 0x1000 is set: `v2 = v1[+0x28] (u32);` (D98:121986) |
| u32[17] | 0x44 | +0x2C | u32 | flags (Q3) | Q3 |
| u32[18..19] | 0x48-0x4F | +0x30 | u64 | `tmp_58 = v7[+0x30] (u64);` (:94). CommitSchema starts from `tmp_50 = 0x4b00000001;` (:55), then overwrites it from def+0x30 (:77). 17134 callers: `tmp_20 = 1; tmp_1c = 0x4b;` (D17:125793-125794), `tmp_40 = 1;` / `tmp_3c = 0x4b;` (MspInitializeSchemas/17134.c:45, 37), `tmp_20 = 1; tmp_1c = 0x4b;` (D17:123523-123524) | only the 26100.9711/.9818 gate `(v7[+0x30] (u32) == 1)` (:65). Any other use is **not settled** |

The in-memory def has more fields past +0x37. These are pointers, not on disk:

- +0x38 is the key-rules object: `tmp_50 = GetKeyRulesInternal(v5);` (:73).
- +0x40 is the original key-rules object when flag 0x1 is set: `v10 = tmp_50;` (:85) and `tmp_48 = v10;` (:122).
- +0x48 is the volume: `tmp_40 = this[+8] (u64);` (:92).
- +0x50.. holds four callbacks (:105-110).

CommitSchema copies only def+0x00..+0x37 (CommitSchema :65-77). The definition is kept in a hash node, and `GetPropertyDef` returns `(v2 + 0x20)` (D98:101873). The node holds the id at +0x18 and the def from +0x20 on: `v3[+0x18] (u32) = arg1;` and `v3[+0x20] (u64) = tmp_98;` (RegisterSchema/26100.8115.c:181-182).

Conclusion: The value is a 0x18-byte header followed by a 0x38-byte definition. In every build that writes it, the header is u32[0] = 0x50 and u32[1] = 0x18 (constants in 26100/Insider CommitSchema; caller-supplied on 17134, where every built-in caller supplies them), with u32[2..5] = 0.

The definition starts at value + u32[1]. The driver:

- reads u32[7] as a u16 key-rules selector;
- overwrites u32[9] and u32[10] with the schema id on registration;
- requires u32[12] (and, on 26100/Insider, u32[13]) to be multiples of 8;
- recomputes u32[15] and u32[16];
- treats u32[17] as flags.

u32[12], u32[13], u32[14] and u32[16] are sizes for the table root and for rows (cited readers). The 26100.9711/.9818 gate checks u32[6] = 0x38, u32[18] = 1 and u32[11] ∈ {0, 0xFFFFFFFF}. Any other use of u32[6], u32[8], u32[11], u32[18] and u32[19] is not settled from these sources.

---

## Q2. Which slots depend on the volume, and where they are computed

**u32[15] (desc+0x24): input 2 is replaced by the volume's page size.** Any other input must already equal it.

- 26100.9818 computes the page size: `v6 = 1 << ([this[+8] (u64) + 0x40] (u32) & 0x1f); v1 = [this[+8] (u64) + 0xcf4] (u32); if (v1 <= v6) { v1 = v6; }` (E/RegisterSchema/26100.9818.c:56-60).
- It accepts only that value or 2: `if (((v7[+0x24] (u32) == v1) || (v7[+0x24] (u32) == 2)) &&` (:61). Anything else gives 0xC000000D (:139).
- Input 2 is replaced: `if (v7[+0x24] (u32) == 2) { tmp_64 = 1 << (tmp_40[+0x40] (u32) & 0x1f); if (tmp_64 < tmp_40[+0xcf4] (u32)) { tmp_64 = tmp_40[+0xcf4] (u32);` (:96-99).
- The same code is in 26100.8115 (:82-89, :128-135), 17134 (:29-35, :68-76, with field `+ 0xb3c`) and 29574 (:110-118, :162-168, with field `+ 0xd44`). 29659 uses field `+ 0xd04` (29659.c:70) and 29683 uses `+ 0xcf4` (29683.c:74).

The two volume fields come from the `CmsVolume` constructor:

- D98:202335 `this[+0x40] (u32) = arg2;` and D98:202336 `this[+0x44] (u32) = 1 << (arg2 & 0x3f);`.
- D98:202339-202343 `v1 = 0x4000; if (arg2 != 0xc) { v1 = 0x10000; } this[+0xcf4] (u32) = v1;`.
- 17134 has the same code: D17:54934 `this[+0x40] (u32) = arg2;` and D17:54943-54948 `v3 = 0x4000; if (arg2 != 0xc) { v3 = 0x10000; } ... this[+0xb3c] (u32) = v3;`.
- 29574 has it too: DI:272647, 272651-272655 (`this[+0xd44] (u32) = v1;`).
- vol+0x40 is the cluster shift: `ProduceBTableObject` is given `v7[+0xcf4] (u32) >> (v7[+0x40] (u32) & 0x1f)` (E/InitializeIdSchemaTable/26100.9818.c:68).
- So u32[15] = max(cluster size, page size) = 0x4000 when the cluster shift is 12 and 0x10000 otherwise, in 17134, 26100.9818 and 29574. The 29659/29683 constructors were not read.

**u32[16] (desc+0x28): input 8 is replaced by `u32[15] >> 2 & 0x3ffffff8`.**

- `if (tmp_60 == 8) { tmp_60 = tmp_64 >> 2 & 0x3ffffff8; }` (26100.9818.c:102-104), with `tmp_60 = v7[+0x28] (u32);` (:89).
- The same code is in .8115.c:138-139 (`if (v12[+0x28] (u32) == 8) { v7 = tmp_74 >> 2 & 0x3ffffff8;`), 17134.c:77-78 and 29574.c:169-170.
- That gives 0x1000 for a 0x4000 page and 0x4000 for a 0x10000 page.
- 17134's InitializeRefsSchemas computes the same values directly: `v1 = MsGetVolumePageSizeInBytes(arg1); v2 = (v1 * 0x19) / 100;` (E/InitializeRefsSchemas/17134.c:10-11) → `tmp_28 = arg8 & 0xfffffff8;` (D17:125791). `MsGetVolumePageSizeInBytes` returns `arg1[+0xb3c] (u32)` (D17:176868).
- 17134 MspInitializeSchemas uses the same formula for ids 0xe0d0, 0xe0e0 and 0xe0f0: `v3 = (v1 * 0x19) / 100;` and `tmp_48 = v3 & 0xfffffffffffffff8;` (:195-197), with `v1 = arg1[+0xb3c] (u32);` (:31).
- A value other than 8 is kept. 17134 registers ids 4 and 0xe070 with `tmp_48 = 0xffffffff;` (MspInitializeSchemas/17134.c:44, 168), which gives u32[16] = 0xFFFFFFFF and u32[17] = 0. This is what the code predicts for those two rows on a 17134-formatted volume. It was not checked on disk.

**u32[12] of schema 0xe060 on 17134 depends on the cluster size.**

- `tmp_38 = (0x55 << (arg1[+0x40] (u32) & 0x1f)) / 100 & 0x7fffff8;` (RegisterSchemaTableSchema, D17:123518), registered as id 0xe060 at D17:123525-123526.
- Arithmetic gives 0xD98 for 4 KiB clusters and 0xD998 for 64 KiB clusters.
- 26100.9818 and 29574 have no RegisterSchemaTableSchema in their index. There 0xe060 must come from MspInitializeSchemas' static table, because `CmsVolume::Start` registers only through MspInitializeSchemas (D98:214314) before `InitializeIdSchemaTable` looks up `GetPropertyDef(...,0xe060)` (E/InitializeIdSchemaTable/26100.9818.c:41). That is an inference from call order.

**Where the 26100/Insider default definitions come from:**

- The definitions come from static data tables, not code. MspInitializeSchemas copies 7 qwords per entry: `v3 = &global@1401d6270;` ... `tmp_50 = *v3;` ... `tmp_20 = v3[6];` ... `v3 = v3 + 7, v3 == &global@1401d6548` (E/MspInitializeSchemas/26100.9818.c:36-44, 62). That is (0x1401d6548 - 0x1401d6270) / 0x38 = 13 entries; .8115 has the same 13 (`&global@1401d41d0` .. `&global@1401d44a8`, :36, :62).
- InitializeRefsSchemas iterates `&RefsSchemaSet` to `&RefsEnableDirtyRemount` in steps of 7 pointers (E/InitializeRefsSchemas/26100.9818.c:33-35, 57).
- The decompilations do not contain the table bytes. **The 26100/Insider default slot values are therefore not settled here.** In 26100.8972/.9444 and 29574 Ghidra typed the table start as the string `"8"` (E/MspInitializeSchemas/26100.8972.c:36 `v3 = "8";`). That only says the first bytes are 0x38 0x00.

**Volume version: no slot is computed from it.** Version enters through two other routes.

(i) Existing rows are never rewritten, so a row keeps the values of the driver that first committed it.

- `InitializePhase2` registers a disk row only when its id is not yet registered: `v5 = GetPropertyDef(this,v1); if (v5 == 0x0) { ... v3 = RegisterSchema(this,v1,tmp_120,...,tmp_128);` (D98:221125-221133).
- RegisterSchema returns at once for a known id: `if (v4 != 0x0) { return 0x40000000; }` (E/RegisterSchema/26100.9818.c:46-49). 17134 returns `-0x3fffffcb` instead (17134.c:24-25, 106).
- CommitSchema is reached only for a new registration (`if ((this[0x38] == 0x0) && (v3 = Helpers::CommitSchema`, :123-124) or for a row that PinRow cannot find (D98:221192, 221202-221206).
- There is no other caller of CommitSchema/RegisterSchema/MsRegisterSchema in D98 than those listed in Q4.

(ii) Which definition sits in memory depends on the order of registration.

- `Start` registers the MspInitializeSchemas ids from the static table first: `v21[0x38] = 0x1; v6 = MspInitializeSchemas(...)` (D98:214313-214314). It then reads the disk rows: `CmsSchemaTable::InitializePhase2` (D98:214444).
  So for those ids the in-memory def is this driver's own, even when the disk row differs.
- `RefsMountVolume` calls `InitializeRefsSchemas` (D98:429127) after `MsInitializeVolume` (D98:429063), which calls `CmsVolume::Start` (D98:196433).
  So an InitializeRefsSchemas id that already has a row on disk is registered from that row in InitializePhase2. InitializeRefsSchemas' own definition then hits the 0x40000000 return.

The code also has two version-dependent readers:

- CheckIndexHeaderRecurse: `if (((this[0x846]:this[0x847]) < 0x30a) && (arg3[+4] (u16) == 9))` (D98:108567).
- `CmsVolume::FormattedSinceVersion(this,0x30f)` combined with flag 0x2 (D98:109021-109023).

Conclusion: Two slots are computed from the volume in RegisterSchema:

- u32[15] = max(1 << cluster shift, page size). The page size is 0x4000 when the shift is 12 and 0x10000 otherwise, set in the CmsVolume constructor (17134, 26100.9818, 29574).
- u32[16] = u32[15] >> 2 & 0x3ffffff8 whenever the input is 8. 17134 InitializeRefsSchemas and three of its MspInitializeSchemas entries pass page·25/100 directly, which gives the same result.

On 17134 a third slot depends on the volume: the u32[12] of schema 0xe060 = (0x55 << cluster shift)/100 & 0x7fffff8.

No slot is computed from the volume version. The code shows how version-specific values persist: committed rows are never rewritten by these paths, and for ids of the static table the driver uses its own definition in memory regardless of the row. The 26100/Insider static defaults are not visible in the decompilations.

---

## Q3. u32[17] (definition +0x44 = desc/def +0x2C)

### Writers

There are only two writers.

**RegisterSchema** copies the flags word from desc and adds bit 0x2 when bit 0x4 is set:

- 26100.9818 `tmp_5c = v7[+0x2c] (u32);` (:90) and `if ((tmp_5c & 4) != 0) { tmp_5c = tmp_5c | 2;` (:112-113).
- 26100.8115 `tmp_6c = v10;` / `tmp_6c = v10 | 2;` (:152-154), and for the hash-node copy `tmp_a0 = (v10:tmp_70) | 0x200000000;` (:165).
- 29574 `tmp_bc = v17 | 2;` (:189); 29683 :143; 29659 :134.
- 17134 in place: `v9[+0x2c] (u32) = v9[+0x2c] (u32) | 2;` (17134.c:84).

**The callers**, which supply the value:

- 17134 InitializeSchema `tmp_24 = arg9;` (D17:125792), with arg9 = 0, 1, 1, 0xc, 0xc, 0x81, 0, 0, 9, 9 for ids 0x130, 0x110, 0x180, 0x120, 0x1a0, 0x140, 0x150, 0x160, 0x170, 0x190 (E/InitializeRefsSchemas/17134.c:12-21).
- 17134 MspInitializeSchemas puts the flags in the high half of `tmp_48`: 0x32 (0xe010, 6), 0x42 (0xe0b0), 0x500 (0xe0c0), 0x200 (0xe100), 0x4 (0xe050), 0xc (0xe0f0), 0x1 (0xe0e0), 0xc2 (0xe080), 0x80 (0xe110), 0 for the rest (MspInitializeSchemas/17134.c:57, 71, 85, 99, 113, 154, 211, 225, 241, 256).
- 17134 RegisterSchemaTableSchema `tmp_28 = 8;` gives 0 for 0xe060 (D17:123522).
- 26100/Insider: the static tables (not visible), the disk rows (InitializePhase2) and redo records (RedoAddSchema).

No other writer exists in the three whole decompilations: searching for `0x18) + 0x2c) =` and `|=` finds nothing in D17, D98 or DI.

### Readers

The census covers expressions of the form `*(X + 0x18) + 0x2c)`. It finds 129 sites in D98, 116 in D17 and 162 in DI. The D98 breakdown by mask is 0x1: 39, 0x2: 23, 0x4: 22, 0x80 (sign test): 16, 0x1000: 13, 0x800: 3, 0x200: 2, other forms: 11. The full D98 list is in the appendix. These are pattern hits: a few (e.g. D98:75138, which loads a pointer) are not definition reads. The typed-variable readers below are additional to the census.

**Bit 0x1**

- *Selects other key rules.* 26100.9818: `if ((v9 & 1) != 0) { if (v5 == 9) { v8 = 0x13; } else if (v5 == 0xf) { v8 = 0x14; } v10 = tmp_50; tmp_50 = GetKeyRulesInternal(v8);` (:78-86), with `v8 = 7;` as the default (:54). The same is in .8115 (:109-118) and 29574 (:136-149).
  17134 chooses at use time: `if ((arg4[+0x2c] (u32) & 1) == 0) { v2 = arg4[+4]; } else { v2 = 7; }` (D17:107875-107880; also D17:66563-66568).
- *Inserts become "meta rows".* `if (([this[+0x18] (u64) + 0x2c] (u32) & 1) == 0) { ... AddToIndex ... } else { v1 = InsertMetaRow(...)` appears at D98:8449-8460, D17:95351-95362 and DI:58255-58259.
- *Refused as a table set's schema.* `if (((v3[+0x4c] (u32) & 1) == 0) && ...) { this[+0x104] (u32) = arg1; return 0; } return -0x3fffff45;` (E/InitializeSchemaId/26100.9818.c:38-44; same in 26100.8115, 29574, 29659). The hash node is +0x20 = def, so node+0x4C = def+0x2C (RegisterSchema/26100.8115.c:182-187).
- 33 other sites in D98 (PinRow, UpdateRow, DeleteRow, Enumerate, the redo-record formatters, CreateIndex, ...; appendix).

**Bit 0x2**

- *It is the source of node-header byte +0x0D bit 0x04.* D98 InitializeIndexHeader: `this[0xd] = arg4;` (D98:111923), then `if ((arg1[+0x2c] (u32) & 2) == 0) { return; } this[0xd] = (arg4 | 4);` (D98:111926-111929).
  The same appears in DI:171082, 171085-171086 and in 17134 `CmsBPlusTable::MmsInitializeIndexHeader`: `arg1[0xd] = arg5;` (D17:65173), `if (([this[+0x18] (u64) + 0x2c] (u32) & 2) != 0) { arg1[0xd] = (arg5 | 4); }` (D17:65176-65177).
- The `_SmsPropertyDef` passed in is the table's def, `this[+0x18]`, in every D98 caller: DeleteIndexEntry D98:20411, InsertWithBucketSplit 142282, PopIndexRoot 222601, PushIndexRoot 222839 and 222847, func@1401c9c70 385091. UpdateEmbeddedTableSchema passes the new def `v5` (D98:224075).
- The caller's flag argument either comes from the old header or is a constant:
  - `this_00[0xd] & 0xfffffff6` (D98:20412-20413);
  - `this_00[0xd] & 0xfffffff7` (142283);
  - `(v6 != 0x0) + '\x02'` (222603);
  - `arg2[0xd] & 0xfffffffd` (222840-222841);
  - `arg2[0xd] & 0xfffffff7 | 1` (222849-222850);
  - `v7[0xd]` (224077);
  - `2` (385093).
  None of those masks clears 0x04.
- *Forbidden with key rules 0xf.* `((v7[+0x2c] (u32) & 2) == 0 || (v7[+4] (u16) != 0xf))` (26100.9818.c:62); otherwise 0xC000000D (:139). The same check is in .8115.c:91-92 and 29574.c:120-121; it is absent from 17134.
- *Implied by 0x4.* RegisterSchema (writers above).
- *Gates the AVL pin cache.* `if (([arg1[+0x18] (u64) + 0x2c] (u32) & 2) == 0) { return '\0'; }` (CmsPinCache::ShouldUseAvl, D98:104586-104587).
- 22 other D98 sites: AddToIndex, UpdateInIndex, FindFirstIndexEntry, FindNextIndexEntry, InsertSimple, MergeTwoRuns, ... (appendix). D98:108999 and 109021-109023 combine it with node-header bit 0x08 and `FormattedSinceVersion(this,0x30f)`.

**Bit 0x4**

- *It rewrites the registration.* 26100.9818:
  - key rules forced: `v11 = 0xb; v5 = 0xb; if ((v7[+0x2c] (u32) & 4) == 0) { v5 = v7[+4] (u16); }` (:68-72);
  - the stored selector u16 set to 0xb: `tmp_88[+0] (6 bytes) = (v11:v8);` (:115);
  - u32[11] zeroed (:116);
  - 0x2 set (:113);
  - callbacks replaced: `tmp_38 = CmsStream::SliceRangeOnAbort; tmp_30 = CmsStream::CopyUserPayloadToTuGenTreeUpdateCb; tmp_28 = CmsStream::RestoreTuGenUserPayloadToCurrentGenCb; tmp_20 = CmsStream::PersistStreamTablePayloadTreeUpdateCb;` (:117-120).
  17134 does the same in place (17134.c:82-86), but without callbacks.
- *Must match the table set.* `((((v3[+0x4c] (u32) >> 2) ^ this[0x148] >> 1) & 1) == 0)` (InitializeSchemaId/26100.9818.c:39-40; 29659.c:39-40 is the same as a bool compare). The only writer in D98 that sets bit 0x2 of the table set's byte 0x148 is the `TmsTableSet<struct_CmsStreamSetCallbacks>` constructor: `this[0x148] = ... (this[0x148] | 2);` (D98:117056).
- *Changes leaf-node handling.* 22 D98 sites test `((flags & 4) == 0) || (header[0xc] != 0)`. Examples: AddToIndex D98:10213-10214, MergeRowsInBucketNoAbort 88137-88138, AddUndoForSliceFastPath 12218-12219, and ReplaceRangeRow 11028-11034, which then calls `CanSliceBeFastPathed(v15,...)` with v15 = 1 only on that path (11038).
  `UseStreamIndexEntry`: `if (((arg1[+0x2c] (u32) & 4) != 0) && (this[0xc] == 0x0)) { return true; }` (D98:104362-104363).
  Header byte +0x0C is the node level: InitializeIndexHeader `this[0xc] = arg3;` (D98:111915), and PushIndexRoot passes `arg2[0xc] + '\x01'` (D98:222848).
- Redo-time table instantiation branches on it (D98:251301, 251488).

**Other bits seen**

- 0x80: 16 sign tests `(char)... < '\0'` in D98.
- 0x100: copied into table byte 0x10 bit 2, `v4 = ([this[+0x18] (u64) + 0x2c] (u32) >> 6) & 0xffffffffffffff04;` (D98:31715-31717); 17134 `([arg3 + v1 + 0x2c] (u32) & 0x100) << 0x13` (D17:73516).
- 0x200: `v8[0x10] = (v8[0x10] | 2);` (ProduceBTableObject, D98:31646-31648; D17:13188-13189 tests the same bit).
- 0x800: OptimizeTree / OptimizeTablePagesParallel.
- 0x1000: picks the root-size source (GetMaximumRootSizeBytes D98:121987; GetMinimumRootSizeBytes D98:103975; UpdateEmbeddedTableSchema D98:224050).

Conclusion: u32[17] is a flags word. The driver copies it from the definition and adds 0x2 whenever 0x4 is set (all builds). Nothing else writes it.

- **0x1:** selects alternative key rules (26100/Ins: 9→0x13, 0xf→0x14, else 7; 17134: 7), routes inserts to InsertMetaRow, and disqualifies the schema as a table set's schema id.
- **0x2:** is the source of node-header byte +0x0D bit 0x04. InitializeIndexHeader / MmsInitializeIndexHeader write the caller's flag byte and OR in 0x04 exactly when def flag 0x2 is set (17134, 26100.9818, 29574). A header built from a constant therefore has 0x04 iff the table's u32[17] has 0x2; a re-initialised header can also keep 0x04 from its old value. Bit 0x2 is also refused together with key rules 0xf, and gates ShouldUseAvl.
- **0x4:** forces key rules 0xb, zeroes u32[11], installs the CmsStream callbacks, must match the table set's stream-set bit, and enables a level-0-only path in the insert, merge and slice code.

What the node bit 0x04 itself does was not traced: **not settled**.

---

## Q4. The two copies (roots 3 and 9): how a row reaches each, and when rows are added

**The two trees.** The Schema Table object holds a `CmsFailoverBPlusTable` built over the two checkpoint roots.

- 26100.9818 `Start`: `tmp_f0 = SmsCheckpointRecord::GetGlobalTableRoot(v12,3,v7); pLStack_e8 = SmsCheckpointRecord::GetGlobalTableRoot (v12,9,v7);` (D98:214310-214312). `&tmp_f0` is then passed to `InitializePhase2` (D98:214444-214446).
- 29574 does the same: DI:283625-283627, and `InitializePhase2 (..., &tmp_d8, ...)` at DI:283747-283749.
- 17134 reads the checkpoint's offset table directly: `tmp_38 = (tmp_30[+0xa0] (u32) + tmp_30); v24 = tmp_30[+0xb8] (u32); ... tmp_30 = v24 + tmp_30;` (D17:55482-55485), then `v25 = &tmp_38;` → `InitializePhase2` (D17:55604-55605).
  0xa0 = 0x94 + 4·3 and 0xb8 = 0x94 + 4·9 match the D98 root lookup: `v1 = 0x94;` ... `return (this + [this + v1 + arg1 * 4] (u32));` (D98:155284, 155289). That 17134's base is also 0x94 is an inference from this match.
- `InitializeIdSchemaTable` builds both trees from those two pointers, using the 0xe060 definition:
  - `v2 = GetPropertyDef(v7[+0xd28],0xe060);` (E/InitializeIdSchemaTable/26100.9818.c:41);
  - `do { v1 = CmsTableFactory::ProduceBTableObject (arg2,v2, [(arg4 - tmp_e8) + v5], ...` with `} while (v9 < 2);` (:62-84);
  - each is added in order: `CmsFailoverBPlusTable::AddTable ([arg1], [tmp_e8 + v6] (u64),&tmp_f8);` (:89-91);
  - the identifiers are `tmp_e8[2] = 1; tmp_e8[3] = 6;` (:34-35).
  - 17134 is the same: E/InitializeIdSchemaTable/17134.c:36-37, 58-74 (with `GetSchema(...,0xe060)` at :61) and :87-89.
- `AddTable` puts the first tree at +0x20 and the second at +0x28: `if (this[+0x20] (u64) == 0) { ... this[+0x20] (u64) = arg1; } else if (this[+0x28] (u64) == 0) { ... this[+0x28] (u64) = arg1; }` (D98:155775-155786).
- So +0x20 is the root-3 tree and +0x28 is the root-9 tree. The failover table's own def is 0xe060's: `v3[3] = v2;` (E/InitializeIdSchemaTable/26100.9818.c:55). It is the Schema Table's first member: `[arg1] = v3;` (:61).

**One insert reaches both trees.**

- CommitSchema inserts into `[arg1]`, which is the failover table (Q1 A).
- `CmsTable::InsertRow` tests the 0xe060 flags: `if (([this[+0x18] (u64) + 0x2c] (u32) & 1) == 0)` → `(**([this] (u64) + 0x58))(this)` (D98:8449-8456).
- The failover class has `virtual long CmsFailoverBPlusTable::AddToIndex` (D98:150020). That this AddToIndex is the method in slot +0x58 is inferred from the `CmsBPlusTable::AddToIndex` comparison at the same slot (D98:8450); the vtable bytes were not read. That AddToIndex runs `InvokeTableMethodInternal (this,0x101,arg1, ...AddToIndex lambda..., &tmp_58, ...)` (D98:150092-150099).
- `InvokeTableMethodInternal` makes two calls for op 0x101 (low byte 1, second byte 1; split at D98:58175-58181):
  - `v14 = (*arg4)(arg3,this[+0x30] (u64),arg5);` (D98:58333);
  - after `goto label@14004153f`, `v15 = (*arg4)(arg3,this[+0x28] (u64),arg5,0x100);` (D98:58262).
  Both calls pass the same row (arg5).
- +0x30 is the first tree when both load. `InitializeTables`: `if (tmp_res20 == 2) { this[+0x30] (u64) = [v1] (u64);` with `v1 = this + 0x20;` (D98:58762, 58793-58794).
  Otherwise +0x30 is one tree and +0x38 the other, and the other is marked and triaged: `this[+0x30] (u64) = **tmp_res8; ... this[+0x38] (u64) = v3; ... *v2 = *v2 | 8;` and `TriageReviveFromBackup` (D98:58803-58815).
- The degraded paths of InvokeTableMethodInternal (with +0x38 set) were not followed: **not settled**.

**Both roots go back to the checkpoint.**

- `FormatCheckpointRecord` loads the two trees: `_Size = *this[+0xd28]; tmp_b8[3] = _Size[+0x20] (u64);` ... `tmp_70 = _Size[+0x28] (u64);` (D98:217061-217062, 217069). In that frame tmp_70 is index 9 of the tmp_b8 array.
- For each `v13` from 0 (`v13 = 0;`, D98:217006) to 12, it copies the tree's root into `SmsCheckpointRecord::GetGlobalTableRoot(arg1,v13,...)`: `memmove(_Dst,(v2 + 0x20),_Size);` ... `} while (v13 < 0xd);` (D98:217073-217090).
- The tree at +0x20 is written to root 3 and the tree at +0x28 to root 9.

**When rows are added.** The complete caller set in D98 is:

- RegisterSchema callers: MsRegisterSchema ← InitializeRefsSchemas; MspInitializeSchemas; InitializePhase2; RedoAddSchema.
- CommitSchema callers: RegisterSchema and InitializePostRedo (D98:154888, 155017, 168271, 199409, 221132, 221204, 252859).

The cases are:

1. **Mount, built-in schemas (26100/Insider).** `v21[0x38] = 0x1;` happens before `MspInitializeSchemas` (D98:214313-214314), and RegisterSchema commits only `if ((this[0x38] == 0x0) &&` (26100.9818.c:123). So these ids are registered in memory only.
   After the log, `InitializePostRedo` pins each registered id's row and commits the missing ones: `v1 = CmsTable::PinRow([this],arg1,&tmp_88,...)`; `if (v1 == -0x3fffffcc) { if (([arg1[+8] (u64) + 0xd34] (u32) & 2) == 0) { v1 = Helpers::CommitSchema (this,v4[+0x18] (u32), (v4 + 0x20),arg1);` (D98:221192, 221202-221206).
   It then clears the deferral: `this[0x38] = (CmsSchemaTable)0x0;` (D98:221219-221220).
   The order in Start is InitializePhase2 (D98:214444) → InitializeVolumeRedoLog (214529) → InitializePostRedo (214539).
   17134 does the same through `v9[+0x1c] (u32) |= 1` (D17:55484), RegisterSchemaTableSchema and MspInitializeSchemas (55486-55488). The post-pass is inside InitializePhase2: `if ((v4 & 1) != 0) { ... v2 = CmsTable::PinRow(...)` ... `if (v2 == -0x3fffffcc) { v2 = CommitSchema(this,v8,arg1);` ... `this[+0x1c] (u32) = v4 & 0xfffffffe;` (D17:17696, 17711, 17721-17722, 17729).
2. **After mount, InitializeRefsSchemas ids** (D98:429127; 17134 D17:265967). These are committed at once when not registered yet. RegisterSchema returns 0x40000000 for an id InitializePhase2 already registered from its disk row.
3. **Redo.** RedoAddSchema reads `RedoValueAsUlong(arg2,0,tmp_res20)` (the id) and `RedoValueAsData(arg2,1,...)` (the 0x50 value), then calls `CmsSchemaTable::RegisterSchema (..., tmp_res20[0], tmp_30, &tmp_28, arg1, tmp_38[0])` with zeroed callbacks (E/RedoAddSchema/26100.9818.c:24-35). On 26100/Insider this runs while this[0x38] = 1 (set at D98:214313, cleared at 221220), so it registers without committing, and any missing row is committed by InitializePostRedo.
   17134 clears its deferral bit in InitializePhase2 (D17:17729), before `InitializeVolumeRedoLog` (D17:55674). A 17134 RedoAddSchema for an unregistered id would therefore commit, `if ((((this[+0x1c] (u32) & 1) == 0) && (([this[+8] (u64) + 0xb5c] (u32) & 2) == 0)) && (v4 = CommitSchema(` (RegisterSchema/17134.c:87-89).
   That log replay happens inside InitializeVolumeRedoLog is inferred from its name; it was not traced.
4. **Reading rows back.** InitializePhase2 enumerates the table and registers each row not yet known: `v3 = CmsTable::Enumerate([this],arg1,...)` and `v1 = *tmp_130;` → RegisterSchema with the row's value and length (D98:221114-221133). 0xC000090C (unknown key rules) is ignored: `if (v3 == -0x3ffff6f4) { v3 = 0; }` (221134-221136). Under the feature flag a key shorter than 4 bytes fails: `if ((v4 != 0) && (tmp_138[0] < 4)) { v3 = -0x3fffffce;` (221119-221120).
   17134 is the same without those two checks (D17:17680-17688).

Conclusion: Each commit produces one row value and one InsertRow on the failover table. From the lines read, the failover AddToIndex applies that insert to the tree at +0x30 (the root-3 tree when both trees loaded) and to the tree at +0x28 (the root-9 tree). The checkpoint writer then copies the +0x20 tree's root to root 3 and the +0x28 tree's root to root 9. Each commit also logs one redo record, opcode 0x11 (key = 4-byte id, data = the 0x50 value).

Rows are added only in two cases:

- when an id is registered while deferral is off (InitializeRefsSchemas after mount; 17134 redo);
- when a registered id's row is missing at the end of mount (26100/Insider InitializePostRedo; the 17134 InitializePhase2 post-pass).

Existing rows are never rewritten by these paths. The degraded failover paths are not settled.

---

## Q5. u32[7] (key-rules selector) and u32[13] (definition +0x34)

**u32[7] = desc +0x04, read as a u16.**

- RegisterSchema reads it: `v5 = v7[+4] (u16);` (26100.9818.c:71); `v15 = v12[+4] (u16); if (0x14 < v15) { return -0x3ffff6f4; }` (.8115.c:96-98); 29574.c:124-126 is the same.
- It is an index into a table of rule objects: `if (arg1 < 0x15) { return [&global@1401cd370 + arg1 * 8] (u64); } return 0;` (GetKeyRulesInternal, D98:101627-101628). The same is in E/GetKeyRulesInternal 29574.c:20-21, 29659.c:35-40 and 26100.9974.c:52-53.
  .8115 reads the table inline: `tmp_60 = [&global@1401cb370 + v15 * 8] (u64);` (:104).
  A null entry fails: `if (tmp_50 == 0) { return -0x3ffff6f4; }` (26100.9818.c:74-76).
- The selected object is stored in def+0x38 (:73), and bit 0x1 swaps it (Q3).
- Value 0xf is refused together with flag 0x2 (:62). Flag 0x4 replaces the value with 0xb (Q3).
- Run-time readers of def+0x04 (u16):
  - MsKeyTypeFromSchemaId `v1 = v2[+4] (u16);` (D98:196784);
  - MinstoreGetTableType `v1 = [arg1[+0x18] (u64) + 4] (u16);` (D98:222446);
  - CmsTableSetBase::Initialize `([arg2[+0x18] (u64) + 4] (u16) != 0xf | ...` into the set's byte 0x148 bit 0 (D98:53375-53377);
  - CheckIndexHeaderRecurse `== 9` with version < 0x30a (D98:108567) and `== 10` (D98:108806);
  - CheckEmbeddedRoot `if (arg2[+4] (u16) == 9) {` (D98:152370);
  - InstantiateOrFindTableSetForRedo `... + 4) == 0xf` (D98:251302);
  - InstantiateTableForRedo (D98:251481), DeleteFileTable (D98:236601), RedoDeleteTable (D98:253378).
- **17134** has no GetKeyRulesInternal and does not check the value in RegisterSchema. The rule object is fetched at use time: `CmsKeyRules::GetKeyRules([this][+0x18] (u64) + 4))` (D17:72226, 146068, 186454), or 7 when flag 0x1 is set (D17:66563-66569, 107875-107881).
  `GetKeyRules` reads three tables: `if (arg1 < 0xd) { ... v1 = KeyRuleTables; } else if (arg1 < 0x1000) { v2 = (arg1 - global@1c0137be4); v1 = global@1c0137bd8; } else { ... }` (D17:107903-107913).
- 17134 built-in values (E/InitializeRefsSchemas/17134.c:12-21 arg3; MspInitializeSchemas/17134.c `tmp_6c`; D17:123513 `tmp_4c = 2;` for 0xe060) are 1, 2, 3, 6, 8, 9 and 10. Rows with flag 0x4 (0x120, 0x1a0, 0xe050, 0xe0f0) are rewritten to 0xb by RegisterSchema/17134.c:83 before commit. This is a code prediction for 17134-formatted rows; it was not checked on disk.

**u32[13] = desc +0x1C (u32): the size of an area in the table root between the 0x28-byte root header and the index header.**

- RegisterSchema only checks alignment: `((v7[+0x1c] (u32) & 7) == 0)` (26100.9818.c:55; .8115.c:79; 29574.c:104). 17134 does not check it (17134.c:26-28 test +0x18 only), but its InitializeSchema rounds the input: `tmp_34 = arg6 + 7U & 0xfffffff8;` (D17:125788).
- Creating a root. 17134 CreateIndex: `[tmp_78] (u32) = [this[+0x18] (u64) + 0x1c] (u32) + 0x28; tmp_78[+4] (u16) = 0x28;` (D17:73079-73080). The index header is then sized `(v20 - [this[+0x18] (u64) + 0x1c] (u32)) - 0x28` (D17:73133).
  26100.9818 UpdateEmbeddedTableSchema: `*v2 = v5[+0x1c] (u32) + 0x28;` with `v2[+1] (u16) = 0x28;` (D98:224060, 224062). The old area is moved with `memmove(v2 + 10,(v2[1] + ...` of `v6[+0x1c] (u32)` bytes (D98:224070-224071; v2 + 10 = root + 0x28). The index header size is `(v8 - v2[1]) - v5[+0x1c] (u32)` (D98:224076).
  func@1401c9c70 has the same form: `... + 0x1c) + 0x28` and `(v3 - [... + 0x1c] (u32)) - 0x28` (D98:385061, 385092).
- Bounds the data kept with the root: `if ([this[+0x18] (u64) + 0x1c] (u32) < arg3 + arg4) { v3 = -0x3ffffff3;` (UpdateDataWithRoot D98:117627-117628; D17:65548 is the same).
- Checked when a root is validated: `(arg3[+0x1c] (u32) <= v2 - v1)` (CheckIndexRootRecurse D98:108433; CheckPage D98:108390).
- Enters the minimum root size for flag-0x1000 tables: `v3 = v1[+0x1c] (u32) + 0x57 + (v3 + 0x43 & 0xfffffff8) & 0xfffffff8;` (D98:103990).
- Other readers: InitializeFirstStreamInSet (D98:126009), TriageInsertFromBackup `== 0` (D98:224772; D17:220468), NotifyMergeStart / NotifyMergeCompletionCb (D98:193970, 241870-241872).
- 17134 values: InitializeSchema arg6 (0x40, 0x80, 0x60, 0xc0; InitializeRefsSchemas/17134.c:12-21); MspInitializeSchemas `tmp_54` (0x200, 0x48, 0, 0xc0, 0x80, 0x60); `tmp_34 = 200;` for 0xe060 (D17:123521).

Conclusion:

- **u32[7]** is a u16 index (< 0x15 on 26100/Insider) into the driver's key-rules table. RegisterSchema resolves it once on 26100/Insider (null → 0xC000090C, which InitializePhase2 tolerates). 17134 resolves it at each use from desc+4. Flag 0x1 substitutes other rules, flag 0x4 overrides the value with 0xb, and 0xf is refused with flag 0x2. Other code reads it to identify table kinds (9, 10, 0xf, 3).
- **u32[13]** is read as a u32 byte count. It places the index header at root + 0x28 + u32[13] (writing root+0x00 = u32[13] + 0x28 and root+0x04 = 0x28), bounds the data stored with the root, and is checked against the root's own offsets when a root is validated.

---

## Appendix: D98 (26100.9818) census of `*(X + 0x18) + 0x2c)` reads, by mask

These are pattern hits. `X + 0x18` is the def for CmsBPlusTable/CmsTable methods (D98:31680). A few sites are other objects (e.g. CommitBoundSetUpdate:75138 loads a pointer).

| mask tested | sites | function:line (D98) |
|---|---|---|
| 0x1 | 39 | AddRedoRecord:7907, FormatRedoRecord:8217, InsertRow:8449, ResizeRoot:9144, ResizeRoot:9236, InsertRow:16807, PersistRegion:18651, PersistRegion:18711, PersistRegion:18750, PinRow:36710, MsEnumerateWithPin:38232, Enumerate:39496, WalkContainers<`CmsVolumeContainer::PostRedoProcessing'::__l2::<lambda_1>_>:40060, CreateContainerForCache:41026, CreateOrOpenControlRow:54756, GetObjectRecordOfIdentifier:66873, MsPinRow:67392, InitializeUpcaseTable:70350, OutputRow:99787, CreateNewParent:101539, CreateIndex:102339, CreateIndex:102423, func@14007609e:102664, CreateNewRoot:102906, TablePathArray:105360, SetRootSizeBytes:107909, GetLogicalKeyAndSchemaInParent:109876, CanonicalKeyLength:111863, CalculateRedoBufferSize:112210, <lambda_invoker_cdecl>:112587, UpdateRow:114164, FindIndexHeaderInPage:126276, MsGetCmsKeyFromEmbedded:130074, OpenExisting:145525, MsInsertRow:150825, DeleteRow:156429, MsUpdateMetaRow:198487, OutputLogicalKey:198754, func@1401c4dd5:369499 |
| 0x2 | 23 | UpdateInIndex:7311, UpdateInIndex:7316, UpdateInIndexHelper<class_CmsBPlusTable>:8653, UpdateInIndexHelper<class_CmsBPlusTable>:8657, ResizeRoot:9310, ResizeRoot:9314, AddToIndex:9931, AddToIndex:10099, AddToIndex:10173, AddToIndex:10291, AddToIndex:10510, InsertSimple:10735, ReplaceRangeRow:11335, DeleteIndexEntry:20464, FindFirstIndexEntry:37541, FindNextIndexEntry:39172, MergeRowsInBucketNoAbort:88287, MergeTwoRuns:89260, ShouldUseAvl:104586, PrepareUndoForUpdatePinnedRow:116709, InsertWithBucketSplit:142420, AbortUndoRecords:143570, func@1401c9371:383438 |
| 0x4 | 22 | AddToIndex:9932, AddToIndex:10213, AddToIndex:10303, InsertSimple:10661, InsertSimple:10748, ReplaceRangeRow:11028, ReplaceRangeRow:11141, ReplaceRangeRow:11252, ReplaceRangeRow:11348, AddUndoForSliceFastPath:12218, AddUndoForSliceFastPath:12248, AddUndoForSliceFastPath:12278, MergeRowsInBucketNoAbort:88137, MergeRowsInBucketNoAbort:88212, MergeRowsInBucketNoAbort:88300, MergeTwoRuns:89119, MergeTwoRuns:89185, MergeTwoRuns:89276, InsertWithBucketSplit:142212, InsertWithBucketSplit:142240, func@1401c9371:383287, func@1401c9371:383454 |
| 0x80 (as `x < 0`) | 16 | SetParentObjectId:7169, UpdateInIndex:7299, LogRedoForInsertRow:7668, LogRedoForSetRangeValid:7753, AddRedoRecord:7791, UpdateInIndexHelper<class_CmsBPlusTable>:8551, UpdateInIndexHelper<class_CmsBPlusTable>:8645, ResizeRoot:9298, ResizeRoot:9475, AddToIndex:10602, DeleteFromIndex:20305, PersistFastRunUpdate:52699, SetObjectRecordPayload:103873, AbortUndoRecords:144013, Release:255435, func@1401c3bc2:366964 |
| 0x200 | 2 | ProduceBTableObject:31647, ProduceAutoTriageBTableObject:96940 |
| 0x800 | 3 | OptimizeTree:25148, OptimizeTablePagesParallel:128549, OptimizeTablePagesParallel:128595 |
| 0x1000 | 13 | UpdateInIndexHelper<class_CmsBPlusTable>:8566, ResizeRoot:9490, AddToIndex:10019, DeleteFromIndex:20320, TryToCollapseFromPage:82410, TryToCollapseFromPage:82421, ResizeRootToMinimum:85161, CreateIndex:102290, CreateIndex:102462, ResizeRoot:124063, PushIndexRoot:222883, Reparent:260219, func@1401c9c70:385100 |
| other form (shift / whole word / byte mask) | 11 | AddToIndex:9979, ReplaceRangeRow:11033, CmsBPlusTable:31715, EnterTree:38036, Initialize:57377, LoadFromTable:71298, CommitBoundSetUpdate:75138, AttemptSiblingMerge:83217, AttemptSiblingMerge:83254, InitializeForCreateIndex:141964, InsertWithBucketSplit:142419 |

End (UTC): Sun Nov 29 06:28:00 UTC 2026
