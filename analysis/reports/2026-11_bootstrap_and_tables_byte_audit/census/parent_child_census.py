#!/usr/bin/env python3
"""Parent-Child table row byte census (1.14.3 scope; master B.5), over the leaf rows of the checkpoint's root 4 as
`rawwalk.py` reaches them (raw; verified references; the relaxed pass where no Container Table copy verifies). Read-only;
one image; one JSON line. Per row: the row header (key / value offsets and lengths), and the predictions --
`overlap` (key offset = value offset, key length = value length = 0x20), `x00_zero`, `x10_zero`, `sorted_in_page` ((parent, child) ascending within each
leaf page: rawwalk's walk visits pages in stack order, not key order), `unique` (no pair twice), `parent_in_ot` / `child_in_ot` (each OID is an Object Table row, root 0).
    python3 parent_child_census.py IMAGE
"""
import collections, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402
from object_table_census_lib import container_map  # noqa: E402

u16, u64 = rawwalk.u16, rawwalk.u64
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
BAD = collections.defaultdict(list)


def test(t, ok, what):
    C[t][ok] += 1
    if not ok and len(BAD[t]) < 20:
        BAD[t].append(what)


ot = {u64(k, 8) for _pg, (k, val, fl) in v.leaf_rows(list(v.tree(v.root_refs[0], False, 0, "root0", {}))) if len(k) >= 16}
pairs = []
for pg in v.tree(v.root_refs[4], False, 4, "root4", {}):
    d = pg.data
    if d[:4] != b"MSB+":
        continue
    thoff, ntype, offs = v.node(d)
    if ntype:
        continue
    page_pairs = []
    for ro in offs:
        rr = v.row(d, ro)
        if rr is None:
            continue
        k, val, fl = rr
        ko, kl, vo, vl = u16(d, ro + 4), u16(d, ro + 6), u16(d, ro + 0xA), u16(d, ro + 0xC)
        C["key/value offsets"]["ko 0x%x kl 0x%x vo 0x%x vl 0x%x size 0x%x" % (ko, kl, vo, vl, rawwalk.u32(d, ro))] += 1
        test("overlap", ko == vo and kl == vl == 0x20, "ko 0x%x kl 0x%x vo 0x%x vl 0x%x" % (ko, kl, vo, vl))
        if len(val) < 0x20:
            continue
        par, chi = u64(val, 8), u64(val, 0x18)
        test("x00_zero", u64(val, 0) == 0, "0x%x" % u64(val, 0))
        test("x10_zero", u64(val, 0x10) == 0, "0x%x" % u64(val, 0x10))
        test("parent_in_ot", par in ot, "parent 0x%x" % par)
        test("child_in_ot", chi in ot, "child 0x%x" % chi)
        C["child below 0x700"][chi < 0x700] += 1
        pairs.append((par, chi))
        page_pairs.append((par, chi))
    test("sorted_in_page", page_pairs == sorted(page_pairs), "plcn %s: %d pairs" % (pg.plcns, len(page_pairs)))
test("unique", len(set(pairs)) == len(pairs), "%d pairs, %d distinct" % (len(pairs), len(set(pairs))))
C["rows"][len(pairs)] += 1
out.update({"version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]),
            "counters": {k: {str(a): b for a, b in c.most_common(30)} for k, c in C.items()}, "bad": dict(BAD)})
print(json.dumps(out, sort_keys=True))
