#!/usr/bin/env python3
"""Summary of node_keybase_census.py output (one JSON line per image): by population (verified / relaxed) and by the
boot sector's version, the driver's key-base test on pages with node +0x0D bit 0x8, what the pages without it hold,
and every listed example with its image.
    python3 node_keybase_summary.py keybase_corpus.jsonl > keybase_corpus_summary.txt
"""
import collections, json, sys

rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
pops = collections.defaultdict(list)
state = []
for j in rows:
    if "state" in j:
        state.append((j["image"], j["state"]))
    else:
        pops[j["population"].split(" ")[0]].append(j)
for pop, js in sorted(pops.items(), key=lambda x: x[0] != "verified"):
    P, R = collections.Counter(), collections.Counter()
    for j in js:
        P.update(j["pages_by_class"])
        R.update(j["rows"])
    print("== %s: %d volumes, %d pages" % (pop, len(js), sum(j["pages"] for j in js)))
    print("-- pages (not split by schema)")
    for k, v in sorted(P.items()):
        if not k.startswith("schema"):
            print("  %-100s %d" % (k, v))
    print("-- pages by schema, bit 0x4, bit 0x8, level, +0x18 (the classes with bit 0x4 or bit 0x8 or +0x18 non-zero)")
    for k, v in sorted(P.items()):
        if k.startswith("schema") and ("bit 0x4 1" in k or "bit 0x8 1" in k or "non-zero" in k):
            print("  %-100s %d" % (k, v))
    print("-- schemas whose pages carry neither bit 0x4 nor bit 0x8 and +0x18 zero: %d pages" % sum(
        v for k, v in P.items() if k.startswith("schema") and "bit 0x4 0 | bit 0x8 0" in k and "+0x18 zero" in k))
    print("-- rows")
    for k, v in sorted(R.items()):
        print("  %-100s %d" % (k, v))
    print("-- by boot-sector version: volumes | pages with bit 0x8 | keyed rows tested | relation holds | inner last "
          "entries 0xFFFF / tested | pages with bit 0x4 | pages with bit 0x4, no bit 0x8, +0x18 non-zero")
    by = collections.defaultdict(collections.Counter)
    for j in js:
        b, p, r = by[j["version"]], j["pages_by_class"], j["rows"]
        b["vol"] += 1
        b["b8"] += p.get("bit 0x8 pages: every test holds", 0) + p.get("bit 0x8 pages: a test FAILS", 0)
        b["keyed"] += r.get("bit 0x8: (entry >> 16) + (+0x18) == key", 0) + r.get("bit 0x8: (entry >> 16) + (+0x18) != key", 0)
        b["held"] += r.get("bit 0x8: (entry >> 16) + (+0x18) == key", 0)
        b["last_ok"] += r.get("bit 0x8 inner: last entry upper u16 0xFFFF", 0)
        b["last"] += r.get("bit 0x8 inner: last entry upper u16 0xFFFF", 0) + r.get("bit 0x8 inner: last entry upper u16 NOT 0xFFFF", 0)
        b["b4"] += sum(v for k, v in p.items() if k.startswith("schema") and "bit 0x4 1" in k)
        b["x18alone"] += sum(v for k, v in p.items() if k.startswith("schema") and "bit 0x4 1 | bit 0x8 0" in k and "non-zero" in k)
    for ver, b in sorted(by.items()):
        print("  %-6s %4d | %6d | %7d | %7d | %4d / %4d | %6d | %d" % (
            ver, b["vol"], b["b8"], b["keyed"], b["held"], b["last_ok"], b["last"], b["b4"], b["x18alone"]))
    print("-- by boot-sector version: the upper u16 of the last entry of inner nodes (rows), on pages without bit 0x8")
    lv = collections.defaultdict(collections.Counter)
    for j in js:
        for k, n in j["rows"].items():
            if "inner node, last entry" in k:
                lv[j["version"]][k.split("| ", 1)[1]] += n
    for ver, c in sorted(lv.items()):
        print("  %-6s %s" % (ver, "; ".join("%s: %d" % kv for kv in sorted(c.items()))))
    print("-- examples, by kind (image: example)")
    E = collections.defaultdict(list)
    for j in js:
        name = j["image"].split("/disks/")[-1]
        for k, xs in j.get("examples", {}).items():
            E[k] += ["%s (%s): %s" % (name, j["version"], x) for x in xs]
    for k in sorted(E):
        print("  [%s] %d listed" % (k, len(E[k])))
        for x in E[k]:
            print("    " + x)
print("== no ReFS volume read: %d" % len(state))
for im, st in state:
    print("  %s: %s" % (im.split("/disks/")[-1], st))
