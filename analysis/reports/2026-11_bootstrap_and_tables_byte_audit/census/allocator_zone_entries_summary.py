#!/usr/bin/env python3
"""Summary of allocator_zone_entries_census.py output: the forms of the Medium allocator summary's entries ((a, b, c) of
each entry in slot order) by population, every (a, b, c, bits 11-15), the volumes whose entries do not run from 0 to
the volume's end in start order, the volumes with four entries in full, and one volume of each two-entry form.
    python3 allocator_zone_entries_summary.py zone_entries_corpus.jsonl > zone_entries_corpus_summary.txt
"""
import collections, json, sys

rows = [json.loads(l) for l in open(sys.argv[1])]
shape = collections.Counter(); abc = collections.Counter(); bad = []; four = []; st = []
for j in rows:
    if "state" in j:
        st.append((j["image"].split("/disks/")[-1], j["state"])); continue
    e = j["entries"]; nm = j["image"].split("/disks/")[-1]
    sig = tuple((x["a"], x["b"], x["c"]) for x in e)
    shape[(j["population"].split(" ")[0], len(e), sig)] += 1
    for x in e:
        abc[(x["a"], x["b"], x["c"], x["high bits 11-15"])] += 1
    N = int(j["N"], 16)
    starts = [int(x["start"], 16) for x in e]; ends = [int(x["end"], 16) for x in e]
    if len(e) == 4:
        four.append((nm, j["version"], j["population"][:8], j["N"],
                     [(x["start"], x["length"], x["packed"], (x["a"], x["b"], x["c"])) for x in e]))
    if not e or starts[0] != 0 or max(ends) != N or starts != sorted(starts):
        bad.append((nm, j["N"], [(x["start"], x["end"]) for x in e]))
print("== the Medium allocator summary entries, %d images (allocator_zone_entries_census.py)" % len(rows))
print("-- shapes: (population, entries, the (a, b, c) of each entry in slot order): volumes")
for k, n in sorted(shape.items(), key=str):
    print("  ", k, n)
print("-- (a, b, c, bits 11-15) over all entries:", dict(sorted(abc.items())))
print("-- volumes whose entries do not start at 0, end at the volume end, or are not sorted by start:", len(bad))
for b in bad:
    print("  ", b)
print("-- the volumes with four entries (%d):" % len(four))
for f in four:
    print("  ", f)
two = [(j["image"].split("/disks/")[-1], j["version"], j["N"], [(x["start"], x["length"], x["packed"]) for x in j["entries"]])
       for j in rows if "state" not in j and len(j["entries"]) == 2]
print("-- two volumes with two entries, as asked (the first two in list order of each shape):")
seen = set()
for t in two:
    s = tuple(p for _, _, p in t[3])
    if s in seen:
        continue
    seen.add(s); print("  ", t)
print("-- not read: %d" % len(st))
for s in st:
    print("  ", s)
