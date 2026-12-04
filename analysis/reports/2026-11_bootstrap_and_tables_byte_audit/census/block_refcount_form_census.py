#!/usr/bin/env python3
"""Block Refcount: the key's length (key +0x08) by the row's form (value length 0x820 long / 32 compact), every leaf row
of root 6 as `rawwalk.py` reaches them (raw; verified references; the relaxed pass where no Container Table copy
verifies). Written 2026-11-29 for the review of DECISIONS_TABLES.md (B4: are the rows whose length is not 0x400 compact
ones?). Read-only; one image; one JSON line.
    python3 block_refcount_form_census.py IMAGE
"""
import collections, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402
from object_table_census_lib import container_map  # noqa: E402

u64 = rawwalk.u64
img = sys.argv[1]
out = {"image": img, "population": "verified"}
v = rawwalk.Volume(img)
if v.state:
    out["state"] = v.state
    print(json.dumps(out, sort_keys=True))
    sys.exit(0)
if not container_map(v):
    v = rawwalk.Volume(img, relaxed=True)
    out["population"] = "relaxed"
    if not container_map(v):
        out["state"] = "no Container Table row read"
        print(json.dumps(out, sort_keys=True))
        sys.exit(0)
C = collections.Counter()
rows = []
for pg in v.tree(v.root_refs[6], False, 6, "root6", {}):
    d = pg.data
    if d[:4] != b"MSB+":
        continue
    thoff, ntype, offs = v.node(d)
    if ntype:
        continue
    for ro in offs:
        rr = v.row(d, ro)
        if rr is None or len(rr[0]) < 16:
            continue
        k, val, fl = rr
        ln = u64(k, 8)
        form = "long" if len(val) >= 0x820 else "compact %d" % len(val)
        C["length 0x%x, %s" % (ln, form)] += 1
        if ln != 0x400:
            rows.append("start 0x%x length 0x%x %s" % (u64(k, 0), ln, form))
out["counters"] = dict(C)
out["rows not 0x400"] = rows
print(json.dumps(out, sort_keys=True))
