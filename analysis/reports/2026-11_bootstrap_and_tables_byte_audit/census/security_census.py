#!/usr/bin/env python3
"""Security Descriptor table rows (1.14.3 scope; master C.12, E181): the table of OID 0x530, reached through its Object
Table row (root 0) as rawwalk.py reaches it (raw; verified references). Read-only; one image; one JSON line. Per row: the
row header's offsets, the key (16 bytes) and the predictions -- `key_len_eq_value` (key +0x00 = the value's length, E181),
`ids_unique` (key +0x08 / +0x0C), the value's 12-byte wrapper (`docs/structures/security_descriptors.md`: +0x00 = key
+0x0C, +0x04 = key +0x08, +0x08 = the value's length), and at value +0x0C a self-relative SECURITY_DESCRIPTOR (offsets
relative to it; the first run took it at +0x00, `security_census.py.devset1`): revision 1, control bit 0x8000
(self-relative), the owner / group / SACL / DACL offsets inside the value, each SID well formed (revision 1, at most 15
sub-authorities, inside the value), each ACL's revision (2 or 4) and size inside the value, its ACE count and sizes
summing inside the ACL; the bytes after the last structure (zero or not).
    python3 security_census.py IMAGE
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
BAD = collections.defaultdict(list)


def test(t, ok, what):
    C[t][ok] += 1
    if not ok and len(BAD[t]) < 20:
        BAD[t].append(what)


def sid_ok(b, o):
    if o + 8 > len(b) or b[o] != 1 or b[o + 1] > 15:
        return None
    end = o + 8 + 4 * b[o + 1]
    return end if end <= len(b) else None


def acl_ok(b, o):
    if o + 8 > len(b):
        return None, "header"
    rev, size, cnt = b[o], u16(b, o + 2), u16(b, o + 4)
    if rev not in (2, 4) or o + size > len(b):
        return None, "revision %d / size %d" % (rev, size)
    p = o + 8
    for i in range(cnt):
        if p + 4 > o + size:
            return None, "ace %d header" % i
        asz = u16(b, p + 2)
        if asz < 8 or p + asz > o + size:
            return None, "ace %d size %d" % (i, asz)
        p += asz
    return o + size, "ok"


ot = {u64(k, 8): val for _pg, (k, val, fl) in v.leaf_rows(list(v.tree(v.root_refs[0], False, 0, "root0", {}))) if len(k) >= 16}
row = ot.get(0x530)
ids = []
if row is None or len(row) < 0x48:
    out["state"] = "no Object Table row for 0x530"
else:
    for pg in v.tree(row[0x20:], False, "0x530", "oid0x530", {}):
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
            C["key/value offsets"]["ko 0x%x kl %d vo 0x%x" % (u16(d, ro + 4), u16(d, ro + 6), u16(d, ro + 0xA))] += 1
            if len(k) < 16:
                C["key length"][len(k)] += 1
                continue
            sid = (u32(k, 8), u32(k, 0xC))
            ids.append(sid)
            where = "id %08x %08x" % sid
            test("key_len_eq_value", u64(k, 0) == len(val), "%s: key +0x00 %d, value %d" % (where, u64(k, 0), len(val)))
            test("wrap_00_eq_key0c", u32(val, 0) == u32(k, 0xC), where)
            # R5 (the auditor's round 2b): the wrapper's +0x00 is the hash rotate-left-3-and-add over the u32 words of the
            # descriptor (value +0x0C to the end), the rule read twice in the driver (SD1)
            _h = 0
            for _i in range(0xC, len(val) - 3, 4):
                _h = (((_h << 3) | (_h >> 29)) + u32(val, _i)) & 0xFFFFFFFF
            test("wrap_00_eq_hash_rotl3_add", u32(val, 0) == _h, where)
            test("wrap_04_eq_key08", u32(val, 4) == u32(k, 8), where)
            test("wrap_08_eq_len", u32(val, 8) == len(val), "%s: %d / %d" % (where, u32(val, 8), len(val)))
            val = val[0xC:]
            if len(val) < 20:
                test("sd_header", False, where)
                continue
            rev, ctl = val[0], u16(val, 2)
            test("sd_revision_1", rev == 1, "%s: %d" % (where, rev))
            test("sd_self_relative", bool(ctl & 0x8000), "%s: control 0x%x" % (where, ctl))
            C["control"]["0x%x" % ctl] += 1
            ow, gr, sa, da = u32(val, 4), u32(val, 8), u32(val, 12), u32(val, 16)
            ends = [20]
            for name, off in (("owner", ow), ("group", gr)):
                if off:
                    e = sid_ok(val, off)
                    test("sid_" + name, e is not None, "%s: offset 0x%x" % (where, off))
                    if e:
                        ends.append(e)
                else:
                    C[name + " absent"][True] += 1
            for name, off, bit in (("sacl", sa, 0x10), ("dacl", da, 0x4)):
                if off:
                    e, why = acl_ok(val, off)
                    test("acl_" + name, e is not None, "%s: %s" % (where, why))
                    if e:
                        ends.append(e)
                C[name + " present (control bit)"]["%s/%s" % (bool(off), bool(ctl & bit))] += 1
            tail = val[max(ends):]
            C["bytes after the last structure"]["0" if not tail else ("zero %d" % len(tail) if not any(tail) else "non-zero")] += 1
    test("ids_unique", len(set(ids)) == len(ids), "%d ids, %d distinct" % (len(ids), len(set(ids))))
    C["rows"][len(ids)] += 1
    C["id +0x08 (high)"].update("0x%x" % a for a, _b in ids)
out.update({"version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]),
            "counters": {k: {str(a): b for a, b in c.most_common(20)} for k, c in C.items()}, "bad": dict(BAD)})
print(json.dumps(out, sort_keys=True))
