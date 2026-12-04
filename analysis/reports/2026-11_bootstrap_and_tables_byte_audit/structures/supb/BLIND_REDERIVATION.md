# Blind re-derivation of superblock offsets 0xC0-0xC7, 0xC8-0xCF, 0xF0-0xF1

Method: read only the 8 cut-down decompiled functions under
`analysis/reports/v1.14.2/driver_export/supb/` (12 builds) and the byte dump in
`BLIND_BYTES.txt`. No disk image opened, no program run, no reference docs read.

All offsets below are byte offsets from the start of one superblock copy (`param_3` /
`param_2`(def) / the page pointer in the quoted code, depending on function). "N" = the
volume's total cluster count (`*(longlong*)(CmsVolume+0x38)`, read in `ValidateSuperBlock`).

---

## R1 = 0xC0-0xC7 and R2 = 0xC8-0xCF (treated together — one mechanism produces both)

### (a) Which code reaches them, and how

`CmsVolume::ValidateSuperBlock` reads a **u32 at a fixed offset +0x70** of the superblock,
then uses that u32 *as a further byte offset* into the same structure to reach two adjacent
8-byte values:

```
uVar1 = *(uint *)((longlong)param_3 + 0x70);                       // ValidateSuperBlock, 26100.9818.c:30
if ((0xbf < uVar1) && ((ulonglong)uVar1 + 0x10 <= (ulonglong)uVar6)) {
  ...
  lVar2 = *(longlong *)((longlong)param_3 + uVar5 * 8 + (ulonglong)uVar1);   // :35 (uVar5 = 0, then 1)
  if ((lVar2 < 0x1f) || (*(longlong *)(param_2 + 0x38) + -3 < lVar2)) break; // :36
  uVar5 = (ulonglong)((uint)uVar5 + 1);                                     // :37
  ...
  if (1 < (uint)uVar5) return '\x01';                                       // :32-33
```
(same shape, same offsets, in every build read: `ValidateSuperBlock/17134.c:31-39`,
`ValidateSuperBlock/26100.8115.c:30-38`, `.../26100.8521.c:29-37`, `.../26100.8972.c:29-37`,
`.../26100.9444.c:29-37`, `.../26100.9549.c:29-37`, `.../26100.9711.c:29-37`,
`.../26100.9818.c:29-37`, `.../29574.c:28-37`, `.../29659.c:28-37`, `.../29683.c:28-37`.)

The test `0xbf < uVar1` means the offset field's value must be **>= 0xC0**; the loop then
reads exactly two 8-byte values at `offset` and `offset+8` (the loop body runs for
`uVar5 = 0` and `uVar5 = 1`, then returns success at `uVar5 = 2`), and the earlier check
`uVar1 + 0x10 <= uVar6` (`uVar6` = the page size in bytes) only demands that 0x10 (16) bytes
be available from `offset` onward — i.e. the code asks for precisely two 8-byte fields, no
more.

`CmsVolume::ReadSuperBlock` reads the *same* `+0x70` offset field and copies the two 8-byte
values it points to into two fixed, 0x68-byte-separated (0x58 on 17134) fields of the
in-memory `CmsVolume` object, right after choosing the winning copy:

```
puVar15 = (undefined8 *)((ulonglong)*(uint *)(local_d0[uVar16] + 0x70) + local_d0[uVar16]);
pCVar13 = this + 0x6d8;
do {
  uVar3 = *puVar15;
  puVar15 = puVar15 + 1;
  *(undefined8 *)pCVar13 = uVar3;
  pCVar13 = pCVar13 + 0x68;
  lVar10 = lVar10 + -1;
} while (lVar10 != 0);                                    // ReadSuperBlock/26100.9818.c:230-239, lVar10 initialised to 2 at line 229
```
(`ReadSuperBlock/17134.c:256-267`, destination `this+0x5b8`, stride `0x58`;
`ReadSuperBlock/26100.8115.c:230-239`, `.../26100.8521.c:230-239`, `.../26100.8972.c:230-239`,
`.../26100.9444.c:230-239`, `.../26100.9549.c:230-239`, `.../26100.9711.c:230-239`,
`.../29574.c:258-267` destination `this+0x6d8`-equivalent, `.../29659.c`, `.../29683.c` —
same shape in every build read; `ChooseSuperBlock` is the function that picked which copy's
index `uVar16` is used, by comparing a *different* field, offset +0x68, the last-write
counter `CmsVolume::MoveSuperBlock` increments by one each time it rewrites the two backup
copies — `ChooseSuperBlock/29574.c:8-17`, `MoveSuperBlock/29574.c:61`).

`CmsVolume::MoveSuperBlock` (the function that rewrites the two backup copies, e.g. when the
volume is resized) reads the *existing* primary copy (`ReadAndRepairSelfChecksumBlock` from
cluster 0x1e) into a buffer, increments only the +0x68 counter, and then writes that same
buffer — unmodified beyond the generic page header fields `FormatSuperPageHeader` sets
(offsets 0x00-0x3F; see below) — out to the two other locations:
`MoveSuperBlock/29574.c:43-61` (read + increment), `:62-70` (per-copy loop: only
`FormatSuperPageHeader` + `ComputeOrVerifySelfChecksumBlock` run before each write; neither
touches offset 0x70 or 0xC0-0xCF). The two 8-byte values at the offset the +0x70 field names
therefore survive a resize-driven rewrite of the backup copies unchanged.

**Important limitation:** the code only proves the offset field at +0x70 must be **>= 0xC0**
(`0xbf < uVar1`); it does not, by itself, prove the field's value *equals* 0xC0 on a real,
formatted volume — none of the 8 supplied functions *writes* the +0x70 field (it is read-only
in `ReadSuperBlock`/`ValidateSuperBlock`/`MoveSuperBlock`), and `BLIND_BYTES.txt` does not give
the bytes at offset 0x70 to check directly. 0xC0 is however exactly the minimum value the test
accepts, and it is the only offset at which the task's own two target ranges (0xC0-0xC7,
0xC8-0xCF) sit immediately adjacent and together fill exactly the 0x10 bytes the check
demands be present — the two facts line up, which is why (c)/(d) below treat 0xC0 as the
offset in practice, while flagging that this one step is an inference, not a direct read.

### (b) What the code does with the two values

Each of the two 8-byte values is tested as a cluster number:

* must be `>= 0x1f` (31) — i.e. strictly past the superblock's own first copy at cluster
  0x1e;
* must be `<= N - 3` — i.e. not past where the volume's last superblock copy lives (at
  cluster N-3).

**Both** values must pass, or `ValidateSuperBlock` returns failure for the whole copy (the
loop only returns `'\x01'` after both iterations pass; any failure `break`s to the final
`return '\0'`) — the two fields are not optional extras, a copy that fails on either one is
rejected as an invalid superblock.

If the copy is accepted, `ReadSuperBlock` copies both 8-byte values verbatim into two
fixed, equally-sized slots of the in-memory volume object, 0x68 bytes apart (0x58 on the
17134 build) — i.e. the driver treats them as the first field of two same-sized records it
keeps side by side in memory, not as flags or small integers. `MoveSuperBlock` carries both
values through a volume resize unchanged.

### (c) What the four volumes' bytes hold, and whether that fits (b)

From `BLIND_BYTES.txt` (le):

| Volume | N (clusters) | R1 (0xC0-0xC7) | R2 (0xC8-0xCF) | R1 in [0x1f, N-3]? | R2 in [0x1f, N-3]? |
|---|---|---|---|---|---|
| win11refs2tsnapshots | 536,854,528 | 0x0051EB04 = 5,370,628 | 0x03D702AC = 64,519,852 | yes | yes |
| win11refs2tspecials | 536,854,528 | 0x0051EB04 = 5,370,628 | 0x03D702AC = 64,519,852 | yes | yes |
| wininsiderrefs8gtest2 | 130,048 | 0x538 = 1,336 | 0x3D15 = 15,637 | yes | yes |
| win11refstestmftecmd | 1,032,192 | 0x2874 = 10,356 | 0x1E3F4 = 123,892 | yes | yes |

All three copies of each volume carry identical bytes at R1 and R2 (expected: the three
copies are meant to agree, and `ValidateSuperBlock`/`ChooseSuperBlock` are built around that
assumption).

Every one of the 8 readings (R1 and R2 on 4 volumes) satisfies `0x1f <= value <= N-3` with
room to spare (none is near either bound) — exactly the test `ValidateSuperBlock` makes.
R1 < R2 on every volume (not something the code requires, just an observed regularity in
this sample). No reading contradicts (b).

### (d) Conclusion

R1 (0xC0-0xC7) and R2 (0xC8-0xCF) are two adjacent 8-byte **cluster numbers (LCNs)**, each
required by `ValidateSuperBlock` to lie strictly between the superblock's own first copy
(cluster 0x1e) and its last copy (cluster N-3), each copied verbatim by `ReadSuperBlock`
into the first field of one of two fixed-size in-memory records, and each carried unchanged
by `MoveSuperBlock` across a volume-size change — i.e. they are fixed pointers to two other,
separately-tracked on-disk structures, not sizes/counts/flags. The one unproven link is that
the offset field at +0x70 (which names where this two-entry table starts) equals exactly
0xC0 on a formatted volume; the code only requires it to be >= 0xC0, and that exact value is
not written by any of the 8 supplied functions nor given in BLIND_BYTES.txt.

---

## R3 = 0xF0-0xF1 (2 bytes)

### (a) Which code reaches it

None of the 8 functions, in any of the 12 builds, contains a literal or traceable reference
to byte offset 0xF0 or 0xF1 of the superblock. A targeted search of every `.c` file under
`ReadSuperBlock/`, `ValidateSuperBlock/`, `ChooseSuperBlock/`, `MoveSuperBlock/`,
`ScrubSuperblock/`, `FormatSuperPageHeader/`, `ReadAndRepairSelfChecksumBlock/`, and both
`ComputeOrVerifySelfChecksumBlock<...>` folders for the hex literals `0xf0`/`0xF0` and
`0xf1`/`0xF1` (and the neighbouring `0xe*`/`0xf*` literals, to catch an offset reached by
`offset + small_constant`) returned no occurrence applied to the superblock pointer.

Tracing the fields that *are* read turns up nothing nearby either:

* The generic page header `FormatSuperPageHeader` writes (signature, a volume constant, two
  clock values, the page's own physical LCN, three zero fields) occupies bytes 0x00-0x3F,
  with the 0x50-byte `memset` at the top of the function covering only 0x00-0x4F.
* `ValidateSuperBlock`'s `memcmp(param_3+0x20, param_4, 0x20)` (`ValidateSuperBlock/26100.9818.c:28`,
  same line/offset in every build) checks the same self-LCN region (0x20-0x3F) that
  `FormatSuperPageHeader` wrote.
* Tracing the `+0x78` field (an 8-byte {offset, length} pair, read by both
  `ValidateSuperBlock` and `ReadSuperBlock` and handed to
  `ComputeOrVerifySelfChecksumBlock<...>` — e.g. `ValidateSuperBlock/29574.c:24`,
  `ValidateSuperBlock/26100.9818.c:23-25`) through that function's body shows the offset's
  low dword must equal 0x20 (its first 32 bytes are overwritten with the same 32-byte value
  `ValidateSuperBlock`'s outer `memcmp` checks at `param_3+0x20`), and the checksum-blob
  header/length/hash bytes that follow sit at 0x40-0x67ish (`ComputeOrVerifySelfChecksumBlock
  <struct_SmsCheckpointRecord>/26100.9818.c:64-91`, `...<struct_SmsSuperBlock>/29574.c:49-64`).
* The two-entry LCN table discussed under R1/R2 occupies exactly 0xC0-0xCF (0x10 bytes from
  the +0x70 offset), per the `uVar1 + 0x10 <= uVar6` test.

None of these regions reach as far as 0xF0, and the actual length of the self-checksum
region (the high dword of the +0x78 field, which could in principle place its end at 0xF0)
is read as a variable, not a literal, by every supplied function — its value is not given by
the code and is not one of the ranges in `BLIND_BYTES.txt`, so this cannot be checked either.

### (b) What the code does with the value

Not applicable — no supplied function reads, tests, copies, or writes this range.

### (c) What the four volumes' bytes hold

All three copies of all four volumes read `00 00` at 0xF0-0xF1 (12 copies total, from
`BLIND_BYTES.txt` rows 1-12). This is consistent with a reserved/unused field, with a flag
that happens to be off on every sampled volume, or with a field this set of functions simply
never touches — the uniform zero gives no way to distinguish between those from the code
available.

### (d) Conclusion

**Not determined from the code.** None of the eight functions (`ReadSuperBlock`,
`ValidateSuperBlock`, `ChooseSuperBlock`, `MoveSuperBlock`, `ScrubSuperblock`,
`FormatSuperPageHeader`, `ReadAndRepairSelfChecksumBlock`, the
`ComputeOrVerifySelfChecksumBlock<...>` self-checksum routines) across any of the 12 builds
reads, tests, or writes offset 0xF0 or 0xF1 by a traceable fixed or computed address, and the
regions those functions do name (generic header 0x00-0x3F, self-LCN check 0x20-0x3F, checksum
blob header/hash roughly 0x40-0x67, two-entry LCN table 0xC0-0xCF) do not extend to 0xF0. The
uniformly-zero bytes on the four sampled volumes are consistent with several different
explanations and do not, on their own, narrow this down further.
