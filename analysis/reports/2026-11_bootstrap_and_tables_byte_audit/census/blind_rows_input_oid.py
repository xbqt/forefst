#!/usr/bin/env python3
"""A blind input for a table audit (method section 7), as `blind_rows_input.py` but for a table reached through the
Object Table (root 0) by its object id: rows of that table's B+-tree, each row WHOLE as stored in its leaf page (row
header, key, value), and each volume's cluster size -- unlabelled. Rows per volume by random.Random(SEED). Written
2026-11-29 for the reparse index (OID 0x540). Read-only. Run from the image root.
    python3 blind_rows_input_oid.py OID PER_VOLUME SEED OUT IMAGE [IMAGE ...]
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402
from object_table_census_lib import container_map  # noqa: E402

oid, per, seed, outp, imgs = int(sys.argv[1], 16), int(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5:]
u64 = rawwalk.u64
R = random.Random(seed)
out = ["# Blind input (1.14.3 audit): rows of one B+-tree (the table of object id 0x%x) on %d volumes, each row whole" % (oid, len(imgs)),
       "# as stored in its leaf page, from the row's offset 0 to its end. For each volume: its cluster size. Nothing else.", ""]
log, n = [], 0
for vi, img in enumerate(imgs, 1):
    v = rawwalk.Volume(img)
    container_map(v)
    ot = {u64(k, 8): val for _pg, (k, val, fl) in v.leaf_rows(list(v.tree(v.root_refs[0], False, 0, "root0", {}))) if len(k) >= 16}
    rows = []
    for pg in v.tree(ot[oid][0x20:], False, "0x%x" % oid, "oid0x%x" % oid, {}):
        if pg.data[:4] != b"MSB+":
            continue
        thoff, ntype, offs = v.node(pg.data)
        if ntype == 0:
            rows += [pg.data[ro:ro + rawwalk.u32(pg.data, ro)] for ro in offs]
    out.append("## volume %d: cluster size %d bytes" % (vi, v.cs))
    for raw in R.sample(rows, min(per, len(rows))):
        n += 1
        out.append("### row %d (volume %d): %d bytes" % (n, vi, len(raw)))
        out += ["   %04x: %s" % (o, raw[o:o + 16].hex(" ")) for o in range(0, len(raw), 16)]
        log.append("row %d: %s, %d bytes, key %s" % (n, img.split("/")[-1], len(raw), raw[0x10:0x28].hex()))
    out.append("")
open(outp, "w").write("\n".join(out) + "\n")
print("\n".join(log))
