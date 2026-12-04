#!/usr/bin/env python3
"""Container Table: the flags bits 0x2000 / 0x4000 (value +0x14) against the allocated-cluster count (value +0x20) and
the container's clusters (+0x18), per root (7, 8) -- the test of the reading that 0x4000 is set when the count equals
the container's clusters and 0x2000 when it is 0 (RefreshContainerAllocationStatusInContainerEntry, 26100.9818). Raw,
through rawwalk.py (verified references; the relaxed pass when neither root verifies). Read-only; one image; one JSON
line: counts of (root, bit 0x2000, bit 0x4000, count class) with count class 0 / cpc / between / all-ones / above.

    python3 container_flags_count_census.py IMAGE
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


def table(v, root, trust=False):
    pages = list(v.tree(v.root_refs[root], True, root, "root%d" % root, {}, trust_root=trust))
    return [val for _pg, (k, val, fl) in v.leaf_rows(pages)]


r = {7: table(v, 7), 8: table(v, 8)}
if not r[7] and not r[8]:
    v = rawwalk.Volume(img, relaxed=True)
    r = {7: table(v, 7, True), 8: table(v, 8, True)}
    out["population"] = "relaxed (the root pages read without their digests)"
C = collections.Counter()
for root, vals in r.items():
    for val in vals:
        if len(val) < 0x28:
            continue
        fl, cpc, cnt = u32(val, 0x14), u32(val, 0x18), u64(val, 0x20)
        cls = ("all-ones" if cnt == 0xFFFFFFFFFFFFFFFF else "0" if cnt == 0 else "cpc" if cnt == cpc
               else "between" if cnt < cpc else "above")
        C["root %d | 0x2000 %d | 0x4000 %d | count %s" % (root, bool(fl & 0x2000), bool(fl & 0x4000), cls)] += 1
out.update({"version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]), "counts": dict(C)})
print(json.dumps(out, sort_keys=True))
