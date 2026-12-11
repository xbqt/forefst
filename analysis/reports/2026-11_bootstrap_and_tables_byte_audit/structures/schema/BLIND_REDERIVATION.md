Start (UTC): Sun Nov 29 06:37:40 UTC 2026

# Blind re-derivation: value bytes 0x38..0x3B (R1) and 0x18..0x1B (R2), rows of the root-3 tree

Inputs used: `BLIND_BYTES_FULL.txt`; `driver_export/schema/<Function>/<build>.c` (12 builds where present);
the whole decompilations `win10_e38fe4ac/refs_win10.decomp.c` (17134), `win11_26100_9818_7113ffc2/refs.decomp.c`
(26100.9818), `insider_67a922ae/winsider-refs.decomp.c` (29574). Nothing else was opened. No disk image was read.
Export paths below are relative to `analysis/reports/v1.14.2/driver_export/schema/`; decomp paths are relative to
`analysis/static/decompiled/`.

Method note: structure offsets inside stack buffers are taken from Ghidra's frame-offset names (`local_XX` = frame
offset -0xXX). That reading is checked against the code twice: 17134 `InitializeSchema` computes the descriptor
offset as `tmp_64 = &tmp_50 - &tmp_68;` (= 0x18, refs_win10.decomp.c:125783), and 26100 `CommitSchema`
passes a 0x50-byte value starting at `tmp_98` that ends exactly at the cookie `tmp_48`.

## 0. Locating the value, and what the value is

**Row header** (each row's own bytes). Read as: +0x00 u32 row size, +0x04 u16 key offset, +0x06 u16 key length,
+0x08 u16 flags, +0x0A u16 value offset, +0x0C u32 value length. The driver reads an index entry this way in
26100.9818 `CmsBPlusTable::CheckEmbeddedRoot` (refs.decomp.c:152328-152347): `arg1[+8] (u16)` (flags),
`arg1[+6] (u16) + arg1[+4] (u16) <= v2` with `v2 = arg1[+10] (u16)`
(key end <= value offset), `v3 = arg1[+0xc] (u32)` (value length), value at `arg1 + v2`.

All 9 rows: row size 0x68, key at 0x10 length 4, flags 0, **value at row offset 0x18, length 0x50**. So
R1 = row bytes 0x50..0x53, R2 = row bytes 0x30..0x33.

**The key and value are written by `CmsSchemaTable::Helpers::CommitSchema`** (26100.x and Insider; 17134
`CmsSchemaTable::CommitSchema`), the only function found that inserts a row into this table (it also logs redo
opcode 0x11 with the same key and value):
- 26100.9818 `CommitSchema/26100.9818.c:67-76`: key `tmp_b8 = 4;` `tmp_b0 = tmp_res10;` (4-byte schema id);
  value `tmp_a0 = &tmp_98;` `tmp_a8[0] = 0x50;`. Same in 26100.8115-.9711 and 29574; 29659/29683 build the same
  0x50-byte value at `&tmp_80` (`CommitSchema/29659.c:48-78`).
- 17134 `CommitSchema/17134.c:46-49`: key = the cache entry's schema id, value = the cached schema copy, its length
  `*tmp_20[+8]` (the copy's own +0x00).

**The value is an `_SmsSchema`**: +0x00 u32 total size (0x50), +0x04 u32 offset of a descriptor (0x18), descriptor
at value+0x18. The read-back path proves the value is handed to the registrar as an `_SmsSchema` with its length:
26100.9818 `CmsSchemaTable::InitializePhase2` enumerates the table and calls
`RegisterSchema(this,v1,tmp_120,&tmp_118,0x0,tmp_128);`
(refs.decomp.c:221132; key = id, `tmp_120` = value, `tmp_128` = value length); 17134 `InitializePhase2` likewise
(refs_win10.decomp.c:17685-17688). The redo replay path `RedoAddSchema` does the same with the redo record's data
(`RedoAddSchema/26100.9818.c:24-35`). RegisterSchema locates the descriptor as
`v7 = arg2 + arg2[+4] (u32);` (`RegisterSchema/26100.9818.c:53`, refs.decomp.c:154946).

So **R2 = descriptor +0x00** and **R1 = descriptor +0x20**.

On 26100.x / Insider the descriptor is not written to disk directly: RegisterSchema copies it into an in-memory
`SmsInternalPropertyDef` (descriptor +0x00..+0x37 at PropertyDef +0x00..+0x37, with +0x0C/+0x10 replaced by the id,
+0x24/+0x28 resolved, +0x04/+0x2C/+0x14 adjusted when flags bit 2 is set), and CommitSchema writes that PropertyDef
back at value+0x18 (`tmp_80 = [arg3] (u64);` ... `tmp_50 = arg3[+0x30] (u64);`,
`CommitSchema/26100.9818.c:65-77`). The same PropertyDef is what `GetPropertyDef` returns (`v2 + 0x20` of a hash
node, refs.decomp.c:101873) after the emplace copies it (refs.decomp.c:56929-56948).

Cross-check of the whole descriptor against the bytes (all 9 rows): descriptor +0x0C = +0x10 = the row key
(0xe040, 0xe0d0, 0x170, 0x1c0, 0x140, 0xe060, 0x1a0, 0xe060, 0xe090), as RegisterSchema writes them; +0x24 = 0x4000 on
the two 4 KiB volumes and 0x10000 on the 64 KiB volume; +0x28 = +0x24 >> 2 (0x1000 / 0x4000), the `== 8` substitution
of `RegisterSchema/26100.9818.c:102-104`; +0x30 = 1, +0x34 = 0x4b. The frame is right.

---

## R1: value bytes 0x38..0x3B = schema descriptor +0x20

### (a) Width and type
A 4-byte integer. Every reader reads it as `*` and adds it to other byte counts; the 26100.9711/.9818
registrar reads it as `*`, the 26100.8115-.9549 and Insider registrars as `*`. It is written to
disk as the low half of a u64 copy whose high half is descriptor +0x24 (the page size). No build checks its
alignment or range (RegisterSchema checks only +0x18 and +0x1C for multiples of 8:
`RegisterSchema/26100.9818.c:55`; 17134 checks only +0x18: `RegisterSchema/17134.c:26-28`).

### (b) Writers and readers

Writers (into a descriptor or onto disk):
| Build | Function | Location | Line |
|---|---|---|---|
| 17134 | `InitializeSchema` (builds user-table schemas for `InitializeRefsSchemas`) | refs_win10.decomp.c:125790 | `tmp_30 = arg7;` (arg7 unrounded; +0x18/+0x1C are rounded up to 8 at 125787-125788) |
| 17134 | `InitializeRefsSchemas` (callers) | `InitializeRefsSchemas/17134.c:12-21` | arg7 = 0 for ids 0x130, 0x110, 0x180, 0x120, 0x1a0, 0x140, 0x160, 0x170, 0x190; **0x200 for 0x150** (`InitializeSchema(arg1,0x150,1,0,v1,0xc0,0x200,v2,0);`, line 18) |
| 17134 | `MspInitializeSchemas` (system schemas) | `MspInitializeSchemas/17134.c` (tmp_50 = descriptor +0x20) | 0 for every id (lines 43, 56, 70, 84, 98, 108, 126, 139, 153, 167, 194, 210, 224, 240, 255) except **0xe090: `tmp_50 = 0x100;`** (line 177, refs_win10.decomp.c:17055) |
| 17134 | `RegisterSchemaTableSchema` (0xe060) | refs_win10.decomp.c:123521 | `tmp_34 = 200;` (u64 over +0x1C..+0x23, so +0x20 = 0) |
| 17134 | `RegisterSchema` -> `CommitSchema` | `RegisterSchema/17134.c:61`; `CommitSchema/17134.c:48-49` | `memcpy(_Dst,arg2,[arg2] (u32);` then the cached copy is the row value (written as given) |
| 26100.9711/.9818 | `RegisterSchema` | `RegisterSchema/26100.9818.c:88` (refs.decomp.c:154981) | `tmp_68 = v7[+0x20] (u32);` (PropertyDef +0x20) |
| 26100.8115-.9549 | `RegisterSchema` | `RegisterSchema/26100.8115.c:120,122` | `tmp_78 = v12[+0x20] (u32);` / `tmp_a8 = v12[+0x20] (u64);` |
| 29574 / 29659 / 29683 | `RegisterSchema` | `RegisterSchema/29574.c:158`, `29659.c:109`, `29683.c:113` | `tmp_c8 = [arg2 + v10 + 0x20] (u32);` |
| 26100.8115-.9818, 29574 | `CommitSchema` (to disk) | `CommitSchema/26100.9818.c:73` (refs.decomp.c:221035); 29574 winsider-refs.decomp.c:211674 | `tmp_60 = arg3[+0x20] (u64);` -> value+0x38 |
| 29659 / 29683 | `CommitSchema` | `CommitSchema/29659.c:70` | `tmp_48 = arg3[+0x20] (u64);` -> value+0x38 |
| 26100.9818 | `InitializePostRedo` | refs.decomp.c:221204-221205 | re-commits a cached PropertyDef whose row is missing: `Helpers::CommitSchema(this,v4[+0x18] (u32),(v4 + 0x20),arg1);` |
| 26100.9818 / 29574 | `MspInitializeSchemas`, `InitializeRefsSchemas` | `MspInitializeSchemas/26100.9818.c:42` (`tmp_30 = v3[4];`), `InitializeRefsSchemas/26100.9818.c:50` (`tmp_30 = v2[+4] (u32);`) | copied from static tables `global@1401d6270` / `RefsSchemaSet`; **the table contents are data, not in the decompilation, so the 26100/Insider code-defined values of +0x20 are not visible** |

Readers that act on the value:
| Build | Function | Location | Line | What the code does with it |
|---|---|---|---|---|
| 17134 | `CmsEmbeddedComposite::CmsEmbeddedComposite(CmsVolume*, _SmsPropertyDef*, ...)` | refs_win10.decomp.c:3443 | `this[+0x38] (u32) = arg2[+0x20] (u32) + arg2[+0x18] (u32);` | stores +0x18 + +0x20 in the embedded composite |
| 17134 | `CmsEmbeddedComposite::EndOfRootBucket` | refs_win10.decomp.c:3463 | `return arg2 + this[+0x38] (u32);` | end of the root bucket = `_SmsIndexRoot` + (+0x18 + +0x20) |
| 17134 | `CmsEmbeddedComposite::InsertRowInParent` | refs_win10.decomp.c:3978, 3991 | `v1 = this[+0x38] (u32);` ... `if (tmp_20 < v1) { return -0x3ffffff3; }` | the embedded table's row in its parent is inserted with value length +0x18 + +0x20 when no data is given; given data shorter than that is refused (0xC000000D) |
| 17134 | `MsCreateDegenerateStream` | refs_win10.decomp.c:179-180 | `[v3 + v5 + 0x20] (u32) + [v3 + v5 + 0x1c] (u32) + [v3 + v5 + 0x18] (u32)` | size argument of `CmsPoolComposite`, stored at pool+0x240 (refs_win10.decomp.c:368); no reader of pool+0x240 was found |
| 26100.9818 | `CmsBPlusTable::UpdateEmbeddedTableSchema` | refs.decomp.c:224050-224051 | `if ((v5[+0x2c] (u32) & 0x1000) == 0) { v8 = v5[+0x20] (u32) + v5[+0x18] (u32); }` | with the NEW schema's flags bit 0x1000 clear, the rebuilt embedded-root row gets value length +0x18 + +0x20 (`CmsRowWithBuffer::CopyKey(obj,arg3,v8)` sets the row's value length, refs.decomp.c:85873); its index header is sized `(v8 - 0x28) - +0x1C` (224076). With bit 0x1000 set it keeps the old root's size instead |
| 29574 | `CmsBPlusTable::UpdateEmbeddedTableSchema` | winsider-refs.decomp.c:291605-291606 | `v9 = v5[+0x20] (u32) + v5[+0x18] (u32);` | same as 26100.9818 |

Places that do NOT use it (26100.9818): `CmsEmbeddedComposite::CreateNewRoot` sizes a new embedded root from +0x18
alone (`v9 = (arg2[+0x18] (u64) + 0x18);` / `this[+0x18] (u32) = *v9;`,
refs.decomp.c:102899, 102905; that +0x18 is the end used by `EndOfRootBucket`, 259972), and
`CmsBPlusTable::CheckEmbeddedRoot` accepts an embedded root when `v9[+0x18] (u32) <= v3` (value length)
(152356). Neither reads +0x20. Searched instrument: a per-function scan of all three decomps for `+ 0x20` reads
through variables typed or assigned as `SmsInternalPropertyDef*` / `_SmsPropertyDef*` / `GetPropertyDef(...)` and
through `table[+0x18] (u64)` (the table's PropertyDef slot, `ProduceEmbeddedBTable`, refs.decomp.c:68623),
plus a regex for any `(X + 0x18) + (X + 0x20)` sum; the same scan does emit hits for +0x18, +0x1C, +0x24, +0x2C
(31 hits in 26100.9818), so the reader list above is complete within that instrument's reach (aliased temporaries
it cannot follow are not excluded).

### (c) The 9 rows
| Row | Vol (cluster) | Schema id | R1 bytes | R1 | descr +0x18 | descr +0x1C | flags +0x2C (bit 0x1000?) | +0x18 + R1 |
|---|---|---|---|---|---|---|---|---|
| 1 | 1 (4 KiB) | 0xe040 | 00 00 00 00 | 0 | 0 | 0x200 | 0x0 (no) | 0 |
| 2 | 1 (4 KiB) | 0xe0d0 | 00 00 00 00 | 0 | 0 | 0xc0 | 0x0 (no) | 0 |
| 3 | 1 (4 KiB) | 0x170 | 00 00 00 00 | 0 | 0x190 | 0x80 | 0x9 (no) | 0x190 |
| 4 | 2 (4 KiB) | 0x1c0 | 00 00 00 00 | 0 | 0x320 | 0x80 | 0x1 (no) | 0x320 |
| 5 | 2 (4 KiB) | 0x140 | 00 00 00 00 | 0 | 0 | 0xc0 | 0x81 (no) | 0 |
| 6 | 2 (4 KiB) | 0xe060 | 00 00 00 00 | 0 | 0 | 0xc8 | 0x0 (no) | 0 |
| 7 | 3 (64 KiB) | 0x1a0 | 00 00 00 00 | 0 | 0x178 | 0x60 | 0xe (no) | 0x178 |
| 8 | 3 (64 KiB) | 0xe060 | 00 00 00 00 | 0 | 0 | 0xc8 | 0x0 (no) | 0 |
| 9 | 3 (64 KiB) | 0xe090 | 00 00 00 00 | 0 | 0 | 0x48 | 0x0 (no) | 0 |

Consistency, row by row:
- R1 = 0 in 9 of 9 rows. As a byte count added to +0x18 it adds nothing on any of them, so every cited formula
  (17134 root bucket, 26100.9818/29574 rebuilt root length) gives +0x18 alone, which is also what 26100.9818
  `CreateNewRoot` uses. The three rows with a non-zero +0x18 (3, 4, 7) are the ones the formula could matter for.
- Against the 17134 code-defined values for the same ids: rows 3 (0x170), 5 (0x140), 7 (0x1a0) match
  `InitializeRefsSchemas` exactly in +0x18, +0x1C and R1 = 0 (row 7's key-rules 0xb and flags 0xe are what
  RegisterSchema makes of 17134's 3 / 0xc when flags bit 2 is set, `RegisterSchema/17134.c:82-85`); rows 1 (0xe040)
  and 2 (0xe0d0) match `MspInitializeSchemas` with R1 = 0; rows 6/8 (0xe060) match `RegisterSchemaTableSchema` in
  +0x1C (200) and R1 = 0 but not in +0x18 (17134 computes 0xd98 for 4 KiB clusters; the rows hold 0).
- Row 9 (0xe090) does NOT match 17134's definition: 17134 sets +0x18 = 0x100 and R1 = 0x100 (an embedded-root
  bucket of 0x200 by the 17134 formula); the row holds 0 and 0. Its writer used another definition; which build
  wrote it cannot be told from these inputs (the 26100/Insider definitions live in data tables not in the
  decompilation). Row 4 (0x1c0) has no 17134 definition.
- No row has flags bit 0x1000, so 26100.9818/29574 `UpdateEmbeddedTableSchema` would take the +0x18 + R1 branch for
  any of these schemas.

### (d) What is and is not settled
Settled by the cited lines: a 4-byte integer at descriptor +0x20, carried unchanged from a schema definition to
value+0x38 and back by every build read; its only readers add it to descriptor +0x18 (17134 also, once, to +0x1C)
to obtain a byte size of an embedded (or pool) table's root area: on 17134 the end of an embedded root bucket and the
default/minimum value length of the embedded table's row in its parent; on 26100.9818 and 29574 only the value length
of an embedded root rebuilt by `UpdateEmbeddedTableSchema` for a schema without flags bit 0x1000. The code-defined
values seen (17134) are 0 except 0x100 (0xe090) and 0x200 (0x150); the rows hold 0.

Not settled: a meaning narrower than "extra bytes added to +0x18 when sizing an embedded root" (for example
reserved growth space); what non-zero values 26100/Insider definitions use (static data not visible); whether the
26100.9818 split (CreateNewRoot and CheckEmbeddedRoot ignore it, UpdateEmbeddedTableSchema uses it) is deliberate;
builds 26100.8115-.9711 and 29659/29683 for the readers (only their RegisterSchema/CommitSchema were read, which copy
it unchanged); the consumer of 17134's pool+0x240.

Conclusion: R1 (value+0x38, 4 bytes) is the schema descriptor's field +0x20, a 4-byte byte count that the driver
copies unchanged between schema definitions and this row, and that it reads only as an addend to descriptor +0x18
when sizing an embedded table's root (17134: root bucket = +0x18 + +0x20; 26100.9818 / Insider 29574: length of a
root rebuilt by `UpdateEmbeddedTableSchema` when flags bit 0x1000 is clear). It is 0 in all 9 rows, so on these
schemas the root size is +0x18 alone under every formula read. Its purpose beyond that sum, and the 26100-era
code-defined values, are not settled.

---

## R2: value bytes 0x18..0x1B = schema descriptor +0x00

### (a) Width and type
A 4-byte integer: compared as `[v7] (u32) == 0x38` (26100.9711/.9818), copied as `*` (Insider
`RegisterSchema/29574.c:150`), written as `` by 17134 (`tmp_50 = 0x38;`, `tmp_70 = 0x38;`); 26100.8115-.9549
and CommitSchema move it inside a u64 with the descriptor's +0x04 field.

### (b) Writers and readers

Writers:
| Build | Function | Location | Line |
|---|---|---|---|
| 17134 | `InitializeSchema` (user-table schemas) | refs_win10.decomp.c:125784 | `tmp_50 = 0x38;` (descriptor +0x00; `tmp_68 = 0x50;` total, `tmp_64 = 0x18` offset) |
| 17134 | `MspInitializeSchemas` (all 16 system schemas, one buffer) | `MspInitializeSchemas/17134.c:35` (refs_win10.decomp.c:16913) | `tmp_70 = 0x38;` (never changed afterwards) |
| 17134 | `RegisterSchemaTableSchema` (0xe060) | refs_win10.decomp.c:123517 | `tmp_50 = 0x38;` |
| 17134 | `RegisterSchema` / `CommitSchema` | `RegisterSchema/17134.c:61`; `CommitSchema/17134.c:48-49` | memcpy of the whole schema, row value = that copy (+0x00 rounded to 8, `RegisterSchema/17134.c:65`; descriptor +0x00 untouched) |
| 26100.8115-.9818, 29574 | `CommitSchema` | `CommitSchema/26100.9818.c:48,65` (refs.decomp.c:221010, 221027); 29574 winsider-refs.decomp.c:211652, 211670 | `tmp_80 = 0x38;` then overwritten by `tmp_80 = [arg3] (u64);` (PropertyDef +0x00) -> value+0x18 |
| 29659 / 29683 | `CommitSchema` | `CommitSchema/29659.c:50,66` | `tmp_68 = 0x38;` then `tmp_68 = [arg3] (u64);` -> value+0x18 |
| 26100.9711/.9818 | `RegisterSchema` | `RegisterSchema/26100.9818.c:91,111` (refs.decomp.c:154984, 155004) | `v8 = [v7] (u64);` ... `tmp_88 = v8;` (descriptor +0x00 -> PropertyDef +0x00) |
| 26100.8115-.9549 | `RegisterSchema` | `RegisterSchema/26100.8115.c:126,151` | `v13 = [v12] (u64);` ... `tmp_98 = v13;` |
| 29574 / 29659 / 29683 | `RegisterSchema` | `RegisterSchema/29574.c:150`, `29659.c:101`, `29683.c:105` | `tmp_e8 = [arg2 + v10] (u32);` |
| 26100.9818 / 29574 | `MspInitializeSchemas`, `InitializeRefsSchemas` | `MspInitializeSchemas/26100.9818.c:38`, `InitializeRefsSchemas/26100.9818.c:38`, `MspInitializeSchemas/29574.c:48` | `tmp_50 = *v3;` / `tmp_50 = *v2;` from static tables (contents not visible) |
| 26100.9818 | `InitializePostRedo` | refs.decomp.c:221204-221205 | re-commits the cached PropertyDef (as for R1) |

Readers that act on the value:
| Build | Function | Location | Line | What the code does |
|---|---|---|---|---|
| 26100.9711, 26100.9818 | `CmsSchemaTable::RegisterSchema` | `RegisterSchema/26100.9818.c:63-66` (refs.decomp.c:154958); `RegisterSchema/26100.9711.c:65` | `if ((v2 == 0) \|\| ((([v7] (u32) == 0x38 && (v7[+0x30] (u32) == 1)) && (0xfffffffd < v7[+0x14] (u32) - 1U))))` | when `Feature_4124472633` is enabled, a descriptor whose +0x00 is not 0x38 is refused with -0x3fffffce (0xC0000032), `RegisterSchema/26100.9818.c:136,148` (refs.decomp.c:155041) |
| 26100.9711, 26100.9818 | same, entry check | `RegisterSchema/26100.9818.c:142-145` (refs.decomp.c:155038) | `if ((((0x4f < v1) && (v1 <= arg5)) && (0x17 < arg2[+4] (u32))) && (arg2[+4] (u32) <= v1 - 0x38))` | with the feature on, the descriptor offset must leave 0x38 bytes before the schema's total size `v1 = [arg2] (u32)` - the same constant 0x38 as the field check, used here as the descriptor's extent |

Builds where it is NOT checked: 17134 `RegisterSchema` (`RegisterSchema/17134.c:26-35`: only +0x18 alignment and
+0x24), 26100.8115/.8521/.8972/.9444/.9549 (`RegisterSchema/26100.8115.c:77-127`), 29574/29659/29683 (no comparison
of descriptor +0x00 in their RegisterSchema). 26100.9974 RegisterSchema was not located (IDENTITY.tsv). No other
reader of descriptor/PropertyDef +0x00 was found (same scan as R1, pattern `[var] (u32)` without offset and
`[table] (u32)[+0x18] (u64)`; its only hits were the copies above and two variable-reuse false positives,
refs.decomp.c:233410 and winsider-refs.decomp.c:122211, which are data pointers, not property defs). The 0x50
schema size is read from value+0x00 (`[arg2] (u32)`), never derived from this field.

### (c) The 9 rows
| Row | Schema id | R2 bytes | R2 | value+0x00 | value+0x04 | +0x04 + R2 | 26100.9818 feature-on checks |
|---|---|---|---|---|---|---|---|
| 1 | 0xe040 | 38 00 00 00 | 0x38 | 0x50 | 0x18 | 0x50 | pass |
| 2 | 0xe0d0 | 38 00 00 00 | 0x38 | 0x50 | 0x18 | 0x50 | pass |
| 3 | 0x170 | 38 00 00 00 | 0x38 | 0x50 | 0x18 | 0x50 | pass |
| 4 | 0x1c0 | 38 00 00 00 | 0x38 | 0x50 | 0x18 | 0x50 | pass |
| 5 | 0x140 | 38 00 00 00 | 0x38 | 0x50 | 0x18 | 0x50 | pass |
| 6 | 0xe060 | 38 00 00 00 | 0x38 | 0x50 | 0x18 | 0x50 | pass |
| 7 | 0x1a0 | 38 00 00 00 | 0x38 | 0x50 | 0x18 | 0x50 | pass |
| 8 | 0xe060 | 38 00 00 00 | 0x38 | 0x50 | 0x18 | 0x50 | pass |
| 9 | 0xe090 | 38 00 00 00 | 0x38 | 0x50 | 0x18 | 0x50 | pass |

"pass" = with the row's value length 0x50 as arg5: 0x4f < 0x50 <= 0x50; 0x18 > 0x17; 0x18 <= 0x50 - 0x38 (exactly at
the bound); descriptor +0x00 == 0x38; +0x30 == 1; +0x14 == 0; +0x18 and +0x1C multiples of 8 (0, 0x190, 0x320, 0x178 /
0x200, 0xc0, 0x80, 0xc8, 0x60, 0x48); +0x24 = page size. So every row would be accepted by the strictest reader read.

Consistent with the reading: 9 of 9 rows hold 0x38, the only value any writer sets (17134 constants) and the only
value the 26100.9711/.9818 reader accepts; in every row value+0x04 + R2 = value+0x00 (0x18 + 0x38 = 0x50), i.e. the
descriptor runs exactly to the end of the value.

### (d) What is and is not settled
Settled by the cited lines: a 4-byte integer at descriptor +0x00, set to 0x38 by every 17134 schema builder and
pre-set to 0x38 (then overwritten by the registered value) by every 26100/Insider CommitSchema; carried unchanged
from descriptor to the row. Its one reader that acts on it, 26100.9711/.9818 RegisterSchema with Feature_4124472633
enabled, refuses any value other than 0x38 (0xC0000032), the same 0x38 that function uses as the descriptor's extent
in its bounds check. No build reads it to size, locate or version anything.

Not settled: whether it is a self-size or a fixed tag that equals 0x38 (the code only ever compares it with, or sets
it to, 0x38; the "descriptor length" reading rests on the bounds-check constant and on 0x18 + 0x38 = 0x50, not on a
read that uses it as a length); whether any build accepts or produces another value (none seen; the feature's
runtime state is not visible); the 26100/Insider static definitions (data tables not in the decompilation).

Conclusion: R2 (value+0x18, 4 bytes) is the schema descriptor's field +0x00, a 4-byte integer that every builder
writes as 0x38 and every build carries unchanged to this row; only 26100.9711 and .9818 read it, and only when
Feature_4124472633 is on, refusing a schema whose value is not 0x38 - the same constant those builds use as the
descriptor's length in their bounds check. All 9 rows hold 0x38 and satisfy 0x18 + 0x38 = 0x50 = the value's total
size, consistent with a descriptor self-size, but no code uses it as a size, so "size" versus "fixed tag" is not
settled.

End (UTC): Sun Nov 29 06:50:44 UTC 2026
