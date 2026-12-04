#!/usr/bin/env python3
"""Container Index rows (1.14.3 scope; master B.8): the leaf rows of the checkpoint's root 10 as rawwalk.py reaches them
(raw; verified references; the relaxed pass where no Container Table copy verifies) -- their count, the row header's
offsets, the key's {u64 container id, u32 index, u32 type} and the value length by type. Read-only; one image; one JSON line.
    python3 container_index_census.py IMAGE
"""
import collections, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402
from object_table_census_lib import container_map  # noqa: E402

u16, u32, u64 = rawwalk.u16, rawwalk.u32, rawwalk.u64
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
C = collections.defaultdict(collections.Counter)
pages = list(v.tree(v.root_refs[10], False, 10, "root10", {}))
n = 0
for pg in pages:
    d = pg.data
    if d[:4] != b"MSB+":
        continue
    thoff, ntype, offs = v.node(d)
    C["pages (level)"][d[thoff + 0xC]] += 1
    if ntype:
        continue
    for ro in offs:
        rr = v.row(d, ro)
        if rr is None:
            continue
        k, val, fl = rr
        n += 1
        C["key/value offsets"]["ko 0x%x kl %d vo 0x%x vl %d" % (u16(d, ro + 4), u16(d, ro + 6), u16(d, ro + 0xA), u16(d, ro + 0xC))] += 1
        if len(k) >= 16:
            C["key type (u32 +0x0C)"][u32(k, 0xC)] += 1
C["rows"][n] += 1
out.update({"version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]), "pages": len(pages),
            "counters": {k: {str(a): b for a, b in c.most_common(30)} for k, c in C.items()}})
print(json.dumps(out, sort_keys=True))
