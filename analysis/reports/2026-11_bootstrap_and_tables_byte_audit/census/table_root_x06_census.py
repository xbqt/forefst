#!/usr/bin/env python3
"""Table root descriptor +0x06 (u16, page +0x56) by the tree's schema id (descriptor +0x0C, page +0x5C), on every tree
root page rawwalk.py reaches (verified references; the relaxed pass where no Container Table copy verifies): the
auditor's request R7 for item 5.2. Also by how the tree was reached (a checkpoint root, or an Object Table row).
Read-only; one image; one JSON line.
    python3 table_root_x06_census.py IMAGE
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
    n = 0
    for pg, how in v.walk():
        d = pg.data
        if d[:4] != b"MSB+" or pg.parent is not None:
            continue
        n += 1
        C["schema 0x%x | +0x06 0x%x | %s" % (u32(d, 0x5C), u16(d, 0x56), how if how.startswith("root") else "object")] += 1
    return C, n


C, n = census(v)
if not n and (v.state or "").startswith("no Container Table row read"):
    v = rawwalk.Volume(img, relaxed=True)
    out["population"] = "relaxed (the Container Table's root page read without its digest)"
    C, n = census(v)
out.update({"root_pages": n, "version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]), "counts": dict(C)})
print(json.dumps(out, sort_keys=True))
