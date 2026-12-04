# The auditor's final-delta readings: predictions before the corpus census

Written 2026-12-03T21:45:33Z (`date -u`), before the census script was written or any image was read. Source: the
auditor's final-delta check (`../../auditor/review_1142/final_delta/forefst-1.14.2-final-delta-check.md`, sections 3
and 6; 34 images). The census is `subrecord_census.py` here; the dev set first (`../../devset/devset.lst`), then the
corpus (`analysis/verification/corpus.lst`, the two images left out by exact name). Each prediction can fail.

## What the records already say (checked first)

- **The data-area size (F14).** Master section C.2c row 0x04 was corrected by **E153** (filed 2026-11-12): "the size of
  the type's content ... a value can be longer than 12 + its data area" -- measured on 16 `$EA` values only; E153's
  scope says "whether +0x04 is the content's size on the other sub-record types is not measured here". The site pages
  were not swept: seven tables still say "value length - 12" (`REPARSE_POINT.md`, `OBJ_LINK.md`, `NAMED_DATA.md`,
  `DATA.md`, `SNAPSHOT.md`, `I30_INDEX.md` (3.7 table), `directory_entries.md` :193), and two hexfig captions
  (`file_record_win11refstestmftecmd.json` "the value length - 12"). The tool does not use the rule: it reads the
  reparse buffer by its own ReparseDataLength (`_extract_reparse_from_resident`, `_reparse_buffer_target`) and the EA
  chain to the end of the value (`parse_ea_chain`, E153's scope).
- **The 72-byte index entry, 0x44.** Master C.3 row 0x44: the reparse tag on the 84-byte form, "the 72-byte form not
  read" (E181). Driver, read now: 17134 `RefsUpdateDirectoryLink` (:175029) and 22000 / 22621
  `RefsAddFileNameIndexEntry` (22621 :192963) write the 72-byte value as the file id (FCB+0x08, +0x10) then the FCB's
  block +0x70..+0xA7; 26100.9444 `RefsAddFileNameIndexEntry` (:127230) writes the 84-byte form's +0x40 from FCB+0x98
  (u64), and its `RefsComputeStandardInformationFromFcb` writes `$SI+0x54` (the tag) from FCB+0x9C (:158681). The
  readers (17134 :173839, 22621 `ComposeDirIndexEntry` :8498) copy a pointer entry's 72 bytes into the in-memory entry
  whose +0x44 the resident branch fills from `$SI+0x54`. So the 72-byte form's +0x44 is the slot of the tag; that the
  older FCB's +0xA4 holds the tag is by the layout's correspondence, not read.
- **The 3.4 object-link value, 0x08.** The master has no table for the 3.4 form (C.0b gives the 3.7 form only); the
  page's 3.4 table came from the 1.14.1 docs. No 17134 constant 0x1000C was found; the writer was not identified.

## Population

Every leaf row of every tree the walker reaches with verified references (`../../census/rawwalk.py`; roots, then every
object the Object Table lists). In a directory table (rows keyed 0x30 / 0x10 / 0x40): the index entries (key type
0x30, key flags 2) and the embedded records (key flags 1, type 0x10, type 0x40), whose sub-records are the rows of the
record's embedded node when the node is a leaf (a record whose node has pages below is counted, not followed). Rows
with row flag 0x40 are counted and skipped.

## Predictions

**F14, the shared 12-byte header** (types 0x80 inline, 0x90, 0xB0, 0xC0, 0xD0, 0xE0, 0xF0, 0x100, and the 3.4 object
link 0x38 without a marker; D = u32 +0x04, L = the value's length):
- P1. D <= L - 12 on every row of every type: no row whose data area runs past its value.
- P2. D = L - 12 on every `$I30` (0x90) and named-stream (0xB0) row of the 3.7 form; L - 12 - D = 8 on every row of
  the 3.4 form (key without a marker).
- P3. On every reparse row (0xC0), D = the reparse buffer's size: 8 + ReparseDataLength (u16 at +0x10) for a
  Microsoft tag (bit 31 set), 24 + ReparseDataLength otherwise.
- P4. On every EA row (0xE0), D = the EA chain's length (the sum of the entries' NextEntryOffset, E153).
- P5. The bytes from 12 + D to the value's end are zero on every row where L - 12 > D.
- P6. u32 +0x08 = 0x0C on every row of those types, except the 3.4 object link, where it is 0x0001000C on every row
  (u16 0x000C, then u16 0x0001); its u32 +0x00 = 0.

**The 72-byte index entry** (key type 0x30, key flags 2, value 72 bytes; the 84-byte form measured the same way, as
the control):
- P7. u32 +0x44 is non-zero exactly when the attributes (+0x40) carry 0x400, on every entry.
- P8. Where it is non-zero, it equals the tag (`$SI+0x54`) of the object's own record: a directory's own row (type
  0x10) in the table of the OID at +0x08, a file's backing (type 0x40, keyed by +0x00) in the table of the OID at +0x08.

**The two sizes the captions give as "not decoded":**
- P9. The 3.4 object-link key is 14 bytes on every row of that form; its bytes +0x0C..+0x0D are zero.
- P10. The heat engine table (object 0x30) root page: the bytes between the 0x28-byte descriptor and the node header
  are 512 bytes, u32 +0x00 of them 0, on every volume that lists object 0x30.

A failed prediction is reported as it is, with its counterexamples; no prediction is edited after the run.
