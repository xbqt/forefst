#!/usr/bin/env python3
"""The read map's watch for the reparse index (1.14.3 scope; written 2026-11-29): the file offsets and lengths of the
first and the last row of the first leaf page with rows of OID 0x540 and of 0x541, as `tool_readmap.py` takes them
(NAME@OFFSET+LENGTH, comma-separated). Raw, rawwalk.py, verified references. Read-only; one image.
    python3 reparse_index_watch.py IMAGE
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402
from object_table_census_lib import container_map  # noqa: E402

u32, u64 = rawwalk.u32, rawwalk.u64
v = rawwalk.Volume(sys.argv[1])
container_map(v)
ot = {u64(k, 8): val for _pg, (k, val, fl) in v.leaf_rows(list(v.tree(v.root_refs[0], False, 0, "root0", {}))) if len(k) >= 16}
out = []
for oid in (0x540, 0x541):
    for pg in v.tree(ot[oid][0x20:], False, "0x%x" % oid, "oid0x%x" % oid, {}):
        d = pg.data
        if d[:4] != b"MSB+":
            continue
        thoff, ntype, offs = v.node(d)
        if ntype or not offs:
            continue
        for tag, ro in (("first", offs[0]), ("last", offs[-1])):
            fo = v.ps + pg.plcns[ro // v.cs] * v.cs + ro % v.cs
            out.append("r%x_%s@0x%x+0x%x" % (oid, tag, fo, u32(d, ro)))
        break
print(",".join(out))
