# Decode a ReFS VBR by Hand

**Goal:** Read every field of a ReFS Volume Boot Record straight out of a raw hexdump -- no parser -- and derive
cluster size, container size, version, and checksum mode, then confirm the by-hand values against the tool.

> **refsanalysis.** The `refsanalysis.py` commands on this page run only with forefst 1.14.0: take both tools from the 1.14.0 release (tag `v1.14`); with a later forefst, refsanalysis exits 1 ([refsanalysis](../tools/refsanalysis.md)).

## Setup

Two images, both GPT-partitioned, so we can contrast a 4 KiB-cluster volume with a 64 KiB-cluster volume:

- **4 KiB:** `win11refsmini.raw`, a v3.14 4 KiB-cluster image (the baseline image of the test corpus,
  `analysis/rawdisk/disks/step1/`)
- **64 KiB:** `win11refs5g64k.raw`, a v3.14 64 KiB-cluster image (`analysis/rawdisk/disks/step2/`)

The VBR lives at sector 0 *of the ReFS partition*, not sector 0 of the disk image. Find the partition first.

## Steps

### Step 1 -- Locate the ReFS partition start

The image opens with a GPT protective MBR (partition type `0xEE`), so the real partition table is the GPT array at LBA
2. Read the second GPT entry (the "Basic data partition").

```python
import struct
with open("win11refsmini.raw", "rb") as f:            # the 4 KiB v3.14 image
    f.seek(512)                                       # LBA 1: GPT header
    hdr = f.read(512)
    part_lba = struct.unpack_from("<Q", hdr, 72)[0]   # partition entry array LBA
    f.seek(part_lba * 512)
    f.seek(128, 1)                                    # skip the MSR entry, read the 2nd entry
    e = f.read(128)
    first_lba = struct.unpack_from("<Q", e, 32)[0]
print(first_lba, first_lba * 512)
```

Output:

```text
32768 16777216
```

Annotation: the ReFS partition starts at **LBA 32768 = byte offset 0x1000000 (16 MiB)**. Every VBR offset below is
added to this base. The 64 KiB image reports the same start (`32768`), so the partition geometry is identical -- only
the format parameters differ.

### Step 2 -- Hexdump the first 96 bytes of the VBR

```python
PART = 32768 * 512
with open("win11refsmini.raw", "rb") as f:            # the 4 KiB v3.14 image
    f.seek(PART)
    vbr = f.read(512)
for off in range(0, 0x60, 16):
    print(f"{off:04x} " + " ".join(f"{b:02x}" for b in vbr[off:off+16]))
```

Output (4 KiB image):

```text
0000 00 00 00 52 65 46 53 00 00 00 00 00 00 00 00 00
0010 46 53 52 53 00 02 89 54 00 00 3e 00 00 00 00 00
0020 00 02 00 00 08 00 00 00 03 0e 02 00 66 00 00 00
0030 00 00 00 00 00 00 00 00 04 88 8b 4a a6 8b 4a 50
0040 00 00 00 04 00 00 00 00 ff c8 60 39 e7 a4 f0 49
0050 81 cb 45 63 78 6e 1a 86 00 00 00 00 00 00 00 00
```

Annotation: bytes `52 65 46 53` at +0x03 spell `ReFS`; `46 53 52 53` at +0x10 spell `FSRS`. Those two ASCII tags
identify a ReFS VBR: if either is missing, you are not looking at one.

The jump instruction at +0x00 is `00 00 00`: no x86 jump (outside the Insider builds, Windows does not boot from
ReFS).

### Step 3 -- Decode each scalar field (little-endian)

Per [vbr.md](../structures/vbr.md), unpack the fields at their fixed offsets:

```python
import struct
g = lambda fmt, off: struct.unpack_from(fmt, vbr, off)[0]
print("fs name @0x03 :", vbr[0x03:0x0B])
print("FSRS @0x10 :", vbr[0x10:0x14])
print("VBR cksum @0x16 :", hex(g("<H", 0x16)))
print("total sectors @0x18:", g("<Q", 0x18))
print("bytes/sector @0x20 :", g("<I", 0x20))
print("sectors/clus @0x24 :", g("<I", 0x24))
print("version @0x28 :", f"v{vbr[0x28]}.{vbr[0x29]}", "packed", hex((vbr[0x28]<<8)|vbr[0x29]))
print("cksum alg @0x2A :", hex(vbr[0x2A]))
print("vol flags @0x2C :", hex(g("<I", 0x2C)))
print("serial @0x38 :", hex(g("<Q", 0x38)))
print("bytes/container@0x40:", g("<Q", 0x40))
print("GUID @0x48 :", vbr[0x48:0x58].hex())
```

Output (4 KiB image):

```text
fs name @0x03 : b'ReFS\x00\x00\x00\x00'
FSRS @0x10 : b'FSRS'
VBR cksum @0x16 : 0x5489
total sectors @0x18: 4063232
bytes/sector @0x20 : 512
sectors/clus @0x24 : 8
version @0x28 : v3.14 packed 0x30e
cksum alg @0x2A : 0x2
vol flags @0x2C : 0x66
serial @0x38 : 0x504a8ba64a8b8804
bytes/container@0x40: 67108864
GUID @0x48 : ffc86039e7a4f04981cb4563786e1a86
```

Annotation: version is decoded **byte-wise** -- major = byte at 0x28 (`0x03`), minor = byte at 0x29 (`0x0E` = 14),
giving packed `0x030E` = v3.14, which matches the version table in [vbr.md](../structures/vbr.md). Do *not* read 0x28
as a single little-endian u16 (that yields the misleading `0x0E03`).

Checksum selector `0x0002` = CRC64. Volume flags `0x66` = bits `0x02|0x04|0x20|0x40`, among them:

- `0x02` — set by a writable mount;
- `0x20` — hard links supported;
- `0x40` — formatted at 3.10 or later (refs.sys reads the selector at 0x2A only with this bit).

### Step 4 -- Derive cluster size and container size

```python
bps, spc, bpc = g("<I",0x20), g("<I",0x24), g("<Q",0x40)
cluster = bps * spc
cpc = bpc // cluster
print("cluster size :", cluster, f"({cluster//1024} KiB)")
print("clusters/contnr:", cpc)
print("volume size :", g("<Q",0x18)*bps / 2**30, "GiB")
```

Output (4 KiB image):

```text
cluster size : 4096 (4 KiB)
clusters/contnr: 16384
volume size : 1.9375 GiB
```

Annotation: cluster size = `512 * 8 = 4096`; the total sector count at 0x18 counts sectors of the size at 0x20.

Container size is `0x04000000` (64 MiB), as on every volume measured but one `refsutil fixboot` rewrote, so
clusters-per-container = `67108864 / 4096 = 16384` -- the
exact CPC value the [vbr.md](../structures/vbr.md) "Derived Values" table predicts for 4 KiB clusters.

### Step 5 -- Verify the VBR self-checksum

The stored u16 at 0x16 is a ROR-1 + ADD over bytes 3 up to the boot sector's length at +0x14 (`00 02` = 0x200
here, so bytes 3..511), skipping 0x16-0x17 (`RefsIsBootSectorOurs`):

```python
cs = 0
for i in range(3, 512):
    if i in (0x16, 0x17):
        continue
    cs = ((cs >> 1) | (cs << 15)) & 0xFFFF
    cs = (cs + vbr[i]) & 0xFFFF
print(hex(cs), "==", hex(g("<H",0x16)), "->", cs == g("<H",0x16))
```

Output (4 KiB image):

```text
0x5489 == 0x5489 -> True
```

Annotation: the computed value equals the stored value, so this VBR is intact.

A mismatch makes refs.sys refuse the boot sector, and the mount fails: it reads the backup copy only when reading
sector 0 fails with an I/O error, not when sector 0 fails its checks.

### Step 6 -- Contrast with the 64 KiB image

Running Steps 2-5 against the 64 KiB v3.14 image, `win11refs5g64k.raw`, yields (selected lines):

```text
0020 00 02 00 00 80 00 00 00 03 0e 02 00 66 00 00 00
bytes/sector @0x20 : 512
sectors/clus @0x24 : 128
version @0x28 : v3.14 packed 0x30e
cksum alg @0x2A : 0x2
bytes/container@0x40: 67108864
cluster size : 65536 (64 KiB)
clusters/contnr: 1024
0x97a4 == 0x97a4 -> True
```

Annotation: apart from the fields every volume has its own value for (its size at 0x18, the serial, the GUID and the
VBR checksum), the *only* changed format byte is sectors-per-cluster at 0x24 (`80` = 128 instead of `08` = 8), which
lifts the cluster to 64 KiB and drops CPC to `67108864 / 65536 = 1024`. Container size, version, and checksum mode are
identical. This is the entire difference between a "4K" and a "64K" ReFS volume at the VBR level.

### Step 7 -- Cross-check with the tool

The quick summary of `refsanalysis`, for the 4 KiB image (excerpt):

```text
$ refsanalysis.py win11refsmini.raw
[...]
  ReFS version:       3.14
  Volume GUID:        d2f386c7-2a6c-491c-addf-8fd1c98ca1ce
  Volume label:       minirefs
  Volume size:        2080374784 bytes (1.9 GiB)
  Cluster size:       4 KiB
  Container size:     64 MiB
  Checksum:           CRC64
[...]
```

And for the 64 KiB image:

```text
$ refsanalysis.py win11refs5g64k.raw
[...]
  ReFS version:       3.14
  Volume GUID:        aa9f9d43-2a11-4e50-8127-13cf741d34a5
  Volume label:       win11refs5g64k
  Volume size:        5301600256 bytes (4.9 GiB)
  Cluster size:       64 KiB
  Container size:     64 MiB
  Checksum:           CRC64
[...]
```

Annotation: the tool's `version`, `cluster size`, `container size`, and `checksum` exactly match the values we
hand-decoded -- a 4 KiB vs a 64 KiB cluster (0x1000 vs 0x10000), a 64 MiB container (0x4000000), CRC64, v3.14.

The tool's reported **Volume GUID** (`d2f386c7-...`) is *not* the VBR GUID at 0x48
(`ffc86039-...`). The tool reads the Volume GUID from the superblock (+0x50), while 0x48 is the VBR's own extended
GUID. They are different fields.

## What this tells you

- The VBR is self-describing and self-validating: from two ASCII tags (`ReFS` at +0x03, `FSRS` at +0x10), four
  scalars, and one checksum you can fully characterise a volume's geometry without any higher-level parser.
- **Cluster size sets the rest of the geometry.** A single byte at 0x24 distinguishes 4 KiB from 64 KiB volumes and
  sets clusters-per-container (16384 vs 1024), which every later virtual-to-physical address translation
  depends on.
- The version byte order is easy to get wrong: major/minor are *two bytes* (0x28, 0x29), not one little-endian u16. Read
  them byte-wise to get `0x030E` = v3.14.
- VBR 0x2A (`0x0002` = CRC64) is the *format-time* checksum selector, not rewritten on the two upgrades measured --
  on a v3.4 volume upgraded to v3.14 this byte still reads `0x0000`.
  - refs.sys reads it only when the flags at 0x2C carry 0x40, and otherwise uses CRC64; the page references carry
    the checksum type each page uses.
  - Both images here were natively formatted, with 0x40 set, so the selector is the one in use.
- A passing VBR checksum (Step 5) does not tell you that `refsutil fixboot` left the boot sector alone: fixboot
  recomputes the checksum, so the sector it writes passes. The rewrite shows in the fields instead: on the image measured it zeroes
  the container size, the serial, the checksum selector and the GUID, and sets the flags to `0x04`.

## See also

- [VBR structure](../structures/vbr.md) -- field-by-field layout this walkthrough decodes
- [Superblock (SUPB)](../structures/supb.md) -- where the VBR points next in the bootstrap chain
- [Checkpoint (CHKP)](../structures/chkp.md) -- the root references (each with the checksum type of its table's
  page) and the flags that tell a native volume from an upgraded one
- [Page References](../structures/page_references.md) -- the 104 / 48 / 72-byte sizes and where each is used
- [Cluster and page size](../concepts/cluster_page_size.md) -- why 0x24 sets the volume's geometry
- [Checksum architecture](../concepts/checksum_architecture.md) -- CRC64 vs SHA-256 vs none
- [Bootstrap chain](../concepts/bootstrap_chain.md) -- VBR to SUPB to CHKP to Object Table
- [Version detection](../concepts/version_detection.md) -- VBR version vs mount history caveat
- Master thesis appendix **§A.1** (VBR layout)
