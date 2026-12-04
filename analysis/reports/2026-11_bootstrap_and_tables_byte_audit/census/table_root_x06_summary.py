#!/usr/bin/env python3
"""Summary of table_root_x06_census.py output: the root pages by (schema, +0x06), by population, with the volumes
counted; a schema whose root pages carry more than one +0x06 value is listed with its images.
    python3 table_root_x06_summary.py x06_corpus.jsonl > x06_corpus_summary.txt
"""
import collections, json, sys

rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
for pop in ("verified", "relaxed"):
    js = [j for j in rows if "state" not in j and j["population"].split(" ")[0] == pop]
    C, V, W = collections.Counter(), collections.defaultdict(set), collections.defaultdict(collections.Counter)
    for j in js:
        for k, n in j["counts"].items():
            sch, x06, how = k.split(" | ")
            C[(sch, x06)] += n
            V[(sch, x06)].add(j["image"])
            W[sch][x06] += n
    print("== %s: %d volumes, %d root pages" % (pop, len(js), sum(j["root_pages"] for j in js)))
    for (sch, x06), n in sorted(C.items()):
        print("  %-14s %-14s %7d root pages on %3d volumes" % (sch, x06, n, len(V[(sch, x06)])))
    multi = {s: c for s, c in W.items() if len(c) > 1}
    print("-- schemas with more than one +0x06 value: %d" % len(multi))
    for s, c in sorted(multi.items()):
        print("  %s %s" % (s, dict(c)))
        for (sch, x06), ims in sorted(V.items()):
            if sch == s:
                print("     %s: %s" % (x06, ", ".join(sorted(i.split("/disks/")[-1] for i in ims))[:600]))
print("== no ReFS volume read: %d" % sum(1 for j in rows if "state" in j))
