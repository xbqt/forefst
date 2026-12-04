#!/usr/bin/env python3
"""The last key-index entry of every inner node (+0x0C != 0) rawwalk.py reaches (verified references; the relaxed pass
where no Container Table copy verifies): its upper u16 (0, 0xFFFF, other) by whether the page is its tree's root
(+0x0D bit 0x2), by node bit 0x8, and by the tree's schema. Item 4.7: does the 0 / 0xFFFF on that entry follow the
format (the docs' "version marker") or the page's place in the tree? Read-only; one image; one JSON line.
    python3 node_inner_last_census.py IMAGE
"""
import collections, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402

u16, u32 = rawwalk.u16, rawwalk.u32
img = sys.argv[1]
out = {"image": img, "population": "verified"}
v = rawwalk.Volume(img)
if v.state:
    out["state"] = v.state
    print(json.dumps(out, sort_keys=True))
    sys.exit(0)


def census(v):
    C = collections.Counter()
    ex = {}
    schema_of = {}
    n = 0
    for pg, how in v.walk():
        d = pg.data
        if d[:4] != b"MSB+":
            continue
        n += 1
        if pg.parent is None:
            schema_of[how] = u32(d, 0x5C)
        t = 0x50 + u32(d, 0x50)
        level, fb, cnt, ist = d[t + 0xC], d[t + 0xD], u32(d, t + 0x14), u32(d, t + 0x10)
        if level == 0 or cnt == 0:
            continue
        h = u32(d, t + ist + 4 * (cnt - 1)) >> 16
        k = "%s | bit 0x8 %d | schema 0x%x | upper u16 %s" % (
            "root page (bit 0x2)" if fb & 2 else "not the root", bool(fb & 8), schema_of.get(how, 0),
            "0xFFFF" if h == 0xFFFF else "0" if h == 0 else "other")
        C[k] += 1
        ex.setdefault(k, "%s plcn 0x%x level %d +0x0D 0x%x rows %d" % (how, pg.plcns[0], level, fb, cnt))
    return C, ex, n


C, ex, n = census(v)
if not n and (v.state or "").startswith("no Container Table row read"):
    v = rawwalk.Volume(img, relaxed=True)
    out["population"] = "relaxed (the Container Table's root page read without its digest)"
    C, ex, n = census(v)
out.update({"pages": n, "version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]), "counts": dict(C), "first_example": ex})
print(json.dumps(out, sort_keys=True))
