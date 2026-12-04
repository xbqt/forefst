# Golden bless, 1.14.2 (dev) -- 2026-12-02T21:00:50Z

Installed: `analysis/verification/golden.txt` = the 1.14.2 second full gate's run (`verify.sh` in full from the USB
mirror, ended 2026-12-01T20:41Z; forefst 4813de5f..., refsanalysis 3076e48b..., the same files today). Kept:
`analysis/reports/v1.14.2/gate/golden_before_1142.txt` (the 1.14.1 golden, 7,616 rows), `gate/gate2/golden_1142_gate2.txt`
(this run), `gate/gate2/v_golden_dedup.txt` (its flake log: rows killed by the time cap on winsiderv2, re-run alone
with the caps x4).

8,225 rows: 668 changed, 1,512 added, 903 removed; 0 unpredicted or missed (`gate/golden_account_1142.py` ->
`gate/gate2/GOLDEN_ACCOUNT_RESULT.txt`).

| Rows | Class | Accounted by |
|---|---|---|
| 420 | predicted: VI5 369, F7 20, R8a 15, 4.8 9, 2.11 4, 2.11+VI5 3 | `gate/GOLDEN_PREDICTION_1142.md` (rules written before the gate, one amendment before it) |
| 248 | post-gate: F7 stats 120, VI5 fastsummary text 123, 4.8 json reason 5 | the same file, section "After the gate" (each cause read on 1.14.1 and dev outputs); the 4.8 rule fired on the five rows and was waived by the maintainer on the auditor's advice (its dated section) |
| 1,512 added / 903 removed | decided: added the seven `structure` forms on every image, the id rows (`usn --id`, `mlog --parse --id`, `timeline --id`, `details <id>`, `extract <id>`) and `export recyclebin`; removed the seven `refsanalysis.py` forms the structure rows replace | the same file, "Added and removed rows (decided)" |

Blessed after the auditor's pre-publication verdict (`analysis/reports/v1.14.2/auditor/review_1142/prepub/`) and the
maintainer's decision on 4.8. No tool file changed between the gate and this bless; the changes since are pages, the
samples' READMEs and three scripts' help texts (`PREPUB_LEDGER.md` PV1-PV5), which no golden row pins.
