#!/usr/bin/env python3
"""Embedded table nodes (tables that live inside a row's value: attribute tables, stream sets, extent maps) on every leaf
row of every tree rawwalk.py reaches (verified references; the relaxed pass where no Container Table copy verifies):
their node header +0x0D bits, +0x18, the key-index entries' upper u16, and on a node with bit 0x8 the driver's
key-base test (CheckIndexHeaderRecurse, as node_keybase_census.py). The open step of item 4.4 (the stream-set schemas
0x120 / 0x1A0 carry flag 0x2 and their node headers were not measured) and of 4.7 (the tool's salvage scan walks
entries while their upper u16 reads 0xFFFF). Read-only; one image; one JSON line.
    python3 embedded_node_census.py IMAGE

An embedded root is found where a value holds, at a 4-aligned offset p, a descriptor like a page's (u32 +0x00 = the
offset from p to the node header, u16 +0x04 = 0x28; the schema at +0x0C) and the node header there validates: u32
+0x00 = 0x28, the key-index array [+0x10, +0x20) inside the value and holding +0x14 entries (4 bytes each). Every
4-aligned offset of the value is tried, so nested embedded tables are found in the same pass. Positions are counted
once per value.
"""
import collections, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402
import embedded_live  # noqa: E402

u16, u32, u64 = rawwalk.u16, rawwalk.u32, rawwalk.u64
M64 = 0xFFFFFFFFFFFFFFFF
img = sys.argv[1]
out = {"image": img, "population": "verified"}
v = rawwalk.Volume(img)
if v.state:
    out["state"] = v.state
    print(json.dumps(out, sort_keys=True))
    sys.exit(0)


def key_of(d, ro):
    fl = u16(d, ro + 8)
    if fl & 0x40:
        return u64(d, ro + 0xC)
    if fl & 2:
        return M64
    return u64(d, ro + u16(d, ro + 4))


def nodes_in(val):
    """(p, node) for every embedded root descriptor at a 4-aligned offset p of val whose node header validates."""
    L = len(val)
    i = val.find(b"\x28\x00", 4)
    while i != -1:
        p = i - 4
        if p % 4 == 0 and p + 0x10 <= L:
            node = p + u32(val, p)
            if p < node and node + 0x28 <= L and u32(val, node) == 0x28:
                a, cnt, e = u32(val, node + 0x10), u32(val, node + 0x14), u32(val, node + 0x20)
                if 0x28 <= a <= e and node + e <= L and e - a >= 4 * cnt:
                    yield p, node
        i = val.find(b"\x28\x00", i + 1)


def census(v):
    P, R = collections.Counter(), collections.Counter()
    PL, RL = collections.Counter(), collections.Counter()   # R3 (round 2b): the same, by live class (embedded_live.py)
    ex = collections.defaultdict(list)
    nvals = 0
    for pg, how in v.walk():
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
            val = rr[1]
            if len(val) < 0x50:
                continue
            nvals += 1
            found = list(nodes_in(val))
            cls = embedded_live.classify(val, found)
            for p, t in found:
                lc = cls[t]
                sch = u32(val, p + 0x0C)
                level, fb, x18 = val[t + 0xC], val[t + 0xD], u64(val, t + 0x18)
                cnt, ist = u32(val, t + 0x14), u32(val, t + 0x10)
                b4, b8 = bool(fb & 4), bool(fb & 8)
                pk = "schema 0x%x | bit 0x4 %d | bit 0x8 %d | level %s | +0x18 %s" % (
                    sch, b4, b8, "0" if level == 0 else ">0", "non-zero" if x18 else "zero")
                P[pk] += 1
                PL[lc + " | " + pk] += 1
                ents = [u32(val, t + ist + 4 * j) for j in range(cnt)]
                last = len(ents) - 1 if level else None
                for j, e in enumerate(ents):
                    h = e >> 16
                    rk = "bit 0x8 %d | bit 0x4 %d | %s | upper u16 %s" % (
                        b8, b4, "inner node, last entry" if j == last else "inner node, other" if level else "leaf entry",
                        "0xFFFF" if h == 0xFFFF else "0" if h == 0 else "other")
                    R[rk] += 1
                    RL[lc + " | " + rk] += 1
                where = "%s plcn 0x%x value at page +0x%x, node at value +0x%x, schema 0x%x" % (
                    how, pg.plcns[0], ro, t, sch)
                if b8:
                    ok = True
                    for e in ents[:len(ents) - 1 if level else len(ents)]:
                        r = t + (e & 0xFFFF)
                        if r + 0x14 > len(val):
                            ok = False
                            continue
                        good = ((e >> 16) + x18) & M64 == key_of(val, r)
                        R["bit 0x8: (entry >> 16) + (+0x18) %s key" % ("==" if good else "!=")] += 1
                        ok &= good
                    if level and ents and ents[-1] >> 16 != 0xFFFF:
                        ok = False
                    P["bit 0x8 nodes: every test holds" if ok else "bit 0x8 nodes: a test FAILS"] += 1
                    PL[lc + " | " + ("bit 0x8 nodes: every test holds" if ok else "bit 0x8 nodes: a test FAILS")] += 1
                    if len(ex["bit 0x8 node"]) < 6:
                        ex["bit 0x8 node"].append("%s +0x18 0x%x rows %d upper %s" % (
                            where, x18, len(ents), [hex(e >> 16) for e in ents[:8]]))
                elif any(e >> 16 not in (0, 0xFFFF) for e in ents) and len(ex["no bit 0x8, other upper u16"]) < 6:
                    ex["no bit 0x8, other upper u16"].append("%s upper %s" % (where, [hex(e >> 16) for e in ents[:8]]))
    return P, R, ex, nvals, PL, RL


P, R, ex, n, PL, RL = census(v)
if not n and (v.state or "").startswith("no Container Table row read"):
    v = rawwalk.Volume(img, relaxed=True)
    out["population"] = "relaxed (the Container Table's root page read without its digest)"
    P, R, ex, n, PL, RL = census(v)
out.update({"values_scanned": n, "version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]), "nodes_by_class": dict(P),
            "entries": dict(R), "examples": dict(ex), "nodes_by_live_class": dict(PL), "entries_by_live_class": dict(RL)})
print(json.dumps(out, sort_keys=True))
