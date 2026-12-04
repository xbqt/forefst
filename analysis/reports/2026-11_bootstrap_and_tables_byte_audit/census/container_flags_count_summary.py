#!/usr/bin/env python3
"""Totals of container_flags_count_census.py's JSON lines per population, and the volumes where +0x20 is a count
(not all-ones) on rows that carry bit 0x2000 or 0x4000.
    python3 container_flags_count_summary.py flags_count_corpus.jsonl > flags_count_corpus_summary.txt
"""
import collections, json, sys
L = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
for pop in ("verified", "relaxed"):
    T = collections.Counter(); vols = 0
    for r in L:
        if "counts" not in r or not r["population"].startswith(pop):
            continue
        vols += 1
        for k, v in r["counts"].items():
            T[k] += v
    print("== %s: %d volumes" % (pop, vols))
    for k in sorted(T):
        print("  %-55s %d" % (k, T[k]))
print("== volumes where a row with bit 0x2000 or 0x4000 has a counted +0x20 (not all-ones):")
for r in L:
    c = r.get("counts", {})
    if any(("0x2000 1" in k or "0x4000 1" in k) and "all-ones" not in k for k in c):
        print("  ", r["image"].split("/")[-1], r["version"], {k: v for k, v in sorted(c.items()) if "all-ones" not in k})
print("== volumes by version whose +0x20 is counted on some row:", dict(collections.Counter(
    r["version"] for r in L if any("all-ones" not in k for k in r.get("counts", {})))))
print("== volumes by version whose +0x20 is all-ones on every row:", dict(collections.Counter(
    r["version"] for r in L if r.get("counts") and all("all-ones" in k for k in r["counts"]))))
