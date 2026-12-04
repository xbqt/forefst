#!/usr/bin/env python3
"""The Schema Table against the trees it describes (1.14.3 scope; the Schema Table's second reading, 2026-11-29: the
index header sits at root + 0x28 + u32[13], and the table-root checks compare root +0x10 with u32[9], root +0x0C with
u32[10]): for every root page rawwalk.py reaches (verified references), its descriptor's +0x00 against its schema's
u32[13] + 0x28, and its +0x0C / +0x10 against u32[10] / u32[9], the schema read from the same volume's Schema Table
(root 3). Read-only; one image; one JSON line.
    python3 schema_root_link_census.py IMAGE
"""
import collections, json, os, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402

u32 = rawwalk.u32
img = sys.argv[1]
out = {"image": img}
v = rawwalk.Volume(img)
if v.state:
    out["state"] = v.state
    print(json.dumps(out, sort_keys=True))
    sys.exit(0)
C = collections.defaultdict(collections.Counter)
schemas = None
roots = []
for pg, how in v.walk():
    if pg.parent is None and pg.data[:4] == b"MSB+":
        roots.append((how, pg.data[0x50:0x78]))
    if schemas is None and v.cmap:
        schemas = {}
        for p in v.tree(v.root_refs[3], False, 3, "root3", {}):
            if p.data[:4] != b"MSB+":
                continue
            t, nt, offs = v.node(p.data)
            if nt:
                continue
            for ro in offs:
                rr = v.row(p.data, ro)
                if rr and len(rr[1]) >= 0x50:
                    schemas[u32(rr[0], 0)] = struct.unpack_from("<20I", rr[1])
for how, desc in roots:
    sid = u32(desc, 0xC)
    w = (schemas or {}).get(sid)
    if w is None:
        C["root's schema not in the Schema Table"]["0x%x" % sid] += 1
        continue
    C["desc +0x00 == u32[13] + 0x28"][u32(desc, 0) == w[13] + 0x28] += 1
    C["desc +0x0C == u32[10]"][u32(desc, 0xC) == w[10]] += 1
    C["desc +0x10 == u32[9]"][u32(desc, 0x10) == w[9]] += 1
    if u32(desc, 0) != w[13] + 0x28:
        C["mismatch (schema, +0x00, u32[13])"]["0x%x 0x%x 0x%x" % (sid, u32(desc, 0), w[13])] += 1
out.update({"version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]), "roots": len(roots),
            "counters": {k: {str(a): b for a, b in c.most_common(20)} for k, c in C.items()}})
print(json.dumps(out, sort_keys=True))
