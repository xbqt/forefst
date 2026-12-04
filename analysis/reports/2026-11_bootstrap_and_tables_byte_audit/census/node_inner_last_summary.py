#!/usr/bin/env python3
"""Summary of node_inner_last_census.py output: the last key-index entry of inner nodes by boot-sector version, by
whether the page is the root (+0x0D bit 0x2), bit 0x8 and whether the table is flagged (bit 0x4 schemas: 0xE010, 0xE080,
0xE0B0), and the volumes where a non-root inner page holds 0 or an unflagged root holds 0xFFFF.
    python3 node_inner_last_summary.py il_corpus.jsonl > il_corpus_summary.txt
"""
import collections, json, sys

FLAGGED = {"0xe010", "0xe080", "0xe0b0"}
rows = [json.loads(l) for l in open(sys.argv[1])]
for pop in ("verified", "relaxed"):
    js = [j for j in rows if "state" not in j and j["population"].split(" ")[0] == pop]
    C = collections.Counter()
    W = collections.defaultdict(collections.Counter)
    for j in js:
        for k, n in j["counts"].items():
            r, b8, sch, h = k.split(" | ")
            fl = "flagged table" if sch.split(" ")[1] in FLAGGED else "unflagged table"
            key = (j["version"], r, b8, fl, h.replace("upper u16 ", ""))
            C[key] += n
            if (r == "not the root" and h.endswith(" 0")) or (r.startswith("root") and fl == "unflagged table" and h.endswith("0xFFFF")):
                W[key][j["image"].split("/disks/")[-1]] += n
    print("== %s: %d volumes" % (pop, len(js)))
    print("-- (version, root or not, bit 0x8, table, upper u16 of the last entry): inner pages")
    for k, n in sorted(C.items()):
        print("  %-80s %d" % (" | ".join(k), n))
    print("-- the volumes of the classes 'not the root, 0' and 'root of an unflagged table, 0xFFFF'")
    for k in sorted(W):
        print("  %s:" % " | ".join(k))
        for im, n in sorted(W[k].items()):
            print("      %5d  %s" % (n, im))
print("== no ReFS volume read: %d" % sum(1 for j in rows if "state" in j))
