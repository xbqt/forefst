# Independent static reading: ReFS superblock (SUPB) functions

Scope: `analysis/reports/v1.14.2/driver_export/supb/` exports only, plus their
IDENTITY.tsv grouping, for `ReadSuperBlock`, `ValidateSuperBlock`, `ChooseSuperBlock`,
`MoveSuperBlock`, `ScrubSuperblock`, `FormatSuperPageHeader`, and the self-checksum function
(`ComputeOrVerifySelfChecksumBlock` / its two template instantiations). No disk image was opened.
Builds read in detail: 17134, 26100.8115, 26100.9818, 29574; other builds checked against
IDENTITY.tsv groups and spot-diffed where a group boundary falls between the detail builds.

Notation: offsets below are **byte offsets into a superblock buffer/page** (one allocated,
in-memory copy of the structure), unless a line is explicitly marked "CmsVolume object field"
(offsets into `this`, the `CmsVolume` C++ object — not on-disk superblock bytes). `param_4` /
`param_3` naming follows each function's own decompiled signature, cited per build.

---

## 1. Byte offsets touched by each function

### 1.1 `ReadSuperBlock`

IDENTITY groups: 17134=A (alone), {26100.8115,26100.8521}=B, {26100.8972,...,26100.9818}=C,
29574=D, 29659=E, 29683=F. B and C were diffed directly (`ReadSuperBlock/26100.8115.c` vs
`ReadSuperBlock/26100.9818.c`): the only differences are label renumbering, `MsKmeClearCascadesZoneInfo`
vs `operator_delete` on the free path, and `memcpy`→`memmove` — no offset differs. So B≈C for every
offset claim below; 26100.8115 is cited for both.

| Offset | Size | R/T/W | What the code does | Citation |
|---|---|---|---|---|
| (whole buffer, `1<<(this+0x40)` bytes) | copy-size | W | `memset(buf,0,size)` immediately after allocating each of the 3 copy buffers | 17134 L95; 26100.8115 L108; 29574 L93 |
| +0x50 | — (len not shown here) | R (via callee) | passed to `CalculateVolumeSignature((uchar*)(buf+0x50))` after each copy is read, and to `SetupVolumeSignature(this,(uchar*)(buf+0x50))` once the winner is picked — both are separate callees, not analysed here, so only the call-site offset is attested | 17134 L149, L211; 26100.8115 L139, L194; 29574 L121, L201 |
| +0x68 | 8 | T | the running "best" buffer and the just-read candidate buffer are passed to `ChooseSuperBlock(best,candidate,1)`, which compares their +0x68 fields (see §1.3) | 17134 L169; 26100.8115 L160; 29574 L163 |
| (whole buffer) | copy-size | W | once a winner is chosen and `local_108/local_124 != 2` (i.e. not all three copies already agreed) and the volume is not marked read-only (CmsVolume-field test, not a buffer offset), every non-winning buffer is overwritten with `memcpy`/`memmove` of the winner's full buffer | 17134 L222; 26100.8115 L204; 29574 L213 |
| (see `FormatSuperPageHeader`/`FormatPageHeader`, §1.6) | — | W | called on each rewritten (non-winning) buffer, with that buffer's own LCN | 17134 L229; 26100.8115 L207; 29574 L215 |
| (see self-checksum function, §1.7) | — | R/W | called on each rewritten buffer afterwards | 17134 L235; 26100.8115 L213; 29574 L220 |
| +0x70 | 4 (u32) | R | read from the **winning** buffer once, used as an offset into that same buffer: `buf + *(u32*)(buf+0x70)` | 17134 L259; 26100.8115 L231; 29574 L259 |
| +(value at +0x70) and +(value at +0x70)+8 | 8 + 8 | R | two consecutive 8-byte values at that computed location are read in a 2-iteration loop and copied out to CmsVolume-object fields (`this+0x5b8`/`this+0x6d8`/`this+0x6c0`, stride 0x58/0x68/0x80 — CmsVolume fields, not buffer offsets) | 17134 L255-267; 26100.8115 L229-239; 29574 L257-267 |

Note: `ReadSuperBlock` hands the buffer pointer, size, the candidate's own LCN (packed as a
4-qword `_LCN_TUPLE` = `{LCN,0,0,0}`), and the `ValidateSuperBlock`/`ChooseSuperBlock` function
pointers into `ReadAndRepairSelfChecksumBlock`, a callee not in the exported set. Any offset that
callee itself might test on the buffer before invoking those callbacks is **not analysed here**
(out of the requested scope) — flagged again in the ambiguous section at the end.

### 1.2 `ValidateSuperBlock`

Identical logic byte-for-byte across 17134 / 26100.8115 / 26100.9818 / 29574 (only the
self-checksum call's argument shape changes with the template). Read in full for all four.

| Offset | Size | R/T/W | What the code does | Citation |
|---|---|---|---|---|
| +0x78 | 8 (one qword in templated builds) / 4+4 (two u32 in 17134, passed by the caller) | R | the self-checksum blob's {offset,size} descriptor, forwarded into the self-checksum function | 17134 L24-25; 26100.8115/9818 L24; 29574 L23-24 |
| +0x20..+0x3F | 32 | T | `memcmp(buf+0x20, param_4, 0x20)` — compared against the caller-supplied `_LCN_TUPLE` (own LCN padded with zeros) | 17134 L29; 26100.8115/9818 L28; 29574 L26 |
| +0x04 | 1 | T | `*(char*)(buf+4) != 0` | 17134 L30; 26100.8115/9818 L29; 29574 L27 |
| +0x74 | 4 | T | `*(int*)(buf+0x74) == 2` | 17134 L30; 26100.8115/9818 L29; 29574 L27 |
| +0x70 | 4 (u32) | R + T | read as `uVar1`; tested `uVar1 > 0xBF` and `uVar1+0x10 <= bufferSize` | 17134 L31-32; 26100.8115/9818 L30-31; 29574 L28-29 |
| +(uVar1) and +(uVar1)+8 | 8 each, up to 2 entries | R + T | a tight loop reads up to two consecutive 8-byte values starting at `buf+uVar1`; each is tested `> 0x1e` and `<= (CmsVolume totalClusters − 3)` (the cluster-count comparand is a CmsVolume field, not a buffer offset); the function returns "valid" (1) only once **two** such entries pass | 17134 L34-40; 26100.8115/9818 L32-39; 29574 L31-38 |

Overall result: returns 0 (invalid) unless the self-checksum call succeeds, the +0x20 identity
matches, +0x04 is nonzero, +0x74 equals 2, and two in-range longlongs are found starting at the
offset named by +0x70.

### 1.3 `ChooseSuperBlock`

Same logic in every build read (17134, 26100.9818, 29574 all read verbatim; IDENTITY.tsv groups
A={17134} and B={26100.8115...26100.9818, 29574, 29659, 29683} — the latter all share one
normalised hash, confirmed identical for 26100.9818 vs 29574 above).

| Offset | Size | R/T/W | What the code does | Citation |
|---|---|---|---|---|
| +0x68 (on both `param_1` and `param_2` buffers) | 8 each | R + T | the two values are compared; the function returns `GenericGreaterThan`(1) if `param_1`'s value is strictly larger, `GenericLessThan`(0) if `param_2`'s is strictly larger, otherwise `GenericEqual`(2) (also returned if the two pointers are identical or `param_3==0`) | 17134 L12-18; 26100.9818 L12-19; 29574 L12-18 |

No other offset is touched.

### 1.4 `MoveSuperBlock`

Read in full for 17134, 26100.9818, 29574; IDENTITY groups A(17134)/B(8115,8521)/C(8972..9818)/D(29574)/E(29659)/F(29683) — B and C were not independently diffed here, but the three builds read directly already cover the span.

| Offset | Size | R/T/W | What the code does | Citation |
|---|---|---|---|---|
| (whole buffer) | copy-size | W | allocate one buffer (`ExAllocatePoolWithTag`/`operator_new`), `memset` to zero | 17134 L41-46; 26100.9818 L38-43; 29574 L39-44 |
| (see `ReadAndRepairSelfChecksumBlock`, out of scope) | — | R | reads LCN 0x1e (the volume's "current"/primary copy) via that callee before doing anything else | 17134 L61-65; 26100.9818 L58-61; 29574 L52-55 |
| +0x68 | 8 | R + W | `*(longlong*)(buf+0x68) = *(longlong*)(buf+0x68) + 1;` — the clock/generation field read back from LCN 0x1e is incremented by exactly 1 | 17134 L71; 26100.9818 L67; 29574 L61 |
| (see `FormatPageHeader`/`FormatSuperPageHeader`, §1.6) | — | W | called once per destination copy, stamping that copy's own target LCN | 17134 L80; 26100.9818 L72; 29574 L64 |
| (see self-checksum function, §1.7) | — | R/W | called once per destination copy immediately after the header stamp, over the **same buffer**, now reused for all three on-disk copies in turn | 17134 L85-87; 26100.9818 L77; 29574 L69 |

So `MoveSuperBlock` is: read the current copy (LCN 0x1e) once, bump its +0x68 generation field by
1 in memory, then re-stamp and re-checksum that one in-memory buffer three times (once per target
LCN) and write it out three times.

### 1.5 `ScrubSuperblock`

Read in full for 17134, 26100.8115 (not shown above but checked — identical shape to 29574 aside
from field offsets on `this`), 29574.

`ScrubSuperblock` does **not** itself touch any superblock buffer offset. It reads only
`CmsVolume`-object fields (`this+0x38` or an alternate cluster-count field depending on a flag
bit, `this+0xb5c`/`this+0xd84`/`this+0xd88`) and `_SmsScrubContext` fields, builds a `uVar2` flags
value, and calls `ReadSuperBlock(this, param_1, clusterCount, uVar2, p_Var1, parityExtentData)`.
All buffer-offset work happens inside `ReadSuperBlock` (§1.1). Citation: 17134 L20-34; 26100.8115
(grep-equivalent); 29574 L19-32.

Useful side fact for §3: the `clusterCount` argument `ScrubSuperblock` passes as `ReadSuperBlock`'s
`param_2` (used there to build the candidate LCNs `{0x1e, param_2-2, param_2-3}`) is read from
`this+0x38` (or `this+0xc98`/`this+0xfe8` under a flag) — i.e. the volume's total-cluster count
(a `CmsVolume` object field, not a disk byte).

### 1.6 `FormatSuperPageHeader` (26100.x / 29574+) and `FormatPageHeader` (17134, same role, different name, called as a plain callee — not one of the 7 export folders, but visible inline in `ReadSuperBlock`/`MoveSuperBlock`)

IDENTITY groups for `FormatSuperPageHeader`: A = all 26100.x (8115..9818, byte-identical), B=29574,
C=29659, D=29683 — all distinct hashes, but the only differences found (diffing 26100.8115 vs
29574 directly) are which `CmsVolume` field numbers feed the writes (e.g. `this+0xcf0` vs
`this+0xd40`, and two inlined field reads replacing two function calls) — **every target buffer
offset is identical**.

| Offset | Size | R/T/W | What the code does | Citation |
|---|---|---|---|---|
| +0x00..+0x4F | 80 | W | `memset(buf,0,0x50)` first | 26100.8115 L16; 29574 L15 |
| +0x00 | 4 | W | page-signature parameter (e.g. `0x42505553` = the caller's `param_3`) | 26100.8115 L17; 29574 L16 |
| +0x04 | 1 | W | constant `0x2` | 26100.8115 L26; 29574 L25 |
| +0x08 | 1 | W | `min(CmsVolume-field, 0xFF)` (CmsVolume `this+0xd54` in 26100.8115, `this+0xda4` in 29574) | 26100.8115 L29-33; 29574 L26-30 |
| +0x0C | 4 | W | copy of a `CmsVolume` field (`this+0xcf0` in 26100.8115, `this+0xd40` in 29574) | 26100.8115 L18; 29574 L17 |
| +0x10 | 8 | W | a "checkpoint virtual clock" value — via `GetCurrentCheckpointVirtualClock(this)` call in 26100.8115, inlined as a read of `this+0x840` in 29574 | 26100.8115 L20-21; 29574 L18 |
| +0x18 | 8 | W | a "tree-update virtual clock" value — via `GetCurrentTreeUpdateVirtualClock(this)` in 26100.8115, inlined as `this+0x850` in 29574 | 26100.8115 L22-23; 29574 L19,22 |
| +0x20 | 8 | W | the destination copy's own target LCN (the function's `param_2`) | 26100.8115 L24; 29574 L20 |
| +0x28, +0x30, +0x38 | 8 each | W | zero | 26100.8115 L25,27-28; 29574 L21,23-24 |

17134's `FormatPageHeader` is called with an explicit `_LCN_TUPLE*` argument instead of a raw LCN,
but the visible target writes at the call sites (`ReadSuperBlock`/`MoveSuperBlock`, §1.1/§1.4)
build that tuple as `{ownLCN,0,0,0}` immediately beforehand (e.g. 17134 `MoveSuperBlock` L75-80:
`local_98[1]=0; local_98[2]=0; local_98[3]=0; local_98[0]=_Var1;`), so the net effect at +0x20 is
the same single 8-byte LCN write with the tuple's remaining 24 bytes landing at +0x28/+0x30/+0x38,
consistent with the 26100.x/29574 reading above. `FormatPageHeader`'s own body was not exported to
this folder and was not independently re-decompiled, so the +0x00/+0x04/+0x08/+0x0C/+0x10/+0x18
writes for 17134 specifically are inferred from this consistency, not read directly in its own
function body — flagged in the ambiguous section.

### 1.7 Self-checksum function (`ComputeOrVerifySelfChecksumBlock` / `<struct_SmsCheckpointRecord>` / `<struct_SmsSuperBlock>`)

Three differently-named/overloaded forms exist depending on build (see IDENTITY.tsv per folder);
17134 only has the untemplated form, 26100.8115-26100.9818 only have the
`<struct_SmsCheckpointRecord>` form, 29574/29659/29683 only have the `<struct_SmsSuperBlock>`
form. All three were read in full (17134, 26100.8115, 29574).

The function receives — directly in 17134/`ValidateSuperBlock`'s call, or via a
`SmsValuePointerT<LcnWithChecksum,...>` value in the templated forms — a **blob offset** and a
**blob size** that were read by the *caller* from buffer+0x78 (low 32 bits) / buffer+0x7c (high 32
bits of the same qword, or the second u32 in 17134's two-arg form). The function itself does not
re-read +0x78/+0x7c; it receives those two numbers already extracted. Let `blob = buffer + offset`.

| Offset (blob-relative) | Size | R/T/W | What the code does | Citation |
|---|---|---|---|---|
| blob+0x00..blob+(blobSize-1) | blobSize | W (zero) | `memset(blob, 0, blobSize)` — the entire self-checksum blob is zeroed before the digest is (re)computed | 17134 L83; 26100.8115 L76; 29574 L69 |
| blob+0x00..blob+0x1F | 32 | R (saved before zero) then W (restored, but with the *caller's* `_LCN_TUPLE` substituted, not the original bytes) | the 4 qwords here are read/saved, then after the digest step overwritten with `param_4`'s 4 qwords (the candidate's own LCN padded with zeros) | 17134 L99-106; 26100.8115 L94-99; 29574 L60-68,87-90 |
| blob+0x20..blob+0x27 | 8 | R (saved) then W (restored/adjusted) | an 8-byte header: byte at blob+0x23 acts as a "digest start offset" relative to blob+0x20 (observed value 8 in every build read — explicitly set to `0x8` in 26100.8115 L101); the dword at blob+0x24 is the digest/trailing-data length, carried through unchanged | 17134 L80-81,104; 26100.8115 L68,73-75,100-101; 29574 L57,60-64,87-91 |
| blob+0x28 (= blob+0x20+the offset byte, 0x28 in every build read) for `length` bytes (the dword at blob+0x24) | variable (≤0x80 in 17134's bound check, ≤0x20 in 26100.8115's) | R (saved before zero) then W (overwritten with the freshly computed digest) | the pre-existing digest/trailing bytes are copied out to a stack scratch buffer before the zero, and the *new* digest bytes are written back here after the checksum call | 17134 L82,107; 26100.8115 L75,102-103; 29574 L64 (via `SmsChecksumBlob::CopyFrom`) |

**Checksum coverage**: the digest/verify call itself is always given `(buffer, bufferSize)` —
i.e. the **whole buffer** (not just the part outside the blob) — while the blob (including the
digest bytes) is zero at that moment. Citations: 17134 L86-91 (`GenerateChecksum(this_00, this,
param_2, param_3, 0, &local_d8)` with `param_2`=buffer, `param_3`=buffer size); 26100.8115 L77-89
(vtable calls at `this_00+0x10`/`this_00+0x20` with one descriptor `{param_2,uVar5}` =
`{buffer,bufferSize}`); 29574 L72-86 (vtable calls at `this_00+0x18`/`this_00+0x30` with one
descriptor `{param_1,uVar6}` = `{buffer,bufferSize}`).

**Algorithm selection** (what the code shows, not what the names imply):
- 17134: `uVar3 = 8` if `*(int*)(this+0x40) == 0xc`, else `uVar3 = 0x10`; `this_00 =
  *(ptr*)(uVar3 + CmsChecksum::MetadataChecksumTable)` — i.e. the checksum object is looked up in a
  table **indexed by whether the volume's cluster-size-shift field equals 0xc** (17134 L41-44,
  51-52). The function then compares the looked-up object's vtable slot at +0x18
  (compute-init) / +0x50 (compute) against two named template instantiations,
  `CmsCrc32<...Crc32C_Intrinsic...>` and `CmsCrc32<...Crc32C_ClMulIntrinsic...>` (17134 L62-64,
  86-89): if the vtable slot matches, it calls the CRC32-C implementation directly; otherwise it
  calls through the vtable (`(**(code**)(*(longlong*)this_00+0x18))()` / `+0x50`), which is the
  path any other installed algorithm (not shown/decoded here) would take. **What populates
  `MetadataChecksumTable`, and hence which algorithm is actually installed for a given volume
  (e.g. from VBR+0x2A), is not shown in this function.**
- 26100.8115/26100.9818: `this_00 = *(CmsChecksum**)(this+0xdd0)` — a single `CmsVolume` field is
  dereferenced directly (no table index visible in this function), then a fixed vtable slot is
  called (`+0x10` to compute, `+0x20` to verify). No algorithm-selecting test is visible in this
  function at all; selection, if any, happened wherever `this+0xdd0` was populated — **not shown
  here**.
- 29574: `this_00 = *(CmsChecksum**)(this+0xe20)`, vtable slots `+0x18` (compute) / `+0x30`
  (verify) — same pattern as 26100.x, no in-function algorithm test. Additionally, only on a
  successful **verify** (`param_6 != 0`), it calls `MsKmeAuthorizeSelfChecksumBlock(vcb,
  blob+0x20+offsetByte, lengthDword)` (29574 L95-100) — a step with no counterpart in the
  26100.x `<struct_SmsCheckpointRecord>` form read above. This is a build difference, not a
  naming artifact: the extra call is present in the 29574 object code, absent in 26100.8115's/
  26100.9818's.

---

## 2. Size of one copy

One superblock copy is exactly `1 << (*(int*)(CmsVolume+0x40) & 0x3f)` bytes — a single volume
**cluster** (whatever the volume's cluster size is; `CmsVolume+0x40` is also the field tested
`== 0xc` to pick a checksum-table slot in §1.7, consistent with it holding a cluster-size-shift
value such as `0xc` for 4 KiB clusters).

This is computed, and used to size the buffer allocation/zeroing/I-O, in:
- `ReadSuperBlock`: 17134 L72 (`local_e8 = 1L << ((byte)*(undefined4*)(this+0x40) & 0x3f)`);
  26100.8115 L72 (`local_100 = ...`); 29574 L56 (`local_110 = ...`). The same value sizes the
  `ExAllocatePoolWithTag`/`make_unique_oversize` allocation and the `memset` for each of the 3
  candidate buffers (17134 L89,95; 26100.8115 L92,108; 29574 L77,93), and is the length passed to
  the eventual `memcpy`/`memmove` full-buffer repair copy (17134 L222; 26100.8115 L204; 29574
  L213).
- `MoveSuperBlock`: 17134 L39 (`uVar8 = 1 << (... & 0x1f)`); 26100.9818 L32; 29574 L32 — same
  expression, sizes the single allocated buffer that gets reused for all three on-disk copies.

So: **one copy = one cluster** (not one page in the "16 KiB/64 KiB page" sense recorded elsewhere
in the project reference for other ReFS structures — this function family sizes itself off the
cluster-size field directly, not a separately-tracked page size). No other size computation (e.g.
a fixed `0x1000`/`0x4000` constant) was found for the copy size in any of the 7 functions in any
build read.

---

## 3. Copy locations, read order, choice, and handling of non-chosen copies

### Locations and order
Three candidate LCNs are built, in this fixed order, every build read:

```
index 0: LCN 0x1e            (= 30 decimal)
index 1: LCN (param_2 - 2)
index 2: LCN (param_2 - 3)
```

where `param_2` is `ReadSuperBlock`'s/`ScrubSuperblock`'s cluster-count argument. Citations:
17134 L99-108 (`local_70[3]=0x1e`, then two more values `param_2-2`, `param_2-3` written by a
decrementing loop); 26100.8115 L110-119 (`local_d0[3]=0x1e`, then `local_d0[4]=param_2-2`,
`local_d0[5]=param_2-3`); 29574 L95-98 (`local_e0[0]=0x1e; local_e0[1]=param_2-2;
local_e0[2]=param_2-3;` directly). The read/repair loop then iterates index 0,1,2 in that order
(17134 L135-202; 26100.8115 L120-184/126-184; 29574 L106-191), i.e. **LCN 30 is always read
first**, then the second-to-last cluster of the volume, then the last-but-two.

`param_2` itself (the volume's total cluster count used to derive indices 1 and 2) is supplied by
`ScrubSuperblock` as a `CmsVolume`-object field: `this+0x38` normally, or `this+0xc98` (17134) /
`this+0xfe8` (29574) when a flag bit in another `CmsVolume` field is set (§1.5).

### Choice rule
For each newly-read, successfully-validated candidate (i.e. `ValidateSuperBlock` returned true
and the self-checksum/repair step did not report a total device failure, §1.2), the running "best"
buffer and the candidate are passed to `ChooseSuperBlock(best, candidate, 1)` (§1.3), which
compares their **+0x68** fields: the candidate becomes the new "best" only if its +0x68 is
strictly greater than the current best's; on a tie, the earlier/lower-index buffer is kept and a
tie counter is incremented; if a candidate's +0x68 is smaller, the current best is kept. This is
exactly the pattern 17134 L167-183 / 26100.8115 L155-168 / 29574 L161-176 implement (the exact
bookkeeping differs cosmetically by build, but the net rule — pick the candidate with the larger
+0x68, ties keep the earlier one and increment a counter — is identical in all three).

A copy that fails validation outright (checksum/structure check fails and is not repaired in
flight) is simply never made "best"; it falls through the `else` branch that records an error
count and leaves the running best unchanged (17134 L185-197; 26100.8115 L170-178; 29574 L178-186).

### Handling of non-chosen copies
After all three are read, if the tie counter did not reach 2 (i.e. not all three copies already
agreed) and the volume is not read-only (a `CmsVolume`-field flag test, not a buffer offset:
`this+0xb5c & 2`/`this+0xd34 & 2`/`this+0xd84 & 2`), every buffer **other than the chosen one** —
whether it lost the +0x68 comparison, tied-but-wasn't-first, or failed validation outright — is:

1. fully overwritten with a byte-for-byte copy of the chosen buffer (`memcpy`/`memmove`, whole
   copy-size bytes: 17134 L222; 26100.8115 L204; 29574 L213);
2. re-stamped with `FormatPageHeader`/`FormatSuperPageHeader` using **that copy's own target LCN**,
   not the chosen copy's LCN (§1.6);
3. re-checksummed via the self-checksum function (§1.7), which recomputes the digest over the
   whole (now re-stamped) buffer and re-embeds that copy's own LCN as the identity stamp;
4. optionally registered with `CmsThinProvisioning::MapRange` if a thin-provisioning flag bit is
   set (a `CmsVolume`-field test, e.g. `this+0xb5c & 0x1000`);
5. written out to its own on-disk LCN via `SyncIo`/`MsKmeSynchronousWrite`/an I/O-run pair
   (17134 L247-248; 26100.8115 L223-224; 29574 L236-253).

So a disagreeing or failed copy is actively repaired in place during a read, not merely flagged.

`MoveSuperBlock` (§1.4) does the analogous thing deliberately and unconditionally for all three
copies at once: it reads the LCN-0x1e copy once, bumps its +0x68 by 1, then re-stamps,
re-checksums and rewrites the *same* in-memory buffer three times, once to each of the three
candidate LCNs built the same way as above — i.e. it is how all three copies get a new, larger
+0x68 "generation" together (so a subsequent `ReadSuperBlock`/`ChooseSuperBlock` pass will prefer
any copy over a stale pre-move one).

---

## 4. Offsets 0x60-0x67 and 0x80-0xBF

**Search performed**: `grep -nE '0x6[0-7]\b|0x[89][0-9a-f]\b|0xa[0-9a-f]\b|0xb[0-9a-f]\b'` over
every non-`.norm.c` export file in all 8 function folders, across all 11 builds (`17134`,
`26100.8115`, `26100.8521`, `26100.8972`, `26100.9444`, `26100.9549`, `26100.9711`, `26100.9818`,
`29574`, `29659`, `29683`) — i.e. an exhaustive literal search for the hex ranges `0x60`-`0x67` and
`0x80`-`0xbf` in every decompiled line belonging to any of the 7 target functions in every build
exported to this folder. (`26100.9974` is marked "not located" in every IDENTITY.tsv and has no
file to search.)

**Result**: zero matches that are a buffer-offset access. The only hits in that numeric range are:
- `memset(&uStack_f0,0,0xa0)` — a **stack**-local scratch-buffer size, not a superblock-buffer
  offset (17134 `ComputeOrVerifySelfChecksumBlock` L39);
- `*(uint*)(_Dst+0x24) < 0x81` — a **size bound check** on the digest/trailing-data length field
  (§1.7), not an access at offset 0x81 (17134 L80);
- `(**(code**)(*(longlong*)this_00+0x80))(this_00)` — a **vtable slot number** on the checksum
  *algorithm object* (`this_00`), not an offset into the superblock buffer (17134 L97);
- `lVar10 = lVar13*0x80` — an index **stride** into a `CmsVolume`-object array (per-copy "extra
  data" vector, §1 note under 29574's `ReadSuperBlock`), not a superblock-buffer offset
  (29574/29659/29683 `ReadSuperBlock`);
- `if (0xbf < uVar5/uVar6)` and `if (0xbf < uVar1)` in `ValidateSuperBlock` — both are **minimum
  size/threshold comparisons** (the buffer must be bigger than 0xBF bytes; the value read from
  +0x70 must be bigger than 0xBF) — not reads of bytes located at offset 0xBF itself.

So: **no byte at offsets 0x60-0x67 or 0x80-0xBF of a superblock buffer is read, tested, or
written by any of the 7 functions, in any of the 11 builds exported to this folder.** Those
sub-ranges are not carried anywhere by these functions either — they are never copied into a
checksum blob, never compared, never passed to a callee as a sub-range (the only *whole-buffer*
operations that necessarily touch every byte, including 0x60-0x67/0x80-0xBF, are: the initial
`memset` to zero on allocation (§1.1), the self-checksum's "cover the whole buffer" digest call
(§1.7), and the full-buffer `memcpy`/`memmove` repair copy (§1.1/§1.3) — none of which treats
0x60-0x67/0x80-0xBF as a distinguished sub-range; they move/hash/zero it only as part of "the
whole buffer").

The nearest named fields bracketing these gaps, as established in §1: +0x50 (passed to
`CalculateVolumeSignature`/`SetupVolumeSignature`), +0x68 (the generation/clock field compared by
`ChooseSuperBlock` and incremented by `MoveSuperBlock`), +0x70 (an offset field, read and used to
locate a small table), +0x74 (a field tested `==2`), +0x78/+0x7c (the self-checksum blob's
offset/size descriptor), and the requirement (`ValidateSuperBlock`, +0x70 bound check) that
anything the +0x70 field points to, and by extension the self-checksum blob itself, start no
earlier than offset 0xC0. Offsets 0x60-0x67 and 0x80-0xBF fall in the un-named gaps between these
and are not decoded by any of the 7 functions.

---

## 5. The self-checksum: coverage, zeroing, digest location, algorithm selection

(Full citations already given in §1.7; this section restates the answer directly.)

- **Bytes covered by the checksum/digest computation**: the **entire buffer** passed in
  (`buffer`, `bufferSize` — i.e. the whole one-cluster copy, offset 0x00 through `bufferSize-1`),
  not a sub-range. Citations: 17134 L86-91; 26100.8115 L77-89; 29574 L72-86 (each passes a single
  `{pointer,length}` descriptor equal to `{buffer, bufferSize}` to the compute/verify call).

- **Bytes zeroed/skipped before computing**: the entire self-checksum **blob** — located at
  `buffer + offset` where `offset`/`size` come from buffer+0x78/+0x7c (read by the caller, §1.7) —
  is `memset` to zero for its full declared size immediately before the compute/verify call (17134
  L83; 26100.8115 L76; 29574 L69). This necessarily includes the blob's own identity bytes
  (blob+0x00..0x1F), its header word (blob+0x20..0x27), and its digest/trailing-data bytes
  (blob+0x28 onward) — all zero at the moment the digest is computed over the whole buffer, so the
  digest is self-referential-safe (it never depends on its own previous value).

- **Where the digest is stored**: after the compute/verify call, the function restores
  blob+0x00..0x1F to the **caller-supplied** `_LCN_TUPLE` (not the value that was on disk before —
  this is the candidate copy's own LCN, zero-padded to 4 qwords), restores/sets the header word at
  blob+0x20..0x27 (byte at blob+0x23 observed as `8` in every build read — explicitly assigned in
  26100.8115 L101; the dword at blob+0x24 carries the digest/trailing length), and writes the
  freshly computed digest bytes at **blob+0x28** (= blob+0x20 + the offset byte) for the length
  given by that dword. Citations: 17134 L99-107; 26100.8115 L94-103; 29574 L87-91 (via
  `SmsChecksumBlob::CopyFrom`).

- **How the algorithm is selected**: not fully shown in any single function body.
  - 17134 looks up a `this_00` checksum object from `CmsChecksum::MetadataChecksumTable`, indexed
    by whether `CmsVolume+0x40` (the cluster-size-shift field) equals `0xc` (index 8) or not
    (index 0x10) (17134 L41-44,51-52), then compares that object's own vtable slots against two
    named CRC32-C template instantiations to decide a direct call vs. an indirect vtable call
    (17134 L62-64, 86-89). This shows *that* a per-cluster-size table exists and *that* a
    fast-path/generic-path split exists for (at least) CRC32-C, but **not** what populates the
    table for a given volume (e.g. a VBR checksum-type field) — that assignment is not in this
    function.
  - 26100.8115/26100.9818 and 29574 each simply dereference one fixed `CmsVolume` field
    (`this+0xdd0` / `this+0xe20`) to get `this_00`, then call a fixed vtable slot
    (compute: `+0x10`/`+0x18`; verify: `+0x20`/`+0x30`) with no algorithm-identifying test visible
    at all in this function — the algorithm is whatever object was stored at that field earlier,
    which is **not shown in the code read** for this task.
  - 29574 additionally calls `MsKmeAuthorizeSelfChecksumBlock` after a successful verify
    (29574 L95-100), a step absent from 26100.8115's/26100.9818's `<struct_SmsCheckpointRecord>`
    form — a genuine build difference in these export files, not a renaming artifact.

---

## Ambiguous / not determined from the code read

1. **`ReadAndRepairSelfChecksumBlock`** is the callee that actually performs the per-copy I/O and
   invokes `ValidateSuperBlock`/`ChooseSuperBlock` as callback pointers; it is not one of the 7
   exported functions and was not independently decompiled/read for this task. Any buffer-offset
   access it performs on its own (before or around calling the two callbacks) is not covered by
   §1 or by the §4 exhaustive search, which was scoped to the 7 named functions only.
2. **17134's `FormatPageHeader`** function body itself was not exported to this folder (only
   `FormatSuperPageHeader`, present from 26100.x onward, was). The offset table given for 17134 in
   §1.6 is inferred from how its call sites in `ReadSuperBlock`/`MoveSuperBlock` build the
   `_LCN_TUPLE` argument, cross-checked against the directly-read 26100.x/29574 bodies — not read
   directly in `FormatPageHeader`'s own disassembly/decompilation.
3. The exact register-level meaning of the two `{pointer,length}` argument pairs passed to the
   checksum object's vtable compute/verify slots (§1.7) — specifically, whether the second
   argument is genuinely a second input to be hashed together with the buffer, or an
   output-descriptor for the digest, or both depending on mode — is inferred from where the
   *results* land (the digest bytes end up at blob+0x28 after the call) rather than from a
   directly-labelled "output" parameter; Ghidra's decompilation of these indirect/vtable calls
   does not show a parameter name or direction.
4. In 17134's `ReadSuperBlock`/`MoveSuperBlock`, the single-argument call shown for the templated
   self-checksum function in 26100.x/29574 builds (e.g. `ComputeOrVerifySelfChecksumBlock<struct_
   SmsCheckpointRecord>(this)`) is Ghidra's rendering of a call whose other arguments are already
   sitting in the right registers/stack slots from the immediately preceding statements; the
   full argument list (buffer, size, LCN tuple, the +0x78/+0x7c descriptor, compute/verify flag)
   is inferred by analogy with `ValidateSuperBlock`'s explicit call (where all arguments are
   printed), not read as literal text at that specific call site.
5. The precise semantics of the byte at blob+0x23 (observed consistently as the value `8`, i.e.
   "digest starts 8 bytes after blob+0x20") and of the 3 bytes at blob+0x20..0x22 (preserved
   across zero/recompute, but never shown being tested or used for anything inside these 7
   functions) are not explained by any code in this read — described here only as "preserved
   bytes", not interpreted.
6. `CalculateVolumeSignature`/`SetupVolumeSignature` (called on buffer+0x50) and the two
   "virtual clock" getters written into `FormatSuperPageHeader`'s +0x10/+0x18 are named functions
   not opened in this task; only the call-site offset (where their result lands, or what pointer
   they are given) is attested, not what range of bytes they themselves read beyond that pointer.

File written: `analysis/reports/v1.14.2/audit_supb/INDEPENDENT_READING_SUPB.md`
