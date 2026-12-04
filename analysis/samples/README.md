# samples/

Reference disk images and reproducible tool output, so you can see exactly what `forefst.py` and
`refsanalysis.py` produce on real ReFS volumes — and re-run them yourself.

## What's here

### `corpus/` — per-structure output across versions

Curated structure-analysis output showing how the same structures (boot / checkpoint / attributes) look
**across ReFS versions, checksum types, and the cross-version upgrade** — `bootstrap/`, `checksum_variants/`,
`cross_version_upgrade/`, `file_attributes/`, `version_evolution/`. See `corpus/README.md` and
`corpus/corpus_description.md` (the corpus table, from the measured manifests).

### `disks/` — full per-image bundles

Four ReFS 3.14 images, each chosen to showcase a different feature area, each shipped with its
provenance and a complete set of tool output:

| Image | Format | Showcases |
|-------|--------|-----------|
| `win11refs2tspecials` | 4 KiB clusters · CRC64 | hard links, symbolic links, alternate data streams (`-HeavySpcials`) |
| `wininsiderrefs8gtest2` | **64 KiB clusters · SHA-256** | the format variant (224-byte container rows) + a `testintegrity` directory (no file in it carries an integrity stream); Insider Server build |
| `win11refs2tsnapshots` | 4 KiB clusters · CRC64 | ReFS **stream snapshots** (`refsutil streamsnapshot`) |
| `win11refstestmftecmd` | 4 KiB clusters · CRC64 | active **USN change journal** (9 371 records) + its `fsutil usn readjournal` export |

Each `disks/<image>/` contains:

```
README.md                  what the image showcases + how to reproduce its output
manifest.md                every output file -> the exact command that produced it
provenance/
  commands.md              curated create / populate / unmount commands, verified against the on-disk tree
  fsactivity/              the Generate-FSActivity run reports that actually shaped this volume
forefst/                   every forefst command's output — inventory (files CSV/JSON/JSONL/body, summary,
                           search), special files (specials + per-type), snapshots, deleted, reparse,
                           timeline (full CSV + preview + MLog-only), timestomp, USN, MLog (stats/parsed/csv),
                           security, integrity, dataruns, export (reparse text + json)
refsanalysis/              every subcommand at default + fullest verbosity, plus key option variants
```

The disk images themselves are on Zenodo (see **Getting the disk images** below).

So the per-format output examples (CSV, JSON, JSONL, body/mactime, and every subcommand) live in each
image's `forefst/` — see, for instance, `disks/win11refs2tsnapshots/forefst/files.csv` and
`.../snapshots.txt`. Every `.txt` sample opens with a `# forefst <image> …` header naming its command,
and each image's `manifest.md` maps **all** files (including the CSV/JSON ones) to their exact command.

### Getting the disk images

The four images are in the Zenodo record **ReFS test disk images**, DOI
[10.5281/zenodo.24747110](https://doi.org/10.5281/zenodo.24747110) (CC BY 4.0), in the pack `refs-main.tar.zst`
(2.6 GB), which can be downloaded alone:

```bash
# from https://doi.org/10.5281/zenodo.24747110 download refs-main.tar.zst and ARCHIVES.sha256, then:
sha256sum -c --ignore-missing ARCHIVES.sha256      # the archive as published
zstd -dc refs-main.tar.zst | tar -xSf -            # GNU tar; -S keeps the images sparse
cd refs-main && sha256sum -c SHA256SUMS            # the images as extracted
```

Each sample is then `refs-main/images/github_samples/<image>.raw`. `SHA256SUMS` lists the images up to 128 GB: the two
2 TiB samples (`win11refs2tspecials`, `win11refs2tsnapshots`) are covered by the archive's SHA-256. The pack also holds
two volumes with deletions (`images/deletions/`), and the record's two other packs hold 33 more test images
(`MANIFEST.tsv` in the record lists them all).

> The images are sparse files: most of each image is empty space. Extract them with GNU tar (on macOS `gtar`) onto a
> file system with sparse files (ext4, XFS, Btrfs, ZFS, APFS; on Windows, inside WSL2), and copy them only with
> `cp --sparse=always`, `rsync --sparse` or `tar -S`. Otherwise each image takes its full size: 2 TB or 15 TB for the
> large ones.

**`refsanalysis/` is refsanalysis 1.14.0, run with forefst 1.14.0** (the pair of the v1.14 release): refsanalysis does
not run with a later forefst, so these outputs stay those of 1.14.0 -- its forensic passthroughs (`timeline`, `mlog`, ...)
included -- while `forefst/` is the current release. Each `manifest.md` names both versions. So those passthroughs keep
what 1.14.1 fixed: `wininsiderrefs8gtest2/refsanalysis/timeline.txt` still dates one MLog row 2081-11-18 (a file's
content read as a time); `forefst/timeline.txt` of the same sample does not.

**Conventions in `refsanalysis/`:** `<sub>.txt` is the default run; `<sub>.vv.txt` /
`<sub>.v.txt` is the fullest verbosity that adds detail (`-vv` for the 7 subcommands that support it,
`-v` for the 8 that top out there); subcommands with no extra detail at higher verbosity have only
the default file. Variant files capture specific options (`security --files`, `reparse --index`,
`deleted --scan-pages`). `--hash-image` is not captured (it is a whole-image SHA-256 — run it
yourself if you want an integrity digest).

### Walkthroughs

- [`how_to_export_a_files_snapshots.md`](how_to_export_a_files_snapshots.md) — the three-step flow to
  find which files have stream snapshots, preview one file's versions, and export them to files
  (binary-safe).

## Provenance notes

The tool output was produced directly from the raw images with the tools in this repo. The
`fsactivity/` reports were filtered to only the runs that provably shaped each volume (matched by
`Root` / `ReplayRoot` against the directories actually present on disk) — runs from other drives that
shared a log directory during the same session are excluded. The `fsutil fsinfo` volume-info captures
are not included; the same volume facts (version, cluster size, checksum type, label) are read
directly off the disk by `refsanalysis.py boot` / `chkp -vv`. The one `fsutil` artefact that *is*
shipped is `win11refstestmftecmd`'s `usn_readjournal_export.txt` — the `fsutil usn readjournal` dump,
kept because it is the ground-truth reference for the tool's USN-journal parsing.
