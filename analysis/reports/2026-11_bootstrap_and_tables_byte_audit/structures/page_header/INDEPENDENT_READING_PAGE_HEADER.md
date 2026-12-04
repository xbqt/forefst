Start (UTC): Sat Nov 28 20:15:41 UTC 2026

# Independent second reading: common metadata page header (0x00-0x4F)

Scope: driver code only (`analysis/reports/v1.14.2/driver_export/page_header/*`,
`analysis/reports/v1.14.2/driver_export/supb/*`, and the full mass decompilations
`analysis/static/decompiled/{win10_e38fe4ac,win11_26100_9818_7113ffc2,insider_67a922ae}/*.decomp.c`
with their `.decomp.index.tsv`). No disk image was read. No file was written other than this one.

Reading convention established below and used throughout: in every function discussed, the pointer
to the 0x50-byte header (`param_1` in `FormatPageHeader`/`FormatPageHeaderInternal`/`FormatSuperPageHeader`,
`piVarN = *(int **)(param + 0x68/0x70)` in `CheckPage`/`MakePageResident`) is used with byte-granular
pointer arithmetic (`ptr + 0xc`, `ptr + 0x10`, ...) even though Ghidra also sometimes indexes it as an
`int*` (`piVar[1]` = byte offset 4, `piVar[3]` = byte offset 0xc, `_Dst[8]` = byte offset 0x20, where
`_Dst` is `undefined4*`). I convert every such index to a byte offset below and show the arithmetic
where it is not obvious.

---

## Q1. Functions that write a page header, and the offset-by-offset content

Writers found, by build:

- **17134**: `CmsVolume::FormatPageHeader` (one function for ALL page types: MSB+, CHKP, SUPB — see
  below), `CmsBPlusTable::PreparePageForWriting` (re-stamps the header of an already-allocated MSB+
  page just before it is written), and `CmsVolume::MakePageResident` (formats the header in-line when
  making a fresh page resident, functionally identical to `FormatPageHeader`).
- **26100.9818 / 29574**: `CmsVolume::FormatPageHeaderInternal` (MSB+ pages) and
  `CmsVolume::FormatSuperPageHeader` (SUPB/CHKP pages — a dedicated function that did not exist, or was
  not located, on 17134). `CmsVolume::MakePageResident` on these builds does not inline the header
  write; it calls `FormatPageHeaderInternal` directly
  (`driver_export/page_header/MakePageResident/26100.9818.c:149200-149207`:
  `FormatPageHeaderInternal(this,*(_SmsPageHeader **)(param_3 + 0x68),(_LCN_TUPLE *)param_3,(SmsBigIdentifier *)(local_1c0 + 0x178),0x2b42534d);`).
  `CreateVirtualPageInPageTable` also calls `FormatPageHeaderInternal` (`refs.decomp.c:204680`), so the
  exported `MakePageResident`/`FormatPageHeaderInternal` pair is not the only caller, but all callers on
  these builds route through the one function.

### 17134 — `CmsVolume::FormatPageHeader` (`driver_export/page_header/FormatPageHeader/17134.c`)

```
memset(param_1,0,0x50);
*(_MS_PAGE_SIGNATURE *)param_1 = param_4;                        // +0x00, 4 bytes, caller-supplied signature enum
*(undefined4 *)(param_1 + 0xc) = *(undefined4 *)(this + 0xb38);  // +0x0c, 4 bytes, CmsVolume+0xb38
*(undefined8 *)(param_1 + 0x10) = *(undefined8 *)(this + 0x670); // +0x10, 8 bytes, CmsVolume+0x670
*(undefined8 *)(param_1 + 0x18) = *(undefined8 *)(this + 0x680); // +0x18, 8 bytes, CmsVolume+0x680
*(undefined8 *)(param_1 + 0x20) = *(undefined8 *)param_2;        // +0x20, 8 bytes, LCN_TUPLE[0]
*(undefined8 *)(param_1 + 0x28) = *(undefined8 *)(param_2+8);    // +0x28, 8 bytes, LCN_TUPLE[1]
param_1[4] = (_SmsPageHeader)0x2;                                 // +0x04, 1 byte, constant 2
*(undefined8 *)(param_1 + 0x30) = *(undefined8 *)(param_2+0x10); // +0x30, 8 bytes, LCN_TUPLE[2]
*(undefined8 *)(param_1 + 0x38) = *(undefined8 *)(param_2+0x18); // +0x38, 8 bytes, LCN_TUPLE[3]
if (param_3 != 0) {                                               // only if a _SmsBigIdentifier* was passed
  *(undefined8 *)(param_1 + 0x40) = *(undefined8 *)param_3;       // +0x40, 8 bytes
  *(undefined8 *)(param_1 + 0x48) = *(undefined8 *)(param_3+8);   // +0x48, 8 bytes
}
uVar3 = 0xff; if (*(uint *)(this + 0xb80) < 0xff) uVar3 = *(uint *)(this + 0xb80);
param_1[8] = SUB41(uVar3,0);                                      // +0x08, 1 byte, min(CmsVolume+0xb80, 0xff)
```
(quoted from `driver_export/page_header/FormatPageHeader/17134.c:17-37`.)

Offsets 0x05-0x07, 0x09-0x0B, 0x0D-0x0F are left at the `memset` zero; nothing in this function writes
them (see Q8).

This one function is called for every signature. The signature enum is the caller's argument, not a
field this function decides:
- MSB+ pages: `FormatPageHeader(this,p_Var22,(_LCN_TUPLE *)local_d8,(_SmsBigIdentifier *)0x0,...)` — see
  `refs_win10.decomp.c:53366` (signature arg not visible in this excerpt, but consistent elsewhere).
- CHKP pages: `FormatPageHeader(this,p_Var22,(_LCN_TUPLE *)local_d8,(_SmsBigIdentifier *)0x0,0x504b4843);`
  (`refs_win10.decomp.c:54641`, and again at `:58446`). `0x504b4843` little-endian bytes = `43 48 4b 50` =
  "CHKP".
- SUPB pages: `FormatPageHeader(this,_Dst,(_LCN_TUPLE *)local_98,(_SmsBigIdentifier *)0x0,0x42505553);`
  (`refs_win10.decomp.c:182081`). `0x42505553` little-endian = `53 55 50 42` = "SUPB".

For both CHKP and SUPB the caller builds the "LCN_TUPLE" argument by hand as a single real LCN in slot 0
and zero in slots 1-3, e.g. for CHKP: `local_d8[0] = *p_Var25; local_d8[1] = 0; local_d8[2] = 0; local_d8[3] = 0;`
(`refs_win10.decomp.c:54633-54636`), and for SUPB: `local_98[1] = 0; local_98[2] = 0; local_98[3] = 0; local_98[0] = _Var1;`
(`refs_win10.decomp.c:182074-182078`, assignment order as decompiled). So on 17134, for SUPB/CHKP:
+0x20 = the real LCN of that page (not a VLCN/PLCN container-relative pair), +0x28/+0x30/+0x38 = 0. Both
calls also pass `(_SmsBigIdentifier *)0x0`, so +0x40-+0x4F are left zero for CHKP and SUPB on 17134.

### 26100.9818 — `CmsVolume::FormatPageHeaderInternal` (`driver_export/page_header/FormatPageHeaderInternal/26100.9818.c`)

Same per-offset layout as 17134's `FormatPageHeader`, except:
- the header is zeroed by ten explicit `*(undefined8*)(param_1+N)=0` stores (`+0x00` through `+0x48`,
  8 bytes each) instead of one `memset`;
- +0x10 and +0x18 are no longer direct field reads of `this` — they are obtained through getters:
  ```
  _Var3 = GetCurrentCheckpointVirtualClock(this);
  *(__int64 *)(param_1 + 0x10) = _Var3;
  _Var3 = GetCurrentTreeUpdateVirtualClock(this);
  *(__int64 *)(param_1 + 0x18) = _Var3;
  ```
  (quoted from `driver_export/page_header/FormatPageHeaderInternal/26100.9818.c:26-29`);
- +0x0c is sourced from `CmsVolume+0xcf0` (`*(undefined4 *)(param_1 + 0xc) = *(undefined4 *)(this + 0xcf0);`
  — same file, line 25);
- +0x08's source field is `CmsVolume+0xd54` instead of `+0xb80` (same file, lines 41-44).
Everything else (+0x00 signature, +0x04 constant 2, +0x20-+0x3F from the LCN_TUPLE, +0x40-+0x48
conditional on the `SmsBigIdentifier*`) is byte-for-byte the same shape as 17134.

`GetCurrentCheckpointVirtualClock` and `GetCurrentTreeUpdateVirtualClock` are simple field accessors on
this build: `return *(__int64 *)(this + 0x7f0);` and `return *(__int64 *)(this + 0x800);` respectively
(`win11_26100_9818_7113ffc2/refs.decomp.c:151265` and `:151276`). So on 26100.9818 the two clock fields
live at `CmsVolume+0x7f0`/`+0x800`, not `+0x670`/`+0x680` as on 17134 — different struct layout, same role.

### 29574 — `CmsVolume::FormatPageHeaderInternal` (`driver_export/page_header/FormatPageHeaderInternal/29574.c`)

Identical shape again. Here +0x10/+0x18 are direct field reads (no getter call visible, i.e. inlined or
the getters were not used at this call site):
```
*(undefined4 *)(param_1 + 0xc) = *(undefined4 *)(this + 0xd40);   // +0x0c source
*(undefined8 *)(param_1 + 0x10) = *(undefined8 *)(this + 0x840);  // +0x10 source
*(undefined8 *)(param_1 + 0x18) = *(undefined8 *)(this + 0x850);  // +0x18 source
```
(`driver_export/page_header/FormatPageHeaderInternal/29574.c:25-27`), and +0x08's source field is
`CmsVolume+0xda4` (same file, lines 41-44).

### `FormatSuperPageHeader` (26100.9818 / 29574 only; "not located" for 17134)

```
memset(param_1,0,0x50);
*(_MS_PAGE_SIGNATURE *)param_1 = param_3;                          // +0x00
*(undefined4 *)(param_1 + 0xc) = *(undefined4 *)(this + 0xcf0);    // +0x0c  [0xd40 on 29574]
_Var1 = GetCurrentCheckpointVirtualClock(this);  *(param_1+0x10)=_Var1;   // +0x10 [direct field +0x840 on 29574]
_Var1 = GetCurrentTreeUpdateVirtualClock(this_00); *(param_1+0x18)=_Var1; // +0x18 [direct field +0x850 on 29574]
*(__int64 *)(param_1 + 0x20) = param_2;                             // +0x20, 8 bytes, the single LCN argument
*(undefined8 *)(param_1 + 0x28) = 0;                                // +0x28 forced 0
param_1[4] = (_SmsPageHeader)0x2;                                   // +0x04
*(undefined8 *)(param_1 + 0x30) = 0;                                // +0x30 forced 0
*(undefined8 *)(param_1 + 0x38) = 0;                                // +0x38 forced 0
uVar2 = 0xff; if (*(uint*)(this+0xd54) < 0xff) uVar2 = *(uint*)(this+0xd54);
param_1[8] = SUB41(uVar2,0);                                        // +0x08
```
(`driver_export/page_header/FormatSuperPageHeader/26100.9818.c:16-35`; 29574 variant at
`driver_export/page_header/FormatSuperPageHeader/29574.c:16-32` with `+0xd40`/`+0x840`/`+0x850`/`+0xda4` as
the source fields). `FormatSuperPageHeader` never receives a `_SmsBigIdentifier*`: +0x40-+0x4F are always
left at the `memset` zero for SUPB/CHKP on these two builds — this is the same end result as 17134's
hand-built zero LCN_TUPLE tail and `0x0` identifier argument, just reached through a dedicated function
instead of by-hand zeroing at the call site.

### `CmsBPlusTable::PreparePageForWriting` (17134 only; "not located" on 26100.9818/29574)

Re-stamps an already-resident MSB+ page's header immediately before it is written, with one difference
from `FormatPageHeader`: the +0x40/+0x48 identifier is not taken from a caller-supplied
`_SmsBigIdentifier*`. Instead the function first reads the OLD value at header+0x40 (before the
`memset`), interprets it as a pointer, and uses `*(that pointer) + 0x180` as the new source:
```
lVar39 = *(longlong *)(param_2 + 0x40);     // read old header+0x40 as a pointer, BEFORE memset
param_2 = *(_SmsDirtyTableEntry **)(param_4 + 0x70);
memset(param_2,0,0x50);
*(undefined4 *)param_2 = 0x2b42534d;                              // +0x00
*(undefined4 *)(param_2 + 0xc) = *(undefined4 *)(lVar29 + 0xb38); // +0x0c
*(undefined8 *)(param_2 + 0x10) = *(undefined8 *)(lVar29 + 0x670);// +0x10
*(undefined8 *)(param_2 + 0x18) = *(undefined8 *)(lVar29 + 0x680);// +0x18
*(undefined4 *)(param_2 + 0x20) = *(undefined4 *)(param_4 + 8);   // +0x20..+0x2F from param_4+8..+0x14 (4x4 bytes)
*(CmsBPlusTable *)(param_2 + 4) = (CmsBPlusTable)0x2;              // +0x04
*(undefined8 *)(param_2 + 0x30) = *(undefined8 *)(param_4 + 0x18);// +0x30
*(undefined8 *)(param_2 + 0x38) = *(undefined8 *)(param_4 + 0x20);// +0x38
this = (CmsBPlusTable *)(lVar39 + 0x180);
if (this != 0) {
  *(undefined4 *)(param_2 + 0x40) = *(undefined4 *)this;          // +0x40..+0x4F from (old-header-ptr)+0x180 (4x4 bytes)
  ...
}
uVar20 = 0xff; if (*(uint *)(lVar29 + 0xb80) < 0xff) uVar20 = *(uint *)(lVar29 + 0xb80);
*(CmsBPlusTable *)(param_2 + 8) = SUB41(uVar20,0);                 // +0x08
```
(`win10_e38fe4ac/refs_win10.decomp.c:77175-77207`). The source fields for +0x0c/+0x10/+0x18/+0x08
(`CmsVolume+0xb38/0x670/0x680/0xb80`) are the same fields `FormatPageHeader` uses. Elsewhere, something
caches the header's own +0x40 address for later reads of this kind:
`*(longlong *)(pSVar27 + 0x40) = *(longlong *)(param_3 + 0x70) + 0x40;` in `MakePageResident`
(`win10_e38fe4ac/refs_win10.decomp.c:77199`-equivalent region — see
`driver_export/page_header/MakePageResident/17134.c` around the corresponding line, absolute file line
77218 was not it; the citation function itself is `MakePageResident`, exact statement at
`refs_win10.decomp.c` line 48264 in context of index `MakePageResident` 47939-52872); I did not fully
trace the lifetime of that cached pointer across functions — **not settled by the code read** beyond
what is shown.

### `CmsVolume::MakePageResident` (17134), the fresh-page branch

Inlines the exact same per-offset writes as `FormatPageHeader` (verified field-by-field: +0x00 "MSB+",
+0x0c from `this+0xb38`, +0x10 from `this+0x670` via `local_1b8`, +0x18 from `this+0x680` via
`local_1b0`, +0x20..+0x2F from `param_3+8..+0x14` i.e. the `SmsPage`'s own self-LCN_TUPLE field, +0x30..
+0x3F from `param_3+0x18..+0x24`, +0x04 constant 2, +0x08 capped `this+0xb80`, +0x40..+0x4F conditional
on a non-null `local_208` sourced from a paging-context chain rather than a direct parameter) —
`win10_e38fe4ac/refs_win10.decomp.c:48090-48124`.

---

## Q2. Functions that read or test page header fields

The only function found (in the exported set, across all three builds) that reads/tests page-header
fields for validity is **`CmsBPlusTable::CheckPage`**. (`ValidateSuperBlock`/`ReadSuperBlock`, in
`driver_export/supb/`, validate the SUPB structure but I did not find them re-testing the common
0x00-0x4F header fields the same way — see note at the end of this section.)

### 17134 — `CmsBPlusTable::CheckPage` (`driver_export/page_header/CheckPage/17134.c`)

Runs unconditionally — no gating flag found on this build (see 26100.9818/29574 below for the
contrast).

```
piVar3 = *(int **)(param_2 + 0x70);                 // header pointer (SmsPage+0x70 -> header buffer)
iVar4 = memcmp(piVar3 + 8,param_2 + 8,0x20);         // header+0x20..+0x3F (32B LCN_TUPLE) vs SmsPage's own self field
if ((((iVar4 == 0) && ((char)piVar3[1] == '\x02')) &&   // header+0x04 low byte == 2
    (*piVar3 == 0x2b42534d)) &&                           // header+0x00 (4B) == "MSB+"
   (piVar3[3] == *(int *)(lVar2 + 0xb38))) {               // header+0x0c (4B) == CmsVolume+0xb38 (volume signature)
  ...
}
return -0x3ffffb90;   // = 0xC0000470 on failure
```
(`driver_export/page_header/CheckPage/17134.c:16-26`). `piVar3 + 8` in `int*` arithmetic is byte offset
`+0x20` (8 ints * 4 bytes); `piVar3[1]` is byte offset `+0x04` (int index 1); `piVar3[3]` is byte offset
`+0x0c` (int index 3). The condition is a single `&&` chain: ALL FOUR must hold — the self-tuple
compare (offset 0x20, 32 bytes), the version byte (offset 0x04), the signature (offset 0x00), and the
volume signature (offset 0x0c) — or the function returns the fixed failure status `0xC0000470`
immediately, before any of the later per-table/entry checks run. If all four hold, the function goes on
to re-fetch an "expected" LCN_TUPLE through a vtable call and does a second, unrelated `memcmp` plus a
row-size/overflow check — these do not touch header offsets 0x00-0x4F again, so they are out of this
audit's scope, except to note that on failure of *those* later checks the function returns the *same*
`0xC0000470` constant (`driver_export/page_header/CheckPage/17134.c:22-28`).

Offsets 0x08, 0x10, 0x18, 0x40-0x4F are **not read** anywhere in this function.

### 26100.9818 / 29574 — `CmsBPlusTable::CheckPage`

Same four-way signature/version/volume-signature/self-tuple test, but two differences:

1. **The whole check is gated by a global flag**, read before anything else:
   ```
   if (DAT_14022ab45 == '\0') {       // 26100.9818; DAT_140261fd1 on 29574
     lVar11 = 0;                       // success, header NOT examined at all
     goto LAB_14007c1d0;
   }
   ```
   (`driver_export/page_header/CheckPage/26100.9818.c:52-56`; 29574 analogue at
   `driver_export/page_header/CheckPage/29574.c:21-25`). I traced this flag in the full decompilations:
   it is the low bit of the registry value `RefsEnableMetadataValidation`
   (`win11_26100_9818_7113ffc2/refs.decomp.c:199628-199630`:
   `local_7d4 = RefsQueryValueKeyEx(...&local_7b8...); if (-1 < local_7d4) { DAT_14022ab45 = (byte)*(uint *)(...) & 1; DAT_14022ab46 = (byte)(... >> 1) & 1; }`,
   `pwStack_650 = L"RefsEnableMetadataValidation"` just above at line 199624), and before that registry
   read is attempted the flag's underlying storage is initialized to `0x101`
   (`_DAT_14022ab45 = 0x101;` at `refs.decomp.c:199631`), so the low byte is `1` (enabled) by default. The
   identical pattern (same registry name, same default `0x101`, same bit-0/bit-1 split) was confirmed on
   29574: `_DAT_140261fd1 = 0x101;` (`insider_67a922ae/winsider-refs.decomp.c:270475`) and
   `DAT_140261fd1 = (byte)*(uint *)(...) & 1;` (`:534777`), with `L"RefsEnableMetadataValidation"` at
   line 534770-534771. **17134 has no occurrence of the string `RefsEnableMetadataValidation`** in its
   decompilation (checked by `rg`), so this gate is new in (at least) the 26100.x/Insider generation —
   not settled whether it first appears before 26100.8115, since that is the earliest 26100.x build
   exported here and I did not check 3.7-3.10 drivers (none are in the decompiled set available to me).

2. **The failure status differs**: on failure of the signature/version/volume-signature/self-tuple test,
   26100.9818 and 29574 both `goto LAB_...; lVar11 = -0x3ffffae8;`
   (`driver_export/page_header/CheckPage/26100.9818.c:114-115`,
   `driver_export/page_header/CheckPage/29574.c:63-64`), which is `0xC0000518`, not 17134's `0xC0000470`.
   (Computed: `-0x3ffffb90 & 0xffffffff == 0xC0000470`; `-0x3ffffae8 & 0xffffffff == 0xC0000518`.)

The self-tuple memcmp's second operand changed shape between builds: 17134 compares
`piVar3+8` against `param_2 + 8` (`param_2` = `SmsPage*`, so the SmsPage's own tuple field starts at
`+8`); 26100.9818/29574 compare `piVar5+8` (same meaning) directly against `param_1` (now `SmsPage&`),
i.e. the reference parameter itself already points at the start of that 32-byte field. This looks like a
calling-convention/parameter-type change (pointer -> reference whose referent already is the tuple),
not a header-offset change; I did not find a place where it changes which header bytes are compared.

Offsets 0x08, 0x10, 0x18, 0x40-0x4F are **not read** in `CheckPage` on either 26100.9818 or 29574
either.

Note on `supb/ValidateSuperBlock`/`ReadSuperBlock`: these functions validate a SUPB/CHKP buffer's own
checksum and structural fields, and (per `CalculateVolumeSignature`'s only two call sites I found, both
inside `ReadSuperBlock`-family code, see Q4) they recompute and cache the signature from the super
block's own body — but I did not find them re-running the `CheckPage`-style four-way test against the
*page header* bytes 0x00-0x4F of a SUPB/CHKP page. **Not settled by the code read** whether any other
exported function performs an equivalent test for SUPB/CHKP headers; none was found in the files
available to me.

---

## Q3. Offset +0x04

- **Width as written**: 1 byte. Every writer stores it as a single-byte element access on a pointer
  whose element type is 1 byte wide: `param_1[4] = (_SmsPageHeader)0x2;` (17134 `FormatPageHeader`,
  26100.9818/29574 `FormatPageHeaderInternal`/`FormatSuperPageHeader`), or
  `*(CmsBPlusTable *)(param_2 + 4) = (CmsBPlusTable)0x2;` (17134 `PreparePageForWriting`,
  `refs_win10.decomp.c:77192`), or `*(undefined1 *)(_Dst + 1) = 2;` where `_Dst` is `undefined4*` so
  `_Dst+1` is byte offset 4 (17134 `MakePageResident`, `refs_win10.decomp.c:48112`).
- **Width as read**: `CheckPage` reads it as `(char)piVar3[1]` — `piVar3` is `int*`, so `piVar3[1]` is a
  **4-byte** load at offset +0x04 (covering bytes 0x04-0x07), then **truncated to 1 byte** (`char`) before
  the `== '\x02'` compare. So the load touches all 4 bytes of the slot but the comparison only examines
  byte 0x04 (little-endian low byte). Identical on 17134, 26100.9818, 29574 — same source line shape in
  all three `CheckPage` exports.
- **Value**: constant `2` on every writer, on every build read. No code path was found that writes any
  other value to this offset.

---

## Q4. Offset +0x0c

- **Source field**: `CmsVolume+0xb38` (17134), `CmsVolume+0xcf0` (26100.9818), `CmsVolume+0xd40` (29574).
  Same role, different layout offset per build (consistent with the struct growing across builds).
- **Who sets it, from what**: `CmsVolume::SetupVolumeSignature(this, param_1)` (named function on
  26100.9818; equivalent inline code exists on 17134 without a dedicated name I could find — see below)
  computes `CalculateVolumeSignature(param_1)` and stores the result there:
  ```
  uVar2 = CalculateVolumeSignature(param_1);
  *(ulong *)(this + 0xcf0) = uVar2;
  ```
  (`win11_26100_9818_7113ffc2/refs.decomp.c:212797-212798`, function `SetupVolumeSignature` starting at
  line 212781). Its caller passes the super block buffer plus 0x50:
  `lVar6 = SetupVolumeSignature(this,(uchar *)(local_d0[uVar16] + 0x50));`
  (`refs.decomp.c:211011`, inside `ReadSuperBlock`). `CalculateVolumeSignature` itself
  (`driver_export/page_header/CalculateVolumeSignature/{17134,26100.9818,29574}.c`, byte-identical logic
  on all three builds): XORs four `uint32` at `param_1+0x0`, `+0x4`, `+0x8`, `+0xc` (16 bytes total), and
  forces the result to `1` if the XOR comes out to `0`:
  ```
  uVar1 = *(uint *)(param_1 + 0xc) ^ *(uint *)(param_1 + 8) ^ *(uint *)(param_1 + 4) ^ *(uint *)param_1;
  if (uVar1 == 0) { uVar1 = 1; }
  ```
  On 17134 the equivalent assignment is inline in the super-block-read code path rather than inside a
  separately named function:
  `uVar6 = CalculateVolumeSignature((uchar *)(local_70[(longlong)p_Var15] + 0x50)); *(ulong *)(this + 0xb38) = uVar6;`
  (`win10_e38fe4ac/refs_win10.decomp.c:53348-53350`) — same shape (super-block-buffer+0x50, cached at
  `this+0xb38`), so the same source and the same mechanism, just not factored into a separately-named
  function on 17134 in the decompilation available to me.
  **Not settled by the code read**: what exactly lives at "super-block-buffer+0x50" structurally (i.e.
  the SUPB field name/offset the 16-byte identifier corresponds to) — that is outside the page-header
  scope of this audit and I did not chase it into `driver_export/supb/`.

---

## Q5. Offset +0x08

- **Source field**: `CmsVolume+0xb80` (17134), `CmsVolume+0xd54` (26100.9818), `CmsVolume+0xda4`
  (29574).
- **Cap**: every writer caps the stored byte at `0xff`: `uVar = 0xff; if (field < 0xff) uVar = field;`
  (17134 `FormatPageHeader`/`PreparePageForWriting`/`MakePageResident`; same shape via
  `FormatPageHeaderInternal`/`FormatSuperPageHeader` on 26100.9818/29574), then
  `param_1[8] = SUB41(uVar,0);` truncates to the low byte. (`MakePageResident` on 17134 writes the
  equivalent cap slightly differently but to the same effect: `if (0xfe < uVar12) uVar12 = 0xff;` then
  `*(char *)(_Dst + 2) = (char)uVar12;`, `refs_win10.decomp.c:48122-48125` — `_Dst+2` on an `undefined4*`
  is byte offset 0x08.) So the on-page byte saturates at `0xff` once the underlying field reaches
  `0xff`/`0xfe`+1 and above.
- **Who changes the field** (17134, `CmsVolume+0xb80`, grep of every occurrence in
  `win10_e38fe4ac/refs_win10.decomp.c`):
  - **raised** (`+1`, atomically under `LOCK()`/`UNLOCK()`): in `PrepareBoundSetUpdate`
    (`refs_win10.decomp.c:111367-111368`: `*(int *)(*(longlong *)(param_1 + 0x18) + 0xb80) = *(int *)(*(longlong *)(param_1 + 0x18) + 0xb80) + 1;`),
    and in two unnamed thunks `FUN_1c0071f06` (lines 135908, 135982) and `FUN_1c0071fcd` (lines 136108,
    136139), each `*(int *)(unaff_RBX + 0xb80) = *(int *)(unaff_RBX + 0xb80) + 1;`. I could not resolve
    the two `FUN_*` names to a C++ method name from the available index/decompilation — **not settled
    by the code read**.
  - **reset to 0**: in `Checkpoint` (`refs_win10.decomp.c:54830`: `*(undefined4 *)(this + 0xb80) = 0;`,
    guarded by `(*(_SmsCheckpointContext **)(p_Var3 + 0xa0) == p_Var3 + 0xa0) || ((*(uint *)(this + 0xb5c) & 0x20000000) != 0)`),
    and zeroed as part of a larger block of `CmsVolume` fields at `refs_win10.decomp.c:54930` (inside the
    function the index attributes to `CmsVolume`, i.e. looks like volume
    construction/initialization — not settled exactly which named method, since the index only
    resolves to the class name at that line).
  - A threshold comparison against this same field exists in `UpdateTreesBoundToCheckpoint`:
    `if ((iVar4 < 0) && (DAT_1c0137800 < *(uint *)(this + 0xb80))) { ... }`
    (`refs_win10.decomp.c:58583`), suggesting the field counts something accumulated between checkpoints
    and is watched against a constant threshold — I did not resolve what `DAT_1c0137800` is, so I will
    not name the counted quantity; **not settled by the code read** beyond "incremented across several
    call sites, zeroed by `Checkpoint`/volume init, and compared to a threshold in
    `UpdateTreesBoundToCheckpoint`".
  - I did not repeat this trace for 26100.9818's `+0xd54` / 29574's `+0xda4` fields; only the write side
    (the cap-and-truncate in the header-formatting functions) was verified for those two builds.

---

## Q6. Offsets +0x10 and +0x18

Both hold 8-byte volume clock values, always written as a consecutive pair, always in the order
"checkpoint clock" at +0x10, then "tree-update clock" at +0x18, on every writer on every build read.

- **17134**: direct field reads, no named getter found: `*(undefined8 *)(param_1 + 0x10) = *(undefined8 *)(this + 0x670);`
  and `*(undefined8 *)(param_1 + 0x18) = *(undefined8 *)(this + 0x680);`
  (`driver_export/page_header/FormatPageHeader/17134.c:19-20`; identically in `PreparePageForWriting`
  and `MakePageResident`). `CmsVolume::IncrementAllocatorVirtualClock` reads/writes the field right next
  to the first of these (`this+0x678`, distinct from `this+0x670`/`+0x680`) and is itself named — this
  confirms `this+0x670..0x690` is a cluster of clock-like fields on this build, but I use the exact
  offsets actually read by the header writer (`0x670`, `0x680`), not the neighboring `0x678`.
  I located a write site that increments `this+0x670` by 1 and simultaneously resets `this+0x680` to 0,
  inside the function the index names `UpdateBoundTrees`:
  ```
  CmsVolume::IncrementAllocatorVirtualClock(pCVar4);
  *(longlong *)(pCVar4 + 0x670) = *(longlong *)(pCVar4 + 0x670) + 1;
  *(undefined8 *)(pCVar4 + 0x680) = 0;
  ```
  (`win10_e38fe4ac/refs_win10.decomp.c:85968-85971`), reached only when a checkpoint boundary is being
  crossed (`(*(uint *)(pCVar4 + 0xb5c) & 2) == 0)` branch); on the sibling branch (ordinary transaction
  commit, no checkpoint), only `this+0x680` is incremented:
  `*(longlong *)(pCVar4 + 0x680) = *(longlong *)(pCVar4 + 0x680) + 1;` (`refs_win10.decomp.c:85954`).
  This is consistent with +0x10 being a **checkpoint-boundary counter** and +0x18 being a
  **per-transaction/tree-update counter that resets at each checkpoint**, but I state this as what the
  code does (increments/resets), not as a settled name for the fields beyond what the 26100.9818
  getter names say (below).
- **26100.9818**: obtained through named getters —
  `GetCurrentCheckpointVirtualClock` returns `*(__int64 *)(this + 0x7f0)`
  (`win11_26100_9818_7113ffc2/refs.decomp.c:151265`) and `GetCurrentTreeUpdateVirtualClock` returns
  `*(__int64 *)(this + 0x800)` (`refs.decomp.c:151276`). `FormatPageHeaderInternal` calls both and
  stores the results at +0x10/+0x18 respectively (`driver_export/page_header/FormatPageHeaderInternal/26100.9818.c:26-29`).
  So the function names themselves state the roles: "current checkpoint virtual clock" at +0x10,
  "current tree-update virtual clock" at +0x18.
- **29574**: direct field reads at `this+0x840` (+0x10) and `this+0x850` (+0x18)
  (`driver_export/page_header/FormatPageHeaderInternal/29574.c:26-27`) — no getter call visible at this
  call site, but the same two getters (by name) are callable elsewhere on this build (not traced further).

---

## Q7. Offsets +0x40..+0x4F

- **Source**: a caller-supplied `_SmsBigIdentifier*`/`SmsBigIdentifier*` (16 bytes, copied by value: the
  first 8 bytes of `*param_3` go to +0x40, the next 8 (`*(param_3+8)`) go to +0x48), but **only if that
  pointer is non-null**:
  ```
  if (param_3 != (_SmsBigIdentifier *)0x0) {
    *(undefined8 *)(param_1 + 0x40) = *(undefined8 *)param_3;
    *(undefined8 *)(param_1 + 0x48) = *(undefined8 *)(param_3 + 8);
  }
  ```
  identical on all three `FormatPageHeader`/`FormatPageHeaderInternal` exports. If `param_3` is null the
  bytes stay at the `memset` zero. For CHKP/SUPB on 17134 the call sites explicitly pass
  `(_SmsBigIdentifier *)0x0` (`refs_win10.decomp.c:54641`, `:58446`, `:182081`); `FormatSuperPageHeader`
  on 26100.9818/29574 has no such parameter at all, so CHKP/SUPB headers on those builds are always zero
  at +0x40-+0x4F. For MSB+ pages, the identifier comes from a per-table/container structure, e.g.
  `(SmsBigIdentifier *)(local_1c0 + 0x178)` where `local_1c0 = *(_LCN_TUPLE **)(pCVar8 + 0x48)` and
  `pCVar8 = CmsBPlusTable::BindableUnitTable(param_2)` (26100.9818 `MakePageResident`,
  `win11_26100_9818_7113ffc2/refs.decomp.c:149204-149207`), i.e. the table's bindable unit's
  object-identifier field at `+0x178`.
  17134's `PreparePageForWriting` instead re-derives it from the *old* header's own +0x40 field treated
  as a pointer, `+0x180` (not `+0x178`) further in: `this = (CmsBPlusTable *)(lVar39 + 0x180);` where
  `lVar39 = *(longlong *)(param_2 + 0x40)` was read before the `memset`
  (`win10_e38fe4ac/refs_win10.decomp.c:77175,77194`). I did not reconcile the `+0x178` vs `+0x180`
  discrepancy between the two code paths (different structures reached by different pointer chains, so
  this may not be a discrepancy at all) — **not settled by the code read**.
- **Read or compared anywhere I can find**: **no**. I checked `CheckPage` on all three builds (full text
  reviewed above, Q2) and found no reference to header offsets 0x40-0x4F there. I grepped
  `MakePageResident` and `CheckPage` on all three builds for `+ 0x40`/`+ 0x48` occurrences; every hit
  that exists operates on offsets 0x40/0x48 of *other* objects (`CmsVolume`, `CmsBPlusTable`,
  `pCVar`-style container/table pointers), not of the page-header buffer itself, with one exception: a
  cached pointer to `(header buffer)+0x40` is stored into another structure in `MakePageResident`
  (`*(longlong *)(pSVar27 + 0x40) = *(longlong *)(param_3 + 0x70) + 0x40;`,
  `win10_e38fe4ac/refs_win10.decomp.c` inside `MakePageResident`), which is exactly the pointer
  `PreparePageForWriting` later dereferences (`lVar39 = *(header+0x40)`) — so the one place this field's
  *location* (not value) is read back is to re-derive the next identifier to re-stamp, not to validate
  the current one. **Not settled by the code read**: whether any function outside the exported
  page_header/supb sets, elsewhere in the two binaries' full decompilations, reads back and compares
  +0x40-+0x4F against an expected value (I did not search the entire ~150-200k-line decompilations for
  this beyond the functions named in the task).

---

## Q8. Bytes +0x05..+0x07 and +0x09..+0x0B

- **Written other than by zeroing?** No. In every writer examined (`FormatPageHeader`,
  `FormatPageHeaderInternal`, `FormatSuperPageHeader`, `PreparePageForWriting`, the inline header-write
  in `MakePageResident`/17134), the header starts from an explicit zero (`memset(...,0,0x50)` or ten
  `*(undefined8*)=0` stores for the 0x00-0x4F range), and the only writes inside the 0x04-0x07 and
  0x08-0x0B four-byte windows are the single bytes at exactly +0x04 (`= 2`) and +0x08 (the capped
  counter, `SUB41(...,0)` truncation to 1 byte). Nothing in these functions writes a non-zero value to
  +0x05, +0x06, +0x07, +0x09, +0x0A or +0x0B.
- **Read anywhere?** Partially, as a side effect of width, not by design: `CheckPage`'s test of +0x04
  loads `piVar3[1]`/`piVar5[1]`/`piVar1[1]` — a 4-byte load at offset +0x04, i.e. it loads bytes
  0x04-0x07 into a register — but then truncates to `(char)` before comparing to `2`, so bytes
  0x05-0x07's values do not affect the branch outcome; they are loaded, not tested. This is the same on
  17134, 26100.9818 and 29574 (same source-line shape in every `CheckPage` export). I found **no**
  comparable 4-byte load spanning +0x08-0x0B in `CheckPage` on any of the three builds — the only access
  to that window is the 1-byte write at +0x08 described in Q5; +0x08's cap value is read back in
  `CheckPage` nowhere (consistent with Q2's finding that +0x08 is not read there at all). I did not find
  any other function, among those exported for this audit, that reads bytes 0x05-0x07 or 0x09-0x0B.
  **Not settled by the code read**: whether some other, non-exported function elsewhere in the full
  decompilations touches these specific byte ranges; I limited my search to the functions named in the
  task plus the call graph I traced from them (`SetupVolumeSignature`, `CalculateVolumeSignature`,
  `GetCurrentCheckpointVirtualClock`, `GetCurrentTreeUpdateVirtualClock`, the `CmsVolume+0xb80`
  raise/reset sites, `UpdateBoundTrees`/`UpdateTreesBoundToCheckpoint`).

---

## Summary table (offset -> what I found, all three builds agreeing unless noted)

| Offset | Width | Content | Written by | Read/tested by |
|---|---|---|---|---|
| 0x00 | 4B | Page signature ("MSB+"/"CHKP"/"SUPB", caller-supplied enum) | FormatPageHeader(Internal), FormatSuperPageHeader, PreparePageForWriting, MakePageResident(17134 inline) | CheckPage (== "MSB+" required) |
| 0x04 | 1B (write); 4B load/truncated (CheckPage read) | constant 2 | same writers as 0x00 | CheckPage (low byte == 2) |
| 0x05-0x07 | - | always 0 (memset); no writer sets non-zero | memset only | loaded incidentally by CheckPage's 4B read at +0x04, value not tested |
| 0x08 | 1B | min(a per-volume uint32 counter field, 0xff) | same writers as 0x00; field = CmsVolume+0xb80 (17134) / +0xd54 (26100.9818) / +0xda4 (29574) | not read by CheckPage; not settled elsewhere |
| 0x09-0x0B | - | always 0 (memset); no writer sets non-zero | memset only | no read found |
| 0x0C | 4B | volume signature = CalculateVolumeSignature(16 bytes at SUPB-buffer+0x50), cached at CmsVolume+0xb38/+0xcf0/+0xd40 | same writers as 0x00; cache set by SetupVolumeSignature (named on 26100.9818) / inline equivalent (17134) | CheckPage (== CmsVolume's cached value) |
| 0x10 | 8B | "checkpoint virtual clock" (GetCurrentCheckpointVirtualClock on 26100.9818; CmsVolume+0x670/+0x840 direct read on 17134/29574) | same writers as 0x00 | not read by CheckPage |
| 0x18 | 8B | "tree-update virtual clock" (GetCurrentTreeUpdateVirtualClock on 26100.9818; CmsVolume+0x680/+0x850 direct read on 17134/29574) | same writers as 0x00 | not read by CheckPage |
| 0x20-0x3F | 32B | LCN_TUPLE (page's own self-address, 4x8 bytes); for SUPB/CHKP only slot 0 is real, slots 1-3 forced 0 | same writers as 0x00 | CheckPage (memcmp against the SmsPage object's own cached copy, offset +0x08 of the SmsPage object) |
| 0x40-0x4F | 16B | SmsBigIdentifier, copied by value from a caller-supplied pointer; left 0 if that pointer is null (always null for SUPB/CHKP) | same writers as 0x00, conditionally | not read/compared anywhere found |

Build-specific deltas worth flagging on their own:
- `CheckPage` is **unconditional on 17134** but **gated behind the registry flag `RefsEnableMetadataValidation` (bit 0), default-enabled** on 26100.9818 and 29574 (string not present at all in the 17134 decompilation).
- `CheckPage`'s failure status is `0xC0000470` on 17134 vs `0xC0000518` on 26100.9818/29574.
- 17134 has one function (`FormatPageHeader`) for MSB+/CHKP/SUPB; 26100.9818/29574 split this into `FormatPageHeaderInternal` (MSB+) and `FormatSuperPageHeader` (CHKP/SUPB).
- 17134 has `PreparePageForWriting` as a distinct re-stamping function; it was "not located" on 26100.9818/29574 in the IDENTITY.tsv for this export.
- The source fields for +0x08/+0x0c/+0x10/+0x18 move to different `CmsVolume` offsets across the three builds (0xb80/0xb38/0x670/0x680 on 17134; 0xd54/0xcf0/0x7f0/0x800 on 26100.9818; 0xda4/0xd40/0x840/0x850 on 29574) but keep the same role in every case I checked.

End (UTC): Sat Nov 28 20:18:21 UTC 2026
