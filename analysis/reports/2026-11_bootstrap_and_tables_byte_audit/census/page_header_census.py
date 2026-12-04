#!/usr/bin/env python3
"""Common page header byte census (1.14.2 bootstrap audit, BOOTSTRAP_AUDIT_METHOD.md step 3; master A.2), over the pages
`rawwalk.py` reaches from raw bytes: the trees of the checkpoint's 13 roots and of every object the Object Table lists,
each page reached by a reference whose digest verifies (population stated in rawwalk.py; each page once). Plus the
volume's superblock copy and checkpoint copies read by the walker. Read-only; one image per run; one JSON line.

Per field, the full value distribution (a Counter), and the predictions, each with its counterexamples (the first 20,
and the count):
  - `slots_eq_ref`: +0x20..+0x3F equal the LCN slots of the reference that reached the page (virtual through the
    Container Table, physical for roots 7, 8, 12; master A.2 +0x20);
  - `sig_eq_volume`: +0x0C equals the volume signature from the superblock's GUID (A.2 +0x0C);
  - `clock_le_chkp`: +0x10 <= the chosen checkpoint's +0x60 (A.2 +0x10, E180);
  - `table_eq_oid`: on an object's pages, +0x48 equals the object's OID (A.2 +0x48), and +0x40 is 0.
Values kept as distributions: +0x00, +0x04, +0x08, +0x09..+0x0B, +0x18 (zero / non-zero, and the maximum), +0x40, and
+0x48 for the 13 roots' pages (root -> value).

    python3 page_header_census.py IMAGE
"""
import collections, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402

u32, u64 = rawwalk.u32, rawwalk.u64
img = sys.argv[1]
v = rawwalk.Volume(img)
out = {"image": img, "population": "verified"}
if v.state:
    out["state"] = v.state
    print(json.dumps(out, sort_keys=True))
    sys.exit(0)
# the second population: a volume whose Container Table no checkpoint copy verifies is walked again in the relaxed pass
# (its root page read by its LCN slots alone, every other reference verified; rawwalk.py), and marked so
_probe = rawwalk.Volume(img)
if not list(_probe.walk()) and (_probe.state or "").startswith("no Container Table row read"):
    v = rawwalk.Volume(img, relaxed=True)
    out["population"] = "relaxed (the Container Table's root page read without its digest)"

C = collections.defaultdict(collections.Counter)
BAD = collections.defaultdict(list)
NBAD = collections.Counter()


def bad(test, what):
    NBAD[test] += 1
    if len(BAD[test]) < 20:
        BAD[test].append(what)


chkp_clock = u64(v.chkp, 0x60)
pages = 0
roots_tid = collections.defaultdict(collections.Counter)
x18_max = 0
for pg, how in v.walk():
    d = pg.data
    pages += 1
    C["how"][how.split()[0] if how.startswith("object") else how] += 1
    C["+0x00"][d[:4].hex()] += 1
    C["+0x04"][u32(d, 4)] += 1
    C["+0x08"][d[8]] += 1
    C["+0x09..0B"][d[9:12].hex()] += 1
    s = u64(d, 0x18)
    C["+0x18 zero"][s == 0] += 1
    x18_max = max(x18_max, s)
    C["+0x40"][u64(d, 0x40)] += 1
    where = "%s plcn %s" % (how, pg.plcns)
    if [u64(d, 0x20 + 8 * i) for i in range(4)] != pg.slots:
        bad("slots_eq_ref", "%s: header %s, reference %s" % (where, [u64(d, 0x20 + 8 * i) for i in range(4)], pg.slots))
    C["slots_eq_ref"][[u64(d, 0x20 + 8 * i) for i in range(4)] == pg.slots] += 1
    C["sig_eq_volume"][u32(d, 0x0C) == v.volsig] += 1
    if u32(d, 0x0C) != v.volsig:
        bad("sig_eq_volume", "%s: 0x%x (volume 0x%x)" % (where, u32(d, 0x0C), v.volsig))
    C["clock_le_chkp"][u64(d, 0x10) <= chkp_clock] += 1
    if u64(d, 0x10) > chkp_clock:
        bad("clock_le_chkp", "%s: 0x%x > 0x%x" % (where, u64(d, 0x10), chkp_clock))
    if how.startswith("object"):
        oid = int(how.split()[1], 16)
        ok = u64(d, 0x48) == oid and u64(d, 0x40) == 0
        C["table_eq_oid"][ok] += 1
        if not ok:
            bad("table_eq_oid", "%s: +0x40 0x%x +0x48 0x%x" % (where, u64(d, 0x40), u64(d, 0x48)))
    else:
        roots_tid[how]["0x%x" % u64(d, 0x48)] += 1

out.update({
    "walk_state": v.state, "ct_root": getattr(v, "ct_root", None), "relaxed_used": v.relaxed_used,
    "pages": pages, "objects": getattr(v, "objects", None), "cs": v.cs, "version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]),
    "unverified": len(v.unverified), "unverified_reasons": dict(collections.Counter(r for _w, r in v.unverified)),
    "unverified_first": v.unverified[:10], "notes": v.notes[:10], "revisits": sum(n - 1 for n in v.seen.values()),
    "counters": {k: {str(a): b for a, b in c.items()} for k, c in C.items()},
    "x18_max": x18_max, "roots_table_id": {k: dict(c) for k, c in roots_tid.items()},
    "bad": dict(BAD), "bad_count": dict(NBAD),
    "supb": {"slot": v.supb_slot, "lcn": v.supb_lcn, "hdr": v.supb[:0x50].hex()},
    "chkp": [{"slot": s, "lcn": l, "ok": ok, "clock": c, "roots_7_8_C_verify": r} for s, l, ok, c, r in v.chkp_copies],
    "chkp_pass": v.chkp_pass, "chkp_slot": v.chkp_slot,
    "chkp_chosen_hdr": v.chkp[:0x50].hex(),
})
print(json.dumps(out, sort_keys=True))
