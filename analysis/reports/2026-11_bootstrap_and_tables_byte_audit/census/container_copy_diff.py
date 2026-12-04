#!/usr/bin/env python3
"""Where roots 7 and 8 of one volume differ (1.14.2 bootstrap audit, Container Table; master B.1's failover paragraph):
the rows matched by key, then per differing row the value offsets that differ and the flags pair (root 7, root 8);
rows present in one copy only. Raw, through `rawwalk.py` (verified references; the relaxed pass when neither root
verifies). Read-only; one image; one JSON line.

    python3 container_copy_diff.py IMAGE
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
    return {k: val for _pg, (k, val, fl) in v.leaf_rows(pages)}


r7, r8 = table(v, 7), table(v, 8)
if not r7 and not r8:
    v = rawwalk.Volume(img, relaxed=True)
    r7, r8 = table(v, 7, True), table(v, 8, True)
    out["population"] = "relaxed (the root pages read without their digests)"
offs = collections.Counter()
pairs = collections.Counter()
xor = collections.Counter()
ndiff = 0
for k in sorted(set(r7) & set(r8)):
    a, b = r7[k], r8[k]
    if a == b:
        continue
    ndiff += 1
    if len(a) != len(b):
        offs["length %d / %d" % (len(a), len(b))] += 1
        continue
    d = tuple(i for i in range(len(a)) if a[i] != b[i])
    offs[",".join("0x%x" % i for i in d)] += 1
    fa, fb = u32(a, 0x14), u32(b, 0x14)
    pairs["0x%x / 0x%x" % (fa, fb)] += 1
    xor["0x%x" % (fa ^ fb)] += 1
out.update({"rows7": len(r7), "rows8": len(r8), "rows_differing": ndiff,
            "only7": len(set(r7) - set(r8)), "only8": len(set(r8) - set(r7)),
            "differing_offsets": dict(offs), "flags_root7_root8": dict(pairs), "flags_xor": dict(xor)})
print(json.dumps(out, sort_keys=True))
