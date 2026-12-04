#!/usr/bin/env python3
"""The totals of node_census.py's JSON lines, per population (verified / relaxed): every counter summed, and the
counterexamples of each prediction (the first 20 per volume, with the count).

    python3 node_summary.py node_corpus.jsonl > node_corpus_summary.txt
"""
import collections, json, sys

rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
name = lambda r: r["image"].split("/")[-1]
for pop in ("verified", "relaxed"):
    rs = [r for r in rows if "state" not in r and r.get("pages") and r["population"].startswith(pop)]
    print("== population: %s -- %d volumes, %d MSB+ pages, %d trees, %d root pages tested, %d unverified references" % (
        pop, len(rs), sum(r["pages"] for r in rs), sum(r["trees"] for r in rs), sum(r["roots"] for r in rs),
        sum(r["unverified"] for r in rs)))
    tot = collections.defaultdict(collections.Counter)
    for r in rs:
        for k, c in r["counters"].items():
            for v, n in c.items():
                tot[k][v] += n
    for k in sorted(tot):
        c = tot[k]
        print("  %-36s %s%s" % (k, dict(c.most_common(16)), " (+%d more values)" % (len(c) - 16) if len(c) > 16 else ""))
    print("  counterexamples:")
    for r in rs:
        for t, n in sorted(r["bad_count"].items()):
            print("    %s %s: %d, e.g. %s" % (name(r), t, n, r["bad"][t][:2]))
print("\nno ReFS volume: %s" % sorted(name(r) for r in rows if "state" in r))
