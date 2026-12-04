#!/usr/bin/env python3
"""Summary of system_tables_census.py's JSON lines: per table, presence and schema by version, the pairs, the Upcase
content, the Logfile Information rows, the Trash, the heat rows, the Volume Information rows -- the 0x520 value byte by
byte (every byte position: constant on every row, or its distinct values, by the volume's format and whether it was
upgraded), the verify block. Read-only.
    python3 system_tables_summary.py OUT.jsonl"""
import collections, json, struct, sys

UPGRADED = {"win10to11refs4g.raw", "win10to11refs4g_afterwin11mount.raw", "win1122h2test_afteropenedwithinsider.raw",
            "labM_after_rebuilt.raw"}          # the volumes formatted before 3.10 and upgraded (the checkpoint census)
rows = [json.loads(l) for l in open(sys.argv[1])]
pop = collections.Counter()
P = collections.defaultdict(collections.Counter)
pairs = collections.defaultdict(collections.Counter)
up = collections.Counter(); upsha = collections.Counter(); upname = collections.Counter(); upcount = collections.Counter()
lf = collections.defaultdict(collections.Counter)
trash = collections.Counter(); trash_removed = []
heat = collections.defaultdict(collections.Counter)
vi_keys = collections.Counter(); vi_label = collections.Counter(); vi540 = collections.Counter()
blob = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
blob_rows = collections.Counter()
vb = collections.Counter()
for d in rows:
    if d.get("state"):
        pop["no ReFS volume read"] += 1
        continue
    pp = d["population"].split()[0]
    pop[pp] += 1
    name = d["image"].split("/")[-1]
    ver = d["version"]
    cls = "%s%s" % (ver, " upgraded" if name in UPGRADED else "")
    for o, x in d["objects"].items():
        P[(pp, o)]["%s: %s" % (ver, ("schema %s" % x["root"]["schema"]) if x["root"] else "absent")] += 1
    for k, eq in d["pairs_equal"].items():
        pairs[(pp, k)][eq] += 1
    for o, u in d["upcase"].items():
        up[(pp, o, u.get("data_len"), u.get("non_identity"), u.get("keys_contiguous_from_0"))] += 1
        upsha[u.get("data_sha256")] += 1
        for k, val in u.get("rows_key_0_1", []):
            (upname if k.startswith("00000000") else upcount)[val] += 1
    for o in ("0x9", "0xa"):
        for k, val, f in d.get("rows_" + o, []):
            b = bytes.fromhex(val)
            if len(b) == 48:
                q = struct.unpack("<6Q", b)
                lf[(pp, o)]["key %s, 48 bytes: [1] == [0] + [2] %s, [5] == 0 %s, [2] >= 0x50 %s" % (
                    k, q[1] == q[0] + q[2], q[5] == 0, q[2] >= 0x50)] += 1
            else:
                lf[(pp, o)]["key %s, %d bytes: %r" % (k, len(b), b[:40])] += 1
    trash[(pp, "listed rows")] += d["trash"]["listed_count"]
    trash[(pp, "removed rows in the data area")] += d["trash"]["removed_count"]
    if d["trash"]["removed_count"]:
        trash_removed.append("%s: %s" % (name, d["trash"]["removed"][:4]))
    h = d["heat"]
    heat[(pp, "rows")]["total"] += h["rows"]
    for L, offs in h["by_len"].items():
        heat[(pp, "row length")][L] += 1
    for a, n in h.get("key_eq_value_head", {}).items():
        heat[(pp, "key = the value's first 16 bytes")][a] += n
    for o in ("0x500",):
        for k, val, f in d.get("rows_" + o, []):
            vi_keys[(pp, k, len(val) // 2)] += 1
            b = bytes.fromhex(val)
            if k.startswith("1005"):
                vi_label[(pp, "label bytes even, UTF-16 without NUL" if len(b) % 2 == 0 and b"\x00\x00" not in b[::2] else "other")] += 1
            if k.startswith("4005"):
                vi540[(pp, struct.unpack_from("<Q", b, 0)[0], struct.unpack_from("<Q", b, 8)[0])] += 1
            if k.startswith("2005") and len(b) == 0x1C0:
                blob_rows[(pp, cls)] += 1
                for i in range(0x1C0):
                    blob[(pp, cls)][i][b[i]] += 1
    if d.get("verify_block"):
        x = d["verify_block"]
        b520 = next((bytes.fromhex(val) for k, val, f in d.get("rows_0x500", []) if k.startswith("2005")), b"")
        head = bytes.fromhex(x["head"])
        diff = [i for i in range(min(len(head), len(b520))) if head[i] != b520[i]]
        vb[(pp, "lcn 0x%x, %d cluster(s), rest of the cluster zero %s" % (x["lcn"], x["clusters"], x["rest_zero"]))] += 1
        vb[(pp, "head = the 0x520 value" if not diff else "head differs at %s" % (
            "+0x%x..+0x%x" % (diff[0], diff[-1]) if diff else ""))] += 1

print("== populations:", dict(pop))
print("== presence and schema of each object, by the volume's version")
for (pp, o), c in sorted(P.items()):
    print("  %-9s %-6s %s" % (pp, o, dict(c)))
print("== the pairs: the two copies hold the same rows")
for (pp, k), c in sorted(pairs.items()):
    print("  %-9s %-12s %s" % (pp, k, dict(c)))
print("== the Upcase Table (per copy): data length, non-identity entries, keys 0..n-1")
for k, n in sorted(up.items(), key=str):
    print("  %s: %d" % (k, n))
print("  data SHA-256:", dict(upsha))
print("  key 0 value:", {bytes.fromhex(k).decode("latin1"): n for k, n in upname.items()})
print("  key 1 value:", {("u32 %d" % struct.unpack("<I", bytes.fromhex(k)[:4])[0]): n for k, n in upcount.items()})
print("== the Logfile Information Table rows")
for (pp, o), c in sorted(lf.items()):
    for a, n in sorted(c.items()):
        print("  %-9s %-4s %-90s %d" % (pp, o, a, n))
print("== the Trash Table")
for k, n in sorted(trash.items()):
    print("  %s: %d" % (k, n))
for x in trash_removed:
    print("    " + x)
print("== the heat table")
for k, c in sorted(heat.items()):
    print("  %s: %s" % (k, dict(c)))
print("== the Volume Information rows (0x500): key, value length")
for k, n in sorted(vi_keys.items()):
    print("  %s: %d" % (k, n))
print("  label:", dict(vi_label))
print("  0x540 rows (lcn, count):", dict(vi540))
print("== the 0x520 value (0x1C0 bytes), byte by byte, by population and format: '=V' a constant, else the distinct values")
for key in sorted(blob):
    n = blob_rows[key]
    print("-- %s, %s: %d rows" % (key[0], key[1], n))
    line, run = [], None
    i = 0
    while i < 0x1C0:
        c = blob[key][i]
        if len(c) == 1:
            val = next(iter(c))
            j = i
            while j + 1 < 0x1C0 and len(blob[key][j + 1]) == 1 and next(iter(blob[key][j + 1])) == val:
                j += 1
            line.append("+0x%x..+0x%x =0x%02x" % (i, j, val) if j > i else "+0x%x =0x%02x" % (i, val))
            i = j + 1
        else:
            line.append("+0x%x varies (%d values)" % (i, len(c)))
            i += 1
    for x in line:
        print("    " + x)
print("== the verify block")
for k, n in sorted(vb.items()):
    print("  %s: %d" % (k, n))
