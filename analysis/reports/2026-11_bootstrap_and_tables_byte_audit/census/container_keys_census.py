#!/usr/bin/env python3
"""Container Table rows: is the key the value's first 16 bytes (the row header's key offset == value offset) on every
leaf row of roots 7 and 8 (raw, `rawwalk.py`; master C.0 row header). One JSON line per image: the (root, key offset ==
value offset, key offset, key length, value offset) counts. Read-only.
    python3 container_keys_census.py IMAGE
"""
import collections, json, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402
img = sys.argv[1]
v = rawwalk.Volume(img)
out = {"image": img}
if v.state:
    out["state"] = v.state
    print(json.dumps(out, sort_keys=True))
    sys.exit(0)
c = collections.Counter()
for root in (7, 8):
    seen = {}
    for pg in v.tree(v.root_refs[root], True, root, "root%d" % root, seen):
        t, kind, rows = v.node(pg.data)
        if kind or pg.data[:4] != b"MSB+":
            continue
        for ro in rows:
            if ro + 0x10 > len(pg.data):
                continue
            ko, kl, vo, vl = struct.unpack_from("<HHxxHH", pg.data, ro + 4)
            c["%d %s ko=0x%x kl=%d vo=0x%x" % (root, "same" if ko == vo else "apart", ko, kl, vo)] += 1
out["counts"] = dict(c)
print(json.dumps(out, sort_keys=True))
