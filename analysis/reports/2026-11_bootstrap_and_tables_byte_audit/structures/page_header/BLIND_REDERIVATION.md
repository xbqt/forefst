Sat Nov 28 20:47:42 UTC 2026

# Blind re-derivation: common metadata page header, R1 = 0x10-0x17, R2 = 0x28-0x2F

Method: read the 9 blind page headers + 4 checkpoint-record contexts in
`BLIND_BYTES_FULL.txt` first, computed every candidate interpretation against the bytes,
THEN opened the driver code to see which function actually produces those bytes.
Evidence below is given bytes-first (c), code-second (a/b), so the arithmetic in (c) is a
genuine prediction check, not a readout of the code.

All 9 pages carry signature `4D 53 42 2B` ("MSB+") at offset 0x00 and the volume's 8-byte
identifier (matching the checkpoint's own bytes 0x0C-0x0F) â€” confirms all 9 are ordinary
`_SmsPageHeader` instances of the type the cited functions format.

## Raw data extracted from BLIND_BYTES_FULL.txt

| Page | ref LCNs (parent) | header 0x10-0x17 (R1) | header 0x20-0x27 | header 0x28-0x2F (R2) | header 0x30-0x37 | header 0x38-0x3F |
|---|---|---|---|---|---|---|
| V1P1 (4K) | 80900,80901,80902,80903 | `3f 02 00 00 00 00 00 00` | `04 3c 01 00...`=80900 | `05 3c 01 00 00 00 00 00` | 80902 | 80903 |
| V1P2 (4K) | 71732,71733,71734,71735 | `e2 01 00 00 00 00 00 00` | 71732 | `35 18 01 00 00 00 00 00` | 71734 | 71735 |
| V1P3 (4K) | 79364,79365,79366,79367 | `e3 01 00 00 00 00 00 00` | 79364 | `05 36 01 00 00 00 00 00` | 79366 | 79367 |
| V2P1 (64K) | 4160,0,0,0 | `25 00 00 00 00 00 00 00` | 4160 | `00 00 00 00 00 00 00 00` | 0 | 0 |
| V2P2 (64K) | 4144,0,0,0 | `00 00 00 00 00 00 00 00` | 4144 | `00 00 00 00 00 00 00 00` | 0 | 0 |
| V3P1 (4K) | 65600,65601,65602,65603 | `24 00 00 00 00 00 00 00` | 65600 | `41 00 01 00 00 00 00 00` | 65602 | 65603 |
| V3P2 (4K) | 65616,65617,65618,65619 | `00 00 00 00 00 00 00 00` | 65616 | `51 00 01 00 00 00 00 00` | 65618 | 65619 |
| V4P1 (4K) | 69156,69157,69158,69159 | `f6 06 00 00 00 00 00 00` | 69156 | `25 0e 01 00 00 00 00 00` | 69158 | 69159 |
| V4P2 (4K) | 723036,723037,723038,723039 | `ba 06 00 00 00 00 00 00` | 723036 | `5d 08 0b 00 00 00 00 00` | 723038 | 723039 |

Checkpoint-record context (offsets identical format at 0x00-0x0F; given as corroboration only,
not one of the 9 audited pages):

| Vol | CHKP +0x10 (u64) | CHKP +0x60 (u64) |
|---|---|---|
| 1 | `69 02 00 00 00 00 00 00` = 617 | `69 02 00 00 00 00 00 00` = 617 |
| 2 | `2a 00 00 00 00 00 00 00` = 42 | `2a 00 00 00 00 00 00 00` = 42 |
| 3 | `2c 00 00 00 00 00 00 00` = 44 | `2c 00 00 00 00 00 00 00` = 44 |
| 4 | `fb 06 00 00 00 00 00 00` = 1787 | `fb 06 00 00 00 00 00 00` = 1787 |

---

## R2 = 0x28-0x2F

### (c) Bytes and the test

Pulled every page's 0x28-0x2F as a little-endian u64 and compared it against the **second**
of the four given reference LCNs (ref[1]):

- V1P1: R2 = 0x05+0x3c*0x100+0x01*0x10000 = 5+15360+65536 = **80901** == ref[1] (80901). Match.
- V1P2: R2 = 0x35+0x18*0x100+0x01*0x10000 = 53+6144+65536 = **71733** == ref[1] (71733). Match.
- V1P3: R2 = 0x05+0x36*0x100+0x01*0x10000 = 5+13824+65536 = **79365** == ref[1] (79365). Match.
- V2P1: R2 = 0 == ref[1] (0). Match (the 64K-cluster volume's reference only carries 1 live LCN; the tuple's unused slots read 0 on both sides).
- V2P2: R2 = 0 == ref[1] (0). Match.
- V3P1: R2 = 0x41+0x01*0x10000 = 65+65536 = **65601** == ref[1] (65601). Match.
- V3P2: R2 = 0x51+0x01*0x10000 = 81+65536 = **65617** == ref[1] (65617). Match.
- V4P1: R2 = 0x25+0x0e*0x100+0x01*0x10000 = 37+3584+65536 = **69157** == ref[1] (69157). Match.
- V4P2: R2 = 0x5d+0x08*0x100+0x0b*0x10000 = 93+2048+720896 = **723037** == ref[1] (723037). Match.

9/9 exact matches, 0 counterexamples. The same test on 0x20-0x27 (not one of the audited
ranges, checked for context) matches ref[0] on all 9 pages, and 0x30-0x37 / 0x38-0x3F match
ref[2]/ref[3]. So header bytes 0x20-0x3F are a 32-byte, 4x-u64 array that is byte-identical,
in order, to the 4 LCN values the parent used to reach the page; R2 is the second element of
that array.

### (a) Driver function(s), build(s), file:line, quoted line

Writer, all builds examined (17134, 26100.8115/8521/8972/9444/9549/9711/9818/9974,
29574/29659/29683) â€” normal-case B+-tree pages, function `CmsVolume::FormatPageHeader`
(17134 name) / `CmsVolume::FormatPageHeaderInternal` (renamed from 26100.x on; byte-identical
logic, `norm_sha256_16` group A/a across every 26100.x build read):

- `analysis/reports/v1.14.2/driver_export/page_header/FormatPageHeader/17134.c:22-24`:
  ```
  uVar1 = *(undefined8 *)(param_2 + 8);
  *(undefined8 *)(param_1 + 0x20) = *(undefined8 *)param_2;
  *(undefined8 *)(param_1 + 0x28) = uVar1;
  ```
- `analysis/reports/v1.14.2/driver_export/page_header/FormatPageHeaderInternal/26100.9818.c:34-36`
  (identical in `26100.8115.c:34-36`, `29574.c:` matching lines, `29659.c:` matching lines):
  ```
  uVar1 = *(undefined8 *)(param_2 + 8);
  *(undefined8 *)(param_1 + 0x20) = *(undefined8 *)param_2;
  *(undefined8 *)(param_1 + 0x28) = uVar1;
  ```

Also written by `CmsVolume::FormatSuperPageHeader` (single-physical-LCN "super" pages;
located in 26100.x and Insider builds, not located in 17134 under this name â€” 17134 uses
`FormatPageHeader` with the same tuple convention for every page type):
- `analysis/reports/v1.14.2/driver_export/page_header/FormatSuperPageHeader/26100.9818.c:24-25`:
  ```
  *(__int64 *)(param_1 + 0x20) = param_2;
  *(undefined8 *)(param_1 + 0x28) = 0;
  ```
  Here `param_2` is a single `__int64` LCN (not a tuple pointer) and 0x28 is hard-zeroed.

Reader: `CmsBPlusTable::CheckPage`, all builds (17134 through 29683):
- `analysis/reports/v1.14.2/driver_export/page_header/CheckPage/26100.9818.c`
  (from the printed body, the `memcmp` line):
  `iVar10 = memcmp(piVar5 + 8,param_1,0x20);` â€” `piVar5` is declared `int *`, so
  `piVar5 + 8` is byte offset 0x20 of the in-memory header; the call compares the
  **whole 0x20-0x3F range** (32 bytes, which contains R2) against the reference tuple
  (`param_1`) used to fetch the page, and the page is accepted only if this `memcmp`
  returns 0 (combined with the `"MSB+"` signature check and the `0xC` generation check
  on the same lines).
- `analysis/reports/v1.14.2/driver_export/page_header/CheckPage/17134.c`:
  `iVar4 = memcmp(piVar3 + 8,param_2 + 8,0x20);` â€” same 0x20-byte compare of the same
  range, on the 17134 build.

Origin of the tuple being written (where `param_2`/the reference argument comes from):
`CmsVolume::MakePageResident`, 26100.9818, line 613-615
(`analysis/reports/v1.14.2/driver_export/page_header/MakePageResident/26100.9818.c:613-615`):
```
FormatPageHeaderInternal
          (this,*(_SmsPageHeader **)(param_3 + 0x68),(_LCN_TUPLE *)param_3,
           (SmsBigIdentifier *)(local_1c0 + 0x178),0x2b42534d);
```
`param_3` is the `SmsPage` object being bound to the page; `(_LCN_TUPLE *)param_3` is the
page object's own lookup key, i.e. the same 4-LCN reference tuple that the caller used to
request this page. This is the code-side explanation for why the blind input's "the
reference's LCN values" land verbatim in the header.

### (b) Where the value comes from / what a reader does with it

R2 is **not independently sourced** â€” it is the 2nd 8-byte word of a 32-byte parameter
(`_LCN_TUPLE const & param_2`, a Ghidra/PDB-named union, 4x u64) that `FormatPageHeaderInternal`
/ `FormatPageHeader` copies verbatim into header bytes 0x20-0x3F (0x20â†0, 0x28â†1, 0x30â†2,
0x38â†3 of the tuple). The tuple itself is the reference the caller is currently using to
reach/bind this page (traced one level further back into `MakePageResident`, where it is
literally the `SmsPage` object's own key). On single-real-LCN "super" pages
(`FormatSuperPageHeader`), there is no tuple â€” only one `__int64` LCN is supplied and 0x28
(along with 0x30/0x38) is explicitly zeroed, matching the checkpoint record's 0x28-0x2F =
all-zero in every one of the 4 volumes read.

On read, `CmsBPlusTable::CheckPage` treats 0x20-0x3F (R2 included) as a self-consistency
field: it `memcmp`s it against the tuple used to fetch the page and only proceeds (continues
to the schema/row checks) when they match exactly; a mismatch there, together with a bad
`"MSB+"` signature or bad +0x0C generation value, is treated as the page not being this
page (the function returns failure, `-0x3ffffb90`/`-0x3ffffae8` depending on which check
failed) rather than any arithmetic being done on the value.

### (d) Conclusion for R2

- **What it is**: the second of four consecutive little-endian u64 "candidate LCN" values
  (bytes 0x20-0x3F) that mirror, byte-for-byte and in the same order, the reference the
  volume used to reach this page â€” i.e. a **self-identifying copy of (part of) the page's
  own address/reference**, placed in the page so a reader with only the page in hand can
  re-derive and check what it was supposed to be. On a page reached via a real single-LCN
  reference (the 64K-cluster volume's pages, and the checkpoint record), only the first
  slot (0x20-0x27) is live and R2 is explicitly zero.
- **Width/type**: 8 bytes, unsigned 64-bit little-endian, one element of a 4-element array.
- **Not settled by code+bytes alone**: the exact semantics of all four tuple slots
  (whether they are "4 redundant mirror copies of the same page" vs. "the page's parent
  reference packed as 4 sub-fields") is not determined here â€” I only traced that the tuple
  is copied verbatim from the caller's reference and `memcmp`'d back against it; I did not
  open the 48/72-byte B+-tree child-reference layout or the `_LCN_TUPLE` producer further
  up the call chain (out of scope: forbidden directories hold that). I also did not
  determine, from code alone, why the 64K-cluster volume's tuple carries only one live
  LCN while the 4K-cluster volumes carry four distinct ones (plausibly cluster-size- or
  checksum-mode-dependent reference width, but that inference is **not** verified here).

---

## R1 = 0x10-0x17

### (c) Bytes and the test

R1 as little-endian u64, and (as a cross-check) the same volume's checkpoint-record field
at +0x60 (the field 17134's `ReadLatestCheckpoint` is shown, in (a)/(b) below, to cache into
the very same volume field that R1 is sourced from):

| Page | R1 (u64) | Volume's CHKP +0x60 | R1 <= CHKP +0x60 ? |
|---|---|---|---|
| V1P1 | 0x3f+0x02*0x100 = 575 | 617 | yes |
| V1P2 | 0xe2+0x01*0x100 = 482 | 617 | yes |
| V1P3 | 0xe3+0x01*0x100 = 483 | 617 | yes |
| V2P1 | 0x25 = 37 | 42 | yes |
| V2P2 | 0 | 42 | yes |
| V3P1 | 0x24 = 36 | 44 | yes |
| V3P2 | 0 | 44 | yes |
| V4P1 | 0xf6+0x06*0x100 = 1782 | 1787 | yes |
| V4P2 | 0xba+0x06*0x100 = 1722 | 1787 | yes |

Prediction tested: if R1 is "the volume's running checkpoint-clock value captured at the
moment this page's header was last (re)written", it must never exceed the value the
*current* checkpoint record (reached from the same volume) carries at its own +0x60 â€” since
the checkpoint can only have been written at or after every page it now points to. 9/9
pages satisfy `R1 <= CHKP+0x60` on their own volume (strict superset check, no
counterexample). Separately, each volume's own checkpoint record's header field at **its
own** +0x10 equals **its own** +0x60 exactly (617/42/44/1787 all 4 volumes, shown above) â€”
consistent with the checkpoint record being a page whose header was formatted using the
volume's checkpoint-clock value at the same moment its payload +0x60 field was set to that
same value (see (b)).

### (a) Driver function(s), build(s), file:line, quoted line

Writer â€” all builds, same two formatter functions as R2:

- `analysis/reports/v1.14.2/driver_export/page_header/FormatPageHeader/17134.c:19-20`:
  ```
  *(undefined4 *)(param_1 + 0xc) = *(undefined4 *)(this + 0xb38);
  *(undefined8 *)(param_1 + 0x10) = *(undefined8 *)(this + 0x670);
  ```
  (direct 8-byte field read, 17134 does not call a wrapper here).

- `analysis/reports/v1.14.2/driver_export/page_header/FormatPageHeaderInternal/26100.9818.c:30-31`
  (identical in `26100.8115.c:30-31`, `26100.8521/8972/9444/9549/9711/9974` share the same
  `norm_sha256_16` group):
  ```
  _Var3 = GetCurrentCheckpointVirtualClock(this);
  *(__int64 *)(param_1 + 0x10) = _Var3;
  ```
- `analysis/reports/v1.14.2/driver_export/page_header/FormatPageHeaderInternal/29574.c` (direct field, no wrapper call, same as 17134):
  ```
  *(undefined8 *)(param_1 + 0x10) = *(undefined8 *)(this + 0x840);
  ```
- `analysis/reports/v1.14.2/driver_export/page_header/FormatPageHeaderInternal/29659.c` (direct field):
  ```
  *(undefined8 *)(param_1 + 0x10) = *(undefined8 *)(this + 0x810);
  ```
- `FormatSuperPageHeader/26100.9818.c:20-21` (single-LCN pages, e.g. the checkpoint record
  itself and the other roots formatted by this routine):
  ```
  _Var1 = GetCurrentCheckpointVirtualClock(this);
  *(__int64 *)(param_1 + 0x10) = _Var1;
  ```

`GetCurrentCheckpointVirtualClock` itself, decompiled in full (not just the driver_export
excerpt) from `analysis/static/decompiled/win11_26100_9818_7113ffc2/refs.decomp.c:151258`:
```
__int64 __thiscall CmsVolume::GetCurrentCheckpointVirtualClock(CmsVolume *this)
{
  return *(__int64 *)(this + 0x7f0);
}
```
and the 17134 equivalent free function, `analysis/static/decompiled/win10_e38fe4ac/refs_win10.decomp.c:176677` (`MsGetCurrentCheckpointVirtualClock`):
```
undefined8 MsGetCurrentCheckpointVirtualClock(longlong param_1)
{
  if (param_1 == 0) { return 0; }
  return *(undefined8 *)(param_1 + 0x670);
}
```
confirming `this+0x670` (17134) / `this+0x7f0` (26100.9818) is exactly the field
`FormatPageHeader`/`FormatPageHeaderInternal` read directly in the builds that don't call
the wrapper.

Where that cached volume field is itself set, found by following the callee:
`analysis/static/decompiled/win10_e38fe4ac/refs_win10.decomp.c:45475`, inside
`CmsVolume::ReadLatestCheckpoint` (function starts at line 45340, size 1349 bytes â€” the
index entry immediately above this address in `win10_e38fe4ac/refs_win10.decomp.index.tsv`
is `ReadLatestCheckpoint 1c00286b8 45340 1349`):
```
lVar5 = *(longlong *)(this + 0x5a8);
*(undefined8 *)(this + 0x670) = *(undefined8 *)(lVar5 + 0x60);
```
`lVar5` points to the just-`memcpy`'d, winning checkpoint-record copy (`this+0x5a8`, filled a
few lines earlier by `memcpy(*(void **)(this + 0x5a8), (void *)local_80[uVar11], ...)` from
whichever checkpoint slot was chosen). So: the volume caches **the chosen checkpoint
record's own +0x60 field** into `this+0x670`, and every page header's R1 is a copy of that
cached value as of the moment the page's header was (re)written.

### (b) Where the value comes from / what a reader does with it

R1 is sourced from a per-volume in-memory field (`CmsVolume+0x670` on 17134,
`CmsVolume+0x7f0` on 26100.9818, `+0x840` on 29574, `+0x810` on 29659 â€” offset moves
release to release as the `CmsVolume` object's layout changes, but the semantics is the
same field every time), which `ReadLatestCheckpoint` loads from the **active checkpoint
record's own payload field at +0x60** when the volume is mounted/the checkpoint is chosen.
`FormatPageHeader`/`FormatPageHeaderInternal`/`FormatSuperPageHeader` all copy this cached
value, unmodified, into every page's header +0x10 at the moment that page's header is
(re)formatted for writing. `CmsBPlusTable::CheckPage` does **not** read or compare header
+0x10 anywhere in its body (confirmed by re-reading the full function text above for both
17134 and 26100.9818 â€” the only header fields it checks are the `"MSB+"` signature, the
+0x0C generation value against `this+0xcf0`/`this+0xb38`, and the 0x20-0x3F tuple). So R1 is
written on every page-header format but is not part of the read-time acceptance test in the
functions read here; it is a recorded "as-of" stamp, not a validated one.

### (d) Conclusion for R1

- **What it is**: an 8-byte copy of the volume's current **checkpoint virtual clock** â€” the
  value the active checkpoint record carries at its own payload offset +0x60 â€” taken at the
  moment this page's common header was (re)written. It functions as a "this page's header
  was last formatted no later than checkpoint-clock N" stamp.
- **Width/type**: 8 bytes, little-endian (treated as `__int64` by the decompiler, i.e.
  realistically an unsigned monotonically-advancing counter given it only ever increases
  across the corpus here, same as the CHKP +0x60 field it is sourced from).
- **Not settled by code+bytes alone**: (1) I did not open the code that *advances* the
  checkpoint's own +0x60 field (where that counter is incremented) â€” that lives further up
  the checkpoint-write path, outside the two provided inputs and the specific functions
  pulled for this audit, so I cannot state from code what unit of work the clock counts
  (transactions, flush cycles, etc.) â€” only that it is the same clock the checkpoint record
  publishes at +0x60. (2) On the 64K volume both pages carry a strictly smaller or equal R1
  than 42/44 the checkpoint shows and one page reads exactly 0 â€” consistent with "never
  reformatted since volume creation, when the cached clock was still 0" but I have no
  code here that proves a freshly-created page's header is zero-initialized for this field
  versus having genuinely observed clock value 0 (`memset(param_1,0,0x50)` at the top of
  `FormatPageHeaderInternal`/`FormatSuperPageHeader` does zero the whole header first, so a
  0 is at least consistent with either explanation and the two are not distinguished by the
  code read). (3) Because `CheckPage` never inspects +0x10, I cannot say from code whether
  *any* reader elsewhere in the driver cross-checks this field against the live checkpoint
  (e.g. to detect a stale/torn page) â€” only that the two specific checking functions pulled
  here (`CmsBPlusTable::CheckPage`, both builds) do not.

Sat Nov 28 20:52:28 UTC 2026
