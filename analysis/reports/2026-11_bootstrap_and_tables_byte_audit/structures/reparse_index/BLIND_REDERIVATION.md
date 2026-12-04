Start (UTC): Sun Nov 29 07:21:52 UTC 2026

# Blind re-derivation: table of object 0x540, row bytes 0x10..0x13 (R1) and 0x20..0x27 (R2)

Inputs used: `BLIND_BYTES_FULL.txt` (6 rows, volumes 2 and 3) and the refs.sys decompilations / binaries under
`analysis/static/`. No image, register, errata, docs or tool was opened.

Citation keys: **W11** = `decompiled/win11_26100_9818_7113ffc2/refs.decomp.c` (26100.9818); **W10** =
`decompiled/win10_e38fe4ac/refs_win10.decomp.c` (17134); **INS** = `decompiled/insider_67a922ae/winsider-refs.decomp.c`
(29574). **READ** = I read the line or bytes. **INFERRED** = my interpretation.

## Answer in brief

- **R1 (row 0x10..0x13) = key bytes 0..3 = the constant 0x80000001.** It is the KEY_PAIR key header: u16 key type
  `0x0001` at key+0 and u16 `0x8000` at key+2, whose bit 15 tells the comparator to collate the rest of the key as
  binary u32 words, not as an upcased Unicode name. The only writers are `RefsCreateReparsePointInternal` (insert) and
  `RefsDeleteReparsePointInternal` (delete key), both on all three builds. No reader returns it to anyone. The B+-tree
  key rules read it to order rows (by type first) and to pick the collation. All 6 rows hold `01 00 00 80`.
- **R2 (row 0x20..0x27) = key bytes 0x10..0x17 = the upper u64 (`+8`) of the file's 128-bit `_REFS_FILE_REFERENCE`.**
  That is the object id of the directory table the file belongs to. For a directory, whose reference is
  `{0, own id}`, it is the directory's own object id. It is copied from the FCB's file reference (W11: nonpaged FCB
  `+0x100`; W10: FCB `+0x10`). `FileReparsePointInformation` returns it, packed with key+8 by `RefsPackFileId` into
  the 64-bit FileReference given to the user. It is also the last sort component of the key. Values on the rows:
  0x702, 0x702, 0x702 (volume 2) and 0x9477, 0x7b5c, 0x9484 (volume 3).

## (a) Where R1 and R2 sit in the row

Row header, as the B+-tree insert writes it: `CmsBPlusTable::InsertSimple`, W11:10770-10793. READ:
- `+0x00` u32 = whole entry size = round8(value length) + 0x10 + round8(key length) (W11:10771).
- `+0x04` u16 = key offset = 0x10 (W11:10770).
- `+0x06` u16 = key length, from `_CmsRow+0` (W11:10772).
- `+0x08` = 0x100000 as a u32: u16 flags = 0 and u16 `+0x0A` = 0x10, then `+0x0A` is overwritten with value offset =
  round8(key length) + 0x10 (W11:10773, 10789).
- `+0x0C` u32 = value length, from `_CmsRow+0x10` (W11:10774).
- The key is copied to `+0x10` (W11:10793).

The same layout is in `CmsHashTable::InitializeIndexEntry` (W11:35405-35434). Readers, READ: the KEY_PAIR
`VerifyKeys` takes the key at `row + u16[+4]` with length `u16[+6]`, unless flags (`+8`) bit 0x40 is set
(W11:84031-84033). `_SmsIndexEntry::StartValueFromRangeIndexEntry` reads `+8` and `+4` the same way (W11:117286-117292).

Applied to the bytes (READ, checked by script for all 6 rows):

| field | bytes | value |
|---|---|---|
| size | 0x00 | 0x28 (= len(row)) |
| key offset | 0x04 | 0x10 |
| key length | 0x06 | 0x18 |
| flags | 0x08 | 0x0000 |
| value offset | 0x0A | 0x28 |
| value length | 0x0C | 0 |

The size checks out: 0x10 + round8(0x18) + round8(0) = 0x28, and the value offset is 0x10 + 0x18 = 0x28.

So the key is row 0x10..0x27 and the value is empty. **R1 = key bytes 0x00..0x03** and **R2 = key bytes 0x10..0x17**
(the last 8 bytes of the key). READ.

The writer builds exactly this 24-byte key with an empty value, READ, W11:389979-389992. The key is `local_58`..`local_40`:

| key bytes | value written |
|---|---|
| +0x00 u32 | 0x80000001 |
| +0x04 u32 | `param_5` |
| +0x08 u64 | `[FCB+0x58]+0xf8` |
| +0x10 u64 | `[FCB+0x58]+0x100` |

The insert descriptor has key length `local_78 = 0x18`, key pointer `uStack_70 = &local_58`, value length = low half of
`local_68` = 0, and value pointer `uStack_60 = 0`.

## (b) Writers

### Table identity (READ)
- `InitializeReparseIndexTable` creates well-known object **0x540** (failover copy 0x541) with schema **0x160**, and
  stores the table handle at VCB+0xb8 (W11:489642-489647, 489695). W10:240662 (0x540) and W10:240671 (schema 0x160) are
  the same.
- `RefsCreateReparsePointInternal` inserts into `*(VCB+0xb8)`, where VCB = FCB+0x50 (W11:389991-389992). So these rows
  are the reparse index.

### R1 writers (READ)
- W11:389979 `local_58 = 0x80000001;` in `RefsCreateReparsePointInternal`, then `MsInsertRow(..., VCB+0xb8, ..., 0x32)`.
  If the insert fails with 0xC0000035 (a row with the same key exists), the function deletes that row and retries
  (W11:389995-389998).
- W11:390081 `local_48 = 0x80000001;` in `RefsDeleteReparsePointInternal`. It builds the same 0x18-byte key (tag =
  `param_3`, same FCB fields, W11:390083-390095) and calls `MsDeleteRow` on VCB+0xb8. The callers pass the FCB's stored
  tag `FCB+0x9c`: `PrepareToDeleteDirectoryOnDisk` (W11:66750), `DeleteFileOnDisk` (W11:191552) and
  `RefsRemoveReparsePoint` (W11:395806).
- W10:285377 `local_58 = CONCAT44(param_5,0x80000001);` (insert) and W10:285615 (delete). INS:498736 and INS:498834 are
  the same.
- Source: a compile-time constant, not taken from any object. The other `0x80000001` sites in W11 (`RefsRepairFile`
  W11:177029, `RefsWriteUsnReason` W11:426927, `RefsOpenAttribute` W11:492655) are unrelated values (an ETW triage flag, a
  mask, a share-access argument). READ.

### What the constant encodes
The comparator splits these 4 bytes into two u16 (next section). LE `01 00 00 80` = u16 `0x0001` at key+0 and u16
`0x8000` at key+2. READ.
- The u16 at key+0 is a **key type**. In the same KEY_PAIR scheme the directory table's file-id rows use
  `0x80000020` (type 0x20 with bit 15): `RefsFindFileId` W11:460399 and `RefsCreateFileId2` W11:488705. INFERRED.
- Bit 15 of key+2 is the **"binary payload" selector**. READ in the comparator.
- No code in the three builds writes any other type into table 0x540. INFERRED from the only two writers.

### R2 writer (READ)
W11:389981 `local_48 = *(u64*)([FCB+0x58] + 0x100)`. Key+8 comes from `[FCB+0x58] + 0xf8` (W11:389982).

- `FCB+0x58` is the nonpaged FCB, created by `RefsCreateNonpagedFcb(fcb, fileRef)` (W11:473165-473166).
- That function copies the `_REFS_FILE_REFERENCE` passed to `RefsCreateFcb`: `+0xf8 = ref[0..7]` and
  `+0x100 = ref[8..15]` (W11:500181-500182).
- So **key+8 = ref+0 and R2 = ref+8** of the file's 128-bit file reference.
- On 17134 the reference is in the FCB itself: `FCB+8 = ref+0` and `FCB+0x10 = ref+8` (W10:246870-246872). The writer
  uses those two fields (W10:285373-285375).
- INS:498739-498740 is the same as W11.

The tag at key+4 is `param_5`. In `RefsSetReparsePointInternal` it is the `ReparseTag` of the caller's
`REPARSE_DATA_BUFFER` (`uVar19 = *(ulong*)param_6`, W11:173462), passed at W11:173730. READ.

### What `_REFS_FILE_REFERENCE + 8` is
- `RefsIsSystemObjectId(ref)` tests only `ref+8`: system iff `ref+8 < 0x700 && ref+8 != 0x600` (W11:103485-103488,
  W10:17171-17176). So ref+8 is an **object id**. READ.
- `RefsPackFileId(ref)` returns 0 if `ref+8 == 0`. Otherwise it returns `ref+8 | (nibble-width(ref+8) << 60) |
  (ref+0 << width)` (W11:104335-104348; W10:117426-117444 uses the same encoding through nibble counts).
  `RefsUnpackFileId` reverses it (W11:192999-193000). READ.
- `RefsReadUsnWorker` sets FILE_ATTRIBUTE_DIRECTORY (0x10) when `ref+0 == 0 && ref+8 != 0` (W11:420657-420662). A
  **directory's reference is `{0, its object id}`**. READ.
- `RefsCreateAndAcquireFileIdParent` builds the reference `{0, ref+8}` (W11:460216, 460224) and opens it as a directory
  through its file-name index (`RefsCreateScb(..., 0xa0, &RefsFileNameIndex ...)`, W11:460240). So ref+8 names the
  **parent directory that owns the file id**. ref+0 is the id inside that directory: `RefsFindFileId` looks up
  `{0x80000020, 0, ref+0, 0}` in the directory's table (W11:460396-460399). READ the code; the "owner directory"
  wording is INFERRED.
- The USN v3 record writes `FileReferenceNumber` (FILE_ID_128) with bytes 0-7 = ref+0 and bytes 8-15 = ref+8
  (W11:420688-420689, MajorVersion 3 at W11:420697). R2 is the **high half of the 128-bit file id**. READ. The fsutil
  style hex printing (high half first) is INFERRED.

## (c) Readers

1. **Enumeration to the user** (READ):
   - `RefsGetFirstReparseInfo` opens a match-all cursor on VCB+0xb8 (W11:459998). It and `RefsGetNextReparseInfo` copy
     the 24-byte key into a `_REFS_REPARSE_INDEX_KEY_V0` (W11:460023-460028, 460139-460144).
   - `RefsQueryViewIndex` runs for FileInformationClass 0x21 (W11:399524), only on the reparse index file
     (`VCB+0x30` FCB, W11:399537, set at W11:489694). For each row it writes a 16-byte entry:
     - `+8` = key+4, the tag (`local_78._4_4_`, W11:399568/399571);
     - `+0` = `RefsPackFileId(key+8)`, i.e. key+8 and R2 packed into 64 bits (W11:399574-399579);
     - stride 0x10 (W11:399582).
   - W10:275743-275746 and INS:581938-581944 are the same.
   - Class 0x21 = FileReparsePointInformation and the entry = `FILE_REPARSE_POINT_INFORMATION {FileReference, Tag}`:
     INFERRED from the Windows API.
   - **R1 is never output.** Only the high dword of `local_78` is used. READ.
2. **B+-tree ordering and matching** (READ):
   - Schema 0x160 registers key rules **9**. On W11 this comes from the `RefsSchemaSet` data entry at RVA 0x208a18,
     whose u32 at +4 = 9, through `RegisterSchema` → `GetKeyRulesInternal(*(short*)(entry+4))` (W11:154964-154966).
     On W10 it is `InitializeSchema(vol,0x160,9,...)` (W10:125737).
   - Rules 9 is `CmsRulesKEY_PAIR` on every build:
     - W10: `AddKeyRules(9, CmsRulesKEY_PAIR vftable)` (W10:115769-115773).
     - W11: table `DAT_1401cd370[9]` → vtable 0x1401cde00. Slot 1 = `CmsRulesKEY_PAIR::CompareKeys` @140034bd0. I
       resolved this from the PE and the index.
     - INS: `DAT_1401fe350[9]` → vtable 0x1401fef00. Slot 1 = `CmsRulesKEY_PAIR::CompareKeys` @140061020, the same.
   - `CmsRulesKEY_PAIR::CompareKeys` (W11:45379-45537):
     - It compares **u16 key+0 first** (W11:45415-45420).
     - If the **u16 at key+2 is negative as a signed short (bit 15 set)**, it compares the key from key+4 on as
       **unsigned u32 words in order**, then by length (W11:45425 branch, W11:45502-45535).
     - Otherwise it compares an upcased UTF-16 string.
   - `CollateBinaryBlobs` is the same u32 walk (W11:84798-84799). `VerifyKeys` (W11:84063-84064), `Match`
     (W11:71069) and `CreateDirectorKey` (W11:155624) take the binary branch on the same bit. W10 is the same at
     W10:111838-111845.
   - So R1 supplies the first sort key (type 1, the same on every row) and the collation switch.
   - R2 is compared as the **last two words**: R2 low dword, then R2 high dword, after tag, ref+0 low and ref+0 high.
     It is **not a u64 compare**. This changes nothing while the high dword is 0, as it is on all 6 rows.
   - The delete path (`MsDeleteRow` with the rebuilt key) matches through the same comparator. R1 and R2 must
     equal the stored bytes for the delete to find the row. INFERRED from W11:390081-390098.

## (d) What R1 and R2 are, tested on the bytes

Script (stdlib): `scratchpad/test_rows.py` (session scratchpad). For each row it parses the header, checks
size = len, offsets and round-8 arithmetic, splits the key, runs `RefsPackFileId` as in W11:104327-104348, and
sorts with the KEY_PAIR binary collation. All assertions pass.

| row | vol | R1 | type / +2 | tag (key+4) | key+8 (ref+0) | **R2 (ref+8)** | RefsPackFileId → user FileReference | directory form? |
|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 0x80000001 | 0x0001 / 0x8000 | 0x80000024 | 0x2 | **0x702** | 0x3000000000002702 | no |
| 2 | 2 | 0x80000001 | 0x0001 / 0x8000 | 0x80000025 | 0x3 | **0x702** | 0x3000000000003702 | no |
| 3 | 2 | 0x80000001 | 0x0001 / 0x8000 | 0xA000000C | 0x6 | **0x702** | 0x3000000000006702 | no |
| 4 | 3 | 0x80000001 | 0x0001 / 0x8000 | 0xA0000003 | 0x0 | **0x9477** | 0x4000000000009477 | yes |
| 5 | 3 | 0x80000001 | 0x0001 / 0x8000 | 0xA000000C | 0x0 | **0x7b5c** | 0x4000000000007b5c | yes |
| 6 | 3 | 0x80000001 | 0x0001 / 0x8000 | 0xA0000003 | 0x0 | **0x9484** | 0x4000000000009484 | yes |

- **R1** is a fixed key header, `0x80000001` on all 6 rows (READ). It is not data about the file: key type 1 for the
  table's only kind of row, plus the flag meaning "binary key". The name of type 1 is INFERRED: nothing in the code
  names it.
- **R2** is ref+8 of the reparse point owner's `_REFS_FILE_REFERENCE`: an object id (READ). INFERRED from the
  bytes:
  - Volume 2: three non-directory files (ref+0 = 2, 3, 6), all with file ids inside directory object **0x702**.
    0x702 is non-system by the driver's rule (≥ 0x700).
  - Volume 3: three directories (ref+0 = 0), so R2 is each directory's **own** object id: 0x9477, 0x7b5c and 0x9484,
    all ≥ 0x700.
  - All R2 high dwords are 0.
- The bytes are consistent with the driver's tag checks (READ check, INFERRED fit):
  - `RefsSetReparsePointInternal` refuses tag 0xA0000003 unless the open is a directory (0xC0000103,
    W11:173464-173474). Both 0xA0000003 rows (4, 6) have the directory form.
  - 0xA000000C appears on a file (row 3) and a directory (row 5). The driver special-cases 0xA000000C at W11:173476.
  - The names MOUNT_POINT, SYMLINK and LX_FIFO/LX_CHR for 0xA0000003, 0xA000000C and 0x80000024/0x80000025 are
    INFERRED from the Windows SDK, not from these binaries.

## Not explained by my reading

1. **Row order on volume 3.** The file lists rows 4, 5, 6. The KEY_PAIR collation gives 4, 6, 5: row 6 (tag
   0xA0000003) sorts before row 5 (0xA000000C). No ordering that compares the tag first, as any lexicographic order on
   this key does, gives 4, 5, 6. INFERRED: the rows were printed in physical (heap) order within the leaf, not in the
   order of the node's key-offset array, or they come from different leaves. The input has no offsets, so I cannot
   check this. Volume 2's printed order matches the collation.
2. **Bits of key+2 other than bit 15.** The code reads only the sign of that u16 (W11:45425, 84063, 155624). Whether the
   other 15 bits mean anything is not shown. They are 0 here.
3. **Meaning of type 0x0001.** Beyond "first sort key, constant in this table", the code gives no name or alternative
   value.
4. The driver's view of a moved or hard-linked file (whether ref+8 stays the creating directory) is not covered by
   these rows or by the code I read.

End (UTC): Sun Nov 29 07:32:55 UTC 2026
