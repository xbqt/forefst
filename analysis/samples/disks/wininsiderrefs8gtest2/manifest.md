# Sample command manifest — wininsiderrefs8gtest2.raw
<!-- generated-by: forefst.py=v1.15.0/4673b66a096959aa refsanalysis.py=v1.14.0 -->

Every file under `forefst/` and `refsanalysis/`, and the exact command that produced it.
Regenerate with `analysis/tools/analysis_scripts/gen_samples.sh`. Image path shown as the basename.

## forefst/

| File | Command |
|------|---------|
| `files.csv` | `forefst wininsiderrefs8gtest2.raw files -q` |
| `files.json` | `forefst wininsiderrefs8gtest2.raw files --json -q` |
| `files.jsonl` | `forefst wininsiderrefs8gtest2.raw files --jsonl -q` |
| `files.body` | `forefst wininsiderrefs8gtest2.raw files --body -q` |
| `summary.txt` | `forefst wininsiderrefs8gtest2.raw summary -q` |
| `search_test.txt` | `forefst wininsiderrefs8gtest2.raw search test` |
| `specials.txt` | `forefst wininsiderrefs8gtest2.raw specials` |
| `specials.ads.txt` | `forefst wininsiderrefs8gtest2.raw specials ads` |
| `specials.reparse.txt` | `forefst wininsiderrefs8gtest2.raw specials reparse` |
| `specials.hardlink.txt` | `forefst wininsiderrefs8gtest2.raw specials hardlink` |
| `specials.snapshot.txt` | `forefst wininsiderrefs8gtest2.raw specials snapshot` |
| `specials.sparse.txt` | `forefst wininsiderrefs8gtest2.raw specials sparse` |
| `reparse.txt` | `forefst wininsiderrefs8gtest2.raw reparse` |
| `reparse.index.txt` | `forefst wininsiderrefs8gtest2.raw reparse --index` |
| `snapshots.txt` | `forefst wininsiderrefs8gtest2.raw snapshots` |
| `snapshots.v.txt` | `forefst wininsiderrefs8gtest2.raw snapshots -v` |
| `deleted.txt` | `forefst wininsiderrefs8gtest2.raw deleted --no-slack` |
| `deleted.recovery.txt` | `forefst wininsiderrefs8gtest2.raw deleted --max-scan 8000` |
| `deleted.full.txt` | `forefst wininsiderrefs8gtest2.raw deleted --full --max-scan 8000` |
| `deleted.orphans.txt` | `forefst wininsiderrefs8gtest2.raw deleted --orphans --max-scan 8000` |
| `recyclebin.txt` | `forefst wininsiderrefs8gtest2.raw recyclebin` |
| `timeline.csv` | `forefst wininsiderrefs8gtest2.raw timeline --csv` |
| `timeline.txt` | `forefst wininsiderrefs8gtest2.raw timeline --limit 200` |
| `timeline.mlog.csv` | `forefst wininsiderrefs8gtest2.raw timeline --source MLOG --csv` |
| `timestomp.txt` | `forefst wininsiderrefs8gtest2.raw timestomp` |
| `timestomp.csv` | `forefst wininsiderrefs8gtest2.raw timestomp --csv` |
| `usn.txt` | `forefst wininsiderrefs8gtest2.raw usn --stats` |
| `usn.summary.txt` | `forefst wininsiderrefs8gtest2.raw usn` |
| `mlog.txt` | `forefst wininsiderrefs8gtest2.raw mlog --stats` |
| `mlog.summary.txt` | `forefst wininsiderrefs8gtest2.raw mlog` |
| `mlog.parsed.txt` | `forefst wininsiderrefs8gtest2.raw mlog --parse` |
| `mlog.csv` | `forefst wininsiderrefs8gtest2.raw mlog --csv mlog.csv` |
| `security.txt` | `forefst wininsiderrefs8gtest2.raw security` |
| `security.v.txt` | `forefst wininsiderrefs8gtest2.raw security -v` |
| `security.files.txt` | `forefst wininsiderrefs8gtest2.raw security --files` |
| `integrity.txt` | `forefst wininsiderrefs8gtest2.raw integrity` |
| `integrity.v.txt` | `forefst wininsiderrefs8gtest2.raw integrity -v` |
| `dataruns.txt` | `forefst wininsiderrefs8gtest2.raw dataruns` |
| `export.reparse.txt` | `forefst wininsiderrefs8gtest2.raw export reparse` |
| `export.reparse.json` | `forefst wininsiderrefs8gtest2.raw export reparse --json` |
| `structure.boot.txt` | `forefst wininsiderrefs8gtest2.raw structure boot` |
| `structure.boot.vv.txt` | `forefst wininsiderrefs8gtest2.raw structure boot -vv` |
| `structure.supb.txt` | `forefst wininsiderrefs8gtest2.raw structure supb` |
| `structure.supb.vv.txt` | `forefst wininsiderrefs8gtest2.raw structure supb -vv` |
| `structure.chkp.txt` | `forefst wininsiderrefs8gtest2.raw structure chkp` |
| `structure.chkp.vv.txt` | `forefst wininsiderrefs8gtest2.raw structure chkp -vv` |
| `structure.containers.txt` | `forefst wininsiderrefs8gtest2.raw structure containers` |
| `structure.containers.v.txt` | `forefst wininsiderrefs8gtest2.raw structure containers -v` |
| `structure.objects.txt` | `forefst wininsiderrefs8gtest2.raw structure objects` |
| `structure.objects.vv.txt` | `forefst wininsiderrefs8gtest2.raw structure objects -vv` |
| `structure.schema.txt` | `forefst wininsiderrefs8gtest2.raw structure schema` |
| `structure.schema.vv.txt` | `forefst wininsiderrefs8gtest2.raw structure schema -vv` |
| `structure.parentchild.txt` | `forefst wininsiderrefs8gtest2.raw structure parentchild` |
| `structure.parentchild.vv.txt` | `forefst wininsiderrefs8gtest2.raw structure parentchild -vv` |
| `structure.upcase.txt` | `forefst wininsiderrefs8gtest2.raw structure upcase` |
| `structure.upcase.vv.txt` | `forefst wininsiderrefs8gtest2.raw structure upcase -vv` |
| `structure.heat.txt` | `forefst wininsiderrefs8gtest2.raw structure heat` |
| `structure.heat.v.txt` | `forefst wininsiderrefs8gtest2.raw structure heat -v` |
| `structure.allocators.txt` | `forefst wininsiderrefs8gtest2.raw structure allocators` |
| `structure.allocators.v.txt` | `forefst wininsiderrefs8gtest2.raw structure allocators -v` |

## refsanalysis/

| File | Command |
|------|---------|
| `summary.txt` | `refsanalysis wininsiderrefs8gtest2.raw summary` |
| `summary-plus.txt` | `refsanalysis wininsiderrefs8gtest2.raw summary++` |
| `files.txt` | `refsanalysis wininsiderrefs8gtest2.raw files` |
| `files.v.txt` | `refsanalysis wininsiderrefs8gtest2.raw files -v` |
| `attributes.txt` | `refsanalysis wininsiderrefs8gtest2.raw attributes` |
