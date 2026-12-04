#!/usr/bin/env python3
"""Summary of container_alloc_census.py output (one JSON line per image): by population (verified / relaxed) and by the
boot sector's version, the Container Table rows whose 0x2000 / 0x4000 agree with the Medium allocator, the 0x0001 /
0x0200 table (root 7), every disagreement listed with its image.
    python3 container_alloc_summary.py ca_corpus.jsonl > ca_corpus_summary.txt
"""
import collections, json, sys

rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
pops = collections.defaultdict(list)
state = []
for j in rows:
    (state.append((j["image"], j["state"])) if "state" in j else pops[j["population"].split(" ")[0]].append(j))
for pop, js in sorted(pops.items(), key=lambda x: x[0] != "verified"):
    print("== %s: %d volumes" % (pop, len(js)))
    print("-- 0x2000 / 0x4000 against the Medium allocator, by version and root: agree / disagree / not tested")
    by = collections.defaultdict(collections.Counter)
    cls = collections.defaultdict(collections.Counter)
    dis = collections.defaultdict(list)
    for j in js:
        for k, n in j["flags_6000"].items():
            root = k.split(" ")[1].rstrip(":")
            b = by[(j["version"], root)]
            if "not wholly covered" in k or "shorter" in k:
                b["not tested"] += n
            else:
                b["agree" if "| agree |" in k else "DISAGREE"] += n
                cls[j["version"]][k.split(" | ", 1)[1]] += n
                if "DISAGREE" in k:
                    dis[j["version"]].append("%s: %s: %d" % (j["image"].split("/disks/")[-1], k, n))
    for (ver, root), b in sorted(by.items()):
        vols = sum(1 for j in js if j["version"] == ver)
        print("  %-6s root %s (%d volumes): agree %d, DISAGREE %d, not tested %d" % (
            ver, root, vols, b["agree"], b["DISAGREE"], b["not tested"]))
    print("-- the classes, by version (both roots)")
    for ver, c in sorted(cls.items()):
        for k, n in sorted(c.items()):
            print("  %-6s %-70s %d" % (ver, k, n))
    print("-- disagreements, by image")
    for ver in sorted(dis):
        for x in dis[ver]:
            print("  (%s) %s" % (ver, x))
    print("-- 0x0001 / 0x0200 (root 7): flags | Small allocator row | Container allocator row | a walked page, by version")
    t = collections.defaultdict(collections.Counter)
    for j in js:
        for k, n in j["flags_0001_0200"].items():
            t[j["version"]][k] += n
    for ver, c in sorted(t.items()):
        for k, n in sorted(c.items()):
            print("  %-6s %-90s %d" % (ver, k, n))
    print("-- examples")
    for j in js:
        for k, xs in sorted(j.get("examples", {}).items()):
            for x in xs:
                print("  %s (%s) [%s] %s" % (j["image"].split("/disks/")[-1], j["version"], k, x))
print("== no ReFS volume or no Container Table read: %d" % len(state))
for im, st in state:
    print("  %s: %s" % (im.split("/disks/")[-1], st))
