#!/usr/bin/env python3
"""Totals of schema_table_census.py's JSON lines (verified population): the predictions, and per schema id and u32 slot
the values seen across volumes -- which slots vary, and with what (the volume's version) -- and the slot whose bit 0x2
the node header's bit 0x4 follows.
    python3 schema_table_summary.py sc_corpus.jsonl > sc_corpus_summary.txt
"""
import collections, json, struct, sys
L = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
V = [r for r in L if "counters" in r and r["population"] == "verified"]
T = collections.defaultdict(collections.Counter)
for r in V:
    for k, c in r["counters"].items():
        if not k.startswith("u32["):
            for a, b in c.items():
                T[k][a] += b
print("== verified: %d volumes, %d rows (root 3)" % (len(V), sum(r["rows3"] for r in V)))
for k in sorted(T):
    print("  %-34s %s" % (k, dict(T[k].most_common(8))))
for r in V:
    for t, b in r["bad"].items():
        print("  BAD %s %s: %s" % (r["image"].split("/")[-1], t, b[:3]))
slot = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))   # sid -> slot -> (value, cs) counts
for r in V:
    for sid, hx in r["values"].items():
        w = struct.unpack_from("<20I", bytes.fromhex(hx))
        for i, x in enumerate(w):
            slot[sid][i][(x, r["version"])] += 1
print("== slots whose value differs between volumes for one schema id (value / the volume's version: volumes)")
vary = collections.Counter()
for sid in sorted(slot, key=lambda s: int(s, 16)):
    for i in range(20):
        vals = slot[sid][i]
        if len({v for v, _cs in vals}) > 1:
            vary[i] += 1
            print("  schema %-6s u32[%2d] (+0x%02x): %s" % (sid, i, 4 * i, {"0x%x/%s" % (v, ver): n for (v, ver), n in sorted(vals.items())}))
print("== slots that vary, by number of schema ids:", dict(sorted(vary.items())))
print("== u32[17] (+0x44) bit 0x2, schema ids:", sorted({sid for sid in slot for (v, cs) in slot[sid][17] if v & 2}, key=lambda s: int(s, 16)))
print("== u32[11] (+0x2C) bit 0x2, schema ids:", sorted({sid for sid in slot for (v, cs) in slot[sid][11] if v & 2}, key=lambda s: int(s, 16)))
