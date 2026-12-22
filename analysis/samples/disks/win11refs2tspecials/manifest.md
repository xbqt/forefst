# Sample command manifest — win11refs2tspecials.raw
<!-- generated-by: forefst.py=v1.15.0/4673b66a096959aa refsanalysis.py=v1.14.0 -->

Every file under `forefst/` and `refsanalysis/`, and the exact command that produced it.
Regenerate with `analysis/tools/analysis_scripts/gen_samples.sh`. Image path shown as the basename.

## forefst/

| File | Command |
|------|---------|
| `files.csv` | `forefst win11refs2tspecials.raw files -q` |
| `files.json` | `forefst win11refs2tspecials.raw files --json -q` |
| `files.jsonl` | `forefst win11refs2tspecials.raw files --jsonl -q` |
| `files.body` | `forefst win11refs2tspecials.raw files --body -q` |
| `summary.txt` | `forefst win11refs2tspecials.raw summary -q` |
| `search_test.txt` | `forefst win11refs2tspecials.raw search test` |
| `specials.txt` | `forefst win11refs2tspecials.raw specials` |
| `specials.ads.txt` | `forefst win11refs2tspecials.raw specials ads` |
| `specials.reparse.txt` | `forefst win11refs2tspecials.raw specials reparse` |
| `specials.hardlink.txt` | `forefst win11refs2tspecials.raw specials hardlink` |
| `specials.snapshot.txt` | `forefst win11refs2tspecials.raw specials snapshot` |
| `specials.sparse.txt` | `forefst win11refs2tspecials.raw specials sparse` |
| `reparse.txt` | `forefst win11refs2tspecials.raw reparse` |
| `reparse.index.txt` | `forefst win11refs2tspecials.raw reparse --index` |
| `snapshots.txt` | `forefst win11refs2tspecials.raw snapshots` |
| `snapshots.v.txt` | `forefst win11refs2tspecials.raw snapshots -v` |
| `deleted.txt` | `forefst win11refs2tspecials.raw deleted --no-slack` |
| `deleted.recovery.txt` | `forefst win11refs2tspecials.raw deleted --max-scan 8000` |
| `deleted.full.txt` | `forefst win11refs2tspecials.raw deleted --full --max-scan 8000` |
| `deleted.orphans.txt` | `forefst win11refs2tspecials.raw deleted --orphans --max-scan 8000` |
| `recyclebin.txt` | `forefst win11refs2tspecials.raw recyclebin` |
| `timeline.csv` | `forefst win11refs2tspecials.raw timeline --csv` |
| `timeline.txt` | `forefst win11refs2tspecials.raw timeline --limit 200` |
| `timeline.mlog.csv` | `forefst win11refs2tspecials.raw timeline --source MLOG --csv` |
| `timestomp.txt` | `forefst win11refs2tspecials.raw timestomp` |
| `timestomp.csv` | `forefst win11refs2tspecials.raw timestomp --csv` |
| `usn.txt` | `forefst win11refs2tspecials.raw usn --stats` |
| `usn.summary.txt` | `forefst win11refs2tspecials.raw usn` |
| `mlog.txt` | `forefst win11refs2tspecials.raw mlog --stats` |
| `mlog.summary.txt` | `forefst win11refs2tspecials.raw mlog` |
| `mlog.parsed.txt` | `forefst win11refs2tspecials.raw mlog --parse` |
| `mlog.csv` | `forefst win11refs2tspecials.raw mlog --csv mlog.csv` |
| `security.txt` | `forefst win11refs2tspecials.raw security` |
| `security.v.txt` | `forefst win11refs2tspecials.raw security -v` |
| `security.files.txt` | `forefst win11refs2tspecials.raw security --files` |
| `integrity.txt` | `forefst win11refs2tspecials.raw integrity` |
| `integrity.v.txt` | `forefst win11refs2tspecials.raw integrity -v` |
| `dataruns.txt` | `forefst win11refs2tspecials.raw dataruns` |
| `export.reparse.txt` | `forefst win11refs2tspecials.raw export reparse` |
| `export.reparse.json` | `forefst win11refs2tspecials.raw export reparse --json` |
| `structure.boot.txt` | `forefst win11refs2tspecials.raw structure boot` |
| `structure.boot.vv.txt` | `forefst win11refs2tspecials.raw structure boot -vv` |
| `structure.supb.txt` | `forefst win11refs2tspecials.raw structure supb` |
| `structure.supb.vv.txt` | `forefst win11refs2tspecials.raw structure supb -vv` |
| `structure.chkp.txt` | `forefst win11refs2tspecials.raw structure chkp` |
| `structure.chkp.vv.txt` | `forefst win11refs2tspecials.raw structure chkp -vv` |
| `structure.containers.txt` | `forefst win11refs2tspecials.raw structure containers` |
| `structure.containers.v.txt` | `forefst win11refs2tspecials.raw structure containers -v` |
| `structure.objects.txt` | `forefst win11refs2tspecials.raw structure objects` |
| `structure.objects.vv.txt` | `forefst win11refs2tspecials.raw structure objects -vv` |
| `structure.schema.txt` | `forefst win11refs2tspecials.raw structure schema` |
| `structure.schema.vv.txt` | `forefst win11refs2tspecials.raw structure schema -vv` |
| `structure.parentchild.txt` | `forefst win11refs2tspecials.raw structure parentchild` |
| `structure.parentchild.vv.txt` | `forefst win11refs2tspecials.raw structure parentchild -vv` |
| `structure.upcase.txt` | `forefst win11refs2tspecials.raw structure upcase` |
| `structure.upcase.vv.txt` | `forefst win11refs2tspecials.raw structure upcase -vv` |
| `structure.heat.txt` | `forefst win11refs2tspecials.raw structure heat` |
| `structure.heat.v.txt` | `forefst win11refs2tspecials.raw structure heat -v` |
| `structure.allocators.txt` | `forefst win11refs2tspecials.raw structure allocators` |
| `structure.allocators.v.txt` | `forefst win11refs2tspecials.raw structure allocators -v` |

## refsanalysis/

| File | Command |
|------|---------|
| `summary.txt` | `refsanalysis win11refs2tspecials.raw summary` |
| `summary-plus.txt` | `refsanalysis win11refs2tspecials.raw summary++` |
| `files.txt` | `refsanalysis win11refs2tspecials.raw files` |
| `files.v.txt` | `refsanalysis win11refs2tspecials.raw files -v` |
| `attributes.txt` | `refsanalysis win11refs2tspecials.raw attributes` |
