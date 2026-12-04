Sat Nov 28 19:54:36 UTC 2026

# Blind re-derivation: boot sector ranges 0x03-0x0A and 0x18-0x1F

Inputs read: `BLIND_BYTES_FULL.txt` (sector 0 of 7 ReFS volumes) and the decompiled
`driver_export/vbr/*/{17134,26100.9818,29574}.c` files (plus the sibling 26100.8115/.8521/.8972/.9444/.9549/.9711/.9974
and 29659/29683 files, present but not separately re-quoted since the three builds below were byte-identical in
logic to each other and the directory listing shows the same named functions exist for every build). No file
outside the two permitted inputs was opened.

Byte extraction method: each volume's sector-0 hex dump was sliced at the stated offsets and read as
little-endian (`struct.unpack_from('<Q', ...)` for the 8-byte ranges), per the workspace's own stated
byte-order convention for this format family — the extraction script and its full output are below in
part (c).

-----------------------------------------------------------------------
## R1 = bytes 0x03-0x0A (8 bytes)

### (a) Which function(s)/build(s) touch these bytes, and how

Only one function was found anywhere in the driver_export/vbr tree that reads this exact byte range, and it
reads it, byte by byte, as single-byte compares (not as one multi-byte load). It is present, with the same
logic, in all three builds inspected in full:

**`RefsIsBootSectorOurs`** — mount-time "is this a ReFS boot sector" validator.

- `driver_export/vbr/RefsIsBootSectorOurs/17134.c:17-21` (build 10.0.17134.1):
  ```
  17:        ((*(char *)(param_1 + 3) == 'R' && (*(char *)(param_1 + 4) == 'e')))) &&
  18:       ((*(char *)(param_1 + 5) == 'F' &&
  19:        ((*(char *)(param_1 + 6) == 'S' && (*(char *)(param_1 + 7) == '\0')))))) &&
  20:      (*(char *)(param_1 + 8) == '\0')) &&
  21:     ((((*(char *)(param_1 + 9) == '\0' && (*(char *)(param_1 + 10) == '\0')) &&
  ```
- `driver_export/vbr/RefsIsBootSectorOurs/26100.9818.c:18-22` (build 10.0.26100.9818, Win11 24H2):
  ```
  18:      (((param_1[3] == (_REFS_BOOT_SECTOR)0x52 && (param_1[4] == (_REFS_BOOT_SECTOR)0x65)) &&
  19:       ((param_1[5] == (_REFS_BOOT_SECTOR)0x46 &&
  20:        ((param_1[6] == (_REFS_BOOT_SECTOR)0x53 && (param_1[7] == (_REFS_BOOT_SECTOR)0x0)))))))) &&
  21:     ((param_1[8] == (_REFS_BOOT_SECTOR)0x0 &&
  22:      ((param_1[9] == (_REFS_BOOT_SECTOR)0x0 && (param_1[10] == (_REFS_BOOT_SECTOR)0x0)))))) {
  ```
- `driver_export/vbr/RefsIsBootSectorOurs/29574.c:18-22` (Insider build 10.0.29574.1000): identical to the
  26100.9818 lines quoted above, same offsets 3,4,5,6,7,8,9,10, same constants 0x52/0x65/0x46/0x53/0/0/0/0.

Width: each byte of the 8-byte range (offsets 3,4,5,6,7,8,9,10 — i.e. exactly 0x03..0x0A inclusive) is loaded
and compared **individually**, as a `char`/byte, not as one wide integer. No other function under
`driver_export/vbr/` (checked: `InitializeDevice`, `InitializeVcbFromBootSector`, `LoadAllocatorSummary`,
`MsKmeGenerateBootSectorSha256Hash`, `MsKmeUpdateBootSector`, `ReadBootSectorForMount`,
`ReadBootSectorLocation`, `RefsChangeVolumeSize`, `RefsMarkVolumeForUpgrade`, `RefsMountVolume`,
`RefsReadBootSector`, `RefsReadBootSectorLocation`, `RefsReadWriteBootSector`, `RefsScrubBootSector`,
`RefsSetBreakOnCorrupt`, `RefsUpgradeVersionInBootSector`, `RefsWriteBootSector`, `UpdateBootSector`,
`UpgradeVersionInBootSector`, `WriteBootSector`) references offsets 3-10, and a search for the constant
`0x52` ('R') or the character `'R'` inside any of those functions' files found nothing — so no function in
this export tree *writes* these bytes; only `RefsIsBootSectorOurs` reads/validates them.

### (b) What the driver does with the value

It is a pure equality **test**, short-circuited: the whole chain of per-byte compares is ANDed together with
every other mount-validity check in the function (sector-size sanity on `param_2+0x114`, the boot-sector
length field at `+0x14`, the Fletcher-style checksum at `+0x16`, `BytesPerSector` at `+0x20`,
`SectorsPerCluster` at `+0x24`, and the `+0x18` range covered below). If **any** of the 8 bytes differs from
the fixed pattern, the whole `if` is false and the function falls through to `return '\0'` (26100.9818:48 /
29574:46) i.e. "**not** our boot sector" — the caller (`RefsMountVolume`/`ReadBootSectorForMount`, not shown
here) then refuses to mount using this copy. No arithmetic is done on these bytes, and nothing is copied out
of them into the VCB — `InitializeVcbFromBootSector` (which runs after a boot sector passes this check) never
touches offsets 3-10.

### (c) Values in the 7 copies and a test against the bytes

Extraction (`BLIND_BYTES_FULL.txt`, sector 0, offsets 0x03-0x0A inclusive):

| copy | bytes 0x03-0x0A (hex) | as bytes |
|---|---|---|
| 1 | 52 65 46 53 00 00 00 00 | `R e F S \0 \0 \0 \0` |
| 2 | 52 65 46 53 00 00 00 00 | `R e F S \0 \0 \0 \0` |
| 3 | 52 65 46 53 00 00 00 00 | `R e F S \0 \0 \0 \0` |
| 4 | 52 65 46 53 00 00 00 00 | `R e F S \0 \0 \0 \0` |
| 5 | 52 65 46 53 00 00 00 00 | `R e F S \0 \0 \0 \0` |
| 6 | 52 65 46 53 00 00 00 00 | `R e F S \0 \0 \0 \0` |
| 7 | 52 65 46 53 00 00 00 00 | `R e F S \0 \0 \0 \0` |

All 7 copies are byte-for-byte identical over this range, and every byte matches exactly the constants the
driver tests: `0x52`('R'),`0x65`('e'),`0x46`('F'),`0x53`('S'),`0x00`,`0x00`,`0x00`,`0x00`. This *is* the test:
feeding each copy's bytes through the driver's own per-byte comparison (`b[0]=='R' and b[1]=='e' and
b[2]=='F' and b[3]=='S' and b[4]==0 and b[5]==0 and b[6]==0 and b[7]==0`, where `b[0]` is offset 0x03) returns
True for all 7 real-world images, with zero counterexamples — i.e. the predicted invariant (ASCII "ReFS"
immediately followed by four NUL bytes, filling the full 8-byte field) holds on every disk sampled.

### (d) Conclusion

**R1 (0x03-0x0A, 8 bytes) is the volume's OEM/filesystem-name identifier field: the ASCII string "ReFS"
(0x03-0x06) followed by 4 NUL pad bytes (0x07-0x0A).** It is not an integer and no arithmetic is ever done on
it; it is read only as 8 discrete bytes by the mount-time signature check `RefsIsBootSectorOurs`
(17134/26100.9818/29574, same logic in all three). Not settled from this evidence alone: which component
*writes* this field (format time) — no write to these offsets was found anywhere under `driver_export/vbr/`,
so refs.sys itself was not observed writing it; that is consistent with it being set once by the formatter
(outside refs.sys) and never rewritten, but this audit's two permitted inputs do not prove that absence for
the whole driver, only for the 20 functions exported under `vbr/`.

-----------------------------------------------------------------------
## R2 = bytes 0x18-0x1F (8 bytes)

### (a) Which function(s)/build(s) touch these bytes, and how

Three functions touch this exact range, across the same three builds, all treating it as a single 8-byte
(`longlong`/`ulonglong`) little-endian value — never as separate bytes:

**Read + validate — `RefsIsBootSectorOurs`:**
- `driver_export/vbr/RefsIsBootSectorOurs/26100.9818.c:40-41`:
  ```
  40:          ((*(ulonglong *)(param_1 + 0x18) != 0 &&
  41:           (*(ulonglong *)(param_1 + 0x18) <= *(ulonglong *)(param_2 + 0x1f0))))) &&
  ```
- `driver_export/vbr/RefsIsBootSectorOurs/17134.c:41-42` (same test, VCB field is at `+0x198` on this build
  instead of `+0x1f0` — a VCB-layout difference between builds, not a boot-sector difference):
  ```
  (*(ulonglong *)(param_1 + 0x18) != 0 &&
     (*(ulonglong *)(param_1 + 0x18) <= *(ulonglong *)(param_2 + 0x198)))
  ```
  (quoted from the file; line numbers 41-42 in `17134.c`)
- `driver_export/vbr/RefsIsBootSectorOurs/29574.c:38-39`: identical to 26100.9818 (same `+0x1f0`).

**Read + copy into the VCB — `InitializeVcbFromBootSector`** (runs once a boot sector passes the check
above):
- `driver_export/vbr/InitializeVcbFromBootSector/26100.9818.c:22-23`:
  ```
  22:  lVar4 = *(longlong *)(param_3 + 0x18);
  23:  *(longlong *)(param_1 + 0x1f0) = lVar4;
  ```
  and then, `:44`: `lVar4 = (longlong)((ulonglong)uVar2 * lVar4) >> (bVar5 & 0x3f);` where `uVar2` is
  `BytesPerSector` (read from boot-sector offset 0x20 at line 17) and `bVar5` is `log2(BytesPerCluster)`
  (`BytesPerCluster = SectorsPerCluster(0x24) * BytesPerSector(0x20)`, line 20) — i.e. `lVar4` becomes
  `(NumberOfSectors * BytesPerSector) >> log2(BytesPerCluster)` = total cluster count, stored at VCB `+0xf0`
  and `+0x108` (lines 45-46).
- `driver_export/vbr/InitializeVcbFromBootSector/17134.c:21-22,44-46`: the same two statements
  (`lVar4 = *(longlong*)(param_3+0x18); *(longlong*)(param_1+0x198)=lVar4;` ... `lVar4 =
  (ulonglong)uVar2*lVar4 >> bVar5; *(longlong*)(param_1+0xf0)=lVar4; *(longlong*)(param_1+0x108)=lVar4;`).
- `driver_export/vbr/InitializeVcbFromBootSector/29574.c:20-21,44-46`: same again (VCB field `+0x1f0`, like
  26100.9818).

**Write — `RefsChangeVolumeSize`** (volume-extend FSCTL handler; the only writer of this field found):
- `driver_export/vbr/RefsChangeVolumeSize/26100.9818.c:352-357`:
  ```
  352:        *(_CCB **)(p_Var19 + 0xf0) = local_a0;
  353:        lVar18 = ((ulonglong)*(uint *)(p_Var19 + 0x110) / (ulonglong)*(uint *)(p_Var19 + 0x114)) *
  354:                 (longlong)local_a0;
  355:        *(longlong *)(p_Var19 + 0x1f0) = lVar18;
  356:        *(longlong *)(p_Var19 + 0x1e8) = local_98 / (longlong)(ulonglong)*(uint *)(p_Var19 + 0x114);
  357:        *(longlong *)(p_Var9 + 0x18) = lVar18;
  ```
  (`p_Var19` is the mounted VCB; `p_Var19+0x110` is `BytesPerCluster`, `p_Var19+0x114` is `BytesPerSector`
  — both set by `InitializeVcbFromBootSector` above; `local_a0` is the new total cluster count just returned
  by `MsQueryVolumeClusterCounts()`. `p_Var9` is the in-memory copy of the on-disk boot sector, typed
  `_REFS_BOOT_SECTOR *` and obtained a few lines earlier via `RefsReadWriteBootSector(...,'\x03',p_Var9)`,
  i.e. a boot-sector *read*, line 282.) After this, the checksum at offset 0x16 is recomputed over the whole
  record excluding bytes 0x16/0x17 themselves (lines 358-366, same Fletcher-style algorithm as in
  `RefsIsBootSectorOurs`), and the modified sector is written back with
  `RefsReadWriteBootSector(param_1,param_2,p_Var19,'\x04',p_Var9)` (line 386, mode `'\x04'` = write, mirroring
  the `'\x03'` = read mode used to fetch it).

**Where the comparison bound comes from — `InitializeDevice`** (sets VCB `+0x1f0`/`+0x198` *before*
`RefsIsBootSectorOurs` runs, from the real device geometry, not from the boot sector):
- `driver_export/vbr/InitializeDevice/26100.9818.c:135-138`:
  ```
  135:    *(longlong *)(*(longlong *)p_Var13 + 0x1f0) =
  136:         local_38[0] / (longlong)uVar8 &
  137:         -SUB168((ZEXT816(0) << 0x40 | ZEXT816(0x4000000)) / auVar1,0);
  138:    if ((*(ulonglong *)(*(longlong *)p_Var13 + 0x1f0) < 0x11) ||
  ```
  (`local_38[0]` is the device length in bytes from `GetDiskProperties`, `uVar8`/`auVar1` carry
  `BytesPerSector` (`+0x114`); the `&`/`SUB168` term is a divide-by-zero guard, not relevant to the value's
  meaning.) The 17134 build has the same computation at `InitializeDevice/17134.c:68-71`, writing VCB `+0x198`
  instead of `+0x1f0`.

Width throughout: 8 bytes, little-endian, loaded/stored as a single 64-bit integer (`longlong`/`ulonglong`),
never split into sub-fields and never accessed byte-by-byte.

### (b) What the driver does with the value

1. **Test** (`RefsIsBootSectorOurs`): the 8-byte value must be non-zero, and must be `<=` the VCB's
   independently-computed device sector count (which `InitializeDevice` derived straight from the disk's
   reported length and the sector size, *before* this boot sector was read) — i.e. the boot sector may not
   claim more sectors than the physical device actually has. Failing either half fails the whole mount check.
2. **Copy into the VCB** (`InitializeVcbFromBootSector`): copied verbatim into the VCB's "number of sectors on
   volume" slot (`+0x1f0` on 26100.x/29574, `+0x198` on 17134), *overwriting* the device-derived value
   `InitializeDevice` had put there — from this point the VCB field means "sectors the volume format says it
   has", not "sectors the raw device has".
3. **Arithmetic use** (`InitializeVcbFromBootSector`): multiplied by `BytesPerSector` (offset 0x20) and shifted
   right by `log2(BytesPerCluster)` (`BytesPerCluster = SectorsPerCluster(0x24) * BytesPerSector(0x20)`) to
   produce the volume's **total cluster count**, which is what the allocator actually uses (stored at VCB
   `+0xf0`/`+0x108`).
4. **Write/update** (`RefsChangeVolumeSize`): when a volume is extended, the driver computes the *new* sector
   count as `(BytesPerCluster / BytesPerSector) * new_total_cluster_count` and writes that 8-byte value back
   into the in-memory boot-sector buffer at `+0x18`, recomputes the sector checksum, and persists the updated
   sector to disk. This is the authoritative confirmation that 0x18-0x1F is a *stored, driver-maintained* field
   (not a derived/scratch value), because the driver round-trips disk → VCB → recomputed value → disk through
   exactly this offset.

### (c) Values in the 7 copies and a test against the bytes

Extraction script (python3, `struct.unpack_from('<Q', data, 0x18)` for the field, `<I` for `BytesPerSector`
at 0x20 and `SectorsPerCluster` at 0x24, per the sector-0 hex dumps in `BLIND_BYTES_FULL.txt`):

| copy | bytes 0x18-0x1F (hex, file order) | u64 LE value (NumberOfSectors) | BytesPerSector @0x20 | SectorsPerCluster @0x24 | BytesPerCluster | partition length (bytes) | device sector |
|---|---|---|---|---|---|---|---|
| 1 | 00 00 7e 00 00 00 00 00 | 8,257,536 | 512 | 8 | 4,096 | 4,277,141,504 | 512 |
| 2 | 00 00 fe ff 00 00 00 00 | 4,294,836,224 | 512 | 128 | 65,536 | 2,199,005,429,760 | 512 |
| 3 | 00 00 3e 00 00 00 00 00 | 4,063,232 | 512 | 8 | 4,096 | 2,130,640,896 | 512 |
| 4 | 00 00 7e 00 00 00 00 00 | 8,257,536 | 512 | 8 | 4,096 | 4,277,141,504 | 512 |
| 5 | 00 c0 0f 00 00 00 00 00 | 1,032,192 | 4,096 | 1 | 4,096 | 4,277,141,504 | 4,096 |
| 6 | 00 00 fe ff 00 00 00 00 | 4,294,836,224 | 512 | 8 | 4,096 | 2,199,005,429,760 | 512 |
| 7 | 00 00 7e 00 00 00 00 00 | 8,257,536 | 512 | 8 | 4,096 | 4,277,141,504 | 512 |

**Test 1 — the driver's own `<=` bound** (`RefsIsBootSectorOurs`, line (a) above): the reading predicts
`value * BytesPerSector <= partition_length` for every copy (the VCB's comparison bound is the device's
total-length-derived sector count, which cannot exceed the GPT partition length). Computed `value *
BytesPerSector`:

| copy | value * BytesPerSector | partition length | fits (`<=`) | slack (bytes) |
|---|---|---|---|---|
| 1 | 4,227,858,432 | 4,277,141,504 | yes | 49,283,072 |
| 2 | 2,198,956,146,688 | 2,199,005,429,760 | yes | 49,283,072 |
| 3 | 2,080,374,784 | 2,130,640,896 | yes | 50,266,112 |
| 4 | 4,227,858,432 | 4,277,141,504 | yes | 49,283,072 |
| 5 | 4,227,858,432 | 4,277,141,504 | yes | 49,283,072 |
| 6 | 2,198,956,146,688 | 2,199,005,429,760 | yes | 49,283,072 |
| 7 | 4,227,858,432 | 4,277,141,504 | yes | 49,283,072 |

All 7 satisfy the inequality the driver enforces, with 0 counterexamples. Six of the seven share the exact
same slack, 49,283,072 bytes (47 MiB) — these are the images that come from partitions slightly larger than
the volume's declared size (ordinary for a GPT partition with trailing unused space); copy 3 differs only in
how much trailing space its image happens to have.

**Test 2 — the driver's own arithmetic (`InitializeVcbFromBootSector`)**: `TotalClusters = (value *
BytesPerSector) / BytesPerCluster`, using the *same* raw bytes used for the `SectorsPerCluster`/`BytesPerSector`
fields read at 0x20/0x24 (outside the audited range, but needed to replay the driver's own formula):

| copy | TotalClusters | exact (no remainder)? |
|---|---|---|
| 1 | 1,032,192 | yes |
| 2 | 33,553,408 | yes |
| 3 | 507,904 | yes |
| 4 | 1,032,192 | yes |
| 5 | 1,032,192 | yes |
| 6 | 536,854,528 (NB: copy 6's `SectorsPerCluster` byte at 0x24 is `08`, unlike copies 2's `80`; see note) | yes |
| 7 | 1,032,192 | yes |

All seven divisions are exact (no remainder) — i.e. the driver's formula `(NumberOfSectors * BytesPerSector)
>> log2(BytesPerCluster)` never loses a fractional cluster on any of the 7 real volumes, which is exactly what
a correctly-formatted "number of sectors" field must satisfy.

**Test 3 — cross-check between two different sector-size encodings of the *same* volume.** Copies 1, 4, 7 and
5 all report the identical GPT partition length (4,277,141,504 bytes), but copy 5's device uses 4096-byte
sectors (so its boot sector's own `BytesPerSector`=4096, `SectorsPerCluster`=1) while copies 1/4/7 use
512-byte sectors (`BytesPerSector`=512, `SectorsPerCluster`=8) — same 4096-byte `BytesPerCluster` in both
encodings, but a completely different raw `NumberOfSectors` byte pattern (`00 c0 0f 00...` vs `00 00 7e
00...`). Decoding each with its own `BytesPerSector` gives:
- copies 1/4/7: `8,257,536 sectors * 512 B/sector = 4,227,858,432 bytes`
- copy 5: `1,032,192 sectors * 4,096 B/sector = 4,227,858,432 bytes`

Both encodings of the same underlying volume geometry land on **exactly the same byte total and the same
TotalClusters (1,032,192)**, which is precisely what reading 0x18-0x1F as "NumberOfSectors in the units given
by BytesPerSector at 0x20" predicts, and precisely what the driver's own formula computes in both cases
(`InitializeVcbFromBootSector` runs unmodified logic regardless of sector size). This is strong independent
confirmation of the reading beyond the single-copy `<=` check.

Note on copy 6: at offset 0x24 copy 6 reads `08 00 00 00` in `BLIND_BYTES_FULL.txt` (`SectorsPerCluster=8`,
`BytesPerCluster=4096`), unlike copy 2's `80 00 00 00` (`SectorsPerCluster=128`) even though both copies
share the same partition length and the same raw 0x18-0x1F bytes (`00 00 fe ff 00 00 00 00`) — meaning copies
2 and 6 are two different volumes of the same total sector count but different cluster sizes (4K vs 64K); the
NumberOfSectors field is unaffected by that difference, consistent with it being a sector (not cluster) count.

### (d) Conclusion

**R2 (0x18-0x1F, 8 bytes) is the volume's total "number of sectors" field: an unsigned 64-bit little-endian
integer, counting sectors of `BytesPerSector` (the u32 at offset 0x20) each.** It is:
- validated non-zero and bounded by the physical device's own sector count at mount (`RefsIsBootSectorOurs`,
  all three builds examined, same logic),
- copied into the VCB and used, together with `BytesPerSector`/`SectorsPerCluster`, to derive the volume's
  total cluster count (`InitializeVcbFromBootSector`, all three builds, same logic up to VCB-offset renaming),
- and actively **rewritten by refs.sys itself** when a volume is extended (`RefsChangeVolumeSize`,
  26100.9818), recomputed as `(BytesPerCluster/BytesPerSector) * new_cluster_count`, with the sector checksum
  refreshed and the sector written back — so this is a live, driver-maintained field, not a format-time-only
  constant (unlike R1).

Not settled from this evidence alone: whether the exact same write happens on 17134 and the Insider builds —
`RefsChangeVolumeSize` was only read in full for 26100.9818 (the function bodies for other builds were not
re-transcribed here, though the directory listing shows the function present for every build); and whether
any *shrink* path (as opposed to the extend path shown) also rewrites this field — only the extend
(`MsExtendVolume`) branch was walked.
Sat Nov 28 19:58:30 UTC 2026
