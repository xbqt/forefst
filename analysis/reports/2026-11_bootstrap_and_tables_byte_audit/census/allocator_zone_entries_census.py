#!/usr/bin/env python3
"""The Medium allocator summary's entries (root 1's root page +0x78, bytes 0x38-0x19F: 20 slots of 18 bytes {u64 start,
u64 length, u16 packed}; PersistToMaaSummary 26100.9818 :209061-209066), with the packed u16 split as the store builds
it: ((a & 7) << 5 | b & 0x1f) << 3 | c & 7, so a = bits 8-10, b = bits 3-7, c = bits 0-2. The auditor's request R4 for
item A4. Lists every non-zero slot, in slot order, and the volume's cluster count N. rawwalk.py (verified references;
the relaxed pass where no Container Table copy verifies). Read-only; one image; one JSON line.
    python3 allocator_zone_entries_census.py IMAGE
"""
import json, os, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402
from object_table_census_lib import container_map  # noqa: E402

img = sys.argv[1]
out = {"image": img, "population": "verified"}
v = rawwalk.Volume(img)
if v.state:
    out["state"] = v.state
    print(json.dumps(out, sort_keys=True))
    sys.exit(0)
if not container_map(v):
    v = rawwalk.Volume(img, relaxed=True)
    out["population"] = "relaxed (the Container Table's root page read without its digest)"
    if not container_map(v):
        out["state"] = "no Container Table row read"
        print(json.dumps(out, sort_keys=True))
        sys.exit(0)
pages = list(v.tree(v.root_refs[1], False, 1, "root1", {}))
roots = [pg for pg in pages if pg.parent is None]
if not roots:
    out["state"] = "root 1 not read"
    print(json.dumps(out, sort_keys=True))
    sys.exit(0)
s = roots[0].data[0x78:0x78 + 0x1A0]
ents = []
for i in range(20):
    st, ln, pk = struct.unpack_from("<QQH", s, 0x38 + 18 * i)
    if st or ln or pk:
        ents.append({"slot": i, "start": "0x%x" % st, "length": "0x%x" % ln, "end": "0x%x" % (st + ln),
                     "packed": "0x%x" % pk, "a": (pk >> 8) & 7, "b": (pk >> 3) & 0x1F, "c": pk & 7,
                     "high bits 11-15": pk >> 11})
out.update({"version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]), "cluster": v.cs, "N": "0x%x" % v.N, "entries": ents})
print(json.dumps(out, sort_keys=True))
