#!/usr/bin/env python3
"""The key-base test of CheckIndexHeaderRecurse on every MSB+ page rawwalk.py reaches (verified references; the relaxed
pass where no Container Table copy verifies). Read-only; one image; one JSON line.
    python3 node_keybase_census.py IMAGE

The driver's test (driver_export/node_header/CheckIndexHeaderRecurse: the loop bound 26100.9818 :501-508, 26100.8115
:710-721, 29574 :357-363; the test 26100.9818 :552-577, 26100.8115 :742-774, 29574 :383-415), applied when the table
definition's flag word (+0x2C) carries 0x2 -- the flag InitializeIndexHeader copies into node +0x0D bit 0x4, so here the
pages with bit 0x4:
  node +0x0D bit 0x8 set: for each key-index entry -- all `count` entries on a leaf (+0x0C == 0), the first count-1 on
  an inner node -- (entry >> 16) + node +0x18 == the row's key u64 (row flag 0x40: the u64 at row +0x0C; row flag
  0x2: -1; else the u64 at row + the key offset u16 at row +0x04), modulo 2^64; on an inner node the last entry's upper
  u16 == 0xFFFF;
  bit 0x8 clear: node +0x18 == 0, but only on a volume formatted since 0x30f (3.15).
Also, on every inner node (any table): the last row carries row flag 0x2 (the driver's check before the key test).
Counted on every page (bit 0x4 or not), so the pages the driver does not test show what they hold.
"""
import collections, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402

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
        return u64(d, ro + 0xC), "flag 0x40"
    if fl & 2:
        return M64, "flag 0x2"
    return u64(d, ro + u16(d, ro + 4)), "key offset"


def census(v):
    P = collections.Counter()     # pages by class
    R = collections.Counter()     # rows by class
    ex = collections.defaultdict(list)
    schema_of = {}
    n = 0
    for pg, how in v.walk():
        d = pg.data
        if d[:4] != b"MSB+":
            continue
        n += 1
        t = 0x50 + u32(d, 0x50)
        if pg.parent is None:
            schema_of[how] = u32(d, 0x5C)
        sch = schema_of.get(how)
        s = "0x%x" % sch if sch is not None else "?"
        level, fb, x18 = d[t + 0xC], d[t + 0xD], u64(d, t + 0x18)
        count, ist = u32(d, t + 0x14), u32(d, t + 0x10)
        b4, b8 = bool(fb & 4), bool(fb & 8)
        ents = []
        for j in range(count):
            p = t + ist + 4 * j
            if p + 4 > len(d):
                break
            ents.append(u32(d, p))
        cls = "schema %s | bit 0x4 %d | bit 0x8 %d | level %s | +0x18 %s" % (
            s, b4, b8, "0" if level == 0 else ">0", "non-zero" if x18 else "zero")
        P[cls] += 1
        where = "%s plcn %s" % (how, ",".join("0x%x" % x for x in pg.plcns[:1]))
        if level != 0:                                   # inner node: the last row must carry row flag 0x2
            if ents and t + (ents[-1] & 0xFFFF) + 0xA <= len(d) and u16(d, t + (ents[-1] & 0xFFFF) + 8) & 2:
                P["inner pages: last row has row flag 0x2"] += 1
            else:
                P["inner pages: last row WITHOUT row flag 0x2"] += 1
                if len(ex["inner last row"]) < 5:
                    ex["inner last row"].append(where)
        if b8:
            nloop = len(ents) - 1 if level != 0 else len(ents)
            ok = True
            for e in ents[:nloop]:
                ro = t + (e & 0xFFFF)
                if ro + 0x14 > len(d):
                    R["bit 0x8: row out of page"] += 1
                    ok = False
                    continue
                k, src = key_of(d, ro)
                R["bit 0x8: key from " + src] += 1
                kl = u16(d, ro + 6)
                if src == "key offset" and kl < 8:
                    R["bit 0x8: key shorter than 8 bytes"] += 1
                if ((e >> 16) + x18) & M64 == k:
                    R["bit 0x8: (entry >> 16) + (+0x18) == key"] += 1
                else:
                    R["bit 0x8: (entry >> 16) + (+0x18) != key"] += 1
                    ok = False
                    if len(ex["bit 0x8 failing row"]) < 8:
                        ex["bit 0x8 failing row"].append("%s level %d +0x18 0x%x hi16 0x%x key 0x%x rowflags 0x%x" % (
                            where, level, x18, e >> 16, k, u16(d, ro + 8)))
            if level != 0 and ents:
                if ents[-1] >> 16 == 0xFFFF:
                    R["bit 0x8 inner: last entry upper u16 0xFFFF"] += 1
                else:
                    R["bit 0x8 inner: last entry upper u16 NOT 0xFFFF"] += 1
                    ok = False
            P["bit 0x8 pages: every test holds" if ok else "bit 0x8 pages: a test FAILS"] += 1
            tested = ents[:nloop]
            if tested:
                lo = min(e >> 16 for e in tested)
                P["bit 0x8 pages | +0x18 %s | smallest upper u16 %s" % (
                    "zero" if x18 == 0 else "non-zero",
                    "0 (+0x18 = the smallest key)" if lo == 0 else "1 (+0x18 = the smallest key - 1)" if lo == 1
                    else "> 1")] += 1
            if not b4:
                P["bit 0x8 on a page WITHOUT bit 0x4"] += 1
                if len(ex["bit 0x8 without 0x4"]) < 5:
                    ex["bit 0x8 without 0x4"].append(where)
        else:
            last = len(ents) - 1 if level != 0 else None
            for i, e in enumerate(ents):
                h = e >> 16
                R["no bit 0x8 | bit 0x4 %d | %s | upper u16 %s" % (
                    b4, "inner node, last entry" if i == last else "inner node, other entry" if level else "leaf entry",
                    "0xFFFF" if h == 0xFFFF else "0" if h == 0 else "other")] += 1
            implied = set()
            for i, e in enumerate(ents):
                if i == last or e >> 16 == 0xFFFF:
                    continue
                ro = t + (e & 0xFFFF)
                if ro + 0x14 <= len(d):
                    implied.add((key_of(d, ro)[0] - (e >> 16)) & M64)
            if implied:
                # a page without bit 0x8 whose tested entries are not all 0xFFFF: the base each entry implies
                one = len(implied) == 1
                b = next(iter(implied)) if one else None
                P["no bit 0x8, a tested entry not 0xFFFF | bit 0x4 %d | %s" % (
                    b4, ("one implied base, == +0x18" if b == x18 else "one implied base, != +0x18 (0x%s)" % (
                        "0" if x18 == 0 else "non-zero")) if one else "entries imply different bases")] += 1
                if len(ex["no bit 0x8, a tested entry not 0xFFFF"]) < 12:
                    ex["no bit 0x8, a tested entry not 0xFFFF"].append(
                        "%s %s level %d +0x18 0x%x rows %d implied bases %s" % (
                            where, s, level, x18, len(ents), sorted(hex(x) for x in implied)[:4]))
            if x18:
                # what +0x18 holds where the driver does not test it: is it still a base of the page's keys?
                ks = []
                for e in ents[:len(ents) - 1 if level != 0 else len(ents)]:
                    ro = t + (e & 0xFFFF)
                    if ro + 0x14 <= len(d):
                        ks.append(key_of(d, ro)[0])
                rel = ("no keyed row" if not ks else
                       "+0x18 <= every key" if all(x18 <= k for k in ks) else
                       "+0x18 > a key")
                fits = bool(ks) and all(0 <= k - x18 < 0xFFFF for k in ks)
                P["no bit 0x8, +0x18 non-zero | bit 0x4 %d | %s | key - (+0x18) fits a u16 %d" % (b4, rel, fits)] += 1
                if len(ex["no bit 0x8, +0x18 non-zero"]) < 40:
                    ex["no bit 0x8, +0x18 non-zero"].append(
                        "%s %s level %d +0x18 0x%x rows %d min key %s max key %s upper u16 %s" % (
                            where, s, level, x18, len(ents), hex(min(ks)) if ks else "-", hex(max(ks)) if ks else "-",
                            ", ".join("0x%x" % (e >> 16) for e in ents)))
    return P, R, ex, n


P, R, ex, n = census(v)
if not n and (v.state or "").startswith("no Container Table row read"):
    v = rawwalk.Volume(img, relaxed=True)
    out["population"] = "relaxed (the Container Table's root page read without its digest)"
    P, R, ex, n = census(v)
out.update({"pages": n, "version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]), "cluster": v.cs,
            "pages_by_class": dict(P), "rows": dict(R), "examples": dict(ex)})
print(json.dumps(out, sort_keys=True))
