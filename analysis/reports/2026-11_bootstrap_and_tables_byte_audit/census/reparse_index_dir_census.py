#!/usr/bin/env python3
"""Reparse index rows (OIDs 0x540 / 0x541) whose key +0x08 (the file-reference low word) is 0 (1.14.3 scope; written
2026-11-29 after the blind input showed such rows on winsider): is the object at +0x10 the reparse point itself -- a
directory whose own row (the key type 0x10 row of its table) carries the row's tag as a u32 -- rather than the
directory the reparse file was created in? For every row of 0x540: +0x08 zero or not, by tag; for a zero row,
`own_row_has_tag` (the tag's 4 bytes in the value of a type-0x10 row of the table of +0x10's OID); for a non-zero row
the same test (expected: no -- the reparse point is a file named in that directory). Raw, rawwalk.py, verified
references. Read-only; one image; one JSON line.
    python3 reparse_index_dir_census.py IMAGE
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
C = collections.defaultdict(collections.Counter)
EX = []
ot = {u64(k, 8): val for _pg, (k, val, fl) in v.leaf_rows(list(v.tree(v.root_refs[0], False, 0, "root0", {}))) if len(k) >= 16}
own_cache = {}


def own_rows(oid):
    if oid not in own_cache:
        vals = []
        row = ot.get(oid)
        if row is not None and len(row) >= 0x48:
            for pg in v.tree(row[0x20:], False, "0x%x" % oid, "oid0x%x" % oid, {}):
                d = pg.data
                if d[:4] != b"MSB+":
                    continue
                thoff, ntype, offs = v.node(d)
                if ntype:
                    continue
                for ro in offs:
                    rr = v.row(d, ro)
                    if rr is not None and len(rr[0]) >= 2 and u16(rr[0], 0) == 0x10:
                        vals.append(bytes(rr[1]))
        own_cache[oid] = vals
    return own_cache[oid]


row = ot.get(0x540)
if row is None:
    C["no Object Table row"]["0x540"] += 1
else:
    for pg in v.tree(row[0x20:], False, "0x540", "oid0x540", {}):
        d = pg.data
        if d[:4] != b"MSB+":
            continue
        thoff, ntype, offs = v.node(d)
        if ntype:
            continue
        for ro in offs:
            rr = v.row(d, ro)
            if rr is None or len(rr[0]) != 24:
                continue
            k = rr[0]
            tag, w0, w1 = u32(k, 4), u64(k, 8), u64(k, 0x10)
            z = "+0x08 zero" if w0 == 0 else "+0x08 non-zero"
            C[z + ", tag"]["0x%x" % tag] += 1
            has = any(struct.pack("<I", tag) in val for val in own_rows(w1))
            C[z + ": own row of +0x10 holds the tag"][has] += 1
            if w0 == 0 and len(EX) < 5:
                EX.append("tag 0x%x oid 0x%x own-row tag %s" % (tag, w1, has))
out.update({"version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]), "examples": EX,
            "counters": {k: {str(a): b for a, b in c.most_common(20)} for k, c in C.items()}})
print(json.dumps(out, sort_keys=True))
