#!/usr/bin/env python3
"""Summary of embedded_node_census.py output: by population, the embedded nodes by (schema, bit 0x4, bit 0x8, level,
+0x18), the driver's key-base test on those with bit 0x8, the entries' upper u16 by class, the nodes by boot-sector
version, and the first examples.
    python3 embedded_node_summary.py embedded_corpus.jsonl > embedded_corpus_summary.txt
"""
import collections, json, sys

rows = [json.loads(l) for l in open(sys.argv[1])]
for pop in ("verified", "relaxed"):
    js = [j for j in rows if "state" not in j and j["population"].split(" ")[0] == pop]
    P, R, E = collections.Counter(), collections.Counter(), collections.defaultdict(list)
    byv = collections.defaultdict(collections.Counter)
    for j in js:
        P.update(j["nodes_by_class"])
        R.update(j["entries"])
        for k, n in j["nodes_by_class"].items():
            if "| bit 0x8 1" in k:
                byv[j["version"]]["bit 0x8 nodes"] += n
            if k.startswith("schema"):
                byv[j["version"]]["nodes"] += n
        for k, v in j["examples"].items():
            E[k] += [j["image"].split("/disks/")[-1] + " (" + j["version"] + "): " + x for x in v]
    print("== %s: %d volumes, %d values scanned" % (pop, len(js), sum(j["values_scanned"] for j in js)))
    print("-- embedded nodes by schema, bit 0x4, bit 0x8, level, +0x18")
    for k, n in sorted(P.items()):
        if k.startswith("schema"):
            print("  %-80s %d" % (k, n))
    print("-- the driver's key-base test on embedded nodes with bit 0x8")
    for k, n in sorted(P.items()):
        if not k.startswith("schema"):
            print("  %-80s %d" % (k, n))
    print("-- entries")
    for k, n in sorted(R.items()):
        print("  %-80s %d" % (k, n))
    print("-- by boot-sector version: embedded nodes / with bit 0x8")
    for v, c in sorted(byv.items()):
        print("  %-6s %d / %d" % (v, c["nodes"], c["bit 0x8 nodes"]))
    for k in sorted(E):
        print("-- examples [%s] (%d listed)" % (k, len(E[k])))
        for x in E[k][:12]:
            print("    " + x)
print("== no ReFS volume read: %d" % sum(1 for j in rows if "state" in j))
