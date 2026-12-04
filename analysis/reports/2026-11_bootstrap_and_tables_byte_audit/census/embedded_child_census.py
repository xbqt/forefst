#!/usr/bin/env python3
"""The pages below embedded inner nodes (the auditor's answer check of 2026-11-29, section 3.1): an embedded table (a
table inside a row's value) whose root node is an inner node has rows whose values are page references; the pages they
reach are reached from no checkpoint root and no Object Table row, so `rawwalk.py`'s walk -- the population of the
page-header, node-header, table-root, key-base and free-space censuses -- does not yield them. This census follows them
(each reference's digest verified, virtual LCNs through the Container Table, as rawwalk.py's `tree`) and applies to each
page the predictions those censuses tested on the walked pages. Read-only; one image; one JSON line.

    python3 embedded_child_census.py IMAGE

Embedded nodes: found in the value of every row an MSB+ leaf page lists (values of 0x50 bytes or more), as
`embedded_node_census.py` finds them (a root descriptor at any 4-aligned offset p: u16 p+4 = 0x28, the node header at p +
u32 p validating), and compared with the auditor's rule (`keybase2.py`: the node header at value + u32 value+0, that u32
0x28 or more and a multiple of 8, the header passing his consistency tests): the nodes both rules find, and each rule's
own. The leaf pages below are searched again (rows without row flag 0x40), so nested tables are reached.

Predictions on each page below (the names of the walked-page censuses):
  page header (page_header_census.py): +0x00 'MSB+'; u32 +0x04; +0x08..+0x0B; slots_eq_ref; sig_eq_volume;
    clock_le_chkp; table_eq_oid (+0x48 = the OID of the object whose page holds the embedded table, +0x40 = 0);
  node header (node_census.py): u32 page +0x50 (8 on every walked non-root page); validator (CheckIndexHeaderRecurse's
    tests); count_eq_array; leaf_iff_level0; level_child (the first page's parent is the embedded node); +0x0E = 0;
    +0x24 = 0; bit 0x2 clear (no page below a node is a root); bit 0x4 = the embedded root's bit 0x4;
  free space (free_space_census.py): +0x08 = gap + the unlisted rows' bytes, each row's size taken as stored and
    rounded up to 8 (both counted);
  key base (node_keybase_census.py): on a node with bit 0x8, (entry >> 16) + node +0x18 = the row's key (the key at
    row + 0xC on a row with flag 0x40, else at its key offset) on every entry but an inner node's last, which must be
    0xFFFF with its row's flag 0x2; without bit 0x8, the entries' upper u16;
  the embedded root descriptor (5.1): u64 p+0x18 = the pages below the node (and, apart, the leaf pages), u64 p+0x20 =
    the rows on the leaf pages; u16 p+0x04 = 0x28; u32 p+0x0C = u32 p+0x10; u16 p+0x14 = the child references' type.
Also: every embedded inner node's last entry by schema, bit 0x4 and the volume's version (the auditor's 3.2).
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


def nodes_in(val):
    """(p, node) for every embedded root descriptor at a 4-aligned offset p of val whose node header validates
    (embedded_node_census.py's rule)."""
    L = len(val)
    i = val.find(b"\x28\x00", 4)
    while i != -1:
        p = i - 4
        if p % 4 == 0 and p + 0x28 <= L:
            node = p + u32(val, p)
            if p < node and node + 0x28 <= L and u32(val, node) == 0x28:
                a, cnt, e = u32(val, node + 0x10), u32(val, node + 0x14), u32(val, node + 0x20)
                if 0x28 <= a <= e and node + e <= L and e - a >= 4 * cnt:
                    yield p, node
        i = val.find(b"\x28\x00", i + 1)


def entries(buf, t):
    a, cnt = u32(buf, t + 0x10), u32(buf, t + 0x14)
    return [u32(buf, t + a + 4 * j) for j in range(cnt)]


def key_of(buf, ro):
    fl = u16(buf, ro + 8)
    if fl & 0x40:
        return u64(buf, ro + 0xC)
    if fl & 2:
        return M64
    return u64(buf, ro + u16(buf, ro + 4))


def his_node(val):
    """The node header the auditor's rule finds in a value (keybase2.py `embedded` + `node_at`), or None."""
    L = len(val)
    if L < 0x50:
        return None
    d0 = u32(val, 0)
    if d0 < 0x28 or d0 & 7 or d0 + 0x28 > L:
        return None
    t = d0
    start, end = u32(val, t), u32(val, t + 4)
    level, flags, w0e = val[t + 0xC], val[t + 0xD], u16(val, t + 0xE)
    ist, cnt, iend = u32(val, t + 0x10), u32(val, t + 0x14), u32(val, t + 0x20)
    if start != 0x28 or w0e != 0 or not (start <= end <= ist <= iend) or t + iend > L or ist + 4 * cnt > iend or level > 0xF7:
        return None
    if bool(flags & 1) != (level > 0):
        return None
    return t


def census(v):
    C = collections.defaultdict(collections.Counter)
    BAD = collections.defaultdict(list)
    NBAD = collections.Counter()
    EX = collections.defaultdict(list)

    def test(name, ok, what):
        C[name][ok] += 1
        if not ok:
            NBAD[name] += 1
            if len(BAD[name]) < 20:
                BAD[name].append(what)

    ver = "%d.%d" % (v.vbr[0x28], v.vbr[0x29])
    chkp_clock = u64(v.chkp, 0x60)
    below_seen = {}

    def keybase(buf, t, kind, where):
        """node_keybase_census.py's tests on one node of buf at t; kind names the population."""
        level, fb, x18 = buf[t + 0xC], buf[t + 0xD], u64(buf, t + 0x18)
        ents = entries(buf, t)
        body = ents[:-1] if level else ents
        if level and ents:
            last = ents[-1]
            lr = t + (last & 0xFFFF)
            C[kind + ": inner node, last entry"]["0xFFFF" if last >> 16 == 0xFFFF else "0" if last >> 16 == 0 else "other"] += 1
            if lr + 0x10 <= len(buf):
                C[kind + ": inner node, last row flag 0x2"][bool(u16(buf, lr + 8) & 2)] += 1
        C[kind + ": rows with row flag 0x40"]["rows"] += sum(
            1 for e in ents if t + (e & 0xFFFF) + 0x10 <= len(buf) and u16(buf, t + (e & 0xFFFF) + 8) & 0x40)
        if fb & 8:
            ok = True
            keys = []
            for e in body:
                ro = t + (e & 0xFFFF)
                if ro + 0x14 > len(buf):
                    ok = False
                    continue
                k = key_of(buf, ro)
                keys.append(k)
                good = ((e >> 16) + x18) & M64 == k
                C[kind + ": bit 0x8, (entry >> 16) + (+0x18) == key"][good] += 1
                ok &= good
            if level and ents and ents[-1] >> 16 != 0xFFFF:
                ok = False
            test(kind + ": bit 0x8 node, every test holds", ok, "%s: +0x18 0x%x entries %s" % (
                where, x18, [hex(e >> 16) for e in ents[:8]]))
            if keys:
                mk = min(keys)
                C[kind + ": bit 0x8, +0x18"]["= 0" if x18 == 0 else "= smallest key - 1" if x18 == mk - 1 else
                                            "lower" if x18 < mk - 1 else "OTHER"] += 1
                C[kind + ": bit 0x8, largest upper u16"]["< 0xFFFE" if max(e >> 16 for e in body) < 0xFFFE else ">= 0xFFFE"] += 1
            C[kind + ": bit 0x8 without bit 0x4"][not fb & 4] += 1
        else:
            oth = [e for e in body if e >> 16 != 0xFFFF]
            C[kind + ": no bit 0x8, entries"]["0xFFFF" if not oth else "bit 0x4 %d: other" % bool(fb & 4)] += len(body) if not oth else len(oth)
            if oth and len(EX[kind + ": no bit 0x8, other upper u16"]) < 10:
                EX[kind + ": no bit 0x8, other upper u16"].append("%s flags 0x%x: %s" % (where, fb, [hex(e >> 16) for e in body[:8]]))

    def embedded_in(pg, how, depth, via="listed"):
        """Every embedded node in the listed rows of a leaf page; for an inner one, the pages below. via: the live class
        of the node above (R3, round 2b): a page below a node that is not listed passes "under a node not listed"."""
        d = pg.data
        thoff, ntype, offs = v.node(d)
        if ntype:
            return
        oid = int(how.split()[1], 16) if how.startswith("object") else None
        for ro in offs:
            if ro + 0x10 > len(d) or u16(d, ro + 8) & 0x40:
                continue
            rr = v.row(d, ro)
            if rr is None or len(rr[1]) < 0x50:
                continue
            val = rr[1]
            found = list(nodes_in(val))
            cls = embedded_live.classify(val, found)
            if via != "listed":
                cls = {t: "under a node not listed" for t in cls}
            found.sort(key=lambda pt: cls[pt[1]] != "listed")      # live nodes first: a page below is credited to them
            ht = his_node(val)
            ours = {t for _p, t in found}
            for t in ours:
                C["embedded nodes, by rule (depth %d)" % depth]["both rules" if t == ht else "ours only"] += 1
            if ht is not None and ht not in ours:
                C["embedded nodes, by rule (depth %d)" % depth]["the auditor's only"] += 1
                if len(EX["the auditor's rule only"]) < 10:
                    EX["the auditor's rule only"].append("%s plcn %s row +0x%x node at value +0x%x level %d flags 0x%x" % (
                        how, pg.plcns, ro, ht, val[ht + 0xC], val[ht + 0xD]))
            for p, t in found:
                lc = cls[t]
                level, fb, sch = val[t + 0xC], val[t + 0xD], u32(val, p + 0x0C)
                kind = "embedded node %s" % ("on a walked page" if depth == 0 else "on a page below an embedded node")
                C[kind]["nodes"] += 1
                C["embedded nodes, by live class (depth %d)" % depth][lc] += 1
                where = "%s plcn %s row +0x%x node at value +0x%x schema 0x%x" % (how, pg.plcns, ro, t, sch)
                keybase(val, t, kind, where)
                keybase(val, t, "[%s] %s" % (lc, kind), where)
                if not level:
                    continue
                C["embedded inner nodes"]["found by both rules" if t == ht else "ours only"] += 1
                C["embedded inner nodes, by live class"][lc] += 1
                ents = entries(val, t)
                last = ents[-1] >> 16 if ents else None
                C["embedded inner node: last entry, by version | schema | bit 0x4 | depth"][
                    "%s | 0x%x | bit 0x4 %d | %s | %s" % (ver, sch, bool(fb & 4), "walked page" if depth == 0 else "page below",
                                                          "0xFFFF" if last == 0xFFFF else "0" if last == 0 else "other")] += 1
                C["embedded inner node: last entry, by live class | version | schema | bit 0x4 | depth"][
                    "%s | %s | 0x%x | bit 0x4 %d | %s | %s" % (lc, ver, sch, bool(fb & 4), "walked page" if depth == 0 else "page below",
                                                               "0xFFFF" if last == 0xFFFF else "0" if last == 0 else "other")] += 1
                # the pages below: each row's value is a page reference
                below, leaves, rows_on_leaves, kinds, complete = 0, 0, 0, set(), True
                level_of = {}
                for j, e in enumerate(ents):
                    r = t + (e & 0xFFFF)
                    cr = v.row(val, r)
                    if cr is None:
                        complete = False
                        C["child row does not fit the value"]["rows"] += 1
                        continue
                    ref = cr[1]
                    held = len(v.unverified)
                    for cp in v.tree(ref, False, "below", "%s/e%d" % (where, j), below_seen):
                        below += 1
                        cd = cp.data
                        key = tuple(cp.plcns)
                        pw = "%s/e%d plcn %s" % (where, j, list(key))
                        C["pages below an embedded inner node"]["pages"] += 1
                        C["pages below an embedded inner node, by the node's live class"][lc] += 1
                        if len(ref) >= 0x24:
                            kinds.add(ref[0x22])
                        # page header
                        C["page +0x00"][cd[:4].hex()] += 1
                        C["page u32 +0x04"][u32(cd, 4)] += 1
                        C["page +0x08..+0x0B"][cd[8:12].hex()] += 1
                        test("slots_eq_ref", [u64(cd, 0x20 + 8 * i) for i in range(4)] == cp.slots, pw)
                        test("sig_eq_volume", u32(cd, 0x0C) == v.volsig, "%s: 0x%x" % (pw, u32(cd, 0x0C)))
                        test("clock_le_chkp", u64(cd, 0x10) <= chkp_clock, "%s: 0x%x" % (pw, u64(cd, 0x10)))
                        if oid is not None:
                            test("table_eq_oid", u64(cd, 0x48) == oid and u64(cd, 0x40) == 0, "%s: +0x40 0x%x +0x48 0x%x" % (
                                pw, u64(cd, 0x40), u64(cd, 0x48)))
                            C["table_eq_oid, by the node's live class"]["%s | %s" % (lc, u64(cd, 0x48) == oid and u64(cd, 0x40) == 0)] += 1
                        else:
                            C["table id on a root's page (not an object)"]["0x%x" % u64(cd, 0x48)] += 1
                        if cd[:4] != b"MSB+":
                            continue
                        # node header
                        C["page u32 +0x50"]["0x%x" % u32(cd, 0x50)] += 1
                        n = 0x50 + u32(cd, 0x50)
                        room = len(cd) - n
                        h = {"size": u32(cd, n), "cursor": u32(cd, n + 4), "free": u32(cd, n + 8), "level": cd[n + 0xC],
                             "flags": cd[n + 0xD], "x0e": u16(cd, n + 0xE), "a": u32(cd, n + 0x10),
                             "count": u32(cd, n + 0x14), "e": u32(cd, n + 0x20), "x24": u32(cd, n + 0x24)}
                        C["node +0x0D"]["0x%x" % h["flags"]] += 1
                        C["node +0x0C"][h["level"]] += 1
                        ok = (h["size"] >= 0x28 and h["size"] % 8 == 0 and h["cursor"] >= h["size"] and h["a"] >= h["cursor"]
                              and h["e"] >= h["a"] and h["e"] - h["a"] >= 4 * h["count"] and h["e"] <= room
                              and ((h["flags"] & 1 == 0 and h["level"] == 0) or (h["flags"] & 1 and 1 <= h["level"] <= 0xF7)))
                        test("validator", ok, "%s: %s" % (pw, h))
                        test("count_eq_array", h["count"] * 4 == h["e"] - h["a"], pw)
                        test("leaf_iff_level0", (h["flags"] & 1 == 0) == (h["level"] == 0), pw)
                        test("x0e_zero", h["x0e"] == 0, pw)
                        test("x24_zero", h["x24"] == 0, pw)
                        test("bit_0x2_clear", not h["flags"] & 2, "%s: 0x%x" % (pw, h["flags"]))
                        test("bit_0x4_as_root", bool(h["flags"] & 4) == bool(fb & 4), "%s: 0x%x, root 0x%x" % (pw, h["flags"], fb))
                        parent_level = level if cp.parent is None else level_of.get(cp.parent)
                        if parent_level is not None:
                            test("level_child", h["level"] == parent_level - 1, "%s: %d, parent %d" % (pw, h["level"], parent_level))
                        level_of[key] = h["level"]
                        # free space: the unlisted rows' bytes, stored and rounded up to 8
                        listed = {u16(cd, n + q) for q in range(h["a"], h["e"], 4)}
                        off, st, rd = 0x28, 0, 0
                        while off < h["cursor"]:
                            sz = u32(cd, n + off)
                            if u16(cd, n + off + 8) & 0x40:
                                sz = u16(cd, n + off + 0xA)
                            if sz < 0x10 or off + sz > h["cursor"]:
                                break
                            if off not in listed:
                                st += sz
                                rd += (sz + 7) & ~7
                            C["row sizes on pages below"]["multiple of 8" if sz % 8 == 0 else "not a multiple of 8"] += 1
                            off += (sz + 7) & ~7
                        if off < h["cursor"]:
                            C["free space: data area does not parse"]["pages"] += 1
                        else:
                            gap = h["a"] - h["cursor"]
                            a_ok, b_ok = h["free"] == gap + st, h["free"] == gap + rd
                            C["free space = gap + unlisted rows"]["both (stored = rounded)" if a_ok and b_ok else
                                                                 "sizes rounded up to 8 only" if b_ok else
                                                                 "stored sizes only" if a_ok else "neither"] += 1
                            if h["free"] not in (gap + st, gap + rd) and len(BAD["free space"]) < 20:
                                BAD["free space"].append("%s: free %d gap %d unlisted %d / %d" % (pw, h["free"], gap, st, rd))
                        keybase(cd, n, "page below", pw)
                        if h["level"] == 0:
                            leaves += 1
                            rows_on_leaves += h["count"]
                            if depth < 4:
                                embedded_in(cp, how, depth + 1, "listed" if lc == "listed" else "not listed")
                    zero = (len(ref) >= 0x28 and u32(ref, 0x24) and
                            not any(ref[0x28:0x28 + u32(ref, 0x24)]))
                    if zero and len(v.unverified) > held:
                        # a reference whose digest is all zeros (the master D.1 measured none on pages' inner rows):
                        # its page read by its slots alone, counted as its own population, its header tested
                        got = v.read_ref(ref, False, where, verify=False)
                        C["child references with an all-zero digest, by version | schema | type | length"][
                            "%s | 0x%x | %d | %d" % (ver, sch, ref[0x22], u32(ref, 0x24))] += 1
                        C["child references with an all-zero digest, by the node's live class"][lc] += 1
                        if got is not None:
                            zd = got[0]
                            ok = (zd[:4] == b"MSB+" and [u64(zd, 0x20 + 8 * i) for i in range(4)] == got[1]
                                  and u32(zd, 0x0C) == v.volsig and (oid is None or u64(zd, 0x48) == oid))
                            test("zero-digest reference: the page is an MSB+ page of the object (slots, signature, +0x48)",
                                 ok, "%s/e%d plcn %s" % (where, j, got[2]))
                            C["zero-digest reference: the page's node level, +0x0D"][
                                "%d, 0x%x" % (zd[0x50 + u32(zd, 0x50) + 0xC], zd[0x50 + u32(zd, 0x50) + 0xD])] += 1
                            C["zero-digest reference: page clock <= the checkpoint's"][u64(zd, 0x10) <= chkp_clock] += 1
                        if len(EX["zero-digest reference"]) < 10:
                            EX["zero-digest reference"].append("%s/e%d: %s" % (where, j, ref[:0x30].hex()))
                    if len(v.unverified) > held:
                        complete = False
                        C["child references that do not verify"]["references"] += len(v.unverified) - held
                        for w, r in v.unverified[held:held + 3]:
                            if len(EX["unverified child reference"]) < 10:
                                EX["unverified child reference"].append("%s: %s" % (w, r))
                        del v.unverified[held:]
                C["embedded inner nodes with pages below"][below > 0] += 1
                C["embedded inner nodes with pages below, by live class"]["%s | %s" % (lc, below > 0)] += 1
                # the root descriptor at p (5.1)
                dx18, dx20 = u64(val, p + 0x18), u64(val, p + 0x20)
                test("desc_size", u16(val, p + 4) == 0x28, where)
                test("schema_mirror", u32(val, p + 0x0C) == u32(val, p + 0x10), where)
                if kinds:
                    test("cktype_eq_ref", {u16(val, p + 0x14)} == kinds, "%s: 0x%x, references %s" % (where, u16(val, p + 0x14), kinds))
                if complete and below:
                    test("desc +0x18 = the pages below", dx18 == below, "%s: +0x18 %d, pages below %d (leaves %d)" % (
                        where, dx18, below, leaves))
                    C["desc +0x18 = the pages below, by live class"]["%s | %s" % (lc, dx18 == below)] += 1
                    C["desc +0x20 = the rows on the leaf pages, by live class"]["%s | %s" % (lc, dx20 == rows_on_leaves)] += 1
                    C["desc +0x18 = the leaf pages below"][dx18 == leaves] += 1
                    test("desc +0x20 = the rows on the leaf pages", dx20 == rows_on_leaves, "%s: +0x20 %d, rows %d" % (
                        where, dx20, rows_on_leaves))
                if len(EX["embedded inner node"]) < 12:
                    EX["embedded inner node"].append("%s: level %d flags 0x%x entries %d, pages below %d (leaves %d, rows %d), "
                                                     "desc +0x18 %d +0x20 %d" % (where, level, fb, len(ents), below, leaves,
                                                                                 rows_on_leaves, dx18, dx20))

    pages = 0
    for pg, how in v.walk():
        pages += 1
        if pg.data[:4] == b"MSB+":
            embedded_in(pg, how, 0)
    C["pages below: also reached by the walk"][True] = len(set(below_seen) & set(getattr(v, "seen", {})))
    C["pages below: revisits"]["count"] = sum(n - 1 for n in below_seen.values())
    return C, BAD, NBAD, EX, pages


C, BAD, NBAD, EX, pages = census(v)
if not pages and (v.state or "").startswith("no Container Table row read"):
    v = rawwalk.Volume(img, relaxed=True)
    out["population"] = "relaxed (the Container Table's root page read without its digest)"
    C, BAD, NBAD, EX, pages = census(v)
out.update({"walk_state": v.state, "version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]), "cs": v.cs, "walked_pages": pages,
            "counters": {k: {str(a): b for a, b in c.items()} for k, c in C.items()},
            "bad": dict(BAD), "bad_count": dict(NBAD), "examples": dict(EX)})
print(json.dumps(out, sort_keys=True))
