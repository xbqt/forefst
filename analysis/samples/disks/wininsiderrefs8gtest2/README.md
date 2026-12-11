# Sample image — wininsiderrefs8gtest2

The **format-variant** image: created under a Windows Insider Server build (29574) with **64 KiB
clusters and SHA-256 metadata checksums** — the combination that grows container-table rows to
224 bytes and changes page-reference sizing. Also carries a directory named `testintegrity` (292 entries), but no
file on the volume carries an integrity stream (`summary`: Integrity files: 0).

## At a glance (read directly from the image)

| ReFS version | Cluster size | Metadata checksum | Files / Dirs | Highlights |
|--------------|--------------|-------------------|--------------|------------|
| 3.14 | 64 KiB (64 KiB pages) | SHA-256 | 621 / 118 | 64 KiB clusters · SHA-256 checksums · a `testintegrity` directory (no integrity-stream file) · 92 hard-linked files (247 names) |

Top-level directories: `testspecials` (heavy run), `testintegrity` (baseline replay with integrity
streams enabled on the directory).

> Note on ADS: the activity logs record `CREATE_ADS` actions. `forefst specials ads` lists the named data streams of 69
> files under their 127 names (`forefst/specials.ads.txt`), and the file listing marks the same 127 names (`HasADS`,
> `ADSNames` in `files.csv`).

## Layout

- The ReFS disk image is not in this folder: it is `images/github_samples/wininsiderrefs8gtest2.raw` in the pack
  `refs-main.tar.zst` of the Zenodo record [10.5281/zenodo.24747110](https://doi.org/10.5281/zenodo.24747110) (see
  **Reproduce** below). All tool output here was produced from the raw image.

> The images are sparse files: most of each image is empty space. Extract them with GNU tar (on macOS `gtar`) onto a
> file system with sparse files (ext4, XFS, Btrfs, ZFS, APFS; on Windows, inside WSL2), and copy them only with
> `cp --sparse=always`, `rsync --sparse` or `tar -S`. Otherwise each image takes its full size: 2 TB or 15 TB for the
> large ones.

- `provenance/`
  - `commands.md` — curated creation / populate / unmount commands, verified against the on-disk tree.
  - `fsactivity/` — the 4 `Generate-FSActivity` run reports that actually shaped this volume.
- `manifest.md` — every output file mapped to the exact command that produced it.
- `forefst/` — every forefst command's output (inventory, specials, integrity, snapshots, timeline,
  MLog, security, export, …); see `manifest.md`.
- `refsanalysis/` — the archived refsanalysis 1.14.0's views that forefst has no form of: `summary`,
  `summary++`, `files`, `files -v`, `attributes`; its structure views are `forefst/structure.<view>.txt`.

## Reproduce (from the repo root)

```bash
# refs-main.tar.zst from https://doi.org/10.5281/zenodo.24747110, extracted with GNU tar (see ../../README.md):
zstd -dc refs-main.tar.zst | tar -xSf -
IMG=refs-main/images/github_samples/wininsiderrefs8gtest2.raw
python3 forefst.py      "$IMG" summary
python3 forefst.py      "$IMG" structure boot -vv
```
