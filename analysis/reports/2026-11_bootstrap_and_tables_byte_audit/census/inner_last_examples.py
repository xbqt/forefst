#!/usr/bin/env python3
"""Item 4.7's example: on one image, the inner pages without node bit 0x8, by (how reached, schema, the last key-index
entry's upper u16), with the first page of each class shown (plcn, the last entry, the last row's header). rawwalk.py,
verified references. Read-only; one image; text.
    python3 inner_last_examples.py IMAGE"""
import collections, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402

u16, u32, u64 = rawwalk.u16, rawwalk.u32, rawwalk.u64
v = rawwalk.Volume(sys.argv[1])
if v.state:
    sys.exit(v.state)
C = collections.Counter()
first = {}
schema_of = {}
for pg, how in v.walk():
    d = pg.data
    if d[:4] != b"MSB+":
        continue
    if pg.parent is None:
        schema_of[how] = u32(d, 0x5C)
    t = 0x50 + u32(d, 0x50)
    level, fb, count, ist = d[t + 0xC], d[t + 0xD], u32(d, t + 0x14), u32(d, t + 0x10)
    if level == 0 or fb & 8 or count == 0:
        continue
    e = u32(d, t + ist + 4 * (count - 1))
    ro = t + (e & 0xFFFF)
    h = e >> 16
    k = (how.split(" ")[0] if how.startswith("object") else how, "0x%x" % schema_of.get(how, 0),
         "0xFFFF" if h == 0xFFFF else "0" if h == 0 else "other")
    C[k] += 1
    if k not in first:
        first[k] = "plcn 0x%x level %d +0x0D 0x%x rows %d last entry 0x%08x; last row: size %d key off 0x%x len %d flags 0x%x value off 0x%x len %d" % (
            pg.plcns[0], level, fb, count, e, u32(d, ro), u16(d, ro + 4), u16(d, ro + 6), u16(d, ro + 8), u16(d, ro + 0xA), u16(d, ro + 0xC))
print(sys.argv[1].split("/disks/")[-1], "version %d.%d" % (v.vbr[0x28], v.vbr[0x29]))
for k, n in sorted(C.items()):
    print("  %-40s %5d   e.g. %s" % (" | ".join(k), n, first[k]))
