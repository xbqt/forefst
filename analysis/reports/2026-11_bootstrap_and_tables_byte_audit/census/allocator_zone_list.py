#!/usr/bin/env python3
"""List the Medium allocator summary's allocation zones (bytes 0x38-0x19F: 18-byte entries {u64 start, u64 length, u16
packed}; PersistToMaaSummary) of one image, as allocator_stamp_zone_census.py reads them. Written 2026-11-29 for the
review of DECISIONS_TABLES.md (A4's example). Read-only; one image; one JSON line.
    python3 allocator_zone_list.py IMAGE
"""
import json, os, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402
from object_table_census_lib import container_map  # noqa: E402

img = sys.argv[1]
out = {"image": img, "population": "verified"}
v = rawwalk.Volume(img)
if v.state or not container_map(v):
    out["state"] = v.state or "no verified Container Table row read"
    print(json.dumps(out, sort_keys=True))
    sys.exit(0)
pages = list(v.tree(v.root_refs[1], False, 1, "root1", {}))
roots = [pg for pg in pages if pg.parent is None]
s = roots[0].data[0x78:0x78 + 0x1A0]
ents = []
for i in range(20):
    st, ln, pk = struct.unpack_from("<QQH", s, 0x38 + 18 * i)
    if st or ln or pk:
        ents.append("start 0x%x length 0x%x end 0x%x packed 0x%x" % (st, ln, st + ln, pk))
out.update({"N": "0x%x" % v.N, "zones": ents})
print(json.dumps(out, sort_keys=True))
