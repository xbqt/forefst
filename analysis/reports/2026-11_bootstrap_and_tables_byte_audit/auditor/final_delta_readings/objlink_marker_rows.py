#!/usr/bin/env python3
"""The type-0x38 sub-record rows that carry an instance marker (the review's C6: 30 on the three volumes upgraded from
3.4), and, for comparison, the marker-less 3.4 rows of the same records: key and value bytes, the record they sit in.
Read-only; one image per run.   python3 objlink_marker_rows.py IMAGE"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.argv = [sys.argv[0], sys.argv[1]]
import importlib.util
spec = importlib.util.spec_from_file_location("sc", os.path.join(HERE, "subrecord_census.py"))   # the published copy sits beside it
src = open(spec.origin).read().split("out = {\"image\": img")[0]
g = {"__file__": spec.origin, "__name__": "sc"}
exec(compile(src, spec.origin, "exec"), g)
rawwalk, u16, u32, u64 = g["rawwalk"], g["u16"], g["u32"], g["u64"]
v = rawwalk.Volume(sys.argv[1])
shown = 0
for pg, how in v.walk():
    d = pg.data
    if d[:4] != b"MSB+":
        continue
    thoff, ntype, offs = v.node(d)
    if ntype:
        continue
    for ro in offs:
        rr = v.row(d, ro)
        if rr is None or len(rr[0]) < 4:
            continue
        key, val, fl = rr
        if u16(key, 0) not in (0x10, 0x40, 0x30) or len(val) < 0x80:
            continue
        d0 = u32(val, 0)
        if d0 < 0x80 or d0 + 0x28 > len(val) or val[d0 + 0x0C]:
            continue
        node, ist, cnt = d0, u32(val, d0 + 0x10), u32(val, d0 + 0x14)
        for j in range(cnt):
            p = node + ist + 4 * j
            if p + 4 > len(val):
                break
            r2 = rawwalk.Volume.row(val, node + u16(val, p))
            if r2 is None or len(r2[0]) < 0x0C:
                continue
            k2, v2, f2 = r2
            w8 = u32(k2, 8)
            if w8 in (0x80000001, 0x80000002) and len(k2) >= 0x10 and u32(k2, 0x0C) & 0xFFFF == 0x38:
                shown += 1
                print("%s plcn 0x%x row +0x%x key0x%x: KEY %d bytes %s | VALUE %d bytes %s" % (
                    how, pg.plcns[0], ro, u16(key, 0), len(k2), k2.hex(), len(v2), v2[:0x80].hex()))
print("rows:", shown)
