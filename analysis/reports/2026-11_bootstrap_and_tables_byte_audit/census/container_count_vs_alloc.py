#!/usr/bin/env python3
"""The auditor's request R2: on one image, every Container Table row (root 7 or root 8) whose 0x2000 / 0x4000 disagree
with its own allocated count (+0x20: 0x2000 iff 0, 0x4000 iff == +0x18) -- printed whole in both copies, with the
clusters the Medium allocator (root 1) marks allocated in its real range and the Medium allocator rows that cover it.
rawwalk.py (verified references). Read-only; one image; text.
    python3 container_count_vs_alloc.py IMAGE
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402
from object_table_census_lib import container_map  # noqa: E402

u16, u32, u64 = rawwalk.u16, rawwalk.u32, rawwalk.u64


def popcount_bits(bm, a, b):
    """The set bits a .. b-1 of a little-endian bitmap (as container_alloc_census.py)."""
    b = min(b, 8 * len(bm))
    if a >= b:
        return 0
    x = int.from_bytes(bm[a >> 3:(b + 7) >> 3], "little") >> (a & 7)
    return bin(x & ((1 << (b - a)) - 1)).count("1")

v = rawwalk.Volume(sys.argv[1])
if v.state:
    sys.exit("state: %s" % v.state)
if not container_map(v):            # root 1 is read through the Container Table (roots 7, 8, 12 are physical)
    sys.exit("no Container Table row read")


def rows(root):
    pages = list(v.tree(v.root_refs[root], root in (7, 8, 12), root, "root%d" % root, {}))
    return [val for _pg, (k, val, fl) in v.leaf_rows(pages)]


ct = {r: {u64(val, 0): val for val in rows(r) if len(val) >= 0x30} for r in (7, 8)}
med = sorted((u64(val, 0), u64(val, 8), u16(val, 0x10), u16(val, 0x12), val) for val in rows(1) if len(val) >= 0x18)


def alloc(a, b):
    n, cover = 0, []
    for s, ln, free, fl, val in med:
        lo, hi = max(a, s), min(b, s + ln)
        if lo >= hi:
            continue
        if fl & 1:
            k = popcount_bits(val[val[0x14]:val[0x14] + ((ln + 7) >> 3)], lo - s, hi - s)
            kind = "bitmap"
        else:
            k = (hi - lo) if free == 0 else 0
            kind = "compact, free %d" % free
        n += k
        cover.append("0x%x+0x%x (%s): %d allocated in the range" % (s, ln, kind, k))
    return n, cover


def hexrow(val):
    return "\n".join("        +%03x: %s" % (i, val[i:i + 16].hex(" ")) for i in range(0, len(val), 16))


print("image %s, version %d.%d, Container Table rows: root 7 %d, root 8 %d; Medium allocator rows %d" % (
    sys.argv[1].split("/disks/")[-1], v.vbr[0x28], v.vbr[0x29], len(ct[7]), len(ct[8]), len(med)))
for root in (7, 8):
    for cid, val in sorted(ct[root].items()):
        fl, cpc, cnt = u32(val, 0x14), u32(val, 0x18), u64(val, 0x20)
        exp = (0x2000 if cnt == 0 else 0) | (0x4000 if cnt == cpc else 0)
        if fl & 0x6000 == exp:
            continue
        start, length = u64(val, len(val) - 16), u64(val, len(val) - 8)
        n, cover = alloc(start, start + length)
        print("\nroot %d, container 0x%x: flags 0x%x, +0x18 %d, stored count +0x20 %d -> expected flags&0x6000 0x%x; "
              "the Medium allocator: %d of %d allocated in the real range 0x%x+0x%x" % (
                  root, cid, fl, cpc, cnt, exp, n, length, start, length))
        for c in cover:
            print("    Medium row " + c)
        for r in (7, 8):
            w = ct[r].get(cid)
            print("    root %d's row (%s bytes):" % (r, len(w) if w else "no row"))
            if w:
                print(hexrow(w))
