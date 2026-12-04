#!/usr/bin/env python3
"""Reparse index rows (1.14.3 scope; master C.8 "Reparse Index Table (OID 0x540 / 0x541)"): the tables of OIDs 0x540 and
0x541, reached through their Object Table rows (root 0) as rawwalk.py reaches them (raw; verified references). Read-only;
one image; one JSON line. Per row: the row header's offsets and lengths, the key (24 bytes) -- `marker` (+0x00 =
0x80000001), the tag (+0x04, its distribution; Microsoft tags have bit 31 set), `home_in_ot` (+0x10, the home directory,
an Object Table OID) --, the value's length and bytes; `copies_equal` (0x540's rows = 0x541's).
    python3 reparse_index_census.py IMAGE
"""
import collections, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402
from object_table_census_lib import container_map  # noqa: E402

u16, u32, u64 = rawwalk.u16, rawwalk.u32, rawwalk.u64
img = sys.argv[1]
out = {"image": img}
v = rawwalk.Volume(img)
if v.state or not container_map(v):
    out["state"] = v.state or "no Container Table row read"
    print(json.dumps(out, sort_keys=True))
    sys.exit(0)
C = collections.defaultdict(collections.Counter)
BAD = collections.defaultdict(list)


def test(t, ok, what):
    C[t][ok] += 1
    if not ok and len(BAD[t]) < 20:
        BAD[t].append(what)


ot = {u64(k, 8): val for _pg, (k, val, fl) in v.leaf_rows(list(v.tree(v.root_refs[0], False, 0, "root0", {}))) if len(k) >= 16}
tables = {}
for oid in (0x540, 0x541):
    row = ot.get(oid)
    if row is None or len(row) < 0x48:
        C["no Object Table row"]["0x%x" % oid] += 1
        continue
    rows = {}
    for pg in v.tree(row[0x20:], False, "0x%x" % oid, "oid0x%x" % oid, {}):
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
            C["0x%x key/value offsets" % oid]["ko 0x%x kl %d vo 0x%x vl %d" % (u16(d, ro + 4), u16(d, ro + 6), u16(d, ro + 0xA), u16(d, ro + 0xC))] += 1
            rows[bytes(k)] = bytes(val)
            if len(k) >= 24:
                where = "0x%x tag 0x%x" % (oid, u32(k, 4))
                test("marker", u32(k, 0) == 0x80000001, "%s: 0x%x" % (where, u32(k, 0)))
                C["tag"]["0x%x" % u32(k, 4)] += 1
                test("tag_bit31", bool(u32(k, 4) & 0x80000000), where)
                test("home_in_ot", u64(k, 0x10) in ot, "%s: home 0x%x" % (where, u64(k, 0x10)))
                C["word0 (ordinal) < 0x10000"][u64(k, 8) < 0x10000] += 1
            C["value"][val.hex() if len(val) <= 16 else "%d bytes" % len(val)] += 1
    tables[oid] = rows
    C["rows"]["0x%x: %d" % (oid, len(rows))] += 1
if 0x540 in tables and 0x541 in tables:
    C["copies_equal (0x540 = 0x541)"][tables[0x540] == tables[0x541]] += 1
out.update({"version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]),
            "counters": {k: {str(a): b for a, b in c.most_common(20)} for k, c in C.items()}, "bad": dict(BAD)})
print(json.dumps(out, sort_keys=True))
