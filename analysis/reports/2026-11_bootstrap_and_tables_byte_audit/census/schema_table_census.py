#!/usr/bin/env python3
"""Schema Table row byte census (1.14.3 scope; master B.4), over the leaf rows of the checkpoint's roots 3 and 9 as
`rawwalk.py` reaches them (raw; verified references; the relaxed pass where no Container Table copy verifies).
Read-only; one image; one JSON line.

Per row (key 4 bytes, value 80 = u32[20]): the row header's offsets, the key, and for each u32 slot its values per
schema id; predictions (master B.4) -- `def_size` u32[0] = 0x50; `key_desc` u32[1] = 0x18; `val_desc` u32[6] = 0x38;
`self_id` u32[9] = the key; `rules_lt_0x15` u32[7] < 0x15 (RegisterSchema's bound); `copies_equal` roots 3 / 9;
and the node header link (the node header audit: `InitializeIndexHeader` sets node +0x0D bit 0x4 when the table schema's
+0x2C has bit 0x2): `x2c_bit2_schemas`, the schema ids whose u32[11] (+0x2C) carries 0x2.
The rows' values are also emitted whole (hex, by schema id) so that "byte-identical across versions" is tested across
volumes by the summary.

    python3 schema_table_census.py IMAGE
"""
import collections, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402
from object_table_census_lib import container_map  # noqa: E402

u16, u32 = rawwalk.u16, rawwalk.u32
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


copies = {}
for ri in (3, 9):
    pages = list(v.tree(v.root_refs[ri], False, ri, "root%d" % ri, {}))
    rows = {}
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
            C["root %d key/value offsets" % ri]["ko 0x%x kl %d vo 0x%x vl %d" % (
                u16(d, ro + 4), u16(d, ro + 6), u16(d, ro + 0xA), u16(d, ro + 0xC))] += 1
            rows[bytes(k)] = bytes(val)
    copies[ri] = rows
rows = copies[3] or copies[9]
C["copies_equal"][copies[3] == copies[9]] += 1
x2c = []
vals = {}
for k, val in rows.items():
    sid = u32(k, 0) if len(k) >= 4 else None
    C["key length"][len(k)] += 1
    C["value length"][len(val)] += 1
    if len(val) < 0x50 or sid is None:
        continue
    w = [u32(val, 4 * i) for i in range(20)]
    vals["0x%x" % sid] = val.hex()
    where = "schema 0x%x" % sid
    test("def_size", w[0] == 0x50, "%s: 0x%x" % (where, w[0]))
    test("key_desc", w[1] == 0x18, "%s: 0x%x" % (where, w[1]))
    test("val_desc", w[6] == 0x38, "%s: 0x%x" % (where, w[6]))
    test("self_id", w[9] == sid, "%s: 0x%x" % (where, w[9]))
    test("rules_lt_0x15", w[7] < 0x15, "%s: 0x%x" % (where, w[7]))
    for i in range(20):
        C["u32[%d]" % i]["0x%x" % w[i]] += 1
    if w[11] & 2:
        x2c.append("0x%x" % sid)
out.update({"version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]), "rows3": len(copies[3]), "rows9": len(copies[9]),
            "x2c_bit2_schemas": sorted(x2c), "values": vals,
            "counters": {k: {str(a): b for a, b in c.most_common(40)} for k, c in C.items()}, "bad": dict(BAD)})
print(json.dumps(out, sort_keys=True))
