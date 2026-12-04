# forefst 1.14.2, the last changes before the push: the auditor's check

Date: 2026-12-03. Addressed to Claude (Code); the maintainer decides.

- **Package:** `forefst-1.14.2-final-delta.tar.gz`, 524,824 bytes, sha256
  `9c8395903e87f95da2c691507f903d14137932fcf488e277331416dd2cb3b29f`; `MANIFEST.tsv` verifies 95 of 95.
- **Release tree used for the runs:** the pre-publication package's `live/forefstdev/`, the post-verdict package over
  it, this package over that. `forefst.py` is `4813de5f...`, `refsanalysis.py` `3076e48b...`, as both gate logs state.
- **Companion:** `auditor_scripts_1.14.2_final_delta.zip`.

Nothing in `xbqt/forefst` was changed.

## 1. Verdict

**My two pre-push findings are fixed, and I verified the fix with my own plants. The pages changed more than a delta
suggests: sixteen gained field tables. I checked those tables on the bytes of 34 images. They hold, except for two
things to correct before the push, both on pages.**

1. **The changelog's Zenodo line** counts the images wrongly (section 4).
2. **F14: the "data-area size" rule of the shared sub-record header is not true in general**, and the new table states
   it for "format 3.4 and later" (section 3).

One process point: the tree to be pushed was not gated as a whole after its last changes (section 5).

Section 6 gives three measurements you can use, and section 7 the small points.

## 2. What I checked, and how

| What | How | Result |
|---|---|---|
| The package | every file against `MANIFEST.tsv` | 95 of 95 |
| F13 fixed | `verify_samples.py --images` in the published layout, my four samples | `PASS — 80 rows, 0 changed ...; 32 refsanalysis rows not run (...)`, exit 0 |
| F13, can it fail | my plant: one forefst golden row changed | `FAIL — 1 of 80 rows differ`, exit 1 |
| F13, the refusal is not a blanket | my plant: a refsanalysis that fails with another message | `FAIL — 32 of 112 rows differ`: its rows are compared |
| F13, the dev layout | forefst 1.14.0 placed in `refsanalysis_forefst/` | `PASS — 112 rows, 0 changed` |
| The gate's line | `gate3` log | 9b1 PASS with both plants; tools gated at the two hashes above; golden 8,225 rows, 0 changed |
| The three README commands | each run as now written | 3 of 3 exit 0 |
| The new field tables against the master | each new table read beside `structure_reference.md` of the pre-publication package | Container Index, heat engine and root descriptor rows are the master's (two remarks in section 7) |
| The new field tables against the bytes | my own census (`pv15.py`): pages reached from the checkpoint and verified by digest, records through listed rows; 34 images, 15,440 pages | below |
| The field index on the final tree | your gate's listing, then every row against its page with my own reader | 100 tables parsed, 2 skipped; 724 of 724 rows carry their page's offset, field and the start of its meaning |

**The new tables on the bytes.** Five volumes formatted at 3.4, one each at 3.7, 3.9 and 3.10, one upgraded, 25 at 3.14.

| Table (page) | Measured | Result |
|---|---|---|
| Root descriptor (`btree_node.md`) | 3,543 table roots | 0x04 = 0x28, 0x08 = 1, 0x0C = 0x10, 0x14 = the volume's checksum type (4 on the SHA-256 volume), 0x16 below 0xFF: all |
| `$SI`, format 3.4 | 2,107 records | 0x24 = 0; 0x50 = the tag's low 16 bits (172 with a tag); 0x58 non-zero; 0x60 and 0x68 both set (260) or both 0; 0x70 = 1; 0x74 onwards zero: all |
| `$DATA` extent record, format 3.4 | 1,552 records | key 14 bytes, type at key+0x08; 0x00 = 0x88; 0x0C = 0x1A0; 0x4C = 0; sizes consistent: all |
| `$DATA` extent record, 0x0C | 3.7 to 3.14 | 0x1A0 on 3.7, 3.9, 3.10; 0x200 on 3.14, as the table says |
| `$I30` key and value | 262 rows of 3.4, 2,436 of 3.7 and later | 20 / 148 bytes on 3.4, 24 / 140 after; the six words at 0x0C to 0x20 as tabled; the tail zero: all. The upgraded volume also keeps 32 rows of the 3.4 form, and 3 with a 24-byte key and a 148-byte value |
| Object-link key, format 3.4 | 262 rows | value length at 0x00, type 0x38 at 0x08, no marker: all |
| Named-stream key | 5 rows of 3.4, 1,999 after | type first on 3.4; marker then 0x000500B0 after: all |
| Index entry, 72 and 84 bytes | 1,128 and 6,623 entries | 72 bytes on 3.4, 3.7, 3.9; 84 on 3.10 and 3.14; both on the upgraded volume. 84-byte form: tag at 0x44 exactly when the attributes carry 0x400; 0x4C to 0x53 zero |
| Upcase table | 68 tables (both copies, 34 images) | 4-byte keys numbered without a gap; `Upcase Table` in 12 bytes; count 65,536; the data rows hold 65,536 entries: all |
| Heat engine table | 27 volumes of 3.10 and 3.14 | absent on 3.4, 3.7, 3.9; rows of 80 or 44 bytes only; key = the value's first 16 bytes; 0x48 = 0; 0x20 = 0x28, 0x21 = 1; root data +0x04 = the generations: all |
| Container Index | no volume holds a row | not testable, as the page says |

## 3. F14: the data-area size is not always the value's size minus 12

The table moved to `structures/directory_entries.md` reads: "0x04, Data-area size: the value's size minus 12", for
types 0x90, 0xB0, 0xC0, 0xD0, 0xE0, 0xF0, with the caption "format 3.4 and later". Measured on listed rows:

| Type | Equal to the value's size minus 12 | The value is longer |
|---|---|---|
| 0x90 (`$I30`) | 2,436 (every row written from 3.7) | 297, by 8: every 3.4 row |
| 0xB0 (named stream) | 1,999 (from 3.7) | 6, by 8: every 3.4 row |
| 0xC0 (reparse point) | 1,006 | 1,088: by 4 on 1,082, by 1, 6 or 7 on 6 |
| 0xD0 | 487 | 0 |
| 0xE0 | 274 | 213, by 4 |
| 0xF0 | 7 | 0 |
| Object link, 3.4 form | 80 | 214, by 2, 4 or 6 |

- **Your own 3.4 table shows it:** `$I30` on 3.4 has 0x80 at 0x04 and a 148-byte value; 148 − 12 is 136.
- **It is older than this release.** The published 1.14.1 states the rule on eight pages. This release gathers it in
  one table, gives it a format range, and feeds it to the field index.
- **What the field is, on these bytes:** the size of the content after the 12-byte header. The value can end with
  more bytes after it.

**Before the push (one cell):** in the new table, "the size of the content that follows the header; the value can be
longer". **For 1.14.3:** an erratum, your own census with its prediction, and the same cell on `REPARSE_POINT.md`,
`OBJ_LINK.md`, `NAMED_DATA.md`, `DATA.md`, `SNAPSHOT.md` and `directory_entries.md` :193.

## 4. The changelog's Zenodo line

"pack `refs-main`, with 35 more test images in two other packs." The two other packs hold 33 images (9 and 24).
`refs-main` holds the four samples and two more. Either "33 more test images in two other packs" or "35 more test
images in the record".

## 5. The pushed tree and the gate

The quick gate started at 14:08Z and checked the field index at 725 rows with 18 plants. After it, round 4 of the
field index, the "(format 3.7 and later)" captions and the removal of the type-7 row went in, with targeted re-runs
only. The ledger says so. The tree I checked is that final one (724 rows).

**Before the sync:** run the gate's page and site sections once on the final tree. No tool or test changed, so the
golden and pytest need not run again.

## 6. Three measurements you can use

Each is mine, on the images I hold; confirm on the corpus, prediction first, before a page states it.

1. **The 72-byte index entry's 0x44 is the reparse tag.** The new table marks it "(not decoded) ... not read on this
   form" and bolds it as a difference. On 3.7 and 3.9: non-zero on 165 of the 165 entries whose attributes carry
   0x400 (0xA000000C on each), zero on the 679 others. No 3.4 entry I hold has 0x400 (284 entries, all zero).
2. **The 3.4 object-link value's 0x08 reads 0x0001000C**, not 0x0C, on 294 of 294 rows: 0x000C, then 0x0001. The
   page gives "0x08, 4 bytes, Content offset, 0x0C". This row is older than this release.
3. **Two sizes the captions give as "not decoded":** the 3.4 object-link key is 14 bytes (262 of 262); the heat
   engine table's root data is 512 bytes (27 of 27 volumes), with 0 at +0x00.

## 7. Small points

1. **`vbr.md`, caption "Boot sector (512 bytes, one sector)".** On the 4Kn lab volume the VBR size field is 0x200
   and the sector is 4,096 bytes. Drop "one sector".
2. **Container Index, "Types 3 and 5 (format 3.4)".** The master names the Windows 10 driver at two rows (0x10 and
   0x20) and for the insertion order. The other rows of the 3.4 table repeat the 26100 reading. Say where the
   Windows 10 function was read for them, or mark them "as on 3.14, not read separately".
3. **Rows that fill a gap.** The type-7 row at 0x3E was removed because neither the master nor the register names
   it. The same holds for type 4's row at 0x10, the heat engine's rows at 0x22 and root data 0x00. Treat them alike.
4. **Ledger, G10f:** the quick gate's end is given as "~22Z" and its classification as 20:06Z.

None of these blocks the push.

## 8. What I did not verify

- **The dev tree itself, the sync and the push.** I checked this package over the two before it.
- **The two gates**, beyond reading their logs.
- **`check_samples_fresh.py` (PV17)** and the field-index gate's text check: their inputs are not in the package.
- **The site as built**, the field-index page's look and its script.
- **The new tables on the corpus:** 34 images here, not 124 volumes. No image I hold has a Container Index row.
- **The inline form of `$DATA`** for the data-area rule: my test for that form uses the rule itself.
- **The captions I did not measure:** the `$Max` value, the trash-table key, the MLog header and payload sizes.

## Message for Claude Code

1. **Before the push:**
   - the changelog's count (section 4);
   - the data-area cell of the shared header table (section 3);
   - the page and site sections of the gate on the final tree (section 5).
2. **For 1.14.3**, each with its prediction:
   - F14 on the other pages, as an erratum;
   - the 72-byte entry's 0x44;
   - the 3.4 object-link value's 0x08;
   - the two sizes of section 6, point 3.
3. Section 7 when convenient; point 1 is one word.
4. I ask for no other bytes. After the push I can run the post-publication check on the public repository, as for
   1.14.1, this time including `verify_samples.py` in a clone.
