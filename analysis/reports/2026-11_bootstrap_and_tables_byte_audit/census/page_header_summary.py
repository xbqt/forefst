#!/usr/bin/env python3
"""The totals of page_header_census.py's JSON lines: every field's distribution summed over the volumes walked (and by
format), the predictions with every counterexample listed (the first 20 per volume, with the count), the volumes not
walked with the reason, and the 13 roots' +0x48 values.

    python3 page_header_summary.py ph_corpus.jsonl > ph_corpus_summary.txt
"""
import collections, json, sys

rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
name = lambda r: r["image"].split("/")[-1]
none = [r for r in rows if "state" in r]
walked = [r for r in rows if "state" not in r and r.get("pages") and r.get("population", "verified") == "verified"]
relaxed = [r for r in rows if "state" not in r and r.get("pages") and r.get("population", "verified") != "verified"]
empty = [r for r in rows if "state" not in r and not r.get("pages")]
print("the relaxed population (the Container Table's root read without its digest; the rest verified): %d volumes, "
      "%d pages, counterexamples %s, unverified references %d" % (len(relaxed), sum(r["pages"] for r in relaxed),
      dict(sum((collections.Counter(r["bad_count"]) for r in relaxed), collections.Counter())),
      sum(r["unverified"] for r in relaxed)))
for r in relaxed:
    print("  relaxed: %s: %d pages, unverified %s" % (name(r), r["pages"], r["unverified_reasons"]))
print("images %d; no ReFS volume read: %d; walked: %d volumes; not walked: %d" % (len(rows), len(none), len(walked),
                                                                                   len(empty)))
for r in none:
    print("  no volume: %s: %s" % (name(r), r["state"]))
for r in empty:
    print("  not walked: %s: %s; the checkpoint pass %s; unverified %s" % (name(r), r.get("walk_state"),
          r.get("chkp_pass"), r.get("unverified_reasons")))
pages = sum(r["pages"] for r in walked)
print("pages: %d (each once per volume); objects listed: %d; revisits (a page reached twice): %d" % (
    pages, sum(r["objects"] or 0 for r in walked), sum(r["revisits"] for r in walked)))
print("unverified references on the walked volumes: %d %s" % (sum(r["unverified"] for r in walked), dict(
    sum((collections.Counter(r["unverified_reasons"]) for r in walked), collections.Counter()))))
print("checkpoint pass: %s; Container Table from root: %s" % (
    dict(collections.Counter(r["chkp_pass"].split()[0] for r in walked)),
    dict(collections.Counter(r["ct_root"] for r in walked))))


def total(key, by=None):
    c = collections.Counter()
    for r in walked:
        for v, n in r["counters"].get(key, {}).items():
            c[(by(r), v) if by else v] += n
    return c


fmt = lambda r: "%s / %s" % (r["version"], r["cs"])
for key in ("how", "+0x00", "+0x04", "+0x08", "+0x09..0B", "+0x18 zero", "+0x40", "slots_eq_ref", "sig_eq_volume",
            "clock_le_chkp", "table_eq_oid"):
    c = total(key)
    print("\n%s: %d value(s)%s" % (key, len(c), " -- constant over the pages walked" if len(c) == 1 else ""))
    for v, n in c.most_common(20):
        print("  %-50s %d" % (v, n))
print("\n+0x18 the largest value on a volume: %s" % sorted(((r["x18_max"], name(r)) for r in walked), reverse=True)[:5])
print("\npages by format / cluster size:")
for k, n in sorted(collections.Counter({fmt(r): 0 for r in walked}).items()):
    print("  %-20s %d pages on %d volumes" % (k, sum(r["pages"] for r in walked if fmt(r) == k),
                                               sum(1 for r in walked if fmt(r) == k)))
print("\ncounterexamples:")
for r in walked:
    for t, n in r["bad_count"].items():
        print("  %s %s: %d, e.g. %s" % (name(r), t, n, r["bad"][t][:3]))
print("\nthe 13 roots' +0x48 (root -> value: pages), summed:")
roots = collections.defaultdict(collections.Counter)
for r in walked:
    for how, c in r["roots_table_id"].items():
        for v, n in c.items():
            roots[how][v] += n
for how in sorted(roots, key=lambda h: int(h.split()[1])):
    print("  %-8s %s" % (how, dict(roots[how])))
