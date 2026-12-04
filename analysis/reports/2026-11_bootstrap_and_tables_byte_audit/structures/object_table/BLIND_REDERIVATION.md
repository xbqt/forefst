Start (UTC): Sun Nov 29 05:42:45 UTC 2026

# Blind re-derivation: object-record value bytes 0x04..0x07 (R1) and 0x0C..0x0F (R2)

Inputs read: `audit_object_table_blind/BLIND_BYTES_FULL.txt`; `driver_export/object_table/<Function>/<build>.c`
(19 functions, 12 builds where located); whole decompilations `win10_e38fe4ac` (17134), `win11_26100_9818_7113ffc2`
(26100.9818), `insider_67a922ae` (29574). Nothing else was opened. Line numbers are `export file:line` and, where
given, `whole-decompilation line`.

## 0. Locating the value in each row (row header, as the driver parses it)

The driver parses a leaf row header like this (26100.9818 `GetObjectRecordOfIdentifier`, export lines 81-87 =
whole file 66855-66861; the same in 29574 export lines 53-56):

    uStack_84 = *(ushort *)(local_38 + 8);                          // +0x08 u16 flags
    if ((uStack_84 & 0x40) == 0) {
      local_78 = *(uint *)(local_38 + 0xc);                         // +0x0C u32 value length
      puStack_80 = (uint *)((ulonglong)*(ushort *)(local_38 + 4) + local_38);   // key = row + u16(+0x04)
      local_88 = (uint)*(ushort *)(local_38 + 6);                   // +0x06 u16 key length
      lStack_70 = (ulonglong)*(ushort *)(local_38 + 10) + local_38; // value = row + u16(+0x0A)

All 8 rows have flags 0 (bit 0x40 clear), key at 0x10 (16 bytes), value at 0x20, and value offset + value length
= the stated row size (8/8). The key is 16 bytes (two u64; the second is the object id).

| row | vol | cluster | key (2nd u64) | value len | v+0x00..07 | **R1 v+0x04 u32** | v+0x08 | **R2 v+0x0C u32** | v+0x10 | v+0x14 | ref checksum len (ref+0x24) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 4096 | 0x705 | 0xF8 | 02 00 00 00 00 00 00 00 | **0x00000000** | 0x18 | **0x00000030** | 0xC8 | 8 | 8 |
| 2 | 1 | 4096 | 0x8   | 0xF0 | 02 00 00 00 00 00 00 00 | **0x00000000** | 0x18 | **0x00000030** | 0xC8 | 0 | 8 |
| 3 | 2 | 4096 | 0x862 | 0x58 | 02 00 00 00 00 00 00 00 | **0x00000000** | 0x18 | **0x00000030** | 0x50 | 8 | 8 |
| 4 | 2 | 4096 | 0x838 | 0x58 | 02 00 00 00 00 00 00 00 | **0x00000000** | 0x18 | **0x00000030** | 0x50 | 8 | 8 |
| 5 | 3 | 4096 | 0x541 | 0x68 | 02 00 00 00 00 00 00 00 | **0x00000000** | 0x18 | **0x00000030** | 0x68 | 0 | 0x20 |
| 6 | 3 | 4096 | 0x30  | 0x68 | 02 00 00 00 00 00 00 00 | **0x00000000** | 0x18 | **0x00000030** | 0x68 | 0 | 0x20 |
| 7 | 4 | 65536 | 0x712 | 0x58 | 02 00 00 00 00 00 00 00 | **0x00000000** | 0x18 | **0x00000030** | 0x50 | 8 | 8 |
| 8 | 4 | 65536 | 0x728 | 0x58 | 02 00 00 00 00 00 00 00 | **0x00000000** | 0x18 | **0x00000030** | 0x50 | 8 | 8 |

Which writer layout each row matches (from the writers quoted below, used only to show both writer families are
represented in the sample):
- Rows 1, 2 match the 17134 `FormatObjectRecord` layout: v+0x10 = 200 (0xC8) and value length
  `((payload+7)&~7) + 0xF0` (17134 `ConstructObjectRecord`, whole file 2062) = 0xF8 for payload 8, 0xF0 for payload 0.
  (Row 1 also carries 0x28 bytes after its payload that no quoted store writes.)
- Rows 3-8 match the 26100.x / Insider layout: v+0x10 = checksum length + 0x48 and value length = checksum length +
  0x48 + round8(payload) -> 0x50 / 0x58 for checksum length 8 (rows 3, 4, 7, 8), 0x68 / 0x68 for checksum length
  0x20 (rows 5, 6).
Which driver build last wrote any row is not determinable from these bytes.

What every located writer stores in value bytes 0x00..0x17 (the context both ranges sit in), e.g. 26100.9818
`ConstructObjectRecord` whole file 133929-133937 (export 46-54); `puVar3` = the value pointer (`_CmsRow + 0x18`):

    *puVar3 = 0;                                   // value 0x00..0x07 = 0   (8-byte store)
    puVar3[1] = 0;                                 // value 0x08..0x0F = 0   (8-byte store)
    puVar3[2] = 0;                                 // value 0x10..0x17 = 0   (8-byte store)
    *(undefined1 *)puVar3 = 2;                     // value 0x00 = 2         (1-byte store)
    *(undefined4 *)(puVar3 + 1) = 0x18;            // value 0x08 = 0x18      (4-byte store)
    *(undefined4 *)((longlong)puVar3 + 0xc) = 0x30;// value 0x0C = 0x30      (4-byte store)
    *(uint *)(puVar3 + 2) = uVar1 + 0x48;          // value 0x10 = checksum length + 0x48
    *(uint *)((longlong)puVar3 + 0x14) = local_28; // value 0x14 = payload length
    *(undefined8 *)(lVar2 + 0x18) = param_6;       // value 0x18 = u64 (the LSN argument)
    memmove((void *)(lVar2 + 0x20),param_4,(ulonglong)uVar1 + 0x28);   // page reference, checksum length + 0x28 bytes

What the readers use (no reader touches 0x04..0x07 or 0x0C..0x0F, section 3):
- v+0x08 (u32) as an offset: u64 at `value + u32(v+0x08)` (returned as the record's LSN) and the page reference at
  `value + u32(v+0x08) + 8`;
- v+0x10 (u32) as the payload offset and v+0x14 (u32) as the payload length.

## 1. R1 = value bytes 0x04..0x07

(a) Width and type as the code reads/writes it. No store addresses value+0x04 on its own. The four bytes are
written only as part of the 8-byte zero store `*puVarN = 0;` that covers value 0x00..0x07; the following 1-byte
store `*(undefined1 *)puVarN = 2;` rewrites byte 0x00 only. So the code writes 0x04..0x07 = 0 and imposes no width
or type on them: they could be the upper half of a u64 at 0x00, a separate u32, or unused bytes after a u8 at 0x00.
No reader exists to decide it.

(b) Writers (every located build; same statements in each):
- 17134 `CmsObjectTable::FormatObjectRecord` (export FormatObjectRecord/17134.c:23 and :28 = whole file 2092, 2097):
  `*puVar1 = 0;` ... `*(undefined1 *)puVar1 = 2;`. Reached from `ConstructObjectRecord` (whole 2064), whose callers
  are `PreCowIdentifier` (2182), `AddIdentifierAtLcn` (2238), `UpdateIdentifierLcn` (2325; called by
  `UpdateObjectTableWorker`, 65060).
- 26100.8115 / .8521 / .8972 / .9444 / .9549 / .9711 / .9818 `CmsObjectTable::ConstructObjectRecord`
  (export :46 `*puVar3 = 0;`, :49 `*(undefined1 *)puVar3 = 2;`; whole 26100.9818 133929, 133932). Callers in
  26100.9818: `AddIdentifierAtLcn` (232475), `CommitBoundSetUpdate` (75174).
- 26100.8115 ... .9818 and .9974 `CmsBPlusTable::UpdateObjectTableWorker` (inline copy of the same layout;
  export :87 / :90, 9974 :81 / :84; whole 26100.9818 52378, 52381): `*puVar6 = 0;` `*(undefined1 *)puVar6 = 2;`.
- 29574 / 29659 / 29683 `ConstructObjectRecord` (export 29574.c:88/:91 = whole 117614/117617; 29659.c:83/:86;
  29683.c:85/:88) and `UpdateObjectTableWorker` (29574.c:129/:132 = whole 119417/119420; 29659.c:153/:156;
  29683.c:155/:158).
- 26100.9974: `ConstructObjectRecord` not located in the export; only `UpdateObjectTableWorker` was.

Readers: none found. The readers of this value read only +0x08, +0x10, +0x14 (and fields inside the page reference):
- 17134 `GetDurableLsnFromRow` (whole 1710-1716): `if (*(uint *)(in_R8 + 0x10) < 0x35) ... = 0; else ... *(uint
  *)(*(longlong *)(in_R8 + 0x18) + 8) + *(longlong *)(in_R8 + 0x18)` - selects on the value LENGTH, reads +0x08.
- 17134 `GetLcnWithChecksumFromRow` (1693-1694): `if (0x34 < *(uint *)(param_1 + 0x10)) return p_Var1 + (ulonglong)
  *(uint *)(p_Var1 + 8) + 8;`.
- 17134 `GetPayloadBufferFromRow` (1734-1746): `puVar2[5]` (+0x14), `puVar2[4]` (+0x10); short-row branch +0xA8/+0xAC.
- 17134 `GetObjectRecordOfIdentifier` (2708-2714), `GetLastFlushedLsnOfIdentifier` (197678), `GetObjectRecordPayload`
  (197735): only through the three helpers above.
- 26100.9818 `GetObjectRecordOfIdentifier` (export 101, 106, 107, 122, 124, 126 = whole 66875, 66880, 66881, 66896,
  66898, 66900): `uVar11 = (ulonglong)*(uint *)(lStack_70 + 8);`, `if (*(uint *)(uVar11 + 0x2c + lStack_70) ==
  uVar13)`, `puVar1 = (undefined8 *)(uVar11 + 8 + lStack_70);`, `... *(undefined8 *)((ulonglong)*(uint *)(lVar8 + 8)
  + lVar8);`, `iVar2 = *(int *)(lVar8 + 0x14);`, `uVar13 = *(uint *)(lVar8 + 0x10);`. Same in every 26100 and
  Insider export of this function (29574.c:64-112; 29659.c reads `pSVar14 + u32(+8) + 0xc` = page-reference +4,
  not value +0x0C).
- 26100.9818 `GetLastFlushedLsnOfIdentifier` (whole 233050): `*(uint *)(local_40 + 8)`.
- 26100.9818 `GetObjectRecordPayload` (whole 233104-233105): `*(uint *)(local_50 + 0x14)`, `*(uint *)(local_50 + 0x10)`.
- 26100.9818 `ConstructObjectRecord`, re-using an existing row (whole 133911-133915): `+ 8`, `+ 0x14`, `+ 0x10` only.
- 29574 `FUN_1401fa1d6` (split-off of `GetObjectRecordOfIdentifier`, whole 489379ff): `+8`, `+0x14`, `+0x10` only.
None of them reads value+0x00 either (no check of the byte 2).

(c) Bytes: R1 = 00 00 00 00 in all 8 rows (rows 1-8; both writer layouts; CRC64 and SHA-256 references; 4 KiB and
64 KiB clusters). Value bytes 0x01..0x03 are also 0 in all 8. Consistent with the zero store, 8/8; no row
contradicts it.

(d) Conclusion: see the line below. Not settled: whether 0x04..0x07 belongs to a wider field starting at 0x00 or is a
separate (reserved) field; what a non-zero value would mean; no driver reader exists in the code read, so nothing
is known about how the driver would treat a non-zero value.

Conclusion: R1 (value 0x04..0x07) is never written on its own and never read: every object-record writer in all
located builds (17134 FormatObjectRecord; 26100.x and Insider ConstructObjectRecord and UpdateObjectTableWorker)
zeroes value 0x00..0x07 with one 8-byte store and then writes only byte 0x00 (= 2), so these four bytes are always
written 0; no reader of them was found in 17134, 26100.9818 or 29574 (nor in the 12-build exports). All 8 rows hold
0, consistent with that. Its width and meaning are not determined by the code (zero-filled / unused as far as the
driver read goes).

## 2. R2 = value bytes 0x0C..0x0F

(a) Width and type as the code writes it: a 4-byte store of the constant 0x30, `*(undefined4 *)((longlong)puVarN +
0xc) = 0x30;` (u32 at value+0x0C), after `puVarN[1] = 0;` has zeroed value 0x08..0x0F. The value never depends on
anything: not on the volume's checksum length (which sizes the page reference and sets v+0x10), not on the payload
length, not on the build. No read was found, so there is no read width.

(b) Writers (every located build):
- 17134 `FormatObjectRecord` export :24 `puVar1[1] = 0;`, :30 `*(undefined4 *)((longlong)puVar1 + 0xc) = 0x30;`
  (whole 2093, 2099). In this build the page reference area is 0xA8 bytes (value 0x20..0xC7, 21 qwords copied at
  whole 2103-2132) and v+0x10 = 200, but v+0x0C is still 0x30.
- 26100.8115 / .8521 / .8972 / .9444 / .9549 / .9711 / .9818 `ConstructObjectRecord` export :47 and :51
  (whole 26100.9818 133930, 133934).
- 26100.8115 ... .9818 `UpdateObjectTableWorker` export :88 and :92 (whole 26100.9818 52379, 52383); 26100.9974
  export :82 and :86.
- 29574 `ConstructObjectRecord` export :89 / :93 (whole 117615, 117619); `UpdateObjectTableWorker` :130 / :134
  (whole 119418, 119422); 29659 `ConstructObjectRecord` :84 / :88, `UpdateObjectTableWorker` :154 / :158; 29683
  `ConstructObjectRecord` :86 / :90, `UpdateObjectTableWorker` :156 / :160.
- A search of the three whole decompilations for `+ 0xc) = 0x30;` returns exactly these sites (17134: 2099;
  26100.9818: 52383, 133934; 29574: 117619, 119422); no combined 8-byte store (0x3000000018) exists.

Readers: none found (same reader set as R1 above; each reads v+0x08, v+0x10, v+0x14 and fields inside the page
reference, never v+0x0C). In particular, where the driver needs the extent of what starts at v+0x08, it does not
use v+0x0C: it takes the page reference at `value + u32(v+0x08) + 8` and sizes it from the reference's own +0x24
(17134 GetObjectRecordOfIdentifier whole 2709: `memcpy(param_3,_Src,(ulonglong)*(uint *)(_Src + 0x24) + 0x28);`;
26100.9818/29574 check `u32(value + u32(v+8) + 0x2c)` against a volume-derived value and copy the checksum by that
length, export 9818:106-120, 29574:73-102). The other `+ 0xc` reads in these functions are on the row HEADER (value
length, section 0), on a `_CmsData` (`SetObjectRecordPayload` param_2) or on a 16-byte identifier
(`SetMinimumNewObjectId` param_1), not on the value.

(c) Bytes, tested row by row:
- Reading "u32 constant 0x30 at value+0x0C": rows 1-8 all 0x00000030 -> 8/8 consistent, across both writer layouts
  (rows 1-2 and 3-8), both checksum sizes (8: rows 1-4, 7, 8; 0x20: rows 5, 6) and both cluster sizes.
- Alternative "length of the block that starts at the +0x08 offset (u64 + page reference as stored)": predicts
  8 + 0x30 = 0x38 on rows 1-4, 7, 8 (stored reference 0x30 bytes) and 8 + 0x48 = 0x50 on rows 5, 6; (or 0xB0 for the
  17134 reserved area on rows 1, 2). Observed 0x30 on all 8 -> refuted 8/8.
- Alternative "size of the stored page reference (checksum length + 0x28)": predicts 0x30 on rows 1-4, 7, 8 and 0x48
  on rows 5, 6. Observed 0x30 on rows 5, 6 -> refuted (holds numerically only where the checksum is 8 bytes).
- Alternative "distance from the +0x08 offset to the payload (v+0x10 - v+0x08)": predicts 0xB0 (rows 1, 2), 0x38
  (rows 3, 4, 7, 8), 0x50 (rows 5, 6). Observed 0x30 -> refuted 8/8.
Arithmetic note only (no code uses it): 0x30 = 8 + 0x28, i.e. the size of the u64 at v+0x18 plus the fixed,
checksum-less part of the reference that the writers copy as `checksum length + 0x28`; equally 0x30 is the size of
a reference with an 8-byte checksum. Neither is supported by a reader.

(d) Conclusion: see the line below. Not settled: what 0x30 denotes. The layout (u32 offset 0x18 at +0x08, u32 0x30 at
+0x0C, then a u32 offset / u32 length pair at +0x10 / +0x14 that the code does read as offset and length) suggests
an offset/length-style descriptor, but no code reads +0x0C, and the "length of the region at +0x08" reading is
refuted by the bytes. How the driver would react to a different value is unknown (no reader in the code read).

Conclusion: R2 (value 0x0C..0x0F) is a u32 that every object-record writer in every located build (17134
FormatObjectRecord; 26100.8115-.9974 and Insider 29574/29659/29683 ConstructObjectRecord and UpdateObjectTableWorker)
sets to the constant 0x30, independent of the checksum size, the payload and the build; no reader was found in
17134, 26100.9818 or 29574 (nor in the 12-build exports). All 8 rows hold 0x30, consistent with that, and the bytes
refute reading it as the size of the LSN + page-reference block, the size of the stored page reference, or the
distance to the payload. It is a writer constant whose meaning the code does not show.

## 3. How the reader search was done, and its limits

1. All 19 exported functions x 12 builds (plain `.c`): `rg` for `+ 4)` / `+ 0xc)` and for the constant stores; each
   hit classified by its base (row header, value, page reference, `_CmsData`, identifier).
2. Whole decompilations 17134, 26100.9818, 29574: listed every `CmsObjectTable::` method and every function with
   ObjectTable/ObjectRecord/Identifier in its name from the `.decomp.index.tsv` sidecars; read in full every one that
   dereferences an object-table row value (listed in section 1 b) and the callers of the record builders
   (`CommitBoundSetUpdate`, `AddIdentifierAtLcn`, `PreCowIdentifier`, `UpdateIdentifierLcn`, `UpdateObjectTable*`).
3. Scripted scan of every function in the three whole decompilations for the idiom `*(uint *)(X + 8) + X` (the
   record's LSN locator): 7 functions (ConstructObjectRecord, GetObjectRecordOfIdentifier,
   GetLastFlushedLsnOfIdentifier in 26100.9818 and 29574, plus 29574 FUN_1401fa1d6); none touches X+4 or X+0xC.
4. `rg` for comparisons of `+ 0xc)` with 0x30, for `+ 8) == / != 0x18`, for reads of `(*(row + 0x18)) + 0xc / + 4`
   (hits only in generic `CreateIndex` / I/O code), and for lines reading both `X + 8` and `X + 0xc` (none
   object-record related).
Limits: decompiled C only, three whole builds plus the 19-function exports; code that copies the whole value as
opaque bytes (row insert/update, redo/undo logging, failover-table updates) carries R1/R2 without interpreting them
and was not treated as a reader; a read through a computed offset or a struct copy into a local outside the
functions read could escape the greps. refsutil.exe and the other builds' whole decompilations were not allowed
inputs and were not searched.

End (UTC): Sun Nov 29 05:51:54 UTC 2026
