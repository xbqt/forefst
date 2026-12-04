#!/usr/bin/env python3
"""Summary of reparse_index_dir_census.py's corpus output (one JSON line per image): the counters summed, and the
volumes holding rows with key +0x08 = 0, keyed by the image's PATH (two corpus images share a file name:
step5/win11refslasttests.raw and step5/testchecksums/win11refslasttests.raw). Written 2026-11-29 after the review of
the SD / R sections (REVIEW_OF_SD_R.md finding 1): the first summary, kept as dir_corpus_summary.first.txt, keyed the
list by file name and printed 14 volumes (their counts summing to 268) for 15 (269).
    python3 reparse_index_dir_summary.py dir_corpus.jsonl > dir_corpus_summary.txt
"""
import json, sys
from collections import Counter

tot, vols, notread, n = {}, [], Counter(), 0
for ln in open(sys.argv[1], encoding="utf-8"):
    d = json.loads(ln)
    n += 1
    if "counters" not in d:
        notread[d.get("state", "not read")] += 1
        continue
    for k, v in d["counters"].items():
        c = tot.setdefault(k, Counter())
        c.update(v)
    z = sum(d["counters"].get("+0x08 zero, tag", {}).values())
    if z:
        vols.append((d["image"], d.get("version"), z))
print("== reparse index 0x540's rows with key +0x08 = 0 (%d images): volumes read %d; not read %s"
      % (n, n - sum(notread.values()), dict(notread)))
for k in sorted(tot):
    print("  %-52s %s" % (k, dict(tot[k])))
print("  volumes with +0x08-zero rows: %d (rows %d)" % (len(vols), sum(v[2] for v in vols)))
for img, ver, z in vols:
    print("     %s (%s) %d" % (img, ver, z))
