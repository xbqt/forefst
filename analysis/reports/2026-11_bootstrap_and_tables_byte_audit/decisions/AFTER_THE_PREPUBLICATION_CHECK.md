# 1.14.2 after the auditor's verdict (2026-12-02)

The verdict: [`../auditor/forefst-1.14.2-prepublication-check.md`](../auditor/forefst-1.14.2-prepublication-check.md)
(as the auditor revised it for publication, sha256 22261c93...). **Publish 1.14.2 after two page changes; no tool
change.** Every change below has a row in [`../release/PREPUB_LEDGER.md`](../release/PREPUB_LEDGER.md) (PV1-PV5).

## Done (2026-12-02, landed in forefstdev/)

| Row | What |
|---|---|
| PV1 | text `fastsummary` named with the VI5 lines (changelog, Known issues, migration) -- before publication |
| PV2 | sample disks from the Zenodo record (samples README, 4 sample READMEs, first_examination.md, README Test images, verify_samples.py / carve_oracle.py / test_bundle.py texts) -- before publication. Found on the way: the sample READMEs gave `--summary-plus`, which the tool no longer has |
| PV3 | refsanalysis 1.14.0 note on 5 pages; Container Table +0x20/+0x28 widths marked as read in the driver |
| PV4 | 9.1's record: C8 = B superseded for the 28,404 blocks; block 0xa0b5 names 0xa0b4 (already read by the 1.13.2 control, D7) |
| PV5 | archive notes: stale ARC row inside the archive; `_repo.py` missing |

## Waiting for the maintainer

1. 4.8: keep in 1.14.2 + the dated waiver note in `../release/GOLDEN_PREDICTION_1142.md` (the auditor's condition), then
   bless the golden. Recommended: yes (4.8 was accepted "under the auditor's conditions").
2. The maintainer's other 1.14.2 items, unseen by the auditor (A232 Known issue, Verification pages (~c), reports README
   + 1.14.2 audit section, field-index page): now + sent with R1/R2, or 1.14.3.
3. static_scope cells: 1.14.3 through `apply_register_corrections.py` (the auditor). Changes the lead's earlier plan.

## For the auditor (his section 10)

- R1: `analysis/samples/README.md` and one sample README as published (PV2 files).
- R2: the waiver note, once decided.
- With them: `_repo.py`, and whatever item 2 above adds.

## 1.14.3 items from the verdict (each with its own prediction)

- per-carve statement when a carve's clusters lie in a live file's extents now (which file), and the runs a carve read
  in the export's manifest (section 6);
- the reading named in the log and manifest when a carve comes from 4.8 (a) (section 3);
- the failover wording when the unread page's table was read in full from its second copy (section 5, question 1);
- the previous-record evidence in the MLog-gap statement (section 4);
- the static_scope cells through the reviewed script (section 5, question 2).

Already for 1.14.3: the previous-versions command, clearer deleted/carve output, the percentage sentences, the
field-index corrections ([`MAINTAINER_DECISIONS_STEP10.md`](MAINTAINER_DECISIONS_STEP10.md)).

## The maintainer's decisions (2026-12-02T20:59:32Z, `date -u`)

1. 4.8: **yes** -- keep in 1.14.2; the dated waiver note in GOLDEN_PREDICTION_1142.md, then bless the golden.
2. The other 1.14.2 items (A232 Known issue, Verification pages (~c), reports README + 1.14.2 audit section, field-index
   page): **now**, sent to the auditor with R1/R2.
3. static_scope cells: **1.14.3**, through apply_register_corrections.py.
