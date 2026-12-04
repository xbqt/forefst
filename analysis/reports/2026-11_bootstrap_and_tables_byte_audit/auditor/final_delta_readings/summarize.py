#!/usr/bin/env python3
"""Totals of subrecord_census.py's JSON lines, by volume format (a 3.14 volume holding 72-byte index entries or a 3.4-form
$I30 row is counted as "3.14 upgraded"), and every example line.
    python3 summarize.py OUT.jsonl > OUT_summary.txt
"""
import collections, json, sys

T = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
EX = collections.defaultdict(list)
groups = collections.Counter()
heat = collections.Counter()
states = []
for line in open(sys.argv[1], encoding="utf-8"):
    d = json.loads(line)
    if "counts" not in d:
        states.append("%s: %s" % (d["image"], d.get("state")))
        continue
    c = d["counts"]
    g = d["version"]
    if g == "3.14" and ("72" in c.get("index entry: value length", {})
                        or "0x90 | no marker (3.4 form)" in c.get("sub-records by type and form", {})):
        g = "3.14 upgraded"       # it keeps entries or rows an older format wrote
    groups[g] += 1
    if d.get("population") != "verified":
        states.append("%s: %s" % (d["image"], d["population"]))
    for k, cc in c.items():
        for a, b in cc.items():
            T[k][g][a] += b
    for k, lst in d.get("examples", {}).items():
        for s in lst:
            EX[k].append("%s: %s" % (d["image"].rsplit("/", 1)[-1], s))
    for n, w0 in d.get("heat_root_data", []):
        heat["%s | %d bytes | u32 +0x00 %s" % (g, n, w0)] += 1
order = sorted(groups, key=lambda g: (g.startswith("3.14 up"), [int(x) for x in g.split()[0].split(".")]))
print("volumes by format: %s" % ", ".join("%s %d" % (g, groups[g]) for g in order))
print("not read or not verified: %s" % (states or "none"))
for k in sorted(T):
    print("\n" + k)
    for g in order:
        if T[k][g]:
            print("    %-24s %s" % (g, "  ".join("%s: %d" % (a, b) for a, b in sorted(T[k][g].items()))))
print("\nheat engine table root data (object 0x30), per volume")
for a, b in sorted(heat.items()):
    print("    %s: %d" % (a, b))
print("\nexamples")
for k in sorted(EX):
    print("  " + k + " (%d)" % len(EX[k]))
    for s in EX[k][:12]:
        print("    " + s)
