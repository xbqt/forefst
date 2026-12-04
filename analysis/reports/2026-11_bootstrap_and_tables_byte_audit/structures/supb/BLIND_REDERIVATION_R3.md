# Blind re-derivation — SuperBlock R3 = offset 0xF0-0xF1 (2 bytes)

Method: only `BLIND_BYTES_FULL.txt` (bytes 0x00-0xFF of 12 SUPB copies across 4 volumes)
and the cut driver decompilations in `driver_export/supb/*` (plus their named full
decompilations, read to follow callees) were used. No disk image was opened, no
program was run, no `forclaude/`, `forefstdev/`, `forefst/`, registry, errata or other
blind-rederivation files were read.

## (a) Which function(s)/build(s) touch these bytes, and how the offset is reached

The byte range 0xF0-0xFF is **not** a hard-coded constant inside the superblock
struct from the point of view of the code that reads/writes it — it is reached through
two levels of indirection that are themselves read out of the page:

1. `CmsVolume::ReadSuperBlock` (17134, `win10_e38fe4ac/refs_win10.decomp.c:53139`,
   address `1c002f30c`) and `CmsVolume::ValidateSuperBlock` (17134,
   `win10_e38fe4ac/refs_win10.decomp.c:121683`, address `1c00679e0`) both call
   `CmsVolume::ComputeOrVerifySelfChecksumBlock` with:
   ```
   ComputeOrVerifySelfChecksumBlock(this, ctx, buf, page_size, &lcn_tuple,
       *(ulong *)(buf + 0x78),      // blob OFFSET field, read from the page itself
       *(ulong *)(buf + 0x7c),      // blob SIZE  field, read from the page itself
       verify_flag)
   ```
   (`ReadSuperBlock` lines 235-238 of its file; `ValidateSuperBlock` lines 23-26 of
   its file — both builds' versions of each function use the same `+0x78`/`+0x7c`
   pair; the templated successor
   `ComputeOrVerifySelfChecksumBlock<struct_SmsSuperBlock>` (29574,
   `insider_67a922ae/winsider-refs.decomp.c:271635`, address `140118b94`) takes the
   same two values packed into one 64-bit argument, `param_5 & 0xffffffff` =
   offset, `param_5._4_4_` = size).

   In every one of the 12 sampled copies, page bytes 0x78-0x7B = `d0 00 00 00` =
   **0xD0** — so the self-checksum blob's base (`_Dst`) is `page_base + 0xD0` on
   every copy of every one of the 4 volumes.

2. Inside `ComputeOrVerifySelfChecksumBlock` (17134,
   `win10_e38fe4ac/refs_win10.decomp.c:53735`, address `1c002fa24`, line 60:
   `p_Var1 = _Dst + 0x20;`; templated 29574 version, line 49/55:
   `_Dst + 0x20`), the blob's small header/control field sits at **blob+0x20**.
   `0xD0 + 0x20 = 0xF0` — this is exactly R3's start.

   The function reads this field as one 8-byte quantity
   (`local_d8 = *(ulonglong *)p_Var1;`, 17134 line 81) spanning page bytes
   0xF0-0xF7, but only ever tests byte `blob+0x23` (page **0xF3**) and the dword
   `blob+0x24` (page **0xF4-0xF7**, a size, bounded `< 0x81` in the 17134 generic
   version / `<= 0x20` in the 29574 templated version). It never reads or tests
   bytes `blob+0x20`/`blob+0x21` (page **0xF0-0xF1**, = R3) individually; they are
   only ever carried through opaquely (saved into a local before the blob is
   zeroed for the checksum pass, then written back unchanged as part of the same
   8-byte/4-byte write).

   On the **compute** path (`verify==0`), the header field at blob+0x20 is
   (re)initialized by a checksum-blob initializer before `GenerateChecksum`/
   `InitChecksumBlob`/`InitSingleChecksumBlob` runs:

   - 17134: `CmsCrc32<&Crc32C_Intrinsic,...,1>::InitChecksumBlob`
     (`win10_e38fe4ac/refs_win10.decomp.c:118179`, address `1c0066050`):
     ```
     *(undefined4 *)param_3 = 0x8010000;
     ```
     This single instruction writes the 4 bytes `00 00 01 08` to blob+0x20..+0x23
     (page 0xF0-0xF3) as one hard-coded literal. The low 16 bits of that literal —
     **0x0000** — are exactly page bytes 0xF0-0xF1 (R3).

   - 29574/29659/29683 (Insider): `CmsChecksum::InitSingleChecksumBlob`
     (`insider_67a922ae/winsider-refs.decomp.c:275888`, address `14011d6cc`):
     ```
     *(undefined2 *)param_1 = 0;              // blob+0x20 (page 0xF0-0xF1) = 0   <- R3
     *(CmsChecksum *)(param_1 + 2) = this[8];  // blob+0x22 (page 0xF2) = algorithm id
     param_1[3] = (SmsChecksumBlob)0x8;        // blob+0x23 (page 0xF3) = 0x08
     uVar1 = GetDigestSize(this);
     *(ulong *)(param_1 + 4) = uVar1;          // blob+0x24 (page 0xF4-0xF7) = digest size
     ```
     Here the 2-byte zero-write at R3 is explicit and separate from its neighbours,
     rather than folded into one literal — the clearest statement in the code of
     what this sub-field is: always-zero, independent of algorithm id and digest
     size, which are written right next to it.

   No function among `ReadSuperBlock`, `ValidateSuperBlock`, `ChooseSuperBlock`,
   `MoveSuperBlock`, `ScrubSuperblock`, `FormatSuperPageHeader`,
   `ReadAndRepairSelfChecksumBlock`, `ComputeOrVerifySelfChecksumBlock[<T>]` reads
   or branches on bytes 0xF0-0xF1 by themselves in any build read (17134, 26100.x,
   29574/29659/29683). `FormatSuperPageHeader` (29574,
   `insider_67a922ae/.../FormatSuperPageHeader`, memsets/writes only the first
   0x50 bytes of the page) never touches this region at all — the blob header is
   set up only inside the checksum-compute call chain described above.

## (b) What the code does with the value

On the compute/format side, bytes 0xF0-0xF1 are simply written as the constant
`0x0000`, as part of initializing a small fixed 8-byte header embedded at the start
of the self-checksum blob (blob+0x20, i.e. page offset 0xD0+0x20). The adjoining
bytes in that same header carry fields that *do* vary and *are* read back:
blob+0x22 (page 0xF2) is a checksum-algorithm id, blob+0x23 (page 0xF3) is a
constant `0x08`, and blob+0x24..+0x27 (page 0xF4-0xF7) is the checksum/digest
length in bytes, which is used to bound how many trailing bytes (blob+0x28
onward, page 0xF8+) hold the actual checksum/digest value. Bytes 0xF0-0xF1 are
never combined with any other on-disk field, never derived from a computed
checksum, and never compared against an expected value by `ValidateSuperBlock` or
`ComputeOrVerifySelfChecksumBlock`; they are carried through unread (saved/zeroed/
restored as part of the enclosing 4- or 8-byte write) whenever the blob is
recomputed, and are written as literal 0 whenever the blob header is
(re)initialized.

## (c) What the bytes hold on the four volumes, and whether that fits (b)

All 12 copies (3 copies x 4 volumes):

| Volume | cluster size | copy | 0xF0-0xF1 | 0xF2 | 0xF3 | 0xF4-0xF7 (size) |
|---|---|---|---|---|---|---|
| win11refs2tsnapshots | 4096 | 0x1e, 0x1fffbffe, 0x1fffbffd | `00 00` | `01` | `08` | `04 00 00 00` |
| win11refs2tspecials | 4096 | 0x1e, 0x1fffbffe, 0x1fffbffd | `00 00` | `01` | `08` | `04 00 00 00` |
| win11refstestmftecmd | 4096 | 0x1e, 0xfbffe, 0xfbffd | `00 00` | `01` | `08` | `04 00 00 00` |
| wininsiderrefs8gtest2 | 65536 | 0x1e, 0x1fbfe, 0x1fbfd | `00 00` | `04` | `08` | `20 00 00 00` |

In every one of the 12 instances, R3 = `00 00`, with no exception. This fits (b)
exactly:

- The 4096-byte-cluster volumes carry algorithm id `01` and digest size `04`
  (matching `CmsCrc32<Crc32C_Intrinsic,...,1>::InitChecksumBlob`'s hard-coded
  `0x8010000` literal: bytes `00 00 01 08`), and page bytes 0xF8-0xFB differ
  between the 3 copies of the same volume (e.g. win11refs2tsnapshots:
  `f0 e1 fa 1c` / `91 26 bf 23` / `9e a4 89 85`) while 0xFC-0xFF is `00 00 00 00`
  — consistent with a 4-byte CRC value occupying blob+0x28..+0x2B (page
  0xF8-0xFB) and nothing beyond it.
- `wininsiderrefs8gtest2` carries algorithm id `04` and digest size `0x20` (32),
  and page bytes 0xF8-0xFF (all 8 visible bytes of what must be a 32-byte digest
  at blob+0x28, extending past the 0x100-byte sample window) differ between all
  3 copies and are never all-zero — consistent with the start of a real 32-byte
  digest rather than padding.
- The companion field at page offset 0x78 is `d0 00 00 00` (0xD0, the blob
  base) on every one of the 12 copies, and 0x7C is `30 00 00 00` (0x30 = 48) for
  the three CRC32C/4096-cluster volumes and `48 00 00 00` (0x48 = 72) for the
  SHA/65536-cluster volume — exactly `0x28` (the fixed 32-byte LCN-tuple region
  plus the 8-byte header) plus the digest size rounded up to 8 (4→8, 32→32),
  which is the total blob size `ComputeOrVerifySelfChecksumBlock` bounds-checks
  against.

So the two varying neighbour fields (0xF2 algorithm id, 0xF4-0xF7 digest size)
move together exactly as the initializer code predicts for the two checksum
algorithms present in the sample (CRC32C on the 4K volumes, a 32-byte digest on
the 64K volume), while R3 itself stays at the hard-coded `00 00` in all 12
instances — exactly what both initializers write unconditionally, independent of
algorithm, cluster size or volume.

## (d) Conclusion

R3 (superblock offset 0xF0-0xF1) is the constant-zero low 16 bits of the
self-checksum blob's small header word at blob offset +0x20 (blob base = the
value stored at page offset 0x78, which is 0xD0 on every sampled copy), written
as a hard-coded `0x0000` by every checksum-blob initializer reached from
`ComputeOrVerifySelfChecksumBlock`'s compute path (`CmsCrc32<...>::InitChecksumBlob`
on 17134, `CmsChecksum::InitSingleChecksumBlob` on the Insider builds) immediately
before the checksum-algorithm-id byte (0xF2) and the fixed byte 0x08 (0xF3), and
never read or tested on its own by any reader function in the set — on the
evidence available (code + the 12 sampled bytes, all `00 00`), it is reserved/
unused padding inside the checksum-blob header, not an independently meaningful
field.
