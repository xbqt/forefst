#!/usr/bin/env python3
"""Container Table flags against the allocators (the auditor's ctflags.py / ctflags3.py tests, on rawwalk.py: verified
references, every partition offset and root-table layout; the relaxed pass where no Container Table copy verifies).
Read-only; one image; one JSON line.
    python3 container_alloc_census.py IMAGE

Per Container Table row (root 7 and root 8 apart; value +0x14 flags, +0x18 clusters per container, the real range =
the u64 pair at value[len-16] / value[len-8]):
  (a) 0x2000 / 0x4000: the clusters of the real range the Medium allocator (root 1) marks allocated -- bitmap rows
      (+0x12 bit 0x1): the range's bits; compact rows: allocated when +0x10 == 0, free when +0x10 == min(length,
      0xFFFF), else counted "odd" and the container not tested. Expected: 0x2000 iff none allocated, 0x4000 iff the
      count equals +0x18; a range not wholly covered by Medium allocator rows is counted apart, not tested.
  (b) 0x0001 / 0x0200 (root 7): is the real range covered (in part) by a row of the Small allocator (root 12) / of the
      Container allocator (root 2); does it hold a page this walk reached (the walk's physical LCNs; the auditor's
      script scans the image for any MSB+ page instead, stale pages included).
"""
import bisect, collections, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402

u16, u32, u64 = rawwalk.u16, rawwalk.u32, rawwalk.u64
img = sys.argv[1]
out = {"image": img, "population": "verified"}
v = rawwalk.Volume(img)
if v.state:
    out["state"] = v.state
    print(json.dumps(out, sort_keys=True))
    sys.exit(0)


def rows(v, root, trust=False):
    pages = list(v.tree(v.root_refs[root], root in (7, 8, 12), root, "root%d" % root, {},
                        trust_root=trust and root in (7, 8)))
    return [val for _pg, (k, val, fl) in v.leaf_rows(pages)]


def popcount_bits(bm, a, b):
    """The set bits a .. b-1 of a little-endian bitmap (bit i = byte i >> 3, bit i & 7)."""
    b = min(b, 8 * len(bm))
    if a >= b:
        return 0
    x = int.from_bytes(bm[a >> 3:(b + 7) >> 3], "little") >> (a & 7)
    return bin(x & ((1 << (b - a)) - 1)).count("1")


def run(v, trust):
    ct = {7: rows(v, 7, trust), 8: rows(v, 8, trust)}
    if not ct[7] and not ct[8]:
        return None
    # the walk's pages (physical LCNs): needs the container map, which v.walk() builds
    walked = sorted(l for pg, how in v.walk() for l in pg.plcns if l)
    med = []
    for val in rows(v, 1):
        if len(val) < 0x18:
            continue
        s, ln, free, fl, boff = u64(val, 0), u64(val, 8), u16(val, 0x10), u16(val, 0x12), val[0x14]
        if fl & 1:
            med.append((s, ln, "bm", val[boff:boff + ((ln + 7) >> 3)]))
        else:
            med.append((s, ln, "alloc" if free == 0 else "free" if free == min(ln, 0xFFFF) else "odd", None))
    med.sort()
    starts = [m[0] for m in med]

    def allocated(a, b):
        n = cov = 0
        i = max(0, bisect.bisect_right(starts, a) - 1)
        while i < len(med) and med[i][0] < b:
            s, ln, kind, bm = med[i]
            i += 1
            lo, hi = max(a, s), min(b, s + ln)
            if lo >= hi:
                continue
            cov += hi - lo
            if kind == "alloc":
                n += hi - lo
            elif kind == "bm":
                n += popcount_bits(bm, lo - s, hi - s)
            elif kind == "odd":
                return None, cov
        return n, cov

    def ranges(root):
        return sorted((u64(val, 0), u64(val, 8)) for val in rows(v, root) if len(val) >= 0x10)
    small, cont = ranges(12), ranges(2)

    def cover(R, a, b):
        return sum(max(0, min(b, s + l) - max(a, s)) for s, l in R)

    def holds_page(a, b):
        return bisect.bisect_left(walked, b) - bisect.bisect_left(walked, a) > 0

    A = collections.Counter()
    B = collections.Counter()
    ex = collections.defaultdict(list)
    for root in (7, 8):
        for val in ct[root]:
            if len(val) < 0x30:
                A["root %d: value shorter than 0x30" % root] += 1
                continue
            cid, fl, cpc = u64(val, 0), u32(val, 0x14), u32(val, 0x18)
            start, length = u64(val, len(val) - 16), u64(val, len(val) - 8)
            n, cov = allocated(start, start + length)
            if n is None or cov != length:
                A["root %d: real range not wholly covered by Medium allocator rows (or an odd compact row)" % root] += 1
                continue
            cls = "none allocated" if n == 0 else "all allocated" if n == cpc else "partly"
            exp = (0x2000 if n == 0 else 0) | (0x4000 if n == cpc else 0)
            got = fl & 0x6000
            A["root %d | %s | %s | flags&0x6000 0x%x" % (root, "agree" if got == exp else "DISAGREE", cls, got)] += 1
            if got != exp and len(ex["0x2000/0x4000 disagree"]) < 10:
                ex["0x2000/0x4000 disagree"].append("root %d id 0x%x flags 0x%x cpc %d allocated %d real 0x%x+0x%x" % (
                    root, cid, fl, cpc, n, start, length))
            if root == 7:
                B["%s | %s | %s | %s | %s" % (
                    "0x0001" if fl & 1 else "-", "0x0200" if fl & 0x200 else "-",
                    "Small alloc row" if cover(small, start, start + length) else "-",
                    "Container alloc row" if cover(cont, start, start + length) else "-",
                    "holds a walked page" if holds_page(start, start + length) else "no walked page")] += 1
                if fl & 1 and not cover(small, start, start + length) and len(ex["0x0001 without a Small row"]) < 10:
                    ex["0x0001 without a Small row"].append("id 0x%x flags 0x%x real 0x%x+0x%x allocated %d" % (
                        cid, fl, start, length, n))
    return {"ct_rows": {str(r): len(ct[r]) for r in ct}, "medium_rows": len(med), "small_rows": len(small),
            "container_alloc_rows": len(cont), "walked_page_lcns": len(walked),
            "flags_6000": dict(A), "flags_0001_0200": dict(B), "examples": dict(ex)}


res = run(v, False)
if res is None:
    v = rawwalk.Volume(img, relaxed=True)
    out["population"] = "relaxed (the Container Table's root page read without its digest)"
    res = run(v, True)
if res is None:
    out["state"] = "no Container Table row read"
else:
    out.update(res)
out.update({"version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]), "cluster": v.cs})
print(json.dumps(out, sort_keys=True))
