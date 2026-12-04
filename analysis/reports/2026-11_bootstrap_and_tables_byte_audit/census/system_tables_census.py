#!/usr/bin/env python3
"""The system tables reached through the Object Table (1.14.2, the tables' byte audit; master F.4, F.4b, E.1a, I.1, N):
the Upcase Table (OIDs 0x7 / 0x8), the Logfile Information Table (0x9 / 0xA), the Trash Table (0xD), the heat engine
table (0x30) and the Volume Information table (0x500 / 0x501), each read from raw bytes by `rawwalk.py` (every page by
a reference whose digest verifies; the relaxed pass where no Container Table copy verifies). Read-only; one image; one
JSON line.

    python3 system_tables_census.py IMAGE

Per object: the root page's schema (+0x0C of the descriptor), the root data (the bytes between the descriptor and the
node header), the pages, and every row the leaf pages list (key, value); for the Trash Table also the rows in its pages'
data areas that no key index lists (removed rows). The pairs' rows compared (0x7 / 0x8, 0x9 / 0xA, 0x500 / 0x501). The
Upcase Table's data rows concatenated (length, SHA-256, non-identity entries). The Volume Information's verify block: the
cluster its key-0x540 row names, its first 0x1C0 bytes and whether the rest of the cluster is zero. The heat table's rows
by length, each with its per-offset u64 values tallied (a capped set). The small tables' rows are emitted whole (hex) for
the summary's per-byte tables.
"""
import collections, hashlib, json, os, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402

u16, u32, u64 = rawwalk.u16, rawwalk.u32, rawwalk.u64
OIDS = (0x7, 0x8, 0x9, 0xA, 0xD, 0x30, 0x500, 0x501)
img = sys.argv[1]
out = {"image": img, "population": "verified"}
v = rawwalk.Volume(img)
if v.state:
    out["state"] = v.state
    print(json.dumps(out, sort_keys=True))
    sys.exit(0)


def census(v):
    objs = {o: {"pages": 0, "rows": [], "removed": [], "root": None, "levels": collections.Counter()} for o in OIDS}
    walked = 0
    for pg, how in v.walk():
        walked += 1
        if not how.startswith("object"):
            continue
        oid = int(how.split()[1], 16)
        if oid not in objs:
            continue
        d = pg.data
        o = objs[oid]
        o["pages"] += 1
        if d[:4] != b"MSB+":
            continue
        thoff, ntype, offs = v.node(d)
        o["levels"][ntype] += 1
        if pg.parent is None:
            o["root"] = {"schema": "0x%x" % u32(d, 0x5C), "x06": u16(d, 0x56), "desc_x18": u64(d, 0x68),
                         "desc_x20": u64(d, 0x70), "root_data": d[0x78:thoff].hex(), "clock": u64(d, 0x10)}
        if ntype:
            continue
        listed = set(offs)
        for ro in offs:
            rr = v.row(d, ro)
            if rr is not None:
                o["rows"].append((rr[0].hex(), rr[1].hex(), rr[2]))
        if oid == 0xD:                                   # removed rows still in the data area
            t = thoff
            cur = u32(d, t + 4)
            off = 0x28
            while off < cur:
                sz = u32(d, t + off)
                if sz < 0x10 or off + sz > cur:
                    break
                if t + off not in listed:
                    rr = v.row(d, t + off)
                    if rr is not None:
                        o["removed"].append((rr[0].hex(), len(rr[1]), rr[2]))
                off += (sz + 7) & ~7
    return objs, walked


objs, walked = census(v)
if not walked and (v.state or "").startswith("no Container Table row read"):
    v = rawwalk.Volume(img, relaxed=True)
    out["population"] = "relaxed (the Container Table's root page read without its digest)"
    objs, walked = census(v)

res = {"walk_state": v.state, "version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]), "cs": v.cs}
present = {}
for o, x in objs.items():
    present["0x%x" % o] = {"pages": x["pages"], "rows": len(x["rows"]), "root": x["root"],
                           "levels": {str(k): n for k, n in x["levels"].items()}}
res["objects"] = present
res["pairs_equal"] = {}
for a, b in ((0x7, 0x8), (0x9, 0xA), (0x500, 0x501)):
    if objs[a]["root"] and objs[b]["root"]:
        res["pairs_equal"]["0x%x/0x%x" % (a, b)] = sorted(objs[a]["rows"]) == sorted(objs[b]["rows"])

# Upcase: each copy's rows by key; data rows concatenated in key order
up = {}
for o in (0x7, 0x8):
    rows = objs[o]["rows"]
    if not rows:
        continue
    def knum(k):                                    # the key as a little-endian integer (4 bytes on the corpus)
        return int.from_bytes(k, "little")
    keyed = sorted(((bytes.fromhex(k), bytes.fromhex(val)) for k, val, _f in rows), key=lambda kv: knum(kv[0]))
    nums = [knum(k) for k, _ in keyed]
    info = {"keys_first_last": [nums[:3], nums[-2:]], "keys_contiguous_from_0": nums == list(range(len(nums))),
            "key_lengths": dict(collections.Counter(len(k) for k, _ in keyed)),
            "value_lengths": dict(collections.Counter(len(val) for _, val in keyed))}
    info["rows_key_0_1"] = [(k.hex(), val.hex()) for k, val in keyed if knum(k) in (0, 1)]
    data = b"".join(val for k, val in keyed if knum(k) >= 2)
    info["data_len"] = len(data)
    info["data_sha256"] = hashlib.sha256(data).hexdigest()
    if len(data) == 0x20000:
        info["non_identity"] = sum(1 for i in range(0x10000) if u16(data, 2 * i) != i)
    up["0x%x" % o] = info
res["upcase"] = up

# the small tables, whole
for o in (0x9, 0xA, 0x500, 0x501):
    res["rows_0x%x" % o] = objs[o]["rows"]
res["trash"] = {"listed": objs[0xD]["rows"][:20], "listed_count": len(objs[0xD]["rows"]),
                "removed": objs[0xD]["removed"][:50], "removed_count": len(objs[0xD]["removed"])}

# the verify block named by the 0x540 row of 0x500
vb = None
for k, val, _f in objs[0x500]["rows"]:
    kb, vbv = bytes.fromhex(k), bytes.fromhex(val)
    if len(kb) >= 2 and u16(kb, 0) == 0x540 and len(vbv) >= 16:
        lcn, n = u64(vbv, 0), u64(vbv, 8)
        c = v.cluster(lcn)
        vb = {"lcn": lcn, "clusters": n, "head": c[:0x1C0].hex(), "rest_zero": not any(c[0x1C0:])}
res["verify_block"] = vb

# heat: rows by value length; per offset (u64 steps) the distinct values, capped
heat = {"rows": len(objs[0x30]["rows"]), "by_len": {}}
H = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
keq = collections.Counter()
for k, val, _f in objs[0x30]["rows"]:
    vbv = bytes.fromhex(val)
    keq[bytes.fromhex(k) == vbv[:16]] += 1
    L = len(vbv)
    for off in range(0, L - 7, 8):
        cnt = H[L][off]
        if len(cnt) < 12 or u64(vbv, off) in cnt:
            cnt[u64(vbv, off)] += 1
        else:
            cnt["other"] += 1
    if L % 8:
        for off in range(L - L % 8, L):
            H[L]["byte+0x%x" % off][vbv[off]] += 1
for L, offs in H.items():
    heat["by_len"][str(L)] = {(("+0x%x" % o) if isinstance(o, int) else o): {str(a): n for a, n in c.most_common(12)}
                              for o, c in sorted(offs.items(), key=lambda kv: str(kv[0]))}
heat["key_eq_value_head"] = {str(a): n for a, n in keq.items()}
res["heat"] = heat
out.update(res)
print(json.dumps(out, sort_keys=True))
