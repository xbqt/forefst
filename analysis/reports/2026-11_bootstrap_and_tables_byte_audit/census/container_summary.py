#!/usr/bin/env python3
"""The totals of container_census.py's JSON lines, per population: every counter summed, the counterexamples, the
volumes whose roots 7 and 8 differ, and the container ids' extent and gaps.

    python3 container_summary.py ct_corpus.jsonl > ct_corpus_summary.txt
"""
import collections, json, sys

rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
name = lambda r: r["image"].split("/")[-1]
for pop in ("verified", "relaxed"):
    rs = [r for r in rows if "counters" in r and r["population"].startswith(pop)]
    n = sum(r["rows7"] or r["rows8"] for r in rs)
    print("== %s: %d volumes, %d rows (root 7, else root 8)" % (pop, len(rs), n))
    tot = collections.defaultdict(collections.Counter)
    for r in rs:
        for k, c in r["counters"].items():
            for v, m in c.items():
                tot[k][v] += m
    for k in sorted(tot):
        print("  %-26s %s" % (k, dict(tot[k].most_common(14))))
    print("  roots 7 and 8 differ on: %s" % [name(r) for r in rs if not r["copies_equal"]])
    print("  volumes with container-id gaps: %s" % [(name(r), r["n_gaps"], r["id_gaps"][:3]) for r in rs if r["n_gaps"]])
    print("  ids start at: %s" % dict(collections.Counter(r["ids_first_last"][0] for r in rs if r["ids_first_last"])))
    for r in rs:
        for t, b in r["bad"].items():
            print("  BAD %s %s: %s" % (name(r), t, b[:3]))
print("no ReFS volume: %s" % sorted(name(r) for r in rows if "state" in r))
