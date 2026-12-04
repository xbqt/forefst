# Sample image — win11refs2tsnapshots

The **stream-snapshot** image: a baseline file-system tree plus ReFS stream snapshots created with
`refsutil streamsnapshot` (point-in-time copies of a file's data stream).

## At a glance (read directly from the image)

| ReFS version | Cluster size | Metadata checksum | Files / Dirs | Highlights |
|--------------|--------------|-------------------|--------------|------------|
| 3.14 | 4 KiB (16 KiB pages) | CRC64 | 269 / 34 | 5 files carrying 10 stream snapshots |

Top-level directories: `test` (baseline replay), `testsnapshots` (the `refsutil streamsnapshot`
exercise).

## Layout

- The ReFS disk image is not in this folder: it is `images/github_samples/win11refs2tsnapshots.raw` in the pack
  `refs-main.tar.zst` of the Zenodo record [10.5281/zenodo.24747110](https://doi.org/10.5281/zenodo.24747110) (see
  **Reproduce** below). All tool output here was produced from the raw image.

> The images are sparse files: most of each image is empty space. Extract them with GNU tar (on macOS `gtar`) onto a
> file system with sparse files (ext4, XFS, Btrfs, ZFS, APFS; on Windows, inside WSL2), and copy them only with
> `cp --sparse=always`, `rsync --sparse` or `tar -S`. Otherwise each image takes its full size: 2 TB or 15 TB for the
> large ones.

- `provenance/`
  - `commands.md` — curated creation / populate / **stream-snapshot** / unmount commands, verified
    against the on-disk tree.
  - `fsactivity/` — the 1 `Generate-FSActivity` baseline-replay report that shaped the `test` tree.
- `manifest.md` — every output file mapped to the exact command that produced it.
- `forefst/` — every forefst command's output (inventory, specials, snapshots, timeline, MLog,
  security, export, …); see `manifest.md`. The `snapshots.txt` output is the one to look at first
  here (5 files / 10 snapshots).
- `refsanalysis/` — every subcommand at default verbosity, plus the fullest verbosity where it
  adds detail (`.vv` for the 7 `-vv` subcommands, `.v` for the 8 `-v`-only ones), plus the option
  variants `security --files`, `reparse --index`, `deleted --scan-pages`, `summary`, `summary++`.

## Reproduce (from the repo root)

```bash
# refs-main.tar.zst from https://doi.org/10.5281/zenodo.24747110, extracted with GNU tar (see ../../README.md):
zstd -dc refs-main.tar.zst | tar -xSf -
IMG=refs-main/images/github_samples/win11refs2tsnapshots.raw
python3 forefst.py      "$IMG" summary
python3 forefst.py      "$IMG" snapshots
```
