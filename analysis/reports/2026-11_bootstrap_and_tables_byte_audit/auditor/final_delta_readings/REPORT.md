# The auditor's final-delta readings, measured on the corpus

2026-12-03 (the lead). The auditor's final-delta check (`../../auditor/review_1142/final_delta/`) gave three readings
from 34 images and asked for each to be confirmed on the corpus, prediction first. Predictions: `PREDICTION.md`
(21:45:33Z, before any image was read). Census: `subrecord_census.py` over `../../census/rawwalk.py` (verified
references only); dev set first (`devset*`), then `analysis/verification/corpus.lst`, the two images left out by exact
name. Run 1 21:49:38Z-22:01:42Z (`run1/`); run 2 (the same script plus a padding counter) `corpus*`. No page, record,
register entry or tool was changed.

**Population.** 124 ReFS volumes read (the four `win11refs2tmillionsofactions*` images with the Container Table's root
read without its digest, as in every 1.14.2 census); 5 images hold no readable ReFS volume (2 NTFS, 2 without a ReFS
partition, 1 BitLocker). By format: 3.4 9, 3.7 1, 3.9 2, 3.10 2, 3.14 103, upgraded to 3.14 4 (3 from 3.4, 1 from
3.9), and 3 hand-edited version stamps (3.15 1, 6.66 2; not formats, E96). In the directory tables (schema 0x130):
every index entry, and the sub-records of every embedded record (file record, directory's own row, backing), the
child pages of an embedded index node included (E73; the auditor's census stopped there, so it saw no reparse row
below 3.14).

## 1. The data-area size (F14)

**Already in the records.** E153 (2026-11-12) corrected master C.2c: the field is "the size of the type's content",
measured then on 16 EA values only. The site pages were never swept for it: seven tables still say "value length − 12".

| Type | Rows | D = L − 12 | Value longer | Bytes after the content |
|---|---|---|---|---|
| 0x80 `$DATA`, inline | 563,522 | all | 0 | -- |
| 0x90 `$I30`, 3.7 value (140 bytes) | 86,448 | all | 0 | -- |
| 0x90 `$I30`, 3.4 value (148 bytes) | 395 (382 with a 3.4 key, 13 with a 3.7 key on upgraded volumes) | 0 | all, by 8 | zero on all |
| 0xB0 named stream / snapshot, 3.7 key | 5,521 | all | 0 | -- |
| 0xB0, 3.4 key | 200 | 188 | 12, by 8 | zero on all |
| 0xC0 reparse point | 4,091 (all formats, 3.4 included) | 1,915 | 2,176, by 1, 2, 4, 6 or 7 | zero on all |
| 0xD0 `$EA_INFORMATION` | 48,377 | all | 0 | -- |
| 0xE0 `$EA` | 48,377 | 20,220 | 28,157, by 4 | zero on all |
| 0xF0 | 43 | all | 0 | -- |
| 0x100 `$EFS` | 33 | all | 0 | -- |
| 0x38 object link, 3.4 form | 382 | 100 | 282, by 2, 4 or 6 | zero on all |

- **No row has D > L − 12** (P1 held).
- **What D is:** the reparse buffer's size, 8 + its ReparseDataLength (every tag a Microsoft tag), on 4,091 of 4,091
  reparse rows (P3 held); the EA chain's length, counted entry by entry without D, on 48,377 of 48,377 EA rows, and
  `$EA_INFORMATION` +0x10 of the same record on all (P4 held). So: **the size of the content that follows the header;
  the value can be longer, and the bytes after the content are zero** (P5 held: zero on 31,022 of 31,022 longer rows).
- **P2 failed in part:** the 3.4 named-stream rows were predicted 8 bytes longer on every row; 188 of 200 are not (12
  are). And 13 `$I30` rows with a 3.7 key keep the 148-byte 3.4 value on the upgraded volumes.
- **Padding (run 2):** see section 5.
- **The tool is unaffected:** it reads the reparse buffer by its own ReparseDataLength (`_extract_reparse_from_resident`)
  and the EA chain to the end of the value (E153's scope).

## 2. The 3.4 object link: +0x08 and the key

- **+0x08 reads 0x0001000C on 382 of 382 rows** (318 on the 9 volumes of 3.4, 64 on the upgraded ones): u16 0x000C,
  then u16 0x0001. On the other 757,007 rows of the shared-header types, +0x08 = 0x0C, and +0x00 = 0 (P6 held). The
  page's 3.4 table gives "0x08, 4 bytes, Content offset, 0x0C"; master C.2c says "Always 0x0C". Who writes the 1: not
  found in 17134 (no constant 0x1000C; the writer of the 0x38 row not identified). **Superseded the same evening by
  E216:** 17134's `RefsAllocAndFormatResidentAttribute` sets the byte +0x0A when its caller passes a sixth argument, as
  `RefsAddNameToParent` does for the 0x38 row.
- **The key is 14 bytes on 382 of 382:** u64 the value's length (all), u32 the type 0x38, then 2 bytes, zero on all
  (P9 held).

## 3. The 72-byte index entry, +0x44

- **The reparse tag.** On the 2,175 72-byte entries (3.4 300, 3.7 362, 3.9 964, upgraded 549), +0x44 is non-zero
  exactly when the attributes carry 0x400 (P7 held), and on each of the 355 that do, it equals `$SI+0x54` of the
  object's own record (P8 held: 355 of 355, all 0xA000000C; 70 on 3.7, 190 on 3.9, 95 upgraded). The control: on the
  84-byte form the same on 2,132 of 2,132 (master C.3 counts 2,140 from another population).
- **Driver:** 17134 `RefsUpdateDirectoryLink` (:175029) and 22000 / 22621 `RefsAddFileNameIndexEntry` (22621 :192963)
  write the 72 bytes as the file id then the FCB's block +0x70..+0xA7, the block 26100.9444 writes for the 84-byte
  form's first 72 bytes (from +0x68; +0x44 = FCB+0x9C, which `RefsComputeStandardInformationFromFcb` writes to
  `$SI+0x54`, :158681). The readers (17134 :173839, 22621 `ComposeDirIndexEntry` :8498) copy the 72 bytes into the
  in-memory entry whose +0x44 the resident branch fills from `$SI+0x54`.
- **Not seen:** a 3.4 entry with 0x400 (none on the corpus); any tag but the symlink's on the 72-byte form.

## 4. The heat engine table's root data

512 bytes, u32 +0x00 = 0, on 112 of 112 volumes that list object 0x30 (every volume of 3.10 and later; P10 held).

## 5. Padding (run 2)

Run 2 (22:03:05Z-22:12:22Z) gives the same counts as run 1 on all 129 images outside its two new counters.
- **Padded to 8 bytes** (the value = the header + D rounded up to a multiple of 8, the extra bytes zero) on every row of
  0xC0 (4,091), 0xD0 and 0xE0 (48,377 each), 0xF0 (43), 0x100 (33), the 3.4 object link (382) and the 3.7 `$I30`
  value (86,448, where D = 128 is already a multiple of 8).
- **Not padded** (the value ends with the content) on inline `$DATA` (98,278 of its 563,522 rows have D not a multiple of
  8, and L = 12 + D on all) and on the 0xB0 rows with a 3.7 key.
- **8 bytes more** on the 3.4 `$I30` value (D = 128, 148 bytes) and on 12 3.4-key 0xB0 rows (the other 188 end with
  their content). That their D is a multiple of 8 is not the cause: the auditor (final-delta2 check, section 3.2) shows
  they are one row per volume formatted at 3.4, the `$R` attribute of the system file `Reparse Index` (object 0x520,
  D = 48, content zero) -- an attribute the 17134 builder wrote with a name, as `$I30`; the other 188 are user named
  streams, written by a path that does not pad. To be tested on the corpus in 1.14.3.

The pages need only the field's meaning and "the value can be longer"; the padding by type is for master C.2c.

## 6. What changes, where (nothing applied)

**Defects** (a page or the master states something false):
1. "value length − 12": `REPARSE_POINT.md` (false on 2,176 of 4,091 rows), `OBJ_LINK.md` 3.4 table (282 of 382),
   `NAMED_DATA.md` and `directory_entries.md` :193 (12 rows of 3.4). True as stated on `DATA.md` (inline),
   `SNAPSHOT.md` (snapshots) and the `I30_INDEX.md` 3.7 table, which say it of one type: those cells gain the
   definition, keeping their value.
2. `OBJ_LINK.md` 3.4 value, 0x08: split into 0x08 (2 bytes) content offset 0x0C and 0x0A (2 bytes, not decoded) 1.
3. Master C.2c row 0x08 "Always 0x0C": add the 3.4 object link.
4. An erratum (E216) for 1-3, extending E153's scope; a 7j row retiring "value length − 12".

**Readings that replace "not decoded"** (no false statement today):
5. `directory_entries.md` 72-byte table, 0x44: the reparse tag (no longer bold: the row is then the same as on the
   84-byte form); the sentence after the table and the lead "share the first 0x44 bytes" follow. Master C.3 row 0x44.
6. `OBJ_LINK.md` 3.4 key: "(format 3.4; 14 bytes)" and a row 0x0C (2 bytes) 0.
7. `system_oids.md` heat root data: "(512 bytes)"; master section N.

## 7. Applied (2026-12-03), and the review

The maintainer chose (a), everything now: erratum E216 and the edits of section 6 (ledger PV21). A read-only review of
them (`REVIEW_E216.md`, ledger PV22) found one error of the lead's -- E181 had NOT read the 72-byte form (its amendment
says so); the master row "not read" was right, and this census is the first reading -- and further places to correct,
including rows the Windows 11 writer of a 0x38 `$OBJ_LINK` built on the volumes upgraded from 3.4 (`c6/`: 17 rows, 12
distinct), which the records said were never found. All corrected; see the review's table.
