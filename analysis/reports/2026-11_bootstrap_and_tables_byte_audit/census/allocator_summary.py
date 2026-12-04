#!/usr/bin/env python3
"""Totals of allocator_census.py's JSON lines per population, and the counterexamples (the hint's apart: counted only).
    python3 allocator_summary.py al_corpus.jsonl > al_corpus_summary.txt
"""
import collections, json, sys
L = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
name = lambda r: r["image"].split("/")[-1]
for pop in ("verified", "relaxed"):
    rs = [r for r in L if "counters" in r and r["population"].startswith(pop)]
    T = collections.defaultdict(collections.Counter)
    for r in rs:
        for k, c in r["counters"].items():
            for a, b in c.items():
                T[k][a] += b
    print("== %s: %d volumes" % (pop, len(rs)))
    for k in sorted(T):
        print("  %-58s %s" % (k, dict(T[k].most_common(14))))
    for r in rs:
        for t, b in r["bad"].items():
            if "hint" not in t:
                print("  BAD %s %s %s (%d): %s" % (name(r), r["version"], t, len(b), b[:2]))
print("not read:", sorted((name(r), r.get("state")) for r in L if "counters" not in r))
