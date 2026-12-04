# Independent second reading: ReFS boot sector (`_REFS_BOOT_SECTOR`) byte audit

Start (UTC, `date -u`): Sat Nov 28 19:50:02 UTC 2026

Scope: read only the decompiled driver code under
`analysis/reports/v1.14.2/driver_export/vbr/<FunctionName>/<build>.c` (and `.norm.c` /
`IDENTITY.tsv` for cross-build identity), plus the full per-binary decompilations under
`analysis/static/decompiled/<dir>/*.decomp.c` when a callee needed more context
(`BCryptHash` only — no ReFS-internal callee needed this). No disk image, no reference/errata/register
file, no forefstdev docs were read. All conclusions below are derived solely from the cited lines.

Builds read for every question: **17134** (`win10_e38fe4ac/refs_win10.decomp.c`), **26100.9818**
(`win11_26100_9818_7113ffc2/refs.decomp.c`), **29574** (`insider_67a922ae/winsider-refs.decomp.c`).
Spot-checked for build drift, cited where it matters: 26100.8115, 29659, 29683, 26100.9974 (no symbols).
All file:line citations below are paths relative to the `driver_export/vbr/` directory unless noted.

---

## Q1. `RefsIsBootSectorOurs` — every test, and which of the first 0x58 bytes it does NOT examine

Read: `RefsIsBootSectorOurs/17134.c`, `/26100.9818.c`, `/29574.c` (identity groups A, B, D — logic identical,
only variable naming/typing differs; 29659/29683 are group E, also logic-identical per `IDENTITY.tsv`
`norm_sha256_16`).

**Non-boot-sector-byte inputs tested first** (all three builds, e.g. `RefsIsBootSectorOurs/26100.9818.c:16-17`):
- Two global flags are read and must both be `0` for the routine to proceed at all: `DriverDebug`/an
  unnamed `DAT_` global on 17134 (`17134.c:15`), two unnamed `DAT_` globals on 26100.9818/29574
  (`26100.9818.c:16`, `29574.c:16`). If either is non-zero, the function returns `0` (false) without
  examining the buffer at all — the return path masks the low byte to 0 unconditionally
  (`17134.c:51`, `26100.9818.c:48`, `29574.c:46`).
- `param_2` (the VCB), not the boot sector:
  - `+0x114` (u32) `uVar2`, must be `> 0xff` (`17134.c:16`, `26100.9818.c:17`, `29574.c:17`).
  - `+0x118`, `+0x120` (u32 each): at the end, `*(param_2+0x118) <= iVar3*uVar2 || *(param_2+0x120) <= iVar3*uVar2`
    must hold (`17134.c:45-46`, `26100.9818.c:42-43`, `29574.c:40-41`).
  - The field compared against boot-sector `+0x18`: `param_2+0x198` on 17134 (`17134.c:44`), but
    `param_2+0x1f0` on 26100.9818 and 29574 (`26100.9818.c:41`, `29574.c:39`) — a VCB struct-offset shift
    between v3.4 and v3.14/Insider, not a behavior change.

**Boot-sector byte tests, in order (offset, width, condition):**
1. `+0x03..+0x06` (4 bytes): must equal `'R','e','F','S'` (`17134.c:17-19`, `26100.9818.c:18-20`,
   `29574.c:18-20`).
2. `+0x07` (byte): must be `0` (`17134.c:19`, `26100.9818.c:20`, `29574.c:20`).
3. `+0x08` (byte): must be `0` (`17134.c:20`, `26100.9818.c:21`, `29574.c:21`).
4. `+0x09`, `+0x0A` (2 bytes): must both be `0` (`17134.c:21`, `26100.9818.c:22`, `29574.c:22`).
5. `+0x14` (u16, `uVar1`): must be `> 0x57` (87) **and** `<= uVar2` (the VCB's `+0x114`)
   (`17134.c:22-23`, `26100.9818.c:23-24`, `29574.c:23-24`).
6. `+0x16` (u16, stored checksum): compared equal to a computed value (see checksum loop below)
   (`17134.c:36`, `26100.9818.c:34`, `29574.c:33`).
7. `+0x20` (u32): `(value - 0x200) < 0xe01` unsigned, i.e. value in `[0x200, 0x1000]` (512..4096)
   (`17134.c:37`, `26100.9818.c:35`, `29574.c:33`).
8. `+0x24` (u32, `iVar3`): must be one of `{1,4,8,16,32,64,128,256,512}` — tested as
   `iVar3==0x80 || iVar3==0x100 || iVar3==0x200 || ((iVar3-1)<0x40 && bit (iVar3-1) set in the mask
   0x8000000080008089)`. Decoding that mask gives bit positions `{0,3,7,15,31,63}`, i.e. `iVar3-1 ∈
   {1,4,8,16,32,64}` (computed with `python3`, see transcript) (`17134.c:41-42`, `26100.9818.c:36-38`,
   `29574.c:34-36`).
9. `+0x18` (u64): must be `!= 0` **and** `<=` the VCB field noted above (`+0x198` on 17134, `+0x1f0` on
   26100.9818/29574) (`17134.c:43-44`, `26100.9818.c:40-41`, `29574.c:38-39`).

**Checksum loop** (Fletcher-16-style, all three builds identical in effect): starting index 3, while
index `< uVar1` (the `+0x14` value), for every index except `0x16` and `0x17` (tested as
`(ushort)(index-0x16) > 1`), fold the byte at that index into a running 16-bit accumulator; compare the
final low 16 bits to `+0x16` (`17134.c:24-35`, `26100.9818.c:25-33`, `29574.c:25-32`). Since `+0x14` must
be `> 0x57`, this loop necessarily visits (at minimum) every index `3..0x57` except `0x16`/`0x17` — i.e.
every byte of the first `0x58` bytes from `3` to `0x57` is read (and folded into the checksum) if it is
not the checksum field itself.

**Which offsets of the first 0x58 bytes are NOT examined at all** (neither directly tested nor folded
into the checksum): **only `0x00`, `0x01`, `0x02`**. The loop starts at index 3, and there is no other
read below index 3 anywhere in the function, on any of the three builds.

(`0x16`/`0x17` are excluded from the *fold* but are examined directly as the stored checksum value, so
they are not "unexamined".)

---

## Q2. `InitializeVcbFromBootSector` — every boot-sector offset read, width, condition, destination

Read: `InitializeVcbFromBootSector/17134.c` (383 bytes, group A), `/26100.9818.c` (350 bytes, group B —
identical `norm_sha256_16` across every 26100.x build 8115..9818), `/29574.c` (322 bytes, group D).
`29659`/`29683` are group E; `diff`'d against 29574 and found to differ only in VCB struct offsets and
register allocation (`InitializeVcbFromBootSector/29574.c` vs `29659.c`), not in which boot-sector bytes
are read.

Parameter naming: `param_1` = VCB, `param_2` = a secondary output (only `+0x18` of it is written, from
boot-sector `+0x38`), `param_3` = the boot-sector buffer.

| Offset | Width | Condition | Destination | Builds |
|---|---|---|---|---|
| `+0x28` | 1 byte, then another 1 byte (two `undefined1` stores) | unconditional | VCB `+0x292`/`+0x293` | 17134 (`17134.c:15-16`) |
| `+0x28` | u16 (one 2-byte move) | unconditional | VCB `+0x318` | 26100.9818 (`26100.9818.c:16`), 29574 (`29574.c:15`) — same bytes, different codegen |
| `+0x20` | u32 | unconditional | VCB `+0x114`; also used in `+0x24 * +0x20` product | all three (`17134.c:17`, `26100.9818.c:17,19`, `29574.c:16,18`) |
| `+0x24` | u32 | unconditional | multiplied by `+0x20`'s value → VCB `+0x110` | all three (`17134.c:19`, `26100.9818.c:20`, `29574.c:18`) |
| `+0x18` | u64 | unconditional | VCB `+0x198` (17134) / `+0x1f0` (26100.9818, 29574) | all three (`17134.c:21-22`, `26100.9818.c:22-23`, `29574.c:20-21`) |
| `+0x16` | u16 | unconditional | VCB `+0x294` (17134) / `+0x31c` (26100.9818) / `+0x31a` (29574) | all three (`17134.c:23,25`, `26100.9818.c:24,26`, `29574.c` — same field, mirrored by `uVar1`) |
| `+0x38` | u64, and separately the low u32 of the same 8 bytes | unconditional | VCB `+0x1a0` (17134) / `+0x1f8` (26100.9818/29574), and `param_2+0x18` (low 4 bytes) | all three (`17134.c:51-52`, `26100.9818.c:49-50`, `29574.c:49-50`) |
| `+0x2c` | u32, bits 0 and 1 | see Q3 | VCB `+4` (17134) / `+0x18` (26100.9818, 29574), bit `0x80` | all three (`17134.c:60-64`, `26100.9818.c:51-55`, `29574.c:51-55`) |
| `+0x2c` | u32, bit 2 (`0x4`) | `(flags & 4) != 0` | VCB `+0x18` bit `0x80` | **17134 only** (`17134.c:68-70`) — not present in 26100.9818/29574's `InitializeVcbFromBootSector` at all (see Q3: on 26100.x this check moved into `RefsMountVolume` instead, testing the boot-sector buffer directly rather than a cached VCB bit) |
| `+0x2c` | u32, bit 5 (`0x20`) | unconditional read | packed `(bit>>5)&1 \| 0x38` into VCB `+0x2acc` (as a u16) | **26100.9818, 29574 only** (`26100.9818.c:59`, `29574.c:59`) — no 17134 equivalent |
| `+0x2c` | u32, bit 6 (`0x40`) | if set, read `+0x2a` instead of using default `2` | VCB `+0x31c` (26100.9818) / `+0x31a` (29574), u16 | **26100.9818, 29574 only** (`26100.9818.c:60-63`, `29574.c:60-63`) |
| `+0x2a` | 1 byte | only if `+0x2c` bit `0x40` set | see above | **26100.9818, 29574 only** — absent on 17134 |
| `+0x48` | u64 | unconditional | VCB `+0x33f0` (26100.9818) / `+0x33f0` (29574) | **26100.9818, 29574 only** — absent on 17134 (`26100.9818.c:65`, `29574.c:65`) |
| `+0x50` | u64 | unconditional | VCB `+0x33f8` | **26100.9818, 29574 only** — absent on 17134 (`26100.9818.c:64,66`, `29574.c:64,66`) |

Also notable but **not** present on 17134: the `0x1000 < uVar7` check that zeroed VCB `+0x290`
(`17134.c:48-50`) has no counterpart in 26100.9818/29574's read of this function (the whole branch is
gone, not just moved).

A field read from the *VCB itself* (not the boot sector) also feeds a shift computed in this function:
`param_1+0x188` (17134) / `param_1+0x1e0` (26100.9818, 29574) — this is a VCB-internal value, not a
boot-sector offset, cited only to avoid it being mistaken for one (`17134.c:47`, `26100.9818.c:48`,
`29574.c:48`).

**Summary of build differences:** 17134 reads boot-sector offsets `{0x14,0x16,0x18,0x20,0x24,0x28,0x2c,
0x38}`. 26100.9818 and 29574 read `{0x14,0x16,0x18,0x20,0x24,0x28,0x2a(conditional),0x2c,0x38,0x48,0x50}`
— i.e. three fields (`0x2a`, `0x48`, `0x50`) were added and the `bit2-of-0x2c → VCB` path and the
`0x1000<rows` path were removed, between 17134 and 26100.x/29574. 26100.9818 and 29574 read exactly the
same boot-sector offsets as each other.

---

## Q3. Flags at `+0x2C`

### Every function that writes boot-sector `+0x2c`

Identified by locating the variable that holds the boot-sector-buffer pointer in each function (confirmed
via the typed `_REFS_BOOT_SECTOR *` declarations on 26100.9818/29574, and via parameter/variable tracing
on 17134) and then finding assignments (not comparisons) to `<that var> + 0x2c`.

| Function | Builds confirmed | Bits written | Condition | Citation |
|---|---|---|---|---|
| `MsKmeUpdateBootSector` | 17134, 26100.9818 (direct); 29574 (indirect, via `UpdateBootSector`) | sets bit `0x10` | only when `param_2==0` (no new size given) **and** bit `0x10` not already set — 17134/26100.9818 `goto`-skip the whole read-modify-write if already set; **29574 does not skip**, it recomputes `local_364` (unchanged if already set) and still calls `UpdateBootSector`, which re-writes the same value | `MsKmeUpdateBootSector/17134.c:59-60`, `/26100.9818.c:59-60`, `/29574.c:40-50` |
| `UpdateBootSector` (Insider only; the generic rewrite helper) | 29574, 29659, 29683 | overwrites the **entire** `+0x2c` u32 with the caller-supplied value | only if the caller passes a non-null flags pointer (`param_2 != 0`) | `UpdateBootSector/29574.c:41-43` |
| `RefsSetBreakOnCorrupt` | 17134, 26100.9818 (direct read-modify-write); 29574 (inline, via `UpdateBootSector`) | sets or clears bit `0x01` | `param_3` (the break-on-corrupt request byte) `== 0` → clear; else → set | `RefsSetBreakOnCorrupt/17134.c:67-73`, `/26100.9818.c:81-84` (offsets confirmed via `IDENTITY.tsv` + direct read), `/29574.c:48-55` |
| `RefsMarkVolumeForUpgrade` | 26100.9818 (direct); 29574 (via `UpdateBootSector`) | sets bit `0x80` | only if bit `0x80` not already set (`-1 < (char)flags`, i.e. the low byte's sign bit, meaning `0x80`, is clear) **and** the volume's on-disk minor version is older than `GetVolumeUpgradeVersion`'s result | `RefsMarkVolumeForUpgrade/26100.9818.c:65-66`, `/29574.c:44-50` |
| `RefsUpgradeVersionInBootSector` (26100.x name) / `UpgradeVersionInBootSector` (Insider name) | 26100.9818 (direct); 29574 (via `UpdateBootSector`) | **clears** bit `0x80` | only if bit `0x80` was set | `RefsUpgradeVersionInBootSector/26100.9818.c:26,36-41` (clears at line 40, re-sets it at line 56 only if the subsequent `RefsWriteBootSector` call fails — a rollback), `UpgradeVersionInBootSector/29574.c:20,31-38` |
| `RefsMountVolume` | 17134, 26100.9818 (direct read-modify-write); 29574 (via `UpdateBootSector`, bundled with a `+0x40` default-fill, see Q6) | sets bit `0x02`; **additionally** sets bit `0x01` (so the field becomes `|3`) under an extra condition | bit `0x02`: set only if not already set, during the normal (non-blocked) mount path. Bit `0x01` is *additionally* OR'd in only if, at that moment, the VCB's own flags word (`local_158+0x18` on 26100.9818, populated earlier in this same mount by `InitializeVcbFromBootSector` from this same boot-sector `+0x2c` bit 0 — see below) has its top byte's sign bit set (tested as `(char)flags < 0`, i.e. VCB flags bit `0x80000000`) | `RefsMountVolume/17134.c:602-614`, `/26100.9818.c:622-631`, `/29574.c:676-704` (Insider: `local_188 = local_1c8\|2`, then `\|3` if `*(uint*)local_1b8 & 0x80` i.e. VCB `+0x18` bit `0x80`, then one `UpdateBootSector` call writes both the flags and `+0x40`) |

`RefsChangeVolumeSize` and `RefsScrubBootSector` were also checked: neither writes `+0x2c`.
`RefsChangeVolumeSize` only rewrites `+0x18` (size) and recomputes the `+0x16` checksum
(`RefsChangeVolumeSize/26100.9818.c:357,366`). `RefsScrubBootSector` performs no direct field access on
the boot sector at all — it only allocates a buffer and delegates to `RefsReadBootSector`
(`RefsScrubBootSector/26100.9818.c:24-31`).

### `InitializeVcbFromBootSector`: what bits 0 and 1 together decide

```
if ((flags & 1) == 0) {
    if ((flags & 2) != 0) { VCB_flag_0x80 = clear; }   // bit0 clear, bit1 set  -> explicit clear
}
else {
    VCB_flag_0x80 = set;                                // bit0 set (bit1 irrelevant) -> set
}
```
(`InitializeVcbFromBootSector/17134.c:60-67`, `/26100.9818.c:51-58`, `/29574.c:51-58` — identical logic,
only the destination VCB offset differs as noted in Q2's table.)

So: if boot-sector `+0x2c` bit 0 (`0x01`) is set, the VCB's own "break-on-corrupt" flag (bit `0x80` of the
VCB flags word) is forced **on**, regardless of bit 1. If bit 0 is clear, bit 1 (`0x02`) acts as a
"this field has been explicitly written at least once" marker: only when bit 1 is *also* set does the
function explicitly force the VCB flag **off**; if both bits are clear, the VCB flag is left at its
default (untouched — zero/"off" on a freshly allocated VCB).

**My reading of what bit 1 records** (interpretation, not a separate code fact): bit 1 is written
*together with* bit 0 only by `RefsMountVolume`, and nowhere else sets bit 1 alone. Read together with
`RefsSetBreakOnCorrupt` (which only ever touches bit 0) and `InitializeVcbFromBootSector`'s bit-0/bit-1
coupling, the two-bit pair looks like: bit 1 = "this volume has gone through a writable mount since the
break-on-corrupt scheme existed, so bit 0 is a valid/initialized value"; bit 0 = the live break-on-corrupt
state itself. On a volume whose boot sector predates this scheme (bit 1 never set), bit 0 is not trusted
as a clear-signal and the VCB flag is simply left at its default. This reading is consistent with every
write site examined but is not asserted as a fact beyond what the code shows — the driver itself does not
name the bits in any string or comment reachable from this export.

### `RefsMountVolume`: under what condition is bit 1 written, and what else is written with it

As in the table above: bit 1 (`0x02`) is written (if not already set) during the main body of the mount
sequence, gated only by a VCB flag `0x2000000` being clear (that flag is set earlier in the same function
only when `RefsEvaluateExternalMediaPolicy` blocks the mount as external media —
`RefsMountVolume/26100.9818.c:177`,`262` — i.e. this is a normal, non-blocked mount, not specifically a
"read-only vs writable" branch; **the function contains no read-only/write-protect test anywhere** that
I could find gating this code — `grep -i "readonly\|protect"` over the function found nothing relevant).
**Not settled by the code read:** whether this write is conditioned on the mount being for read-write
access specifically (the label "writable mount" is not spelled out anywhere in this function's code).

What else is written with it: on every build read, the `+0x16` checksum is recomputed and the buffer is
written back via `RefsReadWriteBootSector`/`RefsWriteBootSector` (mode 4) immediately after
(`RefsMountVolume/17134.c:635-646`, `/26100.9818.c:633-645`). On 29574 (Insider), the same bit-1/bit-0
write is bundled into a single `_VCB::UpdateBootSector` call that **also** writes boot-sector `+0x40`
(see Q6) in the same call when that field needed its default fill (`RefsMountVolume/29574.c:676-704`).

---

## Q4. `RefsWriteBootSector` / `WriteBootSector` (Insider)

Read: `RefsWriteBootSector/17134.c`, `/26100.9818.c`; `WriteBootSector/29574.c`. All three are logically
identical (29574 is a C++ `_VCB::WriteBootSector` thiscall wrapping the same two-copy write).

**Bytes per copy:** exactly `*(VCB+0x114)` bytes (the "bytes per sector" value established earlier — see
Q2, boot-sector `+0x20` → VCB `+0x114`) — one sector, from the caller-supplied buffer (`param_4` on
17134/26100.9818, `*param_2` on 29574's vector wrapper).

**Sectors and order:** two candidate sector numbers are computed: `local_28[0]/local_38[0]/local_48[0] = 0`
and `local_28[1]/local_38[1]/local_48[1] = VCB's total-sectors field (+0x198 on 17134, +0x1f0 on
26100.9818/29574) - 1` (the last sector). The write loop starts at index `1` (last sector) and counts
**down** to index `0` (sector 0), so when both copies are written the **last sector is written before
sector 0** (`RefsWriteBootSector/17134.c:43-56`, `/26100.9818.c:56-70`, `WriteBootSector/29574.c:53-64`).

**When the backup (last-sector) copy is skipped:** the loop's starting index is `0` instead of `1`
(i.e. only sector 0 is written) when:
- 17134: there is no associated device object at `VCB+0x68`, **or** a flag at
  `(*(VCB+0x68))+0xb5c` has bit `0x800000` set (`17134.c:36-42`).
- 26100.9818/29574: there is no device object at `VCB+0x70`, **or** bit `0x800000` of
  `(dev)+0xd34`/`+0xd84` is set, **or** bit `0x01` of `(dev)+0xd38`/`+0xd88` is set — i.e. the single
  17134 flag check was split into two separate flag checks by 26100.x/29574 (`26100.9818.c:46-48`,
  `WriteBootSector/29574.c:45-47`). The code does not name these flags; I did not resolve what device
  characteristic they represent from this export alone (**not settled by the code read**).

**Is anything else written?** Yes: before the two-sector write loop, if the volume's cached
old-total-sectors value (`VCB+400` on 17134 / `VCB+0x1e8` on 26100.9818/29574) differs from the
current total (`VCB+0x198`/`+0x1f0`) **and** the device exists and the same skip-flag(s) are clear, the
function first issues a write of `0`-filled bytes (`RefsSynchronousMetadataIo` with a zero source buffer,
`DAT_...`) at the **old** last-sector location (`oldTotal-1`), to erase a stale backup copy left behind
by a volume-size change, before proceeding to write the real copies at the new locations
(`17134.c:14-35`, `26100.9818.c:21-45`, `WriteBootSector/29574.c:21-44`). If that zero-write fails, the
function returns early without attempting the real write.

---

## Q5. `RefsReadBootSector` / `ReadBootSectorForMount` / `RefsReadBootSectorLocation`

Read: `RefsReadBootSector/17134.c`, `/26100.9818.c`; `ReadBootSectorForMount/29574.c`;
`RefsReadBootSectorLocation/17134.c`; `RefsReadBootSectorLocation/26100.9818.c` (diff-verified identical
logic to 17134, just widened types).

**Sector(s) and bytes:** `RefsReadBootSector`/`ReadBootSectorForMount` try **sector 0** first
(`local_38[0]/local_48[0] = 0`), reading `*(VCB+0x114)` bytes (one sector) via
`RefsReadBootSectorLocation`/`ReadBootSectorLocation` (`RefsReadBootSector/17134.c:19-24`,
`ReadBootSectorForMount/29574.c:51-56`).

**Condition for reading a sector other than sector 0:** only if the sector-0 read failed (status `< 0`)
**and** a secondary status value (`local_res8`/`local_res18[0]` on 17134/26100.9818, `local_res8[0]` on
29574 — populated by `RefsReadBootSectorLocation`/`ReadBootSectorLocation`) is **not negative**, i.e. the
failure was not a hard device I/O error. In that case the function retries at the **last sector**
(`VCB+0x198`/`+0x1f0` minus 1) (`RefsReadBootSector/17134.c:25-41`, `/26100.9818.c` same structure,
`ReadBootSectorForMount/29574.c:50-60`). If the sector-0 attempt fails with a hard error (that secondary
status *is* negative), no fallback to the last sector is attempted.

**`RefsReadBootSectorLocation` internals** (`RefsReadBootSectorLocation/17134.c`): for a given byte offset
(`param_4`, already `sector_index * bytes_per_sector`), it reads one sector's worth of bytes
(`_Size = VCB+0x114`) from each of `VCB+0x130` topology/mirror copies at that **same** offset, validating
each successfully-read copy with `RefsIsBootSectorOurs` and, on a mismatch among copies, attempting
`MsKmeSynchronousRepairFromCopy` (`RefsReadBootSectorLocation/17134.c:80-196`). This is the same mechanism
for both the sector-0 and last-sector reads — only the byte offset passed in differs.

---

## Q6. Fixed-offset access by byte range

Methodology: for each exported function, the boot-sector-buffer-holding variable was identified (via its
`_REFS_BOOT_SECTOR *` type where typed, or by tracing the parameter/variable through the function
otherwise — e.g. `param_1` in `RefsIsBootSectorOurs`, `param_3` in `InitializeVcbFromBootSector`,
`pvVar2`/`p_Var3`/`lVar1` in the three builds of `MsKmeUpdateBootSector`, etc.), then every
`<var> + 0xNN)` / `<var>[0xNN]` occurrence of that specific variable was located and checked against each
range (script run against 17134/26100.9818/29574, the three required builds, plus manual spot checks of
26100.8115/29659/29683 already covered by `IDENTITY.tsv` group identity for the functions in question).

- **`0x00-0x02`**: **none found**, on any build, in any function (fixed offset or otherwise) — confirmed
  directly for `RefsIsBootSectorOurs` (the checksum loop itself starts at index 3; see Q1) and by an
  identifier-scoped search over the other 18 functions turning up no match below index 3 at all.

- **`0x0B-0x0F`**: **no fixed single-field access found**. These bytes are only ever touched as part of
  the whole-buffer Fletcher-style checksum fold (`RefsIsBootSectorOurs`, `MsKmeUpdateBootSector`,
  `RefsSetBreakOnCorrupt`, `RefsMarkVolumeForUpgrade`, `RefsUpgradeVersionInBootSector`/
  `UpgradeVersionInBootSector`, `RefsChangeVolumeSize`, and inside `UpdateBootSector`) — never read or
  written by a literal offset in this range on its own.

- **`0x10-0x13`**: same as `0x0B-0x0F` — **no fixed single-field access found**, only checksum-fold
  coverage.

- **`0x2B`**: **none found** — a direct grep for `+ 0x2b)` / `[0x2b]` across every function/build file in
  the export returned zero matches. (`+0x2A`, the byte immediately before it, *is* read — conditionally,
  by `InitializeVcbFromBootSector` on 26100.9818/29574 only — see Q2; `0x2B` itself is never referenced.)

- **`0x30-0x37`**: **none found** on the boot-sector buffer. Every hit for literal `0x30`/`0x34`/etc. in
  this range across the whole export belongs to unrelated structures reached through other pointers in
  the same functions — a `_FILE_OBJECT`/device-object field (`*(longlong*)(param_2+0xb8)+0x30` in
  `RefsSetBreakOnCorrupt`/`RefsChangeVolumeSize`, `RefsMountVolume/*.c:121-130` etc.) or
  `CmsAllocatorBase`-internal offsets inside `LoadAllocatorSummary` (see below) — never the boot-sector
  pointer itself, confirmed by identifier-scoped search.

- **`0x40-0x47`**: **found.** Two distinct accesses, both an 8-byte (u64) field at offset `0x40`:
  1. `RefsMountVolume` (17134, 26100.9818, 29574, and by the same pattern 26100.8521/8972/9444/9549/9711
     and 29659/29683) reads this field and, if it reads as `0`, writes the constant `0x4000000` into it,
     gated on the version check having passed and (on 17134) the external-media-block VCB flag being
     clear: `RefsMountVolume/17134.c:229-231`, `/26100.9818.c:281-284`, `/29574.c:260-262` (29574 computes
     the default into a local, `local_110`, and only writes it back to the buffer later via
     `UpdateBootSector` — see next point).
  2. `UpdateBootSector` (Insider only — 29574/29659/29683): `*(__uint64*)(lVar2+0x40) = *param_4;`,
     writing an arbitrary caller-supplied 8-byte value when `param_4 != 0` (`UpdateBootSector/29574.c:47-48`).
     `RefsMountVolume/29574.c:701-704` is the caller that uses this, bundling the `+0x40` default-fill
     together with the mount-time `+0x2c` flags write (see Q3) into one `_VCB::UpdateBootSector` call.
  - 17134/26100.9818 have no separate generic rewrite helper for `+0x40` — the default-fill in
    `RefsMountVolume` writes the buffer field directly.

- **`0x58-0x1FF`**: **no fixed single-field access found**, on the required builds, by any of the 21
  exported functions, against any of the boot-sector-buffer identifiers traced for this audit
  (script-verified: zero matches `>= 0x58` for every traced identifier/file pair). All transfers covering
  bytes beyond `0x58` are whole-buffer operations sized to one sector (`*(VCB+0x114)` bytes, bounded to
  `[0x200,0x1000]` by Q1's `+0x20` check) — the `memset`/`memcpy` calls in `RefsReadBootSectorLocation`
  and the I/O calls in `RefsWriteBootSector`/`RefsSynchronousMetadataIo` — never a literal per-field
  offset into that range.

**Note on `LoadAllocatorSummary`:** this function does **not** operate on the `_REFS_BOOT_SECTOR` buffer
at all — its parameter is a `CmsAllocatorBase`/container-allocator structure
(`LoadAllocatorSummary/17134.c:6-10`), and the many `0x0B`/`0x0C`/`0x10`-range literal offsets found in it
by the broad grep are indices into that unrelated structure (confirmed by reading its signature and the
surrounding code). It is included in the export set presumably because it populates the VCB `+0x118`/
`+0x120` fields that `RefsIsBootSectorOurs` cross-checks (Q1), not because it touches boot-sector bytes
directly. **`InitializeDevice`** likewise contains no reference to `_REFS_BOOT_SECTOR`/`BootSector` at all
on any build read (`grep -n "BOOT_SECTOR\|BootSector"` → no hits) and was excluded from the above table
for the same reason.

---

## Q7. Which functions recompute the checksum at `+0x16`, over which bytes

All of the following recompute via the identical loop: start index 3, step to (not including) the value
at `+0x14`, skip indices where `(ushort)(index-0x16) <= 1` (i.e. skip `0x16` and `0x17`), fold each
remaining byte into a 16-bit running value, store the final result at `+0x16`:

- **`RefsIsBootSectorOurs`** — computes it to **verify** against the stored value (read path, not a
  write) (`17134.c:24-36`, `26100.9818.c:25-34`, `29574.c:25-33`).
- **`MsKmeUpdateBootSector`** — recomputes and writes, on both the "set bit 0x10" branch and the
  "resize" branch (17134/26100.9818 direct: `17134.c:62-70,75-86`, `26100.9818.c:61-71,73-87`; 29574
  delegates to `UpdateBootSector`, see below).
- **`UpdateBootSector`** (Insider helper used by `MsKmeUpdateBootSector`, `RefsMarkVolumeForUpgrade`,
  `RefsSetBreakOnCorrupt`, `UpgradeVersionInBootSector`, and `RefsMountVolume` on Insider) — one shared
  recompute site for all of these callers (`UpdateBootSector/29574.c:56-62`).
- **`RefsSetBreakOnCorrupt`** — 17134/26100.9818 direct (`17134.c:74-83`, `26100.9818.c` equivalent);
  29574 via `UpdateBootSector`.
- **`RefsMarkVolumeForUpgrade`** — 26100.9818 direct (`26100.9818.c:62-69`); 29574 via `UpdateBootSector`.
- **`RefsUpgradeVersionInBootSector`/`UpgradeVersionInBootSector`** — 26100.9818 direct
  (`26100.9818.c:42-50`); 29574 via `UpdateBootSector`.
- **`RefsChangeVolumeSize`** — direct, all builds read (`26100.9818.c:357-366`).
- **`RefsMountVolume`** — direct on 17134/26100.9818 (`17134.c:615-626` region, `26100.9818.c:633-644`);
  via `UpdateBootSector` on 29574.

In every case, the byte range summed is the same as `RefsIsBootSectorOurs`'s verification range: `[3,
*(+0x14))` excluding `{0x16,0x17}`.

---

## Q8. `MsKmeGenerateBootSectorSha256Hash` (Insider)

Read: `MsKmeGenerateBootSectorSha256Hash/29574.c`, `/29659.c`, `/29683.c` — all three are byte-identical
after normalization (`IDENTITY.tsv` group A, same `norm_sha256_16` for all three). Also checked the full,
un-exported decompilation (`analysis/static/decompiled/insider_67a922ae/winsider-refs.decomp.c:242982`)
to confirm the export is not truncated — it is the complete function body.

The function body is only:
```c
void __cdecl MsKmeGenerateBootSectorSha256Hash(_VCB *param_1, TmsCappedArray<enum_utl::byte,64> *param_2)
{
  TmsCappedArray<enum_utl::byte,64>::Create(param_2,0x20);
  BCryptHash(0x41,0,0);
  return;
}
```
It allocates a 32-byte (`0x20`) output buffer, consistent with a SHA-256 digest. **Not settled by the
code read:** which bytes it hashes. The call to `BCryptHash` here shows only 3 arguments, but the real
Windows CNG `BCryptHash` API takes an algorithm handle plus secret/input/output buffer-and-length pairs
(far more than 3 operands) — this decompilation did not resolve the actual input-buffer pointer, input
length, or output-buffer arguments, and `param_1` (the VCB, which would be expected to supply the boot
sector bytes) is passed into the function but is **not referenced anywhere in the visible decompiled
body**. I cannot determine from this code which boot-sector bytes (if any specific sub-range, or the
whole sector) are hashed, or what else is hashed alongside them; this is a genuine gap in the
decompilation, not something resolvable by reading a different driver function (`BCryptHash` is an
external/imported Windows API, not a ReFS driver function with its own source in this export).

---

## Q9. `+0x28` / `+0x29`

**Who reads them, and at what width:**
- `InitializeVcbFromBootSector` — reads both bytes together as one u16 (`+0x28`/`+0x29`), unconditionally,
  no test on the value; stores to a VCB field (see Q2) (`17134.c:15-16`, `26100.9818.c:16`, `29574.c:15`).
- `RefsUpgradeVersionInBootSector` (26100.9818) / `UpgradeVersionInBootSector` (29574) — reads both as
  individual bytes (major at `+0x28`, minor at `+0x29`), compares them against a candidate version from
  `GetVolumeUpgradeVersion`, and conditionally **writes** `+0x28`/`+0x29` (as one u16) with the newer
  value (`RefsUpgradeVersionInBootSector/26100.9818.c:23-24,30-35`; `UpgradeVersionInBootSector/29574.c:20,
  25-29` plus the write inside `UpdateBootSector/29574.c:54`, guarded by `param_6 != 0`).
- `RefsMountVolume` — reads both bytes directly from the boot-sector buffer (not the VCB-cached copy) and
  tests them, in two places, each with its own condition and status (below).

**Tests and status on failure, `RefsMountVolume`:**
- **17134**: major (`+0x28`) must equal `3`, tested first (`17134.c:203-206`); if not, falls straight to
  the common failure label. Minor (`+0x29`) must be `<= 4`; if `> 4`, also falls to the same failure label
  (`17134.c:223-224`). The failure label raises status `0xC000014F` (`-0x3ffffeb1`) via
  `RefsRaiseStatusInternal` (`17134.c:212-221`).
- **26100.9818**: single combined condition `major != 3 || minor > 0xe` (14); on failure, raises the same
  status `0xC000014F` (`-0x3ffffeb1`) (`26100.9818.c:238-253`).
- **29574 (Insider)**: single combined condition `major != 3 || minor > 0xf` (15); same status
  `0xC000014F` (`29574.c:239-243`, with the `RefsRaiseStatusInternal` call shown a few lines above at
  `29574.c:255-258` in the equivalent pre-check block for the `ReadBootSectorForMount`-driven path — the
  status constant `0xc000014f`/`-0x3ffffeb1` recurs identically).

So the only thing that differs across the three required builds is the **accepted minor-version
ceiling**: `<=4` on 17134, `<=0xe` (14) on 26100.9818, `<=0xf` (15) on 29574 — the status code
(`0xC000014F`) and the "major must be exactly 3" requirement are identical on all three. If the version
is within range, `RefsMountVolume` (17134/26100.9818) or `ReadBootSectorForMount` (29574) goes on to call
`RefsUpgradeVersionInBootSector`/`UpgradeVersionInBootSector` to potentially bump `+0x28`/`+0x29` further,
as above — gated by the external-media-block VCB flag being clear.

---

Finish (UTC, `date -u`): Sat Nov 28 20:00:10 UTC 2026
