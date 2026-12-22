# Sample command manifest — win11refstestmftecmd.raw
<!-- generated-by: forefst.py=v1.15.0/4673b66a096959aa refsanalysis.py=v1.14.0 -->

Every file under `forefst/` and `refsanalysis/`, and the exact command that produced it.
Regenerate with `analysis/tools/analysis_scripts/gen_samples.sh`. Image path shown as the basename.

## forefst/

| File | Command |
|------|---------|
| `files.csv` | `forefst win11refstestmftecmd.raw files -q` |
| `files.json` | `forefst win11refstestmftecmd.raw files --json -q` |
| `files.jsonl` | `forefst win11refstestmftecmd.raw files --jsonl -q` |
| `files.body` | `forefst win11refstestmftecmd.raw files --body -q` |
| `summary.txt` | `forefst win11refstestmftecmd.raw summary -q` |
| `search_test.txt` | `forefst win11refstestmftecmd.raw search test` |
| `specials.txt` | `forefst win11refstestmftecmd.raw specials` |
| `specials.ads.txt` | `forefst win11refstestmftecmd.raw specials ads` |
| `specials.reparse.txt` | `forefst win11refstestmftecmd.raw specials reparse` |
| `specials.hardlink.txt` | `forefst win11refstestmftecmd.raw specials hardlink` |
| `specials.snapshot.txt` | `forefst win11refstestmftecmd.raw specials snapshot` |
| `specials.sparse.txt` | `forefst win11refstestmftecmd.raw specials sparse` |
| `reparse.txt` | `forefst win11refstestmftecmd.raw reparse` |
| `reparse.index.txt` | `forefst win11refstestmftecmd.raw reparse --index` |
| `snapshots.txt` | `forefst win11refstestmftecmd.raw snapshots` |
| `snapshots.v.txt` | `forefst win11refstestmftecmd.raw snapshots -v` |
| `deleted.txt` | `forefst win11refstestmftecmd.raw deleted --no-slack` |
| `deleted.recovery.txt` | `forefst win11refstestmftecmd.raw deleted --max-scan 8000` |
| `deleted.full.txt` | `forefst win11refstestmftecmd.raw deleted --full --max-scan 8000` |
| `deleted.orphans.txt` | `forefst win11refstestmftecmd.raw deleted --orphans --max-scan 8000` |
| `recyclebin.txt` | `forefst win11refstestmftecmd.raw recyclebin` |
| `timeline.csv` | `forefst win11refstestmftecmd.raw timeline --csv` |
| `timeline.txt` | `forefst win11refstestmftecmd.raw timeline --limit 200` |
| `timeline.mlog.csv` | `forefst win11refstestmftecmd.raw timeline --source MLOG --csv` |
| `timestomp.txt` | `forefst win11refstestmftecmd.raw timestomp` |
| `timestomp.csv` | `forefst win11refstestmftecmd.raw timestomp --csv` |
| `usn.txt` | `forefst win11refstestmftecmd.raw usn --stats` |
| `usn.summary.txt` | `forefst win11refstestmftecmd.raw usn` |
| `mlog.txt` | `forefst win11refstestmftecmd.raw mlog --stats` |
| `mlog.summary.txt` | `forefst win11refstestmftecmd.raw mlog` |
| `mlog.parsed.txt` | `forefst win11refstestmftecmd.raw mlog --parse` |
| `mlog.csv` | `forefst win11refstestmftecmd.raw mlog --csv mlog.csv` |
| `security.txt` | `forefst win11refstestmftecmd.raw security` |
| `security.v.txt` | `forefst win11refstestmftecmd.raw security -v` |
| `security.files.txt` | `forefst win11refstestmftecmd.raw security --files` |
| `integrity.txt` | `forefst win11refstestmftecmd.raw integrity` |
| `integrity.v.txt` | `forefst win11refstestmftecmd.raw integrity -v` |
| `dataruns.txt` | `forefst win11refstestmftecmd.raw dataruns` |
| `export.reparse.txt` | `forefst win11refstestmftecmd.raw export reparse` |
| `export.reparse.json` | `forefst win11refstestmftecmd.raw export reparse --json` |
| `structure.boot.txt` | `forefst win11refstestmftecmd.raw structure boot` |
| `structure.boot.vv.txt` | `forefst win11refstestmftecmd.raw structure boot -vv` |
| `structure.supb.txt` | `forefst win11refstestmftecmd.raw structure supb` |
| `structure.supb.vv.txt` | `forefst win11refstestmftecmd.raw structure supb -vv` |
| `structure.chkp.txt` | `forefst win11refstestmftecmd.raw structure chkp` |
| `structure.chkp.vv.txt` | `forefst win11refstestmftecmd.raw structure chkp -vv` |
| `structure.containers.txt` | `forefst win11refstestmftecmd.raw structure containers` |
| `structure.containers.v.txt` | `forefst win11refstestmftecmd.raw structure containers -v` |
| `structure.objects.txt` | `forefst win11refstestmftecmd.raw structure objects` |
| `structure.objects.vv.txt` | `forefst win11refstestmftecmd.raw structure objects -vv` |
| `structure.schema.txt` | `forefst win11refstestmftecmd.raw structure schema` |
| `structure.schema.vv.txt` | `forefst win11refstestmftecmd.raw structure schema -vv` |
| `structure.parentchild.txt` | `forefst win11refstestmftecmd.raw structure parentchild` |
| `structure.parentchild.vv.txt` | `forefst win11refstestmftecmd.raw structure parentchild -vv` |
| `structure.upcase.txt` | `forefst win11refstestmftecmd.raw structure upcase` |
| `structure.upcase.vv.txt` | `forefst win11refstestmftecmd.raw structure upcase -vv` |
| `structure.heat.txt` | `forefst win11refstestmftecmd.raw structure heat` |
| `structure.heat.v.txt` | `forefst win11refstestmftecmd.raw structure heat -v` |
| `structure.allocators.txt` | `forefst win11refstestmftecmd.raw structure allocators` |
| `structure.allocators.v.txt` | `forefst win11refstestmftecmd.raw structure allocators -v` |
| `usn.records.txt` | `forefst win11refstestmftecmd.raw usn --list` |
| `usn.records.v.txt` | `forefst win11refstestmftecmd.raw usn --list -v` |

## refsanalysis/

| File | Command |
|------|---------|
| `summary.txt` | `refsanalysis win11refstestmftecmd.raw summary` |
| `summary-plus.txt` | `refsanalysis win11refstestmftecmd.raw summary++` |
| `files.txt` | `refsanalysis win11refstestmftecmd.raw files` |
| `files.v.txt` | `refsanalysis win11refstestmftecmd.raw files -v` |
| `attributes.txt` | `refsanalysis win11refstestmftecmd.raw attributes` |
