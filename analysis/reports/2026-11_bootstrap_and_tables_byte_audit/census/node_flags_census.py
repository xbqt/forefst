#!/usr/bin/env python3
"""Node header +0x0D bits (master A.2a; register GN_IDXH_003 "0x1 inner, 0x2 root, 0x4 stream"): per MSB+ page that
rawwalk.py reaches (verified references; the relaxed pass where no Container Table copy verifies), the bits against
what the walk knows -- bit 0x2 against "the page is its tree's root" (reached by a root reference or an Object Table
row), bit 0x4 against the tree's schema id (the root descriptor's +0x0C), bit 0x8 against +0x18 != 0. Read-only; one
image; one JSON line.
    python3 node_flags_census.py IMAGE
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
        fl = d[t + 0xD]
        root = pg.parent is None
        if root:
            schema_of[how] = u32(d, 0x5C)
        sch = schema_of.get(how)
        C["root %d | bit 0x2 %d" % (root, bool(fl & 2))] += 1
        C["schema %s | bit 0x4 %d" % ("0x%x" % sch if sch is not None else "?", bool(fl & 4))] += 1
        C["bit 0x8 %d | +0x18 nonzero %d" % (bool(fl & 8), u64(d, t + 0x18) != 0)] += 1
    return C, n


C, n = census(v)
if not n and (v.state or "").startswith("no Container Table row read"):
    v = rawwalk.Volume(img, relaxed=True)
    out["population"] = "relaxed (the Container Table's root page read without its digest)"
    C, n = census(v)
out.update({"pages": n, "version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]), "counts": dict(C)})
print(json.dumps(out, sort_keys=True))
