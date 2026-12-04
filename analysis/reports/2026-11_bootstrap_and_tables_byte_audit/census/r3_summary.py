#!/usr/bin/env python3
"""R3 (the auditor's round 2b): the embedded figures the decision items cite, restated by live class
(`embedded_live.py`), from the two classed corpus runs:
    python3 r3_summary.py embedded/r3_node_corpus.jsonl embedded_child/r3_child_corpus.jsonl > embedded_child/r3_summary.txt
Per population (the 120 verified volumes; the 4 relaxed captures apart): the embedded nodes (974,471 before) by class;
schemas 0x1A0 / 0x200 with bit 0x4; bit 0x8 nodes and the key-base test; the keyed entries (356,924 before); the
embedded inner nodes (2,627) and those with pages below (2,615); the pages below (2,655) and their +0x48 (2,649 / 6);
the bit 0x8 pages below and their keyed entries (45, 2,343); the nodes on pages below with bit 0x8 (139, 7,825); the
embedded roots' last entry (4.7: 0 on 528, 0xFFFF on 2,099); the descriptor counts (5.1); the zero-digest references.
The node census's total is checked against the sum over the classes here; the other old totals are printed beside
the classed ones for the reader to compare.
"""
import collections, json, sys

node_rows = [json.loads(l) for l in open(sys.argv[1])]
child_rows = [json.loads(l) for l in open(sys.argv[2])]


def pop_of(j):
    return j.get("population", "").split(" ")[0]


for pop in ("verified", "relaxed"):
    print("=" * 100)
    nj = [j for j in node_rows if "state" not in j and pop_of(j) == pop]
    cj = [j for j in child_rows if "state" not in j and pop_of(j) == pop]
    print("== %s: %d volumes (node census), %d (child census)" % (pop, len(nj), len(cj)))
    # node census
    PL, P, RL, R = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
    for j in nj:
        PL.update(j.get("nodes_by_live_class", {})); P.update(j["nodes_by_class"])
        RL.update(j.get("entries_by_live_class", {})); R.update(j["entries"])
    tot = collections.Counter(); b4 = collections.Counter(); b8 = collections.Counter(); b8ok = collections.Counter()
    keyed = collections.Counter(); keyed_ok = collections.Counter()
    for k, n in PL.items():
        cls, rest = k.split(" | ", 1)
        if rest.startswith("schema"):
            tot[cls] += n
            if "| bit 0x4 1" in rest and (rest.startswith("schema 0x1a0") or rest.startswith("schema 0x200")):
                b4[cls + " | " + rest.split(" | ")[0]] += n
            if "| bit 0x8 1" in rest:
                b8[cls] += n
        elif rest.startswith("bit 0x8 nodes"):
            b8ok[cls + " | " + rest] += n
    for k, n in RL.items():                      # the entries of bit-0x8 nodes but an inner node's last (the keyed ones)
        cls, rest = k.split(" | ", 1)
        if rest.startswith("bit 0x8 1 |") and "inner node, last entry" not in rest:
            keyed[cls] += n
    old_tot = sum(n for k, n in P.items() if k.startswith("schema"))
    print("-- embedded nodes (node census): %d in all (old total %d; equal %s)" % (sum(tot.values()), old_tot, sum(tot.values()) == old_tot))
    for c, n in tot.most_common():
        print("   %-50s %d" % (c, n))
    print("-- schemas 0x1A0 / 0x200 nodes with bit 0x4, by class")
    for c, n in sorted(b4.items()):
        print("   %-60s %d" % (c, n))
    print("-- nodes with bit 0x8, by class: %s; the key-base test: %s" % (dict(b8), dict(b8ok)))
    print("-- keyed entries (bit 0x8 nodes, an inner node's last entry left out), by class: %s (the test's outcome: the child-census lines below)" % dict(keyed))
    # child census
    C = collections.defaultdict(collections.Counter)
    for j in cj:
        for k, v in j.get("counters", {}).items():
            for a, b in v.items():
                C[k][a] += b
    def show(k):
        print("-- %s: %s" % (k, dict(sorted(C[k].items()))))
    print("-- embedded inner nodes (old %s)" % dict(C["embedded inner nodes"]))
    show("embedded inner nodes, by live class")
    show("embedded inner nodes with pages below, by live class")
    print("-- pages below (old %s)" % dict(C["pages below an embedded inner node"]))
    show("pages below an embedded inner node, by the node's live class")
    show("table_eq_oid, by the node's live class")
    show("child references with an all-zero digest, by the node's live class")
    show("desc +0x18 = the pages below, by live class")
    show("desc +0x20 = the rows on the leaf pages, by live class")
    for d in (0, 1, 2):
        if C["embedded nodes, by live class (depth %d)" % d]:
            show("embedded nodes, by live class (depth %d)" % d)
    # bit 0x8 on pages below and on nodes in their rows, by class (keybase kinds "[class] ...")
    kb = collections.Counter()
    for k, v in C.items():
        if k.startswith("[") and ("bit 0x8, (entry >> 16) + (+0x18) == key" in k or "bit 0x8 node, every test holds" in k):
            for a, b in v.items():
                kb["%s = %s" % (k, a)] += b
    print("-- the key-base tests in the child census, by class")
    for k, n in sorted(kb.items()):
        print("   %-110s %d" % (k, n))
    print("-- 4.7: the embedded inner nodes' last entry, by live class | version | schema | bit 0x4 | depth | value")
    agg = collections.Counter()
    for a, b in C["embedded inner node: last entry, by live class | version | schema | bit 0x4 | depth"].items():
        parts = a.split(" | ")
        agg["%s | %s" % (parts[0], parts[-1])] += b
    for a, b in sorted(agg.items()):
        print("   %-60s %d" % (a, b))
    for a, b in sorted(C["embedded inner node: last entry, by live class | version | schema | bit 0x4 | depth"].items()):
        print("      %-90s %d" % (a, b))
print("== no ReFS volume read: %d" % sum(1 for j in node_rows if "state" in j))
