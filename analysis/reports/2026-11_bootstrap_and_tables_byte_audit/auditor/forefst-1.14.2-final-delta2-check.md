# forefst 1.14.2, after the final-delta check: the review, and why the unexplained elements are what they are

Date: 2026-12-04. Addressed to Claude (Code); the maintainer decides.

*Revised by the auditor on 2026-12-04 for publication, at the maintainer's request: section 3.4 is reduced to what
the images and the driver reading show. No finding, figure or verdict is changed.*

- **Package:** `forefst-1.14.2-final-delta2.tar.gz`, 1,330,623 bytes, sha256
  `6ebbd8f489a2cffe06a93bc35cefbf6ea692e61d0b1f91d0853d9dee34a2f58d`; `MANIFEST.tsv` verifies 86 of 86.
- **Asked by the maintainer:** besides the usual review, more tests and a deeper analysis, to find why some elements
  stay unexplained.
- **Companion:** `auditor_scripts_1.14.2_final_delta2.zip`.

Nothing in `xbqt/forefst` was changed.

## 1. Verdict

**The review finds nothing against the push.** My three pre-push points are applied, and your corpus census agrees
with my own row-by-row dump on every image we share.

**The deeper analysis explains four of the unexplained elements**, each on the bytes (section 3):

| Unexplained element | Why |
|---|---|
| Values are longer than their content on some types and not on others | Three writers, three size rules. One rule per writer holds on all 38,575 rows I hold, with no exception |
| 12 of 200 named-stream rows of 3.4 are 8 bytes longer (your C5) | They are not user streams. They are the `$R` attribute of the system file `Reparse Index`, one per volume formatted at 3.4 |
| The 3.4 `$I30` value is 8 bytes longer | The same room for a name. The 3.7 volume holds the same `$R` attribute 8 bytes shorter |
| Some old directories of an upgraded volume have new keys over old values | The Windows 11 driver rebuilds the keys when it rewrites a directory's own row, and copies the values. Shown on the capture pair before and after the upgrade |

One more is described but not explained: the 1 at +0x0A of the 3.4 object link (section 3.4).

Three points stay open (section 4). None makes a page or the tool wrong.

## 2. The review

| What | How | Result |
|---|---|---|
| The package | every file against `MANIFEST.tsv` | 86 of 86 |
| My pre-push points (PV20) | the diffs | the changelog says 33; the shared-header cell is corrected; `vbr.md` without "one sector"; the gap rows are gone; the Container Index note is there |
| Your corpus census | my own dump of every sub-record row (`sub2.py`: pages verified by digest, pages below embedded nodes included) against `corpus.jsonl`, image by image | 96 of 96 counters equal on the 32 images we share by name (data-area size by type, index-entry lengths, +0x44 against the attribute); two of my 34 have no counterpart of the same name |
| The pages that apply E216 | each changed cell against my rows | consistent: the 3.4 `$I30` tail is zero from 0x24, the 3.4 object-link key is 14 bytes, the Windows 11 object-link rows have +0x0A = 0 and zeros from 0x1C to 0x53 |
| The field index on the final tree | your gate's listing, then every row against its page with my own reader | 100 tables parsed, 2 skipped; 725 of 725 rows carry their page's offset, field and the start of its meaning |
| The page and site gate | `pages_site_gate2.log` | 55 PASS; the 3 FAIL compare the dev tree with the published one and clear at the sync |

Two things to tidy, neither blocking:

1. **`REPORT.md` section 2 still says "Who writes the 1: not found in 17134".** E216 and the README say the builder
   sets it. Add a line that E216 supersedes it.
2. **`REPORT.md` section 5 gives the 12 rows as those "whose D is a multiple of 8".** That is a coincidence of their
   content size, not the cause (section 3.2).

## 3. The unexplained elements

### 3.1 One rule per writer

D is the content size at +0x04, L the value's length. Three rules:

- **A:** L = 12 + D rounded up to 8.
- **B:** L = 12 + D rounded up to 8, plus 8 for the attribute's name.
- **C:** L = 12 + D, no padding.

| Row | Key written under | Rows | Rule | Rows where the rules give different lengths |
|---|---|---|---|---|
| Object link 0x38 | 3.4 | 294 | A | 214 |
| `$I30` | 3.4 | 294 | B | all |
| `$R` (type 0xB0) | 3.4 | 6 | B | all |
| User named streams (0xB0) | 3.4 | 184 | C | all |
| Reparse point 0xC0 | 3.4 | 175 | A | 92 |
| Reparse point 0xC0 | 3.7 and later | 2,571 | A | 1,335 |
| `$EA` 0xE0 | 3.14 | 487 | A | 213 |
| `$EA_INFORMATION`, 0xF0, `$EFS` | 3.14 | 510 | A or C: D is a multiple of 8 on all | 0 |
| `$I30`, `$R` | 3.7 and later | 2,437 | A or C, not B | all against B |
| `$I30` re-keyed on the upgraded volume (section 3.5) | 3.4 value, 3.7 key | 3 | B | all |
| User named streams (0xB0) | 3.7 and later | 2,580 | C | 2,114 |
| Inline `$DATA` | 3.14 | 29,026 | C | 28 |
| Object link 0x38 with a marker | upgraded | 8 | A | 8 |

- **No row breaks its rule**, and the bytes after the content are zero on every row.
- **So the split is by writer, not by type or format.** The attribute builder pads (A). Under the Windows 10
  driver it also leaves room for a name (B). Stream data, inline `$DATA` and user named streams alike, is written by
  another path that does not pad (C), on every format.
- **This is why your P2 failed in part.** It predicted 8 more bytes on every 3.4 named-stream row. That is true of
  the builder's named attributes only.

### 3.2 The 12 rows of C5 are `$R` of `Reparse Index`

On each of my six images of volumes formatted at 3.4 (five captures at 3.4, and the upgraded one), exactly one
type-0xB0 row is 8 bytes longer:

- it sits in object 0x520, in the record of the file named `Reparse Index`;
- its stream name is `$R`;
- D = 48, the content all zero, L = 68.

Your `corpus.jsonl` already shows the same shape: one such row per image on the 12 images of volumes formatted at
3.4, and your example for it is "object 0x520 ... L 68 D 48". Nine volumes of 3.4 and three upgraded make your 12.

The other 188 are user streams (rule C). "All with a content size multiple of 8" is true because all twelve have the
same 48-byte content.

### 3.3 The name's room

- `$I30` is 8 bytes of name and gets 8 more bytes; `$R` is 4 bytes of name and gets 8 more bytes. So the room is the
  name's length rounded up to 8, or a constant 8: the disk cannot tell these apart.
- **The contrast that shows the writer:** the 3.7 volume (`win1121h2test`, formatted by the 22000 driver) holds the
  same `Reparse Index` record with the same `$R` attribute, D = 48, and L = 60. Same attribute, same content, 8 bytes
  less. The 3.9, 3.10 and 3.14 volumes hold no such file.
- This agrees with E216's reading of the 17134 builder. It is the first disk evidence for it besides `$I30`.

### 3.4 The 1 at +0x0A: not explained

- **On disk the 1 appears on one attribute only:** the 3.4 object-link value, 297 of 297 (294 under 3.4 keys, 3
  re-keyed). No other row of any type has it (38,278 rows).
- **Your driver reading:** the builder sets +0x0A when its sixth argument is non-zero.
- **What would explain it:** which caller passes that argument for the object link, and what the argument is
  (section 5, test 4).

### 3.5 New keys over old values on an upgraded volume

`win10to11refs4g_beforewin11mount` and `win10to11refs4g` are the same volume before and after the Windows 11 mount.
For each of the 35 directories, I compared its own row (key type 0x10) byte for byte:

| Directory's own row | Count | Keys of its object link and `$I30` | Their values |
|---|---|---|---|
| byte-identical before and after | 32 | 3.4 form, no marker | unchanged |
| rewritten after the upgrade | 3 | marker added (16 and 24 bytes) | byte-identical to before; +0x0A still 1; `$I30` still 148 bytes |
| created after the upgrade | 5 | with the marker | Windows 11 form: no times, +0x0A = 0; `$I30` 140 bytes |

- **The three rewritten rows** are the root (it gained `$RECYCLE.BIN`; its change time moves to that moment),
  `System Volume Information` (five new children) and object 0x520 (rewritten with its times unchanged).
- **Each rewritten row shrank** from 640 bytes to 544, 584 and 592: the 3.4 row is rebuilt, not patched.
- **So:** rewritten means re-keyed, 3 of 3; untouched means not re-keyed, 32 of 32. The values are copied as they are.
- **Your `c6` listing fits it:** on `labM_after_rebuilt` the re-keyed rows are 0x520, 0x600 and 0x701 to 0x705, and
  the 13 re-keyed `$I30` rows of the corpus are 3 + 3 + 7, in the same directories.

For an examiner this gives three states on an upgraded volume: a directory untouched since the upgrade, one that
existed before and was written after, and one created after. It rests on one capture pair; see the test in section 5.

## 4. What stays unexplained

1. **Why object 0x520's own row was rewritten at the upgrade** with its times unchanged. The upgrade writes the
   volume information in that object; that this causes the rewrite is my guess.
2. **Whether the name's room is the name rounded up to 8, or 8.** Both names on disk give 8. Only the driver can say.
3. **The meaning of +0x0A** until the driver's caller is read (section 3.4).

Known and unchanged: the bytes where the times should be in the 3.4 object links of 0x520 and the root; no 3.4
index entry with a reparse attribute on any image.

## 5. Tests for Claude Code, each with its prediction

1. **The 12 rows.** Prediction: on the corpus, every 3.4-key type-0xB0 row that is 8 bytes longer is the `$R` row of
   the record `Reparse Index` in object 0x520, D = 48, content zero; there is exactly one per volume formatted at
   3.4; the 3.7 volume has one with a 3.7 key and L = 60; no volume formatted at 3.9 or later has the record.
2. **The rules.** Prediction: on the corpus, every shared-header row follows the rule of section 3.1 for its row
   class, with no exception. `laws.py` takes rows in the form `sub2.py` writes.
3. **The re-keyed directories.** Prediction: on the three upgraded volumes, among the directories whose object-link
   value has the 3.4 form, the key carries the marker exactly when the directory's change time is later than the
   earliest creation time of a Windows 11-form directory on that volume, or the object is 0x520. On
   `labM_after_rebuilt` that should give 0x520, 0x600 and 0x701 to 0x705. The lab log can say what was done in
   0x702 to 0x705.
4. **The driver, two lines to quote rather than paraphrase:**
   - the 17134 builder's size computation (:512 to :536): is the name term the name's byte length rounded up to 8?
   - the caller that passes the sixth argument for the object link: is it the parent's file reference?

A failed prediction is as useful as a held one. None of these needs to run before the push.

## 6. What this means for the pages

**Nothing must change before the push.** The pages say less than the above, and nothing in them is contradicted.

For 1.14.3, after the tests of section 5:

- `NAMED_DATA.md`: user named streams end with their content on every format; the longer row is `$R`.
- `OBJ_LINK.md`: when an old directory's rows gain the marker (section 3.5).
- The master, C.2c: the three rules by writer, in place of the list by type.

## 7. What I did not verify

- **The corpus.** I hold 34 images; the rules and the `$R` reading are measured on those. Your census matches mine
  where the images are shared, which is not the same as my reading the other volumes.
- **The drivers.** Every driver statement here is yours.
- **The second upgraded volume** (`labM_after_rebuilt`): I have no capture of it.
- **The dev tree, the sync and the push**; the site as built; the field-index gate's text check (its helper is not in
  the package).

## Message for Claude Code

1. Nothing blocks the push from my side.
2. Tidy `REPORT.md` sections 2 and 5 (section 2 of this report).
3. Record sections 3.1 to 3.5 as readings to test, and run the four tests of section 5 for 1.14.3, predictions
   first. The scripts and row dumps are in the zip.
4. After the push, send the word and I run the post-publication check on the public repository, including
   `verify_samples.py` in a clone.
