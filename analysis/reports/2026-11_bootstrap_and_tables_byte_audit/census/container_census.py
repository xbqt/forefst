#!/usr/bin/env python3
"""Container Table row byte census (1.14.2 bootstrap audit, method step 3; master B.1), over the leaf rows of the
checkpoint's roots 7 and 8 as `rawwalk.py` reaches them (raw; verified references; a volume whose roots 7 / 8 do not
verify is read in the relaxed pass and marked). Read-only; one image; one JSON line.

Per row (key 16 bytes, value 160 or 224 bytes): every field's distribution, and the predictions --
  - `key_eq_value`: key == value +0x00..+0x0F; `tag`: key +0x08 == 0x0000000100000000;
  - `row_size`: value length 160 on 4 KiB clusters without SHA-256, 224 on 64 KiB clusters or SHA-256 (master B.1);
  - `cpc`: +0x18 = 16384 (4 KiB) or 1024 (64 KiB); `ranges`: +0x4C == 1; the range at 0x50 + 16k (k = 4 / 8) is the one
    at value[len-16]; its length == +0x18; its start + length <= the volume's clusters;
  - `no_overlap`: no two rows' ranges overlap; `ids`: the container ids, their first and last, and the gaps;
  - `copies_equal`: root 7's rows == root 8's rows (by key, value).
Distributions: +0x10, +0x14 (flags), +0x1C, +0x20 (all-ones or not), +0x28, +0x2C, +0x30..+0x4B (zero?), the k units
(zero?), the bytes after the range.

    python3 container_census.py IMAGE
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


def table(v, root, physical=True, trust=False):
    seen = {}
    pages = list(v.tree(v.root_refs[root], physical, root, "root%d" % root, seen, trust_root=trust))
    return [(k, val) for _pg, (k, val, fl) in v.leaf_rows(pages)]


rows7 = table(v, 7)
rows8 = table(v, 8)
if not rows7 and not rows8:
    v = rawwalk.Volume(img, relaxed=True)
    rows7, rows8 = table(v, 7, trust=True), table(v, 8, trust=True)
    out["population"] = "relaxed (the root pages read without their digests)"
C = collections.defaultdict(collections.Counter)
BAD = collections.defaultdict(list)


def test(t, ok, what):
    C[t][ok] += 1
    if not ok and len(BAD[t]) < 20:
        BAD[t].append(what)


sha = v.root_refs[7][0x22] == 4 if len(v.root_refs[7]) > 0x22 else None
want_len = 224 if (v.cs == 0x10000 or sha) else 160
spans = []
for k, val in (rows7 or rows8):
    n = len(val)
    cid = u64(k, 0) if len(k) >= 8 else None
    where = "container 0x%x" % (cid or 0)
    C["value length"][n] += 1
    test("row_size", n == want_len, "%s: %d (want %d)" % (where, n, want_len))
    if n < 0x60:
        continue
    test("key_eq_value", k[:16] == val[:16], where)
    test("tag", len(k) >= 16 and u64(k, 8) == 0x100000000, "%s: key %s" % (where, k.hex()))
    C["+0x10"][u32(val, 0x10)] += 1
    C["+0x14 flags"]["0x%x" % u32(val, 0x14)] += 1
    C["+0x18 cpc"][u32(val, 0x18)] += 1
    C["+0x1C"][u32(val, 0x1C)] += 1
    C["+0x20 all-ones"][u64(val, 0x20) == 0xFFFFFFFFFFFFFFFF] += 1
    C["+0x28 = +0x20 (u32)"][u32(val, 0x28) == (u64(val, 0x20) & 0xFFFFFFFF)] += 1
    C["+0x2C"]["0x%x" % u32(val, 0x2C)] += 1
    C["+0x30..+0x4B zero"][val[0x30:0x4C] == b"\x00" * 0x1C] += 1
    C["+0x4C range count"][u32(val, 0x4C)] += 1
    kunits = 4 if n == 160 else 8
    C["the k units zero"][val[0x50:0x50 + 16 * kunits] == b"\x00" * (16 * kunits)] += 1
    st, ln = u64(val, n - 16), u64(val, n - 8)
    test("range_at_k", 0x50 + 16 * kunits == n - 16, "%s: k %d, length %d" % (where, kunits, n))
    test("range_len_eq_cpc", ln == u32(val, 0x18), "%s: %d / %d" % (where, ln, u32(val, 0x18)))
    test("range_in_volume", st + ln <= v.N, "%s: 0x%x + %d > %d" % (where, st, ln, v.N))
    spans.append((st, st + ln, cid))
spans.sort()
over = [(a, b) for a, b in zip(spans, spans[1:]) if b[0] < a[1]]
C["no_overlap"][not over] += 1
if over:
    BAD["no_overlap"] = ["0x%x..0x%x (0x%x) / 0x%x (0x%x)" % (a[0], a[1], a[2] or 0, b[0], b[2] or 0) for a, b in over[:20]]
ids = sorted(u64(k, 0) for k, _v in (rows7 or rows8) if len(k) >= 8)
gaps = [(a, b) for a, b in zip(ids, ids[1:]) if b != a + 1]
out.update({"rows7": len(rows7), "rows8": len(rows8), "copies_equal": rows7 == rows8, "cs": v.cs, "sha256": sha,
            "ids_first_last": [ids[0], ids[-1]] if ids else None, "id_gaps": gaps[:20], "n_gaps": len(gaps),
            "N": v.N, "version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]),
            "counters": {k: {str(a): b for a, b in c.items()} for k, c in C.items()}, "bad": dict(BAD)})
print(json.dumps(out, sort_keys=True))
