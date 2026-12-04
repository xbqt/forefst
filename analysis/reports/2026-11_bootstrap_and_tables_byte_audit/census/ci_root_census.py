#!/usr/bin/env python3
"""The Container Index's root page (root 10; 1.14.2 round-2 completion; predictions CI-P1..P4 in
`../audit_container_index/WORKING.md`, written before the run): the page header's +0x40 / +0x48, the descriptor's schema
(+0x0C), +0x18 and +0x20, the node's kind (+0x0C), count (+0x14) and row array, as rawwalk.py reaches the page (raw;
verified references; the relaxed pass where no Container Table copy verifies). Read-only; one image; one JSON line.
    python3 ci_root_census.py IMAGE
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402
from object_table_census_lib import container_map  # noqa: E402

u16, u32, u64 = rawwalk.u16, rawwalk.u32, rawwalk.u64
img = sys.argv[1]
out = {"image": img, "population": "verified"}
v = rawwalk.Volume(img)
if v.state:
    out["state"] = v.state
    print(json.dumps(out, sort_keys=True))
    sys.exit(0)
if not container_map(v):
    v = rawwalk.Volume(img, relaxed=True)
    out["population"] = "relaxed"
    if not container_map(v):
        out["state"] = "no Container Table row read"
        print(json.dumps(out, sort_keys=True))
        sys.exit(0)
pages = list(v.tree(v.root_refs[10], False, 10, "root10", {}))
out["version"] = "%d.%d" % (v.vbr[0x28], v.vbr[0x29])
out["pages"] = len(pages)
if pages:
    d = pages[0].data
    thoff, kind, rows = v.node(d)
    f = {"page+0x40": u64(d, 0x40), "page+0x48": u64(d, 0x48), "desc+0x0C schema": u32(d, 0x50 + 0x0C),
         "desc+0x18": u64(d, 0x50 + 0x18), "desc+0x20": u64(d, 0x50 + 0x20), "node kind": kind,
         "node count +0x14": u32(d, thoff + 0x14), "row array entries": len(rows)}
    out["fields"] = {k: (hex(x) if isinstance(x, int) else x) for k, x in f.items()}
    miss = []
    if f["page+0x48"] != 0xE or f["page+0x40"] != 0:
        miss.append("CI-P1")
    if f["desc+0x0C schema"] != 0xE100:
        miss.append("CI-P2")
    if len(pages) != 1 or f["desc+0x18"] != 0 or kind != 0 or f["node count +0x14"] != 0 or rows:
        miss.append("CI-P3")
    if f["desc+0x20"] != 0:
        miss.append("CI-P4")
    out["counterexamples"] = miss
print(json.dumps(out, sort_keys=True))
