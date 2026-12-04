#!/usr/bin/env python3
"""Item O8: the docs' "89,231 of 89,231 rows over 113 volumes" (K162, `analysis/reports/RC3_1.13.0/CORRECTIONS.md`
:2963-2990) came from the tool's own read -- `bootstrap`, then `walk_bplus` over the Object Table root `_select_ot_root`
picks, every row with a key of 16 bytes or more and a value of 64 bytes or more -- run over a glob of the image folder
of that time. This script runs the same read on one image today, so that the corpus figure by the tool's read can be set
beside `object_table_census.py`'s (the raw walk: every leaf row of root 0 on the verified volumes) volume by volume.
Read-only; one image; one JSON line.

    python3 o8_tool_walk_count.py IMAGE TOOL_DIR
"""
import collections, importlib.util, io, json, os, sys

img, tool = sys.argv[1], sys.argv[2]
spec = importlib.util.spec_from_file_location("forefst", os.path.join(tool, "forefst.py"))
F = importlib.util.module_from_spec(spec)
sys.modules["forefst"] = F
spec.loader.exec_module(F)
out = {"image": img}
so, se = sys.stdout, sys.stderr
sys.stdout, sys.stderr = io.StringIO(), io.StringIO()
try:
    f, ps, cs, tr, ro, om, a, b, x = F.bootstrap(img, None)
    c, rows = collections.Counter(), 0
    for kd, vd in F.walk_bplus(f, ps, cs, tr, F._select_ot_root(f, ps, cs, tr, ro)):
        if len(kd) < 16 or len(vd) < 64:
            c["skipped (key < 16 or value < 64)"] += 1
            continue
        rows += 1
        c["header words 2/0/0x18/0x30 %s" % ((F.le32(vd, 0), F.le32(vd, 4), F.le32(vd, 8), F.le32(vd, 0xC)) == (2, 0, 0x18, 0x30))] += 1
    out.update({"rows": rows, "counts": dict(c), "version": "%d.%d" % (a, b)})
except Exception as e:
    out["state"] = "%s: %s" % (type(e).__name__, e)
finally:
    sys.stdout, sys.stderr = so, se
print(json.dumps(out, sort_keys=True))
