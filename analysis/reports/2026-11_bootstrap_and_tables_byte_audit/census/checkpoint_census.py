#!/usr/bin/env python3
"""Checkpoint record byte census (1.14.2 bootstrap audit, method step 3; master A.4, A.4a/b, D.1, D.2), raw (`rawwalk.py`
locates the volume and the superblock; no forefst). Every copy the superblock names (both slots), not only the chosen
one. Read-only; one image per run; one JSON line on stdout.

Per copy: every field 0x50..0xAB raw; the root offsets and the root references (+0x5C bytes each: LCN slots, checksum
header, digest, padding); the optional area (+0x88 / +0x8C) bytes; the self-descriptor (+0x58 / +0x5C); a map of the
cluster's bytes by what covers them (header, fixed part, offset table, references, optional area, self-descriptor) and
the non-zero bytes that nothing covers (the first 16 offsets, the count).
Predictions (master A.4 "Record validity", read twice there; each with its counterexamples):
  - `selfsum`: the self-checksum recomputed (D.2);
  - `hdr_clock_eq_body`: page header +0x10 == +0x60; `alloc_le_virtual`: +0x68 <= +0x60;
  - `version_eq_vbr`: (+0x54, +0x56) == the boot sector's (+0x28, +0x29); `echo`: +0x50 == minor << 16 | major, or 0;
  - `root_count`: 4 < +0x90 <= cluster / 4;
  - `offsets_in_record`: every root offset + +0x5C <= the cluster, 8-byte aligned, >= 4n + K for K = 0xA8 (26100.x)
    when flag 0x200, else the plain list's end;
  - `roots_verify`: each root reference's digest over the page it addresses (roots 7, 8, 12 physical; the others through
    the Container Table of the walk) -- per root, verified / not / not translated;
  - `ref_size_by_format`: +0x5C by the format the volume was created at (as SUPB+0x7C, E183) -- the distribution by
    format / upgrade, so the scope of the master's "0x68 (v3.4)" can be read off.

    python3 checkpoint_census.py IMAGE
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402

u16, u32, u64 = rawwalk.u16, rawwalk.u32, rawwalk.u64
img = sys.argv[1]
v = rawwalk.Volume(img)
out = {"image": img}
if v.ps is None or v.state and v.state.startswith(("no ReFS", "GPT without")):
    out["state"] = v.state
    print(json.dumps(out, sort_keys=True))
    sys.exit(0)
out.update({"cs": v.cs, "vbr_version": [v.vbr[0x28], v.vbr[0x29]], "vbr_flags": u32(v.vbr, 0x2C),
            "walk_state": v.state})
# the Container Table of the walk, for the virtual roots (built before the walk's first page); the relaxed pass where no
# copy's Container Table root verifies (rawwalk.py), said in `cmap_from`
out["cmap_from"] = "verified"
if not v.state:
    for _ in v.walk():
        break
if not v.cmap and (v.state or "").startswith("no Container Table row read"):
    v = rawwalk.Volume(img, relaxed=True)
    for _ in v.walk():
        break
    out["cmap_from"] = "relaxed (the Container Table's root read without its digest)" if v.cmap else "none"
copies = []
for slot, lcn in enumerate(getattr(v, "chkp_lcns", [])):
    c = v.cluster(lcn)
    r = {"slot": slot, "lcn": lcn, "read": len(c), "sig": c[:4].hex()}
    if len(c) < v.cs or c[:4] != b"CHKP":
        copies.append(r)
        continue
    so, sl = u32(c, 0x58), u32(c, 0x5C)
    n, flags, rsz = u32(c, 0x90), u32(c, 0x78), sl
    r.update({"fixed": c[0x50:0xAC].hex(), "hdr_clock": u64(c, 0x10), "vclock": u64(c, 0x60), "aclock": u64(c, 0x68),
              "flags": flags, "n": n, "ref_size": rsz, "self_off": so, "area": [u32(c, 0x88), u32(c, 0x8C)],
              "selfsum": rawwalk.self_checksum_ok(c, so, sl)})
    if flags & 0x200:
        tbl, tlen = u32(c, 0x94), u32(c, 0x98)
        offs = [u32(c, tbl + 4 * i) for i in range(n)] if tbl + 4 * n <= len(c) else []
        r["table"] = [tbl, tlen]
        K, base = 0xA8, 4 * n + 0xA8
    else:
        offs = [u32(c, 0x94 + 4 * i) for i in range(n)]
        tbl, tlen = 0x94, 4 * n
        base = 0x94 + 4 * n
    r["offsets"] = offs
    bad_off = [o for o in offs if o + rsz > len(c) or o % 8 or o < base]
    r["offsets_bad"] = bad_off
    refs = []
    for i, o in enumerate(offs):
        ref = c[o:o + rsz]
        d = {"i": i, "slots": [u64(ref, 8 * k) for k in range(4)], "hdr": ref[0x20:0x28].hex(),
             "pad_nonzero": sum(1 for x in ref[0x28 + u32(ref, 0x24):] if x)}
        physical = i in (7, 8, 12)
        if physical or v.cmap:
            held = len(v.unverified)
            got = v.read_ref(ref, physical, "slot%d/root%d" % (slot, i))
            d["verify"] = "verified" if got else (v.unverified[-1][1] if len(v.unverified) > held else "not verified")
            del v.unverified[held:]
        else:
            d["verify"] = "not translated (no Container Table read)"
        refs.append(d)
    r["refs"] = refs
    # the cluster's bytes by what covers them
    cover = bytearray(len(c))
    def mark(a, z):
        for x in range(max(0, a), min(len(c), z)):
            cover[x] = 1
    mark(0, 0xAC)
    mark(tbl, tbl + tlen)
    for o in offs:
        mark(o, o + rsz)
    mark(u32(c, 0x88), u32(c, 0x88) + u32(c, 0x8C))
    mark(so, so + sl)
    if flags & 0x400:
        mark(u32(c, 0x9C), u32(c, 0x9C) + u32(c, 0xA0))
    if flags & 0x2000:
        mark(u32(c, 0xA4), u32(c, 0xA4) + u32(c, 0xA8))
    loose = [x for x in range(len(c)) if not cover[x] and c[x]]
    r["uncovered_nonzero"] = len(loose)
    r["uncovered_first"] = loose[:16]
    r["area_bytes"] = c[u32(c, 0x88):u32(c, 0x88) + u32(c, 0x8C)].hex() if u32(c, 0x8C) <= 0x100 else None
    copies.append(r)
out["copies"] = copies
out["chosen_slot"] = getattr(v, "chkp_slot", None)
print(json.dumps(out, sort_keys=True))
