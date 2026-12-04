# Review of E216 and its edits (one read-only agent, 2026-12-03), and what the lead did with each point

The agent re-read every changed cell against E216, `REPORT.md` and `corpus_summary.txt`, the errata E40, E54, E72, E73,
E80, E153, E179, E181, every page and both tools' text, and re-read the driver functions E216 cites (a second reading).
Its findings, each with the lead's action (2026-12-03, after the review):

| # | Finding | Action |
|---|---|---|
| A1 (high) | E216, the master row and `retired_claims.tsv` said E181 had read the 72-byte +0x44 on 260 entries; E181's own amendment (N669) says its census read the 84-byte form only (2,140 entries, 260 on 3.10) and "the 72-byte form was not read". The master row "not read" was right; the lead misread E181's unamended sentence. | Corrected in E216, master C.3 0x44, ledger PV21, intake A233, `retired_claims.tsv`, the package README: the 72-byte +0x44 is a first reading. |
| A2 (high) | The shipped gate copies (`forefstdev/analysis/verification/retired_claims.tsv`, `check_retired_claims.py`) were not updated: gate 3d. | Copied (the gate's 3d and 1l failed for this in `pages_site_gate.log`; re-run). |
| A3 | The shared-header lists (`directory_entries.md`, `concepts/attributes.md`, master C.2c lead-in and row 0x00) still excluded the 3.4 `$OBJ_LINK` and omitted 0x100; the header table showed +0x08 as 4 bytes; register MD_ATTR_RA_009 "[4B constant=0x0C] ... Invariant across v3.4-Insider". | Lists, table (+0x08 u16, +0x0A row), master corrected; MD_ATTR_RA_009 corrected by K343 / K344 (`apply_register_corrections.py`). |
| A4 | `EA_INFORMATION.md` evidence line: "the `$EA` value longer than 12 + its data area, on every value read" -- false at corpus scale (20,220 of 48,377 equal). | Rewritten (12 + the data area rounded up to 8). |
| A5 | `I30_INDEX.md` 3.4 table: 0x24 ran 112 bytes into the 8 bytes past the content. | 0x24 104 bytes (as from 3.7) + a bold row 0x8C (8 bytes, the name's room); one wording for +0x04. |
| A6 | Master "All sub-record value formats are identical across v3.4 through Insider" contradicts E40, E72, E179, E216. | Rewritten. |
| A7 | Master C.3 note "the trailing padding region is absent in the v3.4 layout" (E216 said it corrected the lead-in, but had not). | Rewritten: the 72-byte form ends after +0x44. |
| A8 | `RefsInitializeAttributeRowKey` :17280 is the type-0 branch; the no-name branch is :17287-17288 / :17313-17314. The name follows the 0x52-byte block. | Corrected in E216 and the master. |
| A9 | The master's "Version sizes" line sat under the new 3.4 paragraph. | The paragraph moved below it, with the corpus sizes (100-148 bytes). |
| A10 | The heat root data's 512 bytes are schema 0xE130's u32[13] = 0x200 (master A.2b / B.4 rule). | Confirmed on 112 of 112 (`census/schema/sc_corpus.jsonl`); E216 and master N cite it. |
| A11 | Wording: changelog "is longer" -> "can be longer"; "by 1-7" -> 1, 2, 4, 6 or 7; "3.7-form `$I30`" -> 140-byte value; E216's list lacked `EA_INFORMATION.md`. | All four applied. |
| A12 | The 72-byte claim's evidence is 165 distinct entries on two volumes; the 17134 FCB+0xA4 = tag is by correspondence. | Master and E216 say so. |
| A13 | `system_oids.md` caption order; `REPARSE_POINT.md` "8 + length" holds for a Microsoft tag; `gen_hex_figures.py` still skipped +0x44 in the index-entry figure; `directory_entries.md` "Every field below sits at or under value+0x44". | All four applied (the figure regenerated: +0x44 coloured). |
| C1 | The 84-byte form's +0x4A: 26100.9444 copies FCB+0xA0..+0xA7 into +0x48; `RefsUpdateFcbInfoFromDisk` sets FCB+0xA2 to `$EA_INFORMATION` +0x10 minus +0x0C (one reading, the agent's). | Not applied: a disk test is needed first -- proposed for 1.14.3 (the per-object audit, row 5). |
| C2 | The 26100.9444 prototype types the header +0x02 as `_REFS_ATTRIBUTE_FLAGS`; 22621's sixth argument (sets +0x0A) is a `_REFS_FILE_REFERENCE *`. | Recorded here; 1.14.3 (the per-object audit, C.2c). |
| C3 | The general 3.4 attribute-key rule (u64 length, u16 type, u16 0, the name or a zero u16). | 1.14.3 (master C.2b). |
| C5 | 12 of 200 3.4 named-stream rows 8 bytes longer, unexplained (all with a content size multiple of 8). | 1.14.3. The auditor (final-delta2 check, 3.2): the `$R` attribute of `Reparse Index`, one per volume formatted at 3.4 -- to test. |
| C6 | 30 type-0x38 rows with the single-instance marker on the three volumes upgraded from 3.4, possibly the 26100 writer's rows that `OBJ_LINK.md` says were never found. | **Read and confirmed** (`c6/objlink_marker_rows.py`, `.txt`): 17 (12 distinct) have the 26100 writer's form, 13 keep a 3.4 value under a re-keyed row. `OBJ_LINK.md`'s "no row it wrote was identified on the corpus" (and E179's) was false: corrected (page, `concepts/attributes.md`, `directory_entries.md`, E216 amends E179, master C.0b / C.2c). |
| C8 | The builder's differences by build belong in `driver_register.md`'s Behaviour-by-build table. | Row added. |

Checks the agent passed (summary): every changed cell supported by the data (counts recomputed); E40, E54, E72, E73, E80,
E153, E179, E181 not undone; no register id, erratum number or corpus value in the edited cells; no retired wording left
in the docs, hexfig data, tools or `site_values.md`; the three register copies identical; the driver lines cited
re-read (the second reading), :17280 excepted (A8).
