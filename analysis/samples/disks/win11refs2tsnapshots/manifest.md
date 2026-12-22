# Sample command manifest — win11refs2tsnapshots.raw
<!-- generated-by: forefst.py=v1.15.0/4673b66a096959aa refsanalysis.py=v1.14.0 -->

Every file under `forefst/` and `refsanalysis/`, and the exact command that produced it.
Regenerate with `analysis/tools/analysis_scripts/gen_samples.sh`. Image path shown as the basename.

## forefst/

| File | Command |
|------|---------|
| `files.csv` | `forefst win11refs2tsnapshots.raw files -q` |
| `files.json` | `forefst win11refs2tsnapshots.raw files --json -q` |
| `files.jsonl` | `forefst win11refs2tsnapshots.raw files --jsonl -q` |
| `files.body` | `forefst win11refs2tsnapshots.raw files --body -q` |
| `summary.txt` | `forefst win11refs2tsnapshots.raw summary -q` |
| `search_test.txt` | `forefst win11refs2tsnapshots.raw search test` |
| `specials.txt` | `forefst win11refs2tsnapshots.raw specials` |
| `specials.ads.txt` | `forefst win11refs2tsnapshots.raw specials ads` |
| `specials.reparse.txt` | `forefst win11refs2tsnapshots.raw specials reparse` |
| `specials.hardlink.txt` | `forefst win11refs2tsnapshots.raw specials hardlink` |
| `specials.snapshot.txt` | `forefst win11refs2tsnapshots.raw specials snapshot` |
| `specials.sparse.txt` | `forefst win11refs2tsnapshots.raw specials sparse` |
| `reparse.txt` | `forefst win11refs2tsnapshots.raw reparse` |
| `reparse.index.txt` | `forefst win11refs2tsnapshots.raw reparse --index` |
| `snapshots.txt` | `forefst win11refs2tsnapshots.raw snapshots` |
| `snapshots.v.txt` | `forefst win11refs2tsnapshots.raw snapshots -v` |
| `deleted.txt` | `forefst win11refs2tsnapshots.raw deleted --no-slack` |
| `deleted.recovery.txt` | `forefst win11refs2tsnapshots.raw deleted --max-scan 8000` |
| `deleted.full.txt` | `forefst win11refs2tsnapshots.raw deleted --full --max-scan 8000` |
| `deleted.orphans.txt` | `forefst win11refs2tsnapshots.raw deleted --orphans --max-scan 8000` |
| `recyclebin.txt` | `forefst win11refs2tsnapshots.raw recyclebin` |
| `timeline.csv` | `forefst win11refs2tsnapshots.raw timeline --csv` |
| `timeline.txt` | `forefst win11refs2tsnapshots.raw timeline --limit 200` |
| `timeline.mlog.csv` | `forefst win11refs2tsnapshots.raw timeline --source MLOG --csv` |
| `timestomp.txt` | `forefst win11refs2tsnapshots.raw timestomp` |
| `timestomp.csv` | `forefst win11refs2tsnapshots.raw timestomp --csv` |
| `usn.txt` | `forefst win11refs2tsnapshots.raw usn --stats` |
| `usn.summary.txt` | `forefst win11refs2tsnapshots.raw usn` |
| `mlog.txt` | `forefst win11refs2tsnapshots.raw mlog --stats` |
| `mlog.summary.txt` | `forefst win11refs2tsnapshots.raw mlog` |
| `mlog.parsed.txt` | `forefst win11refs2tsnapshots.raw mlog --parse` |
| `mlog.csv` | `forefst win11refs2tsnapshots.raw mlog --csv mlog.csv` |
| `security.txt` | `forefst win11refs2tsnapshots.raw security` |
| `security.v.txt` | `forefst win11refs2tsnapshots.raw security -v` |
| `security.files.txt` | `forefst win11refs2tsnapshots.raw security --files` |
| `integrity.txt` | `forefst win11refs2tsnapshots.raw integrity` |
| `integrity.v.txt` | `forefst win11refs2tsnapshots.raw integrity -v` |
| `dataruns.txt` | `forefst win11refs2tsnapshots.raw dataruns` |
| `export.reparse.txt` | `forefst win11refs2tsnapshots.raw export reparse` |
| `export.reparse.json` | `forefst win11refs2tsnapshots.raw export reparse --json` |
| `structure.boot.txt` | `forefst win11refs2tsnapshots.raw structure boot` |
| `structure.boot.vv.txt` | `forefst win11refs2tsnapshots.raw structure boot -vv` |
| `structure.supb.txt` | `forefst win11refs2tsnapshots.raw structure supb` |
| `structure.supb.vv.txt` | `forefst win11refs2tsnapshots.raw structure supb -vv` |
| `structure.chkp.txt` | `forefst win11refs2tsnapshots.raw structure chkp` |
| `structure.chkp.vv.txt` | `forefst win11refs2tsnapshots.raw structure chkp -vv` |
| `structure.containers.txt` | `forefst win11refs2tsnapshots.raw structure containers` |
| `structure.containers.v.txt` | `forefst win11refs2tsnapshots.raw structure containers -v` |
| `structure.objects.txt` | `forefst win11refs2tsnapshots.raw structure objects` |
| `structure.objects.vv.txt` | `forefst win11refs2tsnapshots.raw structure objects -vv` |
| `structure.schema.txt` | `forefst win11refs2tsnapshots.raw structure schema` |
| `structure.schema.vv.txt` | `forefst win11refs2tsnapshots.raw structure schema -vv` |
| `structure.parentchild.txt` | `forefst win11refs2tsnapshots.raw structure parentchild` |
| `structure.parentchild.vv.txt` | `forefst win11refs2tsnapshots.raw structure parentchild -vv` |
| `structure.upcase.txt` | `forefst win11refs2tsnapshots.raw structure upcase` |
| `structure.upcase.vv.txt` | `forefst win11refs2tsnapshots.raw structure upcase -vv` |
| `structure.heat.txt` | `forefst win11refs2tsnapshots.raw structure heat` |
| `structure.heat.v.txt` | `forefst win11refs2tsnapshots.raw structure heat -v` |
| `structure.allocators.txt` | `forefst win11refs2tsnapshots.raw structure allocators` |
| `structure.allocators.v.txt` | `forefst win11refs2tsnapshots.raw structure allocators -v` |

## refsanalysis/

| File | Command |
|------|---------|
| `summary.txt` | `refsanalysis win11refs2tsnapshots.raw summary` |
| `summary-plus.txt` | `refsanalysis win11refs2tsnapshots.raw summary++` |
| `files.txt` | `refsanalysis win11refs2tsnapshots.raw files` |
| `files.v.txt` | `refsanalysis win11refs2tsnapshots.raw files -v` |
| `attributes.txt` | `refsanalysis win11refs2tsnapshots.raw attributes` |
