#!/usr/bin/env python3
"""Totals of embedded_child_census.py's JSON lines, by population (verified / relaxed), with the counterexamples.
    python3 embedded_child_summary.py OUT.jsonl"""
import collections, json, sys
T = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
B = collections.defaultdict(list); NB = collections.Counter(); EX = collections.defaultdict(list); N = collections.Counter()
for l in open(sys.argv[1]):
    d = json.loads(l)
    if d.get("state"):
        N["no ReFS volume read"] += 1
        continue
    pop = d["population"].split()[0]
    N[pop] += 1
    for k, c in d["counters"].items():
        for a, b in c.items():
            T[pop][k][a] += b
    for k, n in d["bad_count"].items():
        NB[(pop, k)] += n
        for x in d["bad"][k]:
            if len(B[(pop, k)]) < 10:
                B[(pop, k)].append("%s: %s" % (d["image"].split("disks/")[-1], x))
    for k, xs in d["examples"].items():
        for x in xs:
            if len(EX[(pop, k)]) < 12:
                EX[(pop, k)].append("%s: %s" % (d["image"].split("disks/")[-1], x))
for pop in sorted(T):
    print("== %s: %d volumes" % (pop, N[pop]))
    for k in sorted(T[pop]):
        print("-- " + k)
        for a, b in sorted(T[pop][k].items()):
            print("    %-90s %d" % (a, b))
    for (p, k), n in sorted(NB.items()):
        if p == pop:
            print("-- COUNTEREXAMPLES %s: %d" % (k, n))
            for x in B[(p, k)]:
                print("    " + x)
    for (p, k), xs in sorted(EX.items()):
        if p == pop:
            print("-- examples: " + k)
            for x in xs:
                print("    " + x)
print("== no ReFS volume read: %d" % N["no ReFS volume read"])
