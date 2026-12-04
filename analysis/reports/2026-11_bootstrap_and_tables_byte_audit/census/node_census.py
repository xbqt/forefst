#!/usr/bin/env python3
"""Node header (master A.2a, `_SmsIndexHeader`) and table root descriptor (A.2b, `_SmsIndexRoot`) byte census (1.14.2
bootstrap audit, method step 3), over the MSB+ pages `rawwalk.py` reaches (verified references; each page once; a volume
whose Container Table no copy verifies is walked in the relaxed pass and marked). Read-only; one image; one JSON line.

Node header, at thoff = 0x50 + u32 page+0x50, every MSB+ page: the distribution of each field, and the predictions --
  - `validator`: the tests of `CheckIndexHeaderRecurse` (26100.9818 driver_export/node_header :62-93): +0x00 >= 0x28 and
    a multiple of 8; +0x04 >= +0x00; +0x10 >= +0x04; +0x20 >= +0x10; +0x20 - +0x10 >= 4 x +0x14; +0x20 <= the page's room
    after thoff; with +0x0D bit 0 clear +0x0C == 0, with it set 1 <= +0x0C <= 0xF7;
  - `count_eq_array`: +0x14 == (+0x20 - +0x10) / 4 (A.2a);
  - `free_eq_gap`: +0x08 == +0x10 - +0x04 (the space between the data cursor and the row-pointer array);
  - `level_child`: a child page's +0x0C == its parent's +0x0C - 1 (the parent named by the walk);
  - `leaf_iff_level0`: (+0x0D bit 0 clear) == (+0x0C == 0).
Table root descriptor, page+0x50, on each tree's root page (the page a root reference or an Object Table row reaches):
  - `desc_size`: u16 +0x04 == 0x28; `thoff_after_desc`: +0x00 >= 0x28;
  - `schema_mirror`: u32 +0x0C == u32 +0x10;
  - `cktype_eq_ref`: u16 +0x14 == the checksum type of the reference that reached the page;
  - `rows_eq_walk`: u64 +0x20 == the leaf rows the walk listed in that tree (only where every page of the tree verified);
  - `extents_eq_walk`: u64 +0x18 == the tree's leaf pages, or 0 for a one-page tree (A.2b), same condition.
Non-root pages: the distribution of u32 page+0x50.

    python3 node_census.py IMAGE
"""
import collections, json, os, sys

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
def census(v):
    """Every counter of one walk of `v` (the pages are streamed, never held)."""
    C = collections.defaultdict(collections.Counter)
    BAD = collections.defaultdict(list)
    NBAD = collections.Counter()

    def test(name, ok, what):
        C[name][ok] += 1
        if not ok:
            NBAD[name] += 1
            if len(BAD[name]) < 20:
                BAD[name].append(what)

    level_of = {}                 # plcn tuple -> +0x0C
    trees = collections.defaultdict(lambda: {"leaf_pages": 0, "leaf_rows": 0, "pages": 0})
    roots = []                    # (tree, reference type, descriptor fields, where)
    for pg, how in v.walk():
        d = pg.data
        if d[:4] != b"MSB+":
            continue
        key = tuple(pg.plcns)
        tree = how
        t = 0x50 + u32(d, 0x50)
        room = len(d) - t
        h = {"size": u32(d, t), "cursor": u32(d, t + 4), "free": u32(d, t + 8), "level": d[t + 0xC],
             "flags": d[t + 0xD], "x0e": u16(d, t + 0xE), "arr_start": u32(d, t + 0x10), "count": u32(d, t + 0x14),
             "x18": u64(d, t + 0x18), "arr_end": u32(d, t + 0x20), "x24": u32(d, t + 0x24)}
        level_of[key] = h["level"]
        where = "%s plcn %s" % (how, list(key))
        for f in ("size", "level", "flags", "x0e", "x24"):
            C["node " + f]["0x%x" % h[f]] += 1
        C["node x18 nonzero by tree"][(how.split()[0] if how.startswith("object") else how, h["x18"] != 0)] += 1
        ok = (h["size"] >= 0x28 and h["size"] % 8 == 0 and h["cursor"] >= h["size"] and h["arr_start"] >= h["cursor"]
              and h["arr_end"] >= h["arr_start"] and h["arr_end"] - h["arr_start"] >= 4 * h["count"]
              and h["arr_end"] <= room
              and ((h["flags"] & 1 == 0 and h["level"] == 0) or (h["flags"] & 1 and 1 <= h["level"] <= 0xF7)))
        test("validator", ok, "%s: %s" % (where, h))
        test("count_eq_array", h["count"] * 4 == h["arr_end"] - h["arr_start"], "%s: count %d, array %d bytes" % (
            where, h["count"], h["arr_end"] - h["arr_start"]))
        test("free_eq_gap", h["free"] == h["arr_start"] - h["cursor"], "%s: free %d, gap %d" % (
            where, h["free"], h["arr_start"] - h["cursor"]))
        test("leaf_iff_level0", (h["flags"] & 1 == 0) == (h["level"] == 0), "%s: level %d flags 0x%x" % (
            where, h["level"], h["flags"]))
        if pg.parent is not None and pg.parent in level_of:
            test("level_child", h["level"] == level_of[pg.parent] - 1, "%s: level %d, parent's %d" % (
                where, h["level"], level_of[pg.parent]))
        tr = trees[tree]
        tr["pages"] += 1
        if h["level"] == 0:
            tr["leaf_pages"] += 1
            tr["leaf_rows"] += h["count"]
        if pg.parent is None:
            desc = {"thoff": u32(d, 0x50), "dsize": u16(d, 0x54), "x06": u16(d, 0x56), "dflags": u32(d, 0x58),
                    "schema": u32(d, 0x5C), "schema2": u32(d, 0x60), "cktype": u16(d, 0x64), "integ": u16(d, 0x66),
                    "extents": u64(d, 0x68), "rows": u64(d, 0x70)}
            if pg.relaxed and pg.level == 0:      # the relaxed pass's unverified root page: no descriptor test applies
                C["desc: relaxed root page, not tested"][True] += 1
            else:
                roots.append((tree, pg.ref_type, desc, where))
        else:
            C["non-root page +0x50"]["0x%x" % u32(d, 0x50)] += 1
    # a tree's totals are compared only where its walk was complete: no unverified reference names it
    incomplete = {w.split("/")[0] for w, _r in v.unverified}
    for tree, kind, desc, where in roots:
        for f in ("dsize", "x06", "dflags", "integ"):
            C["desc " + f]["0x%x" % desc[f]] += 1
        C["desc schema"]["0x%x" % desc["schema"]] += 1
        test("desc_size", desc["dsize"] == 0x28, "%s: 0x%x" % (where, desc["dsize"]))
        test("thoff_after_desc", desc["thoff"] >= 0x28, "%s: 0x%x" % (where, desc["thoff"]))
        test("schema_mirror", desc["schema"] == desc["schema2"], "%s: 0x%x / 0x%x" % (
            where, desc["schema"], desc["schema2"]))
        test("cktype_eq_ref", desc["cktype"] == kind, "%s: 0x%x, reference type %d" % (where, desc["cktype"], kind))
        tag = tree.replace("root ", "root").replace("object ", "oid")
        if tag not in incomplete:
            tr = trees[tree]
            test("rows_eq_walk", desc["rows"] == tr["leaf_rows"], "%s: +0x20 %d, walked %d" % (
                where, desc["rows"], tr["leaf_rows"]))
            want = 0 if tr["pages"] == 1 else tr["leaf_pages"]
            test("extents_eq_walk", desc["extents"] == want, "%s: +0x18 %d, walked %d leaf pages of %d" % (
                where, desc["extents"], tr["leaf_pages"], tr["pages"]))
    return C, BAD, NBAD, trees, roots


C, BAD, NBAD, trees, roots = census(v)
if not trees and (v.state or "").startswith("no Container Table row read"):
    v = rawwalk.Volume(img, relaxed=True)
    out["population"] = "relaxed (the Container Table's root page read without its digest)"
    C, BAD, NBAD, trees, roots = census(v)
out.update({"walk_state": v.state, "relaxed_used": v.relaxed_used, "ct_root": getattr(v, "ct_root", None),
            "pages": sum(t["pages"] for t in trees.values()), "trees": len(trees), "roots": len(roots),
            "unverified": len(v.unverified), "version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]), "cs": v.cs,
            "counters": {k: {str(a): b for a, b in c.items()} for k, c in C.items()},
            "bad": dict(BAD), "bad_count": dict(NBAD)})
print(json.dumps(out, sort_keys=True))
