#!/usr/bin/env python3
"""The auditor's request R3: for a run of 4 KiB log blocks of a volume's MLog data area, how many lie in holes of the
image file (SEEK_DATA / SEEK_HOLE) and how many are stored, all zero or not. Block i is at the partition's start +
AREA_LCN * cluster + i * 0x1000 (the data area as f7_census/f7_gap_census.py takes it from the tool's
mlog_data_range; for win11refs2tmillionsofactions: LCN 0x8000). The partition and the cluster size from rawwalk.py.
Read-only; one image; one JSON line.
    python3 log_block_holes.py IMAGE AREA_LCN FIRST_BLOCK LAST_BLOCK      (blocks inclusive, e.g. 0x8000 0x31c1 0xa0b4)
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402

img, area, first, last = sys.argv[1], int(sys.argv[2], 0), int(sys.argv[3], 0), int(sys.argv[4], 0)
v = rawwalk.Volume(img)
out = {"image": img, "area_lcn": hex(area), "first": hex(first), "last": hex(last), "blocks": last - first + 1}
if v.ps is None:
    out["state"] = v.how
    print(json.dumps(out, sort_keys=True))
    sys.exit(0)
fd = os.open(img, os.O_RDONLY)
base = v.ps + area * v.cs
lo, hi = base + first * 0x1000, base + (last + 1) * 0x1000
out.update({"partition": hex(v.ps), "cluster": v.cs, "range_bytes": [hex(lo), hex(hi)]})
# the data extents of the file that meet [lo, hi)
ext = []
pos = lo
while pos < hi:
    try:
        d = os.lseek(fd, pos, os.SEEK_DATA)
    except OSError:          # no data after pos
        break
    if d >= hi:
        break
    h = min(os.lseek(fd, d, os.SEEK_HOLE), hi)
    ext.append((d, h))
    pos = h
hole = zero = nonzero = partial = 0
first_nonzero = None
for b in range(first, last + 1):
    a, e = base + b * 0x1000, base + (b + 1) * 0x1000
    stored = sum(max(0, min(e, h) - max(a, d)) for d, h in ext)
    if stored == 0:
        hole += 1
        continue
    if stored < 0x1000:
        partial += 1
    data = os.pread(fd, 0x1000, a)
    if data.count(0) == len(data):
        zero += 1
    else:
        nonzero += 1
        first_nonzero = first_nonzero or hex(b)
os.close(fd)
out.update({"in a hole of the image file": hole, "stored, all zero": zero, "stored, not all zero": nonzero,
            "partly in a hole (counted by content)": partial, "first stored non-zero block": first_nonzero,
            "data extents meeting the range": [[hex(d), hex(h)] for d, h in ext[:20]], "data extents": len(ext)})
print(json.dumps(out, sort_keys=True))
