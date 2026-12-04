#!/usr/bin/env python3
"""Totals of object_table_census.py's JSON lines per population, the counterexamples, and the volumes behind the
root data's counter figures.
    python3 object_table_summary.py ot_corpus.jsonl > ot_corpus_summary.txt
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
    print("== %s: %d volumes, %d rows (root 0)" % (pop, len(rs), sum(r["rows0"] for r in rs)))
    for k in sorted(T):
        if k == "rows per copy":
            continue
        print("  %-36s %s" % (k, dict(T[k].most_common(14))))
    for r in rs:
        for t, b in r["bad"].items():
            print("  BAD %s %s (%d): %s" % (name(r), t, len(b), b[:2]))
    print("  copies differ on:", [name(r) for r in rs if r["counters"].get("copies_equal", {}).get("False")])
    print("  counter above the largest OID:", [(name(r), r["version"], r["counters"]["counter - max oid"]) for r in rs
                                               if any(k != "0" for k in r["counters"].get("counter - max oid", {}))])
    print("  root data +0x00 by version:", dict(collections.Counter((r["version"], tuple(sorted(r["counters"].get("root data 0 +0x00", {})))) for r in rs)))
print("not read:", sorted((name(r), r.get("state")) for r in L if "counters" not in r))
