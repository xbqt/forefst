# refsanalysis 1.14.0 (archived)

refsanalysis is the tool built during the master's thesis to analyse the ReFS structures, one on-disk structure at a
time. Its last release is 1.14.0, kept here unchanged. Most of its features are now part of forefst, as `structure`, for
the deep analysis of a targeted structure. Its editing and repair of a boot-sector or superblock copy (`bootedit`) is
not in forefst; it could be added in a future version.

**Run the copy in this folder.** It runs only with the forefst of its own release, which is beside it:

```sh
python3 archive/refsanalysis-1.14.0/refsanalysis.py disk.raw boot -vv
python3 archive/refsanalysis-1.14.0/refsanalysis.py disk.raw --list
```

| File | Release | SHA-256 |
|---|---|---|
| `refsanalysis.py` | 1.14.0 | `3076e48b88077cc976b5efb71890b7c59ff0179b025729ebd499d0daa6b6065f` |
| `forefst.py` | 1.14.0, the one refsanalysis imports | `50dfb8e686b4201629551004c4e8a42779eee53d67bb796b34d975120829fd0b` |

Both are byte-identical to the files of the 1.14.0 release (tag `v1.14`).

**Where its features are in forefst.** For current work use forefst at the repository's root:

| refsanalysis 1.14.0 | forefst |
|---|---|
| `boot`, `supb`, `chkp`, `containers`, `objects`, `schema`, `parentchild`, `allocators`, `upcase` | `structure boot` ... `structure upcase` (the same views and options) |
| `oid30` | `structure heat` |
| `all` | `structure all` (every structure view) |
| `summary`, `summary++` | `summary` |
| `files`, `attributes`, `details` | `files`, `details`, `specials` |
| `bootedit` (read, edit, `repair`) | not in forefst (forefst does not write to an image); could be added in a future version |

The documentation of refsanalysis 1.14.0 is [`docs/tools/refsanalysis.md`](../../docs/tools/refsanalysis.md).
