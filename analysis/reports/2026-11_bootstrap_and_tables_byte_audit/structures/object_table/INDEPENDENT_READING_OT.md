Start (UTC): Sun Nov 29 05:11:04 UTC 2026

# Object Table rows: an independent second reading of refs.sys

Read-only. I read only driver decompilations and opened no disk image. No sub-agents were used.

## Sources and how citations are written

- `X/<Function>/<build>.c:<line>` is a per-function export under
  `analysis/reports/v1.14.2/driver_export/object_table/`. The line number is the line in that export file.
- `D18:<line>` is the 26100.9818 decompilation, `analysis/static/decompiled/win11_26100_9818_7113ffc2/refs.decomp.c`.
- `D17:<line>` is the 17134 decompilation, `analysis/static/decompiled/win10_e38fe4ac/refs_win10.decomp.c`.
- `D29:<line>` is the 29574 decompilation, `analysis/static/decompiled/insider_67a922ae/winsider-refs.decomp.c`.
- A quoted line is the decompiler text with its leading whitespace removed.
- Ghidra's parameter names in these `__thiscall` functions do not match the order of the signature. Where I map a
  `param_N` to a signature argument, I take the mapping from how the body uses it.

The row structure. `CmsRowWithBuffer::NewLength` stores the key length at row+0x00, the key pointer at +0x08, the
value length at +0x10 and the value pointer at +0x18:
- D18:49478 `*(CmsRowWithBuffer **)(this + 8) = pCVar4;`
- D18:49479 `*(ulong *)this = param_1;`
- D18:49491 `*(ulong *)(this + 0x10) = param_2;`
- D18:49493 `*(longlong *)(this + 0x18) = lVar9;`

It also zeroes the last 8 bytes of the rounded value:
- D18:49495 `*(undefined8 *)((((ulonglong)(param_2 + 7) & 0xfffffff8) - 8) + lVar9) = 0;`

17134 does the same: D17:37621 `*(ulong *)(this + 0x10) = param_2;`, D17:37623, D17:37625.

In what follows, "value +N" means byte N of the row value, which is the buffer that row+0x18 points to.

Volume fields used below (26100.9818):
- `vcb+0xd00` is the CmsObjectTable. D18:214403 `*(CmsCachedRuns **)(this + 0xd00) = this_07;` (Ghidra typed the
  object wrongly. The OT functions dereference it as `CmsObjectTable *`, for example D18:195161.)
- `vcb+0xe08` is a u32. It feeds the row size, and the index-node validator compares it with the u32 at +0x24 of a
  child reference:
  - D18:108872 `(*(uint *)(p_Var41 + uVar30 + 0x24) != *(uint *)(param_4[9] + 0xe08)))`
- `vcb+0xcf4` is the page size. D18:202339 `iVar1 = 0x4000;`, D18:202341 `iVar1 = 0x10000;`, D18:202343
  `*(int *)(this + 0xcf4) = iVar1;`
- `vcb+0xdc8` is the volume's CmsChecksum object.

The writer of `vcb+0xe08` was not located. A text search of D18 finds 7 occurrences of `0xe08`, and all of them
are reads (D18:52366, 52377, 108872, 133920, 133928, 155666). The 29574 counterpart is `vcb+0xe58` (D29:117570) and
has no writer in the text either.

---

## Q1. Every writer of a row's value

### 26100.9818

Only two places build a row value field by field. The constant 0x30 is stored at value +0x0C in exactly two lines:
D18:52383 (`UpdateObjectTableWorker`) and D18:133934 (`ConstructObjectRecord`).

**(a) `CmsObjectTable::ConstructObjectRecord`** (X/ConstructObjectRecord/26100.9818.c). The signature (lines 4-7)
is `(CmsTransactionContext*, CmsRowWithBuffer*, SmsBigIdentifier*, LcnWithChecksum*, _ML_LSN, _CmsData*, void*,
_CmsRow*)`. In the body, `param_2` is the output row, `param_3` the identifier, `param_4` the LcnWithChecksum,
`param_6` the LSN, `param_7` the CmsData and `param_9` an existing row.

- Row size. Lines 35-38 `CmsRowWithBuffer::NewLength (param_2,0x10, *(int *)(*(longlong *)(param_1 + 8) + 0xe08) + 0x48 + (local_28 + 7 & 0xfffffff8),...)`.
  The key is 16 bytes. The value is `[vcb+0xe08] + 0x48 + round8(payload length)`.
- Key, 2 x u64 from the identifier. Line 42 `*puVar3 = *param_3;`, line 43 `puVar3[1] = uVar4;`
  (`uVar4 = param_3[1]`, line 41).
- +0x00..+0x17 are zeroed as three u64 writes. Line 46 `*puVar3 = 0;`, line 47 `puVar3[1] = 0;`, line 48
  `puVar3[2] = 0;`. This is the only write to +0x01..+0x07, which covers the u32 at +0x04.
- +0x00 is a u8 constant 2. Line 49 `*(undefined1 *)puVar3 = 2;`
- +0x08 is a u32 constant 0x18. Line 50 `*(undefined4 *)(puVar3 + 1) = 0x18;`
- +0x0C is a u32 constant 0x30. Line 51 `*(undefined4 *)((longlong)puVar3 + 0xc) = 0x30;`
- +0x10 is a u32 equal to `[vcb+0xe08] + 0x48`. Line 53 `*(uint *)(puVar3 + 2) = uVar1 + 0x48;`
  (`uVar1 = *(uint *)(*(longlong *)(param_1 + 8) + 0xe08);`, line 45)
- +0x14 is a u32 equal to the payload length. Line 54 `*(uint *)((longlong)puVar3 + 0x14) = local_28;`
- +0x18 is a u64 equal to the LSN argument. Line 55 `*(undefined8 *)(lVar2 + 0x18) = param_6;`
- +0x20 is a block of `[vcb+0xe08] + 0x28` bytes copied from the LcnWithChecksum argument. Line 56
  `memmove((void *)(lVar2 + 0x20),param_4,(ulonglong)uVar1 + 0x28);`
- The payload is copied to value + [+0x10]. Lines 57-58
  `memmove((void *)((ulonglong)*(uint *)(puVar3 + 2) + *(longlong *)(param_2 + 0x18)),_Src, (ulonglong)local_28);`

When an existing row is given (`param_9 != 0`), the function takes the LSN and the block from the old row and
ignores the arguments:
- Line 28 `param_4 = (void *)(lVar2 + 8 + (ulonglong)*(uint *)(lVar2 + 8));`
- Line 29 `param_6 = *(undefined8 *)((ulonglong)*(uint *)(lVar2 + 8) + lVar2);`

If the new payload length is 0, it also keeps the old payload:
- Line 31 `local_28 = *(uint *)(lVar2 + 0x14);`
- Line 32 `_Src = (void *)((ulonglong)*(uint *)(lVar2 + 0x10) + lVar2);`

Callers:
- `CmsObjectTable::AddIdentifierAtLcn` inserts the row. D18:232475
  `lVar2 = ConstructObjectRecord(this,param_1,param_8,param_2,param_3,param_5);`, D18:232479
  `lVar2 = CmsTable::InsertRow(*(CmsTable **)(this + 0x28),param_1,param_8,0x55,0,`
- `CmsBPlusTable::CommitBoundSetUpdate`, at D18:75174 `lVar22 = CmsObjectTable::ConstructObjectRecord(pCVar9,pCVar49);`.
  Its inputs are set at D18:74441 `local_1a0 = lVar7 + 0x3a0;` (payload: the copy at SmsBindable +0x3a0/+0x3a8),
  D18:74443 `pSVar57 = (SmsBigIdentifier *)(lVar7 + 0x178);` (key) and D18:74445
  `pSVar53 = (SmsBigIdentifier *)(lVar7 + 0x350);` (row buffer). It passes the OT row it has just pinned as the
  existing row, so the old LSN and block are kept.
  - If the new value is longer than the old one, it writes this intermediate row: D18:75176
    `if ((lVar22 < 0) || (*(uint *)(pSVar53 + 0x10) <= (uint)local_108)) goto LAB_1400550ea;` and D18:75180
    `lVar22 = CmsFailoverBPlusTable::UpdateFailoverTableRow(this_00,pCVar49,(_CmsRow *)pSVar53);`
  - Then it calls `UpdateObjectTableWorker` (D18:75214).
  - If the row is not found (`-0x3fffffcc`, D18:75201), it calls `AddIdentifierAtLcn` with:
    - LSN = `SmsBindable+0x240` (D18:75204 `uVar65 = *(undefined8 *)(lVar7 + 0x240);`)
    - block = `CmsCowRootComposite+0x20` (D18:75203 `pSVar57 = (SmsBigIdentifier *)(*(longlong *)(pSVar62 + 0x70) + 0x20);`)
    - payload = `SmsBindable+0x3a0` (D18:75206)
    - The call itself is at D18:75209.

**(b) `CmsBPlusTable::UpdateObjectTableWorker`** (X/UpdateObjectTableWorker/26100.9818.c) writes the OT row of
table `this`. `lVar2 = this+0x48` (SmsBindable) and `lVar3 = this+0x70` (CmsCowRootComposite), lines 47-48.

- Row size. Lines 73-76 `CmsRowWithBuffer::NewLength (this_01,0x10, *(int *)(*(longlong *)(param_1 + 8) + 0xe08) + 0x48 + (uVar9 + 7 & 0xfffffff8)`.
- Key from SmsBindable +0x178/+0x180. Line 83 `*puVar6 = *(undefined8 *)(lVar2 + 0x178);`, line 84
  `puVar6[1] = uVar10;` (`uVar10 = *(undefined8 *)(lVar2 + 0x180);`, line 81).
- Lines 87-89 zero three u64. Then:
  - line 90 `*(undefined1 *)puVar6 = 2;`
  - line 91 `*(undefined4 *)(puVar6 + 1) = 0x18;`
  - line 92 `*(undefined4 *)((longlong)puVar6 + 0xc) = 0x30;`
  - line 94 `*(uint *)(puVar6 + 2) = uVar1 + 0x48;` (`uVar1 = *(uint *)(*(longlong *)(param_1 + 8) + 0xe08);`, line 86)
  - line 95 `*(uint *)((longlong)puVar6 + 0x14) = uVar9;` (`uVar9 = *(uint *)(lVar2 + 0x3a0);`, line 59)
- +0x18 is the u64 at SmsBindable+0x240. Line 96 `*(undefined8 *)(lVar2 + 0x18) = uVar4;`
  (`uVar4 = *(undefined8 *)(lVar2 + 0x240);`, line 51)
- +0x20 is copied from the table's CmsCowRootComposite +0x20. Line 97
  `memmove((void *)(lVar2 + 0x20),(void *)(lVar3 + 0x20),(ulonglong)uVar1 + 0x28);`
- The payload comes from SmsBindable +0x3a8 (lines 60-62, 98-99).
- Lines 102-110 write the row. On the normal path it goes through
  `CmsFailoverBPlusTable::UpdateFailoverTableRow(this_00,param_1,(_CmsRow *)this_01);`. If ctx bit 0x400 is set
  it goes through `UpdateInIndexTuActiveGen`.

Where the block at +0x20 comes from. `CmsVolume::FormatCheckpointRecord` copies the same source,
`CmsCowRootComposite+0x20`, into the checkpoint's root references, with a length taken from the composite:
- D18:217084 `lVar2 = *(longlong *)(*plVar14 + 0x70);`
- D18:217085 `_Size = (ulonglong)(*(int *)(lVar2 + 0x44) + 0x28);`
- D18:217086 `memmove(_Dst,(void *)(lVar2 + 0x20),_Size);`

The u32 at composite +0x44 is the u32 at block +0x24. The index validator reads the same layout:
- the byte at block +0x23 is 8 (D18:108870)
- the byte at block +0x22 equals `vcb+0x58` (D18:108871)
- the u32 at block +0x24 equals `vcb+0xe08` (D18:108872)
- the total length is `[+0x24] + 0x20 + [+0x23]` (D18:108868-108869)

The writer of `SmsBindable+0x240` (the u64 stored at +0x18) was not located in D18. A text search finds only zeroing
writes, in the SmsBindable constructor (D18:97035) and in ProduceBTableObject (D18:31563). The meaning of that value
is therefore settled only through its reader (Q2).

Version branch. Neither 26100 writer checks the volume format version. By contrast,
`CmsVolume::GetCheckpointRecordLcnWithChecksumSize` returns 0x68 up to version 0x309 (D18:155664 `uVar1 = 0x68;`,
D18:155665 `if (0x309 < CONCAT11(this[0x844],this[0x845])) {`). The 26100 OT writers always use `[vcb+0xe08]+0x28`.
What `vcb+0xe08` holds on a volume formatted at 3.9 or earlier is **not settled**, because its writer was not found.

Builds 26100.8115 through 9818. The normalised ConstructObjectRecord, UpdateObjectTableWorker and
GetObjectRecordOfIdentifier of 26100.8115 differ from 9818 only in callee naming (`memcpy`/`memmove`, one folded
destructor name). I checked this with `diff` of the `.norm.c` files.

### 17134

**`CmsObjectTable::ConstructObjectRecord`** (X/ConstructObjectRecord/17134.c):
- Line 31 `lVar1 = CmsRowWithBuffer::NewLength(param_2,0x10,((ulong)local_28 + 7 & 0xfffffff8) + 0xf0,0,0);`. The
  value is `0xF0 + round8(payload)`.
- It then calls `FormatObjectRecord` (line 33).
- With an existing row it takes the LSN, the LcnWithChecksum and the payload from that row (lines 25-28, through the
  helpers in Q2).

**`CmsObjectTable::FormatObjectRecord`** (X/FormatObjectRecord/17134.c):
- Key: line 20 `*puVar1 = *param_3;`, and line 21.
- Lines 23-25 zero three u64. Then:
  - line 26 `*(undefined4 *)(puVar1 + 2) = 200;`
  - line 27 `*(uint *)((longlong)puVar1 + 0x14) = param_7;`
  - line 28 `*(undefined1 *)puVar1 = 2;`
  - line 29 `*(undefined4 *)(puVar1 + 1) = 0x18;`
  - line 30 `*(undefined4 *)((longlong)puVar1 + 0xc) = 0x30;`
  - line 32 `*(undefined8 *)(lVar2 + 0x18) = param_6;`
- +0x20..+0xC7 hold 21 u64 (0xA8 bytes) of the LcnWithChecksum argument, whatever the checksum length. Line 34
  `*(undefined8 *)(lVar2 + 0x20) = *param_4;` through line 63 `*(undefined8 *)(lVar2 + 0xc0) = param_4[0x14];`
- The payload goes to value + [+0x10]. Line 64 `memcpy((void *)((ulonglong)*(uint *)(puVar1 + 2) + *(longlong *)(param_2 + 0x18)),param_8,`

The value is `0xF0 + round8(len)` long, but the last byte written is at `0xC8 + len`. The only other write is
NewLength zeroing the last 8 bytes (D17:37625). So 32 bytes of the value are written by neither function: +0xC8..+0xE7
when the payload length is 0, and +0xD0..+0xEF when it is 8. What those bytes hold is **not settled**: they are pool
memory these paths do not write.

Callers in 17134:
- `PreCowIdentifier`. D17:2182 `lVar1 = ConstructObjectRecord();`, then UpdateRow only if the value grows:
  D17:2183 `if ((-1 < lVar1) && ((uint)local_d8 < *(uint *)(param_5 + 0x10))) {` and D17:2185.
- `AddIdentifierAtLcn`. D17:2238 `ConstructObjectRecord(...)`, D17:2244
  `lVar2 = CmsTable::InsertRow(this_00,param_1,p_Var3,0x62,...`
- `UpdateIdentifierLcn`. D17:2325 `ConstructObjectRecord()`, D17:2329 `CmsTable::UpdateRow(*(CmsTable **)(this + 0x48),...`
- `UpdateIdentifierLcn` is called by `UpdateObjectTableWorker` (X/UpdateObjectTableWorker/17134.c:20-21):
  `CmsObjectTable::UpdateIdentifierLcn (pCVar2,param_1,lVar1 + 0x180,uVar3,*(undefined8 *)(lVar1 + 0x248),lVar1 + 0x388);`
  The key is SmsBindable +0x180, the LcnWithChecksum comes from a virtual call on `this+0x60`, the LSN is SmsBindable
  +0x248, and the payload is SmsBindable +0x388.

In 17134, SmsBindable+0x248 is written by `CopyMadeDurableLsn` and `CopyStateToTreeUpdateGenAndAcquireGeometryLock`.
The value comes from the durable log:
- D17:81877 `plVar3 = (longlong *)CmsDurableLog::GetRecoveryDurableLsn((CmsDurableLog *)(lVar2 + 0x970));`
- D17:81884 and D17:81887 give the alternatives `*(lVar2 + 0x9e0) + 1` and `*(*(lVar2 + 0xa78) + 0x68)`.
- D17:81889 `*(longlong *)(*(longlong *)(this + 0x50) + 0x248) = lVar2;`

### 29574: how it differs

The field layout of the value is the same. X/ConstructObjectRecord/29574.c:
- line 91 `*(undefined1 *)puVar2 = 2;`
- line 92 `= 0x18;`
- line 93 `= 0x30;`
- line 95 `*(uint *)(puVar2 + 2) = uVar9 + 0x48;`
- line 96 `+ 0x14) = uVar11;`
- line 97 `+ 0x18) = param_6;`
- line 98 `memmove((void *)(lVar7 + 0x20),local_res8,(ulonglong)uVar9 + 0x28);`
- line 99, the payload.

X/UpdateObjectTableWorker/29574.c has the same fields at lines 132-140 and takes the LSN from SmsBindable +0x240
(line 58).

The differences:
1. The checksum length is read from `vcb+0xe58`, not `vcb+0xe08` (ConstructObjectRecord/29574.c:44, 87;
   UpdateObjectTableWorker/29574.c:78, 128).
2. The OT pointer is `vcb+0xd50` (UpdateObjectTableWorker/29574.c:65).
3. `NewLength` is inlined. The high u64 of the key buffer and the last u64 of the value are zeroed explicitly:
   ConstructObjectRecord/29574.c:76 `*(undefined8 *)(lVar7 + 8) = 0;` and line 80
   `*(undefined8 *)(((ulonglong)uVar9 - 8) + *(longlong *)(param_2 + 0x20) + 0x10) = 0;`
4. Allocations use `ExAllocatePool2`.

Conclusion: In 26100.9818 (and 26100.8115 to 9818) the value is built in two places, ConstructObjectRecord and
UpdateObjectTableWorker. Both write:
- the u64 at +0x00..+0x17 as zero, then +0x00 = u8 2, +0x08 = u32 0x18 and +0x0C = u32 0x30, all constants;
- +0x10 = u32 `[vcb+0xe08]+0x48`;
- +0x14 = u32 payload length;
- +0x18 = u64 LSN (an argument or the old row in ConstructObjectRecord; SmsBindable+0x240 in UpdateObjectTableWorker);
- +0x20 = `[vcb+0xe08]+0x28` bytes copied from a LcnWithChecksum. UpdateObjectTableWorker copies it from the
  CmsCowRootComposite+0x20 block, which is the same source FormatCheckpointRecord uses for the root references;
- the payload, immediately after the block.

17134 writes the same constants, but +0x10 is the constant 200, the block is a fixed 0xA8 bytes, and the value is
`0xF0+round8(len)`, which leaves 32 bytes unwritten. 29574 matches 26100 except that the checksum length is read from
`vcb+0xe58` and the tail padding is zeroed inline.

---

## Q2. Readers of +0x08, +0x0C, +0x10, +0x14, +0x18; +0x0C; the byte at +0x00

### 26100.9818

A text search for "value + [u32 at value+8]" finds exactly three readers: D18:66896 (GetObjectRecordOfIdentifier),
D18:133911-133912 (ConstructObjectRecord) and D18:233050 (GetLastFlushedLsnOfIdentifier).

**+0x08 is read as an offset in every reader. It is never compared.**
- ConstructObjectRecord, existing row. X/ConstructObjectRecord/26100.9818.c:28
  `param_4 = (void *)(lVar2 + 8 + (ulonglong)*(uint *)(lVar2 + 8));`. The LcnWithChecksum is at
  `value + 8 + [+0x08]`, which is value +0x20 when +0x08 is 0x18. Line 29: the LSN is the u64 at `value + [+0x08]`.
- GetObjectRecordOfIdentifier (X/GetObjectRecordOfIdentifier/26100.9818.c):
  - line 101 `uVar11 = (ulonglong)*(uint *)(lStack_70 + 8);`
  - line 107 `puVar1 = (undefined8 *)(uVar11 + 8 + lStack_70);` copies the four u64 at +0x20..+0x3F (lines 110-115)
  - line 109 `puVar12 = (undefined8 *)(lStack_70 + 0x28 + uVar11);` is the u64 at +0x40 (line 116)
  - lines 118-120 copy the checksum from `+0x40 + [byte +0x43]`, with length `[u32 +0x44]`
  - line 122 `*(undefined8 *)p_Var6 = *(undefined8 *)((ulonglong)*(uint *)(lVar8 + 8) + lVar8);` is the LSN
- GetObjectRecordOfIdentifier's only check is at line 106,
  `if (*(uint *)(uVar11 + 0x2c + lStack_70) == uVar13) {`. It compares the u32 at `value + [+0x08] + 0x2c`
  (= +0x44 when +0x08 = 0x18) with `uVar13`. Lines 100-104 compute `uVar13` from the page size `vcb+0xcf4`, shifted
  by two fields of the CmsChecksum object `vcb+0xdc8`. A mismatch returns `-0x3ffffae8` (line 143). What value
  `uVar13` takes is **not settled** from this code.
- GetLastFlushedLsnOfIdentifier. D18:233050
  `*(undefined8 *)param_3 = *(undefined8 *)((ulonglong)*(uint *)(local_40 + 8) + local_40);`

**+0x10 is read as an offset and +0x14 as a size.**
- GetObjectRecordPayload (X/GetObjectRecordPayload/26100.9818.c):
  - line 45 `uVar1 = *(uint *)(local_50 + 0x14);`
  - line 46 `_Src = (void *)((ulonglong)*(uint *)(local_50 + 0x10) + local_50);`
  - Size 0 gives an error: line 47 `if (uVar1 == 0) {`, line 48 `lVar3 = -0x3fffffdc;`
  - The size is compared with the caller's buffer, and a short buffer returns 0x105 (lines 51-56).
- GetObjectRecordOfIdentifier lines 124, 126 and 137 allocate `[+0x14]` bytes and copy them from `value + [+0x10]`.
- ConstructObjectRecord lines 31-32 reuse the old `[+0x14]` and `[+0x10]` when the new payload is empty.
- No reader compares `[+0x10] + [+0x14]` with the value length (row+0x10).

**+0x18 is an LSN. The reader compares it with a redo record's LSN.** In `CmsRestarter::ShouldPerformRedo` the
signature types `param_3` as `union _ML_LSN` (D18:255774-255775).
- D18:255834 looks the LSN up in an in-memory cache (`FindObjectTableLSN`). If it is not there, D18:255840 calls
  `CmsObjectTable::GetLastFlushedLsnOfIdentifier`, which reads +0x18 of the row as above, and D18:255857
  (`StoreObjectTableLSN`) caches the result.
- Then D18:255862 `if (uVar3 <= param_3) {`. Redo is performed when the row's value is not above the record's LSN.
  Otherwise `*param_5 = 0` and the record is skipped.
- If the row does not exist, redo runs only when D18:255849
  `if ((*(int *)(param_4 + 4) != 0) || (*(int *)(param_4 + 8) != 1)) goto LAB_14013344f;` does not jump.
- The table-open paths also read the LSN through GetObjectRecordOfIdentifier, but do not use it afterwards. In
  `MsCreateDurableTableObject` the out-variable `local_1d0` is written by the call (D18:12801-12803) and not read again
  within the function. The same holds for `local_170` in `MsCreateDurableFailoverTableObject` (D18:70843).

**+0x0C.** None of the readers above reads value +0x0C. GetObjectRecordOfIdentifier does read `local_38 + 0xc`
(line 83), but that is the index entry header's value length, not the row value. I found no reader of value +0x0C in
D18. The search covered the readers reachable from the OT accessors (the four functions above, plus CommitBoundSetUpdate,
which reads only the old value length, D18:75176). It cannot rule out code outside those paths.

**The byte at +0x00.** I found no reader in D18, at any width.

### 17134

All row reads go through three helpers. Each tests the value length (row+0x10) first:
- `GetDurableLsnFromRow`:
  - X/GetDurableLsnFromRow/17134.c:12 `if (*(uint *)(in_R8 + 0x10) < 0x35) {` gives LSN 0 (line 13)
  - otherwise line 18 `((ulonglong)*(uint *)(*(longlong *)(in_R8 + 0x18) + 8) + *(longlong *)(in_R8 + 0x18));`,
    the u64 at `value + [+0x08]`
- `GetLcnWithChecksumFromRow`:
  - X/GetLcnWithChecksumFromRow/17134.c:14 `if (0x34 < *(uint *)(param_1 + 0x10)) {`
  - line 15 `return p_Var1 + (ulonglong)*(uint *)(p_Var1 + 8) + 8;`
  - otherwise the value pointer itself (line 17)
  - The arithmetic is on a `_LcnWithChecksum *`. I read it as byte arithmetic, because the same expression is byte
    arithmetic in 26100 (ConstructObjectRecord/26100.9818.c:28) and GetObjectRecordOfIdentifier/17134.c:48 indexes
    the same pointer at `+ 0x24`.
- `GetPayloadBufferFromRow`:
  - X/GetPayloadBufferFromRow/17134.c:14 `if (*(uint *)(param_1 + 0x10) < 0x35) {`, then line 15
    `if (*(uint *)(param_1 + 0x10) < 0xb0) {` returns length 0
  - the other branch reads +0xa8 / +0xac (lines 19-20)
  - With the value at 0x35 or more: line 25 `*param_2 = puVar2[5];` (+0x14 as length), line 26
    `uVar1 = puVar2[4];` (+0x10 as offset), and the return is `value + [+0x10]`.
  - As decompiled, the +0xa8/+0xac branch cannot be reached: a length below 0x35 is always below 0xb0.

17134's GetLastFlushedLsnOfIdentifier uses GetDurableLsnFromRow, and its ShouldPerformRedo has the same comparison
(D17:219223-219258, `if (uVar3 <= param_3) {`).

None of the three helpers, nor `GetObjectRecordOfIdentifier`/`GetObjectRecordPayload` 17134, reads +0x0C or the
byte at +0x00. GetObjectRecordOfIdentifier/17134.c:48 copies `[block +0x24] + 0x28` bytes of the block.

### 29574

GetObjectRecordOfIdentifier reads the same fields (X/GetObjectRecordOfIdentifier/29574.c):
- line 64 `uVar11 = (ulonglong)*(uint *)(lVar13 + 8);`
- line 73 `if (*(uint *)(uVar11 + 0x2c + lVar13) == uVar16) {`, compared against a value computed from `vcb+0xd44` and
  `vcb+0xe18`, lines 65-71
- line 104, the LSN
- lines 106 and 112, `+0x14` / `+0x10`
- It copies the checksum from `block + [byte +0x43]` to `destination + [destination +0x23]`. When the destination
  byte is 0 it sets it to 8 and branches to `FUN_1401fa1d6` (lines 97-102, not followed).

GetObjectRecordPayload differs from 26100.9818 only in the order of locals (`diff` of the two exports). No read of
+0x0C or +0x00 was found.

Conclusion:
- +0x08 is read as the offset of the u64 LSN, and `+0x08 value + 8` as the offset of the LcnWithChecksum block. No
  code compares it.
- +0x10 is read as the payload offset and +0x14 as the payload length. +0x14 is compared with 0 (0xC0000024) and with
  the caller's buffer size; neither field is checked against the value length.
- +0x18 is compared, as a u64, with a redo record's `_ML_LSN` in ShouldPerformRedo, and redo runs only when the row's
  value is at most the record's LSN.
- The only check on the block is that its u32 at +0x24 (value +0x44) equals a volume-derived checksum size.
- 17134 decides between the header layout and a headerless one by value length (0x35 or more).
- No reader of +0x0C or of the byte at +0x00 was found in 17134, 26100.9818 or 29574.

---

## Q3. The payload (+0x10 / +0x14)

### Writers, 26100.9818

The in-memory payload of a table is kept in its SmsBindable:
- `CmsBPlusTable::SetObjectRecordPayload` (X/SetObjectRecordPayload/26100.9818.c):
  - It logs redo opcode 0x10 with the new data (lines 67-70, `CmsTxMemLog::AddRedoRecord (...,this,0x10,...)`).
  - It saves the old payload in undo type 0x1a (line 82).
  - It reserves space through `CmsCowRootComposite::ReserveForObjectTableUpdate` (line 103).
  - It stores the new length and bytes at SmsBindable +0x2b8/+0x2c0: line 118
    `*(uint *)(*(longlong *)(this + 0x48) + 0x2b8) = uVar3;` and line 119 `memmove(...+ 0x2c0)...`
  - It copies them to +0x3a0/+0x3a8: line 121 `CopyObjectTablePayloadToTuGen(...)`; X/CopyObjectTablePayloadToTuGen/26100.9818.c:23
    `memmove(*(void **)(param_1 + 0x3a8),*(void **)(param_1 + 0x2c0),` and line 25
    `*(undefined4 *)(param_1 + 0x3a0) = *(undefined4 *)(param_1 + 0x2b8);`
- The row writers then take `+0x3a0`/`+0x3a8` into the row (Q1). Undo restores +0x2b8, +0x2c0 and +0x3a8
  (`AbortUndoRecords` case 0x1a, D18:144124, 144128, 144131, 144133).
- Table open loads a payload from the row into the same fields (`InitializeForCreateIndex`, D18:142086-142093).
- `MsUpdateObjectRecordPayload` always passes 8 bytes. X/MsUpdateObjectRecordPayload/26100.9818.c:16
  `local_20[0] = 8;` and line 20 `CmsBPlusTable::SetObjectRecordPayload(param_2,param_1,p_Var1);`.
  - With a null pointer it passes no data, and SetObjectRecordPayload then calls `MsKmeGetObjectRecordPayload`
    (SetObjectRecordPayload/26100.9818.c:40). That function returns 8 bytes from `param_2+0x1b8`, or from the static
    `DAT_14022c430` when `param_2` is null: D18:168924 `*param_1 = 8;`, D18:168925 `puVar1 = &DAT_14022c430;`,
    D18:168927 `puVar1 = (undefined *)(param_2 + 0x1b8);`. The contents of `DAT_14022c430` are not in the
    decompilation.
  - The other caller of SetObjectRecordPayload is PerformRedo (D18:252342), which replays opcode 0x10.
- `MsUpdateObjectRecordPayload` has two callers in D18, and both pass the SCB field +0x1b8:
  - `CreateOrOpenDirectoryTable`: D18:116504 `local_68 = 0x130;` (the table schema), D18:116529
    `lVar3 = MsUpdateObjectRecordPayload(*(undefined8 *)(param_1 + 0x18),lVar2,param_2 + 0x1b8);`. This runs on the
    branch where `param_3 != 2` (D18:116518).
  - `RefsPersistNextFileId`: D18:153365
    `iVar3 = MsUpdateObjectRecordPayload(uVar4,*(undefined8 *)(param_2 + 0x1b0),param_2 + 0x1b8);`. On volumes below
    version 0x30b (D18:153341 `... < 0x30b) {`) it also writes the same 8 bytes into the directory table's root data
    at offset 0x58 (D18:153359 `0x58,&local_48)`).

### Readers, 26100.9818

- `RefsGetNextFileIdFromObjectTable` returns the 8 payload bytes as its output, keyed by `{0, <FCB table id>}`:
  X/RefsGetNextFileIdFromObjectTable/26100.9818.c:41
  `local_40[2] = *(undefined8 *)(*(longlong *)(lVar1 + 0x58) + 0x100);`, line 42 `MsGetObjectRecordPayload(...,local_40 + 1,local_40,local_48)`
  (with `local_48[0] = 8`, line 26), line 46 `*param_3 = local_40[0];`.
- `RefsUpdateIndexScbFromAttribute` loads SCB+0x1b8 in one of two ways. Below version 0x30b it takes it from
  `$SI+0x58`: D18:484577, D18:484589 `*(undefined8 *)(param_2 + 0x1b8) = *(undefined8 *)(param_3 + 0x58);`. From
  0x30b it takes it from the in-memory payload: D18:484592 `MsGetObjectRecordPayloadFromTable(...)`, which reads
  SmsBindable +0x2b8/+0x2c0 (D18:119571-119572). A payload shorter than 8 bytes raises 0xC0000518: D18:484594
  `if (local_48[0] < 8) {`. Otherwise D18:484610 `*(undefined8 *)(param_2 + 0x1b8) = *local_40;`
- What SCB+0x1b8 is used for: in `RefsMoveFile` it is incremented, and the result becomes the moved file's id inside
  the target directory: D18:192544 `*(longlong *)(param_3 + 0x1b8) = *(longlong *)(param_3 + 0x1b8) + 1;`,
  D18:192548 `*(undefined8 *)(param_2 + 0x158) = uVar2;`, followed by `RefsCreateFileId2(...)`.

### 17134

- SetObjectRecordPayload stores the payload at SmsBindable +0x270/+0x278 (X/SetObjectRecordPayload/17134.c:103
  `*(uint *)(lVar8 + 0x270) = uVar10;` and line 104 `memcpy(...+ 0x278)...`), with redo 0x10 (line 62) and undo
  0x1d (line 69).
- `CopyObjectTablePayload` copies it to +0x388/+0x390 (D17:118442-118443). UpdateObjectTableWorker passes +0x388 as
  the payload (Q1).
- The five callers of `MsUpdateObjectRecordPayload` pass `SCB+0x180` as the table and `SCB+0x188` as the 8 bytes:
  AllocateForNewFile (D17:16745-16747), RefsSalvageIndexTable (D17:168858, `p_Var13 = param_2 + 0x188`),
  RefsMoveFile (D17:174723-174725), RefsInitializeFcbAndStdInfo (D17:242783, `puVar12 = param_3 + 0x188`) and
  OpenMetadataDirectory (D17:277144-277146).
- `RefsGetNextFileIdFromObjectTable` reads it back as its 8-byte output (X/RefsGetNextFileIdFromObjectTable/17134.c:40-46).

### 29574

Same mechanism: SmsBindable +0x2b8/+0x2c0/+0x3a0/+0x3a8 (X/SetObjectRecordPayload/29574.c:116-119;
X/CopyObjectTablePayloadToTuGen/29574.c:23-25). The callers are CreateOrOpenDirectoryTable (D29:164503,
`param_2 + 0x1a8`) and RefsPersistNextFileId (D29:263138).

Conclusion:
- The payload is set only through SetObjectRecordPayload, with redo opcode 0x10, plus the open and undo paths that
  copy it.
- Every caller found passes exactly 8 bytes, the SCB counter field: SCB+0x1b8 on 26100.9818, +0x1a8 on 29574, +0x188
  on 17134. In 26100 the callers are the directory-table create path (schema 0x130) and RefsPersistNextFileId. 17134
  has five callers on file and directory paths.
- Readers return those 8 bytes as the directory's next-file-id counter. RefsGetNextFileIdFromObjectTable does so, and
  on volumes at 0x30b or later RefsUpdateIndexScbFromAttribute does too; before 0x30b that counter is read from
  `$SI+0x58` instead.
- Rows of tables whose callers never call this function carry payload length 0 (+0x14 = 0). Which tables those are,
  beyond "not one of the callers above", is not shown by the code.

---

## Q4. The two copies (roots 0 and 5)

**Mount.**
- 26100.9818: `CmsVolume::Start` passes checkpoint roots 0 and 5 to `CmsObjectTable::InitializeTable` as a
  two-element array. D18:214409-214410 `local_100 = SmsCheckpointRecord::GetGlobalTableRoot (pSVar12,0,_Var34);`,
  D18:214411-214412 `pLStack_f8 = SmsCheckpointRecord::GetGlobalTableRoot (pSVar12,5,_Var34);`, D18:214413.
- InitializeTable builds one B+-tree from each (D18:233363, in a loop over 2) and adds them to a
  `CmsFailoverBPlusTable` at `CmsObjectTable+0x28` (D18:233387, then D18:233393 `InitializeTables`).
- `AddTable` puts the first at +0x20 and the second at +0x28: D18:155779 `*(undefined8 *)(this + 0x20) = param_1;`,
  D18:155785 `*(undefined8 *)(this + 0x28) = param_1;`. So root 0's tree is failover +0x20 and root 5's is +0x28.
- `FormatCheckpointRecord` writes root 0 from +0x20 and root 5 from +0x28: D18:217057
  `local_b8[0] = *(longlong *)(lVar2 + 0x20);` and D18:217064 `local_90 = *(longlong *)(lVar2 + 0x28);`, which are
  elements 0 and 5 of the array walked by the loop at D18:217072-217090 (`uVar13 = 0`, D18:217006).
- 17134 takes the two roots from checkpoint offsets +0x94 and +0xa8: D17:55580
  `local_48 = (_LcnWithChecksum *)((ulonglong)*(uint *)(local_40 + 0x94) + local_40);`, D17:55581
  `local_40 = (ulonglong)*(uint *)(local_40 + 0xa8) + local_40;`.

**How a row change reaches each copy (26100.9818).**
- The row writers call `CmsFailoverBPlusTable::UpdateFailoverTableRow` (UpdateObjectTableWorker/26100.9818.c:104),
  `CmsTable::InsertRow` on `CmsObjectTable+0x28` (D18:232479), or `UpdateInIndexTuActiveGen`.
- UpdateFailoverTableRow enters both trees (D18:150135 `pCVar4 = this + 0x20;` ... D18:150144 `} while (uVar3 < 2);`)
  and calls `InvokeTableMethodInternal(this,0x101,...)` (D18:150147).
- The per-tree lambda pins the row by key. It updates the row in place when the value length is unchanged
  (D18:112594-112595, vtable +0x68). Otherwise it deletes and reinserts (D18:112600 vtable +0x60, D18:112603
  vtable +0x58).
- `InvokeTableMethodInternal` runs the method on the tree at +0x30 (D18:58333
  `iVar14 = (*param_4)(param_3,*(undefined8 *)(this + 0x30),param_5);`). When byte 1 of the operation is set (0x101)
  it then runs it on the tree at +0x28 (D18:58262 `iVar15 = (*param_4)(param_3,*(undefined8 *)(this + 0x28),param_5,0x100);`).
- InitializeTables sets +0x30 to the +0x20 tree when both trees initialise (D18:58794
  `*(undefined8 *)(this + 0x30) = *(undefined8 *)pCVar1;`). So in the normal state one call writes the same `_CmsRow`
  to both trees. `UpdateInIndexTuActiveGen` uses operation 0x10101 (D18:149859-149860).
- Reads go to one tree only. `CmsFailoverBPlusTable::PinInIndex` uses operation 1 unless a flag is set
  (D18:57999 `uVar3 = 1;`, D18:58001 `uVar3 = 0x101;`).
- The space reservation for OT updates counts both trees (`CalculateTotalRequiredOTReserve` on failover +0x20 and
  +0x28, D18:115512-115514).

**Can they differ?** Yes. The code has explicit paths that update one copy and not the other:
1. At mount, if exactly one tree initialises, it becomes +0x30 and the other becomes +0x38, flagged 8: D18:58803
   `*(undefined8 *)(this + 0x30) = *(undefined8 *)*local_res8;`, D18:58805 `*(longlong *)(this + 0x38) = lVar3;`.
   `TriageReviveFromBackup` (D18:58811) then rebuilds the failed tree from the good one, and on success +0x38 is
   cleared (D18:58818). If neither tree initialises, the result is `-0x3ffff7f8` and NotifyUnrecoverableMetadata
   (D18:58798-58799).
2. At run time, on an error path where the primary returns `-0x3ffffe58` (D18:58334) under volume flags
   `vcb+0xd34 & 0xa00`, the code makes the other tree the primary and marks the failed one: D18:58379
   `*(undefined8 *)(this + 0x30) = uVar18;`, D18:58381 `*(longlong *)(this + 0x38) = lVar17;`, D18:58383
   `*pbVar1 = *pbVar1 | 8;`.
3. Once +0x38 is set and ctx bit 12 is set, an update is limited to the primary: byte 1 is cleared and the failed
   tree gets flag 0x10. D18:58315-58324 `if (((cVar26 != '\0') && (*(longlong *)(this + 0x38) != 0)) && ((*(uint *)param_3 >> 0xc & 1) != 0)) {`
   ... `*pbVar1 = *pbVar1 | 0x10;` ... `local_res10._1_1_ = '\0';`

17134 has the same design. `InvokeTableMethod` runs the action on +0x30 when the mode is 1 or 3 (D17:60638-60649,
60661) and on +0x28 when it is 2 or 3 (D17:60663-60671). `UpdateInIndex` and `AddToIndex` pass mode 3 (D17:60163
`local_b8[0] = 3;`, D17:60306 `local_98[0] = 3;`). The failed tree is flagged 0x40000000 (D17:60625-60630). The OT
row writers in 17134 call `CmsTable::UpdateRow`/`InsertRow` on `CmsObjectTable+0x48`, the failover table created in
InitializeTable (D17:2542). The virtual dispatch from those calls into `CmsFailoverBPlusTable::UpdateInIndex`/`AddToIndex`
was not traced call by call.

Conclusion:
- Root 0 is the failover table's +0x20 tree and root 5 its +0x28 tree. This holds in both directions, mount
  (Start/AddTable) and checkpoint (FormatCheckpointRecord).
- In the normal state, every row change and every root-data change goes through one InvokeTableMethodInternal call
  that applies the same row to the +0x30 tree (= +0x20) and then the +0x28 tree. Reads use one tree.
- The copies can differ. The code designates a failed copy (+0x38), stops updating it under ctx bit 12, and repairs
  it from the other at mount (TriageReviveFromBackup).
- The two trees are separate page sets, so their root references differ. The rows written into both are the same
  `_CmsRow`.

---

## Q5. The root page's 512 bytes after the descriptor

**Where the data sits.** `CmsBPlusTable::PinDataWithRoot` returns a pointer and size relative to the `_SmsIndexRoot`:
- D18:96261 `*param_3 = local_res8 + *(ushort *)(local_res8 + 4);`
- D18:96263 `*param_4 = *(int *)local_res8 - (uint)*(ushort *)(local_res8 + 4);`

The data therefore begins at the root plus the u16 at root+4. That this equals page+0x78 (a 40-byte descriptor at
page+0x50) is the disk observation; the code does not fix it.

**Writer, 26100.9818.** `CmsVolume::PersistCheckpointCaches` writes 24 bytes from `CmsObjectTable+0x08` at offset 0
when the dirty byte `CmsObjectTable+0x20` is set:
- X/PersistCheckpointCaches/26100.9818.c:100 `local_178 = *(CmsHashTable **)(this + 0xd00);`
- line 102 `if (local_178[0x20] != (CmsHashTable)0x0) {`
- lines 104-105 `CmsFailoverBPlusTable::UpdateDataWithRoot (*(CmsFailoverBPlusTable **)(local_178 + 0x28),param_1,local_178 + 8,0x18,0,`
- line 111 clears the flag

The failover UpdateDataWithRoot applies it to both trees with operation 0x101 (D18:58908-58911). The per-tree
`CmsBPlusTable::UpdateDataWithRoot`:
- rejects `len + offset` above the property definition's +0x1c: D18:117627
  `if (*(uint *)(*(longlong *)(this + 0x18) + 0x1c) < param_3 + param_4) {`
- logs redo opcode 4: D18:117666-117667 `AddRedoRecord (param_1,this,4,...`
- copies the data: D18:117673 `memmove((void *)((ulonglong)param_4 + (longlong)pvVar9),param_2,(ulonglong)param_3);`

PersistCheckpointCaches makes this call identically in 26100.8115 (line 104-105; IDENTITY group A for 8115 to 9818),
in 26100.9974 (X/PersistCheckpointCaches/26100.9974.c:85-86 `FUN_140041cc0(*(undefined8 *)(local_178 + 10),param_2,local_178 + 2,0x18,`,
the same address as 9818's failover UpdateDataWithRoot), in 29574 (X/PersistCheckpointCaches/29574.c:96-100, OT at
`vcb+0xd50`), in 29659 (lines 76-78) and in 29683 (lines 75-77).

**What the 24 bytes are.** They are `CmsObjectTable +0x08, +0x10, +0x18`:
- At mount, Start initialises them to u32 1 at +0x08, zero at +0x0C..+0x17, and u64 0x500 at +0x18: D18:214399
  `*(undefined4 *)(pCVar21 + 8) = 1;`, D18:214397 `*(undefined8 *)(pCVar21 + 0xc) = 0;`, D18:214398
  `*(undefined4 *)(pCVar21 + 0x14) = 0;`, D18:214400 `*(undefined8 *)(pCVar21 + 0x18) = 0x500;`
- +0x10/+0x18 is the identifier counter. `GenerateIdentifier` increments +0x18, returns `{0, old+1}` and sets the
  dirty byte: D18:232988 `*(undefined8 *)param_2 = 0;`, D18:232992 `*(longlong *)pCVar1 = *(longlong *)pCVar1 + 1;`
  (`pCVar1 = this + 0x18`), D18:232994 `*(longlong *)(param_2 + 8) = lVar2 + 1;`, D18:232995
  `this[0x20] = (CmsObjectTable)0x1;`
- `SetMinimumNewObjectId` and `MsSetMinimumNewObjectId` raise it, MsSetMinimumNewObjectId to `{0, 0x700}`:
  X/MsSetMinimumNewObjectId/26100.9818.c:28 `*(undefined8 *)(lVar1 + 0x10) = 0;`, line 29
  `*(undefined8 *)(lVar1 + 0x18) = 0x700;`, line 30 `*(undefined1 *)(lVar1 + 0x20) = 1;`.

Root data offsets, as the 24-byte copy places them:
- 0..3: u32, Start writes 1
- 4..7: 0
- 8..15: u64, low half of the identifier counter
- 16..23: u64, high half: the last identifier issued

What the u32 at offset 0 means beyond "non-zero once written" is **not settled**.

**Reader, 26100.9818.** `CmsObjectTable::InitializeTable` pins the root data. If its first u32 is non-zero it loads
the 24 bytes back:
- D18:233405 `CmsFailoverBPlusTable::PinDataWithRoot`
- D18:233410 `if ((-1 < lVar4) && (*(int *)local_178 != 0)) {`
- D18:233412 `*(undefined8 *)(this + 8) = *(undefined8 *)local_178;`, D18:233413, D18:233414
  `*(undefined8 *)(this + 0x18) = *(undefined8 *)(local_178 + 0x10);`

It then raises the counter to the rightmost OT key if that key is larger (D18:233440 `FindRow(...&_CmsKey::RightMost,...`,
D18:233447-233458), unless the volume flag `vcb+0xd34 & 2` is set (D18:233453).

29574 is the same: the reader at D29:300307-300315 (`if ((-1 < lVar4) && (*local_168[0] != 0)) {`), the generator
at D29:186970-186977, and the minimum at X/MsSetMinimumNewObjectId/29574.c:22-24.

**Bytes 24..511.** No OT code found writes or reads them. The only OT root-data write is 0x18 bytes at offset 0.
The 512-byte size of the area is not set by any OT code I read. In 26100 the limit is the property definition's +0x1c
(D18:117627), whose contents come from a data table (MspInitializeSchemas copies them from `DAT_1401d6270`,
D18:199386, then RegisterSchema at D18:199409), so the size is **not settled** from the decompilation. 17134 registers schema 0xe030 with
`uStack_54 = 0x200` (D17:17003, schema +0x34), but which field that is was not determined.

**17134.** No OT root-data reader or writer was found:
- `CmsObjectTable::InitializeTable` (D17:2439-2580) has no PinDataWithRoot.
- The failover UpdateDataWithRoot and PinDataWithRoot callers in 17134 belong to other tables: the container table
  (D17:31589, 33507, 33521), the read cache (D17:4726), and the per-file/directory root data in AllocateForNewFile,
  RefsPartialSetStreamSummary, RefsPartialSetStandardInfo, RefsMapStreamSummary and RefsMapStandardInfo.
- 17134 rebuilds the counter at mount from the largest key only: D17:2550 `CmsFailoverBPlusTable::FindLastInIndex`,
  D17:2553 `if (0x4ff < *(ulonglong *)(local_b0 + 2)) {`, D17:2557 `*(undefined4 *)(this + 0x38) = *local_b0;`,
  otherwise D17:2575 `*(undefined8 *)(this + 0x38) = 0;`, D17:2576 `*(undefined8 *)(this + 0x40) = 0x500;`.
- The counter lives at `CmsObjectTable +0x38/+0x40` and is incremented in MsAllocateObjectId
  (X/MsAllocateObjectId/17134.c:14 `*(longlong *)(lVar1 + 0x40) = *(longlong *)(lVar1 + 0x40) + 1;`).

Conclusion:
- On 26100.8115 to 9974, 29574, 29659 and 29683 the OT root data is written at checkpoint (PersistCheckpointCaches,
  when `CmsObjectTable+0x20` is set) as 24 bytes at offset 0, to both copies, copied from `CmsObjectTable+0x08..+0x1F`:
  u32 1, zero, then the 16-byte identifier counter whose high u64 is the last id issued.
- It is read at mount (CmsObjectTable::InitializeTable) when its first u32 is non-zero, and the counter is then
  raised to the rightmost key.
- No OT code reads or writes bytes 24..511.
- 17134 neither reads nor writes the OT root data. It derives the counter (minimum 0x500) from the largest key at
  mount.

---

## Q6. The key

**How it is built.**
- Lookup keys are a `_CmsKey` of length 0x10 pointing at a 16-byte `SmsBigIdentifier`:
  X/GetObjectRecordPayload/26100.9818.c:35 `local_78 = 0x10;`, line 38 `local_74 = 0;`, line 41 `local_70 = param_2;`.
  GetObjectRecordOfIdentifier/26100.9818.c:50, 56 and 59 are the same.
- Row keys are copied as two u64 from the identifier (ConstructObjectRecord/26100.9818.c:42-43) or from
  SmsBindable +0x178/+0x180 (UpdateObjectTableWorker/26100.9818.c:81-84).
- `TablePathArray` makes the same 16 bytes component 0 of a table path, with schema 0xe030: D18:105388
  `*param_1 = CONCAT26(uStack_42,0x10);`, D18:105389 `param_1[1] = lVar2 + 0x178;`, D18:105390
  `param_1[2] = 0xe030;`.

Every builder found writes 0 to the first 8 bytes and the object id to the second 8:
- New ids: `GenerateIdentifier` (D18:232988 and D18:232994, Q5); 29574 at D29:186970 and D29:186976.
- Well-known ids: D18:156836 `*param_2 = 0;`, D18:156837 `param_2[1] = param_1;`. 17134 is the same: D17:550-551,
  used with 0x700 at X/MsSetMinimumNewObjectId/17134.c:17-18.
- Lookups by directory: `RefsGetNextFileIdFromObjectTable` uses `{0, <FCB...+0x100>}` (26100.9818.c:23-25, 41).
  17134 uses `{0, <FCB+0x10>}` (X/RefsGetNextFileIdFromObjectTable/17134.c:23-25, 40). `CreateOrOpenDirectoryTable`
  uses `local_48 = 0` and `local_40 = id` (D18:116494-116502).
- `RefsAllocateObjectId` keeps only the high u64 for the file reference: X/RefsAllocateObjectId/26100.9818.c:36
  `*(undefined8 *)param_2 = 0;`, line 37 `*(undefined8 *)(param_2 + 8) = uStack_10;`.
- 17134's MsAllocateObjectId copies the whole 16 bytes from the counter `{+0x38, +0x40}` after incrementing +0x40
  (X/MsAllocateObjectId/17134.c:14-21). The low half there is whatever the largest key or the minimum held (Q5).
- The restart LSN cache keys only on the high 8 bytes: X/StoreObjectTableLSN/26100.9818.c:19
  `local_28 = param_3 + 8;`, X/FindObjectTableLSN/26100.9818.c:34 `*(__uint64 *)(param_3 + 8)`; 17134
  StoreObjectTableLSN.c:27 `uStack_20 = param_3[1];` and FindObjectTableLSN.c:29.
- ShouldPerformRedo treats a key with first u64 0 and second u64 in {1, 2, 0xb, 0xe, 0x100} specially (D18:255810-255813).

**How it is compared.**
- The OT's own comparisons treat the key as two u64 with the one at +0x00 more significant. SetMinimumNewObjectId
  compares word 0, then word 1, against `this+0x10`: X/SetMinimumNewObjectId/26100.9818.c:25
  `uVar1 = *(ulonglong *)pSVar7;`, line 27 `if (uVar1 >= uVar2 && uVar1 != uVar2) {`, line 39
  `if (uVar1 < uVar2) break;`, line 40 `pSVar7 = pSVar7 + 8;`. The rightmost-key check in InitializeTable is the same
  (D18:233447-233458).
- The B+-tree comparator. In 17134, schema 0xe030 is registered with key type 6:
  - D17:16911 `local_88 = 0x50;` and D17:16912 `local_84 = 0x18;` place the definition at schema +0x18.
  - D17:16999 `local_6c = 6;` sets schema +0x1c = definition +4.
  - D17:17009 calls `RegisterSchema(...,0xe030,...)`.
  - The key type is read from definition +4: D17:72226 `CmsKeyRules::GetKeyRules(*(_MS_KEY_TYPES *)(*(longlong *)(this + 0x18) + 4));`
  - Key type 6 is `CmsRulesBIG_IDENTIFIER`: D17:115747 `*(undefined ***)pCVar2 = &CmsRulesBIG_IDENTIFIER::_vftable_;`,
    D17:115751 `lVar1 = AddKeyRules(6,pCVar3);`.
- `CmsRulesBIG_IDENTIFIER::CompareKeys` (26100.9818) compares two unsigned u64, the one at +0x00 first:
  - D18:93491 `puVar4 = *(ulonglong **)(*param_2 + 8);`
  - D18:93502 `uVar2 = *(ulonglong *)(lVar6 + (longlong)puVar4);`
  - D18:93503 `if (uVar1 >= uVar2 && uVar1 != uVar2) break;`
  - D18:93504-93505 `if (uVar1 < uVar2) { return 0;`
  - D18:93499 `return 2;` when both are equal, and `return 1` after the loop.
  - Its `BinarySearchIndex` (D18:93971) and `Match` (D18:271844) loop the same way.
- In 26100 and 29574 the schema list is copied from a data table (D18:199386, `DAT_1401d6270`) and key rules are
  looked up in `DAT_1401cd370` (GetKeyRulesInternal, D18:101622). So the link from 0xe030 to BIG_IDENTIFIER is
  **not settled** from the decompilation for those builds. It is settled for 17134.

Conclusion: The key is a 16-byte SmsBigIdentifier, built as two u64. Every builder found writes 0 to bytes 0..7 and
the object id to bytes 8..15 (the "high 8 bytes"). The id is a sequential counter (GenerateIdentifier: last id + 1,
minimum `{0,0x700}`) or a well-known value (MsInitializeWellKnownObjectId), and it is what RefsAllocateObjectId hands
out as the file reference's +8 and what the restart LSN cache keys on. Comparison is unsigned, the u64 at +0x00
first and then the u64 at +0x08: in the OT's own code (SetMinimumNewObjectId, the mount rightmost check), and in
17134's B+-tree, where schema 0xe030 has key type 6 = CmsRulesBIG_IDENTIFIER. For 26100 and 29574 the schema-to-rule
binding is in data and not settled here, though a BIG_IDENTIFIER comparator with the same order exists in 26100.9818.

End (UTC): Sun Nov 29 05:33:29 UTC 2026
