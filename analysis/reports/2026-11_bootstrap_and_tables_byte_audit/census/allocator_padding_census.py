#!/usr/bin/env python3
"""The allocator bitmap's bits past the range's length (1.14.3 scope; master B.2): on every bitmap row of roots 1, 2, 11,
12 whose length leaves bits unused in the stored bitmap (the value's bytes from +0x18 to its end), which of those bits are
set -- all up to the next 32-bit boundary and none after (the shape `RtlSetAllBits` on a ULONG-granular bitmap would
leave), or another shape. Raw, rawwalk.py (verified references). Read-only; one image; one JSON line.
    python3 allocator_padding_census.py IMAGE
"""
import collections, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402
from object_table_census_lib import container_map  # noqa: E402

u16, u64 = rawwalk.u16, rawwalk.u64
img = sys.argv[1]
out = {"image": img}
v = rawwalk.Volume(img)
if v.state or not container_map(v):
    out["state"] = v.state or "no Container Table row read"
    print(json.dumps(out, sort_keys=True))
    sys.exit(0)
C = collections.defaultdict(collections.Counter)
EX = []
for ri in (1, 2, 11, 12):
    for pg, (k, val, fl) in v.leaf_rows(list(v.tree(v.root_refs[ri], ri == 12, ri, "root%d" % ri, {}))):
        if len(val) < 0x18 or not (u16(val, 0x12) & 1):
            continue
        ln = u64(val, 8)
        bm = val[val[0x14]:]
        total = len(bm) * 8
        if ln >= total:
            C["root %d: no unused bits" % ri][True] += 1
            continue
        bits = [(bm[i >> 3] >> (i & 7)) & 1 for i in range(ln, total)]
        b32 = (ln + 31) // 32 * 32
        shape = ("ones to the 32-bit boundary, zero after" if all(bits[:b32 - ln]) and not any(bits[b32 - ln:])
                 else "all zero" if not any(bits) else "other")
        C["root %d: length %d, %d unused bits" % (ri, ln, total - ln)][shape] += 1
        if shape == "other" and len(EX) < 5:
            EX.append("root %d row 0x%x: %s" % (ri, u64(val, 0), bm.hex()))
out.update({"version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]), "examples": EX,
            "counters": {k: {str(a): b for a, b in c.items()} for k, c in C.items()}})
print(json.dumps(out, sort_keys=True))
