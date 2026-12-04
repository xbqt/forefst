#!/usr/bin/env python3
"""Reparse index rows (OIDs 0x540 / 0x541): the order of the rows in each leaf page (the node's row-offset array, in its
order) under four candidate orders, to test which the driver keeps (1.14.3 scope; written 2026-11-29). (a) `KEY_PAIR`
as read in 26100.9818 `CmsRulesKEY_PAIR::CompareKeys` (refs.decomp.c :45379 on): the key's first u16, then -- the
second u16 having bit 15 set -- the u32 words from +0x04 in sequence; (b) the 24 bytes as a byte string; (c) (tag, home
u64 +0x10, ordinal u64 +0x08); (d) (tag, ordinal, home). Also: +0x02 has bit 15 on every key; the pages where (a) holds
and another does not (cases that tell them apart). Read-only; one image; one JSON line. Raw, rawwalk.py, verified
references.
    python3 reparse_index_order_census.py IMAGE
"""
import collections, json, os, struct, sys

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


def key_pair(k):
    return (u16(k, 0),) + struct.unpack_from("<%dI" % ((len(k) - 4) // 4), k, 4)


ORD = {"a KEY_PAIR": key_pair, "b bytes": lambda k: bytes(k),
       "c tag,home,ordinal": lambda k: (u32(k, 4), u64(k, 0x10), u64(k, 8)),
       "d tag,ordinal,home": lambda k: (u32(k, 4), u64(k, 8), u64(k, 0x10))}
C = collections.defaultdict(collections.Counter)
BAD = collections.defaultdict(list)
ot = {u64(k, 8): val for _pg, (k, val, fl) in v.leaf_rows(list(v.tree(v.root_refs[0], False, 0, "root0", {}))) if len(k) >= 16}
for oid in (0x540, 0x541):
    row = ot.get(oid)
    if row is None or len(row) < 0x48:
        C["no Object Table row"]["0x%x" % oid] += 1
        continue
    for pg in v.tree(row[0x20:], False, "0x%x" % oid, "oid0x%x" % oid, {}):
        d = pg.data
        if d[:4] != b"MSB+":
            continue
        thoff, ntype, offs = v.node(d)
        if ntype:
            continue
        keys = []
        for ro in offs:
            rr = v.row(d, ro)
            if rr is not None and len(rr[0]) == 24:
                keys.append(bytes(rr[0]))
        C["leaf pages"]["0x%x" % oid] += 1
        C["rows in page"][min(len(keys), 9)] += 1
        for k in keys:
            C["+0x02 bit 15"][bool(u16(k, 2) & 0x8000)] += 1
        if len(keys) < 2:
            continue
        ok = {}
        for name, f in ORD.items():
            ks = [f(k) for k in keys]
            ok[name] = all(a < b for a, b in zip(ks, ks[1:]))
            C["page sorted: " + name][ok[name]] += 1
            if not ok[name] and len(BAD[name]) < 5:
                BAD[name].append("0x%x page with %d rows" % (oid, len(keys)))
        for name in ORD:
            if name != "a KEY_PAIR":
                C["pages telling a from " + name[:1]][ok["a KEY_PAIR"] and not ok[name]] += 1
out.update({"version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]),
            "counters": {k: {str(a): b for a, b in c.most_common(20)} for k, c in C.items()}, "bad": dict(BAD)})
print(json.dumps(out, sort_keys=True))
