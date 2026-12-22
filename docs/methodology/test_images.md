# Test images

Every release is checked on a fixed list of disk images: the release gate reads each of them with every
command and compares the outputs with recorded ones. This page gives what those images cover: the ReFS
formats, the format options, the volume states and sizes, and what the volumes hold. The images by name, with
each one's figures, are listed on GitHub in
[analysis/test_images.md](https://github.com/xbqt/forefst/blob/main/analysis/test_images.md).
[Driver builds analysed](driver_builds.md) is this page's counterpart for the `refs.sys` builds read.

The figures are measured, not typed: `forefst summary` on each image (2026-11-27, forefst 1.14.1).

## Published images

39 images are published on Zenodo, in the record
[10.5281/zenodo.24747110](https://doi.org/10.5281/zenodo.24747110) (CC BY 4.0): three
packs that can be downloaded alone, `refs-main` (the repository's four samples and two volumes with
deletions), `refs-secondary` (ReFS 3.14) and `refs-secondary-pre314` (ReFS 3.4 to 3.10 and an upgrade). With
the captures that hold the same bytes as one of them, they are 63 of the 182 images on the list. The record's
`MANIFEST.tsv` lists them; the other images are available from the maintainer.

> The images are sparse files: most of each image is empty space. Extract them with GNU tar (on macOS `gtar`) onto a
> file system with sparse files (ext4, XFS, Btrfs, ZFS, APFS; on Windows, inside WSL2), and copy them only with
> `cp --sparse=always`, `rsync --sparse` or `tar -S`. Otherwise each image takes its full size: 2 TB or 15 TB for the
> large ones.

## ReFS formats and options

| ReFS format | Volumes | Formatted | Upgraded | Test fixtures | 4 KiB clusters | 64 KiB clusters | CRC64 | SHA-256 | Change journal active |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 3.4 | 9 | 9 | 0 | 0 | 8 | 1 | 9 | 0 | 0 |
| 3.7 | 1 | 1 | 0 | 0 | 1 | 0 | 1 | 0 | 0 |
| 3.9 | 2 | 2 | 0 | 0 | 2 | 0 | 2 | 0 | 0 |
| 3.10 | 2 | 2 | 0 | 0 | 2 | 0 | 2 | 0 | 0 |
| 3.14 | 163 | 156 | 4 | 3 | 155 | 8 | 158 | 5 | 95 |

177 ReFS volumes.

- **Upgraded:** formatted at an earlier ReFS version and upgraded to the one shown; `summary` reads them as
  upgraded from before ReFS 3.10 (ReFS 3.4–3.9).
- **Test fixtures:** volumes whose boot sector was edited by hand to declare another version (3.15, 6.66). They are
  counted under the version their volume information and checkpoint show.

## Volume sizes

| Volume size | Volumes |
|---|---:|
| 1.9 GiB | 29 |
| 3.9 GiB | 59 |
| 4.9 GiB | 2 |
| 7.9 GiB | 18 |
| 11.9 GiB | 1 |
| 15.9 GiB | 1 |
| 19.9 GiB | 51 |
| 57.8 GiB | 2 |
| 109.9 GiB | 1 |
| 2.0 TiB | 11 |
| 15.0 TiB | 2 |

## What the volumes hold

The counts of `summary`'s directory walk, over all the ReFS volumes: how many volumes hold at least one, and
how many they hold together.

| Content | Volumes holding it | Count |
|---|---:|---:|
| Directories | 177 | 88,222 |
| Files | 177 | 750,846 |
| Files inline in the record | 162 | 578,665 |
| Files in extents | 143 | 172,171 |
| Files with more than one name | 78 | 101,712 |
| Files with named streams | 119 | 4,017 |
| Files with stream snapshots | 25 | 66 |
| Encrypted files | 64 | 84 |
| Files with an integrity stream | 23 | 3,558 |
| Files with the compressed attribute (0x800) | 0 | 0 |

On 4 volumes the walk could not read every metadata page (stored as holes in the image file): their counts, and so the
totals, are lower bounds.

## The other images

Images on the list that hold no ReFS volume the tool reads.

| What the image holds | Images |
|---|---:|
| a BitLocker-encrypted volume | 2 |
| an NTFS volume, kept for comparison | 2 |
| no partition table the tool finds | 1 |
