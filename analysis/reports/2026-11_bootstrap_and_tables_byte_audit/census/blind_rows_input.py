#!/usr/bin/env python3
"""A blind input for a table audit (method section 7): rows of the tree at one checkpoint root, each row WHOLE as stored
in its leaf page (row header, key, value), and each volume's cluster size -- unlabelled. Rows per volume by
random.Random(SEED). Read-only. Run from the image root.
    python3 blind_rows_input.py ROOT PER_VOLUME SEED OUT IMAGE [IMAGE ...]
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402
from object_table_census_lib import container_map  # noqa: E402

root, per, seed, outp, imgs = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5:]
R = random.Random(seed)
out = ["# Blind input (1.14.3 audit): rows of one B+-tree (the tree at checkpoint root %d) on %d volumes, each row whole" % (root, len(imgs)),
       "# as stored in its leaf page, from the row's offset 0 to its end. For each volume: its cluster size. Nothing else.", ""]
log, n = [], 0
for vi, img in enumerate(imgs, 1):
    v = rawwalk.Volume(img)
    container_map(v)
    rows = []
    for pg in v.tree(v.root_refs[root], root in (7, 8, 12), root, "root%d" % root, {}):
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
        log.append("row %d: %s, %d bytes, key %s" % (n, img.split("/")[-1], len(raw), raw[0x10:0x20].hex()))
    out.append("")
open(outp, "w").write("\n".join(out) + "\n")
print("\n".join(log))
