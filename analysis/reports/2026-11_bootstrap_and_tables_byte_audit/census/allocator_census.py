#!/usr/bin/env python3
"""Allocator row byte census (1.14.3 scope; master B.2, B.7), over the leaf rows of the checkpoint's roots 1 (Medium), 2
(Container), 12 (Small, physical) and 11 (the Integrity State, an allocator: E176) as `rawwalk.py` reaches them (raw; verified references; the relaxed pass where no
Container Table copy verifies). Read-only; one image; one JSON line.

Per tier and row: the row header's key / value offsets, the key against the value's first 16 bytes, the value's
length against 0x18 + the bitmap rounded to 8, +0x10 / +0x12 / +0x14 / +0x15 / +0x16, and --
  - `free_eq_bitmap` (bitmap rows): +0x10 = length - popcount(bitmap) (master B.2's invariant);
  - `compact_free_rule` (compact rows): +0x10 = 0 or min(length, 0xFFFF);
  - `hint_eq_allocated`, split by +0x15: +0x16 (0xFFFF = the whole length) = the allocated count (popcount, or length -
    free on a compact row) -- RegionExToBPlusRow writes +0x16 only for a region with flag 0x200 (26100.9818);
  - the bitmap's bits past the length (the last byte's): all ones, zero or mixed (counted, not predicted: the dev set
    found them set on the Small allocator's short rows; they are excluded from the allocated count).
The summary (master B.2b) at the root page +0x78 (416 bytes, u64[52]): slot 0 by tier; slot 1 = the sum of the row
lengths; slot 2 = the sum of the free counts (rows' authoritative counts); the slots 3-51 non-zero.

    python3 allocator_census.py IMAGE
"""
import collections, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402
from object_table_census_lib import container_map  # noqa: E402

u16, u32, u64 = rawwalk.u16, rawwalk.u32, rawwalk.u64
img = sys.argv[1]
out = {"image": img, "population": "verified"}
v = rawwalk.Volume(img)
if v.state:
    out["state"] = v.state
    print(json.dumps(out, sort_keys=True))
    sys.exit(0)
if not container_map(v):
    v = rawwalk.Volume(img, relaxed=True)
    out["population"] = "relaxed (the Container Table's root page read without its digest)"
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


TIER = {1: "Medium", 2: "Container", 12: "Small", 11: "IntegrityState"}     # root 11: an allocator too (master B.7, E176)
for ri, tier in TIER.items():
    pages = list(v.tree(v.root_refs[ri], ri == 12, ri, "root%d" % ri, {}))
    tot_len = tot_free = 0
    for pg in pages:
        d = pg.data
        if d[:4] != b"MSB+":
            continue
        thoff, ntype, offs = v.node(d)
        if ntype:
            continue
        for ro in offs:
            rr = v.row(d, ro)
            if rr is None:
                continue
            k, val, fl = rr
            ko, kl, vo, vl = u16(d, ro + 4), u16(d, ro + 6), u16(d, ro + 0xA), u16(d, ro + 0xC)
            where = "%s row 0x%x" % (tier, u64(val, 0) if len(val) >= 8 else 0)
            C[tier + " key/value offsets"]["ko 0x%x kl %d vo 0x%x" % (ko, kl, vo)] += 1
            test(tier + " key_eq_value16", k == val[:16], where)
            if len(val) < 0x18:
                test(tier + " value_ge_0x18", False, "%s: %d bytes" % (where, len(val)))
                continue
            start, ln, free, flags, boff, fmt, hint = (u64(val, 0), u64(val, 8), u16(val, 0x10), u16(val, 0x12),
                                                       val[0x14], val[0x15], u16(val, 0x16))
            bitmap = flags & 1
            C[tier + " flags"]["0x%x" % flags] += 1
            C[tier + " +0x15"][fmt] += 1
            C[tier + " +0x14"]["0x%x (bitmap %d)" % (boff, bitmap)] += 1
            if bitmap:
                nb = (ln + 7) >> 3
                test(tier + " len_rule", len(val) == 0x18 + ((nb + 7) & ~7), "%s: %d bytes, length %d" % (where, len(val), ln))
                bm = val[boff:boff + nb]
                pop = sum(bin(b).count("1") for b in bm)
                tail = 0
                if ln % 8 and bm:                                  # the bits of the last byte past the length
                    pop -= bin(bm[-1] >> (ln % 8)).count("1")
                    tail = bm[-1] >> (ln % 8)
                    full = (1 << (8 - ln % 8)) - 1
                    C[tier + " tail bits past the length"]["all ones" if tail == full else "zero" if tail == 0 else "mixed"] += 1
                test(tier + " free_eq_bitmap", free == ln - pop, "%s: free %d, length %d, popcount in range %d" % (where, free, ln, pop))
                alloc = pop
                tot_free += ln - pop
            else:
                test(tier + " len_rule", len(val) == 0x18, "%s: %d bytes (compact)" % (where, len(val)))
                test(tier + " compact_free_rule", free in (0, min(ln, 0xFFFF)), "%s: free %d, length %d" % (where, free, ln))
                alloc = ln if free == 0 else 0
                tot_free += 0 if free == 0 else ln
            tot_len += ln
            want = 0xFFFF if alloc == ln else alloc & 0xFFFF
            test("%s hint_eq_allocated (+0x15 %d, %s)" % (tier, fmt, "bitmap" if bitmap else "compact"), hint == want,
                 "%s: +0x16 0x%x, allocated %d of %d" % (where, hint, alloc, ln))
            if hint != want:
                C["%s hint when it differs (+0x15 %d)" % (tier, fmt)]["0" if hint == 0 else "0xffff" if hint == 0xFFFF else "other"] += 1
    roots = [pg for pg in pages if pg.parent is None]
    if roots:
        rd = roots[0].data
        sumoff = 0x50 + u16(rd, 0x54)
        C[tier + " summary offset"]["0x%x" % sumoff] += 1
        s = rd[sumoff:sumoff + 416]
        C[tier + " summary slot 0"][u64(s, 0)] += 1
        test(tier + " summary_slot1_eq_lengths", u64(s, 8) == tot_len, "slot 1 %d, rows %d" % (u64(s, 8), tot_len))
        test(tier + " summary_slot2_eq_free", u64(s, 16) == tot_free, "slot 2 %d, rows %d" % (u64(s, 16), tot_free))
        for i in range(3, 52):
            if u64(s, 8 * i):
                C[tier + " summary non-zero slots"][i] += 1
out.update({"version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]), "cs": v.cs,
            "counters": {k: {str(a): b for a, b in c.most_common(30)} for k, c in C.items()}, "bad": dict(BAD)})
print(json.dumps(out, sort_keys=True))
