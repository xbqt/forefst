#!/usr/bin/env python3
"""Node header +0x08 census (1.14.2, the node header audit): on every MSB+ page `rawwalk.py` reaches, whether
+0x08 == (+0x10 - +0x04) + the bytes of the rows in the data area (thoff + 0x28 .. thoff + +0x04, each row's u32 size its
stride rounded up to 8, master C.0) that the row-pointer array does not list. Counted per outcome, with the first 20
counterexamples; a page whose data area does not parse row by row is counted apart, never as a result. Read-only.

    python3 free_space_census.py IMAGE
"""
import collections, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402

u16, u32 = rawwalk.u16, rawwalk.u32
img = sys.argv[1]
v = rawwalk.Volume(img)
out = {"image": img, "population": "verified"}
if v.state:
    out["state"] = v.state
    print(json.dumps(out, sort_keys=True))
    sys.exit(0)


def run(v):
    res, ex = collections.Counter(), []
    for pg, how in v.walk():
        d = pg.data
        if d[:4] != b"MSB+":
            continue
        t = 0x50 + u32(d, 0x50)
        cur, free, a, e = u32(d, t + 4), u32(d, t + 8), u32(d, t + 0x10), u32(d, t + 0x20)
        listed = {u16(d, t + p) for p in range(a, e, 4)}
        off, unl, nun = 0x28, 0, 0
        while off < cur:
            sz = u32(d, t + off)
            if sz < 0x10 or off + sz > cur:
                break
            if off not in listed:
                unl += sz
                nun += 1
            off += (sz + 7) & ~7
        if off < cur:
            res["data area does not parse"] += 1
            continue
        diff = free - (a - cur)
        k = "free = gap + unlisted rows" if diff == unl else "other"
        res[k] += 1
        res["pages with unlisted rows"] += nun > 0
        if k == "other" and len(ex) < 20:
            ex.append("%s plcn %s: free %d, gap %d, unlisted %d bytes in %d rows" % (how, pg.plcns, free, a - cur, unl, nun))
    return res, ex


res, ex = run(v)
if not res and (v.state or "").startswith("no Container Table row read"):
    v = rawwalk.Volume(img, relaxed=True)
    out["population"] = "relaxed (the Container Table's root page read without its digest)"
    res, ex = run(v)
out.update({"counts": dict(res), "examples": ex, "walk_state": v.state})
print(json.dumps(out, sort_keys=True))
