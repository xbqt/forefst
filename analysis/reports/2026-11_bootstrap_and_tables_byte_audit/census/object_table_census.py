#!/usr/bin/env python3
"""Object Table row byte census (1.14.3 scope, the first global table; master B.3), over the leaf rows of the
checkpoint's roots 0 and 5 as `rawwalk.py` reaches them (raw; verified references; a volume whose Container Table no
copy verifies is read in the relaxed pass and marked). Read-only; one image; one JSON line.

Per row (key 16 bytes; value compact 80 / 88 / 104 / 112 or legacy 240 / 248): every field's distribution, and the
predictions --
  - `key_high_zero` (E172); `len_rule`: compact = digest length + 0x48 + the payload rounded up to 8, legacy = 0xF0 +
    the payload rounded up to 8 (ConstructObjectRecord: 26100.9818 :37, 17134 :31);
  - `b00_is_2` (byte +0x00 = 2), `b01_03_zero`, `x04_zero`, `x08_is_0x18`, `x0c_is_0x30`;
  - `payload_in_value`: +0x10 + +0x14 <= the value's length; `x10_rule`: +0x10 = digest length + 0x48 (compact) or 200;
  - the reference at +0x20 (its descriptor at +0x40: u16 flags, u8 type, u8 digest offset, u32 digest length):
    `desc_off_8` (byte +0x43 = 8), `desc_len_vol` (u32 +0x44 = the volume's digest length), `ref_verifies` (the object's
    root page read through it verifies), `root_tableid_eq_oid` (that page's header +0x48 = the row's OID);
  - `after_digest_zero`: the bytes between the digest's end and the payload (compact: +0x48 + len .. +0x10) are zero;
  - `copies_equal`: root 0's rows == root 5's rows (by key and value).
Root data (root 0's and root 5's root page +0x78, 512 bytes; E173): +0x00 / +0x08 / +0x10 as u64, and the non-zero bytes
after +0x18; `counter_ge_max_oid` where +0x00 != 0.

    python3 object_table_census.py IMAGE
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


def container_map(v):
    """Load the Container Table map the virtual roots need (as rawwalk.walk does); False when no copy gives one."""
    for ri in (7, 8):
        ct = list(v.tree(v.root_refs[ri], True, ri, "root%d" % ri, {}))
        v.cmap = {}
        for pg, (k, val, fl) in v.leaf_rows(ct):
            if len(k) >= 8 and len(val) >= 0x20:
                v.cmap[u64(k, 0)] = u64(val, len(val) - 16)
                v.cpc = v.cpc or u32(val, 0x18)
        if v.cpc:
            return True
    if v.relaxed:
        ct = list(v.tree(v.root_refs[7], True, 7, "root7-relaxed", {}, trust_root=True))
        for pg, (k, val, fl) in v.leaf_rows(ct):
            if len(k) >= 8 and len(val) >= 0x20:
                v.cmap[u64(k, 0)] = u64(val, len(val) - 16)
                v.cpc = v.cpc or u32(val, 0x18)
        return bool(v.cpc)
    return False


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


dlen_vol = 32 if v.root_refs[0][0x22] == 4 else 8 if v.root_refs[0][0x22] == 2 else None
copies = {}
rootdata = {}
for ri in (0, 5):
    pages = list(v.tree(v.root_refs[ri], False, ri, "root%d" % ri, {}))
    copies[ri] = {bytes(k): bytes(val) for _pg, (k, val, fl) in v.leaf_rows(pages)}
    roots = [pg for pg in pages if pg.parent is None]
    if roots:
        rootdata[ri] = roots[0].data[0x78:0x78 + 0x200]
rows = copies[0] or copies[5]
C["rows per copy"]["root 0 %d / root 5 %d" % (len(copies[0]), len(copies[5]))] += 1
C["copies_equal"][copies[0] == copies[5]] += 1
oids = []
for k, val in rows.items():
    n = len(val)
    oid = u64(k, 8) if len(k) >= 16 else None
    where = "oid 0x%x" % (oid or 0)
    C["key length"][len(k)] += 1
    if len(k) >= 16:
        test("key_high_zero", u64(k, 0) == 0, "%s: high 0x%x" % (where, u64(k, 0)))
        oids.append(oid)
    C["value length"][n] += 1
    if n < 0x48:
        test("value_long_enough", False, "%s: %d bytes" % (where, n))
        continue
    x10, x14 = u32(val, 0x10), u32(val, 0x14)
    legacy = x10 == 200
    C["form"]["legacy" if legacy else "compact"] += 1
    want = (0xF0 if legacy else (dlen_vol or 0) + 0x48) + ((x14 + 7) & ~7)
    test("len_rule", n == want, "%s: length %d, want %d (+0x10 %d, +0x14 %d)" % (where, n, want, x10, x14))
    C["+0x00 byte"][val[0]] += 1
    test("b00_is_2", val[0] == 2, "%s: 0x%x" % (where, val[0]))
    test("b01_03_zero", val[1:4] == b"\0\0\0", "%s: %s" % (where, val[1:4].hex()))
    C["+0x04"]["0x%x" % u32(val, 4)] += 1
    C["+0x08"]["0x%x" % u32(val, 8)] += 1
    C["+0x0C"]["0x%x" % u32(val, 0xC)] += 1
    C["+0x10"][x10] += 1
    C["+0x14"][x14] += 1
    test("x08_is_0x18", u32(val, 8) == 0x18, where)
    test("x0c_is_0x30", u32(val, 0xC) == 0x30, where)
    test("payload_in_value", x10 + x14 <= n, "%s: +0x10 %d + %d > %d" % (where, x10, x14, n))
    test("x10_rule", x10 == (200 if legacy else (dlen_vol or 0) + 0x48), "%s: +0x10 %d" % (where, x10))
    lsn = u64(val, 0x18)
    C["LSN zero"][lsn == 0] += 1
    C["+0x40 desc flags u16"]["0x%x" % u16(val, 0x40)] += 1
    C["+0x42 desc type"][val[0x42]] += 1
    C["+0x43 desc digest offset"][val[0x43]] += 1
    dl = u32(val, 0x44)
    C["+0x44 desc digest length"][dl] += 1
    test("desc_off_8", val[0x43] == 8, "%s: 0x%x" % (where, val[0x43]))
    test("desc_len_vol", dl == dlen_vol, "%s: %d, volume %s" % (where, dl, dlen_vol))
    end = 0x48 + dl
    gap = val[end:x10] if not legacy else val[end:0xC8]
    test("after_digest_zero", not any(gap), "%s: %d non-zero bytes in 0x%x-0x%x" % (
        where, sum(1 for b in gap if b), end, (0xC8 if legacy else x10) - 1))
    if x14:
        C["payload (first 8 bytes)"][val[x10:x10 + 8].hex()] += 1
    got = v.read_ref(val[0x20:], False, where)
    test("ref_verifies", got is not None, "%s: %s" % (where, v.unverified[-1][1] if v.unverified else "?"))
    if got is not None:
        data = got[0]
        test("root_tableid_eq_oid", u64(data, 0x48) == oid, "%s: page +0x48 0x%x" % (where, u64(data, 0x48)))
        C["root page +0x40 (table id high)"]["0x%x" % u64(data, 0x40)] += 1
for ri, rd in rootdata.items():
    C["root data %d +0x00" % ri]["0x%x" % u64(rd, 0)] += 1
    C["root data %d +0x08" % ri]["0x%x" % u64(rd, 8)] += 1
    C["root data %d nonzero after 0x18" % ri][sum(1 for b in rd[0x18:] if b)] += 1
    if u64(rd, 0) and oids:
        test("counter_ge_max_oid", u64(rd, 0x10) >= max(oids), "root %d: counter 0x%x, max oid 0x%x" % (ri, u64(rd, 0x10), max(oids)))
        C["counter - max oid"][u64(rd, 0x10) - max(oids)] += 1
if 0 in rootdata and 5 in rootdata:
    C["root data equal (0, 5)"][rootdata[0] == rootdata[5]] += 1
out.update({"version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]), "cs": v.cs, "digest_len": dlen_vol,
            "rows0": len(copies[0]), "rows5": len(copies[5]), "max_oid": max(oids) if oids else None,
            "counters": {k: {str(a): b for a, b in c.most_common(30)} for k, c in C.items()}, "bad": dict(BAD)})
print(json.dumps(out, sort_keys=True))
