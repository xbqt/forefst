Start (UTC): Sat Nov 28 21:22:30 UTC 2026

# Independent second reading: ReFS checkpoint record (CHKP)

Scope note: read-only, driver decompilations only. No disk image was opened. Three builds cited
throughout: **17134** (v3.4), **26100.9818** (v3.14), **29574** (Insider v3.14+). All file:line
citations are to files under `analysis/reports/v1.14.2/driver_export/chkp/`,
`.../driver_export/page_header/`, `.../driver_export/supb/`, or
`analysis/static/decompiled/<dir>/*.decomp.c`. Offsets are byte offsets into the
`SmsCheckpointRecord`/`_SmsCheckpointRecord` structure (`param_1`) unless stated otherwise.

---

## Q1. FormatCheckpointRecord — every offset written, from what, at what width

Files read: `chkp/FormatCheckpointRecord/17134.c`, `chkp/FormatCheckpointRecord/26100.9818.c`,
`chkp/FormatCheckpointRecord/29574.c`, plus the three helpers it calls:
`SmsCheckpointRecord::GetGlobalTableOffset`, `SmsCheckpointRecord::GetGlobalTableRoot`,
`CmsVolume::GetCheckpointRecordLcnWithChecksumSize` (found in
`win11_26100_9818_7113ffc2/refs.decomp.c:155272,155655,155727` and
`insider_67a922ae/winsider-refs.decomp.c:205495,205860,205907`; not present as separate symbols on
17134, where the equivalent arithmetic is open-coded).

All three builds write the same set of fields in the same order; only the source CmsVolume offsets
and a few newer fields differ.

**+0x60 (8B), +0x68 (8B), +0x70 (8B)** — copied verbatim from three `CmsVolume` fields that
`ReadLatestCheckpoint` fills in from the previously-chosen on-disk checkpoint (see Q5):
- 17134: `*(undefined8*)(param_1+0x60)=*(undefined8*)(this+0x670)` /
  `+0x68 = this+0x678` / `+0x70 = this+0x690`
  (`chkp/FormatCheckpointRecord/17134.c:42,44,45`).
- 26100.9818: `+0x60 = this+0x7f0`, `+0x68 = this+0x7f8`, `+0x70 = this+0x810`
  (`chkp/FormatCheckpointRecord/26100.9818.c:47-49`).
- 29574: `+0x60 = this+0x840`, `+0x68 = this+0x848`, `+0x70 = this+0x860`
  (`chkp/FormatCheckpointRecord/29574.c:45-47`).
- +0x60 is confirmed to be the volume's **current checkpoint virtual clock**: on 26100.9818,
  `CmsVolume::GetCurrentCheckpointVirtualClock` is simply `return *(__int64*)(this+0x7f0);`
  (`win11_26100_9818_7113ffc2/refs.decomp.c:151262-151266`), the same field FormatCheckpointRecord
  reads for +0x60, and `FormatSuperPageHeader` calls that same accessor to fill the *page header's*
  own clock field at +0x10 (see Q6). This is also the field `ChooseCheckpointRecord`/
  `ChooseCheckpointRecord<0>` compare (see Q5).

**+0x90 (4B, int)** — table-root count: `*(int*)(param_1+0x90) = iVar1 + 0xd`, where `iVar1` is a
cached "extra table" count on the volume (17134 `this+0x6b8`, 26100.9818 `this+0x840`, 29574
`this+0x890`). `0xd` = 13 fixed roots; `iVar1` extra per-table roots beyond the fixed 13.
(`.../17134.c:47-48`, `.../26100.9818.c:50-51`, `.../29574.c:48-49`.)

**+0x54 (2B)**, **+0x56 (2B)** — a version-byte pair, zero-extended from single bytes of the
volume's cached format-version fields:
- 17134: `*(undefined2*)(param_1+0x54)=*(undefined2*)(this+0x6bc)`;
  `+0x56 = *(undefined2*)(this+0x6be)` (`17134.c:49-50`) — here both are copied as full 16-bit
  values from `this`, not truncated bytes.
- 26100.9818 / 29574: `*(ushort*)(param_1+0x54) = (ushort)(byte)this[...]` for the **major**
  version byte and `+0x56 = (ushort)(byte)this[...+1]` for the **minor** byte — i.e. each is a
  single byte, zero-extended to 16 bits (`26100.9818.c:52-53`, `29574.c:50-51`). These are read
  back by `ReadLatestCheckpoint` against the *different* field `+0x50/+0x52` (see Q6) — **+0x54/
  +0x56 and +0x50/+0x52 are not the same field**, and only +0x54/+0x56 is written by
  FormatCheckpointRecord.

**+0x5c (4B)** — the self-descriptor / root-reference **entry size** (see Q4 for full detail):
17134 hardcodes `0x68` (104) (`17134.c:52`); 26100.9818/29574 take it from
`GetCheckpointRecordLcnWithChecksumSize(this)` rounded up to 8
(`26100.9818.c:46,63`; `29574.c:43,62-64`).

**+0x58 (4B)** — offset, within the record, of the record's own **self-descriptor**
(a `LcnWithChecksum`-sized trailer checksummed/verified by
`ComputeOrVerifySelfChecksumBlock<SmsCheckpointRecord>`, see Q4). On 17134 this is folded into a
single computed value (`uVar8 = round8((iVar1+0xd)*4+0xb) + 0x98`, written at `17134.c:53-55`); on
26100.9818/29574 it is written together with +0x5c as one 8-byte store:
`*(ulonglong*)(param_1+0x58) = CONCAT44(size+7, offset) & 0xfffffff8ffffffff` — low dword
(+0x58) = offset, high dword (+0x5c) = size rounded down to a multiple of 8
(`26100.9818.c:63`; `29574.c:64`, where it's split into two plain stores). The byte at
`offset+0x22` (i.e. `(CHKP+0x58 value)+0x22`) is stamped with the **checksum-algorithm selector**:
hardcoded `0x2` on 17134 (`17134.c:57`), but copied live from the volume's cached selector field
(`this[0x58]` on 26100.9818, same offset on 29574) on the later builds
(`26100.9818.c:65`; `29574.c:66`) — i.e. 17134 (CRC64-only format) hardcodes the CRC64 selector
while the later, multi-algorithm builds echo whatever the volume's own selector is.

**The root-offset table** (13+ `u32` entries starting at +0x94, or at the dynamic base recorded in
+0x94/+0x98 on volumes where `VersionCheck(this,0x30b)` [format ≥ 3.11] is true — see Q1 "optional
version-gated extension" below) is filled by a loop that calls `GetGlobalTableOffset(idx)` for
`idx=0..0xC` and stores a cumulative offset, each entry separated by the stride read back from
**+0x5c**: 17134 `17134.c:58-64`; 26100.9818 `26100.9818.c:62-73`; 29574 `29574.c:63-74`.

**The 13 fixed global-table roots** (each a `LcnWithChecksum`, sized per +0x5c) are located via
`GetGlobalTableRoot(idx)` (which dereferences the offset table just filled) and are **zero-filled
then populated** (26100.9818/29574 only; 17134 does not pre-zero, it copies/overwrites the entire
entry unconditionally):
- `memset(_Dst,0,size)` (`26100.9818.c:126`; `29574.c:137`), then
- if the table's cached root pointer is NULL, **or** `idx==4` and volume flag `0x4000` is set
  (the special-cased root 4, matching CLAUDE.md's "uVar8==4" note), the first 32 bytes are stamped
  with the sentinel `0xFFFFFFFFFFFFFFFF` ×4 (`26100.9818.c:127-132`; `29574.c:138-143`; 17134 copies a
  static `MsUnusedLcnWithChecksumAndBuffer` object instead, `17134.c:96-97,112-129`);
- otherwise `memmove`s `declared_size+0x28` bytes from the table's cached row (`+0x70`→`+0x20`) into
  the root slot (`26100.9818.c:133-137`; `29574.c:144-148`).

**+0x88 (4B offset), +0x8C (4B size)** — the optional caller-supplied blob (the "user payload"):
- 17134: `param_3`/`param_2` are a raw `(void* ptr, ulong size)` pair. If size is 0, both +0x88 and
  +0x8C are zeroed (`17134.c:65-67`); else +0x88=offset (end of the root-offset table region),
  +0x8C=size, and the bytes are `memcpy`'d in (`17134.c:69-74`).
- 26100.9818 / 29574: `param_3` is a 3-word `utl::optional<span<byte>>` (`ptr, size, has_value`).
  If `has_value==0`, only +0x88 is zeroed (`26100.9818.c:77-80`; `29574.c:76-80`); else +0x88/+0x8C
  are set and the bytes `memmove`'d in (`26100.9818.c:81-86`; `29574.c:81-89`). (This is the same
  blob later read back by `SmsCheckpointRecord::GetUserPayload`, see Q5.)

**Version-gated extensions** (absent on 17134; present on 26100.9818/29574 behind
`VersionCheck(this,0x30b)` = format ≥ 3.11, and `VersionCheck(this,0x30d)` = format ≥ 3.13):

- `VersionCheck(this,0x30b)` true: sets flag bit `0x200` at **+0x78**, and moves the root-offset
  table's base pointer out of the fixed +0x94 location into a **dynamic** base recorded at +0x94
  (4B, = `0xa8` on 26100.9818 / `0xb0` on 29574 — the extra 8 bytes on Insider correspond to the
  HMAC step below) and +0x98 (4B, = the offset-table's own aligned byte size)
  (`26100.9818.c:57-60`; `29574.c:55-59`). `GetGlobalTableOffset`/`GetGlobalTableRoot` branch on this
  same +0x78 bit to decide whether to index from the fixed +0x94 or from the dynamic base stored
  there (`win11_26100_9818_7113ffc2/refs.decomp.c:155727-155739,155279-155288`;
  `insider_67a922ae/...:205907-205919,205495-205511`).
- `VersionCheck(this,0x30d)` true: sets flag bit `0x400` at +0x78, and appends a second blob — the
  rollback-protection info — at **+0x9c (4B offset), +0xA0 (4B size)**, obtained from
  `CmsRollbackProtection::GetInfoAsBinaryBlobToPersist` and `memmove`'d in just like the user
  payload (`26100.9818.c:87-104`; `29574.c:90-109`).
- 29574 only: a second, separate check of the same `VersionCheck(this,0x30d)` condition then calls
  `CmsVolumeAttestation::CreateEmptyHmacStructure(..., param_1, local_res8)`, which writes an HMAC
  structure at the running cursor `local_res8[0]` and advances it (`29574.c:111-116`). **This call
  does not exist in the 26100.9818 FormatCheckpointRecord body at all** — it is Insider-build-only
  in the three builds read here. No fixed named offset for this structure was identified in this
  decompilation (it is addressed only through the running cursor variable); not settled by the code
  read.

**Extra ("beyond the fixed 13") table roots**, for `idx = 0xD .. count-1` when
`*(uint*)(param_1+0x90) > 0xD`: each entry's offset is recorded via `GetGlobalTableOffset(idx)`
and the entry (`declared_size+0x28` bytes, 8-byte aligned) is `memmove`'d in from a
volume-cached array of extra-table cache entries (17134 `this+0x6b0`, `17134.c:131-144`; 26100.9818
`this+0x838`, `26100.9818.c:141-154`; 29574 `this+0x888`, `29574.c:151-164`). This array is the one
populated at mount time by `ReadLatestCheckpoint` (see Q5) and kept current thereafter (by
`PersistCheckpointCaches`, not fully traced in this reading — see note at the end).

---

## Q2. Which buffer FormatCheckpointRecord formats; its allocation; mount-time fill; clearing

**Caller.** In all three builds, `FormatCheckpointRecord` is called from exactly one place, the
volume's `Checkpoint` routine, immediately followed by `FormatPageHeader`/`FormatSuperPageHeader`
over the same buffer and then a self-checksum compute:
- 17134: `CmsVolume::Checkpoint` (`win10_e38fe4ac/refs_win10.decomp.c:54280` function header),
  `FormatCheckpointRecord(this,*(_SmsCheckpointRecord**)(this+0x5a8),local_f8,local_160);` at
  line 54635, followed by `FormatPageHeader(...)` at line 54637 and
  `ComputeOrVerifySelfChecksumBlock(...)` at line 54647-54653.
- 26100.9818: `CmsVolume::Checkpoint` (`win11_26100_9818_7113ffc2/refs.decomp.c:6012`),
  `FormatCheckpointRecord(this,*(undefined8*)(this+0x6c8),&local_78);` at line 6473, followed by
  `FormatSuperPageHeader(this,*(_SmsPageHeader**)(this+0x6c8),*p_Var33,0x504b4843);` at line 6474.
- 29574: same shape, `FormatCheckpointRecord(this,*(undefined8*)pCVar20,&local_58);` at
  `insider_67a922ae/winsider-refs.decomp.c:138131` (caller function not separately re-derived in
  this reading beyond confirming the call site; the pattern matches the other two builds).

**The buffer is a single, persistent, per-volume buffer** cached in the `CmsVolume` object
(`this+0x5a8` on 17134, `this+0x6c8` on 26100.9818/29574 by the evidence above) — the *same*
buffer is reused for every checkpoint write, mount's read-in, and rewrite; it is not reallocated
per checkpoint.

**Allocation (17134, traced in full; this is the mount routine `CmsVolume::Start`,
`win10_e38fe4ac/refs_win10.decomp.c:55044`):**
```
*(uint *)(this + 0x5a0) = (*(uint*)(this+0xb3c) >> shift) << shift;   // cluster-rounded page size
lVar6 = ExAllocatePoolWithTag(0x200);                                  // tag 'MSPi' elsewhere
*(longlong *)(this + 0x5a8) = lVar6;                                   // the buffer pointer
```
(`refs_win10.decomp.c:55135-55142`), i.e. one page-sized (`this+0x5a0` = a rounded multiple of the
cluster size) pool allocation, kept at `this+0x5a8` for the volume's lifetime. It is then
**zero-filled once**, at `Start` time, and given a minimal skeleton (`+0x90=0xd` i.e. 13 roots,
`+0x60/+0x68/+0x70=0`, `+0x58`/`+0x5c`/the offset table filled the same way FormatCheckpointRecord
would) — `refs_win10.decomp.c:55242-55264`. This pre-mount-read skeleton is never used to write a
checkpoint to disk; it exists only until `ReadLatestCheckpoint` overwrites it.

**Mount-time fill (`CmsVolume::ReadLatestCheckpoint`, 17134,
`win10_e38fe4ac/refs_win10.decomp.c:45340-45573`):** after choosing the winning on-disk copy (see
Q5), the **entire chosen copy is copied, whole, into the resident buffer**:
```
memcpy(*(void **)(this + 0x5a8),(void *)local_80[uVar11],(ulonglong)*(uint *)(this + 0x5a0));
```
(line 45464, and a byte-identical second `memcpy` at line 45472 after an intervening version-gate
check — the duplication reads as the decompiler re-emitting the same store on two converging control
paths, not two logically distinct copies; not settled further by this reading). Confirmed identically
in 26100.9818 (`chkp/ReadLatestCheckpoint/26100.9818.c:149,164`,
`memmove(*(void**)(this+0x6c8), ..., *(uint*)(this+0xcf4))`) and 29574
(`chkp/ReadLatestCheckpoint/29574.c:166,185`, `this+0x6b0`). So: **yes — at mount, the chosen
on-disk checkpoint is copied into the resident buffer in full**, not merged field-by-field.
(`FormatCheckpointRecord`'s own `this+0x670/0x678/0x690`-style cached fields are then populated
*from* that just-loaded buffer, e.g. `*(undefined8*)(this+0x670) = *(undefined8*)(lVar5+0x60);`,
`17134.c:45475-45477`, mirrored at `26100.9818.c:168-170` and `29574.c:189-191` — i.e. the round
trip is disk → resident buffer → cached scalar fields → next `FormatCheckpointRecord` call.)

**Clearing.** No function read in this audit **clears** the resident buffer between checkpoints,
beyond the one-time zero-fill at `Start` (mount) and the per-root `memset` that
`FormatCheckpointRecord` itself performs *inside* the 13-root fill loop on 26100.9818/29574 (see
Q1; 17134 has no such memset, it fully overwrites or substitutes a static "unused" object for each
root). `RewriteCheckpointRecord` (26100.9818, `chkp/RewriteCheckpointRecord/26100.9818.c`) does
**not** call `FormatCheckpointRecord` again — it re-stamps only the generic page header
(`FormatSuperPageHeader`, line 39) over the buffer as-loaded and writes it straight to disk; the
checkpoint-specific fields (+0x54 onward) are left exactly as they were copied in from the chosen
on-disk copy. So any bytes beyond the fields `FormatCheckpointRecord` actively writes on a given
call (e.g., an old optional-blob's tail bytes if a new blob is shorter, or the gap between the
root-offset table and +0xA8/+0xB0 on older-format volumes) **persist across checkpoints** rather
than being reset — this is a forensically relevant finding: slack/stale bytes inside the
checkpoint page can outlive the write that made them irrelevant. (Not fully exhaustive: a
cache-rebuild path — `PersistCheckpointCaches` — was located but not traced line-by-line in this
reading, see closing note; it is plausible but not confirmed here that it also writes into this
buffer outside `FormatCheckpointRecord`.)

---

## Q3. Validation of a copy — every test, in order

### 17134 — `CmsVolume::ValidateCheckpointRecord` (`chkp/ValidateCheckpointRecord/17134.c`)

Called (per Q5) as the `ReadAndRepairSelfChecksumBlock` validate-callback for *each* of the two
on-disk copies, unconditionally (17134 has no separate "pass" flag threaded into this function).

1. **Block-size check**: if the block length (`param_5`, shifted to bytes) is `0`, reject
   immediately (falls through to `return '\0'` at line 89 without further tests).
2. **Self-checksum**: `ComputeOrVerifySelfChecksumBlock(... ,'\x01')` (verify mode) over the whole
   block; if it returns negative, `DbgPrintEx` a "failed checksum validation" message and return
   that failure code (lines 24-36).
3. **Root-count sanity**: `count = +0x90`; require `count <= blocksize/4` **and** `count > 4`
   (lines 37-38); otherwise the function falls through to the final `return '\0'` (line 89) — no
   further tests run.
4. **Per-entry bounds, for each of the `count` offset-table entries** (lines 39-75), in order,
   any failure rejects immediately (`return '\0'`):
   a. `offset >= count*4+0x98` (entry lies at/after the end of the fixed header+offset-table);
   b. `offset <= blocksize`;
   c. `offset+0x28 <= blocksize` (room for the minimal entry header);
   d. `(offset+7)&~7 == offset` (8-byte alignment);
   e. read the entry's own declared size at `offset+0x24`; require `declared_size <= blocksize`;
   f. require `offset+0x28+declared_size <= blocksize` (the whole declared entry fits in the
      block).
5. **Optional-blob bounds** (lines 76-86): let `blob_size=+0x8c`, `blob_offset=+0x88`,
   `table_end=count*4+0x98`. Require **all** of: `blob_size <= blocksize`; `blob_offset <=
   blocksize`; (`table_end <= blob_offset` **or** `blob_size==0`); `blob_offset+blob_size <=
   blocksize`.
6. If every test above passed: return `1` (valid). If the block reaches the end without passing
   step 5's combined condition, falls through to `return '\0'` (invalid) at line 89.

No root-reference (0xC/7/8) re-read is present in this function — not present on 17134 in this
reading (consistent with 17134 having no feature-flag / dynamic-table-layout machinery at all).

### 26100.9818 / 29574 — `ValidateCheckpointRecordCallback` + lambda (the real body)

`ValidateCheckpointRecordCallback` (`chkp/ValidateCheckpointRecordCallback/26100.9818.c`) is a
thin forwarder: it packs its six parameters into an array of pointers and calls
`` `CmsVolume::ValidateCheckpointRecord'::__l2::<lambda_1>::operator()`` (line 39), then returns
`extraout_var >> 7 ^ 1`. **Not settled by the code read**: the exact bit-level meaning of this
final conversion from the lambda's `long` (NTSTATUS-shaped) return value to the `uchar` the
callback returns — the lambda returns `0` on success and specific negative STATUS codes (e.g.
`-0x3ffffae8`) on failure, and Ghidra's `extraout_var` here stands for a register value whose
provenance is not reconstructable from this decompilation alone.

Lambda body (`chkp/ValidateCheckpointRecord_lambda1/26100.9818.c`,
`chkp/ValidateCheckpointRecord_lambda1/29574.c` — both read; differences noted inline):

1. **Block-size check**: if the byte length is `0`, fail (`return -0x3ffffae8` at `LAB_140105156`
   / `LAB_140128da5`).
2. **Strict-pass flag capture**: `local_67[0]` (26100.9818) / `local_res8[0]` (29574) is set from
   `**(uchar**)param_1[3]` — a **pointer, threaded in from `ReadLatestCheckpoint`'s own "strict
   pass" flag** (`local_a8` there), captured by reference so the lambda sees the *current* value
   of that flag at call time (`26100.9818.c:46`; `29574.c:46`). This flag gates step 6 below.
3. **Self-checksum**: `ComputeOrVerifySelfChecksumBlock<SmsCheckpointRecord/SmsSuperBlock>`; if
   negative, `DbgPrintEx` and return that status immediately (`26100.9818.c:56-66`;
   `29574.c:47-58`).
4. **Root-count / layout sanity** (`26100.9818.c:67-75`; `29574.c:59-66`), ANDed together:
   - `count <= blocksize/4` and `count > 4` (same shape as 17134);
   - **either** the volume uses the fixed (pre-3.11) layout (`(+0x78 & 0x200)==0`), **or** all of:
     `VersionCheck(volume,0x30b)` true, `dynamic_base(+0x94)+dynamic_size(+0x98) <= blocksize`,
     `dynamic_size(+0x98) > 3`, `count*4 <= dynamic_size(+0x98)`;
   - **26100.9818 only**: an additional feature-flagged cap,
     `Feature_2834018616__private_IsEnabledDeviceUsageNoInline()==0 OR count < 0x1b` (27) — this
     specific cap was **not found** in the 29574 lambda body read here (not settled whether it
     exists elsewhere/later in Insider or was simply not yet present at 29574's vintage).
5. **Per-entry bounds, for each of the `count` offset-table entries**, via
   `GetGlobalTableOffset`/`GetGlobalTableRoot` (so automatically version-aware of the fixed vs.
   dynamic base): offset `>= count*4 + 0xa8` (26100.9818) `/ +0xb0` (29574); offset `<= blocksize`;
   `offset+0x28 <= blocksize`; alignment `(offset+7)&~7 == offset`; declared size
   (root `+0x24`) `<= blocksize`; **26100.9818 only**, an additional feature-flagged cap
   `declared_size <= 0x20` when `Feature_1069541689__private_IsEnabledDeviceUsageNoInline()` is
   set (not observed in the 29574 body read); `offset+declared_size+0x28 <= blocksize`.
6. **Optional-blob bounds**: same shape as 17134/step-5 above, using +0x88/+0x8C and the
   version-aware table-end bound.
7. **Root 0xC / 7 / 8 verification — strict pass only.** `local_40`/`local_58` is literally
   `{0xc, 7, 8}` (`26100.9818.c:44,48,49`; `29574.c:39-41`). This block runs **only if the captured
   strict-pass flag (step 2) is nonzero** (`if (local_67[0] != '\0') { ... }`,
   `26100.9818.c:110`; `if (local_res8[0] != '\0')`, `29574.c:105`). For each of the three indices,
   in order: fetch the root's `LcnWithChecksum` via `GetGlobalTableRoot`, then issue a **full,
   separately self-checksum-verified read** of that root's own target page via a nested
   `ReadAndRepairSelfChecksumBlock` call (with its own validate/choose callbacks
   `ValidateGlobalTableRootBlock`/`ChooseGlobalTableRootBlock` — not among the functions provided
   for this reading, so their internals are **not settled by the code read**). Any failure here
   (negative status, or the nested call's own valid-flag coming back false) marks this copy
   invalid and the function returns `-0x3ffffae8`. **29574 adds a refinement** not present in
   26100.9818: on a failed nested read it distinguishes a true device failure (returns that status
   immediately) from a specific recoverable status (`lVar6 == -0x3ffffe58`), in which case it just
   marks the sticky failure flag and continues trying the remaining root indices rather than
   aborting at once (`29574.c:134-150`); 26100.9818's loop simply marks the sticky flag and lets
   the loop's own top-of-iteration check short-circuit the rest (`26100.9818.c:115,142-153`).
8. If every test above passed: return `0` (success).

This precisely confirms the CLAUDE.md note that the strict (first) pass additionally verifies
roots 0xC, 7, 8, and that a lenient second pass (strict-flag cleared) skips exactly that block
while still running every other test (1-6, 8).

---

## Q4. +0x5c — how it is set, and every reader

**Setting.** +0x5c is the byte-size of one `LcnWithChecksum` root-reference entry used by this
checkpoint record (it doubles as the per-entry *stride* when filling the root-offset table, see
Q1). It is computed by `CmsVolume::GetCheckpointRecordLcnWithChecksumSize`:
```
uVar1 = 0x68;                                   // 26100.9818: win11_26100_9818.../refs.decomp.c:155655-155666
if (0x309 < CONCAT11(this[0x844],this[0x845]))  // format version > 0x309 (i.e. >= 3.10)
   uVar1 = *(int*)(this + 0xe08) + 0x28;
return uVar1;
```
and on 29574 (`insider_67a922ae/.../refs.decomp.c:205860-205869`):
```
if (CONCAT11(this[0x894],this[0x895]) < 0x30a)  return 0x68;
return *(int*)(this + 0xe58) + 0x28;
```
i.e. **the decision is the volume's cached format version** (the same major/minor pair the
checkpoint's own +0x54/+0x56 is sourced from on these builds — see Q1/Q6): formats up to and
including **3.9** get the fixed **0x68 (104 bytes)**; formats **3.10 and later** get a
**dynamic** size, `(a volume-cached digest-size-derived field at this+0xe08/0xe58) + 0x28`. This
is a direct, decompiled confirmation of the CLAUDE.md pitfall note ("checkpoint's root references
are 104 bytes... on volumes formatted at 3.4-3.9, the size the checkpoint declares at CHKP+0x5C").
17134 never calls this helper; it hardcodes `0x68` directly in `FormatCheckpointRecord`
(`17134.c:52`), consistent with 17134 (format 3.4) always being in the fixed-size regime. Note the
field is **not persisted across mounts by being read back from the on-disk/resident buffer** —
each `FormatCheckpointRecord` call **recomputes** it fresh from the live `CmsVolume` object's
cached fields, then writes it to +0x5c.

**Readers found in this reading:**
- `FormatCheckpointRecord` itself, immediately after writing +0x5c, re-reads it back as the stride
  for the root-offset-table fill loop: `uVar7 = uVar7 + *(int*)(param_1+0x5c);` (17134,
  `17134.c:62`); `uVar10 = *(int*)(param_1+0x5c) + uVar12;` (26100.9818, `26100.9818.c:64,72`);
  the 29574 body computes the stride from the freshly-computed local `uVar6` rather than reading
  it back from +0x5c a second time (`29574.c:62-73`) — so on 29574 the *persisted* field is
  written but **not** read back within the same function; it would need to be read by a later
  consumer (none identified in this reading) to matter.
- No other function read in this audit (`ReadLatestCheckpoint`, `ValidateCheckpointRecord` /
  `ValidateCheckpointRecordCallback` / lambda1, `RewriteCheckpointRecord`,
  `ChooseCheckpointRecord`/`ChooseCheckpointRecord<0>`) was found to dereference `+0x5c` of the
  buffer directly. Where an entry size is needed elsewhere, the code calls
  `GetCheckpointRecordLcnWithChecksumSize(this)` again (recomputing from the live volume object)
  rather than reading the persisted +0x5c, **or** reads a given root's own declared size at that
  root's `+0x24` (a different, per-entry field, used throughout validation — see Q3). **Not
  settled by the code read**: whether some other function outside this export set (e.g. inside
  `PersistCheckpointCaches`, not traced in depth here, or inside `GetGlobalTableRoot`/
  `GetGlobalTableOffset`'s few additional call sites elsewhere in the driver) reads +0x5c from the
  resident buffer.

---

## Q5. ReadLatestCheckpoint — copy order, rejection, choice, strict/lenient passes

All three builds (`chkp/ReadLatestCheckpoint/17134.c`, `.../26100.9818.c`, `.../29574.c`) share
the same shape; 29574 additionally threads a volume-attestation step.

**Buffers.** Two scratch buffers are allocated up front (one per copy), page-sized
(`ExAllocatePoolWithTag`): 17134 `17134.c:45397-45404`; 26100.9818
`chkp/ReadLatestCheckpoint/26100.9818.c:73-87`; 29574 `.../29574.c:72-85`.

**Order read.** Copy 0 then copy 1, in a fixed loop over the superblock-declared copy
descriptors (17134: `pCVar21 = this + 0x5c0`, stepping `+0x58` per copy,
`17134.c:45408-45447`; 26100.9818: `pCVar25 = this + 0x6e0`, stepping `+0x68`,
`26100.9818.c:90-141`; 29574: indexes `this + idx*0x80 + 0x6c0`,
`29574.c:88-126`) — **slot order is always 0 then 1**; no LCN comparison decides read order.

**What rejects a copy.** For each copy, `ReadAndRepairSelfChecksumBlock` is called with the
validate callback (17134: `ValidateCheckpointRecord`; 26100.9818/29574:
`ValidateCheckpointRecordCallback`) and the choose callback (17134: `ChooseCheckpointRecord`;
26100.9818/29574: `ChooseCheckpointRecord<0>`). A copy is treated as rejected/invalid when either
(a) `ReadAndRepairSelfChecksumBlock` itself returns a negative status that is a total-device
failure (`FsRtlIsTotalDeviceFailure`, which aborts the whole mount attempt, `goto` to the cleanup
label — 17134 `45429-45432`; 26100.9818 `115-118`; 29574 `110-113`), or (b) the per-copy valid
flag it writes out (`local_70`/`local_a4[i]`) comes back false — which, per Q3, happens when
`ValidateCheckpointRecord`/the lambda rejects it (including, on the strict pass only, a root
0xC/7/8 failure).

**How the chosen copy is picked, between two valid copies.** Open-coded in `ReadLatestCheckpoint`
itself (not delegated to the Choose callback for this top-level pick — see note below): compare
the candidate's `+0x60` against the current best's `+0x60`; **switch to the new copy only if its
+0x60 is strictly greater**; a tie (or the new value being less) **keeps the existing/first-seen
copy** (17134: implicit via `ChooseCheckpointRecord` called directly at line 45436 with the same
`<=`/`==` logic as below; 26100.9818: inlined compare at `26100.9818.c:119-135`
— `uVar1 < uVar15 → iVar6=1(keep existing)`, `uVar15==uVar1 → iVar6=2(keep existing)`, otherwise
`iVar6=0 → uVar14=uVar23 (switch to new)`; 29574: inlined compare at `29574.c:114-123`, logically
identical — switches only when `existing's +0x60 < new's +0x60` strictly). Since copy 0 is
processed first and becomes the initial "best" whenever it is valid, **this reproduces "tie keeps
slot 0"** exactly as the CLAUDE.md note states, confirmed independently for all three builds.
`ChooseCheckpointRecord`/`ChooseCheckpointRecord<0>` as standalone functions implement the exact
same `<=`/`==`/`>` three-way compare on `+0x60` (`chkp/ChooseCheckpointRecord/17134.c:13-23`;
`chkp/ChooseCheckpointRecord<0>/26100.9818.c:4-20`) — they are passed into
`ReadAndRepairSelfChecksumBlock` as its internal repair/sub-extent choose callback; **whether that
same function is what actually performs the copy-0-vs-copy-1 decision for the final choice (vs.
the separately-inlined compare described above producing an equivalent but textually distinct
comparison) is not fully disambiguated by this reading** — the two pieces of code are
value-equivalent, but I cannot prove from the decompilation alone whether the inlined compare
*is* a literal inlining of the standalone function or an independently-written duplicate.

**Strict and lenient passes.** 26100.9818 and 29574 wrap the per-copy read+compare loop in an
outer `while(true)`, gated by a flag (`local_a8[0]`) initialized to `1` (strict):
- If no copy is chosen (`uVar16/uVar14 == 0xffffffff`) and the flag is still `1`, it is cleared
  to `0` and the **whole two-copy loop runs again** (26100.9818 `26100.9818.c:220-222`;
  29574 `29574.c:127-140`). This flag is threaded, by reference, into the validate lambda as
  `param_1[3]` (see Q3 step 2) — so the *only* thing the second pass changes is that the lambda
  skips the root 0xC/7/8 verification block; every bound/alignment/self-checksum test still runs.
- If no copy is chosen even on the lenient pass, the function returns `-0x3fffffce`
  (26100.9818 `LAB_140105881`/`226`; 29574 `128-129`). 17134 has **no such second pass** —
  `ValidateCheckpointRecord` on 17134 performs no root 0xC/7/8 check at all (confirmed by its full
  body read for Q3), consistent with that mechanism being absent on the v3.4 driver.
- A **version-byte mismatch** (the +0x50/+0x52 check, see Q6) or a **rollback-protection /
  attestation failure** (`CmsRollbackProtection::ValidateAndAttestMountMeasurements`, and on 29574
  additionally `CmsVolumeAttestation::AttestVolume`) are **not retried on the lenient pass** —
  they `goto` the function's failure/cleanup path directly and the mount fails
  (26100.9818 `26100.9818.c:218-219`, `.../206-209`; 29574 `29574.c:174,221,287-288`).

**After a copy is chosen:** the whole buffer is copied into the resident per-volume buffer (Q2);
+0x60/+0x68/+0x70 are cached into `CmsVolume` scalar fields (Q1); the +0x50/+0x52 version check
runs (Q6); the optional user payload is read back via `GetUserPayload` and cached
(`this+0x698/0x6a0` on 17134, a resizable vector at `this+0x818` on 26100.9818, similarly on
29574); rollback-protection measurements are validated (and, 29574 only, the volume is attested
first); any extra (beyond the fixed 13) table roots are copied into a freshly-allocated cache
array (`this+0x6b0`/`0x838`/`0x840` on 17134/26100.9818-ish — see Q1's citations); and finally
`RewriteCheckpointRecord` is called **unconditionally on a successful mount** (17134
`17134.c:45536`; 26100.9818 `26100.9818.c:271-272,LAB_140105bca`; 29574 `29574.c:257`) — i.e.
every clean mount re-writes the checkpoint (to the alternate slot, per `RewriteCheckpointRecord`'s
own body, Q2) rather than only writing on the next transactional checkpoint.

---

## Q6. +0x50 / +0x54 / +0x56 — writers, readers, post-choice tests

**+0x54 / +0x56.** Writers: `FormatCheckpointRecord` only, on all three builds (see Q1's
"+0x54 (2B), +0x56 (2B)" entry). Readers found: none in this export set read +0x54/+0x56 back
*from the record*; the only "reader" is the write source itself
(`this+0x6bc/0x6be` on 17134, `this[0x844]/this[0x845]` on 26100.9818,
`this[0x894]/this[0x895]` on 29574), which are the volume's own cached format-version bytes — i.e.
+0x54/+0x56 are a write-only stamp of the volume's format version into the record, as far as the
functions read here show. **Not settled by the code read**: whether any other function (not among
those exported) reads +0x54/+0x56 back from a loaded checkpoint.

**+0x50 / +0x52.** These are a **different pair of fields**, and the evidence is one-sided:
*only readers were found, no writer.*
- Reader: `ReadLatestCheckpoint`, immediately after the chosen copy is loaded into the resident
  buffer, reads `*(ushort*)(buffer+0x50)` into a volume-cached byte (truncating, and requiring the
  top byte be zero or failing with `-0x3ffffeb1`), then `*(ushort*)(buffer+0x52)` the same way, and
  finally compares the **byte-swapped** 16-bit value built from those two cached bytes against the
  byte-swapped volume format-version field (`this+0x844/0x845` on 26100.9818,
  `this+0x894/0x895` on 29574): the mount is accepted only if the record's (+0x50,+0x52)-derived
  version is **less than or equal to** the volume's own cached format version
  (`chkp/ReadLatestCheckpoint/26100.9818.c:155-163`; `.../29574.c:176-184`); 17134 performs an
  analogous but simpler single-field check, `*(ushort*)(this+0x6bc) < *(ushort*)(value+0x50)` →
  reject with `-0x3ffffeb1` (`17134.c:45468-45470`) — i.e. on 17134 only **+0x50** is consulted,
  not +0x52.
- Writer: **none found**. Neither `FormatCheckpointRecord` (any of the three builds, full bodies
  read), nor `FormatPageHeader` (17134, full body read, `page_header/FormatPageHeader/17134.c`),
  nor `FormatSuperPageHeader` (26100.9818, full body read,
  `page_header/FormatSuperPageHeader/26100.9818.c`) writes to offset +0x50 or +0x52 of the
  checkpoint buffer. `FormatSuperPageHeader`/`FormatPageHeader` `memset(param_1,0,0x50)` the page
  header region (bytes `0x00..0x4F`) and then write fields only up to `+0x40`/`+0x41`
  (`page_header/FormatSuperPageHeader/26100.9818.c:16-33`;
  `page_header/FormatPageHeader/17134.c:17-39`) — i.e. **the memset's own upper bound is exactly
  +0x50, one byte short of where the version check reads**, so the page-header formatter cannot be
  the (invisible) writer either. The `Checkpoint` caller function was inspected at its
  `FormatCheckpointRecord`/`FormatSuperPageHeader` call site on 26100.9818
  (`win11_26100_9818_7113ffc2/refs.decomp.c:6465-6474`) and writes no bytes to the buffer itself
  beyond assembling the optional-blob argument. **Conclusion: not settled by the code read** —
  among the functions available for this audit, +0x50/+0x52 of the checkpoint record have no
  identified writer, so their value as seen by `ReadLatestCheckpoint` is whatever was already in
  the buffer when it was loaded from disk (and, per Q2, the resident buffer is never
  independently zeroed apart from the one-time `Start`-time zero-fill) — it is plausible this
  field is written by a function not included in this export (e.g. a once-at-format-time routine
  distinct from `FormatCheckpointRecord`), but that is not established here.

**Other post-choice tests of +0x50/+0x52/+0x54/+0x56.** No test of +0x54/+0x56 after the mount
choice was found anywhere in this export set (they are not re-validated post-mount in the
functions read). The only post-choice test of +0x50/+0x52 is the version-gate check described
above, executed exactly once per successful copy-choice, not repeated or re-checked later in any
of the functions read.

---

## Notes on functions named in scope but not exhaustively decoded

- **`PersistCheckpointCaches`** (`chkp/PersistCheckpointCaches/26100.9818.c`, 2270 bytes) was
  opened and its signature/parameters read
  (`long CmsVolume::PersistCheckpointCaches(CmsTransactionContext*, SmsWritePlan*,
  SmsDirtyTableEntries*, __int64)`), but its body (heavy use of `CmsHashTable`/`SmsDirtyTableEntries`
  machinery) was **not traced line-by-line** in this reading given scope/effort limits. Its role is
  inferred from its name, parameters, and position in the write pipeline — maintaining the
  per-table root-pointer / dirty-table bookkeeping that `FormatCheckpointRecord` later reads
  through `this+0x6b8/0xb48`-style fields — but this is **not settled by the code read** at the
  level of detail applied to the other functions above.
- **`WriteCheckpointRecord`** is a *different* function from the `CmsVolume::FormatCheckpointRecord`
  / `RewriteCheckpointRecord` pair above: on 17134 it resolves to
  `CmsDurableLog::WriteCheckpointRecord` (`chkp/WriteCheckpointRecord/17134.c`), which adds a
  **redo-log record with opcode `0x15`** via `CmsTxMemLog::AddRedoRecord` and merges it into the
  log (`17134.c:76-89`) — it writes a checkpoint *marker into the MLog*, not into the on-disk CHKP
  page. This is consistent with, and may explain, the separately-recorded fact (project
  reference material, not re-derived here) that redo opcode `0x15` calls no handler on replay: a
  pure marker record carries no redo payload to apply. This function is out of scope for Q1-Q6
  (which concern the CHKP page record itself) and is reported here only because it was named among
  the functions to read.

---

End (UTC): Sat Nov 28 21:33:33 UTC 2026
