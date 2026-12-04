#!/usr/bin/env python3
"""Object Table rows, two questions the readings left (1.14.3 scope; master B.3): (1) on the legacy values (+0x10 = 200)
the 32 bytes no writer of 17134 writes (`FormatObjectRecord`: the payload ends at 0xC8 + its length; `NewLength` zeroes
the value's last 8 bytes; the second reading): zero, or what; (2) which objects carry no payload (+0x14 = 0). Roots 0
and 5 as rawwalk.py reaches them (raw; verified references; the relaxed pass where no Container Table copy verifies).
Read-only; one image; one JSON line.
    python3 object_table_tail_census.py IMAGE
"""
import collections, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402
from object_table_census_lib import container_map  # noqa: E402

u32, u64 = rawwalk.u32, rawwalk.u64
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
EX = []
pages = list(v.tree(v.root_refs[0], False, 0, "root0", {}))
for pg, (k, val, fl) in v.leaf_rows(pages):
    if len(k) < 16 or len(val) < 0x48:
        continue
    oid, x10, x14 = u64(k, 8), u32(val, 0x10), u32(val, 0x14)
    if x14 == 0:
        C["no payload: oid"]["0x%x" % oid] += 1
    else:
        C["payload: oid range"]["< 0x700" if oid < 0x700 else ">= 0x700"] += 1
    if x10 == 200:
        a, b = 0xC8 + x14, len(val) - 8
        tail, last8 = val[a:b], val[b:]
        nz = sum(1 for x in tail if x)
        C["legacy unwritten bytes non-zero"][nz] += 1
        C["legacy last 8 bytes zero"][not any(last8)] += 1
        if nz and len(EX) < 5:
            EX.append("oid 0x%x: 0x%x-0x%x %s" % (oid, a, b - 1, tail.hex()))
out.update({"version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]), "examples": EX,
            "counters": {k: {str(a): b for a, b in c.most_common(40)} for k, c in C.items()}})
print(json.dumps(out, sort_keys=True))
