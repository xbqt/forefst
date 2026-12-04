#!/usr/bin/env python3
"""Node header +0x18 by level (master A.2a row 0x18, E181: "non-zero on ... all leaves of the Block Refcount table and the
allocators"): per MSB+ page that rawwalk.py reaches (verified references; the relaxed pass where no Container Table copy
verifies), the counts of (the tree's schema, +0x0C level, +0x18 != 0, +0x0D bit 0x8). Read-only; one image; one JSON line.
    python3 node_x18_census.py IMAGE
"""
import collections, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402

u32, u64 = rawwalk.u32, rawwalk.u64
img = sys.argv[1]
out = {"image": img, "population": "verified"}
v = rawwalk.Volume(img)
if v.state:
    out["state"] = v.state
    print(json.dumps(out, sort_keys=True))
    sys.exit(0)


def census(v):
    C = collections.Counter()
    schema_of = {}
    n = 0
    for pg, how in v.walk():
        d = pg.data
        if d[:4] != b"MSB+":
            continue
        n += 1
        t = 0x50 + u32(d, 0x50)
        if pg.parent is None:
            schema_of[how] = u32(d, 0x5C)
        sch = schema_of.get(how)
        x18 = u64(d, t + 0x18) != 0
        C["schema %s | level %d | +0x18 nonzero %d | bit 0x8 %d" % (
            "0x%x" % sch if sch is not None else "?", d[t + 0xC], x18, bool(d[t + 0xD] & 8))] += 1
    return C, n


C, n = census(v)
if not n and (v.state or "").startswith("no Container Table row read"):
    v = rawwalk.Volume(img, relaxed=True)
    out["population"] = "relaxed (the Container Table's root page read without its digest)"
    C, n = census(v)
out.update({"pages": n, "version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]), "counts": dict(C)})
print(json.dumps(out, sort_keys=True))
