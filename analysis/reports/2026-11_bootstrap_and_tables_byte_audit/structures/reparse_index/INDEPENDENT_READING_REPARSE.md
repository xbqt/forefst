Start (UTC): Sun Nov 29 07:17:28 UTC 2026

# Independent second reading: reparse index tables 0x540 / 0x541 (refs.sys code only)

Scope: decompilations and driver binaries only; no disk image was opened, no tool was run on an image, and none of
the excluded files (master C.8, reparse_points.md, FS_REPS_* / FS_OTBL_RA_005, the lead's audit folder) were read.

Citation keys (all under ):
- `X/<Func>/<build>.c:L` = analysis/reports/v1.14.2/driver_export/reparse_index/<Func>/<build>.c
- `D10:L` = analysis/static/decompiled/win10_e38fe4ac/refs_win10.decomp.c (17134)
- `D18:L` = analysis/static/decompiled/win11_26100_9818_7113ffc2/refs.decomp.c (26100.9818)
- `D74:L` = analysis/static/decompiled/win11_26100_9974_73f09013/refs.decomp.c (26100.9974, no symbols)
- `DI:L` = analysis/static/decompiled/insider_67a922ae/winsider-refs.decomp.c (29574)
- `B10`, `B18`, `B74`, `BI`, `BI59`, `BI83`, `B72` = analysis/static/binaries/{refs_win10.sys, win11_26100_9818/refs.sys,
  win11_26100_9974/refs.sys, insider/winsider-refs.sys, insider_29659/refs.sys, insider_29683/refs.sys,
  win11_26100_8972/refs.sys}; `@VA` = virtual address read from the PE (stdlib struct parse) or radare2 disassembly.
- READ = I read the line/bytes. INFERRED = my interpretation.

Row-descriptor layout used below (READ from the 0x20-byte stride and field use): `+0` u32 key length, `+4` u16 key
flags, `+8` key pointer, `+0x10` u32 value length, `+0x18` value pointer. Stride 0x20: B10@0x1c0010cad (`shl r8,5`),
B10@0x1c00b6e48; key ptr at +8 / value len at +0x10 / value ptr at +0x18 read by D18:9846,9861,9869 (AddToIndex).

## Q1. The stored row

Key = 24 bytes (`0x18`), value = length 0, pointer NULL, on every build read.

| Key bytes | 17134 | 26100.9818 (and .8115-.9974) | 29574 / 29659 / 29683 |
|---|---|---|---|
| +0x00 u32 | constant `0x80000001` (low u16 = 0x0001, high u16 = 0x8000) | same | same |
| +0x04 u32 | `param_5` = reparse tag | `param_5` = tag | `param_5` = tag |
| +0x08 u64 | `FCB+0x08` | `*(FCB+0x58)+0xF8` | `*(FCB+0x58)+0xF8` |
| +0x10 u64 | `FCB+0x10` | `*(FCB+0x58)+0x100` | `*(FCB+0x58)+0x100` |

- 17134, READ: X/RefsCreateReparsePointInternal/17134.c:37 (`local_48 = FCB+0x10`), :39 (`local_50 = FCB+8`), :41
  (`local_58 = CONCAT44(param_5,0x80000001)`), :40 (key ptr), :42 (key len 0x18), :43-44 (value ptr 0, value len 0),
  :46 `MsInsertRows(...,row,0x32,0)`. Row +4 is not set (local_78[1] untouched). Delete builds the same key with the
  tag argument: X/RefsDeleteReparsePointInternal/17134.c:38-46.
- 26100.9818, READ: X/RefsCreateReparsePointInternal/26100.9818.c:41-50 (0x80000001, param_5, +0x100, +0xF8, key ptr,
  value-len dword 0, key flags u16 cleared `uStack_94 & 0xffff0000`, value ptr 0, key len 0x18), :53-54
  `MsInsertRow(txn, VCB+0xB8, row, 0x32)`. Delete: X/RefsDeleteReparsePointInternal/26100.9818.c:43-60. The other 26100
  builds share the normalised text (IDENTITY loose group b for 8115-9818); 9974 builds the identical key
  (X/RefsCreateReparsePointInternal/26100.9974.c:38-55, X/RefsDeleteReparsePointInternal/26100.9974.c:36-56). READ.
- Insider, READ: X/RefsCreateReparsePointInternal/29574.c:41-53 (same as 29659.c and 29683.c:41-53); delete
  X/RefsDeleteReparsePointInternal/29574.c:37-49. Difference in the descriptor only: 29574/29659/29683 store `param_5` in
  the row descriptor's `+0x14` dword (:49), 26100 leaves it uninitialised stack (`uStack_84`,
  X/RefsCreateReparsePointInternal/26100.9818.c:46). CmsBPlusTable::AddToIndex reads +0x10 and +0x18 (D18:9846-10005);
  I found no read of +0x14 in D18:9676-10900. INFERRED: no stored byte depends on it.
- Source of the tag: 17134 `iVar1 = *(int*)param_6` = first u32 of the REPARSE_DATA_BUFFER, passed as create's 5th arg
  (X/RefsSetReparsePointInternal/17134.c:78,327-329); 26100.9818 `uVar19 = *(ulong*)param_6` (…/26100.9818.c:84,352);
  29574 `uVar16 = *(ulong*)param_9` (…/29574.c:71,309). The delete paths pass the FCB's cached tag: 17134 `FCB+0xA4`
  (D10:175226-175228, 175410-175411, 290599-290600, 316182-316184), 26100/Insider `FCB+0x9C`
  (X/RefsRemoveReparsePoint/26100.9818.c:38, D18:66750, 191552, 435355-435356). Create sets that cache: 17134
  `FCB+0xA4 = param_5`, `FCB+0xA0 |= 0x400` (X/RefsCreateReparsePointInternal/17134.c:78-79); 26100/Insider
  `FCB+0x9C = param_5`, `FCB+0x98 |= 0x400` (…/26100.9818.c:96-97). READ.
- Source of +0x08/+0x10: FileInternalInformation returns `RefsPackFileId(FCB+8)` on 17134 (D10:259886-259889, FCB =
  SCB+0x78) and `RefsPackFileId(*(FCB+0x58)+0xF8)` on 26100 (D18:489151-489160). READ. So both halves are the file's
  16-byte `_REFS_FILE_REFERENCE` (the one Windows reports as the file id). INFERRED naming: first u64 = id within its
  directory, second u64 = directory table id: the reparse-index file itself is opened as {0x400, 0x521} on 26100
  (X/InitializeReparseIndexTable/26100.9818.c:38-41; D18:428243-428248) and {0x400, 0x520} on 17134
  (X/InitializeReparseIndexTable/17134.c:66-67); D18:131393 and 140050-140056 treat `+0xF8 == 0 && +0x100 != 0` as a
  separate case and compare `+0x100` with the parent's `+0x100`.
- Bytes on disk: the key bytes are copied opaquely by the generic B+-tree insert (CmsBPlusTable::AddToIndex ->
  InsertSimple / InsertWithBucketSplit; D10:71305, 71484; D18:9676 ff.). Nothing reparse-specific edits them.
  INFERRED.

## Q2. Readers of the stored row

1. RefsGetFirstReparseInfo / RefsGetNextReparseInfo: copy the first 24 key bytes of the enumerated row into a
   `_REFS_REPARSE_INDEX_KEY_V0` (READ: X/RefsGetFirstReparseInfo/26100.9818.c:50-51,70-75; …/RefsGetNextReparseInfo/
   26100.9818.c:52,67-72; 17134 …/RefsGetFirstReparseInfo/17134.c:90-96,125-127, …/RefsGetNextReparseInfo/17134.c:83,
   126-128). 17134 starts the cursor from a 24-byte all-zero key (…/RefsGetFirstReparseInfo/17134.c:54-57,74-76);
   26100 uses MsCreateMatchAllCursorInPlace (…/26100.9818.c:45). They read only the key (row+8), never the value.
2. RefsQueryViewIndex (FileInformationClass 0x21 = FileReparsePointInformation, only on the reparse-index file:
   D18:399524,399537; D10:275703,275726) emits 16-byte entries: `+8` = key bytes +4..+7 (tag), `+0` =
   `RefsPackFileId(key+8..+0x17)` (READ D18:399568-399582; D10:275743-275747). Key bytes +0..+3 are not emitted.
   Packing differs: 17134 puts the nibble length of ref[1] in bits 60-63, `ref[0] << 4*len | ref[1]`, all-ones if
   >= 16 nibbles (D10:117436-117449); 26100 returns 0 if ref[1] == 0, else `ref[1] | shift<<58 | ref[0]<<shift`
   (D18:104335-104348). READ.
3. The comparator (Q3) reads the u16 at +0, bit 15 of the u16 at +2, and +4..+0x17.
4. Repair copies rows wholesale: TriageInsertFromBackup enumerates the healthy table and InsertRow's each row into
   the damaged one (D18:224786, 224804). READ. KEY_PAIR::VerifyKeys exists in the rule vtable (B18 rule 9 slot 3 =
   0x1400600b0, D18:83995) - not read in detail.
5. The other `0x540` constant in the driver (InitializeVerifyBlock, D10:268372; D18:486507; DI:496017) is an 8-byte
   key looked up in a different table (VCB+0x60 on 17134, VCB+0x68 on 26100), not a read of these tables. READ.

Written but never read: the low 15 bits of the u16 at key +2 (written as 0). No reader found uses them; the
comparator tests only bit 15 (D10:111845; D18:45425; DI:101683), and the enumeration callers skip bytes +0..+3.
The u16 at +0 (= 1) is read only by the comparator, where it is always equal for this table. Searched: all callers of
RefsGetFirst/NextReparseInfo (only RefsQueryViewIndex, D18:399549-399555, D10:275735-275738), and all
MsInsertRow/MsDeleteRow/MsFindRow/MsPinRow/MsEnumerate/MsUpdateTree calls whose table argument is `…+0xB8)` in D18
and DI (only the create/delete/flush/enumerate functions). READ.

## Q3. Order of the rows

Schema: both tables are created with schema id `0x160` (READ: X/InitializeReparseIndexTable/17134.c:48,60;
…/26100.9818.c:49,62; …/29574.c:37,50; 29683.c:37,50).

Selector (property-def `+4`, the key-type enum) and flags (`+0x2C`):
- 17134: `InitializeSchema(vol,0x160,9,0,pagesize,0xc0,0,…,0)` (D10:125737) -> `+4 = 9`, `+0x2C = 0`
  (layout D10:125782-125796). Expressions take `+4` unless `+0x2C & 1` (then 7 = META) (D10:107875-107881).
  GetKeyRules(<0xD) indexes `KeyRuleTables` (D10:107903-107905); entry 9 = `CmsRulesKEY_PAIR` (D10:115769,115773).
  Comparator `CmsRulesKEY_PAIR::CompareKeys` @1c0060780 (D10:111805). READ.
- 26100.9818: static `RefsSchemaSet` (PDB symbol @0x1402086d0, .data, 16 entries of 0x38 to RefsEnableDirtyRemount
  @0x140208a50; loop D18:168249-168273). Entry @0x140208a18 = `38 9 1 0 160 0 0 c0 0 2 8 0 1 4b` (u32s) -> type 9,
  flags 0. RegisterSchema: type = `+4` unless `+0x2C & 4` (0xB); `+0x2C & 1` swaps in META (0x13 for 9)
  (D18:154963-154973). GetKeyRulesInternal: `DAT_1401cd370[type]`, type < 0x15 (D18:101627-101628). B18 .rdata
  `[9]` = object 0x1401cf3e0 -> vtable 0x1401cde00 -> slot 1 = 0x140034bd0 =
  `` `anonymous_namespace'::CmsRulesKEY_PAIR::CompareKeys `` (D18:45379); slot 2 = KEY_PAIR::BinarySearchIndex
  0x140060940 (D18:84454). READ. 26100.8972: entry @0x140206a18 identical, rule [9] -> 0x140034bd0 KEY_PAIR (READ
  B72). 26100.9974 (no symbols): entry bytes found once at file offset 0x208a18, same values; rule table
  0x1401cd370 (GetKeyRulesInternal @0x140075280 `cmp cx,0x15`), [9] slot 1 = 0x140034bd0, 746 bytes as in 9818
  (READ B74); INFERRED same comparator.
- 29574: schema table @0x140203760 (.rdata; `lea rbx` at BI@0x1400f3e66, loop DI:242141-242143), entry @0x140203aa8
  same values. RegisterSchema DI:118236-118259 (same rules). GetKeyRulesInternal `DAT_1401fe350[type]`
  (DI:153206-153207); [9] = 0x140200a50 -> vtable 0x1401fef00 -> slot 1 = 0x140061020 = CmsRulesKEY_PAIR::CompareKeys
  (DI:101636). READ. 29659 entry @0x140225bd8, rule [9] -> 0x14009e630 KEY_PAIR::CompareKeys; 29683 entry
  @0x14021aa48, rule [9] -> 0x140086c70 KEY_PAIR::CompareKeys (READ BI59/BI83 + their index files).

How KEY_PAIR orders two keys A (search) and B (entry); returns 0 = A<B, 1 = A>B, 2 = equal:
1. u16 at +0, unsigned, compared first (D10:111838-111840; D18:45415-45419; DI:101673-101677). Always 1 here.
2. Bit 15 of B's u16 at +2 decides the collation of the rest (D10:111845; D18:45425; DI:101683; BinarySearchIndex
   tests the node entry's key, D18:84512,84525,84693). Set (0x8000 in this table) -> binary blob compare of bytes
   +4..len-1; clear -> UTF-16 compare through the upcase table, then an exact pass (D10:111855-111908;
   D18:45425-45489). The other 15 bits of that u16 are never compared.
3. Binary compare (CollateBinaryBlobs; D10:111851 -> D10:112002-112035; D18 inline 45499-45535 and D18:84796-84827;
   DI:101729-101760): `min(lenA-4, lenB-4) / 4` little-endian **u32** words compared unsigned in address order, then
   the remainder, then the shorter key sorts first; equal length and bytes = 2.
   For this table (24-byte keys, 20-byte payload = 5 words) the order is: u32 +4 (tag), u32 +8, u32 +0xC, u32 +0x10,
   u32 +0x14. INFERRED consequence: each u64 is compared low dword first, so it is NOT numeric u64 order once a value
   exceeds 2^32 (e.g. 0x1_00000000 sorts below 0x0_00000002 in that field).
4. Search-key modifiers (not stored bytes): 17134 expression flag 4 with a 0xFFFF first u16 (D10:111836-111837);
   26100/Insider key flags at `_CmsKey+4` bits 0x8/0x10/0x20 (D18:45411-45414,45426,45477). The create/delete keys
   set these flags to 0 (Q1).

## Q4. The two tables

- Creation/open: `MsInitializeWellKnownObjectId(0x540)` and `(0x541)` into a 2-entry 16-byte id array
  (X/InitializeReparseIndexTable/17134.c:39-41; …/26100.9818.c:44-45; DI:531075-531076), then
  MsCreateDurableFailoverTableObject (schema 0x160): one CmsBPlusTable per id (ProduceBTableObject, D10:13761; 26100
  X/MsCreateDurableFailoverTableObject/26100.9818.c:155-157), AddTable in order -> 0x540 at `+0x20`/id `+0x40`, 0x541
  at `+0x28`/id `+0x50` (D10:59963-59973; D18:155764 ff.), then InitializeTables(WithCaching). Disposition: open first
  (17134 `2` = read object record, `0` = allocate LCNs: X/MsCreateDurableFailoverTableObject/17134.c:98,139-190;
  26100 `2` open, `1` create: …/26100.9818.c:89-92,133-151). READ.
- InitializeTables: both opened -> main (`+0x30`) = 0x540 table; neither -> 0xC0000808 +
  NotifyUnrecoverableMetadata; one -> main = the good one, `+0x38` = the bad one (flag |= 8 on 26100, |= 0x20000000
  on 17134) and, unless volume flags forbid (26100 `+0xD34 & 2` or `& 0xA00`; 17134 `+0xB5C` bits 1/31/9),
  TriageReviveFromBackup rebuilds it, after which main = 0x540 again (D18:58761-58817; D10:60053-60075). A table
  counts as bad when InitializeTable returns 0xC00001A8 or the table carries flag 0x10; any other error fails the
  open (D18:126948-126962). READ.
- Row changes: 26100 AddToIndex / DeleteFromIndex run with op 0x101 (EmsPerformOnBoth) / 0x200010101
  (…EndCompoundOperation) (D18:150093, 224483; op constants READ from B18 .rdata EmsPerformOnMain 0x1,
  EmsPerformOnBackup 0x100, EmsPerformOnBoth 0x101 @0x1401cfce8/0x1401d0200/0x1401cfcf0). InvokeTableMethodInternal
  calls the method on main (`+0x30`, D18:58333), then on `+0x28` (0x541, D18:58262); status = main's unless main >= 0
  and (second < 0, or main == 0 and they differ) (D18:58255-58258). 17134: op 3 = both for AddToIndex
  (D10:60306) and DeleteFromIndex (D10:220054); dispatcher main D10:60638-60661, second table `+0x28` D10:60663-60674,
  same status merge D10:60677-60679. Each underlying CmsBPlusTable logs its own redo record (insert opcode 1 D10:71172,
  D18:10597; delete opcode 2 D10:70763, D18:20301). READ; INFERRED that the log therefore holds one record per table.
- Which one is read: enumeration uses op 1 = main only (D18:58080-58081; 17134 D10:59814); PinInIndex uses 1 unless
  the pin flags ask for both (D18:57999-58003). Main is 0x540 unless failover moved it. READ.
- One table unreadable during an operation (method returns 0xC00001A8): under the exclusive lock the driver repairs
  the damaged table from the other (TriageRepairFromBackup: TriageCorruptChild D18:58585, TriageInsertFromBackup
  D18:58602, else TriageReviveFromBackup D18:58632; call D18:58452), resets main = 0x540 (D18:58486) and retries; when
  the volume forbids repair it calls TriageWontFix and switches main to the other table, marking the failed one bad
  (D18:58351-58370, 58492-58514; cold fragment D18:377327 ff.). READ (control flow partly reconstructed from
  split code; INFERRED in detail).

## Q5. Insert, delete, duplicates, tag change, other writers

- Insert: only RefsCreateReparsePointInternal, called from RefsSetReparsePointInternal when the file has no 0xC0
  attribute (17134 X/RefsSetReparsePointInternal/17134.c:327; 26100 …/26100.9818.c:298,352; 29574 …/29574.c:309), and
  only if VCB+0x30 (index SCB) is set (X/RefsCreateReparsePointInternal/17134.c:35; …/26100.9818.c:39). The index row
  is inserted before the 0xC0 attribute is created (…/17134.c:46 then 64; …/26100.9818.c:53 then 80). READ.
- Delete: RefsDeleteReparsePointInternal, from FSCTL delete (RefsDeleteReparsePoint D10:316182, D18:435355,
  DI:537092), RefsRemoveReparsePoint (overwrite/supersede: D10:290244/290599, D18:395512/395806, DI:600951/503881),
  file deletion (DeleteFileOnDisk D10:175411, D18:191552, DI:167668) and directory deletion (DeleteDirectoryOnDisk
  D10:175228; PrepareToDeleteDirectoryOnDisk D18:66750, DI:163207), and on Insider the tag change below. READ.
  A negative status raises (X/RefsDeleteReparsePointInternal/17134.c:48-60; …/26100.9818.c:61-75). On 17134
  MsDeleteRows returns the last DeleteRow status, so an absent key returns 0xC0000034 and raises
  (B10@0x1c00b6e40-0x1c00b6e93: 0xC0000034 continues the loop, eax is returned unchanged). READ. 26100 absent-key
  status not traced.
- Same key already present: 17134 CmsBPlusTable::AddToIndex returns 0x40000000 (D10:71203-71205), no row and no
  count change, and drops the redo record already logged (D10:71550-71553); MsInsertRows passes eax through
  (B10@0x1c0010cd2-0x1c0010ce5); RefsCreateReparsePointInternal raises only on < 0 (…/17134.c:47) -> silently no-op.
  26100/Insider: AddToIndex returns 0xC0000035 (D18:9884-9886); RefsCreateReparsePointInternal then MsDeleteRow's
  the same key and retries until the insert stops colliding or the delete fails
  (X/RefsCreateReparsePointInternal/26100.9818.c:51-62; …/29574.c:55-64). READ.
- Tag change: 17134 and 26100 refuse a different tag on a file that already has a reparse point with 0xC0000277
  (X/RefsSetReparsePointInternal/17134.c:391-403; …/26100.9818.c:393-403); same tag -> attribute updated in place,
  index untouched (…/26100.9818.c:453). Insider 29574/29659/29683: with an expected-tag argument (`param_5`, path
  shared with IOCTL 0x9040C) that matches the stored tag (and GUID for non-Microsoft tags), a different new tag
  deletes the old row (old tag) and inserts the new one (X/RefsSetReparsePointInternal/29574.c:397-475,503;
  29659.c:474-476; 29683.c:451-453); otherwise 0xC0000277. READ.
- Redo/log replay: generic B+-tree redo. 17134 RedoInsertRow -> table vtable +0xB8 (AddToIndex, flags 0x5A)
  (D10:217526-217575); RedoDeleteRow -> vtable +0xC0 (DeleteFromIndex -> DeleteFromIndexInternal) (D10:217062-217095,
  70302-70314). READ. 26100/Insider redo handlers not read.
- Mount/format: InitializeReparseIndexTable opens; on 0xC0000034 it creates the empty pair only if its third
  argument is set (X/InitializeReparseIndexTable/17134.c:49-60; …/26100.9818.c:54-66). That argument is bit 2 of a
  mount-flags word on 17134 (D10:266010-266012,266103), Insider (DI:590951-590952,591092) and 26100.9974
  (D74:407175-407178,407276,407320). The 26100.8115-.9818 decompilations print a literal `0` (D18:429296), but the
  machine code passes BL = `([rsp+0xbc] >> 2) & r13b` (B18@0x14028fc0e-0x14028fc1d, 0x14028ff72, 0x140290060
  `mov r8b,bl`, call @0x140290069; the 12 bytes before the call are identical in B74). READ; INFERRED that 9818 behaves
  like 9974 (decompiler artifact, not a build difference). No rows are written at mount. The ≤3.7 mount path
  CreateDownlevelDegenerateMetadataObjects creates the reparse-index *file* {0x400,0x521} with its 0xB0 attribute
  (D18:428243-428255,428340), not rows of 0x540/0x541. READ.
- Repair: TriageInsertFromBackup copies rows (D18:224786,224804); TriageReviveFromBackup builds a replacement table
  object and dooms the old (D18:225035,225068,225088). READ.
- Searched, not found: any other function inserting/deleting/updating rows of the VCB+0xB8 table (D18, DI pattern
  search in Q2); MsUpdateFailoverTableRow callers use VCB+0x68 (volume info: D18:133991-133992, 449657-449658), not
  the reparse pair. RefsFlushReparseIndex only calls MsUpdateTree on VCB+0xB8 (X/RefsFlushReparseIndex/26100.9818.c:
  19,30). READ.

## Q6. Root total-row counter one higher than the leaf rows (17134)

Yes, the code shows a path. READ:
- 17134 keeps the count in memory at `CmsBPlusTable+0x38`: loaded from the root descriptor `+0x20` at open
  (CmsBPlusTable::CreateIndex D10:73243, schema ids checked at D10:73234-73235), +1 per successful insert
  (AddToIndex D10:71546), copied to the dirty-table entry `+0x20` (CopyStateToTreeUpdateGenAndAcquireGeometryLock
  D10:82620) and written to root `+0x20` (ChecksumWritePlanRoot D10:76049, and page+0x70 = root+0x20 from table
  `+0x38` at D10:76089-76090).
- CmsBPlusTable::DeleteFromIndexInternal (D10:70779-70790): for a found row it does `old = cnt; cnt -= 1;` and then
  `if (old < 2) cnt += 1;`. The undo of an insert does the same (DeleteSimpleForUndo D10:192534-192547, used by
  AbortUndoRecords cases 4/0x1A D10:120565-120568). So deleting the last row when the count is 1 removes the leaf
  entry and leaves the count at 1. Redo of a delete goes through the same function (Q5).
- 26100 (all builds .8115-.9974) and Insider floor at 0 instead: `if (old - 1 < 0) cnt += 1` (CmsBPlusTable::
  DeleteFromIndex D18:20326-20335; DeleteSimpleForUndo D18:221970-221980; DI:72306, DI:213185-213195; same pattern
  in 26100.8115/.8521/.8972/.9444/.9549/.9711 and D74:18708).
- INFERRED: a 17134-written table whose rows were all deleted (e.g. the only reparse point removed, or its file
  deleted) keeps count = 1 with 0 leaf rows; later inserts keep the +1 offset, and later 26100 deletes cannot remove
  it (they floor at 0 only when the count itself goes negative). Each of the two tables has its own counter and
  the failover delete runs on both, so both would show it. No 17134 path was found that adds a leaf row without
  counting it: the duplicate insert (0x40000000) changes neither (Q5).

## Q7. Build differences affecting a stored byte, its reading or its order

1. Delete counter floor: 17134 floors at 1, 26100/Insider at 0 (Q6). Affects the root `+0x20` value only.
2. Duplicate-key insert: 17134 no-op success (0x40000000); 26100/Insider delete-and-retry on 0xC0000035 (Q5).
3. Tag change: only Insider 29574/29659/29683 re-key a row (delete old tag + insert new); 17134/26100 refuse.
4. Collation tail (not reached by this table's 20-byte payload): 17134 compares the 1-3 leftover bytes one at a time
   (D10:112016-112029); 26100/Insider load up to 4 leftover bytes into a zero-padded LE u32 (D18:84813-84822).
5. Search-time modifiers differ (17134 expression flag 4 / 0xFFFF marker; 26100+ key flags 8/0x10/0x20 / 0 marker);
   no stored byte involved.
6. FCB source offsets differ (17134 FCB+8/+0x10; 26100+ *(FCB+0x58)+0xF8/+0x100) for the same file reference; the
   user-visible packed id format differs (Q2.2). Reparse-index file reference {0x400,0x520} on 17134 vs
   {0x400,0x521} on 26100 (file, not row).
7. Not differences: key layout, lengths, schema id 0x160, key type 9 / flags 0, KEY_PAIR binary order, two-table
   dispatch; 26100.8115-.9818 vs .9974 create argument (decompiler artifact, Q5).

## Notes for the lead

- Shared scratchpad: at ~07:19-07:20 UTC I wrote `pe.py` and `pdb9818.txt` in the top level of the session
  scratchpad; files with those names were rewritten at 07:24 by another process. If those names were yours, my
  writes may have replaced earlier versions. My helpers now live in `scratchpad/sr2_reparse_secondreader/`.
- RegisterSchema/Insider and failover cold fragments were read only as far as cited; 26100 redo handlers and the
  26100 absent-key delete status were not read.

End (UTC): Sun Nov 29 07:45:53 UTC 2026
