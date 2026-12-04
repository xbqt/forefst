# The 1.14.2 golden against the 1.14.1 bless: the prediction (written 2026-11-30T20:46:01Z, before the gate)

The gate's golden run (verify.sh, step 10) is compared with `analysis/verification/golden.txt` (the 1.14.1 bless) by
`golden_account_1142.py`, which classes every changed, added and removed row by the rules below and fails on any row
no rule names. A row that changes and that no rule predicts is investigated before the release; if it comes from item
4.8, 4.8 moves to 1.14.3 (the auditor's condition).

## Changed rows

| Rule | Rows (image \| command) | Why | Source |
|---|---|---|---|
| VI5 | `forefst.py summary`, `forefst.py summary --json`, `forefst.py fastsummary --json` on every image where summary runs (exit 0 or 2) | the Volume info flags line and JSON keys (`VolumeInfoFlagsHex`, `VolumeInfoChecksumType`), the Upgrade checksum line on upgraded volumes; `fastsummary --json` carries the two keys too (one document, `summary_document`; text `fastsummary` prints no Volume Detail line: unchanged) | `landing/tool_d_volinfo.py` |
| R8a | `forefst.py reparse --index --json` on the 15 volumes whose reparse index has directory rows (census/reparse_index/dir_corpus.jsonl) | a directory's row: ObjectRef `<oid>:0x0`, HomeOID / FileID null (the text form without -v prints counts only: unchanged) | `landing/tool_f_reparse.py` |
| 2.11 | `summary`, `summary --json`, `fastsummary`, `fastsummary --json`, `integrity`, `integrity --checksums`, `integrity --json` on `win11refsmini_afterchangingversion_opened_rechangedtoversion315` (the one image whose boot sector declares a minor above 14) | the implausible-version text names the drivers' bounds | `landing/tool_a_boot.py` |
| F7 | `mlog --parse`, `mlog --stats`, `mlog --json`, `timeline --csv`, `timeline --json` on the four captures `win11refs2tmillionsofactions`, `_aftersalvage`, `_beforesalvage`, `_aftersalvage_fixboottest` | blocks without a record inside the log: the statement and the count (exit codes already 2) | patch B (`tool/patch_1142_b.py`), 9.1 |
| 4.8 | `deleted`, `deleted --json` on `win11refs2tmillionsofactionsv2`, `win11refs8gtest4timestamps`, `winsiderv2`; `deleted --full` on `win11refs8gtest4timestamps` and `winsiderv2`; `export deleted --carve` on `win11refs8gtest4timestamps` | one remnant each becomes carvable (`landing/step6_checks/carve_yield/RESULT_4_8.md`) | `landing/tool_g_fallback.py` |

No other row changes: 2.8 (the selector byte; +0x2B is 0 on every volume), 3.4-3.6 (no page with a zero signature or a
version other than 2; MLog blocks are met by `--scan-range` only), O9 (the row offsets are the same on every row), R8 (b)
(0x540 reads in full on every volume), 8.5 (`structure containers -v` is not a golden form), 9.1's docstring.

## Added and removed rows (decided)

- Added: the seven `forefst.py structure` forms on every image (P1, golden_gen.sh FE_CMDS); the id rows `usn --id`,
  `mlog --parse --id`, `timeline --id`, `details <id>`, `extract <id>` on the extract / id targets, and `export
  recyclebin` (with its streams row) on every image (P2, the maintainer's answer of 2026-11-28).
- Removed: the seven `refsanalysis.py` forms the structure rows replace (boot -vv, boot --verify, supb -vv, supb --verify,
  chkp -vv, chkp --verify, containers).

## Amended before the gate (2026-11-30T22:13:18Z, `date -u`)

The public-sample golden (9b, run after the samples were regenerated) moved `fastsummary --json` on all four samples: the VI5 keys are in the one summary document `summary` and `fastsummary` share (`summary_document` -> `cmd_fastsummary`, forefst.py :11936-11937). The prediction had named `summary` and `summary --json` only; `fastsummary --json` is added to VI5 (and to 2.11's row on the 3.15 image, as 2.11+VI5). Traced: no other caller of `summary_document` writes a golden row of the dev tool (refsanalysis's `summary --json` runs on the pinned forefst 1.14.0).

## After the gate: rows no rule predicted, each investigated (2026-12-01T20:56:39Z, `date -u`)

The second full gate (`gate2/`) changed 668 rows: 420 by the rules above, **248 by none**. These rules are NOT part of the
prediction; they are added after the gate, each with its cause read on old (1.14.1) and new (dev) outputs, and the
accounting labels them `post-gate:` so the result keeps them apart from the predicted rows.

| Post-gate class | Rows | Cause | Evidence |
|---|---|---|---|
| `post-gate: F7 stats` | `mlog --stats` on 120 images (beyond the 4 captures) | F7's new line "Blocks without a record inside this log (between its oldest and newest record): N" is printed on every volume, not only where it is non-zero; the prediction named the captures only | 1.14.1 vs dev on 5 images (3.4, 64K, SHA-256, an Insider-written volume, an upgraded volume): the one line, 0 on each, is the only difference (`gate2/cmp/`) |
| `post-gate: VI5 fastsummary text` | text `fastsummary` on 123 images | `fastsummary` is the extended summary: it prints Volume Detail, so VI5's `Volume info flags` line (and `Upgrade checksum` on an upgraded volume). The amendment above wrongly said text `fastsummary` was unchanged -- inferred from the public-sample golden, which pins no text `fastsummary` row | the same 5 images: `Volume info flags` only (0x180 / 0x0), plus `Upgrade checksum: CRC64 (+0xb0 = 2 ...)` on `win10to11refs4g` |
| `post-gate: 4.8 json reason` | `deleted --json` on the four `win11refs2tmillionsofactions` captures and `winsider` | item 4.8 (a): the new reading finds the remnant's map; the entry's status is unchanged (`metadata only`; on winsider `still present`), only its `Recoverability` reason changes: the captures' map is refused because every run is marked unwritten, winsider's map is the live file's at the same offsets (the 1.14.1 reason, "declares no allocation although its map holds rows", was given without the map). The step-6 A/B (`landing/step6_checks/carve_yield/RESULT_4_8.md` :66-72) recorded these maps and reasons but placed the reason in `export deleted` only | all 5 rows diffed field by field, 1.14.1 vs dev: one field each (`[348]/Recoverability` on the captures, `[43449]/Recoverability` on winsider) |

**4.8 and its condition.** The rule at the top says an unpredicted row from 4.8 moves 4.8 to 1.14.3. The five rows come
from 4.8 (a). They are accounted one by one (the auditor's condition: each golden difference accounted), no status
changes, and each new reason is more exact than the old. Whether 4.8 stays in 1.14.2 is put to the auditor and the
maintainer at the pre-publication check; nothing is reverted before their word.


## The 4.8 rule fired and was waived (2026-12-02T21:00:25Z, `date -u`)

The rule at the top fired: 4.8 (a) changed five golden rows no rule predicted (`post-gate: 4.8 json reason`, `deleted
--json` on the four `win11refs2tmillionsofactions` captures and `winsider`). By that rule 4.8 would have moved to 1.14.3.
**The maintainer waived it (their message just before the time above), on the auditor's advice** (`../auditor/review_1142/prepub/forefst-1.14.2-prepublication-check.md`,
section 3). Why: the five rows are the predicted change in one more output -- the same mechanism as the nine predicted
rows (maps that 4.8 (a) finds on five of the eight images its measurement named), with the new reason text in
`deleted --json` as well as `export deleted`, which the prediction had missed; no status moved, no carve was lost (the
carve yield measured before and after; the auditor reproduced it on three images: 46 -> 47 carves on one, the same on
two), and each row is accounted. The auditor checked one of the five on a published image from the bytes (record 348 of
`win11refs2tmillionsofactions`: the remnant's extent node, its key-distance index words, its unwritten 85-cluster row).
What would have kept the rule in force -- a status that moves, a lost carve, a changed row on an image without such a
remnant, a difference outside the announced set -- did not occur. 4.8 ships in 1.14.2; the golden is blessed with these
rows (`analysis/verification/GOLDEN_BLESS_1.14.2-dev.md`).
