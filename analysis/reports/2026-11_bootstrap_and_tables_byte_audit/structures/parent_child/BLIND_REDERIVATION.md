Start (UTC): Sun Nov 29 06:29:37 UTC 2026

# Blind re-derivation: tree at checkpoint root 4, value ranges R1 (0x00..0x07) and R2 (0x18..0x1F)

Inputs used: `BLIND_BYTES_FULL.txt` (9 rows, 3 volumes, all 4 KiB clusters) and the three whole decompilations
(17134 = `win10_e38fe4ac/refs_win10.decomp.c`, 26100.9818 = `win11_26100_9818_7113ffc2/refs.decomp.c`,
Insider 29574 = `insider_67a922ae/winsider-refs.decomp.c`). Nothing else was opened.
Line numbers below are file:line in those files. "9818" means 26100.9818, "29574" means Insider 29574.

## 0. Frame: which tree, where the value is, how the 32 bytes are built

### 0.1 The tree at checkpoint root 4 is the table that `AddParentChildLink` inserts into

- 9818 `GetGlobalTableRoot` 155289: `return (LcnWithChecksum *)(this + *(uint *)(this + uVar1 + (ulonglong)param_1 * 4));`
  (uVar1 = 0x94, or `*(this+0x94)` when flag 0x200 is set). It indexes the checkpoint's root-offset array.
- 9818 `CmsVolume::Start` 214431-214433: `pLVar14 = SmsCheckpointRecord::GetGlobalTableRoot(pSVar12,4,_Var34);`
  then `lVar9 = CmsObjectTable::InitializeParentChildTable(this_02,this_03,_Var34,pLVar14);` with
  `this_02 = *(CmsObjectTable **)(this + 0xd00)`.
- 9818 `InitializeParentChildTable` 233260: `*(CmsBPlusTable **)(this + 0x30) = local_d8;` (the table produced from that
  root reference). `AddParentChildLink` 232538 inserts into `*(CmsTable **)(this + 0x30)`.
- 29574: `GetGlobalTableRoot(pSVar19,4,...)` 283732 -> `InitializeParentChildTable` 283735; table pointer stored at
  `this + 0x30` 300178; `AddParentChildLink` inserts into `this + 0x30` 299529.
- 17134: 55591 `((ulonglong)*(uint *)(*(longlong *)(this + 0x5a8) + 0xa4) + *(longlong *)(this + 0x5a8))`
  (0xa4 = 0x94 + 4*4, i.e. root 4) -> `InitializeParentChildTable` 55596; stored at `this + 0x50` 2627;
  `AddParentChildLink` inserts into `this + 0x50` 2401.

### 0.2 Locating the value from each row's own header

Driver reader of a leaf row (9818 `CmsTable::OutputRow`):
- 99789 `uVar2 = *(ushort *)(lStack_30 + 8);` (flags; branch at 99790 when `(uVar2 & 0x40) == 0`)
- 99791 `local_48 = (uint)*(ushort *)(lStack_30 + 6);` (key length)
- 99793 `lStack_40 = (ulonglong)*(ushort *)(lStack_30 + 4) + lStack_30;` (key = row + u16@+4)
- 99794 `local_38 = *(uint *)(lStack_30 + 0xc);` (value length)
- 99795 `lStack_30 = (ulonglong)*(ushort *)(lStack_30 + 10) + lStack_30;` (value = row + u16@+0x0A)

Same layout on 17134 `OutputRow` 94828-94832 and on 29574 `ToRow` 7709-7714.

All 9 rows carry the identical header `30 00 00 00 | 10 00 | 20 00 | 00 00 | 10 00 | 20 00 00 00`:
row size 0x30, key offset 0x10, key length 0x20, flags 0x0000 (bit 0x40 clear, so the general branch applies),
value offset 0x10, value length 0x20. So in every row **the value is row bytes 0x10..0x2F, and the key is the same
32 bytes** (checked by script on all 9 rows: key == value).
R1 = row bytes 0x10..0x17; R2 = row bytes 0x28..0x2F.

That key and value are the same bytes is what the writer asks for: 9818 `AddParentChildLink` 232528
`local_70 = &local_58;` and 232531 `local_60 = &local_58;` (key pointer and value pointer both = the one 32-byte
buffer), 232529 `local_78 = 0x20;`, 232537 `local_68 = 0x20;` (both lengths 0x20). 17134 2393/2398, 29574 299519/299520
are the same.

### 0.3 How the 32 bytes are filled

9818 `CmsObjectTable::AddParentChildLink(ctx, SmsBigIdentifier *param_2, SmsBigIdentifier *param_3)`:
- 232534 `local_58 = *(undefined8 *)param_2;`  -> value +0x00..0x07 (**R1**)
- 232535 `uStack_50 = *(undefined8 *)(param_2 + 8);` -> value +0x08..0x0F
- 232532 `local_48 = *(undefined8 *)param_3;` -> value +0x10..0x17
- 232533 `uStack_40 = *(undefined8 *)(param_3 + 8);` -> value +0x18..0x1F (**R2**)
- 232538 `CmsTable::InsertRow(*(CmsTable **)(this + 0x30),param_1,(_CmsRow *)&local_78,0x62,...)`

(local_58, uStack_50, local_48, uStack_40 sit at stack -0x58, -0x50, -0x48, -0x40: one contiguous 32-byte buffer.)
17134 2391/2392/2395/2396 and 29574 299526/299527/299524/299525 are line-for-line the same.
So: value = { P (16 bytes) , C (16 bytes) } with P = `param_2`, C = `param_3`; R1 = P bytes 0..7, R2 = C bytes 8..15.

Call sites (what P and C are), with `SmsBindable = *(table + 0x48)` (9818/29574) or `*(table + 0x50)` (17134):
- 9818 `CommitBoundSetUpdate` 74619-74621: `CmsObjectTable::AddParentChildLink(pCVar9,pCVar49,(SmsBigIdentifier *)(lVar10 + 0x3b8), pSVar57);`
  with 74617 `pSVar57 = (SmsBigIdentifier *)(lVar10 + 0x178);` -> P = SmsBindable+0x3b8, C = SmsBindable+0x178.
- 29574 `CommitBoundSetUpdate` 49433-49435: `pSVar69 = ...(lVar41 + 0x48) + 0x178`, `pSVar65 = ...(lVar41 + 0x48) + 0x3b8`,
  `AddParentChildLink(local_420,param_1,pSVar65,pSVar69)` -> same.
- 17134 `UpdateObjectTableWorkerParentChildTable` 65034-65035: `AddParentChildLink(this_00,param_1,(_SmsBigIdentifier *)(lVar1 + 0x3a0), (_SmsBigIdentifier *)(lVar1 + 0x180));`
  -> P = SmsBindable+0x3a0, C = SmsBindable+0x180.

Where those SmsBindable fields come from:
- P: `CmsBPlusTable::SetParentObjectId(ctx, SmsBigIdentifier *param_2, ...)` stores the 16 bytes it is given:
  9818 7192-7193 `*(undefined8 *)(lVar1 + 0x188) = *(undefined8 *)param_2;` / `*(undefined8 *)(lVar1 + 400) = uVar2;`
  (uVar2 = `*(param_2 + 8)`); 29574 162556-162557 same; 17134 75142-75143 at +0x190/+0x198.
  Then copied to the commit-time slot: 9818 (`ForEachDirtyTableDepthOrdered<UpdateBoundTrees lambda_2>`) 25358
  `*(undefined8 *)(lVar6 + 0x3b8) = *(undefined8 *)(lVar6 + 0x188);` and 25359 (+0x3c0 <- +0x190);
  29574 `CopyStateToTuGenAndPrepareForNextGen` 196423-196424 same; 17134
  `CopyStateToTreeUpdateGenAndAcquireGeometryLock` 82641-82642 `+0x3a0 <- +0x190`, `+0x3a8 <- +0x198`.
- C: `CmsBPlusTable::InitializeForCreateIndex(..., SmsBigIdentifier *param_4, ...)` (reached from
  `CmsBPlusTable::InitializeTable(..., SmsBigIdentifier const *param_3, ...)`, 9818 `InitializeTable` passes its
  `param_3` as `param_4`) stores the table's identifier:
  9818 142081-142084 `*(undefined4 *)(lVar11 + 0x178) = *(undefined4 *)param_4;` ... `+0x184` (16 bytes);
  29574 63468-63471 same; 17134 72921-72922 `*(undefined8 *)(lVar2 + 0x180) = *param_3;` / `+0x188 = param_3[1]`.
  The same 16 bytes are the 0x10-byte key used for this table in the object-ID table: 9818 `CommitBoundSetUpdate`
  74795-74800 `local_198[0] = 0x10;` `local_60 = *(... + 0x178);` `uStack_58 = *(... + 0x180);` then
  `CmsVolume::GetObjectIdBTable(pCVar54)` and `PreallocateRedoRecord` on that table with that 16-byte key.

Layout of a 16-byte identifier (which half carries the number):
- `MsInitializeWellKnownObjectId(id, out)`: 9818 156836-156837 `*param_2 = 0;` / `param_2[1] = param_1;`;
  29574 207037-207038; 17134 550-551 (identical). A well-known id is written as {u64 0, u64 id}.
- 9818 `CmsObjectTable::GenerateIdentifier` 232988 `*(undefined8 *)param_2 = 0;` and 232994
  `*(longlong *)(param_2 + 8) = lVar2 + 1;` (lVar2 = the counter at `this + 0x18`, incremented under LOCK);
  29574 186970 / 186976 identical.
- 17134 `MsAllocateObjectId` 176019 `*(longlong *)(lVar1 + 0x40) = *(longlong *)(lVar1 + 0x40) + 1;` then copies
  the 16 bytes at objtable+0x38..0x47 out (176020-176023: `*param_2 = *(undefined4 *)(lVar1 + 0x38);` ...). The high
  half here is not forced to 0: it is whatever objtable+0x38 holds, which object-table init (2553-2560) loads from
  the object table's last key when that key's second u64 > 0x4ff, else sets {0, 0x500} (2575-2576).
- 9818 `InitializeForCreateIndex` 142037 `if (*(longlong *)(param_4 + 8) == 0xd)` and 142043
  `if (*(longlong *)(param_4 + 8) != 0x21)`: the small table numbers are tested in the second u64 (29574 63433/63439).

### 0.4 How the tree orders and finds rows (readers of all four words)

- 9818 `CmsRulesPARENT_CHILD_LINK::CompareKeys`: 271131 `uVar2 = *(ulonglong *)(... *param_2 + 8 ...)` /
  271132 `if (uVar2 < *puVar3) return 0;` compares words [0],[1] as unsigned 64-bit, in that order; then 271103
  `plVar1 = (longlong *)(*(longlong *)(*param_2 + 8) + 0x10);`, 271108-271110: if the search key's words [2],[3] are
  both 0 it returns 0; otherwise 271121-271124 compares words [2],[3] and returns 2 on full equality. On 17134 the
  same function is typed `_RTL_GENERIC_COMPARE_RESULTS` (122917-122975: 0 = less, 1 = greater, 2 = equal; 122951,
  122954 the zero test). 29574 335116-335144 same order ([0],[1] at 335136-335137, then +0x10 words at 335126-335127).
  So the key sorts as four unsigned u64 words in byte order: word 0 (R1) is the most significant, word 3 (R2) the least.
- 9818 `BinarySearchIndexGeneric<CmsRulesPARENT_CHILD_LINK>` 269500 `lVar5 = (ulonglong)*(ushort *)(lVar5 + 4) + lVar5;`
  (key located from the row's key offset), 269503 word compare, 269511 `(lVar5 + 0x10)` second half.
- 9818 `CmsRulesPARENT_CHILD_LINK::Match` 271972 `uVar7 = *(ushort *)(*param_2 + 4) & 8;`: with key flag 8, a
  16-byte half of the search key that is all zero is not compared (272000-272001, 272007-272008); non-zero halves
  are compared word by word (271977-271980 first half, 271989-271992 second half).
- 9818 `CmsObjectTable::CreateQueryChildrenCursor` 232715-232727: search key = {P[0], P[1], 0, 0}, length 0x20,
  flag 8 (`CONCAT26(uStack_32,0x800000020)`), i.e. "all rows whose first 16 bytes are P".
- 9818 `EnumerateQueryChildrenCursor` 232940-232941: after `CmsTable::Enumerate`, `uVar1 = *(local_70 + 0x18);`
  `*(undefined8 *)param_3 = *(undefined8 *)(local_70 + 0x10);` (and `param_3 + 8 = uVar1`), where local_70 is the
  `_CmsRow` value pointer (the same `_CmsRow` slot `AddParentChildLink` fills with `local_60`). It returns value
  bytes 0x10..0x1F (C) and nothing else. 17134 197611-197612, 29574 299917-299918 identical.
- Lookups that rebuild the full key {P, C}: 9818 `DeleteParentChildLink` 232835-232838 (key passed to
  `CmsTable::DeleteRow` 232840), `PreCowParentChildLink` 233561-233566 -> `PinRow` 233569 (key {param_4, param_3})
  and 233578-233582 -> `PinRow` 233586 (key {param_2, param_3}); at the call (74610) param_4 = SmsBindable+0x3b8,
  param_3 = SmsBindable+0x178, param_2 = the pointer at SmsBindable+0x3c8.

---

## R1: value bytes 0x00..0x07

(a) Width and type. 8 bytes, little-endian. The writer moves it as one `undefined8` taken from bytes 0..7 of the
16-byte `SmsBigIdentifier` P (9818 232534, 17134 2391, 29574 299526). Every reader that touches it reads it as an
unsigned 64-bit word (`ulonglong`) and only as the first (most significant) word of the 32-byte key
(CompareKeys 271131-271132; BinarySearchIndexGeneric 269503; Match 271978-271980). No reader returns it:
`EnumerateQueryChildrenCursor` returns only value +0x10..0x1F.

(b) Writers and readers found.

Writers (the chain that ends in R1):
- 9818 `AddParentChildLink` 232534 `local_58 = *(undefined8 *)param_2;` (17134 2391, 29574 299526).
- P = SmsBindable+0x3b8 (9818 74619-74620; 29574 49434-49435) / +0x3a0 (17134 65034), copied from +0x188
  (9818 25358; 29574 196423) / +0x190 (17134 82641), which `SetParentObjectId` writes from its argument
  (9818 7192 `*(undefined8 *)(lVar1 + 0x188) = *(undefined8 *)param_2;`; 29574 162556; 17134 75142).
- What callers put in P's first u64 (9818):
  - `RefsSetRenameInfo` 408477 `local_60 = 0;`, 408481-408482 `local_f0 = *(...(this + 0x88) + 0x58) + 0x100);`,
    408486 `local_58 = local_f0;`, 408485 `puVar41 = &local_60;`, 408488 `MsSetDurableTableObjectParentId(uVar9,uVar43,puVar41,0);`
    -> P = {0, u64 at +0x100 of the target directory's FCB data}.
  - `OpenFileSystemFile` 467453 `local_2c8 = (_UNICODE_STRING *)0x0;`, 467495 `local_2c0 = uStack_2a0;`,
    467498 `pp_Var27 = &local_2c8;`, 467500 `MsSetDurableTableObjectParentId(uVar4,uVar16,pp_Var27,1);` -> P = {0, ...}.
  - `RefsUpdateFcbInfoFromDisk` 473499 `local_240 = (_FCB *)0x0;`, 473501-473502 `UnpackLinkAttribute(..., &local_238)`,
    473504 `p_Var29 = (_FCB *)&local_240;`, 473505 `MsSetDurableTableObjectParentId(...)` -> P = {0, ...}.
  - `MsSetDurableTableObjectParentId` 7092 is a direct call to `SetParentObjectId`.
  - Replay: `CmsLogRedoQueue::RedoSetParentId` 9818 254398-254402 copies the logged 16 bytes into +0x188 and calls
    `SetParentObjectId` with the logged identifier; `PerformRedo` opcode 0x1D path 252416. These carry whatever
    16 bytes were logged (the logged data is `SetParentObjectId`'s argument: 7148 `local_38[0] = 0x10;`, 7159 `local_30 = param_2;`,
    7164 `CmsTxMemLog::AddRedoRecord`).
- Identifier sources whose first u64 is written explicitly: `GenerateIdentifier` 9818 232988 / 29574 186970
  `*(undefined8 *)param_2 = 0;`; `MsInitializeWellKnownObjectId` 9818 156836 / 29574 207037 / 17134 550
  `*param_2 = 0;`; 9818 `RefsAllocateObjectId` 191961-191962 stores `*(undefined8 *)param_2 = 0;` /
  `*(undefined8 *)(param_2 + 8) = uStack_10;` into the file reference after `MsAllocateObjectId`. On 17134 `MsAllocateObjectId` (176023) copies the high half from
  objtable+0x38 instead of writing 0 (see 0.3).

Readers:
- Ordering/search: CompareKeys (9818 271131-271132; 17134 122917-122975; 29574 335136-335137), BinarySearchIndexGeneric
  (9818 269500-269503), Match (9818 271977-271980, and 272007-272008 where an all-zero half is skipped under flag 8).
- Lookups that put P[0] into a search key: 9818 `CreateQueryChildrenCursor` 232715/232722 (`uVar1 = *(undefined8 *)param_1;`
  -> `*(pCVar4 + 0xf8) = uVar1;`), `DeleteParentChildLink` 232835, `PreCowParentChildLink` 233565 and 233581.
  What callers put there: 9818 `RefsSalvageOpenSubdirsUsingParentChildTable` 178107 `local_40 = 0;` with 178108
  `local_38 = *(...(param_2 + 0x88) + 0x58) + 0x100);` -> parent search key {0, directory number}; 17134 169276
  `local_40 = 0;` / 169277; 29574 249393 `local_38 = (_LCB *)0x0;` / 249394.
- No code was found that reads R1 alone or interprets it apart from the 16-byte identifier it belongs to.

(c) The 9 rows (value +0x00 = row +0x10):

| row | vol | R1 (value +0x00, u64) | value +0x08 (rest of P) |
|-----|-----|------------------------|-------------------------|
| 1 | 1 | 0x0 | 0x600 |
| 2 | 1 | 0x0 | 0x704 |
| 3 | 1 | 0x0 | 0x702 |
| 4 | 2 | 0x0 | 0x788 |
| 5 | 2 | 0x0 | 0x81a |
| 6 | 2 | 0x0 | 0x803 |
| 7 | 3 | 0x0 | 0x11e64 |
| 8 | 3 | 0x0 | 0x258f |
| 9 | 3 | 0x0 | 0x15771 |

R1 is 0 in 9 of 9 rows. This is consistent with the reading: on every writer path read on 9818/29574 the first u64
of P is written 0 (callers 408477, 467453, 473499; generators 232988/186970, 156836/207037), and the number sits in
the second u64(value +0x08), which is where the driver puts identifier numbers (156837, 232994) and where it tests
them (142037/142043). Row 1's value +0x08 = 0x600 is the number the driver tests in the second u64 of a file
reference at 9818 `RefsUpdateFcbInfoFromDisk` 473481 `if ((*(longlong *)(lVar4 + 0x100) == 0x600) && (*(longlong *)(lVar4 + 0xf8) == 0))`,
with the first u64 = 0 there too.

(d) What is not settled.
- No path was found that writes a non-zero R1 on 9818/29574, but `SetParentObjectId` and the redo replay accept any
  16 bytes, and not every caller of `InitializeTable`/`SetParentObjectId` was traced. On 17134 the high half of a newly
  allocated identifier is inherited from the object table's highest key (176023, 2557-2560), so a 17134-written R1 is
  0 only as long as that key's high half is 0. The bytes cannot tell which driver wrote these rows.
- The meaning of a non-zero value in this half is not given by any code read; the code only moves and compares it as
  part of the identifier.

Conclusion: R1 is an unsigned 64-bit field: the first 8 bytes (bytes 0..7) of the 16-byte parent identifier P that
`AddParentChildLink` copies into value +0x00..0x0F (build 17134 2391, 26100.9818 232534, Insider 29574 299526). P is
the identifier `SetParentObjectId` stored for the child table. The tree sorts on R1 first: it is the most significant
of the four u64 key words. Every 26100.9818 and Insider 29574 writer path read writes it as 0, and the identifier's
number goes in the following u64 (value +0x08). The 9 rows agree: R1 = 0 in 9 of 9. Not settled: no code read gives a
meaning to a non-zero R1, and on 17134 a new identifier's high half is inherited from the object table's highest key
rather than written as 0.

---

## R2: value bytes 0x18..0x1F

(a) Width and type. 8 bytes, little-endian. The writer moves it as one `undefined8` taken from bytes 8..15 of the
16-byte identifier C (9818 232533 `uStack_40 = *(undefined8 *)(param_3 + 8);`, 17134 2396, 29574 299525). Readers
treat it as an unsigned 64-bit word: the last (least significant) of the four key words (CompareKeys 271121;
Match 271990-271992). `EnumerateQueryChildrenCursor` hands it back as bytes 8..15 of the returned child identifier
(9818 232940 `uVar1 = *(undefined8 *)(local_70 + 0x18);` -> `param_3 + 8`; 17134 197611; 29574 299917).

(b) Writers and readers found.

Writers:
- `AddParentChildLink` 9818 232533 / 17134 2396 / 29574 299525.
- C = SmsBindable+0x178 (9818 74617 `pSVar57 = (SmsBigIdentifier *)(lVar10 + 0x178);`; 29574 49433) or +0x180
  (17134 65035). R2 therefore = SmsBindable+0x180..0x187 (9818/29574) or +0x188..0x18F (17134).
- That slot is written by `InitializeForCreateIndex` from the table's identifier argument: 9818 142083-142084
  `*(undefined4 *)(lVar11 + 0x180) = uVar4;` / `*(undefined4 *)(lVar11 + 0x184) = uVar5;` (uVar4/uVar5 =
  `*(param_4 + 8)`, `*(param_4 + 0xc)`); 29574 63470-63471; 17134 72922 `*(undefined8 *)(lVar2 + 0x188) = uVar4;`
  (uVar4 = `param_3[1]`).
- The same 16 bytes (+0x178/+0x180) are the table's 0x10-byte key in the object-ID table (9818 74795-74800, and
  74838-74839 / 74847 / 74856 for the 0x12 redo record on `GetObjectIdBTable`).
- Number source for a newly generated identifier: 9818 `GenerateIdentifier` 232994
  `*(longlong *)(param_2 + 8) = lVar2 + 1;` (counter at `this + 0x18`, incremented under LOCK); 29574 186976;
  17134 `MsAllocateObjectId` 176019 (`+0x40` incremented, then copied out as bytes 8..15).

Readers:
- Ordering/search: CompareKeys 9818 271121-271124, 17134 122951-122975, 29574 335126-335127; BinarySearchIndexGeneric
  9818 269511; Match 9818 271989-271992 (compared only when the search key's second half is non-zero, 272000-272001).
- Lookups that rebuild the key with C: 9818 `DeleteParentChildLink` 232838 `uStack_30 = *(undefined8 *)(param_3 + 8);`;
  `PreCowParentChildLink` 233562 and 233579 (`uStack_38 = *(undefined8 *)(param_3 + 8);` /
  `uStack_38 = *(undefined8 *)(pSVar4 + 8);`, pSVar4 = param_3), with param_3 = SmsBindable+0x178 at the call (74606, 74610).
- Consumer of the returned value: 9818 `RefsSalvageOpenSubdirsUsingParentChildTable` 178109-178114 creates the
  cursor for parent {0, this directory's number} and passes each returned C to `RefsSalvageOpenSubdirById`
  (178048-178049), which passes it to `RefsExecuteUnderOpenedDirectoryById`; there 174387 `uStack_10 = *(undefined8 *)(param_2 + 8);`,
  174388 `local_18 = 0;`, 174389 `RefsCreateFcb(0,*(undefined8 *)(param_1 + 0x40),&local_18,0x31,2,0,0,&param_5);`,
  174391 `RefsCreateScb(param_1,p_Var2,0xa0,&RefsFileNameIndex,0,(uchar *)0x0);` -> R2 becomes the second u64 of the
  file reference {0, R2} that is opened with a 0xA0 file-name-index SCB, i.e. opened as a directory. 17134 is the same
  shape: 165135 `uVar1 = *(undefined8 *)(param_2 + 8);`, 165138 `local_28 = 0;`, 165139 `uStack_20 = uVar1;`,
  `RefsCreateFcb(...,&local_28,...)` 165140. On 29574 both halves are passed: 209247 `local_48 = *(undefined8 *)param_2;`,
  209248 `local_40 = *(undefined8 *)(param_2 + 8);` into `RefsCreateFcb(param_1,&local_48,0x31,...)`, then
  `RefsCreateScb(...,0xa0,...)`.

(c) The 9 rows (value +0x18 = row +0x28):

| row | vol | value +0x10 (rest of C) | R2 (value +0x18, u64) | value +0x08 (P number) | R2 > P number |
|-----|-----|-------------------------|------------------------|------------------------|---------------|
| 1 | 1 | 0x0 | 0x702 | 0x600 | yes |
| 2 | 1 | 0x0 | 0x705 | 0x704 | yes |
| 3 | 1 | 0x0 | 0x703 | 0x702 | yes |
| 4 | 2 | 0x0 | 0x790 | 0x788 | yes |
| 5 | 2 | 0x0 | 0x874 | 0x81a | yes |
| 6 | 2 | 0x0 | 0x816 | 0x803 | yes |
| 7 | 3 | 0x0 | 0x11ea2 | 0x11e64 | yes |
| 8 | 3 | 0x0 | 0x3fd7 | 0x258f | yes |
| 9 | 3 | 0x0 | 0x15772 | 0x15771 | yes |

R2 is non-zero in 9 of 9 rows and the other half of C (value +0x10) is 0 in 9 of 9, the same {0, number} shape the
generators produce (232988/232994) and the shape the directory open builds (174387-174389: high half 0). On volume 1
row 3's R2 (0x703) is not row 1's R2 (0x702), but row 3's P number (0x702) equals row 1's R2: one table is the child in
row 1 and the parent in row 3. That is what the frame predicts (P and C are both table identifiers), and only this
pair of the 9 rows shows it. Every row has R2 greater than its own P number. That fits a counter that only increments
(232994), but the code does not require it, so this is an observation on 9 rows, not a rule.

(d) What is not settled.
- The code proves R2 is the low u64 of the child table's own identifier, as passed to `InitializeTable`/
  `InitializeForCreateIndex`. Not every `InitializeTable` caller was traced, so it is not shown here that every child
  identifier comes from `GenerateIdentifier`/`MsAllocateObjectId`.
- The only consumer of the enumerated child read here opens it as a directory (0xA0 file-name index). The insert path
  (9818 74580-74621) is gated on dirty-entry flag bits (`(uVar38 >> 9 & 1)`, 74604) whose setters were not decoded.
  So it is not shown from the code that only directory tables get a row, and the bytes cannot show it either.
- On 29574 the directory open uses both halves of C (209247-209248); on 9818 and 17134 only R2 is used and the high
  half is replaced by 0 (174388, 165138). A non-zero value +0x10 would therefore be treated differently by build. All
  9 rows hold 0 there.

Conclusion: R2 is an unsigned 64-bit field: bytes 8..15 of the 16-byte child identifier C that `AddParentChildLink`
copies into value +0x10..0x1F (build 17134 2396, 26100.9818 232533, Insider 29574 299525). C is the child table's own
identifier: the 16 bytes `InitializeForCreateIndex` stores at SmsBindable+0x178 (+0x180 on 17134), which are also that
table's key in the object-ID table. It carries the identifier's number: generators write the number into this half
(26100.9818 232994, Insider 29574 186976; 17134 176019). It is the least significant of the four key words. When the
parent-child table is enumerated by parent, R2 is returned as the child's number. On 26100.9818 and 17134 the salvage
path opens the directory {0, R2} from it; on Insider 29574 it opens {value +0x10, R2}. The 9 rows agree: R2 is non-zero
in 9 of 9, its high half is 0 in 9 of 9, and on volume 1 one row's R2 (0x702) appears as another row's parent number.
Not settled: whether every child is a directory, and whether every child identifier comes from the counter.

End (UTC): Sun Nov 29 06:40:20 UTC 2026
