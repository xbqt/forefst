#!/usr/bin/env python3
"""The auditor's round-2b requests R5 (SD1) and R2 (P2), predictions in
`../consolidation/round2b_answers/PREDICTIONS.md`: (1) every row of the security table (OID 0x530): value +0x00 against
the hash rotate-left-3-and-add over the u32 words of value +0x0C to the end; (2) the Parent-Child table (root 4):
children with more than one row, split by whether the child has an Object Table row, with their parents. Raw, as
rawwalk.py reaches the pages (verified references; relaxed where no Container Table copy verifies). Read-only; one image;
one JSON line.   python3 r2b_sd1_p2_census.py IMAGE"""
import collections, json, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402
from object_table_census_lib import container_map  # noqa: E402
u32, u64 = rawwalk.u32, rawwalk.u64
img = sys.argv[1]
out = {"image": img, "population": "verified"}
v = rawwalk.Volume(img)
if v.state:
    out["state"] = v.state
    print(json.dumps(out, sort_keys=True)); sys.exit(0)
if not container_map(v):
    v = rawwalk.Volume(img, relaxed=True); out["population"] = "relaxed"
    if not container_map(v):
        out["state"] = "no Container Table row read"; print(json.dumps(out, sort_keys=True)); sys.exit(0)


def rotl3add(data):
    h = 0
    for (x,) in struct.iter_unpack("<I", data[:len(data) // 4 * 4]):
        h = (((h << 3) | (h >> 29)) + x) & 0xFFFFFFFF
    return h


S = collections.Counter(); bad = []
oids = set()
for pg, how in v.walk():
    if not how.startswith("object"):
        continue
    oid = int(how.split()[1], 16); oids.add(oid)
    if oid != 0x530:
        continue
    d = pg.data
    th, nt, offs = v.node(d)
    if nt:
        continue
    for ro in offs:
        rr = v.row(d, ro)
        if rr is None:
            continue
        k, val, fl = rr
        if len(val) < 0x14:
            S["value shorter than 0x14"] += 1; continue
        S["rows"] += 1
        sd = val[0xC:]
        S["descriptor length a multiple of 4"] += len(sd) % 4 == 0
        ok = rotl3add(sd) == u32(val, 0)
        S["hash holds"] += ok
        if not ok and len(bad) < 20:
            bad.append("plcn %s row +0x%x value %s" % (pg.plcns, ro, val[:0x20].hex()))
P = collections.defaultdict(list)
for pg in v.tree(v.root_refs[4], False, 4, "root4", {}):
    d = pg.data
    if d[:4] != b"MSB+":
        continue
    th, nt, offs = v.node(d)
    if nt:
        continue
    for ro in offs:
        rr = v.row(d, ro)
        if rr is None:
            continue
        P[u64(rr[1], 0x18)].append(u64(rr[1], 8))
multi = {c: ps for c, ps in P.items() if len(ps) > 1}
out.update({"version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]), "sd1": dict(S), "sd1_bad": bad,
            "pct_rows": sum(len(p) for p in P.values()), "pct_children": len(P),
            "children_more_than_one_row": {"with an Object Table row": sum(1 for c in multi if c in oids),
                                           "without": sum(1 for c in multi if c not in oids)},
            "multi_examples": ["child 0x%x (%s) parents %s" % (c, "live" if c in oids else "dangling", ["0x%x" % p for p in ps])
                               for c, ps in sorted(multi.items())[:30]]})
print(json.dumps(out, sort_keys=True))
