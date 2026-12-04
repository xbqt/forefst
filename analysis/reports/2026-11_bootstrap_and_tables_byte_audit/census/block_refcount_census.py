#!/usr/bin/env python3
"""Block Refcount row byte census (1.14.3 scope; master B.6, E150), over the leaf rows of the checkpoint's root 6 as
`rawwalk.py` reaches them (raw; verified references; the relaxed pass where no Container Table copy verifies).
Read-only; one image; one JSON line. Per row: the row header, the key (16 bytes), the value (0x820 long / 32 compact)
and the predictions -- `key_eq_value16` (and the row header's offsets), `count_0x400` (key +0x08), `b10_is_1`,
`form_rule` (+0x14 = 1 on the long form, 0 on the compact one), `total_eq_sum` (+0x18 = the sum of entry & 0x1FFF), the
entries' bit 13 (clear), bits 14 / 15 counts, +0x11..+0x13 and +0x81C distributions.
    python3 block_refcount_census.py IMAGE
"""
import collections, json, os, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402
from object_table_census_lib import container_map  # noqa: E402

u16, u32, u64 = rawwalk.u16, rawwalk.u32, rawwalk.u64
img = sys.argv[1]
out = {"image": img, "population": "verified"}
v = rawwalk.Volume(img)
if v.state:
    out["state"] = v.state
    print(json.dumps(out, sort_keys=True))
    sys.exit(0)
if not container_map(v):
    v = rawwalk.Volume(img, relaxed=True)
    out["population"] = "relaxed"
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


n = 0
for pg in v.tree(v.root_refs[6], False, 6, "root6", {}):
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
        n += 1
        ko, kl, vo, vl = u16(d, ro + 4), u16(d, ro + 6), u16(d, ro + 0xA), u16(d, ro + 0xC)
        C["key/value offsets"]["ko 0x%x kl %d vo 0x%x vl 0x%x" % (ko, kl, vo, vl)] += 1
        where = "row 0x%x" % (u64(k, 0) if len(k) >= 8 else 0)
        test("key_eq_value16", k[:16] == val[:16], where)
        if len(k) >= 16:
            test("count_0x400", u64(k, 8) == 0x400, "%s: 0x%x" % (where, u64(k, 8)))
        if len(val) < 0x1C:
            continue
        test("b10_is_1", val[0x10] == 1, "%s: 0x%x" % (where, val[0x10]))
        C["+0x11..+0x13"][val[0x11:0x14].hex()] += 1
        form = u32(val, 0x14)
        C["+0x14"][form] += 1
        C["value length by +0x14"]["%d: %d" % (form, len(val))] += 1
        if len(val) >= 0x820:
            arr = struct.unpack_from("<1024H", val, 0x1C)
            test("form_rule", form == 1, "%s: +0x14 %d on a %d-byte value" % (where, form, len(val)))
            test("total_eq_sum", u32(val, 0x18) == sum(e & 0x1FFF for e in arr), "%s: +0x18 %d" % (where, u32(val, 0x18)))
            C["entries bit 13"][sum(1 for e in arr if e & 0x2000)] += 1
            C["entries with bit 14"]["%d" % sum(1 for e in arr if e & 0x4000)] += 0
            C["bit 14 entries"]["sum"] += sum(1 for e in arr if e & 0x4000)
            C["bit 15 entries"]["sum"] += sum(1 for e in arr if e & 0x8000)
            C["non-zero entries"]["sum"] += sum(1 for e in arr if e)
            C["+0x81C"]["0x%x" % u32(val, 0x81C)] += 1
        else:
            test("form_rule", form == 0, "%s: +0x14 %d on a %d-byte value" % (where, form, len(val)))
            C["compact value +0x18.."][val[0x18:].hex()] += 1
C["rows"][n] += 1
out.update({"version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]),
            "counters": {k: {str(a): b for a, b in c.most_common(30)} for k, c in C.items()}, "bad": dict(BAD)})
print(json.dumps(out, sort_keys=True))
