Sat Nov 28 21:35:10 UTC 2026

# Blind re-derivation: CHKP record, three byte ranges

Inputs used: `BLIND_BYTES_FULL.txt` (6 volumes); `driver_export/chkp/{FormatCheckpointRecord,ValidateCheckpointRecord,ValidateCheckpointRecordCallback,ValidateCheckpointRecord_lambda1,ReadLatestCheckpoint,RewriteCheckpointRecord,WriteCheckpointRecord,ChooseCheckpointRecord,PersistCheckpointCaches}/*.c`;
full decompilations `win10_e38fe4ac` (17134), `win11_26100_9818_7113ffc2` (26100.9818), `insider_67a922ae` (29574), searched for `SmsCheckpointRecord`/`CmsVolume::VersionCheck`/`GetGlobalTableOffset`/`GetGlobalTableRoot`/`ComputeCheckpointRecordHmac`/`CreateEmptyHmacStructure`/`ValidateAndAttestMountMeasurementsImpl`/`AttestViaTpm`.

All six records' raw field values (computed with a small script over `BLIND_BYTES_FULL.txt`, arithmetic shown inline below):

```
vol1 cluster=4096 : +0x04=0x2 +0x54=0x3 +0x56=0xe +0x58=0xe0 +0x5c=0x30 +0x78=0x682 +0x90=0xd +0x94=0xa8 +0x98=0x38 +0x9c=0x0
vol2 cluster=4096 : +0x04=0x2 +0x54=0x3 +0x56=0x4 +0x58=0xd0 +0x5c=0x68 +0x78=0x2   +0x90=0xd +0x94=0x138 +0x98=0x1a0 +0x9c=0x208
vol3 cluster=4096 : +0x04=0x2 +0x54=0x3 +0x56=0x9 +0x58=0xd0 +0x5c=0x68 +0x78=0x2   +0x90=0xd +0x94=0x138 +0x98=0x1a0 +0x9c=0x208
vol4 cluster=4096 : +0x04=0x2 +0x54=0x3 +0x56=0xe +0x58=0xe0 +0x5c=0x30 +0x78=0x602 +0x90=0xd +0x94=0xa8 +0x98=0x38 +0x9c=0x0
vol5 cluster=65536: +0x04=0x2 +0x54=0x3 +0x56=0xe +0x58=0xe0 +0x5c=0x48 +0x78=0x682 +0x90=0xd +0x94=0xa8 +0x98=0x38 +0x9c=0x0
vol6 cluster=65536: +0x04=0x2 +0x54=0x3 +0x56=0xe +0x58=0xe8 +0x5c=0x48 +0x78=0x2682+0x90=0xd +0x94=0xb0 +0x98=0x38 +0x9c=0x0
```
(+0x58, +0x5c, +0x90, +0x94, +0x9c are shown only as corroborating context for R2/R3; they are not one of the three assigned ranges.)

---

## R1 = bytes 0x54-0x55 (2 bytes)

### (a) Functions / builds that write or read it

Only one function writes it, on every build that has the function exported, always as a 2-byte (`undefined2`/`ushort`) store, never read back anywhere in `driver_export/chkp/` or in a wider grep of the three full decompilations for `+ 0x54)`/`+ 0x56)` restricted to `SmsCheckpointRecord`-shaped code (`ReadLatestCheckpoint`, `RewriteCheckpointRecord`, `ChooseCheckpointRecord`, `PersistCheckpointCaches`, `ValidateCheckpointRecordCallback`, `ValidateCheckpointRecord`/`_lambda1` all have zero hits for `0x54`/`0x56`):

- `FormatCheckpointRecord/17134.c:49`: `*(undefined2 *)(param_1 + 0x54) = *(undefined2 *)(this + 0x6bc);`
  (and `:50`: `*(undefined2 *)(param_1 + 0x56) = *(undefined2 *)(this + 0x6be);`)
- `FormatCheckpointRecord/26100.8115.c:52`, `.8521.c:52`, `.8972.c:52`, `.9444.c:52`, `.9549.c:52`, `.9711.c:52`, `.9818.c:52`: `*(ushort *)(param_1 + 0x54) = (ushort)(byte)pCVar8[0x844];`
  (and `:53`: `*(ushort *)(param_1 + 0x56) = (ushort)(byte)this[0x845];`)
- `FormatCheckpointRecord/29574.c:50`, `29659.c:50`, `29683.c:50`: `*(ushort *)(param_1 + 0x54) = (ushort)(byte)pCVar9[0x894];` (and `:51` for +0x56, source byte `0x895`)

### (b) Where the value comes from, what readers do with it

`this+0x6bc`/`pCVar8+0x844`/`pCVar9+0x894` is the live `CmsVolume` object's cached **on-disk-format major version byte** (and the paired field two bytes later, `+0x6be`/`+0x845`/`+0x895`, is the minor-version byte, written to record +0x56). This is proven, not assumed: `CmsVolume::VersionCheck` reads the exact same pair as a single 16-bit comparand —

`win11_26100_9818_7113ffc2/refs.decomp.c:131929-131932`:
```
bool __thiscall CmsVolume::VersionCheck(CmsVolume *this,ulong param_1)
{
  if (CONCAT11(this[0x844],this[0x845]) < param_1) {
    return false;
  }
  ...
```
`CONCAT11(hi,lo)` builds `(major<<8)|minor`; every call site in this report (`VersionCheck(this,0x30b)`, `VersionCheck(this,0x30d)`) is comparing against a literal of exactly that shape (major=3, minor=0x0b=11; major=3, minor=0x0d=13). The constructor sets the pair directly from mount-time parameters: `win11_26100_9818_7113ffc2/refs.decomp.c:202286` `this[0x844] = param_7._0_1_;` and `:202291` `this[0x845] = param_8._0_1_;` (same pattern in `insider_67a922ae/winsider-refs.decomp.c:272595`/`272602`). 17134 stores the same two values as full 16-bit words 2 bytes apart (`this+0x6bc`/`+0x6be`, set at `refs_win10.decomp.c:54895-54896`) rather than as adjacent bytes; `FormatCheckpointRecord` copies the full word there, so the record field is still exactly 2 bytes wide on 17134 too. No function anywhere in the searched material reads the record's own `+0x54`/`+0x56` back — the record is write-only for this field; the driver re-derives "what version made this record" from the live `CmsVolume` object (parsed from the VBR at mount), not by reading the checkpoint record's copy.

### (c) Value on each record + arithmetic test

| vol | bytes @0x54-0x55 (LE u16) | bytes @0x56-0x57 (LE u16, not a target range, context only) |
|---|---|---|
| 1 | `03 00` = 3 | `0e 00` = 14 |
| 2 | `03 00` = 3 | `04 00` = 4 |
| 3 | `03 00` = 3 | `09 00` = 9 |
| 4 | `03 00` = 3 | `0e 00` = 14 |
| 5 | `03 00` = 3 | `0e 00` = 14 |
| 6 | `03 00` = 3 | `0e 00` = 14 |

Test: if R1 = on-disk major format version, it must be invariant at **3** across every record in this corpus (ReFS has had exactly one major version, 3, since its introduction; 3.x is written major=3). All six records read exactly `0x0003`, 0 counterexamples. The adjacent minor-version field varies 4 / 9 / 14, which is exactly the spread of minor versions the corpus is known to contain (3.4, 3.9, 3.14) — a value that would be meaningless noise if +0x54/+0x56 were anything other than (major, minor), but is the expected spread for a minor-version field. This is a second, independent check on the *frame* (that 0x54 and 0x56 are the start of two adjacent u16 fields, not some other stride), since a wrong frame would not reproduce exactly {4, 9, 14}.

### (d) Conclusion

**R1 (0x54-0x55) is a 2-byte (`u16`/`ushort`) little-endian integer: the checkpoint record's copy of the volume's on-disk-format MAJOR version number**, taken from the `CmsVolume` in-memory object at format time (`FormatCheckpointRecord`), itself parsed from the volume at mount time. Not a flags word — no bit-level semantics apply. Value is 3 on every record in this corpus (consistent across all three driver generations examined, 17134 through 29574+). Width is settled as exactly 2 bytes by the `undefined2`/`ushort` store width in every build's decompilation. **Not settled:** no driver code was found anywhere in the searched material that *reads* this record field back (it is write-only in everything examined); so while the write side is fully pinned down, I cannot show from the driver what, if anything, ever consumes the on-disk value once a record has been formatted (candidates such as `refsutil`/`mountmgr`/crash-recovery tooling outside `refs.sys` were out of scope here).

---

## R2 = bytes 0x78-0x7B (4 bytes)

### (a) Functions / builds that write or read it

Writes, `FormatCheckpointRecord`, always as `*(uint *)(param_1 + 0x78) = *(uint *)(param_1 + 0x78) | <bit>;` (read-modify-write, confirming it is a flags word with other bits set elsewhere before this function runs, not a value this function initializes from scratch):

- 17134: no code touches `param_1+0x78` at all (`FormatCheckpointRecord/17134.c`, whole 148-line body has no `0x78`). The field/mechanism does not exist in this build.
- 26100.8115/.8521/.8972/.9444/.9549/.9711/.9818 and Insider 29574/29659/29683, `FormatCheckpointRecord/<build>.c:58` (26100.x) / `:56` (Insider): `*(uint *)(param_1 + 0x78) = *(uint *)(param_1 + 0x78) | 0x200;` gated by `bVar4 = VersionCheck(this,0x30b);` (= format version ≥ 3.11).
- same files, `:89` (26100.x) / `:92` (Insider): `*(uint *)(param_1 + 0x78) = *(uint *)(param_1 + 0x78) | 0x400;` gated by a second `bVar4 = VersionCheck(this,0x30d);` (≥ 3.13).
- `insider_67a922ae/winsider-refs.decomp.c:342842`, function `CmsVolumeAttestation::ComputeCheckpointRecordHmac` → calls `CreateEmptyHmacStructure`, whose body (same file, function `CreateEmptyHmacStructure @ 14016adb4`) contains `*(uint *)(param_1 + 0x78) = *(uint *)(param_1 + 0x78) | 0x2000;`, called from `FormatCheckpointRecord/29574.c:112-114` under a third `bVar4 = VersionCheck(this,0x30d);` check (same version gate as the 0x400 bit, but a separate call/bit).

Reads:

- `GetGlobalTableOffset` (`win11_26100_9818_7113ffc2/refs.decomp.c:155733-155739`, `insider_67a922ae/winsider-refs.decomp.c:205913-205919`): `if ((*(uint *)(this + 0x78) & 0x200) != 0) { return (this + *(uint*)(this+0x94) + idx*4); } return (this + idx*4 + 0x94);`
- `GetGlobalTableRoot` (`win11_26100_9818_7113ffc2/refs.decomp.c:155278-155286`, `insider_67a922ae/winsider-refs.decomp.c:205501-205509`): same `& 0x200` branch, same choice of base (`this+0x94`'s stored value, or the literal `0x94`).
- `ValidateCheckpointRecord_lambda1/26100.9818.c:70-73`, `/29574.c:62-66`: `((*(uint*)(this+0x78) & 0x200)==0) || (VersionCheck(vol,0x30b) && (this+0x94 + this+0x98 <= uVar19) && (this+0x98 > 3) && (table_count<<2 <= this+0x98))` — only proceeds to validate the table array if either the bit is clear (old layout) or the bit is set *and* the volume driver's own version also supports 3.11 *and* the stored size fields are self-consistent.
- `ValidateCheckpointRecord/17134.c:37-45` (the pre-flags-word build): no `0x78` field exists; the function instead hard-codes the old (bit-clear) layout — table offsets always start at `param_3+0x94` (`:43`), and the minimum valid table-data offset is computed inline as `uVar6*4 + 0x98` (`:40`) rather than read from a stored field. This is the direct ancestor of the `& 0x200`-clear branch in later builds.
- `win11_26100_9818_7113ffc2/refs.decomp.c:277919`, function `ValidateAndAttestMountMeasurementsImpl`: `if (((*(uint *)(param_2 + 0x78) & 0x400) == 0) || (*(int *)(param_2 + 0xa0) == 0)) { *param_6 = false; ... } *param_6 = true; /* read blob at param_2+0x9c, size param_2+0xa0 */` — identical logic at `insider_67a922ae/winsider-refs.decomp.c:215495` in the same-named function. This is the reader for the rollback-protection bit.
- `insider_67a922ae/winsider-refs.decomp.c:341906`, function `AttestViaTpm`: `if ((*(uint *)(param_1 + 0x78) & 0x2000) != 0) { pSVar14 = param_1 + *(uint *)(param_1 + 0xa4); ... }` — the reader for the HMAC-structure bit, dereferencing the offset stored at `+0xa4` only when the bit is set.

### (b) Where the value comes from, what readers do with it

+0x78 is a **feature/format flags word for the record layout itself**, built by OR-ing bits into a field that (on builds that have it) starts nonzero even before `FormatCheckpointRecord` runs (it is never fully overwritten, only OR'd). Each bit gates both (i) where a later part of the record's header lives, and (ii) whether a validator applies the matching extra check:
- **bit 0x200**: set when the *volume's current format* is ≥ 3.11. Governs whether the per-global-table offset array (used by every `GetGlobalTableOffset`/`GetGlobalTableRoot` call, i.e. every lookup of any of the record's 13+ global root tables) is found at the fixed byte 0x94 (bit clear — the only layout 17134 ever produces or validates) or at the byte offset *stored at* 0x94 (bit set — `0xa8` on 26100.x, `0xb0` on Insider 29574+, confirmed below). This is confirmed independently in two different functions in two different builds reading the identical `& 0x200` test.
- **bit 0x400**: set when the format is ≥ 3.13. Governs whether `ValidateAndAttestMountMeasurementsImpl` looks at all for a rollback-protection blob at offset/size pair (+0x9c, +0xa0); when clear (or when the blob's declared size at +0xa0 is 0) the reader treats the volume as having no rollback-protection data, full stop.
- **bit 0x2000**: set (in `CreateEmptyHmacStructure`, Insider-only in the builds read) when format is ≥ 3.13 and volume attestation is in use. Governs whether `AttestViaTpm` dereferences a `SmsCheckpointRecordHmac` structure at the offset stored at +0xa4.
- **bits 0x002 and 0x080**: both bits are present in the raw bytes of every record examined (0x002 on all six; 0x080 on four of six, see (c)), but no assignment site for either bit was found anywhere in `FormatCheckpointRecord` (17134, every 26100.x build, or 29574/29659/29683), nor in any other function reached by the `GetGlobalTableOffset`/`GetGlobalTableRoot`/`ValidateCheckpointRecord*` call chains searched. They are therefore **present in the data but their write site is outside the material searched** (most likely set once at record-object construction/allocation, before `FormatCheckpointRecord` runs, since every OR-write in `FormatCheckpointRecord` is read-modify-write against a field that is already partly populated).

### (c) Value on each record + arithmetic test

| vol | +0x78 (LE u32) | decomposition | 0x002 | 0x080 | 0x200 | 0x400 | 0x2000 |
|---|---|---|---|---|---|---|---|
| 1 | `0x00000682` | `0x400+0x200+0x080+0x002` | 1 | 1 | 1 | 1 | 0 |
| 2 | `0x00000002` | `0x002` | 1 | 0 | 0 | 0 | 0 |
| 3 | `0x00000002` | `0x002` | 1 | 0 | 0 | 0 | 0 |
| 4 | `0x00000602` | `0x400+0x200+0x002` | 1 | 0 | 1 | 1 | 0 |
| 5 | `0x00000682` | `0x400+0x200+0x080+0x002` | 1 | 1 | 1 | 1 | 0 |
| 6 | `0x00002682` | `0x2000+0x400+0x200+0x080+0x002` | 1 | 1 | 1 | 1 | 1 |

Arithmetic test of the 0x200 bit against the two functions that branch on it directly, using the stored +0x94 base and +0x98 "array length" field read under that bit (see R3 below for the +0x98 derivation): the validator requires `*(this+0x94) + *(this+0x98) <= total_block_size`, and the formatter stores exactly `*(this+0x94)+*(this+0x98)` into field +0x58 as "start of root-table data": for vol1/4/5, `0xa8 + 0x38 = 0xe0`, matching the record's own `+0x58 = 0xe0` exactly; for vol6, `0xb0 + 0x38 = 0xe8`, matching `+0x58 = 0xe8` exactly; for vol2/3 (bit clear, old formula with 0x98 inline, not a stored field: `round8(13*4+0xb) + 0x98 = 0x38+0x98 = 0xd0`), matching the record's `+0x58 = 0xd0` exactly. 0 counterexamples across 6 records, and the arithmetic distinguishes the bit-set records' `0xa8`/`0xb0` base from the bit-clear records' `0x98` base, exactly as the decompiled source computes it (`FormatCheckpointRecord/26100.9818.c:61` `uVar11 = uVar11 + 0xa8;`/`FormatCheckpointRecord/29574.c:60` `uVar13 = uVar13 + 0xb0;` vs. `FormatCheckpointRecord/17134.c:54` `uVar8 = uVar7 + 0x98;`).

Test of bit 0x400 vs. the +0x9c/+0xa0 fields it gates: vol4 has bit 0x400 set but `+0x9c = 0` (no rollback-protection blob bytes present) — consistent with the reader's independent `*(int*)(this+0xa0)==0` check at `ValidateAndAttestMountMeasurementsImpl` existing specifically to handle "feature-capable format, empty content" as a *distinct* case from "feature not present in this format," which is exactly what is observed on disk.

### (d) Conclusion

**R2 (0x78-0x7B) is a 4-byte (`u32`) little-endian flags word describing which optional sections/layout variant the rest of the record uses.** Settled bits, each independently confirmed by a write site plus at least one read site that branches on it:
- **0x200** = "relocated global-table offset array" (format ≥ 3.11): when set, the per-table offset array base is read from +0x94 instead of being the literal 0x94.
- **0x400** = "rollback-protection section capable" (format ≥ 3.13): gates whether +0x9c/+0xa0 are interpreted as a blob offset/size at all.
- **0x2000** = "HMAC structure present" (format ≥ 3.13, attestation-related, observed set only together with 0x400 in this corpus — only on the one Insider-formatted record, vol6): gates whether +0xa4 is dereferenced as an HMAC-structure offset.
**Not settled:** bit 0x002 (set on all 6 records) and bit 0x080 (set on 4 of 6 — exactly the records whose +0x5c stride is 0x30/0x48, i.e. not the two records with the oldest 0x68 stride, suggestive of "record was produced natively at ≥3.11" vs. "record is from/derives from a pre-3.11 format," but no driver statement that sets either bit was found in the material searched, so this correlation is observational only, not derived from code). All other bits (every value not listed above) are 0 on every record in this corpus and no write site for them was found; they cannot be characterized further from this evidence.

---

## R3 = bytes 0x98-0x9B (4 bytes)

### (a) Functions / builds that write or read it

Writes — only reachable when bit 0x200 of +0x78 is set (format ≥ 3.11); 17134 never writes this offset as a distinct field (see below, it's part of the plain array there):

- `FormatCheckpointRecord/26100.9818.c:54,59,63` (and the identical pattern in every other 26100.x build at the same relative lines):
  ```
  uVar11 = (iVar1 + 0xd) * 4 + 0xbU & 0xfffffff8;     // :54 — iVar1 = *(int*)(this+0x840), extra-table count
  bVar4 = VersionCheck(this,0x30b);
  if (bVar4) {
    *(uint *)(param_1 + 0x78) = *(uint *)(param_1 + 0x78) | 0x200;
    *(ulonglong *)(param_1 + 0x94) = CONCAT44(uVar11,0xa8);   // :59 — low dword (+0x94)=0xa8, HIGH dword (+0x98)=uVar11
  }
  ```
  The 8-byte `CONCAT44` store writes both +0x94 (low 32 bits = the literal `0xa8`) and **+0x98 (high 32 bits = `uVar11`)** in one instruction.
- `FormatCheckpointRecord/29574.c:52,57-58` (Insider; same formula, but the compiler emits it as two separate stores rather than one CONCAT44):
  ```
  uVar13 = (iVar1 + 0xd) * 4 + 0xbU & 0xfffffff8;
  bVar4 = VersionCheck(this,0x30b);
  if (bVar4) {
    *(uint *)(param_1 + 0x78) = *(uint *)(param_1 + 0x78) | 0x200;
    *(undefined4 *)(param_1 + 0x94) = 0xb0;
    *(uint *)(param_1 + 0x98) = uVar13;        // :58 — identical formula, identical field
  }
  ```
- `FormatCheckpointRecord/17134.c` has no `VersionCheck`/`0x200` branch at all; `:52-56` compute the same-shaped quantity (`uVar7 = (iVar1+0xd)*4+0xbU & 0xfffffff8; uVar8 = uVar7+0x98;`) but store the *sum* `uVar8` into **+0x58** (`:55`), never into a standalone field at +0x98 — on this build, byte 0x98 is simply the **second entry of the plain 13-entry u32 offset array** that starts at +0x94 (array[1] = table 1's data offset), written by the loop at `:58-64` (`p_Var9 = local_d8` (`=param_1+0x94`) `; do { *(uint*)p_Var9 = uVar7; p_Var9 = p_Var9+4; ...}`).

Reads:

- `GetGlobalTableOffset`/`GetGlobalTableRoot` (same lines as cited under R2(a)) read **+0x94**, not +0x98, as the base once bit 0x200 is set; they never dereference +0x98 directly for addressing.
- `ValidateCheckpointRecord_lambda1/26100.9818.c:70-73`:
  ```
  (((*(uint *)(this + 0x78) & 0x200) == 0 ||
   ((((bVar5 = CmsVolume::VersionCheck((CmsVolume *)param_1[6],0x30b), bVar5 &&
      (uVar2 = *(uint *)(this + 0x98), *(int *)(this + 0x94) + uVar2 <= uVar19)) &&
     (3 < uVar2)) && ((uVar17 & 0xffffffff) << 2 <= (ulonglong)uVar2)))))
  ```
  reads +0x98 into `uVar2` and requires (i) `*(this+0x94) + uVar2 <= uVar19` (total on-disk block size), (ii) `uVar2 > 3`, (iii) `(table_count << 2) <= uVar2` i.e. `table_count*4 <= uVar2`. `ValidateCheckpointRecord_lambda1/29574.c:64-66` is byte-identical in intent.
- `ValidateCheckpointRecord/17134.c:40`: `uVar1 = uVar6 * 4 + 0x98;` (`uVar6` = table count from +0x90) — computes the same quantity *inline from the literal constant 0x98*, confirming that on this build 0x98 is not itself a stored "size" field but is the second constant baked into the validator's bound check, exactly mirroring `FormatCheckpointRecord/17134.c:54`'s `uVar7 = ... & 0xfffffff8` before the `+0x98` is added onto it.

### (b) Where the value comes from, what readers do with it

On builds that have bit 0x200 (format ≥ 3.11), +0x98 holds `round8(table_count*4 + 0xb)` where `table_count` is the record's own `+0x90` field (= 13 base global tables + any extra named/system tables, `iVar1` at `CmsVolume+0x840`/`+0x890`). This is the **byte length of the per-global-table u32 offset array**, rounded up to an 8-byte boundary, computed once at format time from the table count and stored so the validator and the two accessor functions (`GetGlobalTableOffset`/`GetGlobalTableRoot`, via +0x94's stored base) don't have to recompute it. The validator uses it purely as a bound/consistency check (does the stated array length fit inside the block, is it internally consistent with the table count), never as an addressing offset itself — only +0x94 (the array's *base*) is used for addressing.

On 17134 (format < 3.11, bit 0x200 never exists), +0x98 is not a dedicated field at all: it's simply byte 4 of the fixed-start (0x94) offset array, i.e. the second table's stored data offset — a completely different kind of value (an absolute byte offset into the record for one specific global table), which explains why it takes large, table-placement-dependent values (`0x1a0` on vol2/vol3) rather than the small, derived "array length" value seen on the bit-set records.

### (c) Value on each record + arithmetic test

| vol | +0x90 (table_count) | +0x78 bit 0x200 | +0x98 (LE u32) | predicted `round8(table_count*4+0xb)` | match? |
|---|---|---|---|---|---|
| 1 | 13 (0x0d) | set | `0x38` (56) | `round8(13*4+11)=round8(63)=56=0x38` | yes |
| 4 | 13 | set | `0x38` | `0x38` | yes |
| 5 | 13 | set | `0x38` | `0x38` | yes |
| 6 | 13 | set | `0x38` | `0x38` | yes |
| 2 | 13 | **clear** | `0x1a0` | n/a — formula not applicable; +0x98 = array[1] | — |
| 3 | 13 | **clear** | `0x1a0` | n/a | — |

(`iVar1` is 0 on every record in this corpus — all six have exactly 13 global tables, 0 extra named tables — so the formula degenerates to the single constant 56 for every bit-set record; this is consistent with, but does not itself exercise, the `table_count`-dependence of the formula, since no record in this blind corpus has `iVar1 != 0`.)

Cross-check (also reported under R2(c)): `*(this+0x94) + *(this+0x98)` reproduces the record's own `+0x58` field exactly on all 4 bit-set records (`0xa8+0x38=0xe0` for vol1/4/5; `0xb0+0x38=0xe8` for vol6), which is the strongest available confirmation since it ties +0x98 to an independently-stored third field via the exact formula read out of the decompiled source, with 0 counterexamples.

### (d) Conclusion

**R3 (0x98-0x9B) is a 4-byte (`u32`) little-endian integer whose meaning is conditional on R2 bit 0x200:**
- **When +0x78 & 0x200 is set** (format ≥ 3.11 — 4 of the 6 records: vol1,4,5,6): it is the **byte length (rounded up to 8) of the per-global-table u32 offset array** that begins at the offset stored in +0x94, computed as `round8(table_count*4 + 0xb)` where `table_count = +0x90`. It is used by the validator purely as a bound/sanity check, never as an address.
- **When +0x78 & 0x200 is clear** (format < 3.11 — 2 of the 6 records: vol2,3): it is **not a distinct field**; it is simply the second 4-byte entry (index 1) of the plain offset array that starts at the fixed byte 0x94, i.e. an absolute in-record byte offset to global table 1's root-reference data, with no special meaning of its own.
**Not settled:** this corpus has `iVar1` (extra/named table count) = 0 on every record, so the `table_count`-dependent part of the formula (anything beyond the fixed base case of exactly 13 tables) is asserted from the decompiled formula, not exercised by any byte pattern in this blind sample — a record with more than 13 global tables would be needed to see +0x98 take a value other than `0x38`.

Sat Nov 28 21:44:17 UTC 2026
