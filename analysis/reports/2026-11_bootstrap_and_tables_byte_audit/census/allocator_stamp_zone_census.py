#!/usr/bin/env python3
"""Two allocator readings tested on the disk (1.14.3 scope; master B.2 / B.2b; the second reading of 2026-11-29):
(1) on 17134, row +0x16 is a 16-bit stamp of (the checkpoint's +0x60) + 1 (refs_win10.decomp.c :108123-108130) -- on a
volume still at 3.4 every row's +0x16 should be <= (the chosen checkpoint's +0x60 + 1) mod 0x10000; (2) the Medium
summary's bytes 0x38-0x19F are an allocation-zone table of 18-byte entries {u64 start, u64 length, u16 packed}, sorted
by start, at most 20 (PersistToMaaSummary, 26100.9818 refs.decomp.c :209044-209078) -- entries counted, the first
start, the order, the bounds. Raw, rawwalk.py (verified references; the relaxed pass where no Container Table copy
verifies). Read-only; one image; one JSON line.
    python3 allocator_stamp_zone_census.py IMAGE
"""
import collections, json, os, struct, sys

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
C = collections.defaultdict(collections.Counter)
vclock = u64(v.chkp, 0x60)
ver = (v.vbr[0x28], v.vbr[0x29])
for ri in (1, 2, 12):
    pages = list(v.tree(v.root_refs[ri], ri == 12, ri, "root%d" % ri, {}))
    for pg, (k, val, fl) in v.leaf_rows(pages):
        if len(val) < 0x18:
            continue
        hint, fmt = u16(val, 0x16), val[0x15]
        if ver == (3, 4):
            C["3.4 volume, root %d: +0x16 <= vclock + 1" % ri][hint <= ((vclock + 1) % 0x10000)] += 1
            C["3.4 volume: vclock + 1 - +0x16"][min(((vclock + 1) % 0x10000) - hint, 99)] += 1
    if ri == 1:
        roots = [pg for pg in pages if pg.parent is None]
        if roots:
            s = roots[0].data[0x78:0x78 + 0x1A0]
            ents = []
            for i in range(20):
                o = 0x38 + 18 * i
                st, ln, pk = struct.unpack_from("<QQH", s, o)
                if st or ln or pk:
                    ents.append((st, ln, pk))
            C["zones (entries)"][len(ents)] += 1
            if ents:
                C["first zone start"]["0x%x" % ents[0][0]] += 1
                C["zones sorted by start"][[e[0] for e in ents] == sorted(e[0] for e in ents)] += 1
                C["zones inside the volume"][all(e[0] + e[1] <= v.N for e in ents)] += 1
                C["zones contiguous"][all(a[0] + a[1] == b[0] for a, b in zip(ents, ents[1:]))] += 1
                C["zones cover the volume"][ents[-1][0] + ents[-1][1] == v.N] += 1
                for e in ents:
                    C["packed u16"]["0x%x" % e[2]] += 1
            C["bytes past the 20 entries (0x1A0) non-zero"][any(s[0x38 + 18 * 20:])] += 1
out.update({"version": "%d.%d" % ver, "vclock": vclock, "N": v.N,
            "counters": {k: {str(a): b for a, b in c.most_common(30)} for k, c in C.items()}})
print(json.dumps(out, sort_keys=True))
