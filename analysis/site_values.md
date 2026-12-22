# The values behind the website's pages

The website states each rule and its known exceptions in words. The values that were true of the project's test
volumes only -- how many volumes or rows showed a value, which images, which driver builds a statement was read
in -- were moved off its pages in release 1.14.2 and are kept here, page by page: each passage as it stood (the
values measured as of that date) and as it reads now. The project's working records (the structure reference, the
claim register `reference_table.csv`, the errata `errata.md`) keep them too; where one does, it is named. A passage
that quoted the driver's decompiled code shows it in the project's notation (an offset as `X[+0x10]` with its
width, an argument as `argN`, a local as `vN`).

Driver builds are named on the site by their Windows release: `17134` is Windows 10 1803, `22000` Windows 11 21H2,
`22621` Windows 11 22H2 / 23H2, `26100` Windows 11 24H2 (its updates `26100.x`); the Insider builds `29574`,
`29659` and `29683` are development builds, named "Insider builds".

## attributes/DATA.md

Was:

> | Added in | 3.4 or earlier: present on every format read (3.4, Windows 10 1803, driver 17134, is the oldest held). The inline form from 3.11 (the corpus holds no 3.11 to 3.13 volume; it is seen on 3.14) |

Now:

> | Added in | 3.4 or earlier: present on every format read (3.4, Windows 10 1803, is the oldest held). The inline form from 3.11 (the corpus holds no 3.11 to 3.13 volume; it is seen on 3.14) |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> | 0x28 | 8 | Valid data length | equal to the file size (+0x20) on every inline `$DATA` value of the corpus (563,606) |

Now:

> | 0x28 | 8 | Valid data length | equal to the file size (+0x20) on every inline `$DATA` value measured |

Kept only here.

---

Was:

>   volume (26100.9444): on a CRC64 volume, 1 (CRC-32C) with 4 KiB clusters and 2 (CRC64) with larger ones. Read as one u32 with
>   `+0x38`, an integrity stream on a 4 KiB-cluster CRC64 volume gives 0x10002; no corpus volume holds an integrity stream on 64 KiB
>   clusters, so the CRC64 case is the driver's alone.

Now:

>   volume (Windows 11 24H2): on a CRC64 volume, 1 (CRC-32C) with 4 KiB clusters and 2 (CRC64) with larger ones. Read as one u32 with
>   `+0x38`, an integrity stream on a 4 KiB-cluster CRC64 volume gives 0x10002. On a 64 KiB-cluster volume the value was not read
>   (the rows of an integrity stream there carry four checksums per cluster: [Extent records](../structures/extent_descriptors.md)).

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - Measured over every inline file of the corpus (563,606 on 124 volumes): `+0x38` is 4 on every one of a SHA-256
>   volume and 2 on every other; `+0x3A` is 1 on every inline file that has the integrity attribute (3) and 0 on every

Now:

> - Measured over every inline file of the test volumes: `+0x38` is 4 on every one of a SHA-256
>   volume and 2 on every other; `+0x3A` is 1 on every inline file that has the integrity attribute (3) and 0 on every

Kept only here.

---

Was:

> decoded on disk across 3.4 to 3.14, among them that allocated_size is not a fixed round-up (rounded up to 8 on 18 of
> 19 values read) and that the `$SI+0x38` slot of a file's record holds the stream's allocated size. The page is

Now:

> decoded on disk across 3.4 to 3.14, among them that allocated_size is not a fixed round-up (in our tests it is the size on
> most values read, and the size rounded up to 8 on ~2 %: the last handle's cleanup trims a larger allocation to that
> size) and that the `$SI+0x38` slot of a file's record holds the stream's allocated size. The page is

Kept only here.

---

Was:

> - One form per record: none of the 730,556 records measured carries both.
> - Inline key subtype 0x0000 on 563,606 inline `$DATA` keys on 109 volumes.
> - Sub-2 KiB extent-backed main streams: 86 over 24 volumes. Identified triggers: 13 encrypted and 12 snapshotted
>   (callers of `RefsConvertToNonResident`), 11 written under ≤ 3.10 before an upgrade (the format gate), 6 created on
>   integrity-streams volumes (extent-backed from their creation); 44 have no identified trigger.

Now:

> - One form per record: no record measured carries both.

Kept only here.

---

Was:

>   (`RefsSetAllocationInfo` / `RefsSetEndOfFileInfo`, read on 26100.8115). A lab file given a 1 MiB allocation

Now:

>   (`RefsSetAllocationInfo` / `RefsSetEndOfFileInfo`, read on Windows 11 24H2). A lab file given a 1 MiB allocation

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - Valid data length at `+0x40`: equal to the stream size on 75,112 of 75,112 non-empty records (3.7 to 3.14), never
>   greater, never smaller.

Now:

> (removed)

Kept only here.

---

Was:

> - The stream flags, over every extent-form `$DATA` record the volume's tree reaches on the 124 ReFS test volumes (six
>   metadata pages of one 2 TB volume, stored as holes in its four images, not read): bit 31 is set on exactly the 130 records (25 images) of files with
>   the sparse attribute, bit 30 on exactly the 33 (12 images) of encrypted files, no other high bit on any record. The
>   low 16 bits read 1 on all 166,950 current streams and 144 snapshot versions of 3.7 to 3.14, and on all 2,638 records
>   of the 3.4 form (at `+0x28`; `+0x50` and `+0x54` read 0 there). `+0x2C` reads 0x28 and `+0x54` reads 0 on every
>   record of 3.7 to 3.14. The flags read 1 in every row an index lists; a copy left unlisted in a page can read 0, nearly
>   always with both size fields zero. No 3.4 test volume holds a sparse or encrypted file. A file whose data is in the record has
>   no such word (four records of one sparse file in that form were measured).

Now:

> (removed)

Kept only here.

---

Was:

>   it encrypts a stream and clears it when it decrypts it (read on 10.0.26100.8115, 10.0.26100.9818 and Insider
>   29574); the Windows 10 1803 driver (17134) keeps the word before the sizes.

Now:

>   it encrypts a stream and clears it when it decrypts it (read in Windows 11 24H2 and
>   the first Insider build); the Windows 10 1803 driver keeps the word before the sizes.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

## attributes/EA_INFORMATION.md

Was:

> | Added in | not known: the EA code is in the 26100 and Insider drivers read; the 3.4 driver (17134) has no EA set path (it looks up a file's `$EA_INFORMATION` when the file is opened, and `RefsQueryEaInfo` returns a size), and no 3.7 to 3.10 driver is held. EA-bearing records are seen only on 3.14 volumes | the same |

Now:

> | Added in | not known: the EA code is in the Windows 11 24H2 drivers and the first Insider build; the 3.4 driver (Windows 10 1803) has no EA set path (it looks up a file's `$EA_INFORMATION` when the file is opened, and `RefsQueryEaInfo` returns a size), and the 3.7 to 3.10 drivers (Windows 11 21H2 to 23H2) are held but were not read for EAs. EA-bearing records are seen only on 3.14 volumes | the same |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> the u16 NeedEaCount, the u32 unpacked size; 26100.9444, read twice), the load path reads the u16, and

Now:

> the u16 NeedEaCount, the u32 unpacked size; Windows 11 24H2, read twice), the load path reads the u16, and

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> driver calls them kernel EAs: `RefsPurgeKernelEA`; 26100.9444).

Now:

> driver calls them kernel EAs: `RefsPurgeKernelEA`; Windows 11 24H2).

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   changed, through a 26100 or Insider driver since the EA was written (17134 has none of these functions). It does not
>   prove it: the callback also tests conditions the reading did not decode (26100.9444 :113218-113222). A change made outside the driver, an image edited by hand for one, leaves it in place.

Now:

>   changed, through a Windows 11 24H2 driver since the EA was written (the first to fourth Insider builds have the same functions;
>   Windows 10 1803 has none of them). It does not
>   prove it: the callback also tests conditions the reading did not decode (read in Windows 11 24H2). A change made outside the driver, an image edited by hand for one, leaves it in place.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> `RefsQueryLxMetadataEa`) and decoded on 3.14 volumes, as are the WSL `$LX*` entries; the 17134 driver has no EA code
> beyond `RefsQueryEaInfo`, and no 3.7 to 3.10 driver is held. The page is documented against the project's claim register. See

Now:

> `RefsQueryLxMetadataEa`) and decoded on 3.14 volumes, as are the WSL `$LX*` entries; the Windows 10 1803 driver has no EA code
> beyond `RefsQueryEaInfo`, and the 3.7 to 3.10 drivers are held but were not read for EAs. The page is documented against the project's claim register. See

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - NeedEaCount 0, and the `$EA` value longer than 12 + its data area (60 in a 76-byte value), on the 16 values read.
> - `$EA` values of 44 to 209 bytes over 3,854 entries; `$EA_INFORMATION` and `$EA` co-occur one pair per file.
> - The EA names on `winsider` (the Insider 29574 boot volume): `$CI.CATALOGHINT` on 2,182 files,
>   `$KERNEL.PURGE.ESBCACHE` on 1,624, `$KERNEL.PURGE.APPXFICACHE` on 1,618, `APPLICENSING` on 3. One decoded record:
>   a hard-linked Store-app asset (`SplashScreen.scale-100.png`) whose type-0x40 backing holds a 140-byte `$EA` with
>   `$KERNEL.PURGE.ESBCACHE` and `$KERNEL.PURGE.APPXFICACHE`, beside its `$EA_INFORMATION`.
> - The purge path is read on 26100.9444: `RefsPostUsnChange` → `RefsPurgeKernelEaUsnUnconditionalCallback` (the
>   reason test `arg3 & 0x100007`, not 0x200) → `RefsPurgeKernelEA` (the prefix match `RtlPrefixString(..., TRUE)`,
>   then `RefsDeleteEa`). The functions are present in every 26100.x and Insider build read, and absent from 17134.
> - `$CI.CATALOGHINT`: absent from the string exports and decompilations of every refs.sys build read.

Now:

> - NeedEaCount 0 on every value read; the `$EA` value is 12 + its data area rounded up to 8 bytes, so it is longer when
>   the chain's length is not a multiple of 8, with zero bytes after the chain; `$EA_INFORMATION` and `$EA` co-occur one
>   pair per file.
> - The purge path is read on Windows 11 24H2: `RefsPostUsnChange` → `RefsPurgeKernelEaUsnUnconditionalCallback` (it
>   tests the USN reason against 0x100007, not 0x200) → `RefsPurgeKernelEA` (the prefix match `RtlPrefixString(..., TRUE)`,
>   then `RefsDeleteEa`). The functions are present in Windows 11 24H2 and the first to fourth Insider builds, and absent from Windows 10 1803.
> - `$CI.CATALOGHINT`: absent from the bytes (ASCII and UTF-16) and the decompilations of Windows 10 1803, Windows 11
>   21H2, 22H2, 23H2 and 24H2 and the first to fourth Insider builds.
>
> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

## attributes/EFS.md

Was:

> on disk across the corpus EFS records (value sizes 676 and 732), as are the three-stream shape and the size of the

Now:

> on disk across the EFS records measured, as are the three-stream shape and the size of the

Kept only here.

---

Was:

> The measurements behind the text:
>
> - 7 `$EFS` entries across 110 images; 4 on `win11refs4gattributestest2`.
> - The ciphertext to the end of the allocation: 13 of 13 files smaller than a cluster on the lab volume.

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.

Kept only here.

---

## attributes/I30_INDEX.md

Was:

> > 0x90 `$INDEX_ROOT` and type 0xA0 `$INDEX_ALLOCATION` (the same from 17134 to Insider 29574).

Now:

> > 0x90 `$INDEX_ROOT` and type 0xA0 `$INDEX_ALLOCATION` (the same in Windows 10 1803, Windows 11 24H2 and the first Insider build).

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   rewrites it, and repair (`RefsSalvageIndexTable`) can create it again (17134, 26100.9444).

Now:

>   rewrites it, and repair (`RefsSalvageIndexTable`) can create it again (Windows 10 1803, Windows 11 24H2).

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> | Size | 140 bytes when written by a 3.7 or later driver; 148 bytes when written by the 3.4 driver |
> | Added in | 3.4 or earlier: present on every format read (3.4, Windows 10 1803, driver 17134, is the oldest held) |

Now:

> | Size | 140 bytes when written by a 3.7 to 3.14 driver; 148 bytes when written by the 3.4 driver |
> | Added in | 3.4 or earlier: present on every format read (3.4, Windows 10 1803, is the oldest held) |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The measurements behind the text:
>
> - The config payload: identical on 418 directories on four images (v3.4, v3.14 and Insider).
> - The 3.7+ form: 140-byte values on 3.7 (111), 3.9 (276) and 3.10 (178); 70 values of 148 bytes on 3.14 volumes
>   (directories created before an upgrade).
> - One per directory: the type-0x90 row is on 100 % of the 32,721 user OIDs of a 110-image census, and on 26,668 of
>   26,668 OIDs of the Insider boot volume.

Now:

> The measurements behind the text:
>
> - The config payload is identical on every directory measured (v3.4, v3.14 and Insider).
> - The 3.7+ form: 140-byte values on 3.7, 3.9 and 3.10; 148-byte values on 3.14 volumes for directories created before
>   an upgrade.
>
> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.

Kept only here.

---

## attributes/NAMED_DATA.md

Was:

> | 0x28 | 8 | Valid data length | equal to the stream size on every type-0xB0 row of the corpus (5,578) |

Now:

> | 0x28 | 8 | Valid data length | equal to the stream size on every type-0xB0 row measured |

Kept only here.

---

Was:

> The measurements behind the text:
>
> - Stream names: 0 of 254 type-0xB0 stream names and 0 of 3,830 reverse-index names carry a terminator. Worked case
>   (`win11refs2g`, 38-byte key): `6a00…` value_length, marker `0x80000002`, type `0xB0` subtype `0x0005`, then 22
>   bytes of name ending `34 00` with no NUL.
> - The attribute-flags bit 0x1000: over 5,667 ADS rows, 763 of 763 rows carrying it take the extent-backed form and
>   4,904 of 4,904 without it are variable-length with inline content; over the 8,353 marker-form 0xB0 rows (57
>   images), the bit is set on exactly the 844 that are not inline (729 extent-backed + 115 snapshot entries) and clear
>   on exactly the 7,509 that are. 0x5000 is read on 12 extent-backed SmartScreen rows (two streams on six copies of
>   one volume).
> - `val[0x44] = 0x1000` on 729 of 729 extent-backed ADS rows.
> - The 2 KiB boundary: 8,238 named streams (7,505 inline, 4 empty, 729 extent-backed); 6,367 of them on format 3.14
>   volumes, where no inline stream reaches 2,048 bytes; the 1,871 on formats 3.7, 3.9 and 3.10 are all of 47 bytes or
>   less.
> - Below 2 KiB and extent-backed: 13 rows, three distinct streams — `adstest` (created by a stream snapshot) and the
>   SmartScreen streams of `hadlinkgit.exe` and `Git-2.54.0-64-bit.exe`, repeated on six copies of
>   `win11refslasttests`.

Now:

> The measurements behind the text:
>
> - The 2 KiB boundary: on format 3.14 no inline named stream reaches 2,048 bytes; the named streams on 3.7, 3.9 and
>   3.10 are all small (tens of bytes).
>
> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.

Kept only here.

---

## attributes/OBJ_LINK.md

Was:

> - It is the same on-disk row called `$DIR_LINK` elsewhere: the 17134 driver carries that name, and the driver type

Now:

> - It is the same on-disk row called `$DIR_LINK` elsewhere: the Windows 10 1803 driver carries that name, and the driver type

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> | Added in | 3.4 or earlier: present on every format read (type 0x38 on 3.4, Windows 10 1803, driver 17134; type 0x39 from 3.7, Windows 11 21H2) |

Now:

> | Added in | 3.4 or earlier: present on every format read (type 0x38 on 3.4, Windows 10 1803; type 0x39 from 3.7, Windows 11 21H2) |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> | 0x3C | 8 | Size | the value 17134 also writes to `$SI+0x38`; 0 on 364 of the 373 rows measured (all on directories; the nine root rows hold other bytes, below) |
> | 0x44 | 8 | Size | the value 17134 also writes to `$SI+0x30`; 0 on the same 364 of 373 rows |

Now:

> | 0x3C | 8 | Size | the value Windows 10 1803 also writes to `$SI+0x38`; 0 on the rows measured (all on directories), except the root rows, which hold other bytes (below) |
> | 0x44 | 8 | Size | the value Windows 10 1803 also writes to `$SI+0x30`; 0 on the same rows |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> | 0x5C | 2 | — | 2 on every row measured (the 17134 writer sets 2 for a directory) |

Now:

> | 0x5C | 2 | — | 2 on every row measured (the Windows 10 1803 writer sets 2 for a directory) |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> Measured on the 373 type-0x38 rows of the corpus (the 3.4 volumes and the volumes upgraded from 3.4): +0x4C equals the
> record's `$SI` attributes with the directory bit on 363. The others are the root directory's `.` row on nine images
> of volumes formatted by 17134, whose +0x10 to +0x51 hold other bytes (not times or attributes), and one directory

Now:

> Measured on every type-0x38 row of the test volumes (the 3.4 volumes and the volumes upgraded from 3.4): +0x4C equals
> the record's `$SI` attributes with the directory bit on nearly all. The others are the root directory's `.` row on the
> images
> of volumes formatted by Windows 10 1803, whose +0x10 to +0x51 hold other bytes (not times or attributes), and one directory

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> user directories' rows keep their times, attributes and length across the first Windows 11 mount. The 26100.9444 writer of a 0x38 row
> (`RefsBackpointerValueFromFileName`) zeroes everything between the parent reference and the name, so a row it writes
> would carry no times and no attributes; no row it wrote was identified on the corpus.

Now:

> user directories' rows keep their times, attributes and length across the first Windows 11 mount. The Windows 11 24H2 writer of a 0x38 row
> (`RefsBackpointerValueFromFileName`) zeroes everything between the parent reference and the name but the name length
> at 0x54, so a row it writes carries no times and no attributes, and 0 at 0x0A, 0x5A and 0x5C; its key carries the single-instance marker 0x80000001 before the type
> 0x0038. On the volumes upgraded from 3.4, the directories created after the upgrade carry such rows. Some older
> directories' rows also gain the marker in their key, while their value keeps the form above.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   it is set, else 0x38. So on 26100.9444 `CreateLinkAttribute` writes a 0x38 row on a volume without hard-link

Now:

>   it is set, else 0x38. So on Windows 11 24H2 `CreateLinkAttribute` writes a 0x38 row on a volume without hard-link

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - On the 26100 drivers both are driven by `RefsAttributeManager::CreateLinkAttribute` / `DeleteLinkAttribute`.

Now:

> - On the Windows 11 24H2 drivers both are driven by `RefsAttributeManager::CreateLinkAttribute` / `DeleteLinkAttribute`.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> `RefsBackpointerValueFromFileName`, `CreateLinkAttribute` on 26100.9444) and decoded on disk across the corpus;
> `$OBJ_LINK` is present on 99.6 % of the user OIDs measured. The page is documented against the project's claim

Now:

> `RefsBackpointerValueFromFileName`, `CreateLinkAttribute` on Windows 11 24H2) and decoded on disk across the corpus;
> `$OBJ_LINK` is present on > 99 % of the user OIDs in our tests. The page is documented against the project's claim

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The measurements behind the text:
>
> - One row per name: distinct `(parent OID, name)` pairs = directory entries pointing at the object on 40,966 of
>   40,966 backings (formats 3.7, 3.9, 3.10 and 3.14), for objects carrying 1 to 19 names.
> - An embedded-record file carries none: 0 of 219 on the volume measured.
> - 3.4 directories: 445 of 445 over the 13 v3.4 image paths carry a 0x38 row (439 of 439 over 12 distinct volumes),
>   among them `win10refsmini` 6/6, `win10refs2g` / `5g4k` / `5g64k` / `8g` / `8gsetintegritystreams1` / `19g` / `110g`
>   34/34 each, `win10refs2tspecials` 149/149 and `win10to11refs4g_beforewin11mount` 34/34.
> - The 3.4 timestamps: on one 148-object volume the creation time matches the directory entry on 148 of 148; the
>   three others diverge by 0.8 s to more than 135 s (median about 10 s).
> - Upgraded volume: on `win10to11refs4g` (3.4 upgraded to 3.14) 39 of 39 objects keep type 0x38.
> - The 3.7+ key: the 12 reserved bytes are zero on 314,249 of 314,249 rows; over those 314,249 type-0x39 rows on 126
>   volumes `key[0x20:] == value[0x18:]` on all, the name read at `key+0x14` succeeds on 0, and 0 carry a NUL
>   terminator. Values of 26 to 82 bytes are observed.

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.

Kept only here.

---

## attributes/REPARSE.md

Was:

> | Added in | 3.4 or earlier: present on every format read (3.4, Windows 10 1803, driver 17134, is the oldest held) |

Now:

> | Added in | 3.4 or earlier: present on every format read (3.4, Windows 10 1803, is the oldest held) |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

## attributes/REPARSE_POINT.md

Was:

> | Size | variable: from 20 bytes (a WSL special file) to 972 bytes (a symlink) on the corpus; a symlink's or junction's grows with its path strings |
> | Added in | 3.4 or earlier: the 3.4 driver (17134) already reads type 0xC0 |

Now:

> | Size | variable: from 20 bytes (a WSL special file) to several hundred bytes (a symlink); a symlink's or junction's grows with its path strings |
> | Added in | 3.4 or earlier: the 3.4 driver (Windows 10 1803) already reads type 0xC0 |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> On the corpus a symlink's value is 68 to 972 bytes and a junction's 68 to 380, growing with the two path strings; a
> WSL socket's, FIFO's or device's is 20 bytes, and a WSL symlink's 36 to 44.

Now:

> A symlink's and a junction's value are 68 bytes or more, growing with the two path strings; a WSL socket's, FIFO's or
> device's is 20 bytes, and a WSL symlink's a few dozen.

Kept only here.

---

Was:

> - Buffers kept only in a directory's embedded tree: 98 of 341 reparse-bearing objects across the image corpus; 78
>   of 81 on the real Windows volume.

Now:

> (removed)

Kept only here.

---

Was:

> - Type 0x70: zero sub-records in user objects across 111 images; the 17134 driver's reparse lookup asks for
>   attribute 0xC0.
> - Tags observed over the 124 ReFS volumes of the corpus (4,153 type-0xC0 rows): SYMLINK 3,906, MOUNT_POINT 161,
>   APPEXECLINK 72, LX_SYMLINK 8 (the `win11refs8g` volumes), LX_FIFO 3, and AF_UNIX, LX_CHR and LX_BLK one each
>   (`win11refs2gtargeted`). WOF, WCI and DEDUP are not observed.
> - Value lengths by tag: SYMLINK 188 to 700 bytes on 3.4 to 3.10 and 68 to 972 on 3.14; MOUNT_POINT 68 to 380;
>   APPEXECLINK 356 to 516; LX_SYMLINK 36 to 44; the other WSL tags 20.

Now:

> - Value lengths grow with the path strings: a symbolic link's and a junction's from 68 bytes, the WSL tags' 20 to 44
>   bytes.
>
> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

## attributes/SNAPSHOT.md

Was:

> `$SNAPSHOT` is the per-stream snapshot metadata for file versioning (embedded type 0xB0; in the 26100 and later drivers).

Now:

> `$SNAPSHOT` is the per-stream snapshot metadata for file versioning (embedded type 0xB0; in Windows 11 24H2 and the first Insider build).

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> | Added in | not known: the code is in the 26100 and Insider drivers read and not in the 3.4 driver (17134); no 3.7 to 3.10 driver is held. Snapshot entries are seen only on 3.14 volumes in the corpus |

Now:

> | Added in | not known: the code is in the Windows 11 24H2 drivers and the first Insider build and not in the 3.4 driver (Windows 10 1803); the 3.7 to 3.10 drivers are held but were not read for snapshots. Snapshot entries are seen only on 3.14 volumes in the corpus |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The measurements behind the text:
>
> - 115 snapshot entries in the corpus, all in embedded records' name-row values, all with `val[0x02] = 0x1C00`; no
>   other 0xB0 row carries bit 0x0400. Bit 0x1000 is also on 729 extent-backed ADS rows, 728 of them on files with no
>   snapshot entry.
> - The rebuild rule: after it, 8 of 8 current files and 20 of 20 prior versions of a lab family (`win11refs8g`,
>   `snapfile_NN.txt`) are byte-exact against the generator's specification. Worked case: `snapfile_03.txt`'s current
>   stream owns file VCNs 4 and 5 only; VCNs 0–2 are in snapshot 0x1001 and VCN 3 in 0x1002.
> - The exceptions: `t12_small.bin` on `lab314_main_step2` (snapshotted while inline, then rewritten whole at 3,000
>   bytes) carries no snapshot sub-record; `del_snap` on `lab314_main` (a deleted snapshotted file) yields metadata
>   only.
> - A snapshot of an unmodified 600-byte inline stream moves its live stream to `snapshot-shared`
>   (`t12_inline_kept.bin`, `lab314_main_step2`).

Now:

> The measurements behind the text:
>
> - Every snapshot entry in our tests (> 100) is in an embedded record's name-row value, with `val[0x02] = 0x1C00`; no other 0xB0
>   row carries bit 0x0400. Bit 0x1000 is also on extent-backed ADS rows, ~99 % of them on files with no snapshot entry.

Kept only here.

---

## attributes/STANDARD_INFORMATION.md

Was:

> | Added in | 3.4 or earlier: present on every format read (3.4, Windows 10 1803, driver 17134, is the oldest held); the 124-byte layout from 3.7 (Windows 11 21H2) |

Now:

> | Added in | 3.4 or earlier: present on every format read (3.4, Windows 10 1803, is the oldest held); the 124-byte layout from 3.7 (Windows 11 21H2) |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> | 0x58 | 8 | NextFileId (ExternalFileId_1) | the directory child-creation ordinal (see [NextFileId ordinal](#nextfileid-ordinal)); non-zero on every 3.4 entry, a directory's own row included |
> | 0x60 | 8 | Reference ordinal | the ordinal of the file's own FileRef when the file sits outside that reference's directory (a file moved on a volume without hard-link support), else 0 |
> | 0x68 | 8 | Reference directory | the directory of that FileRef (where the file was created), set with 0x60, else 0. The file's identity is (0x68 : 0x60) when set |
> | 0x70 | 4 | HardLinkCount | 1 on every 3.4 record: the format has no hard links and no type-0x40 backings, and the 3.4 driver (17134) has no link-count writer |

Now:

> | 0x00 | 8 | Creation time | FILETIME (100 ns since 1601-01-01) |
> | 0x08 | 8 | Modification time | last content modification |
> | 0x10 | 8 | Metadata change time | last metadata change. A directory has a second copy in its index entry: see [A directory's change time](#a-directorys-change-time) |
> | 0x18 | 8 | Last access time | not updated on read unless the machine enables it: see [Last access time](#last-access-time) |
> | 0x20 | 4 | File attributes | Win32 `FILE_ATTRIBUTE_*`. A directory's own row can carry the ReFS directory flag (bit 28), as on 3.7 and 3.9: see [The directory flag (bit 28)](#the-directory-flag-bit-28) |
> | **0x24** | **4** | **Internal flags** | **always 0 on 3.4** (a 6-bit field on 3.14; see [Internal flags](#internal-flags)) |
> | 0x28 | 8 | Security ID | resolves directly in the security table (OID 0x530) |
> | 0x30 | 8 | File size | in a file's record, a cached copy of the file size (see [Directory Entries](../structures/directory_entries.md)); 0 in a directory's own row |
> | 0x38 | 8 | Allocated size | in a file's record, a cached copy of the allocated size; 0 in a directory's own row |
> | 0x40 | 8 | LastUsn | the file's last USN, written while a change journal is active: see [LastUsn / UsnJournalId](#lastusn--usnjournalid) |
> | 0x48 | 8 | UsnJournalId | a FILETIME identifying the journal instance the file's LastUsn belongs to |
> | **0x50** | **4** | **ReparseTagLow16** | **the reparse tag's low 16 bits** (from 3.10, the packed EA size: see [Differences between versions](#differences-between-versions)) |
> | 0x54 | 4 | ReparseTag | `IO_REPARSE_TAG_*` (0 if none) |
> | **0x58** | **8** | **NextFileOrdinal** | **non-zero on every 3.4 record: a file's record holds its own ordinal, and a directory's own row holds the directory's counter, as the Windows 10 driver writes it: the next ordinal to give** (see [NextFileOrdinal](#nextfileordinal)) |
> | **0x60** | **8** | **Reference ordinal** | **the ordinal of the file's own FileRef when a move left the record outside that reference's directory, else 0. A 3.4 volume has no hard-link support, so a moved record stays embedded and carries its reference here** |
> | **0x68** | **8** | **Reference directory** | **the directory of that FileRef (where the file was created), set with 0x60, else 0. The file's identity is (0x68 : 0x60) when set** |
> | **0x70** | **4** | **HardLinkCount** | **1 on every 3.4 record: the format has no hard links and no type-0x40 backings, and the 3.4 driver (Windows 10 1803) writes a constant 1: it keeps no link count** |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   (17134) requires `value > 0x73` (at least 116 bytes), the Windows 11 drivers read (26100 and Insider) require

Now:

>   (Windows 10 1803) requires `value > 0x73` (at least 116 bytes), the Windows 11 24H2 drivers and the first Insider build require

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - The two copies can differ. They differ rarely: on about 1 % of the directories measured.

Now:

> - The two copies can differ. They differ rarely: on ~1 % of the directories in our tests.

Kept only here.

---

Was:

> it back from the disk on open (the 26100 builds read; the 17134 driver of Windows 10 1803 has no case-sensitive

Now:

> it back from the disk on open (read in Windows 11 24H2; the Windows 10 1803 driver has no case-sensitive

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - Read in the 26100.8115 and 26100.9711 drivers, and recognised in Insider; not in 17134.

Now:

> - Read in the Windows 11 24H2 drivers, and recognised in the first Insider build; not in Windows 10 1803.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   - The 26100.9818 driver reads the value under `HKLM\SYSTEM\CurrentControlSet\Policies` first, and under

Now:

>   - The Windows 11 24H2 driver reads the value under `HKLM\SYSTEM\CurrentControlSet\Policies` first, and under

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> Per-name time divergence is measured on disk over the corpus: the names' Changed times diverge routinely (12,170
> files), their Created times on 31 files of the 36 volumes whose change journal was read (20 of them with a
> basic-information change in the journal, the other 11 with no record left). A divergence is evidence when present,

Now:

> Per-name time divergence is measured on disk over the corpus: the names' Changed times diverge routinely, their Created times on a few files (most
> of them with a basic-information change in the change journal, the others with no record left). A divergence is evidence when present,

Kept only here.

---

Was:

> The measurements behind the text:
>
> - A directory's change time: the own-row and index-entry copies disagree on 994 of 86,955 directory pairs (1.14 %),
>   on 106 of 141 image paths (the paths include byte-identical copies of one volume). Against the PowerShell
>   inventory of `lab314_main`, 26 directories compared: 25 equal, 1 differed (OID 0x712, a `$RECYCLE.BIN` entry), and
>   there Windows matched the index-entry copy; the same on `lab314_main_step2`; `lab314_4kn` and `lab314_64k` 18 of
>   18 identical. The lab314 volumes are the only ones with such ground truth.
> - File size and allocated size slots: 0 in 87,674 of 87,674 directory own rows (OID 0x600 and above) over 141 image
>   paths.
> - HardLinkCount: 1 in 329,120 of 329,120 embedded rows over 141 image paths. Over 107,525 type-0x40 backings on 78
>   images it reads more than 1 on 101,252 (94.2 %), equals the number of size-matched names on 99.84 % and reads 0
>   on 38 (each with `$SI+0x24` bit 0x01 or 0x04, or a system object). On the `fsutil`-ground-truthed volume the three
>   backings read 4 / 2 / 1 against `fsutil hardlink list`'s 4 / 2 / 1.
> - The directory flag in own rows (bit 28): 3.4 (`win10refsmini`) 1 of 9, 3.7 (`win1121h2test`) 33 of 113, 3.9
>   (`win1122h2test`) 27 of 140, 3.10 (`win1123h2test`) 0 of 91, native 3.14 (`win11refsmini`,
>   `win11refstestmftecmd`) 0 of 15 and 0 of 241, 3.14 upgraded from 3.4 (`win10to11refs4g`) 2 of 42. The index entry
>   carries it on 86,955 of 86,955 directory index entries.
> - Internal flags bit 3 (DataInRecord): set on 586,574 of 586,574 files whose data is inline, on none of 263,526
>   files with extents, snapshot-shared or unallocated data, on no directory and on no volume below 3.14 (129 corpus
>   images). 0x08 is the most common value on `winsider` (33,553 entries), the one volume counted.
> - The case-sensitive flag: 12 directories on 2 of 102 readable volumes; 2 of them hold two names that differ only by
>   case.
> - UsnJournalId: `fsutil usn createjournal` over an existing journal kept the id on `lab314_main`.
> - Last access time: no file with the access time more than 1 s past both other times on `win11bidule` (a copy-heavy
>   volume); exactly 1 of 1,286 on the volume with a deliberate read test (`ok.txt`, Accessed 10.4 s after Modified);
>   a 60 s margin misses that file. The default (1, disabled) is read in the 17134, 26100 and Insider 29574 drivers.
> - The raw example is the own row of the directory `System Volume Information\EDP` (OID 0x7a0) on
>   `win11refs4gattributestest2` (table page at image offset 0x1808000, row +0x3f8).

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

## attributes/VOLUME_INFORMATION.md

Was:

> | Added in | 3.4 or earlier: present on every format read (3.4, Windows 10 1803, driver 17134, is the oldest held) |

Now:

> | Added in | 3.4 or earlier: present on every format read (3.4, Windows 10 1803, is the oldest held) |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The verify block is a second copy of the 448-byte blob outside the table. On every corpus volume the 0x540 row
> points at cluster 0x23 (35) with a count of 1, and that cluster begins with the blob: equal to the 0x520 row on 89
> volumes, and on the other 35 different only at +0x82 to +0x84, the driver-version bytes (`InitializeVerifyBlock`;
> 17134, 26100.9444, Insider 29574).

Now:

> The verify block is a second copy of the 448-byte blob outside the table. On every volume measured the 0x540 row
> points at cluster 0x23 (35) with a count of 1, and that cluster begins with the blob: equal to the 0x520 row, or
> different only at +0x82 to +0x84, the driver-version bytes (`InitializeVerifyBlock`;
> Windows 10 1803, Windows 11 24H2, an Insider build).
>
> **The 0x520 blob, from +0x80** (part of the 448-byte blob):

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   without writes; the row's other writers read in 26100.9711 leave it.
> - Measured on a lab volume over five read-write mounts and one read-only mount (Windows 11 24H2, 26100.9711): it

Now:

>   without writes; the row's other writers read in Windows 11 24H2 leave it.
> - Measured on a lab volume over five read-write mounts and one read-only mount (Windows 11 24H2): it

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   mounting driver's own constant and no comparison (0x403 = 17134, 0xe03 = 26100.x, 0xf03 = Insider 29574); a later

Now:

>   mounting driver's own constant and no comparison (0x403 = Windows 10 1803, 0xe03 = Windows 11 24H2, 0xf03 = the first Insider build read); a later

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> writable mount (read in six builds, 17134 to Insider 29574). The page is documented against the project's claim

Now:

> writable mount (read in Windows 10 1803, Windows 11 24H2 and the first Insider build). The page is documented against the project's claim

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The measurements and readings behind the text:
>
> - The two copies of the 0x500 / 0x501 pair hold the same rows on 117 of 117 corpus volumes.
> - +0xB0: 0x0002 in both copies on the upgraded volume `win10to11refs4g`; 0 on the two native volumes read.
>   `InitializeVolumeInfoTable` (26100.9444) writes it with the new version when the stored version differs from the
>   mounted format.
> - The volume flags 0x180 / no format bits: measured over 110 images.

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

## concepts/allocation_space_mgmt.md

Was:

>     ...the allocator consults it (CheckRecentlyDeallocated on 17134,
>        RecentlyDeallocatedForAllocator on 26100) before reusing a range

Now:

>     ...the allocator consults it (CheckRecentlyDeallocated in Windows 10 1803,
>        RecentlyDeallocatedForAllocator in Windows 11 24H2) before reusing a range

Also kept in: driver_register.md (the build each excerpt was taken from).

---

Was:

> `EmptyRecentlyDeallocated` is called from the checkpoint (`CmsVolume::Checkpoint` on 26100.8115 and .9444,
> `NotifyCheckpointFlushCompletion` on 17134) and at shutdown. Read from those call sites, it is the moment parked

Now:

> `EmptyRecentlyDeallocated` is called from the checkpoint (`CmsVolume::Checkpoint` on Windows 11 24H2,
> `NotifyCheckpointFlushCompletion` on Windows 10 1803) and at shutdown. Read from those call sites, it is the moment parked

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> corpus and corroborated in the driver (the row codec read on 26100 and 17134).
>
> The counts behind the text:
>
> - the row size matches the driver's formula on 4,634 of 4,634 bitmap rows, and the free-count invariant holds on
>   all of them; the compact-row free-count rule resolves 1,061 of 1,061 compact rows (95 volumes);
> - the Medium rows' physical addressing: the Medium span is exactly the volume's physical cluster range on every
>   image measured, and 13,917 live extents on 28 images are marked allocated 99–100 % of the time by their physical
>   cluster against 0–27 % by their VLCN;
> - the tier interaction: Medium ∩ Container = 0 on all 9 v3.4 volumes, and the entire Container span on 86 of 86
>   v3.7+ volumes;
> - the root-12 anomaly is on the four images of the 2 TB "millions of actions" volume (1,368 of 7,063 rows reached
>   from its tier roots sit on a page of another table); on the 91 undamaged images the page-id test rejects nothing.
>

Now:

> corpus and corroborated in the driver (the row codec read on Windows 11 24H2 and Windows 10 1803).
>

Also kept in: the source the text names, where it names one; driver_register.md (the builds read); the master's per-build notes.

---

## concepts/architecture.md

Was:

> the B+-trees through the storage engine's row API: no `Refs*` function of 17134 or 26100.9444 was found handling a

Now:

> the B+-trees through the storage engine's row API: no `Refs*` function of Windows 10 1803 or Windows 11 24H2 was found handling a

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> 17134 mounts no volume above 3.4.) The full set is catalogued on the [attributes reference](../attributes/README.md).

Now:

> Windows 10 1803 mounts no volume above 3.4.) The full set is catalogued on the [attributes reference](../attributes/README.md).

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> adds two handlers the v3.4 (17134) driver lacks — `IRP_MJ_QUERY_EA` and `IRP_MJ_SET_EA` — for the WSL

Now:

> adds two handlers the v3.4 (Windows 10 1803) driver lacks — `IRP_MJ_QUERY_EA` and `IRP_MJ_SET_EA` — for the WSL

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> 10.0.26100.9818 (the latest build read with Microsoft's symbols): each line is a call that the function above it

Now:

> Windows 11 24H2 (the update named at the top of each tree): each line is a call that the function above it

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - **The file-creation and file-move call trees** are read on 26100.9818, every line a call that build's decompiled

Now:

> - **The file-creation and file-move call trees** are read on Windows 11 24H2, every line a call that build's decompiled

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   Insider 29574.

Now:

>   an Insider build.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - **The function-body sizes** compared are 17134 against 26100.8115: `RefsCommonSetInformation` 4,365 → 5,039 bytes,

Now:

> - **The function-body sizes** compared are Windows 10 1803 against Windows 11 24H2: `RefsCommonSetInformation` 4,365 → 5,039 bytes,

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

## concepts/artifact_timeline.md

Was:

>   per-file→journal link was confirmed by matching every LastUsn still inside the journal (13,550 of 13,550 on the
>   real Windows volume of the corpus) to a `$J` record that names the file.

Now:

>   per-file→journal link was confirmed by matching every LastUsn still inside the journal (on a real Windows installation's
>   volume) to a `$J` record that names the file.

Kept only here.

---

Was:

>   checkpoint copies (driver and disk). Values read: 29–63 on the nine volumes formatted by Windows 10; 27, then 68
>   across one in-place upgrade (+41 checkpoints); 57–534 on the lab volumes; 662 and 293 after the "millions of
>   actions" workloads; 617 on the public sample after four 1,000-action replays.

Now:

>   checkpoint copies (driver and disk). The clock grows with the volume's activity: tens on a volume formatted and lightly used, hundreds after long
>   workloads, and an in-place upgrade advances it by a few dozen.

Kept only here.

---

Was:

>   v3.4 and v3.14. On the four public samples, 71.5 % to 97.3 % of the rows of `mlog --csv` carry a time. On the
>   public sample (cleanly taken offline) the log area is 7.4 % used and still holds all 28,940 transactions since the
>   volume's first mount.

Now:

>   v3.4 and v3.14. On the four public samples most of the rows of `mlog --csv` carry a time. On the
>   public sample (cleanly taken offline) the log area is ~7 % used and still holds every transaction since the
>   volume's first mount.

Kept only here.

---

Was:

> - The File ID was unchanged across 1,858 real cross-directory moves.

Now:

> - The FileRef was unchanged across every real cross-directory move measured.

Kept only here.

---

## concepts/attributes.md

Was:

> 0xE0 (14 on 17134, which has no 0x39): 0x90 is `$INDEX_ROOT` there and 0xA0 `$INDEX_ALLOCATION`, as in NTFS. Types 0xF0 and 0x100 are not in it: each

Now:

> 0xE0 (14 on Windows 10 1803, which has no 0x39): 0x90 is `$INDEX_ROOT` there and 0xA0 `$INDEX_ALLOCATION`, as in NTFS. Types 0xF0 and 0x100 are not in it: each

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   seven builds, 17134 to Insider 29574: the same table on all of them, except that 17134 has no 0x39.

Now:

>   Windows 10 1803, Windows 11 24H2 and the first Insider build: the same table in each, except that Windows 10 1803 has
>   no 0x39.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   Windows installation: there the name rows' copy misses the bit for 8,140 and 6,827 names. The only two bits that

Now:

>   Windows installation: there the name rows' copy misses the bit for thousands of names. The only two bits that

Kept only here.

---

Was:

>   way: set in the name row's copy while the backing lacks it, on 57 of 223,374 size-matched split names over 8 images.
> - The counts behind the key rules: `key[0:8]` is the value length on 1,441,268 of 1,441,461 embedded rows over 141
>   images (193 exceptions); `key[8:]` is the start of the value on all 314,249 0x39 rows counted, and on none of the
>   others: 0x80 `$DATA` 928,502 rows, 0x90 `$I30_INDEX` 87,674, 0xD0 49,353, 0xE0 49,309, 0xB0 5,828, 0xC0 4,206,
>   0x03 1,526 and the 3.4 type-0x38 `$OBJ_LINK` 523, 1,127,212 rows in all (overlap on 21.8 % of embedded rows).

Now:

>   way: set in the name row's copy while the backing lacks it, on < 0.1 % of the size-matched split names in our tests.
> - The key rules: `key[0:8]` is the value length on every embedded row a node lists in our tests; `key[8:]` is the start of
>   the value on every 0x39 row counted, and on no other type.

Kept only here.

---

Was:

>   record and backing of the 124 ReFS volumes of the corpus, in both key forms (2026-11-21).

Now:

>   record and backing of the test volumes, in both key forms.

Kept only here.

---

## concepts/bootstrap_chain.md

Was:

>   17134 does not read it at all.

Now:

>   Windows 10 1803 does not read it at all.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   the checkpoint's own root references are 104 bytes where the volume is at 3.4, 3.7 or 3.9 (17134 writes that size

Now:

>   the checkpoint's own root references are 104 bytes where the volume is at 3.4, 3.7 or 3.9 (Windows 10 1803 writes that size

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> On the 26100 builds a first pass also rejects a copy whose root 0xC, 7 or 8 fails to read or verify; see

Now:

> In Windows 11 24H2 a first pass also rejects a copy whose root 0xC, 7 or 8 fails to read or verify; see

Also kept in: master A.4 (selection).

---

Was:

> - `RefsIsBootSectorOurs` (VBR; read on 17134, 26100.9444 and Insider 29574);

Now:

> - `RefsIsBootSectorOurs` (VBR; read on Windows 10 1803, Windows 11 24H2 and an Insider build);

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - `ReadLatestCheckpoint` (CHKP selection by +0x60, strictly greater, slot order; read on 17134, 26100.8115 to .9549
>   and Insider 29574);

Now:

> - `ReadLatestCheckpoint` (CHKP selection by +0x60, strictly greater, slot order; read on Windows 10 1803, Windows 11 24H2
>   and an Insider build);

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The counts behind the text:
>
> - the root offsets: on the 12 volumes formatted at 3.4 (9), 3.7 (1) and 3.9 (2) the checkpoint copy in use declares
>   +0x5C = 0x68 and holds its 13 root offsets at +0x94, and all 156 root references read there verify; flag 0x0200 is
>   set on the 206 checkpoint copies of volumes at 3.11 or later and on none of the 28 copies of 3.4–3.10 volumes;
> - the VBR checksummed length +0x14 is 0x200 on the 124 volumes whose boot sector reads;
> - the swapped Container Table roots are on the 2 TB "millions of actions" volume and its later images.
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: the source the text names, where it names one.

---

## concepts/carrier_categories.md

Was:

>   directories are not supported by the v3.4 driver (17134 has no `RefsSetCaseSensitiveInfo`); they are observed on

Now:

>   directories are not supported by the v3.4 driver (Windows 10 1803 has no `RefsSetCaseSensitiveInfo`); they are observed on

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - **Application:** the redo-opcode set grows across versions — v3.4 (17134) dispatches **29 opcode values
>   (0x00–0x1C)**, 27 to a handler (26 distinct functions; 0x12 and 0x15 call none); v3.14 (26100) dispatches **44

Now:

> - **Application:** the redo-opcode set grows across versions — v3.4 (Windows 10 1803) dispatches **29 opcode values
>   (0x00–0x1C)**, 27 to a handler (26 distinct functions; 0x12 and 0x15 call none); v3.14 (Windows 11 24H2) dispatches **44

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The counts behind the text: the two checkpoint copies decode to the same root list on 25 of the 26 volumes of the
> first blind audit; the prior-state sample is one 2 GiB volume across a 266-transaction gap, where 9 of 18 modified
> extent-backed files kept their old data fully intact and 13 of 21 old metadata pages were still valid.
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: the source the text names, where it names one.

---

## concepts/checksum_architecture.md

Was:

>                  (the driver's dispatch also maps 0x05 to XXH64 -- read in 26100.8115, .9711 and Insider 29574;

Now:

>                  (the driver's dispatch also maps 0x05 to XXH64 -- read in Windows 11 24H2 and an Insider build;

Also kept in: the hand fix of s05's output; the builds in driver_register.md.

---

Was:

> [Container compression](compression.md) on the 26100 builds carries an integrity domain **outside** the metadata

Now:

> [Container compression](compression.md) on Windows 11 24H2 carries an integrity domain **outside** the metadata

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> checksum object at `volume+0xdd8 + (type × 8)` (read on 26100.9444; the function is absent from 17134). This reuses

Now:

> checksum object at `volume+0xdd8 + (type × 8)` (read on Windows 11 24H2; the function is absent from Windows 10 1803). This reuses

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> 3. On the 26100 builds a first pass also rejects a copy whose root 0xC, 7 or 8 fails to read or verify against the
>    checkpoint's page reference (Insider 29574, 29659 and 29683: only a read error rejects; 17134 makes no root check).

Now:

> 3. On Windows 11 24H2 a first pass also rejects a copy whose root 0xC, 7 or 8 fails to read or verify against the
>    checkpoint's page reference (the first, second and third Insider builds: only a read error rejects; Windows 10 1803
>    makes no root check).

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The Windows 10 driver (build 17134) checks a page it reads from disk against the type its own page reference

Now:

> The Windows 10 1803 driver checks a page it reads from disk against the type its own page reference

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> refuses type 1 as a volume's metadata type, and gives type 3 or a value above 5 no checksum (read on 26100.8115,
> .9711 and Insider 29574).

Now:

> refuses type 1 as a volume's metadata type, and gives type 3 or a value above 5 no checksum (read in Windows 11 24H2
> and the first Insider build).

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> memcpy'd over it and re-checksummed. An image taken after a Windows 10 (17134) mount of a volume whose primary

Now:

> memcpy'd over it and re-checksummed. An image taken after a Windows 10 1803 mount of a volume whose primary

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> magic, not a CRC. The verification classes are `CmsChecksumBase` / `CmsSimpleChecksum` on the 26100 builds and
> `CmsCrc64` on 17134.

Now:

> magic, not a CRC. The verification classes are `CmsChecksumBase` / `CmsSimpleChecksum` on Windows 11 24H2 and
> `CmsCrc64` on Windows 10 1803.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The counts behind the text:
>
> - the MLog record integrity value recomputes on all 886,932 data records and all 248 control copies of the 124
>   corpus volumes;
> - the integrity-stream CRCs: 391 of 391 elements match in the first disk test (no other CRC variant matches), and
>   3,929 of 3,929 clusters on a v3.4 volume; runs without CRCs are held by 204 of 209 and 214 of 259 integrity files
>   on two volumes.
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: the source the text names, where it names one.

---

## concepts/cluster_page_size.md

Was:

> `GetContainerIdFromRealRange` (with `IsValidContainerLcn` guaranteeing the boundary bit; 17134, 26100.8115 to .9444
> and Insider 29574) and on disk.

Now:

> `GetContainerIdFromRealRange` (with `IsValidContainerLcn` guaranteeing the boundary bit; Windows 10 1803, Windows 11 24H2
> and an Insider build) and on disk.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> 128 KiB error branch below it) and the conversion-trigger callers of `RefsConvertToNonResident`, read on 26100.8115
> (the symbol is present in 26100.8521 and Insider 29574 too, and absent from 17134). On disk, over 8,238 named streams on 57 images, no inline stream
> reaches 2,048 bytes and the extent-backed ones of 2 KiB or more start at exactly 2,048; 161 of 161 extent-backed ADS
> of a 2 KiB – 2 MB size sweep were reconstructed byte-exact (a 1,920-byte one inline, a 2,048-byte one

Now:

> 128 KiB error branch below it) and the conversion-trigger callers of `RefsConvertToNonResident`, read in Windows 11 24H2
> (the symbol is present in the first to fourth Insider builds too, and absent from Windows 10 1803). On disk, no inline named stream measured
> reaches 2,048 bytes and the extent-backed ones of 2 KiB or more start at exactly 2,048; every extent-backed ADS
> of a 2 KiB – 2 MB size sweep was reconstructed byte-exact (a 1,920-byte one inline, a 2,048-byte one

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The counts behind the text: the 4Kn volumes are `lab314_4kn` and `lab314_4kn_step2`, 626 of 626 files verified
> against the operator's SHA-256 inventory; 7 of the 124 volumes whose boot sector reads have 64 KiB clusters.
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: the source the text names, where it names one.

---

## concepts/compression.md

Was:

> | `0xA4` | u16 | format | ReFS 3.14 (refs.sys 26100 and Insider): 0 = None, 1 = LZ4, 2 = ZSTD, 3 = LZ4QAT; ReFS 3.4 (refs.sys 17134): 2 = LZNT1, 3 = XPRESS, 4 = XPRESS_HUFF, 5 = LZX |

Now:

> | `0xA4` | u16 | format | ReFS 3.14 (Windows 11 24H2): 0 = None, 1 = LZ4, 2 = ZSTD, 3 = LZ4QAT; ReFS 3.4 (Windows 10 1803): 2 = LZNT1, 3 = XPRESS, 4 = XPRESS_HUFF, 5 = LZX. **Windows Insider:** the 3.14 values |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The 26100 and Insider drivers fill `CmsVolumeContainer+0x50` onwards from the root data, so on the page the three
> thresholds and the flags sit at `0xD4`, `0xD8`, `0xDC` and `0xE0` (a driver reading, not measured on disk).

Now:

> **The thresholds.** They are read only by the control code that queries the parameters and by the compression pass
> that the volume-compression control code starts (format 3.8 or later). The pass compares each container's heat with
> the containers' mean heat plus a multiple of their spread taken from a table of the standard normal distribution, so
> a threshold of P % selects the coldest (or the hottest) P % of the containers if their heat is normally distributed;
> the exact share depends on that distribution. When the thresholds are set, the driver adjusts the compress threshold
> so that it and the decompress threshold sum to between 90 and 100 (lowered when they sum above 100, raised by 10 when
> they sum below 90). A value above 100 is refused.
>
> **The flags.** Bit 0 means the chunk size was left to the volume's default (a chunk size of 0 is accepted only with
> it); it is set on the volumes measured whose level and chunk are the defaults, and clear on those whose parameters
> were chosen, including volumes whose parameters were set after formatting. Bit 0 does not mean "compressed". Bit 1
> means compression is disabled: the driver sets it when compression is turned off with no format set, and clears it
> when it is turned on. A dedup job can set the volume's parameters itself (on a lab volume it set LZ4 level 1 with the
> default chunk).
>
> > **Volumes an Insider build wrote.** The two Insider system volumes measured carry no format, bit 1 set (compression disabled) and
> > compress thresholds the adjustment above would give from a decompress threshold of 0 (a reading, not measured).
>
> **The heat engine's settings** sit after them in the same root data: the history window (432,000 seconds by default),
> the number of records each container keeps (20: each container keeps its newest metric records, one per generation in
> which it saw I/O) and the generation length (600 seconds). They are written at a mount that is not write-protected, by
> the Windows 11 23H2 and 24H2 drivers (not by 22H2 or older, which write no heat-engine code), each set to its default
> when it is 0, together with the settings word at `0xD0`. The volume's I/O-metrics control code can change the three
> (within bounds: the window 3,600 to 1,814,400 seconds, 5 to 50 records, a generation of 10 to 3,600 seconds); a value
> of 0 means the default. The heat engine keeps as many generations of metrics as the window holds, the window divided
> by the generation length (720 with the defaults), in its table ([Heat Engine Table](../structures/heat_engine_table.md)).

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> redo opcode `0x27` (`RedoSetDefaultCompressionParameters`; the 17134 driver has no such opcode). `AddRedoRecord` is

Now:

> redo opcode `0x27` (`RedoSetDefaultCompressionParameters`; the Windows 10 1803 driver has no such opcode). `AddRedoRecord` is

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The 26100 driver supports three live compression formats behind a vtable. `CmsCompression::InitializeLibrary` builds a

Now:

> The Windows 11 24H2 driver supports three live compression formats behind a vtable. `CmsCompression::InitializeLibrary` builds a

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> `CompressVolume` turns 3 back into 1 when that device is absent or for chunks above 64 KiB (26100.9444; the same on
> Insider 29574). The redo record of a default-parameters change logs the requested format; the promoted one goes into

Now:

> `CompressVolume` turns 3 back into 1 when that device is absent or for chunks above 64 KiB (Windows 11 24H2; the same on
> an Insider build). The redo record of a default-parameters change logs the requested format; the promoted one goes into

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - the header layout on other drivers: the 17134 driver (ReFS 3.4) has a different codec set and its own
>   `RedoAddCompressionUnitOffsets` handler, and the layout above was read on 26100 builds only.

Now:

> - the header layout on other drivers: the Windows 10 1803 driver (ReFS 3.4) has a different codec set and its own
>   `RedoAddCompressionUnitOffsets` handler, and the layout above was read on Windows 11 24H2 only.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   across LZ4 and ZSTD. Over the 85 corpus volumes whose Container Table root is a leaf, the flags word reads `0x07` on
>   13 of 13 v3.4 pages and `0x0F` on 72 of 72 v3.7+ pages; the four 2 TB volumes whose root is an inner node read
>   `0x4004` there, a different frame. Ten volumes have a policy configured: format 1 (LZ4) on 7, 2 (ZSTD) on 3, levels
>   1–15, chunk sizes 4, 32, 128 and 256 KiB. Format 3 has no on-disk instance.
> - **The codec numbering** is read on the refs.sys 26100 builds (twice) and Insider 29574 (once); 17134 numbers its
>   codecs 2 LZNT1, 3 XPRESS, 4 XPRESS_HUFF, 5 LZX (twice). The 26100 driver embeds the ZSTD and LZ4 libraries; the
>   17134 driver has LZNT1, LZX, XPRESS and XPRESS_HUFF classes instead.
> - **The dispatch and the decoders** are read on 26100.8115: `CmsCompression::InitializeLibrary`, `GetCompressionClass`,
>   the LZ4→LZ4QAT promotion (`PopulateUserCompressionParameters`; on 26100.9444 `SetDefaultCompressionParameters` logs

Now:

>   across LZ4 and ZSTD. Where the Container Table root is a leaf, the flags word reads `0x07` on
>   v3.4 and `0x0F` on v3.7+; on a root that is an inner node the same bytes are a different frame. The policies measured
>   use format 1 (LZ4) or 2 (ZSTD), levels 1–15 and chunk sizes of several values between 4 and 256 KiB. Format 3 has no on-disk instance.
> - **The codec numbering** is read twice in Windows 11 24H2 and once in an Insider build; Windows 10 1803 numbers its
>   codecs 2 LZNT1, 3 XPRESS, 4 XPRESS_HUFF, 5 LZX (twice). The Windows 11 24H2 driver embeds the ZSTD and LZ4 libraries; the
>   Windows 10 1803 driver has LZNT1, LZX, XPRESS and XPRESS_HUFF classes instead.
> - **The dispatch and the decoders** are read on Windows 11 24H2: `CmsCompression::InitializeLibrary`, `GetCompressionClass`,
>   the LZ4→LZ4QAT promotion (`PopulateUserCompressionParameters`; on Windows 11 24H2 `SetDefaultCompressionParameters` logs

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   read twice (26100.8115 and 26100.9444, with 17134 cross-checks); no corpus Container Table row carries any of them.
> - **The header rows** as Container Index rows of key type 7, and the split percentage, are read on 26100.9444 and
>   26100.8115. The header's field meanings, the end-position array, the raw-unit rule, the verify-first order and the
>   per-unit checksum type are read on 26100.8115 (`MakeNextHeader`, `CompressContainerBufferWithSoftware`,

Now:

>   read twice (Windows 11 24H2, with Windows 10 1803 cross-checks); no corpus Container Table row carries any of them.
> - **The header rows** as Container Index rows of key type 7, and the split percentage, are read in two updates of
>   Windows 11 24H2. The header's field meanings, the end-position array, the raw-unit rule, the verify-first order and the
>   per-unit checksum type are read on Windows 11 24H2 (`MakeNextHeader`, `CompressContainerBufferWithSoftware`,

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - **The journaling opcodes**: `0x27` (`RedoSetDefaultCompressionParameters`, 26100 and Insider builds) for the policy,
>   and `0x1a` for header-row inserts, whose writer `InsertContainerCompressionHeaders` names it on 26100.9818 and
>   Insider 29683.

Now:

> - **The journaling opcodes**: `0x27` (`RedoSetDefaultCompressionParameters`, Windows 11 24H2 and the first to fourth Insider builds) for the policy,
>   and `0x1a` for header-row inserts, whose writer `InsertContainerCompressionHeaders` names it on Windows 11 24H2 and
>   on the third Insider build.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

## concepts/copy_on_write.md

Was:

> In the driver (read on 26100.8115), the new clusters are taken when a changed page is pinned for writing:

Now:

> In the driver (read on Windows 11 24H2), the new clusters are taken when a changed page is pinned for writing:

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> ```c
> // MsUpdateDataWithRoot (refs.sys 26100.8115) — thin dispatcher into the virtual table method
> void MsUpdateDataWithRoot(CmsTransactionContext *arg1, CmsBPlusTable *arg2, ...)
> {
>     if (*([arg2] (u64) + 0x10) == CmsBPlusTable::UpdateDataWithRoot)
>         CmsBPlusTable::UpdateDataWithRoot(arg2,arg1,arg3,arg4,arg5,arg6);
>     else
>         (**([arg2] (u64) + 0x10))(arg2);
> }
> ```

Now:

> ```text
> MsUpdateDataWithRoot (Windows 11 24H2)
>     call the table's own UpdateDataWithRoot      # a virtual method; for a B+-tree: CmsBPlusTable::UpdateDataWithRoot

Also kept in: driver_register.md (the build each excerpt was taken from).

---

Was:

> ```c
> // CmsBPlusTable::UpdateDataWithRoot (refs.sys 26100.8115, excerpt)
> v4 = AllocateUndo(this,arg1,0xc,v7,arg3,arg4, ...);   // undo record, in memory
> if (v4 == 0) { v3 = -0x3fffff66; goto LAB_exit; }             // no undo record: return, page unchanged
> v3 = CmsTransactionContext::AddRedoRecord(arg1,this,4, ...);    // redo record (skipped for an unlogged table)
> FormatUndoRecord(this,arg1,v4,0,v9,arg3,arg4);       // the undo record keeps the old bytes
> memcpy(v9 + arg4,arg2,arg3);                             // the new bytes go into the pinned page

Now:

> CmsBPlusTable::UpdateDataWithRoot (excerpt)
>     undo = AllocateUndo(...)                     # an undo record, in memory
>     if there is none: return an error            # the page is not changed
>     AddRedoRecord(transaction, table, 4, ...)    # the redo record (none for an unlogged table)
>     FormatUndoRecord(undo, the old bytes)        # the undo record keeps the old bytes
>     copy the new bytes into the pinned page, at the offset given

Also kept in: driver_register.md (the build each excerpt was taken from).

---

Was:

> The allocate-new step is in the driver (refs.sys 26100.8115): a page pinned for writing gets new clusters

Now:

> The allocate-new step is in the driver (Windows 11 24H2): a page pinned for writing gets new clusters

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> `MsUpdateDataWithRoot` was read on 17134.

Now:

> `MsUpdateDataWithRoot` was read on Windows 10 1803.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> undo pass (read on 17134, 26100.8115 to .9444 and Insider 29574). The survival states and the checkpoint-comparison

Now:

> undo pass (read on Windows 10 1803, Windows 11 24H2 and an Insider build). The survival states and the checkpoint-comparison

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The counts behind the text:
>
> - the two checkpoint copies decode to the same root list on 25 of the 26 volumes of the first blind audit;
> - the raw-byte differences between the copies, 11 to 15 bytes, were measured on 18 volumes (the allocator clock
>   differs by exactly 1 on all 18); the natural clock tie is on one "millions of actions" volume;
> - the `files --cow-before` series is 23 captures of one test volume, all read from checkpoint virtual clock 46 (the
>   other copy holds 45).
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: the source the text names, where it names one.

---

## concepts/deduplication.md

Was:

> - **bits 12:0 (`0x1FFF`)** — the count of references beyond the first, observed up to 758 in dedup scenarios; a

Now:

> - **bits 12:0 (`0x1FFF`)** — the count of references beyond the first, observed in the hundreds in dedup scenarios; a

Kept only here.

---

Was:

>   count of 1 or more is the driver's sharing test (`IsRangeSharedOrCompacted`). Block-clone pairs read 1 and
>   triples 2.

Now:

>   count of 1 or more is the driver's sharing test (`IsRangeSharedOrCompacted`). Block-clone pairs read 1 and
>   triples 2 on almost every cluster measured.

Kept only here.

---

Was:

> The two flag meanings are one reading of the driver. Where they appear is measured: over the 2,752 Block Refcount rows
> of the 47 corpus volumes that have any, bit 15 is set on 62,233 entries and bit 14 on 181, all on the three volumes
> whose checkpoint carries the dedup flag (0x010), never both on one entry; every bit-14 entry has a count of 0, and the
> largest count is 758.

Now:

> The two flag meanings are one reading of the driver. Where they appear is measured: only on volumes whose checkpoint carries the dedup flag (0x010),
> never both on one entry; every bit-14 entry has a count of 0.

Kept only here.

---

Was:

> stream-run updates (26100.8115), and neither `RefsLinkFileToSelf` (hard links) nor the snapshot path calls it. The
> v3.4 driver also carries a paired `DecrementRefcount`; 26100.8115 has none: `IncrementRefcount` and the undo path both

Now:

> stream-run updates (Windows 11 24H2), and neither `RefsLinkFileToSelf` (hard links) nor the snapshot path calls it. The
> v3.4 driver also carries a paired `DecrementRefcount`; Windows 11 24H2 has none: `IncrementRefcount` and the undo path both

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - The v3.14 redo log has a refcount opcode the 17134 (v3.4) driver lacks: `0x28` =

Now:

> - The v3.14 redo log has a refcount opcode the Windows 10 1803 (v3.4) driver lacks: `0x28` =

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   for schema `0xe0b0`); the counts are changed by `IncrementRefcount` / `DecrementRefcount` on 17134 and by
>   `IncrementRefcount` / `AdjustRefcount` on 26100.8115; the v3.14 redo path adds

Now:

>   for schema `0xe0b0`); the counts are changed by `IncrementRefcount` / `DecrementRefcount` on Windows 10 1803 and by
>   `IncrementRefcount` / `AdjustRefcount` on Windows 11 24H2; the v3.14 redo path adds

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - **The layout** is decoded on disk: the 16-byte key, the two value forms (the 2,080-byte (`0x820`) long form, 2,724
>   rows, and the 32-byte compact form, 28 rows on three volumes), the `TotalRefCount = Σ(entry & 0x1FFF)` invariant at
>   value+0x18 (2,724 of 2,724 long rows), the `u16[1024]` array at 0x1C..0x81B, and the positions of the bit fields,
>   over the 47 corpus volumes whose table has rows.

Now:

> - **The layout** is decoded on disk: the 16-byte key, the two value forms (the 2,080-byte (`0x820`) long form and the 32-byte compact
>   form), the `TotalRefCount = Σ(entry & 0x1FFF)` invariant at value+0x18 (on every long row), the `u16[1024]` array
>   at 0x1C..0x81B, and the positions of the bit fields, over every test volume whose table has rows.

Kept only here.

---

Was:

>   — is read in the driver (26100.8115; the mask again on 26100.9444) and measured on one populated volume: block-clone
>   pairs read 1 and triples 2 on 2,239 of 2,257 clusters, the hard-linked file 0 on 24 of 24. The two flag meanings

Now:

>   — is read in the driver (Windows 11 24H2; the mask read twice) and measured on one populated volume: block-clone
>   pairs read 1 and triples 2 on almost every cluster measured, and a hard-linked file 0. The two flag meanings

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   26100.8115 and 26100.9444); the composite `0x07b2` is measured on the dedup-enabled volumes only.
> - **The dedup index's** `MSB+`-like pages are 70 on one corpus volume and 768 on another; `extract` equals those
>   clusters on 838 of 838.

Now:

>   Windows 11 24H2); the composite `0x07b2` is measured on the dedup-enabled volumes only.
> - **The dedup index's** `MSB+`-like pages are measured on two volumes, and `extract` gives those clusters' bytes
>   as stored.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

## concepts/deletion_recovery.md

Was:

> object then depends on a gate (the Windows 11 driver, refs.sys 26100 and Insider):

Now:

> object then depends on a gate (the Windows 11 24H2 driver; the first Insider build the same):

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   B+-tree node-slack scan over the **live pages only** (the pages the tree walk already reads). It recovers the
>   common in-tree deletions in seconds on a small volume and in minutes on a large one (209 s on the 60 GiB Windows
>   Insider boot volume of the corpus).

Now:

>   B+-tree node-slack scan over the **live pages only** (the pages the tree walk already reads), and reads every live
>   file's extent map once to say where a deleted file's clusters are now. It recovers the common in-tree deletions;
>   on a large volume it takes minutes.

Kept only here.

---

Was:

> | `deleted` (default), `--trash`, `--no-slack`, `--orphans`, `--search`, `--csv`/`--json` | **Fast** — seconds on small volumes; 209 s on the 60 GiB Insider boot volume | Only pages the tree walk already touches |

Now:

> | `--trash`, `--no-slack`, `--orphans`, `--search`, `--csv`/`--json`, `--rows` | **Fast** | Only pages the tree walk already touches |
> | `deleted` (default) | **Moderate** | The pages the tree walk touches, and every live file's extent map once |

Kept only here.

---

Was:

> | `--full`, `--scan-pages` | **Slow**, with the volume's size — measured on this project's host: at most 6.4 s on the 101 ReFS volumes up to 8 GiB measured, 134 s and 250 s on the two 60 GiB ones, **25.5 min on a 2 TiB volume** (about 1.44 GB/s); about 3.2 h projected for 15 TiB | Every cluster on the volume, looking for orphan `MSB+` pages |

Now:

> | `--full`, `--scan-pages` | **Slow**, with the volume's size and its number of directories (each directory's root page is checked) — measured on this project's host: seconds on volumes up to 8 GiB, about 9 min of processing besides the reading on a 60 GiB Windows system volume with tens of thousands of directories, **25.5 min on a mostly empty 2 TiB volume** (about 1.44 GB/s); about 3.2 h projected for 15 TiB | Every cluster on the volume, looking for orphan `MSB+` pages |

Kept only here.

---

Was:

> (+0x20) and the self-descriptor's LCN (measured on 18 volumes). (This limit is canonical on

Now:

> (+0x20) and the self-descriptor's LCN. (This limit is canonical on

Kept only here.

---

Was:

> 266 transactions, of the extent-backed files that had been modified, **about half still had their old
> data fully intact**, roughly **6%** of old clusters carried a Block Refcount count of 2 or more, and
> about **62%** of old metadata pages remained valid (the table is in the Evidence section).

Now:

> a few hundred transactions, of the extent-backed files that had been modified, **about half still had their old
> data fully intact**, a small share of old clusters carried a Block Refcount count of 2 or more, and
> **~60 %** of old metadata pages remained valid (the table is kept in the project's records).

Kept only here.

---

Was:

> is essentially 100% dense, while a worked volume falls to roughly 55–79%. Here ReFS has a forensic advantage over

Now:

> is essentially 100% dense, while a worked volume falls well below it. Here ReFS has a forensic advantage over

Kept only here.

---

Was:

> the 26100 and Insider drivers, which keep the OID counter on the volume, do not reuse an object ID, so an OID edge

Now:

> the Windows 11 24H2 drivers and the first three Insider builds, which keep the OID counter on the volume, do not reuse an object ID, so an OID edge

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> identity the row records decides; a name and a creation time are a candidate only — measured on 13 corpus volumes, and
> the journal link of embedded rows checked against the public sample's workload log with 0 contradictions); the

Now:

> identity the row records decides; a name and a creation time are a candidate only — measured on test volumes, and
> the journal link of embedded rows checked against the public sample's workload log with 0 contradictions); the

Kept only here.

---

Was:

> slack). The survival metrics and recovery categories are RD on a 266-transaction gap analysis. OID monotonicity,
> no-reuse, and the 55–79% worked-volume density are RD. The `$R`/`$I` structure (the 188-byte inline `$I` is one

Now:

> slack). The survival metrics and recovery categories are RD on a gap analysis over a few hundred transactions. OID
> monotonicity, no-reuse, and the density of worked volumes (between ~55 % and 80 % in our tests) are RD. The `$R`/`$I` structure (the 188-byte inline `$I` is one

Kept only here.

---

Was:

> The counts behind the text:
>
> - the checkpoint copies decode to the same root list on 25 of the 26 volumes of the first blind audit;
> - on the public sample, 137 of the 1,630 rows `deleted --full` prints sit in a page of a directory under a top folder
>   that never held that name; 571 of the 636 embedded remnants with a `LastUsn` point to a record of the same name, and
>   64 of those name another FileRef than the page's owner would give;
> - 359 remnants on 13 corpus volumes carry a live file's name and creation time and another object's identity;
> - the Version words: on 124 corpus images, 101,362 of the 132,352 entries whose file is live are copies of the
>   current entry;
> - a size of 0 with an exact-cover map: 554 remnant rows on the two captures of the Insider system volume (`winsider`,
>   `winsiderv2`), the live file's map on 173 of the still-present ones;
> - a live file's map: of the 48,729 such maps on 124 corpus images, 33,024 are the live file's clusters at the same
>   offsets, 1,114 lie in other live files' extents, 601 in none and 152 are mixed; the carve plan refuses the other
>   13,838;
> - the gap analysis (one 2 GiB volume, a window of 266 transactions):
>
> | Metric | Value |
> |--------|-------|
> | Modified user objects | 39 |
> | Modified system objects | 7 |
> | Extent-backed files analysed | 18 |
> | Files with old data fully intact | 9/18 (50%) |
> | Old clusters with a Block Refcount count `>= 2` | 76/1,181 (6.4%) |
> | Old metadata pages still valid | 13/21 (61.9%) |
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: the source the text names, where it names one.

---

## concepts/driver_architecture.md

Was:

> `refs.sys` binary across three builds (Win10 17134 for v3.4, Win11 26100.8115 for v3.14, Insider 29574) and reports

Now:

> `refs.sys` binaries of Windows 10 1803 (v3.4), Windows 11 24H2 (v3.14) and the first Insider build, and reports

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The driver grows from 3,959 functions in v3.4 (17134) to 5,818 in v3.14 (26100.8115), about 47 % more, and the
> Insider build 29574 has 6,430.

Now:

> The driver grows from 3,959 functions in v3.4 (Windows 10 1803) to 5,818 in v3.14 (Windows 11 24H2), about 47 % more, and
> an Insider build has 6,430.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> Almost every function carries its own name from Microsoft's symbol file: 3,723 of the 17134 functions and 5,519 of
> the 26100.8115 ones; the rest are unnamed (`FUN_*`, about 5 % on both) or thunks. The names quoted on this site are

Now:

> Almost every function carries its own name from Microsoft's symbol file: 3,723 of the Windows 10 1803 functions and 5,519 of
> the Windows 11 24H2 ones; the rest are unnamed (`FUN_*`, about 5 % on both) or thunks. The names quoted on this site are

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> `ntoskrnl.exe` (core kernel services) and `HAL.dll` (one performance-counter call). The 26100.8115 driver imports 566
> (+36%) from seven libraries — adding five (26100.9444: 567; Insider 29574 and 29683: 564 and 572, from six) — and each
> addition maps to a specific new capability, read from its callers on 26100.9444:

Now:

> `ntoskrnl.exe` (core kernel services) and `HAL.dll` (one performance-counter call). The Windows 11 24H2 drivers import 566 or
> 567, by update (+36%), from seven libraries — adding five (564 and 572, from six, in the first and third Insider builds) — and each
> addition maps to a specific new capability, read from its callers on Windows 11 24H2:

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> `cng.sys`/`CmsBCrypt`. The embedded SymCrypt library (153 functions) is in the Insider builds read (29574, 29659,
> 29683) and in no 17134 or 26100 build read: on 29574 it computes the volume attestation's HMAC-SHA256 of checkpoint and

Now:

> `cng.sys`/`CmsBCrypt`. The embedded SymCrypt library (153 functions) is in the first, second and third Insider
> builds and not in Windows 10 1803 or Windows 11 24H2: in them it computes the volume attestation's HMAC-SHA256 of checkpoint and

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> Counted in the project's function catalogue (17134: 3,929 functions; 26100.8115: 5,787), the growth includes new

Now:

> Counted in the project's function catalogue (Windows 10 1803: 3,929 functions; Windows 11 24H2: 5,787), the growth includes new

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> | Code (rule) | 17134 | 26100.8115 |

Now:

> | Code (rule) | Windows 10 1803 | Windows 11 24H2 |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> Per-class counts also move when classes are merged or renamed: `CmsCrc32` and `CmsCrc64` (96 functions on 17134) are
> gone on 26100.8115, where `CmsChecksum` does their work, and `CmsAllocator` (1 → 106) took over `CmsGlobalAllocator`
> and `CmsAllocatorBase` (85 on 17134). So the counts show where named code is, not how much an on-disk structure

Now:

> Per-class counts also move when classes are merged or renamed: `CmsCrc32` and `CmsCrc64` (96 functions on Windows 10 1803) are
> gone on Windows 11 24H2, where `CmsChecksum` does their work, and `CmsAllocator` (1 → 106) took over `CmsGlobalAllocator`
> and `CmsAllocatorBase` (85 on Windows 10 1803). So the counts show where named code is, not how much an on-disk structure

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> counts per class for **Win10 v3.4 (17134) / Win11 v3.14 (26100.8115) / Insider (29574)**; every class name, method

Now:

> counts per class for **Windows 10 1803 (v3.4) / Windows 11 24H2 (v3.14) / an Insider build**; every class name, method

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> | VBR checksum algorithm selector | VBR + 0x2A | Metadata checksum type | read only when the volume flags carry 0x40 (0x0002 = CRC64, 0x0004 = SHA-256); without 0x40 the volume uses CRC64; 17134 never reads it |

Now:

> | VBR checksum algorithm selector | VBR + 0x2A | Metadata checksum type | read only when the volume flags carry 0x40 (0x0002 = CRC64, 0x0004 = SHA-256); without 0x40 the volume uses CRC64; Windows 10 1803 never reads it |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> path of refs.sys 26100.9444 assigns them (`refsutil fixboot` rewrites both), and they kept their values across the two

Now:

> path of Windows 11 24H2 assigns them (`refsutil fixboot` rewrites both), and they kept their values across the two

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> | Boot-volume support | ~50+ functions | Lets ReFS host the system volume — the first bootable ReFS (the test corpus holds the C: drive of an Insider 29574 machine). |
> | Volume attestation | `CmsVolumeAttestation` (40 methods, **0 in 26100.8115**) | Binds the volume identity to a TPM-backed measurement to detect offline tampering (`Attest*` methods). |

Now:

> | Boot-volume support | ~50+ functions | Lets ReFS host the system volume — the first bootable ReFS (a test volume is the C: drive of a machine that runs an Insider build). |
> | Volume attestation | `CmsVolumeAttestation` (40 methods, **0 in Windows 11 24H2**) | Binds the volume identity to a TPM-backed measurement to detect offline tampering (`Attest*` methods). |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - `CmsRollbackProtection` (NVRAM checkpoint-clock rollback detection) is present in **26100.8115 (14 methods)** and
>   Insider (13);
> - `CmsVolumeHeatEngine` is in **26100.8115 (24)** and Insider (20).

Now:

> - `CmsRollbackProtection` (NVRAM checkpoint-clock rollback detection) is present in **Windows 11 24H2 (14 methods)** and
>   the first Insider build (13);
> - `CmsVolumeHeatEngine` is in **Windows 11 24H2 (24)** and the first Insider build (20).

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

## concepts/driver_evolution.md

Was:

> For every Windows 11 26100 build read, the changes are servicing work and the on-disk format is untouched. The
> Insider builds change how a few records are written (below).

Now:

> Across the Windows 11 24H2 updates, the changes are servicing work and the on-disk format is untouched. The first to
> fourth Insider builds change how a few records are written (below).

Also kept in: driver_register.md and DRIVER_BUILD_MATRIX.md (the builds and the update each change came with).

---

Was:

> ## What changed, build to build
>
> ### 26100.8115 to 26100.8521
>
> Small. An access-violation fix arrived behind a flag named for fuzzing, and two earlier feature flags were
> **graduated** — the flag was removed and the behaviour became unconditional. The two functions that changed
> most are the ones that find a starting node in a tree and the one that deallocates ranges.
>
> ### 26100.8521 to 26100.8972
>
> The largest step: 69 functions changed size, against 6 in the previous step. Almost all of it is
> internal tidying. Two changes are easy to misread, so they are stated precisely here.
>
> **`RefsUpgradeVolume` did not disappear — it was folded into the function that called it.** It had exactly
> one caller; in the newer build that caller absorbed it and grew by roughly 250 lines. Volume upgrade works
> exactly as before. A diff that only lists added and removed names reports this as a removed capability,
> which would be wrong.
>
> **A predicate was renamed, and the new name is more accurate.** What the older build called
> "does this stream have checksums" the newer one calls "does this stream use copy-on-write". The code is
> identical — same field, same callers — so nothing about behaviour changed; Microsoft corrected the name.
> The field it reads means *uses copy-on-write*.
>
> Three other functions were renamed, one of them from a DES key-blob comparison to an AES one (`EfsSameDesKeyBlob`
> → `EfsSameAesKeyBlob`). Two flags covering trash-table work graduated.
>
> ### 26100.8972 to 26100.9444
>
> Small, with one item of substance: a **security fix in the memory-mapped read path**. A new range check
> validates that an offset is non-negative, does not run past the end, and that offset plus length lands
> exactly on the end. It is reached from one function and sits behind a servicing flag. Separately, several
> encryption functions grew; that work is unrelated to the fix.
>
> ### 26100.9444 to 26100.9549
>
> No code change: the functions are the same.
>
> ### 26100.9549 to 26100.9711
>
> A **mount policy for external disks**: a setting of the system (not of the volume) makes the driver warn about, or
> refuse to mount, a ReFS volume on a USB, 1394 or removable disk; it writes nothing to the volume. Input validation was
> added for schemas and for the `$EFS` stream. Everything this site documents is unchanged.
>
> ### 26100.9711 to 26100.9818
>
> A **merge on deletion is paced** (behind a servicing flag): when the log is full, the merge that releases a deleted
> tree's references is retried later instead of failing. The compression library was updated.
>
> The functions behind this site's statements are the same in both builds, compared as decompiled code and as
> instructions, apart from the two merge functions above and the jump-table addresses of one directory function.
>
> ### 26100.9818 to 26100.9974
>
> Microsoft has not published the symbols of this build, so it was compared with .9818 by its machine code: every
> function is the same apart from moved addresses, except one changed function and the two new functions of a new
> feature flag. Behind that flag, the creation of a table set and of its first stream runs as one action, completed or
> undone together. Nothing on disk changes.
>
> ### Insider 29574 to 29659 to 29683
>
> The Insider line is rebuilt widely between these builds, so each statement was read in each build rather than
> compared. The choice of the checkpoint copy, the two clocks a log record carries, the checks made when the log is
> opened, the checkpoint's flag bits, the hard-link switch and the boot sector's tests are those of 29574.
>
> What changed:
>
> - **29683 logs a table deletion with record number 0x2D**, where every earlier build read uses 0x0F; its replay is the
>   same, and 26100, 29574 and 29659 refuse a 0x2D record.
> - 29659 and 29683 no longer read record 0x16's value (26100.9818 and 29574 read it as a range and do not use it).
> - 29659 and 29683 read a log record's object id from its key when they decide whether to replay it, and no longer
>   replay a record of the table {0, 0x100} without testing its log position.
>
> See [MLog](../structures/mlog.md).
>

Now:

> ## What changed between the builds read
>
> Across the Windows 11 24H2 updates, the changes are servicing work, and nothing on disk changed:
>
> - **fixes behind servicing flags**: a range check in the memory-mapped read path (a security fix: an offset must be
>   non-negative, must not run past the end, and offset plus length must land exactly on the end), an access-violation
>   fix; and input validation was added for schemas and for the `$EFS` stream;
> - **feature flags graduated** (the flag removed, the behaviour unconditional), and a new flag under which the creation
>   of a table set and of its first stream runs as one action, completed or undone together (read from machine code:
>   that update's symbols are not published);
> - **a mount policy for external disks**: a setting of the system, not of the volume, makes the driver warn about, or
>   refuse to mount, a ReFS volume on a USB, 1394 or removable disk; it writes nothing to the volume;
> - **a paced merge on deletion**: when the log is full, the merge that releases a deleted tree's references is retried
>   later instead of failing; the compression library was updated;
> - **renames that change no behaviour**. One update renamed "does this stream have checksums" to "does this stream use
>   copy-on-write": the code is identical, and the field it reads means *uses copy-on-write*.
>   `EfsSameDesKeyBlob` became `EfsSameAesKeyBlob`. `RefsUpgradeVolume` did not disappear: it was folded into its one
>   caller, and volume upgrade works as before -- a diff that lists only added and removed names would report a removed
>   capability, which would be wrong.
>
> The first to fourth Insider builds (development builds, which may change) are rebuilt widely from one to the next, so
> each statement was read in each build it names. The two clocks a log record carries are the same in the first to
> fourth; the choice of the checkpoint copy, the checks made when the log is opened, the checkpoint's flag bits, the
> hard-link switch and the boot sector's tests are the same in the first, second and third. What changed:
>
> - **the third and fourth Insider builds log a table deletion with record number 0x2D**, where Windows 11
>   24H2 and the first and second Insider builds use 0x0F; their replay is the same, and those builds refuse a 0x2D record;
> - the second, third and fourth Insider builds no longer read record 0x16's value (Windows 11 24H2 and the first Insider build read it
>   as a range and do not use it); the second and third also read a log record's object id from its key when they decide
>   whether to replay it, and no longer replay a record of the table {0, 0x100} without testing its log position.
>
> Which update each change came with is kept in the project's records (`analysis/site_values.md` in the repository).
>
> See [MLog](../structures/mlog.md).
>

Also kept in: driver_register.md and DRIVER_BUILD_MATRIX.md (the builds and the update each change came with).

---

Was:

> - **The driver's version** — which build of `refs.sys` is doing the reading. A preview driver (Insider 29574)
>   reports a *maximum supported version* of **3.15**.

Now:

> - **The driver's version** — which build of `refs.sys` is doing the reading. The first Insider build
>   (a preview driver) reports a *maximum supported version* of **3.15**, and the first, second and third accept a
>   volume version of 3.15 at mount.

Also kept in: driver_register.md and DRIVER_BUILD_MATRIX.md (the builds and the update each change came with).

---

Was:

> **No volume of the corpus is formatted 3.15: 3.15 is the highest format the Insider 29574 driver reports it can write, not the format of any volume here.**

Now:

> **3.15 is a driver version (the first Insider build reports it; the first, second and third accept it at mount), not
> the format of any volume measured.**

Also kept in: errata E96; master F.4b.

---

Was:

> Nothing on disk changed across the Windows 11 26100 builds. Every structure this site documents is identical in all
> of them, among them:

Now:

> Nothing on disk changed across the Windows 11 24H2 updates. Every structure this site documents is identical in
> each of them, among them:

Also kept in: driver_register.md and DRIVER_BUILD_MATRIX.md (the builds and the update each change came with).

---

Was:

> Insider build wrote can hold what no released build writes: Insider checkpoint records carry an attestation area
> ([Checkpoint](../structures/chkp.md)), and a log written by 29683 records a table deletion as 0x2D.

Now:

> Insider build wrote can hold what Windows 11 24H2 does not write: Insider checkpoint records carry an attestation area
> ([Checkpoint](../structures/chkp.md)), and a log written by the third or fourth Insider build records a table deletion as 0x2D.

Also kept in: driver_register.md and DRIVER_BUILD_MATRIX.md (the builds and the update each change came with).

---

Was:

> | `RefsConvertToNonResident` | **residency** — inline → extents | v3.14-era only; **absent from win10 17134** | — |

Now:

> | `RefsConvertToNonResident` | **residency** — inline → extents | v3.14-era only; **absent from Windows 10 1803** | — |

Also kept in: driver_register.md and DRIVER_BUILD_MATRIX.md (the builds and the update each change came with).

---

Was:

> | `RefsTelemetryUnsupportedADS` | none — reports the 128 KiB **named-stream** cap | win10 17134 | — |

Now:

> | `RefsTelemetryUnsupportedADS` | none — reports the 128 KiB **named-stream** cap | Windows 10 1803 | — |

Also kept in: driver_register.md and DRIVER_BUILD_MATRIX.md (the builds and the update each change came with).

---

Was:

> **No rename, move or link function is in it**: none of those function bodies contains a call, on win11 26100 or win10
> 17134, by a scan control-tested against six known callers. Nor is `RefsChangeResidentStreamIntegrity`: a stream

Now:

> **No rename, move or link function is in it**: none of those function bodies contains a call, in Windows 11 24H2 or
> Windows 10 1803, by a scan control-tested against six known callers. Nor is `RefsChangeResidentStreamIntegrity`: a stream

Also kept in: driver_register.md and DRIVER_BUILD_MATRIX.md (the builds and the update each change came with).

---

Was:

> `RefsMoveFile` (win11 26100 @`1400e9500`, 277 lines) calls `MsReparentChildTable`, `RefsCreateFileId2`,

Now:

> `RefsMoveFile` (Windows 11 24H2, 277 lines) calls `MsReparentChildTable`, `RefsCreateFileId2`,

Also kept in: driver_register.md and DRIVER_BUILD_MATRIX.md (the builds and the update each change came with).

---

Was:

> - **Static:** `refs.sys` win10 17134 (v3.4), win11 26100 and 26100.8521 (v3.14), Insider 29574. The caller set is
>   taken from every call site in the v3.14 decompilation (re-listed on 26100.8115), and the absence scan was
>   control-tested against six known callers. The set-allocation and set-end-of-file conversions test the size set
>   against 0x800 on format 3.11+ (26100.8115).
> - **On disk:** 79 distinct volumes. The controlled witnesses are a before/after cross-directory move, a hard-linked
>   300-byte pair whose two names resolve to one backing, and a lab volume with three arms of 512- and 1,500-byte
>   files: integrity enabled after the write (inline), created under integrity (extents, a full cluster) and a control
>   (inline). The snapshot and encryption witnesses are file populations rather than controlled pairs.
> - **The counts behind the text:** the rename, move and link function bodies scanned are 17 on win11 26100 and 18 on
>   win10 17134, 0 with a call; on the v3.4 volume upgraded to v3.14, 0 of 262 pre-existing files changed residency; 44
>   of the 86 sub-2 KiB extent-backed main streams on format 3.11+ volumes have no identified trigger; a move without
>   hard-link support kept the record embedded on 8 volumes.
>

Now:

> - **Static:** `refs.sys` of Windows 10 1803 (v3.4), of Windows 11 24H2 (v3.14) and of an Insider build. The caller set
>   is taken from every call site in the v3.14 decompilation (listed again on a second update), and the absence scan
>   was control-tested against six known callers. The set-allocation and set-end-of-file conversions test the size set
>   against 0x800 on format 3.11+.
> - **On disk:** the test volumes. The controlled witnesses are a before/after cross-directory move, a hard-linked
>   300-byte pair whose two names resolve to one backing, and a lab volume with three arms of 512- and 1,500-byte
>   files: integrity enabled after the write (inline), created under integrity (extents, a full cluster) and a control
>   (inline). The snapshot and encryption witnesses are file populations rather than controlled pairs.
>
> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: driver_register.md and DRIVER_BUILD_MATRIX.md (the builds and the update each change came with).

---

## concepts/file_ids.md

Was:

>   is made and when one is removed, each with that link's parent and name (read on 26100.8115). Read in USN order,

Now:

>   is made and when one is removed, each with that link's parent and name (read on Windows 11 24H2). Read in USN order,

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> resolution entry, with no decrement and no free-list) and confirmed on disk across 3,661 file references in three
> journal-rich images, with no reference ever created after being deleted.

Now:

> resolution entry, with no decrement and no free-list) and confirmed on disk across the file references of the
> journal-rich images measured, with no reference ever created after being deleted.

Kept only here.

---

Was:

> at creation. On disk, 1,858 real cross-directory moves across nine v3.14 volumes left the FileRef's home and
> ordinal halves unchanged in every case, while the `ParentFileReferenceNumber` changed each time; a moved

Now:

> at creation. On disk, every real cross-directory move measured on v3.14 volumes left the FileRef's home and
> ordinal halves unchanged, while the `ParentFileReferenceNumber` changed each time; a moved

Kept only here.

---

Was:

> The counts behind the text: 1,858 real cross-directory moves on nine volumes, the home half and the ordinal changed in
> 0; without hard-link support, 409 moved records on 8 volumes (the lab volume among them), each with one forwarding
> entry; on the public sample, 539 decided `IsMoved` rows agree with the workload logs (91 moves, 252 hard links made,
> 144 / 52 directories in / outside their creation directory); 8 of the 38 corpus journals were created again.
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: the source the text names, where it names one.

---

## concepts/forensic_analysis_workflow.md

Was:

> jump as in NTFS; the corpus's Insider 29574 boot volume holds `00 00 00` too.

Now:

> jump as in NTFS; the Insider boot volume measured holds `00 00 00` too.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> boot-sector flags (`+0x2C`) carry 0x20 (`InitializeVcbFromBootSector` / `RefsHardlinksSupported`, 26100.9444 and
> .8115; 17134 has no such switch). That format-time bit is set on every corpus volume formatted at 3.7 or later (but

Now:

> boot-sector flags (`+0x2C`) carry 0x20 (`InitializeVcbFromBootSector` / `RefsHardlinksSupported`, read in Windows 11
> 24H2; Windows 10 1803 has no such switch). That format-time bit is set on every corpus volume formatted at 3.7 or later (but

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   v3.4 driver (17134) dispatches a 29-value opcode range (0x00–0x1C), the 26100 drivers a 44-value range
>   (0x00–0x2B), and the Insider builds read up to 0x2C or 0x2D — so the parser must pick the table by version before

Now:

>   v3.4 driver (Windows 10 1803) dispatches a 29-value opcode range (0x00–0x1C), the Windows 11 24H2 drivers a 44-value range
>   (0x00–0x2B), the first and second Insider builds up to 0x2C and the third and fourth up to 0x2D — so the parser must pick the table by version before

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   (0x20, 0x40) of the flags at 0x2C, and CHKP flag 0x0080, confirmed across the corpus; the hard-link switch read in the driver (twice on 26100.9444,
>   once on 26100.8115) and measured on 115 volumes.

Now:

>   (0x20, 0x40) of the flags at 0x2C, and CHKP flag 0x0080, confirmed across the corpus; the hard-link switch read in the driver (three readings, in two updates of
>   Windows 11 24H2) and measured on disk.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - **Checkpoint-differential limitation** (disk): the two CHKP copies decode to identical 13-root lists on
>   clean/corrupted/busy/pre-salvage images and on 25 of the 26 blind-audit volumes; their bytes still differ (18
>   volumes byte-compared).

Now:

> - **Checkpoint-differential limitation** (disk): the two CHKP copies decode to identical 13-root lists on
>   nearly every volume measured; their bytes still differ.

Kept only here.

---

Was:

>   `TrashCleanerWorkItemMethod` (26100.8115, .9444, .9549, .9711 and Insider 29574; 17134 reparents through

Now:

>   `TrashCleanerWorkItemMethod` (Windows 11 24H2 and an Insider build; Windows 10 1803 reparents through

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   each VCN across the streams reconstructs prior bytes byte-for-byte (8 of 8 current files and 20 of 20 prior
>   versions of a lab family, against the generator's specification).

Now:

>   each VCN across the streams reconstructs prior bytes byte-for-byte (every current file and prior
>   version of a lab family, against the generator's specification).

Kept only here.

---

Was:

>   contiguous ranges 0x00–0x1C (29 values) on 17134 and 0x00–0x2B (44 values) on 26100; Insider 29574 / 29659 up to
>   0x2C, Insider 29683 up to 0x2D (a table deletion).

Now:

>   contiguous ranges 0x00–0x1C (29 values) on Windows 10 1803 and 0x00–0x2B (44 values) on Windows 11 24H2; the first and second
>   Insider builds up to 0x2C, the third and fourth up to 0x2D (a table deletion).

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>
> The count behind the text: the checkpoint copies decode to the same root list on 25 of the 26 volumes of the first blind audit.
>

Now:

>
> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Kept only here.

---

## concepts/hard_links.md

Was:

>   count. Over the backings measured it reads greater than 1 on **most of them (about 94 %)**, and it equals
>   the number of size-matched names for that `(home, file_id, size)` on **nearly every one (more than 99.8 %)**.

Now:

>   count. Over the backings measured it reads greater than 1 on **most of them**, and it equals
>   the number of size-matched names for that `(home, ordinal, size)` on **nearly every one**.

Kept only here.

---

Was:

> * on the few residual backings (under 0.2 %) it reads 2 while only one name matches the backing's size: a name's

Now:

> * on the few residual backings it reads 2 while only one name matches the backing's size: a name's

Kept only here.

---

Was:

> Across the corpus this affects **about 0.2 % of the index-entry names** (ReFS 3.7 through 3.14), and both

Now:

> On the volumes measured this affects **a small fraction of the index-entry names** (ReFS 3.7 through 3.14), and both

Kept only here.

---

Was:

> | Driver support routines | absent from the 17134 driver | present in the 26100 and Insider drivers (`RefsLinkFileToSelf`, etc.) |

Now:

> | Driver support routines | absent from the Windows 10 1803 driver | present in the Windows 11 24H2 drivers and the first to fourth Insider builds (`RefsLinkFileToSelf`, etc.) |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> (`InitializeVcbFromBootSector` / `RefsHardlinksSupported`, read on 26100.9444 and .8115; 17134 has no such

Now:

> (`InitializeVcbFromBootSector` / `RefsHardlinksSupported`, read on Windows 11 24H2; Windows 10 1803 has no such

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> `RefsRemoveOrphanedHardlinkBackPointer`, and by `RefsSetRenameInfo`; read on 26100.9818, the writer present on
> 26100.8115, .9444 and Insider 29574, 29683, absent from 17134). `RefsComputeStandardInformationFromFcb` builds a

Now:

> `RefsRemoveOrphanedHardlinkBackPointer`, and by `RefsSetRenameInfo`; read in Windows 11 24H2, the writer present in
> the first to fourth Insider builds too and absent from Windows 10 1803). `RefsComputeStandardInformationFromFcb` builds a

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> `fsutil` counts them. In name rows `$SI+0x70` is never above 1 (329,120 of 329,120 rows); in backings it is above 1
> on 101,252 of 107,525. The size-matched resolution was validated by an independent oracle reading each name's

Now:

> `fsutil` counts them. In name rows `$SI+0x70` was never above 1 on the volumes measured; in backings it is above 1
> on most rows. The size-matched resolution was validated by an independent oracle reading each name's

Kept only here.

---

Was:

> The driver explains it (`RefsUpdateFileDupInfo`, read on 26100.8115 and .9444): the file's own record takes a new

Now:

> The driver explains it (`RefsUpdateFileDupInfo`, read on Windows 11 24H2): the file's own record takes a new

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The counts behind the text:
>
> - `$SI+0x70` reads 1 on 329,120 of 329,120 embedded rows over 141 image files (some are copies of one volume);
> - over 107,525 backings on 78 image files it reads greater than 1 on 101,252 (94.2 %; `{2: 91,337, 3: 6,489,
>   4: 2,793, …}`) and equals the number of size-matched names on 107,355 of 107,525 (99.84 %); the 170 residual
>   backings (0.16 %) read 2 with one surviving name;
> - the `fsutil hardlink` ground truth (4 / 2 / 1) is on `win11refs2gtargeted`;
> - the cached size differs from the backing's on 190 of 83,176 index-entry names; the two examples cache 239,973
>   bytes for a 97,673-byte object and 293,302 for a 479,429-byte one;
> - 16,191 split-record rows (over all 117 image paths; 16,164 of 81,760 over 79 distinct volumes) keep their data
>   inline in the backing, all on format 3.11 or later.
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: the source the text names, where it names one.

---

## concepts/integrity_streams.md

Was:

> trace (bit 4 of entry byte +0x0F; 26100.9444).

Now:

> trace (bit 4 of entry byte +0x0F; Windows 11 24H2).

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The counts behind the text:
>
> - the inline CRCs: 391 of 391 elements match on two v3.14 volumes (249 and 142), and 3,929 of 3,929 clusters on a
>   v3.4 volume (257 files verify the same way on a second v3.4 volume); no inline element on the SHA-256, 64 KiB
>   and integrity-off control volumes;
> - the runs without CRC slots: 204 of 209 integrity files (69,960 clusters) and 214 of 259 (25,338 clusters) on the
>   two integrity volumes measured;
> - the `$SI+0x24` check is on a volume with 264 integrity files (and 38 integrity directories), the bit set on 0;
> - where a file records its integrity, over every file of the 124 corpus volumes: a file whose data is in extents
>   records it in its table's descriptor (+0x16 = 1 on 4,034 of the 4,037 files with the integrity attribute), a file
>   whose data is inline in its `$DATA` value (+0x3A = 1 on the other 3, and 0 on every inline file without the
>   attribute);
> - the Integrity State Table: one whole-volume row on 83 of 85 volumes, three rows on two large v3.4 volumes.
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: the source the text names, where it names one.

---

## concepts/ntfs_comparison.md

Was:

> and the containers instead, and standard Windows APIs (including `fsutil`) do not expose them (`refsutil compression
> /q` does). [Compression](compression.md) decodes the parameter record and the algorithm numbers (LZ4 / ZSTD / LZ4QAT
> on the 26100 drivers; 17134 numbers other codecs).

Now:

> and the containers instead; `refsutil compression /q` reports them (whether other Windows tools do was not examined
> here). [Compression](compression.md) decodes the parameter record and the algorithm numbers (LZ4 / ZSTD / LZ4QAT
> on the Windows 11 24H2 drivers; Windows 10 1803 numbers other codecs).

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The figures show one file on two volumes of the test corpus that the same workload wrote: an NTFS volume
> (`win11ntfstestmftecmd`) and a ReFS volume (`win11refstestmftecmd`, a public sample). Its Created, Modified and

Now:

> The figures show one file on two volumes that the same workload wrote: an NTFS volume and a ReFS volume
> (the public sample `win11refstestmftecmd`). Its Created, Modified and

Kept only here.

---

Was:

> DASD placeholder for raw volume I/O). These are backward-compatibility wrappers: a 26100 driver creates them

Now:

> DASD placeholder for raw volume I/O). These are backward-compatibility wrappers: a Windows 11 24H2 driver creates them

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> and later volumes do not hold them (what creates them on a volume formatted by 17134 is not read); the standalone OIDs they reference

Now:

> and later volumes do not hold them (what creates them on a volume formatted by Windows 10 1803 is not read); the standalone OIDs they reference

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   on v3.4 / 17134, ~39 on v3.14 / 26100).

Now:

>   on v3.4 / Windows 10 1803, ~39 on v3.14 / Windows 11 24H2).

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - The NTFS side is measured on the corpus's two NTFS volumes (`win11ntfstestmftecmd`, `win11ntfs`) with a minimal
>   reader: MFT records of 1,024 bytes, each with valid update-sequence fixups (1,567 and 786 records); MFT entry 9 is
>   `$Secure`, with the `$SDS` stream and the `$SDH` / `$SII` indexes; a user file's record could hold at most 716 to
>   721 bytes of data inline; the journal's 9,088 records are all `USN_RECORD_V2`, each with a 64-bit reference (a
>   48-bit record number and a 16-bit sequence); 225 and 132 in-use records carry a sequence number above 1 (an NTFS

Now:

> - The NTFS side is measured on two NTFS volumes with a minimal
>   reader: MFT records of 1,024 bytes, each with valid update-sequence fixups; MFT entry 9 is
>   `$Secure`, with the `$SDS` stream and the `$SDH` / `$SII` indexes; a user file's record held up to at least 716 bytes
>   of data inline (716 and 721 on the two volumes); the journal's records are all `USN_RECORD_V2`, each with a 64-bit reference (a
>   48-bit record number and a 16-bit sequence); hundreds of in-use records carry a sequence number above 1 (an NTFS

Kept only here.

---

## concepts/object_ids.md

Was:

> OIDs come from a single monotonic counter (at `CmsObjectTable+0x18` on the 26100 builds), atomically incremented on
> each allocation. It never hands out a value below one already in use. The Windows 11 (26100) and Insider drivers store
> it in the Object Table's root at each checkpoint and reload it at mount; the Windows 10 1803 driver re-derives it at

Now:

> OIDs come from a single monotonic counter (at `CmsObjectTable+0x18` on Windows 11 24H2), atomically incremented on
> each allocation. It never hands out a value below one already in use. The Windows 11 24H2 drivers and the first three
> Insider builds store it in the Object Table's root at each checkpoint and reload it at mount; the Windows 10 1803 driver re-derives it at

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> OIDs are **64-bit, issued above every live one, and not reused after deletion** on the volumes the Windows 11 (26100)
> and Insider drivers write — this no-reuse property is what makes them forensically valuable. The exception is a volume the

Now:

> OIDs are **64-bit, issued above every live one, and not reused after deletion** on the volumes the Windows 11 24H2
> drivers and the first three Insider builds write — this no-reuse property is what makes them forensically valuable. The exception is a volume the

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> corpus's two NTFS volumes 225 and 132 in-use records carry a sequence number above 1, the system files among them,

Now:

> two NTFS volumes measured hundreds of in-use records carry a sequence number above 1, the system files among them,

Kept only here.

---

Was:

>   sits and how it is guarded — the 17134 driver (v3.4) increments it under a guarded mutex in `MsAllocateObjectId`,
>   while the 26100 and Insider builds use a lock-free atomic increment in `CmsObjectTable::GenerateIdentifier` — but

Now:

>   sits and how it is guarded — the Windows 10 1803 driver (v3.4) increments it under a guarded mutex in `MsAllocateObjectId`,
>   while the Windows 11 24H2 drivers and the first Insider build use a lock-free atomic increment in `CmsObjectTable::GenerateIdentifier` — but

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> so user OIDs start at 0x701 (26100.9444), and `RefsIsSystemObjectId` returns true for

Now:

> so user OIDs start at 0x701 (Windows 11 24H2), and `RefsIsSystemObjectId` returns true for

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> `CmsObjectTable+0x18`, atomically incremented, stored in the Object Table's root and reloaded at mount on the 26100 and
> Insider builds and re-derived at each mount on 17134 — and confirmed on the raw-disk corpus as OID density (~100% on fresh volumes; roughly 55–79% across the worked volumes measured)

Now:

> `CmsObjectTable+0x18`, atomically incremented, stored in the Object Table's root and reloaded at mount on Windows 11 24H2 and
> the first three Insider builds and re-derived at each mount on Windows 10 1803 — and confirmed on the raw-disk corpus as OID density (~100 % on fresh volumes, between ~55 % and 80 % on the worked volumes in our tests)

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The 17134-mutex vs 26100/Insider lock-free allocation difference is from the decompiled driver. That a directory

Now:

> The Windows 10 1803-mutex vs Windows 11 24H2 / first-Insider-build lock-free allocation difference is from the decompiled driver. That a directory

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> untouched) and on 15 volumes where the highest value equals the checkpoint's own log position.

Now:

> untouched) and on the clean volumes measured, where the highest value equals the checkpoint's own log position (a volume
> that was not dismounted can carry higher values).

Kept only here.

---

## concepts/oid_allocation.md

Was:

> counter: the 26100 and Insider drivers keep it on the volume, the Windows 10 1803 driver re-derives it at

Now:

> counter: the Windows 11 24H2 drivers and the first three Insider builds keep it on the volume, the Windows 10 1803 driver re-derives it at

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> 26100.9444) the driver clamps the counter so it can never sit below `0x700`. The constant is hardcoded; the routine

Now:

> Windows 11 24H2) the driver clamps the counter so it can never sit below `0x700`. The constant is hardcoded; the routine

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> ```c
> // MsSetMinimumNewObjectId (refs.sys 26100.9444, excerpt)
> tmp_40 = 0x700; // minimum value
> ...                                        // only when the counter is below 0x700:
> v1[+0x10] (u64) = 0;         // high half of the 128-bit counter
> v1[+0x18] (u64) = 0x700;     // low half: counter = 0x700
> v1[+0x20] (u8) = 1;         // mark dirty

Now:

> ```text
> MsSetMinimumNewObjectId (Windows 11 24H2), at mount
>     if counter < 0x700:                 # the 128-bit counter: high half at +0x10, low half at +0x18
>         counter.high = 0
>         counter.low  = 0x700
>         dirty = 1                       # +0x20

Also kept in: driver_register.md (the build each excerpt was taken from).

---

Was:

> The removed row is gone from the live tree, and the Windows 11 (26100) and Insider drivers do not issue its OID

Now:

> The removed row is gone from the live tree, and the Windows 11 24H2 drivers and the first three Insider builds do not issue its OID

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> **The Windows 11 (26100) and Insider drivers store the counter.** `GenerateIdentifier` marks the Object Table dirty

Now:

> **The Windows 11 24H2 drivers and the first three Insider builds store the counter.** `GenerateIdentifier` marks the Object Table dirty

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> volume's +0xD34 on 26100.9444). The counter therefore survives a remount even when the directories holding the

Now:

> volume's +0xD34 on Windows 11 24H2). The counter therefore survives a remount even when the directories holding the

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> above every directory it re-creates (read on 26100.9444). One exception: a volume upgraded from ReFS 3.4 holds no stored counter until its

Now:

> above every directory it re-creates (read on Windows 11 24H2). One exception: a volume upgraded from ReFS 3.4 holds no stored counter until its

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> **The Windows 10 1803 driver (17134) does not.** It writes no counter to the table's root data. At each mount its counter

Now:

> **The Windows 10 1803 driver does not.** It writes no counter to the table's root data. At each mount its counter

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> the highest surviving directory are then counted too (on one corpus volume, 1,509 OIDs above its largest live one).

Now:

> the highest surviving directory are then counted too (on one test volume, over a thousand OIDs above its largest live one).

Kept only here.

---

Was:

> Density is **100% on fresh volumes** (near-definitional) and, on the worked volumes measured, fell into roughly a
> **55–79%** band (an observed range over the — largely v3.14 — corpus, not a fixed constant) — so a volume showing
> density well under 100% has a deletion (or failed-creation) history even when no deleted records survive in any

Now:

> Density is **100% on fresh volumes** (near-definitional) and between ~55 % and 80 % on the worked volumes in our tests (the figure
> varies by volume) — so a volume showing
> density well under 100% has a deletion (or failed-creation) history even when no deleted records survive in any

Kept only here.

---

Was:

> 4. Density gives an estimate, not an exact count. On the corpus's 3.4, 3.7 and 3.9 volumes a long run of sequential
>    deletions at the high end is masked, because the high-water mark is only the largest *surviving or logged* key; on 3.10 and later the stored

Now:

> 4. Density gives an estimate, not an exact count. On 3.4, 3.7 and 3.9 volumes a long run of sequential
>    deletions at the high end is masked, because the high-water mark is only the largest *surviving or logged* key; on 3.10 and later the stored

Kept only here.

---

Was:

> | Reused after deletion | **Yes** (sequence number bumps) | **No** on volumes the 26100 / Insider drivers write (stored counter), except once on a volume upgraded from 3.4; the Windows 10 1803 driver can re-issue the OIDs above the largest live one after a remount |

Now:

> | Reused after deletion | **Yes** (sequence number bumps) | **No** on volumes the Windows 11 24H2 drivers and the first three Insider builds write (stored counter), except once on a volume upgraded from 3.4; the Windows 10 1803 driver can re-issue the OIDs above the largest live one after a remount |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> Verified in the driver builds where it was read (17134, 26100.8115, 26100.9444, Insider 29574) and on the raw-disk

Now:

> Verified in the driver builds where it was read (Windows 10 1803, Windows 11 24H2, an Insider build) and on the raw-disk

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> (`CmsObjectTable::GenerateIdentifier` on the 26100 and Insider builds, `MsAllocateObjectId` under a guarded mutex on
> 17134), and a `DeleteIdentifier` that removes the row and never decrements the counter. The 0x700/0x600 split is the
> `RefsIsSystemObjectId` predicate. The counter location is build-specific (`+0x40` of the 17134 structure, `+0x18` of
> `CmsObjectTable` on the 26100 builds), but the mechanism is not.

Now:

> (`CmsObjectTable::GenerateIdentifier` on Windows 11 24H2 and the first three Insider builds, `MsAllocateObjectId` under a guarded mutex on
> Windows 10 1803), and a `DeleteIdentifier` that removes the row and never decrements the counter. The 0x700/0x600 split is the
> `RefsIsSystemObjectId` predicate. The counter location is build-specific (`+0x40` of the Windows 10 1803 structure, `+0x18` of
> `CmsObjectTable` on Windows 11 24H2), but the mechanism is not.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> OID monotonicity, the gaps, and the **100%** fresh / **55–79%** worked density figures are raw-disk decoded across
> the corpus; the four published samples' outputs hold no OID 0x700 and 40 to 2,316 occurrences of 0x701. That a failed
> creation leaves a gap is read in the driver (26100.9444), not measured.

Now:

> OID monotonicity, the gaps, and the density figures (100 % fresh, between ~55 % and 80 % worked, in our tests) are raw-disk decoded across
> the test volumes; the four published samples' outputs hold no OID 0x700 and 40 to 2,316 occurrences of 0x701. That a failed
> creation leaves a gap is read in the driver (Windows 11 24H2), not measured.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> How the counter is kept across mounts is read in the driver on every build with symbols (stored and reloaded by the
> 26100 and Insider builds, re-derived at each mount by 17134) and measured on the 124 ReFS volumes of the corpus: the
> stored counter is in both copies of the Object Table root on every volume of 3.10 and later, equal to the largest OID
> on 99 and above it on 13, and zero on the 12 volumes of 3.4, 3.7 and 3.9; in the change journals of the 42 corpus
> images that have one, no directory OID is created again after its deletion (13,907 deleted directories, counted per image). A re-issued

Now:

> How the counter is kept across mounts is read in the driver on Windows 10 1803, Windows 11 24H2 and the first three
> Insider builds (stored and reloaded by Windows 11 24H2 and those Insider builds, re-derived at each mount by Windows
> 10 1803) and measured on the test volumes: the
> stored counter is in both copies of the Object Table root on every volume of 3.10 and later, equal to the largest OID
> or above it, and zero on 3.4, 3.7 and 3.9; in the change journals measured, no directory OID is created again after its
> deletion. A re-issued

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

## concepts/placement_and_residency.md

Was:

>   move or a hard link splits the record. A rename within the same directory does not. The 26100 and Insider drivers can
>   also split a record on their POSIX-delete and rename-replace paths.

Now:

>   move or a hard link splits the record. A rename within the same directory does not. The Windows 11 24H2 drivers and the first
>   Insider build can also split a record on their POSIX-delete and rename-replace paths.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> **Can a hard-linked file have its bytes inline?** Yes: see `index_data_269514.bin` above. On the corpus's 3.14
> volumes (no format from 3.11 to 3.13 is held) about one split file row in five does, a share that varies by volume;

Now:

> **Can a hard-linked file have its bytes inline?** Yes: see `index_data_269514.bin` above. On 3.14
> volumes (the test images include no format from 3.11 to 3.13) a minority of split file rows do, varying by volume;

Kept only here.

---

Was:

>   2,048 bytes (read in 26100.8115; not tested on disk). `RefsSetAllocationInfo` and `RefsSetEndOfFileInfo` convert
>   only on format 3.11 and later and from 0x800 bytes (26100.8115). The 128 KiB branch is the named-stream limit; the 17134 driver
>   reaches it through `RefsTelemetryUnsupportedADS` and has no `RefsConvertToNonResident` (no 3.7 to 3.10 driver is
>   held). `RefsConvertToNonResident` accepts types 0x80 and 0xB0; its callers in the 26100 and Insider builds are the
>   list above; no rename, move or link function calls it, and no driver read has a `ConvertToResident`.

Now:

>   2,048 bytes (read in Windows 11 24H2; not tested on disk). `RefsSetAllocationInfo` and `RefsSetEndOfFileInfo` convert
>   only on format 3.11 and later and from 0x800 bytes (Windows 11 24H2). The 128 KiB branch is the named-stream limit; the Windows 10 1803 driver
>   reaches it through `RefsTelemetryUnsupportedADS` and has no `RefsConvertToNonResident` (the 3.7 to 3.10 drivers are
>   held but were not read for it). `RefsConvertToNonResident` accepts types 0x80 and 0xB0; its callers in Windows 11 24H2 and the first Insider build are
>   the list above; no rename, move or link function calls it, and none of Windows 10 1803, Windows 11 21H2 to 24H2 and
>   the first to fourth Insider builds has a `ConvertToResident`.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - Embedded (key_flags 0x01) file rows, over 79 distinct volumes: in extents on all 3,153 (3.4), 442 (3.7), 701 (3.9)
>   and 250 (3.10), none inline; on 3.14, 34,272 of 421,109 in extents, by volume from 0 % (`win11refsmini`, 0 of 9)
>   and 30 % (`winsider`, 14,353 of 47,909) to 96 % (`lab314_64k` and `lab314_4kn`, 611 of 635).
> - Split rows keeping their data inline: 16,164 of 81,760 over 79 distinct volumes (16,191 of 83,485 over all 117 image
>   paths), 14,580 of them on one real Windows volume (`winsider`); the count includes 0-byte records whose `$DATA` is
>   the inline form.
> - The audited 2 TB volume: 51 of 51 key_flags-0x02 file rows explained by a move or a hard link (49 moved, 2
>   hard-linked). The split's driver paths: `RefsLinkFileToSelf`'s callers `RefsSetLinkInfo`, `RefsSetRenameInfo`,
>   `RefsPosixDeleteLink` and `RefsRemoveSupersededTarget` (26100.8115, .9549 and Insider 29574).
> - A controlled move session over a whole volume: of 9,521 files present before and after, 5 changed placement (2 in
>   the same directory, 3 relocated to a new parent) and 0 changed residency; the moved file's `$DATA` record was

Now:

> - Embedded (key_flags 0x01) file rows: in extents on every row of 3.4 to 3.10, none inline; on 3.14 a minority in
>   extents, the share varying widely by volume (from 0 % to 96 %).
> - Split rows keeping their data inline: a minority (~20 %), most of them on a real Windows installation's volume (~90 %); 0-byte
>   records whose `$DATA` is the inline form count among them.
> - On an audited 2 TB volume every key_flags-0x02 file row is explained by a move or a hard link. The split's driver paths: `RefsLinkFileToSelf`'s callers `RefsSetLinkInfo`, `RefsSetRenameInfo`,
>   `RefsPosixDeleteLink` and `RefsRemoveSupersededTarget` (Windows 11 24H2 and an Insider build).
> - A controlled move session over a whole volume: of the files present before and after, a handful changed placement
>   (in the same directory or relocated to a new parent) and none changed data residency; the moved file's `$DATA` record was

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - The upgraded volume: 0 of 262 pre-existing files changed residency; its one inline file is one of three names that

Now:

> - The upgraded volume: no pre-existing file changed residency; its one inline file is one of three names that

Kept only here.

---

Was:

>   read in the driver and not yet witnessed on a volume of that format); the one-way change (the 0-byte pair). On `win11refs8g`
>   (2026-07-05): 161 of 161 extent-backed ADS rebuilt byte-exact, over a 2 KB to 2 MB size sweep and multi-ADS files.

Now:

>   read in the driver and not yet witnessed on a volume of that format); the one-way change (the 0-byte pair). On a lab volume
>   every extent-backed ADS rebuilt byte-exact, over a 2 KB to 2 MB size sweep and multi-ADS files.

Kept only here.

---

Was:

> - Bit 0x1000 at `val+0x02`, over the 8,353 marker-form `0xB0` rows of 57 images (8,238 named streams and 115
>   stream-snapshot rows): set on the 844 that are not inline (729 extent-backed streams and the 115 snapshot rows),
>   clear on the 7,509 that are (7,505 inline, 4 empty). The field at `val+0x38` is the checksum-type selector, not a

Now:

> - Bit 0x1000 at `val+0x02`, over the marker-form `0xB0` rows measured (named streams and stream-snapshot rows): set
>   on every row that is not inline (extent-backed streams and snapshot rows), clear on every inline row. The field at `val+0x38` is the checksum-type selector, not a

Kept only here.

---

Was:

> - The placement and residency census behind the observed combinations covers 79 distinct volumes (507,433 file name
>   rows): embedded with inline, extents, empty, snapshot-shared or unallocated data, and split with inline, extents or

Now:

> - The placement and residency census behind the observed combinations covers the test volumes' file name rows: embedded with inline, extents, empty, snapshot-shared or unallocated data, and split with inline, extents or

Kept only here.

---

## concepts/redundancy.md

Was:

> and on the hand-edited volumes at the version, the Extended GUID and the flags (counts in Evidence).

Now:

> and on the hand-edited volumes at the version, the Extended GUID and the flags.

Kept only here.

---

Was:

> (17134 calls `ChooseCheckpointRecord` there; the 26100 and Insider builds compare inline). Each slot carries the

Now:

> (Windows 10 1803 calls `ChooseCheckpointRecord` there; Windows 11 24H2 and the first Insider build compare inline). Each slot carries the

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - on the 26100 builds a first pass also rejects a copy whose root 0xC, 7 or 8 fails to read or verify (Insider
>   29574, 29659 and 29683: only a read error rejects; 17134 makes no root check); only when neither copy passes does

Now:

> - on Windows 11 24H2 a first pass also rejects a copy whose root 0xC, 7 or 8 fails to read or verify (the
>   first, second and third Insider builds: only a read error rejects; Windows 10 1803 makes no root check); only when neither copy passes does

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The copy choice is read on 17134, 26100.8115 to .9974 and Insider 29574, and also on Insider 29659 and 29683.

Now:

> The copy choice is read in Windows 10 1803, Windows 11 24H2 and the first, second and third Insider builds.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   format is rewritten upward the next time the volume is mounted, and the boot sector's own checksum is
>   recomputed with it. The correction writes **both** copies — the backup first, then the primary — so a

Now:

>   format is rewritten upward the next time the volume is mounted (read in the driver, and seen only on images taken
>   after such a mount: no image from before one was held), and the boot sector's own checksum is recomputed with it. The correction writes **both** copies — the backup first, then the primary — so a

Kept only here.

---

Was:

> The counts behind the text:
>
> - the boot-sector copies differ on 10 of 117 ReFS volumes: on the three upgraded volumes at the checksum and the
>   version only, and on seven hand-edited volumes at the version, the Extended GUID and the flags; the backup sits at
>   (T−1) × bytes per sector on all 117;
> - the downward-version correction rests on the driver reading and on post-mount captures only (the corpus holds no
>   pre-mount image of such an edit);
> - the checkpoint copies decode to the same root list on 25 of the 26 volumes of the first blind audit;
> - a superblock copy rebuilt from any copy that passes equals every other passing copy on 694 of 694 pairs on 117
>   volumes, and every copy's self-descriptor is at `+0xD0` and starts with its own LCN on 351 of 351.
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: the source the text names, where it names one.

---

## concepts/snapshots_versioning.md

Was:

> - **No snapshot-count limit was found** in the snapshot-creation code read (26100.9444). A file with N snapshots carries

Now:

> - **No snapshot-count limit was found** in the snapshot-creation code read (Windows 11 24H2). A file with N snapshots carries

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The stream-snapshot code is in the 26100 and Insider drivers read and not in the 3.4 driver (17134); no 3.7 to 3.10
> driver is held, so the first driver with it is not known; snapshot entries are seen only on 3.14 volumes of the corpus. v3.4 volumes have no

Now:

> The stream-snapshot code is in the Windows 11 24H2 drivers and the first Insider build and not in the 3.4 driver (Windows 10 1803); the 3.7 to 3.10
> drivers are held but were not read for it, so the first driver with it is not known; snapshot entries are seen only on 3.14 volumes of the corpus. v3.4 volumes have no

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> `CmsBlockRefcount::Initialize`; `DecrementRefcount` is the v3.4 symbol. The v3.14 builds expose only
> `IncrementRefcount`; on 26100.8115 a count is lowered by a decrement operation of the refcount cache's update

Now:

> `CmsBlockRefcount::Initialize`; `DecrementRefcount` is the v3.4 symbol. Windows 11 24H2 and the first Insider build expose only
> `IncrementRefcount`; on Windows 11 24H2 a count is lowered by a decrement operation of the refcount cache's update

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The counts behind the text: the two allocation fields differ on 39 of the 54 stream records with snapshots
> measured; the ground truth is 8 of 8 current files and 20 of 20 prior versions of one lab file family against the
> generator's specification, the lab volumes' snapshot files against the operator's hashes, and a 3,202,036-byte
> version in 8 extents.
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: the source the text names, where it names one.

---

Was:

> `RefsStreamSnapshotManagement` (**refs.sys 10.0.26100.8115, `1400c3cfc`**) is the FSCTL entry point, and

Now:

> `RefsStreamSnapshotManagement` (**Windows 11 24H2, `1400c3cfc`**) is the FSCTL entry point, and

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

## concepts/tiering.md

Was:

> driver decide this (26100.9444):

Now:

> driver decide this (Windows 11 24H2):

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> This page reads the mechanism from the driver: the corpus holds no volume known to sit on tiered storage. The engine's table on the
> volume holds I/O metrics on 96 of the 112 corpus volumes of format 3.10 and later and is empty on the other 16.

Now:

> This page reads the mechanism from the driver: the corpus holds no volume known to sit on tiered storage. The engine's table on the
> volume holds I/O metrics on most volumes of format 3.10 and later, and can be empty.

Kept only here.

---

Was:

> [three-tier driver dispatch](architecture.md#three-tier-irp-dispatch)). Read on 26100.9444, with the same callers on
> 26100.9818 and Insider 29574 / 29683:

Now:

> [three-tier driver dispatch](architecture.md#three-tier-irp-dispatch)). Read in Windows 11 24H2, with the same callers in
> the first three Insider builds:

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> (eleven fill-percentage buckets); no `CmsVolumeAnalyzer` function reads the heat engine (26100.9444).

Now:

> (eleven fill-percentage buckets); no `CmsVolumeAnalyzer` function reads the heat engine (Windows 11 24H2).

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> | `CmsVolumeHeatEngine` class in driver | v3.14 (Win11 26100) and Insider; absent from 17134 | driver class |

Now:

> | `CmsVolumeHeatEngine` class in driver | the v3.10 era: in the Windows 11 23H2 driver, in 24H2 and the first three Insider builds; absent from Windows 10 1803, Windows 11 21H2 and 22H2 | driver class |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> `CmsVolumeHeatEngine` class); 26100.8115 has 83 such functions. The
> `CmsVolumeHeatEngine` class is present on both v3.14 (Win11) and Insider — it is *not* an Insider-only subsystem.

Now:

> `CmsVolumeHeatEngine` class); Windows 11 24H2 has 83 such functions. The
> `CmsVolumeHeatEngine` class is present on both Windows 11 24H2 and the first Insider build — it is *not* an
> Insider-only subsystem.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> [heat engine table](../structures/system_oids.md#heat-engine-table-oid-0x30) (OID 0x30), which holds generations on
> 96 of the 112 corpus volumes of 3.10 and later; `refsanalysis oid30` lists them,
> and forefst does not parse them.

Now:

> [heat engine table](../structures/heat_engine_table.md) (OID 0x30), which holds generations on
> most volumes of 3.10 and later; `forefst.py <image> structure heat` lists them, and no other command reads
> them.

Kept only here.

---

Was:

> - **The mechanism** is read in the driver's code (26100.9444; the same callers on 26100.9818 and Insider 29574 /
>   29683): `TrackIo` in `PinContainerRange`, the three heat lists enabled by `CmsVolume::Start`, `BuildHeatLists` called

Now:

> - **The mechanism** is read in the driver's code (Windows 11 24H2; the same callers in
>   the first three Insider builds): `TrackIo` in `PinContainerRange`, the three heat lists enabled by `CmsVolume::Start`, `BuildHeatLists` called

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   their names: 2 on 17134, 83 on 26100.8115 (the function catalogue).
> - **The on-disk binding** is confirmed in `CmsVolumeHeatEngine::Initialize` (26100.8115 and Insider), which loads the

Now:

>   their names: 2 on Windows 10 1803, 83 on Windows 11 24H2 (the function catalogue).
> - **The on-disk binding** is confirmed in `CmsVolumeHeatEngine::Initialize` (Windows 11 24H2 and the first three Insider builds), which loads the

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   registered in the Schema Table, and the schema of OID 0x30, which holds 4 to 24,222 rows on 96 of the 112 corpus
>   volumes of 3.10 and later and none on the other 16.

Now:

>   registered in the Schema Table, and the schema of OID 0x30, which holds rows on most volumes
>   of 3.10 and later and none on some.

Kept only here.

---

## concepts/timestomp_detection.md

Was:

>   Windows Server Insider system drive, 957 updates set a file's Created and 2,275 set Modified or Accessed back, by

Now:

>   Windows Server Insider system drive, hundreds of updates set a file's Created and thousands its Modified or Accessed back, by

Kept only here.

---

Was:

> Modified times (145 of the 157 such files on a 30-image sweep). The lab's zip extraction (.NET)

Now:

> Modified times (most such files in a sweep of the test volumes). The lab's zip extraction (.NET)

Kept only here.

---

Was:

> and every other signal is in the copy set that gives INFO (the enumeration is in the Evidence section).

Now:

> and every other signal is in the copy set that gives INFO (the enumeration is kept in the project's records).

Kept only here.

---

Was:

> Base rates over the corpus, measured in a single pass. Read them as lower bounds, not as the rates of a typical volume: the corpus is
> mostly small purpose-built lab images.

Now:

> How often each signal fires on the test volumes, measured over every file. The rates differ by volume kind, so they are
> given apart: the lab-built test volumes, and the two captures of our one real Windows installation (the second taken
> months after the first). Read them as orders of magnitude, not as the rates of a typical volume.

Kept only here.

---

Was:

> | Signal | Base rate (about) | Tier contribution |
> |---|---|---|
> | `PRE_FORMAT` | 23 % | INFO |
> | `CHANGE_LATE` | 22 % | MEDIUM only *without* `PRE_FORMAT` |
> | `CREATE_GT_MODIFY` | 1 % | INFO |
> | `ROUND_TIMESTAMPS` | 0.04 % | never lifts a tier |
> | `HARDLINK_MACB_MISMATCH` | 0.04 % | **HIGH** |

Now:

> | Signal | Lab volumes (our tests) | Real installation, two captures (our tests) | Tier contribution |
> |---|---|---|---|
> | `PRE_FORMAT` | ~1 % | ~93 % and ~45 % | INFO |
> | `CHANGE_LATE` | ~1 % | ~93 % and ~91 % | MEDIUM only *without* `PRE_FORMAT` |
> | `CREATE_GT_MODIFY` | ~1 % | ~4 % and ~5 % | INFO |
> | `ROUND_TIMESTAMPS` | < 0.1 % | ~0.1 % | never lifts a tier |
> | `HARDLINK_MACB_MISMATCH` | < 0.1 % | < 0.1 % | **HIGH** |

Kept only here.

---

Was:

> The split by volume kind is the reason the tiers are shaped this way. On the corpus's one **real Windows
> installation** the copy signature fires on **nearly every file (about 95 %)**, because installing an operating
> system produces it, against **about 2 %** across the lab-built volumes. With the tiers above, the reviewable set on
> that volume is **a few hundred HIGH and a few hundred MEDIUM**, rather than more than a hundred thousand rows all
> claiming the same thing.

Now:

> The split by volume kind is the reason the tiers are shaped this way. On the real installation the copy signature
> fires on **~95 % of the files**, because installing an operating system produces it, against ~2 % of the files on the
> lab-built test volumes. With the tiers above, the reviewable set of the first capture is **a few hundred HIGH and a few
> hundred MEDIUM**, rather than more than a hundred thousand rows all claiming the same thing.
>
> `CHANGE_LATE` without `PRE_FORMAT` (MEDIUM) occurs only on the real installation in our tests. On the first capture its
> files are ones whose access control, name or hard links changed more than a day after the installation wrote them; the
> change journal holds that operation, at the file's change time, for nearly all of them. On the second capture it covers
> about half of the files: one servicing operation changed them within a few minutes, across the component store, and
> the journal had already overwritten its records. A MEDIUM row on a real installation is therefore read with the other
> files changed in the same minutes, and with the journal while it still covers that time.

Kept only here.

---

Was:

> (26100.9444), `RefsMoveFile` writes the directory child-creation ordinal, and `RefsSetBasicInfo` honours an explicit

Now:

> (Windows 11 24H2), `RefsMoveFile` writes the directory child-creation ordinal, and `RefsSetBasicInfo` honours an explicit

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The counts behind the text:
>
> - the controlled pair is `labA_image1` / `labA_image2`;
> - on the real Windows installation (120,617 files) the copy signature alone covers 95.4 % of the files, and 95.7 %
>   carry at least one signal; the back-dating lab volume's generator log records 74 timestamp-setting actions per
>   replay;
> - the base rates, over 96 images and 521,060 files (2026-09-06): `PRE_FORMAT` 22.67 %, `CHANGE_LATE` 22.32 %,
>   `CREATE_GT_MODIFY` 1.04 %, `ROUND_TIMESTAMPS` 0.04 %, `HARDLINK_MACB_MISMATCH` 0.04 %; the copy signature on
>   1.86 % of the files of the 95 lab-built volumes of the same pass;
> - the reviewable set on the real Windows installation: 324 HIGH and 336 MEDIUM (measured 2026-09-21), against roughly
>   115,000 rows under a tiering that treated the pair as corroboration;
> - the tier enumeration: of the 128 inputs the pipeline can build (5 signals × journal corroboration × hard-link
>   corroboration), `timestomp_verdict()` gives HIGH 111, MEDIUM 4, INFO 11, NONE 2 and LOW 0.
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: the source the text names, where it names one.

---

## concepts/transactions_crash_consistency.md

Was:

> row that holds them (26100.9444; see below).

Now:

> row that holds them (Windows 11 24H2; see below).

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> end of `Restart`; 26100.9444). An operation that reached the log after the last checkpoint is therefore *logged but

Now:

> end of `Restart`; Windows 11 24H2). An operation that reached the log after the last checkpoint is therefore *logged but

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   file's bytes (read on 26100.9444), and that record outlives the file's deletion until the log reuses its space. On a lab volume, three

Now:

>   file's bytes (read on Windows 11 24H2), and that record outlives the file's deletion until the log reuses its space. On a lab volume, three

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - **The opcode set grows with version.** The ReFS 3.4 driver (Windows 10 17134) dispatches 29 values
>   (0x00–0x1C); the Windows 11 driver (26100) dispatches 44 (0x00–0x2B), and the Insider builds read one or two
>   more (0x2C, which calls no handler, and on Insider 29683 0x2D, a table deletion). On both formats 0x12 and 0x15

Now:

> - **The opcode set grows with version.** The ReFS 3.4 driver (Windows 10 1803) dispatches 29 values
>   (0x00–0x1C); the Windows 11 driver (Windows 11 24H2) dispatches 44 (0x00–0x2B), and the first to fourth Insider builds
>   one or two more (0x2C, which calls no handler, and on the third and fourth also 0x2D, a table deletion). On both formats 0x12 and 0x15

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - **Routing boundary.** The logs of the corpus's 3.7, 3.9 and 3.10 volumes hold only values of the 3.14
>   table, 0x1F and 0x20 among them, which the 3.4 table does not have; forefst reads ReFS 3.7 and later with the

Now:

> - **Routing boundary.** The logs of the 3.7, 3.9 and 3.10 volumes measured hold only values of the 3.14
>   table, 0x1F and 0x20 among them, which the 3.4 table does not have; forefst reads ReFS 3.7 and later with the

Kept only here.

---

Was:

> The replay loop and the commit point are decoded from `CmsLogRedoQueue::RedoWorkRoutine` (refs.sys 26100.9444),

Now:

> The replay loop and the commit point are decoded from `CmsLogRedoQueue::RedoWorkRoutine` (Windows 11 24H2),

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The counts behind the text:
>
> - the merged-block framing: every block closes under its own `total_size` on `win11refsmini` (364 blocks) and
>   `lab314_main_step3_dirty` (75,695 blocks, chains of up to 15), and the last record of each block carries the commit
>   flag there and on three v3.4 volumes;
> - the checkpoint comparison: the two copies decode to the same root list on the images measured and on 25 of the 26
>   volumes of the first blind audit (on its foreign ReFS 3.4 volume five roots differ); the two clocks are equal on
>   one "millions of actions" volume (662 / 662);
> - the log-position check covered 117 corpus images, of which only `labFbeforereboot` is ahead; the same volume
>   after Windows recovered it (`labFafterreboot`) and before the lab (`labBeforeF`) come out equal;
> - the 3.7, 3.9 and 3.10 logs of the routing boundary are those of five volumes.
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: the source the text names, where it names one.

---

## concepts/version_detection.md

Was:

>   **0x48** — are written at format: no boot-sector write path of refs.sys 26100.9444 assigns them (`refsutil

Now:

>   **0x48** — are written at format: no boot-sector write path of Windows 11 24H2 assigns them (`refsutil

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>    outside that range does not mount. Insider builds (development builds; may change): the drivers read accept minor 15.
> 2. **VBR checksum-algorithm selector (0x2A)** — set at format time: no boot-sector write path of refs.sys 26100.9444

Now:

>    outside that range does not mount. The first, second and third Insider builds (development builds; may
>    change) accept minor 15.
> 2. **VBR checksum-algorithm selector (0x2A)** — set at format time: no boot-sector write path of Windows 11 24H2

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>    The 26100 and Insider drivers read it only when the flags at 0x2C carry 0x40, and otherwise use CRC64 whatever 0x2A
>    holds; 17134 never reads it. Because an upgrade leaves it as it was, it is a good discriminator of the original

Now:

>    The Windows 11 24H2 drivers and the first Insider build read it only when the flags at 0x2C carry 0x40, and otherwise use CRC64 whatever 0x2A
>    holds; Windows 10 1803 never reads it. Because an upgrade leaves it as it was, it is a good discriminator of the original

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The format a volume was created at also decides a capability, though not through the checkpoint flag: refs.sys 26100

Now:

> The format a volume was created at also decides a capability, though not through the checkpoint flag: Windows 11 24H2

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> `RefsHardlinksSupported`, read on 26100.9444 and .8115; 17134 has no such switch). On the corpus the bit is:

Now:

> `RefsHardlinksSupported`, read on Windows 11 24H2; Windows 10 1803 has no such switch). On the corpus the bit is:

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   is selected in `ReadLatestCheckpoint` (17134 calls `ChooseCheckpointRecord` there).

Now:

>   is selected in `ReadLatestCheckpoint` (Windows 10 1803 calls `ChooseCheckpointRecord` there).

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - **The CRC64 page references** of the volumes formatted at 3.4 to 3.9: all 156 root references of the 12 such
>   volumes in the corpus declare checksum type 2.

Now:

> - **The CRC64 page references** of the volumes formatted at 3.4 to 3.9: every root reference of those volumes
>   measured declares checksum type 2.

Kept only here.

---

## concepts/version_evolution.md

Was:

> | 3.14 | Insider (29574 and later) | Pre-release | Same format; boot volume, TPM attestation |

Now:

> | 3.14 | Windows Insider | Pre-release | Same format; boot volume, TPM attestation |

Also kept in: driver_register.md (the builds read).

---

Was:

> The `refs.sys` builds read for this reference are those of Windows 10 1803 (17134, format 3.4), eight builds of
> the Windows 11 26100 line (26100.8115 to 26100.9974, format 3.14) and three Insider builds (29574, 29659 and 29683). The
> formats 3.7, 3.9 and 3.10 are read on disk only: the drivers of their Windows releases are not held.

Now:

> The `refs.sys` builds read for this reference are those of Windows 10 1803 (format 3.4), several updates of
> Windows 11 24H2 (format 3.14) and the first to fourth Insider builds. The formats 3.7, 3.9 and 3.10 are read mostly on disk: the
> drivers of Windows 11 21H2, 22H2 and 23H2 were read for a few questions only.

Also kept in: driver_register.md (the builds read).

---

Was:

> | Rollback protection | `CmsRollbackProtection` — present in the 26100 and Insider drivers, absent from 17134 |

Now:

> | Rollback protection | `CmsRollbackProtection` — present in the Windows 11 24H2 drivers and the first Insider build, absent from Windows 10 1803 |

Also kept in: driver_register.md (the builds read).

---

Was:

> Windows Server Insider builds (29574 and later) can install on and boot from a ReFS volume, as Microsoft announced

Now:

> Windows Server Insider builds can install on and boot from a ReFS volume, as Microsoft announced

Also kept in: driver_register.md (the builds read).

---

Was:

> volume, the C: drive of a Windows Server Insider 29574 machine. The Insider drivers also add a volume attestation by
> TPM or certificate.

Now:

> volume, the C: drive of a machine that runs a Windows Server Insider build. The first to fourth Insider builds also add a volume
> attestation by TPM or certificate.

Also kept in: driver_register.md (the builds read).

---

Was:

> the first mount by a 26100 or Insider driver creates it (no 3.10 driver is held). It holds the heat engine's I/O metrics in 10-minute generations,

Now:

> the first mount by a Windows 11 24H2 driver or one of the first three Insider builds creates it (the Windows 11 23H2
> driver was not read for it). It holds the heat engine's I/O metrics in 10-minute generations,

Also kept in: driver_register.md (the builds read).

---

Was:

> | Virtual clock | its value before the mount | + the checkpoints written during the upgrade (41 and 35 on the two upgrades measured) |

Now:

> | Virtual clock | its value before the mount | + the checkpoints written during the upgrade (a few dozen on the upgrades measured) |

Kept only here.

---

Was:

> - no boot-sector write path of refs.sys 26100.9444 assigns 0x2A or 0x48 (`refsutil fixboot` rewrites both);

Now:

> - no boot-sector write path read in Windows 11 24H2 assigns 0x2A or 0x48 (`refsutil fixboot` rewrites both);

Also kept in: driver_register.md (the builds read).

---

Was:

> boot-sector flags (`+0x2C`) carry bit 0x20 (26100.9444 and .8115; 17134 has no such switch). On the corpus that format-time bit is set on every volume natively

Now:

> boot-sector flags (`+0x2C`) carry bit 0x20 (read in Windows 11 24H2; Windows 10 1803 has no such switch). On the corpus that format-time bit is set on every volume natively

Also kept in: driver_register.md (the builds read).

---

Was:

> - **The schema version-gating matrix** and the per-version entry counts are measured on disk: the v3.4 = 27 / v3.7 =
>   30 / v3.9 = 31 / v3.10 = 30 / v3.14 = 29 / Insider = 30 counts include the legacy 0x004 / 0x006 object-table schemas
>   (these counts are format-deterministic, but the v3.7/v3.9/v3.10 figures each rest on only 1–2 images).
> - **The heat engine table** (OID 0x30) as a v3.10+ marker is measured on disk (present on all 112 corpus volumes of
>   3.10 and later, absent on the 12 of 3.4–3.9) and read in the driver.

Now:

> - **The schema version-gating matrix** and the per-version entry counts are measured on disk: the per-version counts include the legacy 0x004 / 0x006 object-table schemas (the counts are format-deterministic, but
>   those of 3.7, 3.9 and 3.10 rest on few volumes).
> - **The heat engine table** (OID 0x30) as a v3.10+ marker is measured on disk (present on every volume of
>   3.10 and later measured, absent on 3.4–3.9) and read in the driver.

Kept only here.

---

Was:

>   26100 and Insider drivers and not in 17134; `CmsVolumeAttestation` is in the Insider driver only.

Now:

>   Windows 11 24H2 drivers and the first Insider build and not in Windows 10 1803; `CmsVolumeAttestation` is in the first
>   to fourth Insider builds and not in Windows 11 24H2.

Also kept in: driver_register.md (the builds read).

---

Was:

> - **The root offsets**: on the 12 corpus volumes formatted at 3.4, 3.7 or 3.9 (direct mode), all 156 root references
>   read through the 13 offsets verify against their root pages; flag 0x0200 is set on the 206 checkpoint copies of
>   volumes at 3.11 or later and on none of the 28 copies of 3.4–3.10 volumes.

Now:

> - **The root offsets**: on the volumes formatted at 3.4, 3.7 or 3.9 (direct mode), every root reference read through
>   the 13 offsets verifies against its root page; flag 0x0200 is set on every checkpoint copy of a volume at 3.11 or later
>   and on none of 3.4–3.10.

Kept only here.

---

## concepts/virtual_addressing.md

Was:

> ```c
> // GetContainerIdFromRealRange (refs.sys 26100.8115)
> v1 = RealRangeToContainerRange(tmp_18, arg1, &tmp_18, arg3, 0, 0);
> if (-1 < v1) {
>     // container_index = real_lcn >> (log2(CPC) + 1)
>     *arg4 = *arg3 >> ([this[+8] (u64) + 0x50] (u32) + 1U & 0x3f);
> }
> return v1;

Now:

> ```text
> GetContainerIdFromRealRange (Windows 11 24H2)
>     status = RealRangeToContainerRange(...)
>     if status is a success:
>         container_index = real_lcn >> (log2(CPC) + 1)    # log2(CPC): the volume structure's u32 at +0x50
>     return status

Also kept in: driver_register.md (the build each excerpt was taken from).

---

Was:

> `+0x50` is where the volume structure holds `log2(CPC)` on the 26100 and Insider builds read (on 17134 it is
> `+0x4C`, and `+0x50` holds CPC itself); the `+ 1U` is the adjustment.

Now:

> `+0x50` is where the volume structure holds `log2(CPC)` on Windows 11 24H2 and the first Insider build (on Windows 10 1803 it is
> `+0x4C`, and `+0x50` holds CPC itself); the `+ 1` is the adjustment.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> container rotation on the 26100 and Insider builds); a container move was not measured on disk here.

Now:

> container rotation on Windows 11 24H2 and the first Insider build); a container move was not measured on disk here.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> cluster against 0–27 % by their VLCN (13,917 extents on 28 images). The hole rule: `flags & 0x20` is a strict superset
> of `VLCN == 0`, with no counterexample, on four volumes (8,864 rows). Container moves and rotation are driver code

Now:

> cluster against 0–27 % by their VLCN. The hole rule: `flags & 0x20` is a strict superset of `VLCN == 0`, with no
> counterexample. Container moves and rotation are driver code

Kept only here.

---

## concepts/what_is_refs.md

Was:

> - **Dev Drive.** From Windows 11 build 22621.2338, on every edition, a *Dev Drive* is a ReFS volume formatted

Now:

> - **Dev Drive.** From the September 2023 update of Windows 11 22H2 (and in 23H2 and later), on every edition, a *Dev Drive* is a ReFS volume formatted

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   - the test corpus holds one such boot volume, the C: drive of a Windows Server Insider 29574 machine (its own
>     registry names the edition: Windows Server, build 29574);
>   - the Insider drivers read (29574, 29659 and 29683) carry the boot-volume code, with a volume attestation by TPM
>     or certificate that the 26100 drivers do not have.

Now:

>   - one test volume is such a boot volume, the C: drive of a machine that runs a Windows Server Insider build (its own
>     registry names the edition: Windows Server);
>   - the first to fourth Insider builds carry the boot-volume code, with a volume attestation by TPM
>     or certificate that the Windows 11 24H2 drivers do not have.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

## concepts/what_survives.md

Was:

> 26100.9444 driver assigns them (`refsutil fixboot` rewrites both), and they kept their values across the two

Now:

> Windows 11 24H2 driver assigns them (`refsutil fixboot` rewrites both), and they kept their values across the two

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> times, attributes and security id, and every file's content is byte-identical (295 and 1,183 entries, 1.8 GB of
> data); the one difference is the Modified, Changed and Accessed times of `System Volume Information` on the first, which

Now:

> times, attributes and security id, and every file's content is byte-identical; the one difference is the Modified, Changed and Accessed times of `System Volume Information` on the first, which

Kept only here.

---

Was:

> The count behind the text: the checkpoint copies decode to the same root list on 25 of the 26 volumes of the first
> blind audit.
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Kept only here.

---

## concepts/windows_file_systems.md

Was:

> catalog-verified boot/mount functions, the version test in `RefsMountVolume` read on 17134 and 26100.9444. The Refs-vs-Minstore namespace partition that makes ReFS a peer driver is in the master

Now:

> catalog-verified boot/mount functions, the version test in `RefsMountVolume` read on Windows 10 1803 and Windows 11 24H2. The Refs-vs-Minstore namespace partition that makes ReFS a peer driver is in the master

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

## concepts/wsl_metadata.md

Was:

>   comes from the WslFs / lxcore minifilters (the 17134, 26100 and Insider drivers read have no code for these tag
>   values).
> - The **`$LX*` EAs** are read by `refs.sys` itself on the 26100.8115 and Insider 29574 drivers read
>   (`RefsQueryLxMetadataEa`: it checks that `$LXDEV` is 8 bytes and splits the major and minor numbers); the 17134

Now:

>   comes from the WslFs / lxcore minifilters (the Windows 10 1803 and Windows 11 24H2 drivers and the first Insider build have no code for
>   these tag values).
> - The **`$LX*` EAs** are read by `refs.sys` itself by the Windows 11 24H2 driver and the first Insider build
>   (`RefsQueryLxMetadataEa`: it checks that `$LXDEV` is 8 bytes and splits the major and minor numbers); the Windows 10 1803

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> record that carries `$LXMOD` (23, on the three WSL volumes): a FIFO, character or block device or socket carries its

Now:

> record that carries `$LXMOD` (on the WSL volumes measured): a FIFO, character or block device or socket carries its

Kept only here.

---

Was:

> WSL tag, the symlink the Windows symlink tag, and a regular file or a directory no tag; `$SI+0x54` repeats the tag on
> all 23. No write measured left a record where they disagree.

Now:

> WSL tag, the symlink the Windows symlink tag, and a regular file or a directory no tag; `$SI+0x54` repeats the tag on
> every one. No write measured left a record where they disagree.

Kept only here.

---

Was:

> `RefsQueryLxMetadataEa` is present in the Windows 11 (26100) and Insider drivers but **absent from the Windows 10
> 17134 driver** (the v3.4 one), which stores these EAs as opaque blobs without interpreting them.

Now:

> `RefsQueryLxMetadataEa` is present in the Windows 11 24H2 drivers and the first to fourth Insider builds but **absent
> from the Windows 10 1803 driver** (the v3.4 one), which stores these EAs as opaque blobs without interpreting them.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> `_FILE_STAT_LX_INFORMATION`, gating each `$LX*` on its exact value length (E2) — present in the 26100 and
> Insider drivers, absent from the 17134 driver. The four `$LX*` EAs (4/4/4/8 bytes), the four `LX_*` / `AF_UNIX`

Now:

> `_FILE_STAT_LX_INFORMATION`, gating each `$LX*` on its exact value length (E2) — present in the Windows 11 24H2 drivers and
> the first to fourth Insider builds, absent from the Windows 10 1803 driver. The four `$LX*` EAs (4/4/4/8 bytes), the four `LX_*` / `AF_UNIX`

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

## examples/read_a_hard_link_group.md

Was:

>   measured — 329,120 of 329,120 rows over 141 image paths — because a file with several names does not keep its

Now:

>   measured — because a file with several names does not keep its

Kept only here.

---

Was:

> the three backings read **4 / 2 / 1**, as `fsutil` counts them; over 107,525 backings on 78 images it equals the
> number of size-matched names on 99.84 %.

Now:

> the three backings read **4 / 2 / 1**, as `fsutil` counts them; over the backings measured it equals the
> number of size-matched names on > 99.8 % in our tests.

Kept only here.

---

## glossary.md

Was:

>   When one copy fails its check the other is read. For the Object Table, the driver read (26100.8115) also repairs

Now:

>   When one copy fails its check the other is read. For the Object Table, the driver read (Windows 11 24H2) also repairs

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   - v3.4 (17134) dispatches 29 values (0x00–0x1C);
>   - v3.14 (26100) dispatches 44 values (0x00–0x2B), and the Insider builds read dispatch 45 or 46.

Now:

>   - v3.4 (Windows 10 1803) dispatches 29 values (0x00–0x1C);
>   - v3.14 (Windows 11 24H2) dispatches 44 values (0x00–0x2B), the first and second Insider builds 45 and the third and fourth 46.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   0x12 and 0x15 call no handler; on 26100 and the Insider builds 0x17 returns the explicit unhandled-opcode error.

Now:

>   0x12 and 0x15 call no handler; on Windows 11 24H2 and the first to fourth Insider builds 0x17 returns the explicit unhandled-opcode error.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

## methodology.md

Was:

> - each page's `## Evidence` section says what was read or measured for it, with the precise counts;

Now:

> - each page's `## Evidence` section says what was read or measured for it; the counts behind it (how many test volumes
>   show each value, and which) are in `analysis/site_values.md`, the claim register and the errata, and the pages state
>   the rules and their known exceptions in words;

Also kept in: the method page.

---

## structures/allocators.md

Was:

> command ran, slot 2 equals Windows' free plus reserved clusters exactly (the figures are in the Evidence section). The

Now:

> command ran, slot 2 equals Windows' free plus reserved clusters exactly (the figures are kept in the project's records). The

Kept only here.

---

Was:

> Across the corpus the summary and the recomputed rows agree on about 95 % of the tier readings, and every difference

Now:

> The summary and the recomputed rows agree on ~95 % of the tier readings in our tests, and every difference

Kept only here.

---

Was:

> The counts behind the text:
>
> - the `free_count` invariant holds on every bitmap row measured, and the compact-row discriminator resolves every
>   compact row;
> - the tiers: Medium ∩ Container = 0 on all 9 v3.4 volumes, and the entire Container span on 86 of 86 v3.7-and-later
>   volumes;
> - the worked example of slot 2 is `win10refsmini` (ReFS 3.4), captured unchanged after `fsutil fsinfo refsinfo`
>   ran: slot 2 = 327,420 clusters = 244,188 free + 83,232 reserved, and slot 1 − slot 2 = 180,484 clusters, Windows'
>   used figure, by both counts;
> - the summary and the recomputed rows agree but for the two explained cases;
> - the summary's cluster count equals the volume's length from the boot sector on 117 of 117 corpus volumes.
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: the source the text names, where it names one.

---

## structures/block_refcount.md

Was:

> - On the corpus 28 rows are compact, on three volumes, against 2,724 long ones; the u32 at `+0x14` is 0 on every
>   compact row and 1 on every long one.
> - The two compact rows read on `winsider` carry a well-formed header (the key at `+0x00`/`+0x08`, the value's first
>   bytes); each of the 28 carries a count of 1 or 2 at `+0x1C`; its `TotalRefCount` is 0, and the u16 at `+0x1E` equals the count
>   on 26 of the 28 (not decoded). So the form is a second encoding, not damage.

Now:

> - The u32 at `+0x14` is 0 on every compact row measured and 1 on every long one.
> - The compact rows whose header was read carry a well-formed header (the key at `+0x00`/`+0x08`, the value's first
>   bytes); every compact row measured carries a count of 1 or 2 at `+0x1C`, its `TotalRefCount` is 0, and the u16 at
>   `+0x1E` usually equals the count (not decoded). So the form
>   is a second encoding, not damage.

Also kept in: master B.6 (the compact rows).

---

Was:

> Bits 15 and 14 appear only on dedup-enabled volumes, and never together: over the corpus's 2,752 rows, bit 15 is set
> on 62,233 entries and bit 14 on 181, all on the three volumes whose checkpoint carries the dedup flag (0x010). Their

Now:

> Bits 15 and 14 appear only on dedup-enabled volumes (their checkpoint carries the dedup flag 0x010), and never
> together. Their

Also kept in: master B.6.

---

Was:

>   - on 26100.8115 `IncrementRefcount` calls it to raise a count, and there is no `DecrementRefcount`; the delete

Now:

>   - on Windows 11 24H2 `IncrementRefcount` calls it to raise a count, and there is no `DecrementRefcount`; the delete

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   - the Win10 v3.4 driver (17134) also carries a `DecrementRefcount`. 26100.9444 and Insider 29574 have
>     `AdjustRefcount` and no `DecrementRefcount`, as 26100.8115.

Now:

>   - the Win10 v3.4 driver (Windows 10 1803) also carries a `DecrementRefcount`. Windows 11 24H2 and an Insider build have
>     `AdjustRefcount` and no `DecrementRefcount`.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The driver's `CmsBlockRefcount::PopulateCacheEntry` (26100.8115) reads the range, the total at `+0x18` and the array

Now:

> The driver's `CmsBlockRefcount::PopulateCacheEntry` (Windows 11 24H2) reads the range, the total at `+0x18` and the array

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> volume and read in the driver (26100.8115, and the `0x1FFF` mask again on 26100.9444); the bits 14 / 15 meanings are

Now:

> volume and read in the driver (Windows 11 24H2, the `0x1FFF` mask read twice); the bits 14 / 15 meanings are

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The counts behind the text:
>
> - over the 124 ReFS volumes of the corpus, the table has rows on 47 (all format 3.14): 2,752 rows, 2,724 long and 28
>   compact (`winsider` 2, `winsiderv2` 25, `win11refs4gattributestest2` 1); the byte at `+0x10` is 1 on all 2,752;
> - on the long rows the sum check holds on 2,724 of 2,724, the largest total 1,408, with 16 distinct non-zero entry
>   values (the largest 0x82F6, count 758); the 4 bytes at `+0x81C`, never written, read 0 on most rows;
> - the compact rows cover 1,024 to 4,096 clusters and carry a count of 1 or 2;
> - on the populated sample volume, block-clone pairs read 1 and triples 2 on 2,239 of 2,257 clusters, and the
>   hard-linked file reads 0 on 24 of 24 clusters;
> - populated tables were read on 4 KiB volumes and on a 64 KiB volume (two long-form rows).
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: the source the text names, where it names one.

---

## structures/btree_node.md

Was:

> | `MsInsertRow` | Inserts a row through `CmsBPlusTable::AddToIndex`, which splits the leaf (`InsertWithBucketSplit`) when the row does not fit (26100.9444). |
> | `MsDeleteRow` | Removes the row's index entry; pages are merged later, by `OptimizeTree` at checkpoint and persist time (26100.9444). |
> | `MsLookupAllocation` | Maps a stream's VCN range to a container-translated LCN run, for reads and writes (26100.9444). |

Now:

> | `MsInsertRow` | Inserts a row through `CmsBPlusTable::AddToIndex`, which splits the leaf (`InsertWithBucketSplit`) when the row does not fit (Windows 11 24H2). |
> | `MsDeleteRow` | Removes the row's index entry; pages are merged later, by `OptimizeTree` at checkpoint and persist time (Windows 11 24H2). |
> | `MsLookupAllocation` | Maps a stream's VCN range to a container-translated LCN run, for reads and writes (Windows 11 24H2). |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> key-index array length agrees with that count on **118,351 pages of every format measured with zero violations**, and

Now:

> key-index array length agrees with that count on **every page measured, of every format, with no violation**, and

Kept only here.

---

Was:

> The counts behind the text:
>
> - the key-index invariant: 118,351 pages, 0 violations.
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: the source the text names, where it names one.

---

## structures/chkp.md

Was:

>    - its offset at +0x94: **0xA8** on the 26100 builds read, **0xB0** on the Insider builds read;

Now:

>    - its offset at +0x94: **0xA8** in Windows 11 24H2, **0xB0** in the first, second and third Insider builds;

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>    a 26100 build and 0xE8 on an Insider build.

Now:

>    a Windows 11 24H2 build and 0xE8 on an Insider build.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> Read on 26100.8115, .9444 and .9818 and on Insider 29574, 29659 and 29683 (the 0xA8 / 0xB0 offset and the
> table-length formula, the same in all six); the order of the areas after the root references on 26100.9818 and
> Insider 29683. The counts are in the Evidence section.

Now:

> Read in Windows 11 24H2 and in the first, second and third Insider builds (the 0xA8 / 0xB0 offset and the
> table-length formula); the order of
> the areas after the root references in Windows 11 24H2 and an Insider build.

Also kept in: master A.4 (the record layout).

---

Was:

> On the 26100 builds the first pass also rejects a copy whose root 0xC, 7 or 8 cannot be read or fails its own
> checksum (on Insider 29574, 29659 and 29683 only a read error rejects it; 17134 makes no root check). Only when

Now:

> In Windows 11 24H2 the first pass also rejects a copy whose root 0xC, 7 or 8 cannot be read or fails its own
> checksum (Windows 10 1803 makes no root check). The first, second and third Insider builds (development builds): only a read error rejects it. Only when

Also kept in: master A.4 (selection).

---

Was:

> The rule as 26100.8115 implements it, written out from the decompilation (17134, 26100.8521 to .9974 and Insider
> 29574, 29659 and 29683 make the same choice between two valid copies):

Now:

> The rule as Windows 11 24H2 implements it, written out from the decompilation (Windows 10 1803, the other Windows 11 24H2
> updates and the first, second and third Insider builds make the same choice between two valid copies):

Also kept in: master A.4 (selection).

---

Was:

> `ChooseCheckpointRecord<0>` (win11 10.0.26100.8115, `1401051b0`) both compare `*(unsigned long long *)(record +

Now:

> `ChooseCheckpointRecord<0>` (Windows 11 24H2) both compare `*(unsigned long long *)(record +

Kept only here.

---

Was:

> `ChooseCheckpointRecord<0>` is a three-way comparator that returns GenericEqual on a tie. On the 26100 and Insider
> builds it chooses between the data copies of one slot on mirrored or parity storage, and every caller treats an equal

Now:

> `ChooseCheckpointRecord<0>` is a three-way comparator that returns GenericEqual on a tie. On Windows 11 24H2 and the first Insider
> build it chooses between the data copies of one slot on mirrored or parity storage, and every caller treats an equal

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> also check roots 0xC, 7 and 8 of each copy, and when a 26100 build's first pass would reject the copy in use they say

Now:

> also check roots 0xC, 7 and 8 of each copy, and when a Windows 11 24H2 build's first pass would reject the copy in use they say

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - with flag 0x0200 (the indirect root-offset table; 26100 and Insider builds only): the volume version 3.11 or later,

Now:

> - with flag 0x0200 (the indirect root-offset table; Windows 11 24H2 and the first Insider build, not Windows 10 1803): the volume version 3.11 or later,

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - each of the n root offsets: at least 4n + K (K = 0x98 on 17134, 0xA8 on 26100, 0xB0 on Insider 29574), 8-byte

Now:

> - each of the n root offsets: at least 4n + K (K = 0x98 in Windows 10 1803, 0xA8 in Windows 11 24H2, 0xB0 in an Insider build), 8-byte

Also kept in: master A.4 (the record tests).

---

Was:

>   - on 26100 and Insider, length 0, or starting at or after 4n + K and ending inside the record;
>   - on 17134, offset and length each inside the record, starting at or after 4n + K unless the length is 0, and

Now:

>   - in Windows 11 24H2 and the first Insider build, length 0, or starting at or after 4n + K and ending inside the record;
>   - in Windows 10 1803, offset and length each inside the record, starting at or after 4n + K unless the length is 0, and

Also kept in: master A.4 (the record tests).

---

Was:

> 26100.8972, .9444, .9549 and .9711 add two tests, each behind a feature switch the volume does not record: fewer than

Now:

> Some Windows 11 24H2 updates add two tests, each behind a feature switch the volume does not record: fewer than

Also kept in: master A.4 (the record tests).

---

Was:

> 17134's tests apply only to the volumes it mounts (version 3.4 and lower). Read on 17134, 26100.8115, .8972, .9549
> and Insider 29574.

Now:

> Windows 10 1803's tests apply only to the volumes it mounts (version 3.4 and lower). Read in Windows 10 1803, Windows
> 11 24H2 and an Insider build.

Also kept in: master A.4 (the record tests).

---

Was:

> **0x2000** marks Insider's attestation HMAC structure: +0xA4 = its offset, +0xA8 its length (0x48 on every corpus
> record that has the flag).
>
> - It is written by the Insider drivers read (29574, 29659, 29683); no 26100 build read has this code.

Now:

> **0x2000** marks the attestation HMAC structure of the first three Insider builds: +0xA4 = its offset, +0xA8 its length (0x48 where it was
> measured).
>
> - The first three Insider builds write it (development builds); Windows 11 24H2 has no such code.

Also kept in: master A.4 flag 0x2000.

---

Was:

> After choosing a copy, refs.sys 26100 and Insider fail the mount when its version (+0x50, +0x52) is above the

Now:

> After choosing a copy, Windows 11 24H2 and the first Insider build fail the mount when its version (+0x50, +0x52) is above the

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> CHKP+0x78; the highest-clock selection is made in `ReadLatestCheckpoint`'s slot loop (17134 calls
> `ChooseCheckpointRecord` there; the 26100 and Insider builds compare inline).

Now:

> CHKP+0x78; the highest-clock selection is made in `ReadLatestCheckpoint`'s slot loop (Windows 10 1803 calls
> `ChooseCheckpointRecord` there; Windows 11 24H2 and the first Insider build compare inline).

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The counts behind the text:
>
> - the self-descriptor at +0x58: verified on 95 of 95 corpus images (every version); `0x88 == 0x58 + 14 × 0x5C` on
>   76 of 95;
> - the root-reference spacing equals `u32@CHKP+0x5C` on every checkpoint copy measured; a literal 92-byte spacing on
>   none;
> - the root count is 13 on all 248 checkpoint copies of the 124 corpus volumes;
> - the flag composites, on those 248 records: 0x0682 on 198, 0x0002 on 24, 0x2682 on 8, 0x0602 on 6, 0x07B2 on 6,
>   0x0082 on 4 and 0x2602 on 2 (both copies of `win1122h2test_afteropenedwithinsider`);
> - the Container-Table pair swapped (root 7 = 0x0C, root 8 = 0x0B) on the 2 TB `win11refs2tmillionsofactions`;
> - the allocator clock: the two copies differ in it by exactly 1 on 18 of 18 volumes byte-compared;
> - the record layout (`analysis/reports/v1.13.2/DRIVERS_10_1/chkp_0x400_census.jsonl`, 2026-11-12; both copies of
>   the 124 ReFS volumes of the corpus, 248 records): flag 0x0200 on 220 records of 108 volumes, all v3.14 (three of
>   those volumes carry a hand-edited version field). +0x94 = 0xA8, +0x98 = 0x38, +0x58 = 0xE0 on 210 of them (200 on
>   4K-cluster volumes, 10 on 64K); +0x94 = 0xB0, +0x98 = 0x38, +0x58 = 0xE8 on the other 10 (8 on 4K, 2 on 64K),
>   which are the records with flag 0x2000: both copies of `winsider`, `winsiderv2`, `wininsiderrefs2t`,
>   `wininsiderrefs8gtest2` and `win1122h2test_afteropenedwithinsider`. On those 10, +0xA4 = +0x88 + 0x20 (0x3A8
>   with +0x88 = 0x388 on 8 records, 0x4F8 with +0x88 = 0x4D8 on 2), +0xA8 = 0x48, and +0x9C / +0xA0 are 0. The 28
>   records without flag 0x0200 (formats 3.4, 3.7, 3.9 and 3.10) read +0x58 = 0xD0. +0x88 / +0x8C are both 0 on 44
>   records formatted at 3.14;
> - the writers: `FormatCheckpointRecord` on 26100.9818 (`analysis/static/decompiled/win11_26100_9818_7113ffc2/refs.decomp.c`
>   :217004-217013: the table length, the version test 0x30B, +0x94 / +0x98, +0x58), 26100.8115 (:217423) and
>   26100.9444 (:216656) write +0x94 = 0xA8; Insider 29574 (`insider_67a922ae/winsider-refs.decomp.c` :193783),
>   29659 (`insider_29659_7a55449a` :39498) and 29683 (`insider_29683_7f35b697` :156459) write +0x94 = 0xB0 and
>   +0x58 = 0xB0 + the table length. The HMAC structure's writer is the Insider builds'
>   `CmsVolumeAttestation::CreateEmptyHmacStructure`;
> - the clock of the copy in use runs from 27 to 10,618 on the 124 corpus volumes; an upgrade to 3.14 advanced it by
>   35 to 41 checkpoints on the upgraded volumes measured;
> - slot 0 holds the lower LCN on all 124 ReFS volumes of the corpus.
>
> - The change journal cursor: `RefsCheckpointVolume` passes the volume's journal position to the checkpoint writer, and
>   `RefsSetupUsnJournal` reads it back at mount. On the corpus (124 volumes, both checkpoint copies) the Next USN equals
>   the journal's next USN on 66 copies of 33 volumes; on the two wrapped journals (`winsider`, `winsiderv2`) the First
>   USN is the oldest record's and the wrap fields map it just past the write head; on the 6 volumes where records lie at
>   or past the Next USN, the journal was re-created and those records belong to the earlier journal: no record of the
>   current journal lies at or past it on any of the 40 volumes whose checkpoint copy in use carries the area; the area is zero on every volume without a journal, and absent on 44
>   copies (both copies of 19 journal-less 3.14 volumes, and of three volumes imaged while mounted or rebuilt).

Now:

> The change journal cursor: the driver passes the volume's journal position to the checkpoint writer at a system
> shutdown, at a volume-snapshot flush (`RefsCheckpointVolume`) and with the last checkpoint of a dismount
> (`RefsPerformDismountOnVcb`, unless a surprise removal or a verify is under way, the journal is being deactivated or
> the mount did not complete), not at a flush or a periodic checkpoint, and `RefsSetupUsnJournal` reads it back at
> mount. On ~80 % of our test volumes with a journal the Next USN equals the journal's next USN; on a
> journal that has wrapped, the First USN is the oldest record's and the wrap fields map it just past the write head;
> records found at or past the Next USN belong to an earlier numbering of the journal (`createjournal` over the journal,
> or a restamp at a mount), and no record of the current journal lies there. The area is zero on a volume without a journal; on a 3.14 volume without a journal it is
> absent, as it is on a volume imaged while mounted or rebuilt.
>
> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.

Also kept in: the census the text names (analysis/reports/v1.13.2/DRIVERS_10_1/chkp_0x400_census.jsonl).

---

## structures/container_table.md

Was:

> - **All-ones is a sentinel, not a count.** It reads that way on about 95 % of the corpus's rows: every row of every

Now:

> - **All-ones is a sentinel, not a count.** It reads that way on ~95 % of the rows in our tests: every row of every

Kept only here.

---

Was:

> few, and the differing rows are large enough to move volume totals (about 5 % over the v3.4 volumes measured).

Now:

> few, and the differing rows are large enough to move volume totals (by ~5 % over the v3.4 volumes in our tests).

Kept only here.

---

Was:

> The driver holds `log2(CPC)` in its volume structure — at +0x50 on the 26100 and Insider builds, +0x4C on 17134 —

Now:

> The driver holds `log2(CPC)` in its volume structure — at +0x50 on Windows 11 24H2 and the first Insider build, +0x4C on Windows 10 1803 —

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> | `GetContainerIdFromRealRange` | Computes container index from a real LCN: reads `log2(CPC)` from the volume structure (+0x50; +0x4C on 17134) and adds 1 before shifting. |

Now:

> | `GetContainerIdFromRealRange` | Computes container index from a real LCN: reads `log2(CPC)` from the volume structure (+0x50; +0x4C on Windows 10 1803) and adds 1 before shifting. |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> | `ValidateCheckpointRecordCallback` | Validates a checkpoint record as the mount reads it: its self-checksum, root count and root offsets, its optional areas, and on the first (strict) pass roots 0xC, 7 and 8 (26100.9444). |
> | `WalkContainers` | Calls a function for each container from a cursor's position: the table rows the cursor admits, then the containers created in memory but not yet in the table (26100.9444). |

Now:

> | `ValidateCheckpointRecordCallback` | Validates a checkpoint record as the mount reads it: its self-checksum, root count and root offsets, its optional areas, and on the first (strict) pass roots 0xC, 7 and 8 (Windows 11 24H2). |
> | `WalkContainers` | Calls a function for each container from a cursor's position: the table rows the cursor admits, then the containers created in memory but not yet in the table (Windows 11 24H2). |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> | 0xA0 | 4 | flags word | `0x07` on a v3.4-format volume, `0x0F` from v3.7 on — version-keyed, not constant (its bits below) |
> | 0xA4 | 2 | format | ReFS 3.14 (refs.sys 26100 and Insider): 0 = None, 1 = LZ4, 2 = ZSTD, 3 = LZ4QAT; ReFS 3.4 (refs.sys 17134): 2 = LZNT1, 3 = XPRESS, 4 = XPRESS_HUFF, 5 = LZX |

Now:

> | 0xA0 | 4 | flags word | `0x07` on a v3.4-format volume, `0x0F` from v3.7 on and on a volume upgraded from 3.4 once its allocation counts have moved to the allocator — not constant (its bits below) |
> | 0xA4 | 2 | format | ReFS 3.14 (Windows 11 24H2): 0 = None, 1 = LZ4, 2 = ZSTD, 3 = LZ4QAT. **Windows Insider:** the 3.14 values. 0 on every 3.4 to 3.10 volume measured: the Windows 10 1803 driver keeps no compression parameters in this root data (its codec table numbers 2 = LZNT1, 3 = XPRESS, 4 = XPRESS_HUFF, 5 = LZX), and the Windows 11 21H2, 22H2 and 23H2 drivers were not read for it |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The counts behind the text:
>
> - `+0x20` on v3.4: the sum over the rows equals the allocator's used clusters on each of the 9 v3.4 volumes
>   measured (e.g. 180,484 on `win10refsmini`); after the upgrade, 210,058 against 210,086 on `win10to11refs4g`;
> - the all-ones sentinel at `+0x20`: 762,252 of 797,837 rows — every row of all 90 v3.14 volumes except the two
>   upgraded `win10to11refs4g` images (63 rows each, real v3.4 counts), and every row on the v3.7, v3.9 and v3.10
>   volumes; on the 12 native v3.4 volumes, 0 of 35,459;
> - `+0x28` against `+0x20` on v3.4: they agree on 35,391 rows and differ on 68; summed over the 12 v3.4 volumes,
>   `+0x20` = 5,515,590 and `+0x28` = 5,227,204. Its high dword is 0 on 797,774 of the 797,837 rows; the other 63
>   are all on one v3.7 volume;
> - the minimum container id is 2 on all 113 bootstrappable volumes measured;
> - range 0's length is the CPC on 795,913 rows of the tables in use (117 volumes); every row holds one range
>   (1,591,826 rows, both copies, 117 volumes), and none carries 0x0002, 0x0008, 0x0080 or 0x0800;
> - the page-address check: the LCN tuple equals the address asked for on all 66,153 pages read (every checkpoint
>   root's tree and up to 1,500 objects per volume, 117 volumes);
> - the root-page flags word, over the 85 volumes whose Container Table root is a leaf: `0x07` on all 13 v3.4 pages,
>   `0x0F` on all 72 v3.7-and-later ones; the four 2 TB volumes whose root is an inner node read `0x4004` there, a
>   different frame;
> - the row header: 136,664 Container-Table leaf rows on `win11refsmini`, `win10refsmini`,
>   `win11refs2tmillionsofactions` and `win11refs2t64ksha256checksums`: `(0x10, 0x10, 0x10, 0xa0, 0xb0)` on 69,552
>   rows, `(0x10, 0x10, 0x10, 0xe0, 0xf0)` on 67,112, 0 with value_off 0x20.
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: the source the text names, where it names one.

---

## structures/directory_entries.md

Was:

> The index-entry value length is **72 or 84 bytes**. The 26100 and Insider drivers' `RefsAddFileNameIndexEntry` sets

Now:

> The index-entry value length is **72 or 84 bytes**. `RefsAddFileNameIndexEntry` (Windows 11 24H2; the first and third Insider builds) sets

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> | 0x16 | 2 | Integrity (u16) | 1 on a file whose data is in extents and carries integrity checksums (its file attribute 0x8000 set; 2 files with it lack the attribute, see Evidence); 0 on a directory, and on an inline file, whose integrity is in its `$DATA` value |

Now:

> | 0x16 | 2 | Integrity checksum type (u16) | The record table's integrity-stream checksum type, 0 when it has none (a type, not a flag): set on a file whose data is in extents and carries integrity checksums (its file attribute 0x8000 set; a few files carry it without the attribute); 0 on a directory, and on an inline file, whose integrity is in its `$DATA` value |

Kept only here.

---

Was:

> | 0x58 | 8 | File size (u64) | Logical file/stream size, and nonzero even on USN-inactive images. It is a **cached copy** of the `$DATA` size, not the `$DATA` record itself: it agrees on **623,322 of 623,326** embedded rows over 117 images, and the 4 exceptions are all **stale-low on an actively-appended file**, all on the two images of one Windows installation (`winsider` `StorGroupPolicy.log` 10,792 vs 12,029; a System32 file 730 vs 876; `wpndatabase.db-wal` 3,188,912 vs 3,271,312 on `winsider` and 3,230,112 vs 3,275,432 on `winsiderv2`). Where the two disagree the `$DATA` record is authoritative. |
> | 0x60 | 8 | Allocated size (u64) | Roundup-to-cluster on most rows; inline byte count for tiny files. A cached copy like 0x58, and stale with it: `wpndatabase.db-wal` on `winsider` carries 3,211,264 against a stream of 3,271,312 bytes, whose own allocation — and the extent map — is 3,276,800. While the copy is current it is the file's allocation, and it can be **below the file size** on a sparse file, which counts only the clusters it has allocated (53 embedded rows over 117 images, every one carrying the sparse attribute). Neither allocation field of the `$DATA` record reproduces it alone — it follows the disk allocation on a sparse file and the total allocation where blocks are shared ([extent records](extent_descriptors.md)). |
> | 0x68 | 8 | LastUsn (u64) | File's last USN = virtual byte offset of its most recent `$UsnJrnl:$J` record (OID 0x520). 0 if the journal is inactive. This (offset 0x68) is the per-file USN. |
> | 0x70 | 8 | UsnJournalId (u64) | The id of the change journal the file's LastUsn belongs to: the journal instance's id, which can change (`fsutil usn createjournal` over an existing journal keeps it; `deletejournal` then `createjournal` gives a new one, the new journal's creation time); 0 when no journal has recorded a change to the file. |
> | 0x78 | 8 | PackedEaSize / ReparseTag (2 x u32) | `$SI+0x50` and `$SI+0x54` |
> | 0x80 | 8 | NextFileId (u64) | In a file's record, the file's own ordinal, assigned by its directory at creation: the low half of its 128-bit file id (`$SI+0x58`) |

Now:

> | 0x58 | 8 | File size (u64) | Logical file/stream size, and nonzero even on USN-inactive images. It is a **cached copy** of the `$DATA` size, not the `$DATA` record itself: it agrees with it on all but a handful of ~620,000 rows in our tests, and where it does not it is **stale-low on a file still being extended**: a log or a database journal being written, or, in a lab, a file extended through a handle still open when the volume was captured, which kept the value it had before the write. Where the two disagree the `$DATA` record is authoritative. |
> | 0x60 | 8 | Allocated size (u64) | Roundup-to-cluster on most rows; inline byte count for tiny files. A cached copy like 0x58, and stale with it: on an actively-appended file it can carry less than the stream's own allocation (and its extent map). While the copy is current it is the file's allocation, and it can be **below the file size** on a sparse file, which counts only the clusters it has allocated (every such row measured carries the sparse attribute). Neither allocation field of the `$DATA` record reproduces it alone — it follows the disk allocation on a sparse file and the total allocation where blocks are shared ([extent records](extent_descriptors.md)). |
> | 0x68 | 8 | LastUsn (u64) | File's last USN = virtual byte offset of its last `$UsnJrnl:$J` record that carries CLOSE and not FILE_DELETE (the Change Journal file in the FS Metadata directory, OID 0x520), for a file closed when the volume was captured. 0 if the journal is inactive. This (offset 0x68) is the per-file USN. |
> | 0x70 | 8 | UsnJournalId (u64) | The id of the change journal the file's LastUsn belongs to: the journal's id, which can change ([USN journal](usn_journal.md#why-the-numbering-restarts-or-the-id-changes)): `fsutil usn createjournal` over an existing journal keeps it; `deletejournal` then `createjournal` gives a new one, the new journal's creation time; a mount whose checkpoint carries no journal position gives a new one, the mount's time. 0 when no journal has recorded a change to the file. |
> | 0x78 | 8 | PackedEaSize / ReparseTag (2 x u32) | `$SI+0x50` and `$SI+0x54`: at 0x78 the packed EA size on a row written by a 3.10 or 3.14 driver, the reparse tag's low 16 bits on a row written by a 3.4 to 3.9 driver (decide per row: [Standard Information](../attributes/STANDARD_INFORMATION.md)); at 0x7C the reparse tag |
> | 0x80 | 8 | NextFileOrdinal (u64) | In a file's record, the file's own ordinal, assigned by its directory at creation: the second half of its FileRef (`$SI+0x58`) |

Kept only here.

---

Was:

> | 0x08 | var | Stream name | UTF-16LE, **not NUL-terminated** — its length comes from the key length. Measured: 0 of 254 type-0xB0 stream names and 0 of 3,830 reverse-index names carry a terminator. Worked case (`win11refs2g`, 38-byte key): `6a00…` value_length, marker `0x80000002`, type `0xB0` subtype `0x0005`, then 22 bytes of name ending `34 00` with no NUL |

Now:

> | 0x08 | var | Stream name | UTF-16LE, **not NUL-terminated** — its length comes from the key length. No stream name and no reverse-index name measured carries a terminator. Worked case (a 38-byte key): `6a00…` value_length, marker `0x80000002`, type `0xB0` subtype `0x0005`, then 22 bytes of name ending `34 00` with no NUL |

Kept only here.

---

Was:

> | +0x10 | 8 | Sub-stream id (u64) | Id `0x8` is the stream-set metadata record, not the default data stream: all **1,448** records carrying it are a fixed 40-byte value with **no extent node, stream size 0 and disk-allocated 0**, so it can hold no content |

Now:

> | +0x10 | 8 | Sub-stream id (u64) | Id `0x8` is the stream-set metadata record, not the default data stream: every record carrying it is a fixed 40-byte value with **no extent node, stream size 0 and disk-allocated 0**, so it can hold no content |

Kept only here.

---

Was:

> - **84 bytes** when a 26100 or Insider driver wrote it on a volume of format 3.9 or later, and on the corpus's volumes
>   formatted at 3.10 or later;
> - **72 bytes** when a 26100 or Insider driver wrote it below 3.9, and on the corpus's volumes formatted at 3.4, 3.7 and
>   3.9 by their own drivers. The entry keeps that size after an upgrade, so an upgraded volume holds both sizes (see
>   [Key flags](#key-flags)).

Now:

> Its size, 84 or 72 bytes, is set when the entry is written, by the writing driver and the volume's format at that
> moment, and kept after an upgrade, so an upgraded volume holds both sizes (the rule is under [Key flags](#key-flags)).

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> | 0x44 | 4 | Reparse tag (u32) | The object's reparse tag when its attributes carry `0x400` (reparse point), else 0 (read on the 84-byte form) |
> | 0x48 | 2 | EA size (u16) | 84-byte form only: the object's packed EA size, capped at 0xFFFF |
> | 0x4A | 2 | (not decoded) | 84-byte form only: 0, or a small value on ReFS 3.14 entries that carry an EA size |
> | 0x4C | 8 | Reserved | 84-byte form only: 0 on every such entry of the corpus (310,882) |

Now:

> | 0x44 | 4 | Reparse tag (u32) | The object's reparse tag when its attributes carry `0x400` (reparse point), else 0 |
> | 0x48 | 2 | Packed EA size (u16) | the object's packed EA size, copied when the entry is written |
> | 0x4A | 2 | Unpacked minus packed EA size (u16) | the object's unpacked EA size minus its packed size (0 when that does not fit in 16 bits), copied with 0x48 |
> | 0x4C | 8 | Reserved | 0 on every such entry measured |
>
> The same rows as the 84-byte form up to 0x47; the entry ends there, with no EA size.
>
> **72-byte form** (72 bytes; written by the drivers of formats 3.4 to 3.9, and by the Windows 11 24H2 driver below 3.9):
>
> | Offset | Size | Field | Description |
> |--------|------|-------|-------------|
> | 0x00 | 8 | Child ordinal (u64) | 0 in a directory's entry (a directory is identified by its OID at 0x08). In a file's entry, the file's per-directory ordinal (`$SI+0x58` of its record), shared by all hard-link names of one file and never reused within its home directory. The same value recurs in sibling directories, so alone it is **not a globally-unique identity**: pair it with value+0x08. It also keys the type-0x40 backing record. See [Hard links](#hard-links). |
> | 0x08 | 8 | HomeOID, or a directory's own OID (u64) | In a directory's entry, the directory's own OID. In a file's entry, the OID of the directory the file was **first created in** — not necessarily its current parent. Frozen for the life of the object: it is unchanged by a rename or a move to another directory, and is shared by every hard-link name of the file. Together with value+0x00 it is the file's `(HomeOID, FileOrdinal)` identity (see [File references](../concepts/file_ids.md)). |
> | 0x10 | 8 | Creation time | FILETIME |
> | 0x18 | 8 | Modification time | FILETIME |
> | 0x20 | 8 | Metadata change time | FILETIME |
> | 0x28 | 8 | Last access time | FILETIME |
> | 0x30 | 8 | Allocated size (u64) | Total allocated bytes (cluster-aligned) |
> | 0x38 | 8 | File size (u64) | Logical content length |
> | 0x40 | 4 | File attributes (u32) | Win32 flags + ReFS extensions (dir bit 0x10000000) |
> | 0x44 | 4 | Reparse tag (u32) | The object's reparse tag when its attributes carry `0x400` (reparse point), else 0 |

Kept only here.

---

Was:

> it. The 3.4 driver (17134) has no hard links. See [Hard Links](../concepts/hard_links.md) for the full resolution

Now:

> it. The 3.4 driver (Windows 10 1803) has no hard links. See [Hard Links](../concepts/hard_links.md) for the full resolution

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The counts behind the text:
>
> - kf=0x01 file rows on 3.4–3.10: 3,153 / 442 / 701 / 250 rows over the 79 distinct volumes measured, none inline; on 3.14, the embedded rows whose
>   `$DATA` is extent-backed run from 0 % (`win11refsmini`, 0 of 9) to 96.2 % (`lab314_64k` and `lab314_4kn`, 611 of
>   635);
> - the mixed index-entry sizes: `win1122h2test_afteropenedwithinsider` holds 482 retained 72-byte entries beside 333
>   new 84-byte ones;
> - the attribute records in a child node: 1,329 files across 19 volumes, 4,094 records hidden, 548 of them
>   alternate data streams; `win1122h2test` goes from 0 to 60 ADS-bearing files;
> - the controlled move: of 9,521 files present in both images, 5 changed placement and 0 changed data residency;
> - the link count: equal to the number of size-matched names on 99.84 % of backings;
> - the hard-link support bit: the one natively formatted volume without it is the one whose boot sector
>   `refsutil fixboot` rewrote;
> - the record's descriptor, on every record of the 124 ReFS volumes of the corpus (820,293 file records, directory own
>   rows and backings): node offset 0xA8, size 0x28, the schema ids of the record's format (older ids only on volumes
>   upgraded to 3.14), the row count equal to the table's rows on all but 5; the checksum type 4 on every record of the
>   four SHA-256 volumes; integrity 1 on 4,034 of the 4,037 files with the attribute 0x8000 (the 3 others keep their data
>   inline, where the integrity is the `$DATA` value's +0x3A) and on 2 files without it.
> - The descriptor's fields are those the driver reads when it opens the record's table (`MsParseEmbeddedTableInfoFromRow`,
>   `CheckEmbeddedRoot`, `CmsBPlusTable::CreateIndex`), and the `$SI` is written into the table's root data
>   (`MsUpdateDataWithRoot`).
>

Now:

> The record's 40-byte descriptor holds the fields the driver reads when it opens the record's table
> (`MsParseEmbeddedTableInfoFromRow`, `CheckEmbeddedRoot`, `CmsBPlusTable::CreateIndex`), and the file's `$SI` is written into
> the table's root data (`MsUpdateDataWithRoot`); every record measured reads node offset 0xA8 and descriptor size 0x28.
>
> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: the source the text names, where it names one.

---

## structures/extent_descriptors.md

Was:

> On the corpus the node walk decodes about 99 % of the extent-backed streams and the index-array reading
> about 1 %; the positional reading decodes none. A share is a property of the order the readings are tried in,
> not of the volume. The counts are in the Evidence section.

Now:

> The node walk decodes every extent-backed stream in our tests; the two other readings answer only where it gives no map.
> A share is a property of the order the readings are tried in and of what each reads, not of the volume.

Kept only here.

---

Was:

> | holder location | share of the streams |
> |---|---|
> | the object's embedded attribute tree | about 38 % |
> | a separate record in the home object's tree | about 35 % |
> | a separate record in the directory's own tree | about 25 % |
> | inline in the name row | about 2 % |

Now:

> | holder location | share (our tests) |
> |---|---|
> | the object's embedded attribute tree | ~38 % |
> | a separate record in the home object's tree | ~35 % |
> | a separate record in the directory's own tree | ~25 % |
> | inline in the name row | ~2 % |

Kept only here.

---

Was:

> The reading shares are measured through the shipped order (node walk, then index array, then positional
> array) over 117 readable images and 261,339 extent-backed streams:
>
> | reading | streams | share |
> |---|---|---|
> | the node walk through the key index | 259,033 | 99.1 % |
> | the embedded index-array reading | 2,251 | 0.9 % |
> | the positional (contiguous-array) reading | 0 | 0.0 % |
>
> 55 streams were not attributed to a reading. A share measured under another order is a different number, so
> any figure must name the order it was taken under.
>
> The holder-location counts are a raw-disk census of 102 images and 109,588 extent-backed streams, every one
> attributed; 139 of those streams have maps that outgrow one node:
>
> | holder location | streams | share |
> |---|---|---|
> | the object's embedded attribute tree | 41,362 | 37.7 % |
> | a separate record in the home object's tree | 38,187 | 34.8 % |
> | a separate record in the directory's own tree | 27,482 | 25.1 % |
> | inline in the name row | 2,557 | 2.3 % |
>

Now:

> The reading shares are measured through the shipped order (node walk, then index array, then positional
> array) over every readable test volume. A share measured under another order, or with other versions of the
> readings, is a different number, so any figure must name the order and the tool it was taken under.
>
> An extent map's holder can sit in four places: the object's embedded attribute tree, a separate record in the home
> object's tree, a separate record in the directory's own tree, or inline in the name row; the first three are all
> common (25-40 %), the inline form is rare (~2 %), and a map can outgrow one node.
>

Kept only here.

---

Was:

> 4096-byte path only when the span is one cluster) — and on disk: every one of the 55,586 checksummed clusters
> in 189 files on `win11refstestmftecmd` matches its stored CRC-32C, and 3,929 of 3,929 on a v3.4 integrity
> volume (a cross-algorithm control ruled out plain CRC-32 and CRC64). On `win11refs2g_setintegritystreams1`,
> 204 of 209 integrity files also hold runs without a CRC slot.

Now:

> 4096-byte path only when the span is one cluster) — and on disk: every checksummed cluster measured matches its stored CRC-32C, on v3.14 and v3.4 integrity volumes (a
> cross-algorithm control ruled out plain CRC-32 and CRC64). An integrity file can also hold runs without a CRC slot.

Kept only here.

---

Was:

> Measured across all six extent-decoding paths on four volumes — 8,864 accepted records — every record

Now:

> Measured across all six extent-decoding paths on the volumes measured, every record

Kept only here.

---

Was:

> The other counts behind the text:
>
> - the VLCN check: on one 4 GB volume (`win11bidule`) a decoder that stopped at the first "implausible" VLCN hid
>   the contents of 583 of its 629 files; with the check corrected, 608 of 629 match the volume's own SHA-256
>   inventory, and with the node walk 629 of 629 (the last 21 are all larger than 1 MB);
> - the record size `24 + (bit 0x80 ? run*4 : 0)`: 48,474 extent records on 40 volumes, no exception;
> - bit 0x10: the lab volume's files extract byte-exact only under the rule (7 of 7); the real installation's
>   clear-bit runs hold another file's bytes in 693 runs;
> - the aligned step, on `win11refstestmftecmd`, over the 23 files a record-by-record walk reached: the aligned
>   step reaches all 142 checksummed clusters there, the record size only 127, and 29 of 29 stops after a 28-byte
>   record find a valid record at +32; `integrity --checksums`, following the key index and child pages, reads
>   55,586 checksummed clusters in 189 files on that volume, every one matching its stored CRC-32C;
> - the node's `+0x04`: 1,169,631 node readings on 141 volumes, 0 rows outside [+0x28, +0x04); a zeroed index array
>   with a surviving header on 118 node readings of 21 volumes;
> - `0x28 + 24 × count` disagrees with `u32@ihdr+0x04` on 486 of 2,172 extent-node headers (the unindexed slot
>   example: `win11refs2g_sha256checksums` OID 0x707); rows are out of key-index order on 961 of 1,865 multi-row
>   nodes.
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Kept only here.

---

## structures/integrity_state.md

Was:

> The table is an allocator: the 26100 and Insider drivers build it as one (`CmsIntegrityState::Initialize` creates a
> `CmsAllocator`; 26100.9444, Insider 29574), so

Now:

> The table is an allocator: Windows 11 24H2 and the first Insider build construct it as one
> (`CmsIntegrityState::Initialize` creates a `CmsAllocator`), so

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> On 122 of the 124 corpus volumes the table holds one compact row covering the whole volume, with every bit clear. Read

Now:

> On most volumes the table holds one compact row covering the whole volume, with every bit clear. Read

Kept only here.

---

Was:

>   26100.9444, Insider 29574)

Now:

>   Windows 11 24H2, an Insider build)

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The class contracts modestly across versions rather than growing: 17 functions on 17134, 12 on 26100.8115, 13 on
> Insider 29574.

Now:

> The class contracts modestly across versions rather than growing: 17 functions on Windows 10 1803, 12 on Windows 11 24H2, 13 on
> an Insider build.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> Identity (root #11 / table ID 0x0F / schema 0xe080) and the allocator row format are read in the driver (26100.9444:

Now:

> Identity (root #11 / table ID 0x0F / schema 0xe080) and the allocator row format are read in the driver (Windows 11 24H2:

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> `CmsIntegrityState::Initialize` builds a `CmsAllocator`; `Extend` and `GetRangeBitmap` are the allocator's) and measured
> on every row of the 124 corpus volumes: 126 compact rows of 24 bytes, 2 bitmap rows of 2,072 bytes whose free count
> equals the range minus its set bits, and on every volume rows that cover the boot sector's cluster count without a
> gap.

Now:

> `CmsIntegrityState::Initialize` builds a `CmsAllocator`; `Extend` and `GetRangeBitmap` are the allocator's) and measured
> on every row of the test volumes: compact rows of 24 bytes and bitmap rows of 2,072 bytes whose free count equals
> the range minus its set bits; on every volume the rows cover the boot sector's cluster count without a gap.

Kept only here.

---

## structures/mlog.md

Was:

> 56 bytes on v3.4–v3.14, **64 bytes on Insider 29574**. Offsets are entry-relative (the record offset

Now:

> 56 bytes on v3.4–v3.14, **64 bytes on the first Insider build read**. Offsets are entry-relative (the record offset

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> (`ShouldPerformRedo`; 17134, 26100, Insider 29574).

Now:

> (`ShouldPerformRedo`; Windows 10 1803, Windows 11 24H2, an Insider build).

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> next record at the next generation's block 0), and when a log is begun to follow an earlier one, which keeps the
> offset (`MlLogOpenLog`; refs.sys 26100.9818). So a generation is not a count of laps: on one sample volume

Now:

> next record at the next generation's block 0), and when a writable mount opens the log (`MlLogOpenLog`; Windows 11 24H2):
> the new generation keeps the offset. So a generation is not a count of laps: on one sample volume

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> Read on 26100.8115 (`InitializeVolumeRedoLog`, `CmsDurableLog::Start`, `LogCoreReadControlArea`,
> `LogValidateEntryHeader`, `MlLogOpenLog`); 17134, 26100.9444 and Insider 29574 make the same tests unless a build is

Now:

> Read on Windows 11 24H2 (`InitializeVolumeRedoLog`, `CmsDurableLog::Start`, `LogCoreReadControlArea`,
> `LogValidateEntryHeader`, `MlLogOpenLog`); Windows 10 1803, Windows 11 24H2 and an Insider build make the same tests unless a build is

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>    +0x38, and the blocks +0x3C asks for inside the 4 KiB read; the payload length must be 0xE48. 17134 makes neither
>    test against the 4 KiB read; 26100.8972, .9444 and .9549 add one behind a feature switch of the system

Now:

>    +0x38, and the blocks +0x3C asks for inside the 4 KiB read; the payload length must be 0xE48. Windows 10 1803 makes neither
>    test against the 4 KiB read; some Windows 11 24H2 updates add one behind a feature switch of the system

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>    area (+0x08 / +0x10) equal to the table's range, flags bit 0 set, and — on the 26100 and Insider builds, not on
>    17134 — a log start (+0x18) at or before the chosen checkpoint's +0x70. Insider 29574, 29659 and 29683 also require flags bit 0x20

Now:

>    area (+0x08 / +0x10) equal to the table's range, flags bit 0 set, and — on Windows 11 24H2 and the first, second and third Insider builds, not
>    on Windows 10 1803 — a log start (+0x18) at or before the chosen checkpoint's +0x70. The first, second and third
>    Insider builds also require flags bit 0x20

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> | 0xA0 | 4 | Payload offset | From the entry header: 0x38 (v3.4–v3.14) or 0x40 (Insider 29574), so the payload starts at record offset 0xB0 or 0xB8 |

Now:

> | 0xA0 | 4 | Payload offset | From the entry header: 0x38 (v3.4–v3.14), so the payload starts at record offset 0xB0. **Windows Insider:** 0x40 on the first Insider build read, so the payload starts at 0xB8 |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> Measured on the 248 control copies of the 124 ReFS volumes of the test corpus (v3.4 to Insider 29574, 4K and 64K
> clusters): every constant and zero range above holds on each copy, and header +0x20 equals payload +0x38 on each.

Now:

> > **The first Insider build** (the 64-byte entry header). Record `+0xAC` (entry `+0x34`) is 1, or 3 when the log carries
> > HMACs: then `+0xB0` is 0x40, `+0xB4` the HMAC's size, the HMAC starts at `+0xB8` and the payload follows it.
>
> **In the control record every byte not listed above is 0**, and it carries no
> LSN (a data record's LSN and previous LSN fields are 0). Measured on both control copies of every test volume (v3.4
> to Insider builds, 4K and 64K clusters): every constant above holds on each copy, every other byte is 0, none carried
> an HMAC, and header +0x20 equals payload +0x38 on each.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> | +0x20 | 8 | Log end | The LSN the next record takes, as of the last control-area write (on Insider 29574: the last write that refreshed the staged copy; its two HMAC writers write without refreshing it). A field of its own, advanced when a record is allocated |

Now:

> | +0x20 | 8 | Log end | The LSN the next record takes, as of the last control-area write. A field of its own, advanced when a record is allocated. **Windows Insider:** on the first Insider build read, as of the last write that refreshed the staged copy; its two HMAC writers write without refreshing it |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> | +0x38 | 4 | Log open count (u32) | 1 when the log is created, +1 each time the log is opened read-write; each record's header +0x20 carries it, so a record names the session that wrote it. It counts opens, not writes (the write sequence is +0x00) |
> | +0x3C | 4 | Log flags (u32) | bit 0 = per-record XOR checksums; bit 1 = the log was re-created from a checkpoint LSN and its end is not yet set (cleared when it is set); bit 5 (0x20, Insider 29574 only) = HMAC-protected records. Bit 0 alone on every control copy measured |

Now:

> | +0x38 | 4 | Log open count (u32) | 1 when the log is created, +1 each time the log is opened read-write (a read-only mount leaves it unchanged); each record's header +0x20 carries it, so a record names the session that wrote it. It counts opens, not writes (the write sequence is +0x00) |
> | +0x3C | 4 | Log flags (u32) | bit 0 = per-record XOR checksums; bit 1 = the log was re-created from a checkpoint LSN and its end is not yet set (cleared when it is set). Bit 0 alone on every control copy measured. **Windows Insider:** bit 5 (0x20; tested at log open by the first, second and third Insider builds) = HMAC-protected records |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> volumes measured the log start, the log end and the end of the newest record are equal; two v3.14 log instances
> (4K clusters) separate them. The driver readings are those of 17134, 26100 and Insider 29574; no 3.7–3.10 driver was
> read.

Now:

> volumes measured the log start, the log end and the end of the newest record are equal; where they differ, the
> volume was captured while mounted or left without a clean unmount (an abnormal detach, a power loss), and records
> follow the log start. The driver readings are those of Windows 10 1803, Windows 11 24H2 and the first Insider build; the Windows 11 21H2, 22H2
> and 23H2 drivers (formats 3.7 to 3.10) are held, and were not read for the control area.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>    and the ranges of an uncommitted last transaction are dropped (17134, 26100.9444). On the 26100 and Insider builds
>    the log is not opened when its start (control payload +0x18) is past that position (17134 does not test it)

Now:

>    and the ranges of an uncommitted last transaction are dropped (Windows 10 1803, Windows 11 24H2). In Windows 11 24H2 and the first, second and third
>    Insider builds the log is not opened when its start (control payload +0x18) is past that position (Windows 10 1803 does not test it)

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - on one, each log session after the format starts at `LogRestartStartLsn`'s generation + 1 and its offset (4 of 4
>   sessions), and the control area's open count less one equals the number of event-4 records for the partition after

Now:

> - on one, each log session after the format starts at `LogRestartStartLsn`'s generation + 1 and its offset, and the control area's open count less one equals the number of event-4 records for the partition after

Kept only here.

---

Was:

> cross-confirmed in v3.4 (Win10), v3.14 (Win11) and Insider 29574, and verified on disk across the corpus. The

Now:

> cross-confirmed in v3.4 (Win10), v3.14 (Win11) and an Insider build, and verified on disk across the corpus. The

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The counts behind the text:
>
> - the record integrity value and the constant 1 at `+0x08`: all 886,932 data records and the 248 control copies of
>   the 124 corpus volumes, no mismatch;
> - the control-copy tests and the copy in use: the same 248 copies; the log end lies at most at 0.61 of the data
>   area, on one Insider volume;
> - the MLog's place: the second control copy's LCN takes eight values on 13 volumes; the data areas quoted are
>   `win10refsmini` (0x10000-0x30000) and the four public samples (`forefst mlog`: 0x8000 on the three v3.14 4 KiB
>   volumes, 0xC00 on the 64 KiB Insider volume); their sizes are 256 MiB, 512 MiB and 1 GiB;
> - the redo-block budget and the commit flag: `lab314_main_step3_dirty`, whose payloads hold 75,693 redo blocks;
> - the generations side by side: `win11refstestmftecmd`, generations 1 to 4 at blocks 0x1-0x5c, 0x5d-0x73,
>   0x74-0x12d1 and 0x12d2-0x12d8;
> - the Logfile Information Table row: 120 corpus volumes measured;
> - rows with a time: 71.5 % to 97.3 % of the `mlog --csv` rows of the four public samples;
> - the event-log match: 4 of 4 sessions.
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: the source the text names, where it names one.

---

## structures/mlog_redo.md

Was:

> | v3.4 (Win10 17134) | 26 | 29 | 0x00–0x1C (contiguous) | 2 (0x12, 0x15 → no handler) |
> | v3.14 (Win11 26100) | ~39 | 44 | 0x00–0x2B (contiguous) | 3 (0x12, 0x15 → no handler; 0x17 → explicit error) |
> | v3.14 (Insider 29574) | — | 45 | 0x00–0x2C (contiguous) | 4 (0x12, 0x15, 0x2C → no handler; 0x17 → explicit error) |
> | v3.14 (Insider 29659) | — | 45 | 0x00–0x2C (contiguous) | 5 (0x12, 0x15, 0x16, 0x2C → no handler; 0x17 → explicit error) |
> | v3.14 (Insider 29683) | — | 46 | 0x00–0x2D (contiguous) | 5 (0x12, 0x15, 0x16, 0x2C → no handler; 0x17 → explicit error) |

Now:

> | v3.4 (Windows 10 1803) | 26 | 29 | 0x00–0x1C (contiguous) | 2 (0x12, 0x15 → no handler) |
> | v3.14 (Windows 11 24H2) | ~39 | 44 | 0x00–0x2B (contiguous) | 3 (0x12, 0x15 → no handler; 0x17 → explicit error) |
> | v3.14 (the first Insider build) | — | 45 | 0x00–0x2C (contiguous) | 4 (0x12, 0x15, 0x2C → no handler; 0x17 → explicit error) |
> | v3.14 (the second Insider build) | — | 45 | 0x00–0x2C (contiguous) | 5 (0x12, 0x15, 0x16, 0x2C → no handler; 0x17 → explicit error) |
> | v3.14 (the third and fourth Insider builds) | — | 46 | 0x00–0x2D (contiguous) | 5 (0x12, 0x15, 0x16, 0x2C → no handler; 0x17 → explicit error) |

Also kept in: driver_register.md and redo_opcode_complete.md (the builds read).

---

Was:

> v3.4 driver (17134) has no such error: an out-of-range value calls no handler. The Insider 29574 driver also accepts
> 0x2C and calls no handler for it; Insider 29659 and 29683 also call none for 0x16 (26100 and 29574 parse its value as a
> range and do not use it).

Now:

> v3.4 driver (Windows 10 1803) has no such error: an out-of-range value calls no handler. The first to fourth Insider builds
> (development builds, named here by their order of build number) differ: they also accept 0x2C and call no handler for
> it, and the second, third and fourth also call none for 0x16 (Windows 11 24H2 and the first Insider build parse its
> value as a range and do not use it).

Also kept in: driver_register.md and redo_opcode_complete.md (the builds read).

---

Was:

> **0x2D, a table deletion (Insider 29683).** Insider 29683 logs every table deletion with opcode 0x2D, where 26100 and the
> earlier Insider builds log it with 0x0F; its replay of 0x2D is the one of 0x0F (`RedoDeleteTable`). 26100, Insider 29574
> and 29659 refuse 0x2D at replay. A 0x2D record in a log is therefore a table deletion written by a driver that logs it
> so, of the builds read Insider 29683 only. Read in the decompiled driver and its instructions, on 29574, 29659 and
> 29683; no test volume holds such a record.

Now:

> **0x2D, a table deletion (the third and fourth Insider builds).** The third and fourth Insider builds log every
> table deletion with opcode 0x2D, where Windows 11 24H2 and the first and second Insider builds log it with 0x0F;
> their replay of 0x2D is the one of 0x0F (`RedoDeleteTable`). Windows 11 24H2 and the first and second Insider builds
> refuse 0x2D at replay. A 0x2D record in a log is therefore a table deletion written by a driver that logs it so: the
> third or fourth Insider build, or a build not read. Read in the decompiled driver and its instructions, on the first
> to fourth Insider builds; no test volume holds such a record.

Also kept in: driver_register.md and redo_opcode_complete.md (the builds read).

---

Was:

> | Opcode | ReFS 3.4 (17134) | ReFS 3.14 (26100, Insider) | On disk |

Now:

> | Opcode | ReFS 3.4 (Windows 10 1803) | ReFS 3.14 (Windows 11 24H2, the first to fourth Insider builds) | On disk |

Also kept in: driver_register.md and redo_opcode_complete.md (the builds read).

---

Was:

> volume upgraded from 3.4 is read with the 3.14 table: on the corpus's two such volumes the log in use holds 0x1F among
> its records (a value of the 3.14 table only) and none of 0x16 and 0x17 (the two values the tables read differently):
> 10,456 records on `win10to11refs4g` (two images of it), with no record of an earlier log, and 885 on
> `labM_after_rebuilt`.

Now:

> volume upgraded from 3.4 is read with the 3.14 table: on the upgraded volumes measured the log in use holds 0x1F among
> its records (a value of the 3.14 table only) and none of 0x16 and 0x17 (the two values the tables read differently).

Kept only here.

---

Was:

> 1. ReFS 3.7–3.13 -- no driver of those versions was read, so their names are the 3.14 driver's (the logs of the
>    corpus's 3.7, 3.9 and 3.10 volumes (5) hold only values of the 3.14 table, 0x1F and 0x20 among them, which the
>    3.4 table does not have);
> 2. a newer driver writing to an older volume without upgrading it -- a refused upgrade does not stop the mount
>    (26100: the `RefsDisableVolumeUpgrade` setting), and which opcodes its writers then use is not read; the two
>    tables differ on 0x16 and 0x17 only, no 26100 build read writes 0x16 with a fixed opcode, and 26100 refuses 0x17;
> 3. a build not read that gives a value another meaning.

Now:

> 1. a newer driver writing to an older volume without upgrading it -- a refused upgrade does not stop the mount
>    (Windows 11 24H2: the `RefsDisableVolumeUpgrade` setting), and which opcodes its writers then use is not read; the two
>    tables differ on 0x16 and 0x17 only, a search of one Windows 11 24H2 update's writers found no 0x16 with a fixed opcode,
>    and Windows 11 24H2 refuses 0x17;
> 2. a build not read that gives a value another meaning (no driver of formats 3.11 to 3.13 is held).

Also kept in: driver_register.md and redo_opcode_complete.md (the builds read).

---

Was:

> unhandled-opcode error). The 26100 column holds for
> the eight Windows 11 builds read (.8115 to .9974: one dispatch). **On disk** counts the corpus's 107 ReFS 3.14
> volumes whose log in use holds the value; a value at 0 is known from the driver only.

Now:

> unhandled-opcode error). The Windows 11 24H2 updates share one
> dispatch: one column holds for them. **On disk** gives the share of our ReFS 3.14 test volumes whose log in use holds the value (a count when only a few
> volumes do); a value seen on none is known from the driver only.

Also kept in: driver_register.md and redo_opcode_complete.md (the builds read).

---

Was:

> | Opcode | Handler | Category | 26100 | Insider 29574 | Insider 29659 | Insider 29683 | On disk |

Now:

> | Opcode | Handler | Category | Windows 11 24H2 | Insider (first) | Insider (second) | Insider (third, fourth) | On disk |

Also kept in: driver_register.md and redo_opcode_complete.md (the builds read).

---

Was:

> | 0x00 | OpenTableFromTablePath | Table mgmt | handler | handler | handler | handler | 107 |
> | 0x01 | RedoInsertRow | B+-tree core | handler | handler | handler | handler | 107 |
> | 0x02 | RedoDeleteRow | B+-tree core | handler | handler | handler | handler | 107 |
> | 0x03 | RedoUpdateRow | B+-tree core | handler | handler | handler | handler | 107 |
> | 0x04 | RedoUpdateDataWithRoot | B+-tree core | handler | handler | handler | handler | 107 |
> | 0x05 | RedoReparentTable | Table mgmt | handler | handler | handler | handler | 90 |
> | 0x06 | RedoAllocate | Allocator | handler | handler | handler | handler | 106 |
> | 0x07 | RedoFree | Allocator | handler | handler | handler | handler | 107 |
> | 0x08 | RedoSetRangeState | Allocator | handler | handler | handler | handler | 107 |
> | 0x09 | RedoSetRangeState (shared) | Allocator | handler | handler | handler | handler | 48 |
> | 0x0A | RedoDuplicateExtents | Dedup/clone | handler | handler | handler | handler | 51 |
> | 0x0B | RedoModifyStreamExtent | Stream | handler | handler | handler | handler | 10 |
> | 0x0C | CmsStream::StripAllChecksums | Integrity | handler | handler | handler | handler | 2 |
> | 0x0D | CmsBPlusTable::SetIntegrityInformation | Integrity | handler | handler | handler | handler | 84 |
> | 0x0E | RedoSetParentId | Namespace | handler | handler | handler | handler | 107 |
> | 0x0F | RedoDeleteTable (written by `DeleteTable`; Insider 29683 writes a table deletion as 0x2D: the paragraph on 0x2D above) | Table mgmt | handler | handler | handler | handler | 107 |
> | 0x10 | CmsBPlusTable::SetObjectRecordPayload | B+-tree core | handler | handler | handler | handler | 107 |
> | 0x11 | RedoAddSchema | Schema | handler | handler | handler | handler | 4 |
> | 0x12 | (no handler) — a tree-update record, read by the analysis pass | Tree update | no handler | no handler | no handler | no handler | 58 |
> | 0x13 | RedoAddContainer | Container | handler | handler | handler | handler | 0 |
> | 0x14 | RedoMoveContainer | Container | handler | handler | handler | handler | 0 |
> | 0x15 | (no handler) | -- | no handler | no handler | no handler | no handler | 0 |
> | 0x16 | no handler of its own: 26100 and Insider 29574 parse the value as a range and use it no further (the tool's name for it, `RedoSetRangeState (range variant)`, is unconfirmed) | Allocator | value parsed, not used | value parsed, not used | no handler | no handler | 0 |
> | 0x17 | ERROR (NTSTATUS 0xC0000427, generic unhandled-opcode) | -- | refused | refused | refused | refused | 0 |
> | 0x18 | RedoContainerCompaction | Container | handler | handler | handler | handler | 0 |
> | 0x19 | RedoDeleteCompressionUnitOffsets | Compression | handler | handler | handler | handler | 0 |
> | 0x1A | (no handler of its own) — `PerformRedo` inserts the row itself; the record is written by `InsertContainerCompressionHeaders`, and Insider 29659 / 29683 replay it with `RedoAddCompressionUnitOffsets` (the v3.4 handler's name) | Compression | handler | handler | handler | handler | 0 |
> | 0x1B | RedoGhostExtents | Dedup/clone | handler | handler | handler | handler | 0 |
> | 0x1C | RedoCompactionUnreserve | Container | handler | handler | handler | handler | 0 |
> | 0x1D | CmsBPlusTable::UnlinkParentObjectId | Hard links | handler | handler | handler | handler | 12 |
> | 0x1E | CmsTableSetBase::PrepareEntryForMerge | Table set | handler | handler | handler | handler | 2 |
> | 0x1F | RedoUpdateStreamSummary | Stream | handler | handler | handler | handler | 107 |
> | 0x20 | CmsStream::UpdateStreamUserPayload | Stream | handler | handler | handler | handler | 73 |
> | 0x21 | RedoStreamPersistFastRunInsertion | Stream | handler | handler | handler | handler | 29 |
> | 0x22 | RedoTableSetSummaryUpdate | Table set | handler | handler | handler | handler | 0 |
> | 0x23 | RedoTableSetShadowTreeUpdate | Table set | handler | handler | handler | handler | 0 |
> | 0x24 | RedoTableSetCommitMerge | Table set | handler | handler | handler | handler | 2 |
> | 0x25 | Weak-reference purge of a table set: replayed through the table set's own handler (vtable +0x08); written by `LogRedoForWeakRefPurge`; Insider 29659 / 29683 name the handler `RedoTableSetWeakRefPurge` | Table set | handler | handler | handler | handler | 0 |
> | 0x26 | RedoTableSetStrongRefMerge | Table set | handler | handler | handler | handler | 2 |
> | 0x27 | RedoSetDefaultCompressionParameters | Compression | handler | handler | handler | handler | 10 |
> | 0x28 | CmsBlockRefcount::BreakWeakReferences | Dedup/clone | handler | handler | handler | handler | 0 |
> | 0x29 | RedoDuplicateCluster | Dedup/clone | handler | handler | handler | handler | 3 |
> | 0x2A | RedoChangeRangeEncryptedState | Encryption | handler | handler | handler | handler | 13 |
> | 0x2B | Strong-reference merge (single) of a table set: replayed through the table set's own handler (vtable +0x18); written by `LogRedoForStrongRefMergeSingle`; Insider 29659 / 29683 name the handler `RedoTableSetStrongRefMergeSingle` | Table set | handler | handler | handler | handler | 0 |
> | 0x2C | (no handler on the Insider builds; refused on 26100) | -- | refused | no handler | no handler | no handler | 0 |
> | 0x2D | RedoDeleteTable, as 0x0F (written by `DeleteTable` on Insider 29683, which no longer writes 0x0F) | Table mgmt | refused | refused | refused | handler | 0 |

Now:

> | 0x00 | OpenTableFromTablePath | Table mgmt | handler | handler | handler | handler | all |
> | 0x01 | RedoInsertRow | B+-tree core | handler | handler | handler | handler | all |
> | 0x02 | RedoDeleteRow | B+-tree core | handler | handler | handler | handler | all |
> | 0x03 | RedoUpdateRow | B+-tree core | handler | handler | handler | handler | all |
> | 0x04 | RedoUpdateDataWithRoot | B+-tree core | handler | handler | handler | handler | all |
> | 0x05 | RedoReparentTable | Table mgmt | handler | handler | handler | handler | ~84 % |
> | 0x06 | RedoAllocate | Allocator | handler | handler | handler | handler | ~99 % |
> | 0x07 | RedoFree | Allocator | handler | handler | handler | handler | all |
> | 0x08 | RedoSetRangeState | Allocator | handler | handler | handler | handler | all |
> | 0x09 | RedoSetRangeState (shared) | Allocator | handler | handler | handler | handler | ~45 % |
> | 0x0A | RedoDuplicateExtents | Dedup/clone | handler | handler | handler | handler | ~48 % |
> | 0x0B | RedoModifyStreamExtent | Stream | handler | handler | handler | handler | ~9 % |
> | 0x0C | CmsStream::StripAllChecksums | Integrity | handler | handler | handler | handler | 2 test volumes |
> | 0x0D | CmsBPlusTable::SetIntegrityInformation | Integrity | handler | handler | handler | handler | ~79 % |
> | 0x0E | RedoSetParentId | Namespace | handler | handler | handler | handler | all |
> | 0x0F | RedoDeleteTable (written by `DeleteTable`; the third and fourth Insider builds write a table deletion as 0x2D: the paragraph on 0x2D above) | Table mgmt | handler | handler | handler | handler | all |
> | 0x10 | CmsBPlusTable::SetObjectRecordPayload | B+-tree core | handler | handler | handler | handler | all |
> | 0x11 | RedoAddSchema | Schema | handler | handler | handler | handler | 4 test volumes |
> | 0x12 | (no handler) — a tree-update record, read by the analysis pass | Tree update | no handler | no handler | no handler | no handler | ~54 % |
> | 0x13 | RedoAddContainer | Container | handler | handler | handler | handler | none |
> | 0x14 | RedoMoveContainer | Container | handler | handler | handler | handler | none |
> | 0x15 | (no handler) | -- | no handler | no handler | no handler | no handler | none |
> | 0x16 | no handler of its own: Windows 11 24H2 and the first Insider build parse the value as a range and use it no further (the tool's name for it, `RedoSetRangeState (range variant)`, is unconfirmed) | Allocator | value parsed, not used | value parsed, not used | no handler | no handler | none |
> | 0x17 | ERROR (NTSTATUS 0xC0000427, generic unhandled-opcode) | -- | refused | refused | refused | refused | none |
> | 0x18 | RedoContainerCompaction | Container | handler | handler | handler | handler | none |
> | 0x19 | RedoDeleteCompressionUnitOffsets | Compression | handler | handler | handler | handler | none |
> | 0x1A | (no handler of its own) — `PerformRedo` inserts the row itself; the record is written by `InsertContainerCompressionHeaders`, and the second, third and fourth Insider builds replay it with `RedoAddCompressionUnitOffsets` (the v3.4 handler's name) | Compression | handler | handler | handler | handler | none |
> | 0x1B | RedoGhostExtents | Dedup/clone | handler | handler | handler | handler | none |
> | 0x1C | RedoCompactionUnreserve | Container | handler | handler | handler | handler | none |
> | 0x1D | CmsBPlusTable::UnlinkParentObjectId | Hard links | handler | handler | handler | handler | ~11 % |
> | 0x1E | CmsTableSetBase::PrepareEntryForMerge | Table set | handler | handler | handler | handler | 2 test volumes |
> | 0x1F | RedoUpdateStreamSummary | Stream | handler | handler | handler | handler | all |
> | 0x20 | CmsStream::UpdateStreamUserPayload | Stream | handler | handler | handler | handler | ~68 % |
> | 0x21 | RedoStreamPersistFastRunInsertion | Stream | handler | handler | handler | handler | ~27 % |
> | 0x22 | RedoTableSetSummaryUpdate | Table set | handler | handler | handler | handler | none |
> | 0x23 | RedoTableSetShadowTreeUpdate | Table set | handler | handler | handler | handler | none |
> | 0x24 | RedoTableSetCommitMerge | Table set | handler | handler | handler | handler | 2 test volumes |
> | 0x25 | Weak-reference purge of a table set: replayed through the table set's own handler (vtable +0x08); written by `LogRedoForWeakRefPurge`; the second, third and fourth Insider builds name the handler `RedoTableSetWeakRefPurge` | Table set | handler | handler | handler | handler | none |
> | 0x26 | RedoTableSetStrongRefMerge | Table set | handler | handler | handler | handler | 2 test volumes |
> | 0x27 | RedoSetDefaultCompressionParameters | Compression | handler | handler | handler | handler | ~9 % |
> | 0x28 | CmsBlockRefcount::BreakWeakReferences | Dedup/clone | handler | handler | handler | handler | none |
> | 0x29 | RedoDuplicateCluster | Dedup/clone | handler | handler | handler | handler | 3 test volumes |
> | 0x2A | RedoChangeRangeEncryptedState | Encryption | handler | handler | handler | handler | ~12 % |
> | 0x2B | Strong-reference merge (single) of a table set: replayed through the table set's own handler (vtable +0x18); written by `LogRedoForStrongRefMergeSingle`; the second, third and fourth Insider builds name the handler `RedoTableSetStrongRefMergeSingle` | Table set | handler | handler | handler | handler | none |
> | 0x2C | (no handler on the first to fourth Insider builds; refused on Windows 11 24H2) | -- | refused | no handler | no handler | no handler | none |
> | 0x2D | RedoDeleteTable, as 0x0F (written by `DeleteTable` on the third and fourth Insider builds, which no longer write 0x0F) | Table mgmt | refused | refused | refused | handler | none |

Also kept in: driver_register.md and redo_opcode_complete.md (the builds read).

---

Was:

> On every 3.14 build read, 0x17 returns NTSTATUS 0xC0000427 (the same generic unhandled-opcode error as an
> out-of-range value). On 26100, 0x25 and 0x2B dispatch through the `CmsTableSetBase` v-table; Insider 29659 / 29683 call
> handlers of their own (the names in the table), and the records' writers name the operation on both.

Now:

> On Windows 11 24H2 and the first to fourth Insider builds, 0x17 returns NTSTATUS 0xC0000427 (the same generic unhandled-opcode error as an
> out-of-range value). On Windows 11 24H2, 0x25 and 0x2B dispatch through the `CmsTableSetBase` v-table; the second, third and fourth Insider builds
> call handlers of their own (the names in the table), and the records' writers name the operation on both.

Also kept in: driver_register.md and redo_opcode_complete.md (the builds read).

---

Was:

> The v3.4 (17134) table is this one up to 0x1C, except for the values named above: 0x00 `OpenTable`, 0x0C

Now:

> The v3.4 (Windows 10 1803) table is this one up to 0x1C, except for the values named above: 0x00 `OpenTable`, 0x0C

Also kept in: driver_register.md and redo_opcode_complete.md (the builds read).

---

Was:

> On the v3.4 volume measured, a **rename or a permanent delete carried no inline time**: the object's new `$SI`
> followed as a *separate* `$SI`-update in the **next** log block, whose MACB timestamps sit at that block's offset
> **+0x140** (6 of 6 events matched). This has not been checked on a 3.14 volume.

Now:

> A **rename or a move carries no time of its own moment**: its own records hold the object's earlier times, and the
> object's new `$SI` follows as a *separate* `$SI` update (a redo 0x04 record of the same object) in a transaction
> after it, whose times are read through that record's own value offsets. A **permanent delete** carries no time. Do not read them at a fixed offset of the next block: the entry header is 8 bytes longer
> on logs an Insider build wrote, so the same offset lands on another of the four times there (on Created instead of
> Modified). Checked against the change journal, in our tests, on logs written by Windows 10 and 11 (the 56-byte entry
> header) and on logs an Insider build wrote.

Kept only here.

---

Was:

> | DELETE | the object's **own B+-tree table is destroyed** (`RedoDeleteTable`: 0x0F; 0x2D on Insider 29683) | shown as `(object table destroyed)`. See "DELETE vs a row removal" below. |

Now:

> | DELETE | the object's **own B+-tree table is destroyed** (`RedoDeleteTable`: 0x0F; 0x2D on the third and fourth Insider builds) and not rebuilt at its place in the same transaction (that is TABLE_REKEYED) | shown as `(object table destroyed)`. See "DELETE vs a row removal" below. |

Also kept in: driver_register.md and redo_opcode_complete.md (the builds read).

---

Was:

>   (`CmsEmbeddedComposite::Reparent` logs it so on the builds read: 17134, 26100.9444, Insider 29683).

Now:

>   (`CmsEmbeddedComposite::Reparent` logs it so in Windows 10 1803, Windows 11 24H2 and the third Insider build).

Also kept in: driver_register.md and redo_opcode_complete.md (the builds read).

---

Was:

> the file's records give no pair (a ReFS 3.4 directory carries no `$OBJ_LINK`; on the corpus, a few hundred rows of 3.4
> volumes and about a hundred of 3.14 volumes), the

Now:

> the file's records give no pair (a ReFS 3.4 directory carries no `$OBJ_LINK`; a few hundred rows on the 3.4 volumes measured
> and fewer on 3.14), the

Kept only here.

---

Was:

> (`RedoDeleteTable`), after a table-set commit merge (0x24, `RedoTableSetCommitMerge`) and after a value no build
> dispatches (read on 26100.8115 and .9818, Insider 29574 and 29683, and 17134).

Now:

> (`RedoDeleteTable`), after a table-set commit merge (0x24, `RedoTableSetCommitMerge`) and after a value the build does
> not dispatch (read on Windows 11 24H2, the first and third Insider builds, and Windows 10 1803).

Also kept in: driver_register.md and redo_opcode_complete.md (the builds read).

---

Was:

> does not start a transaction stays on the previous block's queue (`RedoOneRecordBlock`, read on 26100.9818), so the

Now:

> does not start a transaction stays on the previous block's queue (`RedoOneRecordBlock`, read on Windows 11 24H2), so the

Also kept in: driver_register.md and redo_opcode_complete.md (the builds read).

---

Was:

> replay log: every move and rename forefst reads that the log also holds (698 and 242) has the class the log's paths

Now:

> replay log: every move and rename forefst reads that the log also holds has the class the log's paths

Kept only here.

---

Was:

> or deletes the directory, the directory a row shows is the log's (472 and 164 rows; one more row on the lab volume is

Now:

> or deletes the directory, the directory a row shows is the log's (one more row on the lab volume is

Kept only here.

---

Was:

> **DELETE only when the object's own table is destroyed** (`RedoDeleteTable`: 0x0F; Insider 29683 logs it as 0x2D;

Now:

> **DELETE only when the object's own table is destroyed** (`RedoDeleteTable`: 0x0F; the third and fourth Insider builds log it as 0x2D;

Also kept in: driver_register.md and redo_opcode_complete.md (the builds read).

---

Was:

> the offset in the row where value 1 goes (26100.9818). Value 1 is then a fragment -- on the corpus, the size fields

Now:

> the offset in the row where value 1 goes (Windows 11 24H2). Value 1 is then a fragment -- on the corpus, the size fields

Also kept in: driver_register.md and redo_opcode_complete.md (the builds read).

---

Was:

> The counts behind the text:
>
> - opcodes 0x16 and 0x17: on none of the 124 ReFS corpus volumes, of every format (the 9 of ReFS 3.4 included); the
>   volumes upgraded from 3.4 hold 10,456 (`win10to11refs4g`, two images) and 885 (`labM_after_rebuilt`) records in the
>   logs in use;
> - the two classes on `win11refstestmftecmd`: of 159 DATA_OR_REPARSE_WRITE rows, 121 fall within 2 s of a symbolic
>   link's creation, 3 of a data write and 2 of a marked file's creation; of 200 TABLE_REPARENTED rows, 24 fall within
>   2 s of a move and 132 are names the workload made hard links;
> - names not paired from the file's records: 406 rows of 3.4 volumes and 119 of 3.14 volumes;
> - UpdateRow `+0xA0`, on `lab314_main_step3_dirty`: the last such record reads `2026-09-12 17:21:28`, the volume's
>   `Last mount (rw): 2026-09-12 17:21:28.1422270`;
> - the rename and delete times from the next block's `$SI`-update: the bi0sCTF-2024 v3.4 image, 6 of 6 events;
>   on the four public v3.14 samples that rule supplies the time of 8 of 14,131 rows, not checked against a log;
> - the prior-work patterns: directory creation and file deletion re-measured on two v3.4 images (`win10refs2g`,
>   `win10refsmini`): 61 and 7 transactions begin `0x00 0x00 0x04 0x10` (61 of 62 and 7 of 8 of those that begin
>   `0x00 0x00`), 66 and 1 begin `0x0F 0x02 0x0F 0x02` (on `win10refs2g`, 26 begin `0x02 0x0F 0x02 0x0F`); the other five
>   rows (directory renaming 22×, the write 163×, the move 23×, the deletion order, the modification's parts) were
>   counted on three v3.4 images with a record budget that dropped each block's last record, and are not re-measured.
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: the source the text names, where it names one.

---

## structures/object_table.md

Was:

> - 64-bit, issued above every live one; not reused after deletion on the volumes the Windows 11 (26100) and Insider
>   drivers write (the exceptions, the Windows 10 1803 driver and a volume upgraded from 3.4, are below and in

Now:

> - 64-bit, issued above every live one; not reused after deletion on the volumes the Windows 11 24H2 drivers and the
>   first three Insider builds write (the exceptions, the Windows 10 1803 driver and a volume upgraded from 3.4, are below and in

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   prefix) and returns its new value, in its own top-level action (26100.9444), so the counter holds the last OID

Now:

>   prefix) and returns its new value, in its own top-level action (Windows 11 24H2), so the counter holds the last OID

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - **At mount**, the Windows 11 (26100) and Insider drivers reload the counter from the table's root data (below) and
>   raise it to the table's largest key if that is higher (unless a volume state bit is set). The Windows 10 1803 driver (17134) stores nothing there and

Now:

> - **At mount**, the Windows 11 24H2 drivers and the first three Insider builds reload the counter from the table's root data (below) and
>   raise it to the table's largest key if that is higher (unless a volume state bit is set). The Windows 10 1803 driver stores nothing there and

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> bytes). The Windows 11 (26100) and Insider drivers write the counter there at each checkpoint that follows a draw

Now:

> bytes). The Windows 11 24H2 drivers and the first three Insider builds write the counter there at each checkpoint that follows a draw

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   issued up to the last checkpoint (on a volume upgraded from 3.4, from its first 26100 mount), including the directories deleted above the highest surviving one. It says nothing

Now:

>   issued up to the last checkpoint (on a volume upgraded from 3.4, from its first Windows 11 24H2 mount), including the directories deleted above the highest surviving one. It says nothing

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - **OID density**: `present_OIDs / (max_OID - min_OID + 1)` -- fresh volumes are 100%; worked volumes show 55-79%

Now:

> - **OID density**: `present_OIDs / (max_OID - min_OID + 1)` -- fresh volumes are 100%; worked volumes show between ~55 % and 80 % in our tests

Kept only here.

---

Was:

> | Reused after deletion | Yes | **No** (the 26100 and Insider drivers; see OID Allocation for the Windows 10 1803 driver and the 3.4-upgrade case) |

Now:

> | Reused after deletion | Yes | **No** (the Windows 11 24H2 drivers and the first three Insider builds; see OID Allocation for the Windows 10 1803 driver and the 3.4-upgrade case) |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> | `RefsGetNextFileIdFromObjectTable` | Reads a directory's 8-byte Object-Table payload — its next file id — through `MsGetObjectRecordPayload` (26100.9444). |
> | `UpdateObjectTableWorker` | Writes a changed table's new root reference and root data into its Object Table row, during the checkpoint's tree update (`UpdateBoundTrees` → `CommitBoundSetUpdate` on 26100.9444; on 17134 through `PrepareBoundSetUpdate` → `UpdateObjectTableForBoundSet` → `UpdateObjectTable`). |

Now:

> | `RefsGetNextFileIdFromObjectTable` | Reads a directory's 8-byte Object-Table payload — its next file ordinal — through `MsGetObjectRecordPayload` (Windows 11 24H2; the repair path). At open the driver reads the payload from format 3.11, and the directory's own-row `$SI+0x58` below it. |
> | `UpdateObjectTableWorker` | Writes a changed table's new root reference and root data into its Object Table row, during the checkpoint's tree update (`UpdateBoundTrees` → `CommitBoundSetUpdate` on Windows 11 24H2; on Windows 10 1803 through `PrepareBoundSetUpdate` → `UpdateObjectTableForBoundSet` → `UpdateObjectTable`). |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> on every driver build with symbols (stored by the 26100 and Insider builds, not by 17134) and on the 124 ReFS volumes
> of the corpus (both copies, every volume of 3.10 and later; zero on 3.4, 3.7 and 3.9); in the change journals of the
> 42 corpus images that have one, no directory OID is issued twice. The 16-byte key, its high half 0, is measured on 176,788 rows
> of both copies on the same volumes (one copy, the second of one volume, reads rows of another shape).

Now:

> in Windows 10 1803, Windows 11 24H2 and the first three Insider builds (stored by Windows 11 24H2 and those Insider
> builds, not by Windows 10 1803) and on the test volumes
> (both copies; stored on every volume of 3.10 and later, zero on 3.4, 3.7 and 3.9); in the change journals measured, no
> directory OID is issued twice. The 16-byte key, its high half 0, is measured on both copies of the same volumes, except one copy of one volume, whose
> rows have another shape.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> > about 40 seconds on a volume with ~27,000 objects. If you need the assurance, run `integrity`.

Now:

> > about 40 seconds on a volume with tens of thousands of objects. If you need the assurance, run `integrity`.

Kept only here.

---

Was:

> **6 of 6 transitions as predicted**.

Now:

> **every transition as predicted**.

Kept only here.

---

Was:

> Across **15 volumes** (4K and 64K clusters, ReFS 3.4 through 3.14, 2 GB to 2 TB, including a 4Kn volume) the
> **maximum** value of `u64 @0x18` equals the active checkpoint's own LSN at `CHKP+0x70` **exactly**, which is what

Now:

> Across the volumes measured (4K and 64K clusters, ReFS 3.4 through 3.14, 2 GB to 2 TB, a 4Kn volume among them) the
> **maximum** value of `u64 @0x18` equals the active checkpoint's own LSN at `CHKP+0x70` **exactly**, which is what

Kept only here.

---

Was:

> rather than inferred: the digest recomputes over the referenced page on **34,108 of 34,108** rows corpus-wide (the 20
> exceptions are all on one known-damaged volume family).

Now:

> rather than inferred: the digest recomputes over the referenced page on every row measured outside one known-damaged
> volume family, which holds the exceptions.

Kept only here.

---

Was:

> The counts behind the text:
>
> - `+0x00` = 2, `+0x04` = 0, `+0x08` = 0x18 and `+0x0C` = 0x30 on every row measured (the four header words are
>   constant);
> - the six `(value_length, payload_offset, trailer)` triples: (88, 80, 8) ×86,707, (80, 80, 0) ×1,052,
>   (248, 200, 8) ×1,044, (112, 104, 8) ×204, (240, 200, 0) ×179, (104, 104, 0) ×45;
> - the root-page digest at `+0x48` recomputes on 34,108 of 34,108 rows; the 20 mismatches are on one known-damaged
>   volume family.
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: the source the text names, where it names one.

---

## structures/page_header.md

Was:

> The counts behind the text:
>
> - page+0x40 = 0 on 137,444 of 137,444 MSB+ pages, all versions and cluster sizes;
> - the volume signature: 65,630 of 65,630 page visits (65,406 distinct pages) of the live trees of the 124 ReFS
>   volumes of the corpus carry the volume's own; 3,547 pages of 9 other signatures on 36 images were an earlier
>   volume's, and the other 933 with another value were deduplication index content, a live file's never-written run
>   (24) or a text file (1);
> - the LCN slots equal the reaching reference's LCNs on 66,153 of 66,153 pages walked on 117 volumes (51,921 virtual,
>   14,232 physical); slots 1-3 are 0 on 9,693 of 9,693 own pages of nine 64 KiB volumes.
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: the source the text names, where it names one.

---

## structures/page_references.md

Was:

> The Windows 10 driver (build 17134) writes the 104-byte size as a constant and copies each root reference at that
> size, whatever the digest length; no driver of ReFS 3.7 or 3.9 was read. The inner B+-tree rows on these volumes are

Now:

> The Windows 10 1803 driver writes the 104-byte size as a constant and copies each root reference at that
> size, whatever the digest length; the Windows 11 21H2 and 22H2 drivers (formats 3.7 and 3.9) were not read for it. The inner B+-tree rows on these volumes are

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The Windows 11 driver reads 0x2A only when the boot sector's flags at 0x2C carry 0x40, and uses CRC64 otherwise (17134

Now:

> The Windows 11 driver reads 0x2A only when the boot sector's flags at 0x2C carry 0x40, and uses CRC64 otherwise (Windows 10 1803

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> test with a corrupted metadata page on that driver is held. The 26100 builds verify through `CmsChecksumBase` /

Now:

> test with a corrupted metadata page on that driver is held. The Windows 11 24H2 verify through `CmsChecksumBase` /

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The counts behind the text:
>
> - the 104-byte root references: 156 of 156 verify, on the 12 corpus volumes formatted at 3.4 (9), 3.7 (1) and 3.9 (2);
> - the Object-Table page references measured are 34,311, on 89 volumes; the digest of the row the reader uses matches
>   on 33,883 of 33,883; of the remaining references (all superseded rows) 408 still match and 20 do not; duplicate rows
>   occur on 4 of the 89 images.
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: the source the text names, where it names one.

---

## structures/reparse_points.md

Was:

> OID (frozen when the file is relocated), not merely the current parent, is disk-proven on 881 relocated
> reparse objects — all indexed at their creation directory, none at their current parent (881/881); the never-moved
> files sit at their creation directory on 262/262 rows across 13 images. The index identity (OIDs 0x540 / 0x541, schema 0x160,

Now:

> OID (frozen when the file is relocated), not merely the current parent, is disk-proven on the relocated
> reparse objects measured — all indexed at their creation directory, none at their current parent; the never-moved
> files sit at their creation directory. The index identity (OIDs 0x540 / 0x541, schema 0x160,

Also kept in: errata E67.

---

## structures/reverse_index.md

Was:

> The type is not a format version: the 17134 driver (Windows 10 1803) writes only type 1, and the 26100 driver

Now:

> The type is not a format version: the Windows 10 1803 driver writes only type 1, and the Windows 11 24H2 driver

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> more type 0x20 rows than names (on the corpus volumes with moved records: 15 of 34 directories on one, 32 of 149 on
> another); elsewhere each row has a record beside it, except 65 Format A rows on two volumes (the
> `win11refs2tmillionsofactions` images, whose checkpoint roots fail their digests, and `labM_after_rebuilt`).

Now:

> more type 0x20 rows than names (on two test volumes: 15 of 34 and 32 of 149 directories); elsewhere each row has a
> record beside it, except 65 rows on two damaged or rebuilt test volumes.

Kept only here.

---

## structures/schema_table.md

Was:

> The row's own `key_len` field reads **4**, on every Schema-Table row measured: 598 rows over 10 volumes
> spanning formats 3.4, 3.7, 3.9, 3.10, 3.14 (4 KiB and 64 KiB clusters, SHA-256), an Insider build and an
> upgraded volume — key-length histogram `{4: 598}`, **0 rows with an 8-byte key**. A key reads as the bare

Now:

> The row's own `key_len` field reads **4**, on every Schema-Table row measured,
> over formats 3.4, 3.7, 3.9, 3.10, 3.14 (4 KiB and 64 KiB clusters, SHA-256), an Insider build and an upgraded volume:
> **no row has an 8-byte key**. A key reads as the bare

Kept only here.

---

Was:

> | 0x110 / 0x170 / 0x120 | An older set for a file's record / a directory's own row / a data stream, used by the 17134 driver on a volume whose boot sector lacks flag 0x04 ([VBR](vbr.md)); no corpus object carries them | v3.4-Insider |

Now:

> | 0x110 / 0x170 / 0x120 | An older set for a file's record / a directory's own row / a data stream, used by the Windows 10 1803 driver on a volume whose boot sector lacks flag 0x04 ([VBR](vbr.md)); no corpus object carries them | v3.4-Insider |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - An object created under an older format keeps its old id until it is opened on a volume of format 3.6 or later. The
>   driver then moves its table to the current id: it rewrites the id, or re-keys the table's rows when the key format
>   changed.
> - So a volume upgraded from 3.4 to 3.14 holds both: on the upgraded volumes of the test corpus, 1,221 file records and
>   199 directory own rows still carry an older id.

Now:

> - An object created under an older format keeps its old id until **a mount that is not write-protected** opens it on a
>   volume of format 3.6 or later. The driver then moves its table to the current id: it rewrites the id, or re-keys the
>   table's rows when the key format changed. The re-key writes no time (read on the Windows 11 24H2 driver; in our tests the converted directories kept their times and their rows'
>   values byte for byte, and listing a directory converted that directory but not the directories listed in it); the
>   id rewrite was not read for times. Only the new
>   root page's checkpoint clock and, while the log holds it, the conversion's log record date it. In the driver's code
>   (read on Windows 11 24H2 and the first Insider build; not tested on a write-protected device), a mount of a device
>   that answers "write-protected" (a write blocker that does so, for example) converts nothing; by that reading a
>   converted object's key form shows that a writable mount opened it after the upgrade, not that it was written to.
> - So a volume upgraded from 3.4 to 3.14 holds both: on the upgraded volumes measured, file records and directory own
>   rows still carry an older id.

Kept only here.

---

Was:

> - The roles: the mount's three slots (file, data stream, directory) set by format version in `RefsMountVolume`, on
>   every driver build read (17134 to Insider 29683); the upgrade on open in `OpenRefsObjectForFcb` (26100.9444); 0x140 created for
>   OID 0x530 by `RefsSecurityInitialize`, 0x150 / 0x160 by `InitializeVolumeInfoTable` / `InitializeReparseIndexTable` (26100.9444);
>   0x110 / 0x120 / 0x170 used by 17134 only without the boot-sector flag 0x04.
> - On disk: every record of the 124 ReFS volumes of the corpus (820,293 records) carries its format's id, the older ids

Now:

> - The roles: the mount's three slots (file, data stream, directory) set by format version in `RefsMountVolume`, in
>   Windows 10 1803, Windows 11 24H2 and the first Insider build; the upgrade on open in `OpenRefsObjectForFcb` (Windows 11 24H2); 0x140 created for
>   OID 0x530 by `RefsSecurityInitialize`, 0x150 / 0x160 by `InitializeVolumeInfoTable` / `InitializeReparseIndexTable` (Windows 11 24H2);
>   0x110 / 0x120 / 0x170 used by Windows 10 1803 only without the boot-sector flag 0x04.
> - On disk: every record of the test volumes carries its format's id, the older ids

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   The data streams' `$DATA` records carry 0x1A0 on 3.7 and 3.10 and 0x200 on 3.14 (3,197 records).

Now:

>   The data streams' `$DATA` records carry 0x1A0 on 3.7 and 3.10 and 0x200 on 3.14.

Kept only here.

---

## structures/security_descriptors.md

Was:

> over the descriptor's bytes on every descriptor of the corpus (4,405 on 124 volumes), so a descriptor where the two

Now:

> over the descriptor's bytes on every descriptor measured, so a descriptor where the two

Kept only here.

---

## structures/supb.md

Was:

> same +0x68, or the device is write-protected (26100.8115, read once). On the volume measured, the checkpoint activity

Now:

> same +0x68, or the device is write-protected (Windows 11 24H2, read once). On the volume measured, the checkpoint activity

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> only the two backups (a tie keeps N−2). Read twice on 17134, 26100.8115, .9444, .9549 and Insider 29574, the primary

Now:

> only the two backups (a tie keeps N−2). Read twice on Windows 10 1803, Windows 11 24H2 and an Insider build, the primary

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The counts behind the text: the generation at SUPB+0x68 reads 1, and the self-descriptor offset at +0x78 reads 0xD0,
> on 372 of 372 copies of 124 volumes. The self-descriptor length is 0x68 on all 48 copies of the 16 volumes formatted at
> 3.4, 3.7 or 3.9 (four of them upgraded to 3.14), 0x30 on the 312 copies of the 104 volumes formatted at 3.10 or later
> without SHA-256, and 0x48 on the 12 copies of the 4 SHA-256 volumes. The bytes 0x80-0xBF and those after the
> self-descriptor read 0 on all 372 copies; the driver functions that read, check, choose, move and repair the copies
> address neither at a fixed offset, and read them only as part of the whole cluster.
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: the source the text names, where it names one.

---

## structures/system_oids.md

Was:

> Present from v3.10 onwards. The driver creates it at mount when it is absent, so an upgraded volume gets it at its
> first mount by a 3.10 or later driver. It is the table in which the driver's heat engine (`CmsVolumeHeatEngine`) keeps
> its I/O metrics, one generation at a time: a generation is opened every 600 seconds by default and kept when the volume
> had I/O in it, and a dismount closes one more. At most 720 generations are kept (five days of 10-minute generations);
> the oldest are trimmed.
>
> | Row | Size | Content |
> |-----|------|---------|
> | Key | 16 bytes | The value's first 16 bytes: the generation's time (FILETIME), then the u64 below |
> | Generation totals | 80 bytes | Two per generation: +0x08 is 0 or 1 (the driver's read/write type), then seven 64-bit totals |
> | Container metrics | 44 bytes | One per container and direction with I/O: +0x08 is the container number × 2 plus the read/write bit, then two counters and a 32-bit map |
>
> The table's root data holds the number of generations (u32 at +0x04).
>
> **What it tells.** The generation times record when the volume had I/O: on a volume mounted for hours they step by
> 600 seconds, and a mount of a few minutes leaves about one generation. Each container row says which
> part of the volume had I/O in that generation. The one volume measured that was formatted with heat gathering
> disabled holds generations too (3). The table can be empty: it holds no generation on 16 of the 112 corpus volumes of 3.10 and later. Not
> decoded: what the counters and the map count, and which read/write value is which.

Now:

> Present from v3.10 onwards: the table in which the driver's heat engine keeps its I/O metrics, one generation at a
> time. Its rows, its root data and what it tells are on its own page: [Heat Engine Table](heat_engine_table.md).

Kept only here.

---

Was:

> OIDs" are read on 26100.9444.

Now:

> OIDs" are read on Windows 11 24H2.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The heat engine table (OID 0x30) is read in the driver's heat engine (`CmsVolumeHeatEngine::Initialize`, `Persist`,
> `TrimPersistedEntries`, on every symbolled 26100 and Insider build held) and measured on all 112 corpus volumes of 3.10 and
> later: schema 0xe130 at its root, two total rows per generation, the generation count in its root data, and 600-second
> steps on the volumes mounted for hours.

Now:

> The heat engine table (OID 0x30): see [Heat Engine Table](heat_engine_table.md).

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> The counts behind the text: OID 0x30 is present on all 112 corpus volumes of 3.10 and later and absent on all 12 of 3.4 / 3.7 / 3.9; the Change Journal's file id is 0x501 on the 36 corpus volumes with a journal; the two copies of
> every failover pair hold the same rows on every volume measured.
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: the source the text names, where it names one.

---

## structures/trash_table.md

Was:

> Otherwise `RefsDeleteAllMinstoreStreams` and `RefsDeleteObject` delete it in place, in the same transaction (the
> Windows 11 driver, refs.sys 26100 and Insider; the ReFS 3.4 driver reparents through another routine, whose
> condition is not read).

Now:

> Otherwise `RefsDeleteAllMinstoreStreams` and `RefsDeleteObject` delete it in place, in the same transaction
> (Windows 11 24H2 and the first Insider build; the ReFS 3.4 driver reparents through another routine, whose condition
> is not read).

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> 1. **`RefsDeleteFile` → `DeleteFileOnDisk`** (`DeleteDirectoryOnDisk` for a directory): removes the name from its parent directory B+-tree (through `RefsRemoveLink` when the file's record is split, 26100.8115) and decides whether the object goes through the Trash (`RefsCheckDataSetsForDeletion`).

Now:

> 1. **`RefsDeleteFile` → `DeleteFileOnDisk`** (`DeleteDirectoryOnDisk` for a directory): removes the name from its parent directory B+-tree (through `RefsRemoveLink` when the file's record is split, Windows 11 24H2) and decides whether the object goes through the Trash (`RefsCheckDataSetsForDeletion`).

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> 3. **Background `TrashCleanerWorkItemMethod` → `CmsTrashTable::DeleteFileTable`**: Frees data extents and removes the file table. Runs in a background work item, queued when the transaction that moved the table into the Trash commits, and at mount for the rows left in the table (17134, 26100.9444).

Now:

> 3. **Background `TrashCleanerWorkItemMethod` → `CmsTrashTable::DeleteFileTable`**: Frees data extents and removes the file table. Runs in a background work item, queued when the transaction that moved the table into the Trash commits, and at mount for the rows left in the table (Windows 10 1803, Windows 11 24H2).

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> chain is decompiled end to end, with the gate that decides whether it runs (`RefsCheckDataSetsForDeletion`: 26100.9444
> read twice, 26100.8115 and Insider 29574 once; 17134 reparents through `MsReparentChildTableToTrash`, its condition
> not read). The key was read twice in the driver, on different builds, and checked on the three files the corpus logs show going through the Trash; every page of the corpus whose header names the Trash table was read, on the 124 readable corpus volumes (none

Now:

> chain is decompiled end to end, with the gate that decides whether it runs (`RefsCheckDataSetsForDeletion`: read three times in Windows 11 24H2
> and once in an Insider build; Windows 10 1803 reparents through `MsReparentChildTableToTrash`, its condition
> not read). The key was read twice in the driver, on different builds, and checked on the three files the corpus logs show going through the Trash; every page whose header names the Trash table was read, on every readable test volume (none

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

## structures/upcase_table.md

Was:

> Its content is the same on every volume measured: the 124 corpus volumes, formats 3.4 to 3.14, both cluster sizes.

Now:

> Its content is the same on every volume measured: formats 3.4 to 3.14, both cluster sizes.

Kept only here.

---

Was:

> The logical-array shape (65,536 × 2-byte entries, 131,072 bytes, 973 non-identity mappings), the B+-tree encoding (387
> rows on 4 KiB clusters, 27 on 64 KiB) and the byte-for-byte identical content are decoded from the disk across the
> corpus: on all 124 ReFS volumes (117 with 4 KiB clusters, 7 with 64 KiB) and both copies, the data rows concatenate to
> 65,536 entries, 973 of them non-identity, with one SHA-256; the count row reads 65,536 on the 56 volumes whose key-1 row
> was read. The pair's read order (OID 0x08 when both copies are good) was read on 17134, 26100.8115, .9444, .9549 and
> Insider 29574; on every corpus volume both copies verify and hold equal rows.

Now:

> The logical-array shape (65,536 × 2-byte entries, 131,072 bytes, 973 non-identity mappings), the B+-tree encoding (387
> rows on 4 KiB clusters, 27 on 64 KiB) and the byte-for-byte identical content are decoded from the disk: on every test
> volume, both cluster sizes and both copies, the data rows concatenate to the same 65,536 entries; the count row reads
> 65,536 wherever it was read. The pair's read order (OID 0x08 when both copies are good) was read on Windows 10 1803, Windows 11 24H2 and
> the first Insider build; on every volume measured both copies verify and hold equal rows.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

## structures/usn_journal.md

Was:

> **Source info.** refs.sys copies the flags from the handle into the record (`RefsMarkHandle` -> `RefsCommonWrite`
> -> `RefsWriteUsnJournalChanges`, read on 26100.8115, 26100.9444 and Insider 29574). No corpus journal carries a
> non-zero value, which shows that no process of the corpus set them, not that the field is unused.

Now:

> **Source info.** In the driver's code, refs.sys copies the flags from the handle into the record (`RefsMarkHandle` ->
> `RefsCommonWrite` -> `RefsWriteUsnJournalChanges`, read on Windows 11 24H2 and the first Insider build), and, as
> Windows 11 24H2's code reads, a record keeps only the flags all its changes had. This reading is not confirmed on
> disk: in our tests, writes through handles marked with `FSCTL_MARK_HANDLE` still left 0, and no journal we read
> carries a non-zero value. So a 0 shows neither that no process marked its handle nor that the field is unused.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> | $RECYCLE.BIN creation | Not a deletion signal: on the test volume whose 23 captures were kept, `$RECYCLE.BIN` is in the root from the first capture, before any file was deleted |

Now:

> | $RECYCLE.BIN creation | Not a deletion signal: on a test volume captured repeatedly, `$RECYCLE.BIN` is in the root from the first capture, before any file was deleted |

Kept only here.

---

Was:

> `+0x30`, `+0x38`, `+0x40`, `+0x48`. On all 21 corpus volumes that have a journal, exactly one row matches
> and **all four equal the sum of the `$J` extents' clusters** — across 32, 64 and 128 MiB allocations, both

Now:

> `+0x30`, `+0x38`, `+0x40`, `+0x48`. On every volume measured that has a journal, exactly one row matches
> and **all four equal the sum of the `$J` extents' clusters** — across 32, 64 and 128 MiB allocations, both

Kept only here.

---

Was:

> | Deactivated | Varies | `$J` stays as it was: deactivating changes only the driver's in-memory state, and deleting the journal removes its file as a file delete (26100.9444) |

Now:

> | Deactivated | Varies | `$J` stays as it was: deactivating changes only the driver's in-memory state, and deleting the journal removes its file as a file delete (Windows 11 24H2) |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> A recreated journal is not proof of intent: the driver creates a journal through one control code only, 0x900E7
> (`FSCTL_CREATE_USN_JOURNAL`, which `fsutil usn createjournal` sends), for any caller whose volume handle passes one
> access check (`RefsCreateUsnJournal`, 26100.9444), so the recreation does not say which program asked. It does mean
> **absence of a record in the journal is not evidence the operation did not happen**, and a
> timeline built from it starts at the recreation, not at the volume's birth, apart from the earlier records that
> survive (listed under the boundary statement).

Now:

> A restarted or re-created journal is not proof of intent: the driver creates a journal through one control code
> only, 0x900E7 (`FSCTL_CREATE_USN_JOURNAL`, which `fsutil usn createjournal` sends), for any caller whose volume handle
> passes one access check (`RefsCreateUsnJournal`, Windows 11 24H2), so the restart does not say which program asked,
> and a restamp at a mount is the driver's own. It does mean **absence of a record in the journal is not evidence the
> operation did not happen**, and a timeline built from it starts at the restart, not at the volume's birth, apart from
> the earlier records that survive (listed under the boundary statement).
>
> ### Deleting the journal
>
> `fsutil usn deletejournal` deactivates the journal at once: each file's change not yet written to `$J` is dropped
> without being written (read in the Windows 11 24H2 driver, not measured). The journal file is then deleted like any
> file, or at its last close if it is still open. Nothing in that code clears its clusters, so its old records stay in
> free space until the clusters are reused (not measured: one lab found nothing of a deleted journal). Windows also
> deletes the journal by itself when its self-healing must destroy the journal's own file, and never creates a journal
> again by itself.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> is copied. Read on 17134, 26100.8115/.8521/.8972/.9444/.9549 and Insider 29574; the cache manager's later write of

Now:

> is copied. Read on Windows 10 1803, Windows 11 24H2 and an Insider build; the cache manager's later write of

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   Object Table, but no directory holds a name for it, so it has no path either. On the same installation
>   **about 4 % of the records**, under about a hundred such directories. Its remaining contents can still be read —

Now:

>   Object Table, but no directory holds a name for it, so it has no path either. On our one real installation
>   **~4 % of the records**, under about a hundred such directories. Its remaining contents can still be read —

Kept only here.

---

Was:

> - The others (**about 42 %** on that installation) get a path, because their parent directory exists in the

Now:

> - The others get a path, because their parent directory exists in the

Kept only here.

---

Was:

> move** — while the Parent file ID at 0x18 follows the parent — is disk-proven on 1,858 cross-directory `RENAME_OLD_NAME`/`RENAME_NEW_NAME`
> pairs across nine v3.14 volumes (File ID unchanged in every case) and corroborated in the driver
> (`RefsMoveFile` migrates only the FileId-resolution index, never the stored reference). The record length range and the
> `pad8` rule are measured corpus-wide (driver minimum 80 (0x50), observed 80–408 B, 8-byte aligned). The
> USN ↔ `$SI+0x40` LastUsn link is both decompiled and disk-proven — on `winsider` 13,550 of 13,550 in-window
> LastUsns of the current journal resolve to a `$J` record naming that file (after a restart at USN 0, stale

Now:

> move** — while the ParentFileReferenceNumber at 0x18 follows the parent — is disk-proven on the cross-directory `RENAME_OLD_NAME`/`RENAME_NEW_NAME`
> pairs measured on v3.14 volumes (FileRef unchanged in every case) and corroborated in the driver
> (`RefsMoveFile` migrates only the reverse index, never the stored reference). The record length's
> `pad8` rule is the driver's own arithmetic where it builds a record, and it holds on every record measured (minimum 80 (0x50), records of at least 408 B seen, 8-byte aligned). The
> USN ↔ `$SI+0x40` LastUsn link is both decompiled and disk-proven — on a real Windows installation's volume every in-window
> LastUsn of the current journal resolves to a `$J` record naming that file (after a restart at USN 0, stale

Kept only here.

---

Was:

> (`RefsSetupUsnJournal`, `RefsWriteFcbUsnRecordToJournal`) and verified on disk. The `$Max` layout is measured on
> the 21 corpus volumes that have a journal (content offset 12, MaximumSize equal to the `$J` allocation and
> AllocationDelta 0 on all 21); its UsnJournalID was compared with the journal id `fsutil` reports on one lab volume,

Now:

> (`RefsSetupUsnJournal`, `RefsWriteFcbUsnRecordToJournal`) and verified on disk. The `$Max` layout is measured on
> every volume measured that has a journal (content offset 12, MaximumSize equal to the `$J` allocation and
> AllocationDelta 0); its UsnJournalID was compared with the journal id `fsutil` reports on one lab volume,

Kept only here.

---

Was:

> **observed, not assumed**: across 14 corpus journals all 338,439 records sit at their USN modulo the
> allocation, and on the one volume whose journal has wrapped — a highest USN of 2.22 windows, every record's USN

Now:

> **observed, not assumed**: every record measured sits at its USN modulo the
> allocation, and on the one volume whose journal has wrapped — a highest USN of 2.22 windows, every record's USN

Kept only here.

---

Was:

> The counts behind the text:
>
> - record length: on `winsider` (217,892 records) the maximum is 408 B and 1,779 records exceed 312 B (320 B ×488,
>   328 ×379, 336 ×741, 344 ×119, 352 ×4, 360 ×4, 368 ×2, 384 ×38, 408 ×4); `winsiderv2`, a later capture of the same
>   volume, reaches 408 B with 1,644 over 312;
> - the absent parent: 234 records on each of `lab314_main`, `lab314_main_step3` and `lab314_main_step3_dirty`;
> - the USN restart, on `lab314_main`: `fsutil queryjournal` shows the id `0x01dd3e1feaee8191` with `Next Usn 0`,
>   then `First USN 0, Next USN 3142048`; afterwards 8 of 4,680 files' `$SI+0x40` LastUsn point at another object's
>   record, and 38 more at no record;
> - the source info at `+0x3C`: 0 on every record of 38 corpus journals;
> - the on-disk File ID example: record 0 of `lab314_main`'s journal, at physical `0x19008000`;
> - the File ID across moves: 1,858 real cross-directory moves, the File ID unchanged in every case;
> - the ring, on the one wrapped journal (`winsider`): all 217,892 records at their USN modulo the window, the older
>   generation at offsets 7,352,320–33,554,168 and the newer at 0–7,350,976 (the write head at about 7.35 MB of the
>   32 MiB window); 75,448 of them are dated before the journal's own creation time;
> - `FullPath` on that installation (217,892 records): `<oid 0x…>` on 118,172 (54.2 %), `<unlinked 0x…>` on 8,931
>   (4.1 %) under 108 directories, a path on 90,597 (41.6 %), of which 192 carry no name;
> - the Change Journal entry's value length: 704 B on 30 of the 43 corpus volumes that have one; 856 B on 6 (images of
>   one volume), 3016 B on 4, and 720 B, 800 B and 3576 B on one each;
> - the 4 KiB framing: 7 journals (332,745 records), 0 records across a 4 KiB boundary; 10,499 inter-record gaps, the
>   largest 1,216 B (on `winsider`), and in 10,498 of 10,499 the next record would not have fitted in the gap.
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>
> <!-- findings: AP_CHJN_001, AP_CHJN_002, AP_CHJN_004, FS_OTBL_005, GN_ARCH_RA_002, MD_EFS_RA_001, MD_EFS_RA_002, MD_LK_RA_003, MD_LK_RA_004, MD_SF_RA_002, MD_SI_RA_013, MD_SI_RA_015, MD_USN_RA_001, MD_USN_RA_002, MD_USN_RA_003, MD_USN_RA_004, MD_USN_RA_007, MD_USN_RA_008, MD_USN_RA_009, MD_USN_RA_010, MD_USN_RA_011, MD_USN_RA_012, MD_USN_RA_016, MD_USN_RA_017, MD_USN_SA_001, MD_USN_SA_003, MD_USN_SA_004, MD_USN_SA_005, MD_USN_SA_006 -->
>

Also kept in: the source the text names, where it names one.

---

## structures/vbr.md

Was:

> A sector 0 that reads is used whatever it holds, and one that fails the boot-sector tests fails the mount; no driver
> code compares the two copies (read on 17134, 26100.9444 and Insider 29574).

Now:

> A sector 0 that reads is used whatever it holds, and one that fails the boot-sector tests fails the mount; no driver
> code compares the two copies (read in Windows 10 1803 and Windows 11 24H2; an Insider build the same).

Kept only here.

---

Was:

> | 03 0E | 3 | 14 | Win11 24H2 / Insider 29574 |

Now:

> | 03 0E | 3 | 14 | Win11 24H2 (and an Insider build) |

Also kept in: master A.1 (version values).

---

Was:

> This field is set at format time, and an upgrade does not change it (the two upgrades measured). No 26100.9444
> boot-sector write path assigns it; `refsutil fixboot` rewrites it.

Now:

> This field is set at format time, and an upgrade does not change it (the two upgrades measured). No boot-sector write path
> read in Windows 11 24H2 assigns it; `refsutil fixboot` rewrites it.

Also kept in: master A.1 (row 0x48; refsutil fixboot).

---

Was:

> refs.sys 26100 and Insider read it only when the flags at 0x2C carry 0x40, and use CRC64 otherwise; 17134 never reads

Now:

> Windows 11 24H2 and the first Insider build read it only when the flags at 0x2C carry 0x40, and use CRC64 otherwise; Windows 10 1803 never reads

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> | 2 | 0x04 | Schema set: with it the 17134 driver mounts the volume with the schema set 0x180 / 0x1A0 / 0x190 (file, data stream, directory), without it with an older set (0x110 / 0x120 / 0x170); 26100.9444 refuses a volume below 3.6 without it. Set at format time; on every volume measured whose flags were not edited by hand | v3.4 |

Now:

> | 2 | 0x04 | Schema set: with it the driver of Windows 10 1803 mounts the volume with the schema set 0x180 / 0x1A0 / 0x190 (file, data stream, directory), without it with an older set (0x110 / 0x120 / 0x170); the Windows 11 24H2 driver refuses a volume below 3.6 without it (as read). Set at format time; on every volume measured whose flags were not edited by hand | v3.4 |

Also kept in: master A.1c (flag 0x04); register FS_VBR_RA_015.

---

Was:

> | 6 | 0x40 | Native v3.10+ format: refs.sys 26100 and Insider read the checksum selector 0x2A only when it is set | v3.10 |

Now:

> | 6 | 0x40 | Native v3.10+ format: the drivers of Windows 11 24H2 read the checksum selector 0x2A only when it is set (the first Insider build too) | v3.10 |

Also kept in: master A.1c (flag 0x40).

---

Was:

> The run-time writers of 0x01 and 0x10 are read on 17134 and 26100.9444, those of 0x80 on 26100.9444 (17134 has
> none). The format bits 0x20 and 0x40 kept their values across the two upgrades measured (3.4 to 3.14 and 3.9 to

Now:

> The run-time writers of 0x01 and 0x10 are read in Windows 10 1803 and Windows 11 24H2, that of 0x80 in Windows 11
> 24H2 (Windows 10 1803 has none). The format bits 0x20 and 0x40 kept their values across the two upgrades measured (3.4 to 3.14 and 3.9 to

Also kept in: master A.1c (the flag writers).

---

Was:

> `RefsHardlinksSupported` (win11 refs.sys 10.0.26100.8115, `14008f034`) is a single comparison:

Now:

> `RefsHardlinksSupported` (read in Windows 11 24H2) is a single comparison:

Also kept in: master A.1c (RefsHardlinksSupported).

---

Was:

>   `InitializeVcbFromBootSector` (26100 and Insider) does not read 0x2A and gives the volume CRC64; it also extracts

Now:

>   `InitializeVcbFromBootSector` (Windows 11 24H2 and the first Insider build) does not read 0x2A and gives the volume CRC64; it also extracts

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> - **Insider boot volume**: the test corpus's Insider 29574 boot volume (the C: drive that machine booted from) also
>   holds `00 00 00` at 0x00: the boot does not go through a jump in the VBR.

Now:

> - **Insider boot volume** (an Insider build is a development build): the Insider boot volume measured (the C: drive
>   the machine booted from) also holds `00 00 00` at 0x00: the boot does not go through a jump in the VBR.

Also kept in: master A.1 (row 0x00).

---

Was:

>   puts 64 MiB in its copy of the container size, and a writable mount writes that back to the boot sector (read on
>   26100.8115/.9549, 26100.9444 and 17134).

Now:

>   puts 64 MiB in its copy of the container size, and a writable mount writes that back to the boot sector (read in
>   Windows 10 1803 and Windows 11 24H2).

Also kept in: master A.1 (row 0x40).

---

Was:

> The counts behind the text:
>
> - VBR size `0x0200` on 124 of 124 volumes;
> - the 4Kn volumes are `lab314_4kn` and `lab314_4kn_step2` (626 of 626 files verified against the operator's SHA-256
>   inventory); the three cluster geometries were measured on `lab314_4kn` (4096 x 1), `lab314_main` (512 x 8) and
>   `lab314_64k` (512 x 128);
> - flag 0x04 on 122 of 122 volumes of the regression corpus whose flags were not edited by hand (2026-11-21; the two
>   without it are the two images whose flags were edited by hand);
> - the hard-link flag against the presence of hard links (a type-0x40 backing whose link count, `$SI+0x70`, is 2 or more),
>   over the 124 ReFS volumes of the regression corpus (2026-11-21): on the 123 with an intact VBR, 74 with the bit set
>   and hard links, 37 with the bit set and none, 12 with the bit clear and none; the one volume with hard links and
>   the bit clear (17 linked files) is `win11refs2tmillionsofactions_aftersalvage_fixboottest.raw`.
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: master A.1 row 0x14 (the VBR size count); register FS_VBR_RA_015 (the flag 0x04 count).

---

## structures/volume_info.md

Was:

> - A v3.4 volume carrying driver version 3.14 was last mounted writable by a 26100-era driver.

Now:

> - A v3.4 volume carrying driver version 3.14 was last mounted writable by a Windows 11 24H2-era driver.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> read-only mount nor at any later write. The two copies of the pair hold the same rows on the 117 ReFS volumes of
> the corpus.

Now:

> read-only mount nor at any later write. The two copies of the pair hold the same rows on every volume
> measured.

Kept only here.

---

## tools/forefst.md

Was:

>   digest in its parent's page reference (on the corpus's 60 GiB Windows Insider boot volume `files` took 135 s with it
>   and 109 to 114 s without). At exit it says how many pages it checked and how many did not match, naming the first

Now:

>   digest in its parent's page reference (on a 60 GiB Windows system volume `files` took about a fifth longer with it). At exit it says how many pages it checked and how many did not match, naming the first

Kept only here.

---

Was:

>   (`RedoDeleteTable` — opcode 0x0f, and 0x2d on Insider 29683 — shown `(object table destroyed)`). A row is a whole
>   log payload, so the destroyed table is not necessarily the directory or file the row names, and a move in the same
>   payload as a table deletion is labelled `DELETE`. A name removed with no new name for it is `ENTRY_REMOVE`

Now:

>   (`RedoDeleteTable` — opcode 0x0f, and 0x2d on the third and fourth Insider builds — shown `(object table destroyed)`)
>   and the table is not rebuilt at its place in the same transaction. On a volume upgraded to ReFS 3.14, refs.sys
>   rebuilds an old object's table with new keys and a new schema id when a mount that is not write-protected opens
>   it: that row is `TABLE_REKEYED` (`object table rebuilt in place, schema 0x190 → 0x1f0`), and the object is
>   not deleted. Its time is the latest time of its other records, or none: the rebuild writes the object's data back
>   with its earlier times, which do not date the row. A `DELETE` row shows the entry its transaction removes: the
>   deleted name, in its directory. It has no time of its own (`TimeBefore` and `TimeAfter` give the two times around
>   it), and a row that holds a table deletion and a move or rename is labelled `DELETE`, the pair named after
>   `also`. A name removed with no new name for it is `ENTRY_REMOVE`

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>   (CHKP +0x70; not tested by the 17134 driver);

Now:

>   (CHKP +0x70; not tested by the Windows 10 1803 driver);

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> **What each signal means, and how often it fires.** Base rates measured over the corpus in a single pass. They are
> corpus averages dominated by small purpose-built lab volumes: on the corpus's one **real Windows installation** the
> copy signature fires on nearly every file (about 95 %), because installing an operating system
> produces it. The counts are in the [Evidence](#evidence) section.

Now:

> **What each signal means, and how often it fires** on the test volumes, measured in a single pass. The test volumes
> are mostly small purpose-built lab volumes: on a **real Windows installation** the copy signature fires on nearly
> every file, because installing an operating system produces it. The counts are kept in the project's records (`analysis/site_values.md`).

Kept only here.

---

Was:

> | Signal | Meaning | Base rate (about) | Weight |

Now:

> | Signal | Meaning | How often | Weight |

Kept only here.

---

Was:

> | `HARDLINK_MACB_MISMATCH` | two names of one file disagree on Created ([above](#timestomp--timestamp-anomaly-detection)). Journal-independent; its absence means nothing | **0.04 %** | **HIGH** |

Now:

> | `HARDLINK_MACB_MISMATCH` | two names of one file disagree on Created ([above](#timestomp--timestamp-anomaly-detection)). Journal-independent; its absence means nothing | < 0.1 % (our tests) | **HIGH** |

Kept only here.

---

Was:

> | `CHANGE_LATE` | change time post-dates create/modify | 22 % | MEDIUM **only without** `PRE_FORMAT` |
> | `PRE_FORMAT` | created before this volume existed | 23 % | **INFO** (ambiguous — see below) |
> | `CREATE_GT_MODIFY` | created after the last write | 1 % | **INFO** |
> | `ROUND_TIMESTAMPS` | whole-second Created **and** Modified | 0.04 % | INFO alone; never lifts a tier |

Now:

> | `CHANGE_LATE` | change time post-dates create/modify | ~1 % on lab volumes, ~90 % on the real installation (our tests) | MEDIUM **only without** `PRE_FORMAT` |
> | `PRE_FORMAT` | created before this volume existed | ~1 % on lab volumes, ~45-93 % on the real installation (our tests) | **INFO** (ambiguous — see below) |
> | `CREATE_GT_MODIFY` | created after the last write | ~1 % on lab volumes, ~5 % on the real installation (our tests) | **INFO** |
> | `ROUND_TIMESTAMPS` | whole-second Created **and** Modified | ~0.1 % or less (our tests) | INFO alone; never lifts a tier |

Kept only here.

---

Was:

> Measured: the two occur together on almost every file that carries `CHANGE_LATE`; `CHANGE_LATE` occurs **without**
> `PRE_FORMAT` on 0.33 % of the files carrying `CHANGE_LATE`, all on the one real Windows installation. Read as
> corroboration, the pair would flag about **22 %** of the corpus and **95.4 %** of that real Windows volume at MEDIUM
> or above — a flag on almost every file of an installed system. Under these tiers that volume's reviewable set is a
> few hundred HIGH and a few hundred MEDIUM rows, against roughly 115,000.

Now:

> Measured: on the lab volumes the two always occur together. `CHANGE_LATE` occurs **without** `PRE_FORMAT` only on our
> one real Windows installation: on its first capture on a few hundred files whose access control, name or hard links
> changed after the installation (the journal records that operation for nearly all of them), on its second capture,
> taken months later, on about half of the files, from one servicing operation over the component store whose journal
> records were already overwritten. Read as corroboration, the pair would flag ~1 % of the lab volumes' files and
> ~45-93 % of the real installation's at MEDIUM or above — a flag on most files of an installed system. Under these
> tiers the first capture's reviewable set is a few hundred HIGH and a few hundred MEDIUM rows, against more than a
> hundred thousand; on the second, that servicing operation puts about half of the files in MEDIUM, so a MEDIUM row
> there is read with the other files changed in the same minutes.

Kept only here.

---

Was:

>   cost follows the volume's size; measured on this project's host: at most 6.4 s on the 101 ReFS volumes up to 8 GiB measured,
>   134 s and 250 s on the two 60 GiB ones, **25.5 min on a 2 TiB volume** (about 1.44 GB/s), about 3.2 h projected
>   for 15 TiB; the scan prints its progress.

Now:

>   cost follows the volume's size; measured on this project's host: seconds on volumes up to 8 GiB, a few minutes on 60 GiB ones,
>   **25.5 min on a 2 TiB volume** (about 1.44 GB/s), about 3.2 h projected for 15 TiB; the scan prints its progress.

Kept only here.

---

Was:

> The counts behind the text:
>
> - `mlog --parse`: the rows whose file records give no pair, on the corpus: 406 rows of 3.4 volumes and 119 of 3.14
>   volumes; checked against the two operation logs, the moves and renames both read: 698 (the public sample) and 242
>   (the lab volume);
> - `timestomp` base rates (2026-09-06, 96 images, 521,060 files): `PRE_FORMAT` 22.67 %, `CHANGE_LATE` 22.32 %,
>   `CREATE_GT_MODIFY` 1.04 %, `HARDLINK_MACB_MISMATCH` 0.04 %, `ROUND_TIMESTAMPS` 0.04 %; `CHANGE_LATE` with
>   `PRE_FORMAT` 115,936 times, without it on 384 files (0.33 % of `CHANGE_LATE`), all on the real Windows
>   installation (120,617 files), where the copy signature alone covers 95.4 % of the files and 95.7 % carry at least
>   one signal; its reviewable set: 324 HIGH and 336 MEDIUM (measured with 1.13.0, 2026-09-21); the back-dating lab
>   volume's generator log records 74 timestamp-setting actions per replay;
> - `integrity --checksums`: the real Windows installation has about 27,000 Object-Table rows;
> - the corpus's storage: 55 TB apparent against 58 GB allocated (2026-09-06);
> - `deleted`'s recovery pass: 197.5 s and 401.0 s on the two Windows Server Insider system volumes of the test corpus;
> - the holes note: on the lab volume, 996 of 1,020 files have holes inside their data range;
> - `ObjectRef` of a directory (`OID:0x0`) against the change journal's reference: 589 directories, no counterexample;
> - `FileAttributes` against the operator's PowerShell inventory on `lab314_main` (4,684 common paths): 490 rows differ
>   on exactly the two bits (26 directories, 464 files), 1 further row for another reason;
> - `IsSparse`: over 936,277 rows on 117 images, 137 are sparse; `AllocatedSize < FileSize` holds on 58 of them, 22
>   have `AllocatedSize == FileSize` and 57 have `AllocatedSize > FileSize`, so it fails on 79 of 137 (57.7 %).
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: the source the text names, where it names one.

---

## tools/internals.md

Was:

> 4. **The checkpoint** (`checkpoint_select`): the driver's rule, read on 17134, 26100.8115, .8521, .8972, .9444,
>    .9549 and Insider 29574 (`ReadLatestCheckpoint` with `ChooseCheckpointRecord`):

Now:

> 4. **The checkpoint** (`checkpoint_select`): the driver's rule, read in Windows 10 1803, Windows 11 24H2
>    and the first, second and third Insider builds (`ReadLatestCheckpoint` with `ChooseCheckpointRecord`):

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>      tests apply (an offset plus a length is summed as each build sums it, `_chkp_sum`: wrapping at 32 bits on 17134
>      and 26100.x, read on .8115 and .9711; in 64 bits on Insider 29574);

Now:

>      tests apply (an offset plus a length is summed as each build sums it, `_chkp_sum`: wrapping at 32 bits in Windows 10 1803
>      and Windows 11 24H2; in 64 bits in the first Insider build);

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

>      copy is read if it can be), and the output says what the 26100 driver's strict first pass would do.

Now:

>      copy is read if it can be), and the output says what the Windows 11 24H2 driver's strict first pass would do.

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> (`MlLogOpenLog`, read on 26100.9818).

Now:

> (`MlLogOpenLog`, read on Windows 11 24H2).

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> their number not known. Every ReFS volume of the corpus holds records of its
> own log, the fewest 56, so no volume of the corpus is in that state. `_mlog_missing_why` words what the image says of the

Now:

> their number not known. Every test volume holds records of its
> own log, so none is in that state. `_mlog_missing_why` words what the image says of the

Kept only here.

---

Was:

> | `checkpoint_select` | `ReadLatestCheckpoint`, `ChooseCheckpointRecord<0>`: slot order, skip a failing copy, switch only on a strictly greater `+0x60` | 17134, 26100.8115, .8521, .8972, .9444, .9549, Insider 29574 |
> | `parse_supb` | `CmsVolume::ReadSuperBlock`, `ChooseSuperBlock`: the first valid copy, replaced only by a later one with a strictly higher `+0x68` when the chosen copy is not the primary | 17134, 26100.8115, .9444, .9549, Insider 29574 |

Now:

> | `checkpoint_select` | `ReadLatestCheckpoint`, `ChooseCheckpointRecord<0>`: slot order, skip a failing copy, switch only on a strictly greater `+0x60` | Windows 10 1803, Windows 11 24H2, an Insider build |
> | `parse_supb` | `CmsVolume::ReadSuperBlock`, `ChooseSuperBlock`: the first valid copy, replaced only by a later one with a strictly higher `+0x68` when the chosen copy is not the primary | Windows 10 1803, Windows 11 24H2, an Insider build |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> | `_system_table_copy` | `MsCreateDurableFailoverTableObject`: both object records of a pair looked up, neither copy a primary | 26100.8115 |

Now:

> | `_system_table_copy` | `MsCreateDurableFailoverTableObject`: both object records of a pair looked up, neither copy a primary | Windows 11 24H2 |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> | the opcode tables | `PerformRedo`'s dispatch | 17134, 26100.x, Insider |
> | `mlog_tail_check` | `MlLogOpenLog` (a log begun after another), the wrap of the data area | 26100.9818 |

Now:

> | the opcode tables | `PerformRedo`'s dispatch | Windows 10 1803, Windows 11 24H2, the first to fourth Insider builds |
> | `mlog_tail_check` | `MlLogOpenLog` (a log begun after another), the wrap of the data area | Windows 11 24H2 |

Also kept in: driver_register.md (the builds read); the master's per-build notes.

---

Was:

> | Blocks without a record inside the volume's log are a finding; `mlog --stats` counts them | `mlog_interior_check`, `MLogSplit.own` | `mlog_tail_check` covers the newest record to the log end only: with 4,096 of 4,824 blocks zeroed below the newest record a log read clean |

Now:

> | Blocks without a record inside the volume's log are a finding; `mlog --stats` counts them | `mlog_interior_check`, `MLogSplit.own` | `mlog_tail_check` covers the newest record to the log end only: with 4,096 of its 4,824 blocks zeroed below the newest record (a planted test) a log read clean |

Kept only here.

---

## tools/metadata_bundles.md

Was:

> The counts behind the text: searching for the payloads' bytes zeroed 2 of the 8 inline payloads of its test volume;
> on `win11refsmini` (the banner's sample) all 8 inline payloads also occur in its MLog pages, and its bundle's
> `summary --json` / `integrity --json` (partition at 16 MiB) differ from the image's only in `image`, which names the
> bundle; the extract example is a bundle of `win11refstestmftecmd`; the identical-output test covered six volumes.
>

Now:

> The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
> off these pages, in the project's records: `analysis/site_values.md` in the repository.
>

Also kept in: the source the text names, where it names one.

---

## tools/migration.md

Was:

> | `mlog --parse`, `mlog --csv`, `timeline` | An MLog row whose only time came from a record that rewrites part of a row (a file's inline bytes, its sizes), or from an inserted row that holds no record, has no time now, or the time of another of its records (232 of 886,813 rows over the test corpus, on five volumes) | Nothing, unless a script keyed on such a row's time |

Now:

> | `mlog --parse`, `mlog --csv`, `timeline` | An MLog row whose only time came from a record that rewrites part of a row (a file's inline bytes, its sizes), or from an inserted row that holds no record, has no time now, or the time of another of its records (~0.03 % of ~900,000 rows in our tests, on five volumes) | Nothing, unless a script keyed on such a row's time |

Kept only here.

---

Was:

> `win11refs2tsnapshots`, `wininsiderrefs8gtest2` and `win11refstestmftecmd`, and on the ReFS 3.4 volume
> `win10refs2tspecials`.

Now:

> `win11refs2tsnapshots`, `wininsiderrefs8gtest2` and `win11refstestmftecmd`, and on a ReFS 3.4 volume.

Kept only here.
