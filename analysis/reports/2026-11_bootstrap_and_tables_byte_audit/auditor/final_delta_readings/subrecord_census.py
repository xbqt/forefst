#!/usr/bin/env python3
"""The auditor's final-delta readings (1.14.2 check, sections 3 and 6), measured on one image: the shared 12-byte
sub-record header's data-area size (F14), the 72-byte index entry's +0x44, the 3.4 object-link value's +0x08 and key
length, the heat engine table's root data. Predictions: PREDICTION.md (written before this script). Read-only; one
image; one JSON line.
    python3 subrecord_census.py IMAGE

Population: every leaf row of every tree ../../census/rawwalk.py reaches by verified references, in the tables whose
root descriptor gives schema 0x130 (directory tables). Index entries = key type 0x30 with key flags 2. Records = key
flags 1 (type 0x30), type 0x10, type 0x40: value +0x00 = the offset of the embedded node header, the $SI from +0x28; the
sub-records are the rows of that node, or of its child pages when it is an index node (E73). A sub-record's type: u32 key+0x0C after an instance marker at
key+0x08 (0x80000001 / 0x80000002), else u32 key+0x08 (the 3.4 form); its low 16 bits. The shared-header form of a
row is recognised by +0x00 / +0x08 alone, never by the data-area size it measures.
"""
import collections, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "census")))
import rawwalk  # noqa: E402

u16, u32, u64 = rawwalk.u16, rawwalk.u32, rawwalk.u64
MARKERS = (0x80000001, 0x80000002)
HDR_TYPES = (0x38, 0x80, 0x90, 0xB0, 0xC0, 0xD0, 0xE0, 0xF0, 0x100)
img = sys.argv[1]


def ea_chain_len(v, limit):
    """The EA chain from v+0x0C, entry by entry (FILE_FULL_EA_INFORMATION), without the data-area size: each entry's own
    size is 8 + name length + 1 + value length rounded up to 4, and it must equal its NextEntryOffset (E153: the last
    entry too). Stops at the first entry that does not parse or at `limit`. Returns (length, entries)."""
    p, n = 0x0C, 0
    while p + 8 <= limit:
        nxt, nl, vl = u32(v, p), v[p + 5], u16(v, p + 6)
        own = (8 + nl + 1 + vl + 3) & ~3
        if nl == 0 or nxt != own or p + 8 + nl + 1 + vl > limit or v[p + 8 + nl] != 0:
            break
        p += own
        n += 1
    return p - 0x0C, n


def census(v):
    C = collections.defaultdict(collections.Counter)
    ex = collections.defaultdict(list)
    ver = "%d.%d" % (v.vbr[0x28], v.vbr[0x29])
    schema_of = {}
    entries = []                     # (len, attrs, w44, home, fid, where) for entries with 0x400 or a non-zero +0x44
    rec_tag = {}                     # ('dir', oid) / ('file', table oid, file id) -> $SI+0x54
    heat = []

    def note(k, s, n=6):
        if len(ex[k]) < n:
            ex[k].append(s)

    def subrecord(key, val, fl, where, rec_eainfo):
        if fl & 0x40:
            C["sub-records"]["row flag 0x40 (skipped)"] += 1
            return
        if len(key) < 0x0C:
            C["sub-records"]["key shorter than 12 bytes"] += 1
            return
        w8 = u32(key, 8)
        marker = w8 in MARKERS and len(key) >= 0x10
        typ = (u32(key, 0x0C) if marker else w8) & 0xFFFF
        form = ("marker 0x%x" % w8) if marker else "no marker (3.4 form)"
        C["sub-records by type and form"]["0x%x | %s" % (typ, form)] += 1
        if typ not in HDR_TYPES or (typ == 0x38 and marker):
            return
        L = len(val)
        if typ == 0x38:
            C["3.4 object link: key length"][len(key)] += 1
            C["3.4 object link: key bytes 0x0C..0x0D"][key[0x0C:0x0E].hex() if len(key) >= 0x0E else "shorter"] += 1
            if len(key) >= 8:
                C["3.4 object link: key u64 +0x00 = value length"]["yes" if u64(key, 0) == L else "no"] += 1
        if L < 12:
            C["shared header: value shorter than 12"]["0x%x" % typ] += 1
            return
        w0, D, w8v = u32(val, 0), u32(val, 4), u32(val, 8)
        if typ == 0x80 and not (w0 == 0 and w8v == 0x0C):
            C["$DATA rows not in the shared-header form (+0x00 != 0 or +0x08 != 0x0C)"][
                "%s | +0x00 0x%x" % (form, w0)] += 1
            return
        t = "0x%x | %s" % (typ, form)
        C["+0x08 by type"]["%s | 0x%x" % (t, w8v)] += 1
        if typ == 0xB0:
            C["+0x00 by type"]["%s | u16 +0x00 0x%x, u16 +0x02 0x%x" % (t, u16(val, 0), u16(val, 2))] += 1
        else:
            C["+0x00 by type"]["%s | 0x%x" % (t, w0)] += 1
        if typ == 0x38:
            C["3.4 object link: u16 +0x08, u16 +0x0A"]["0x%x, 0x%x" % (u16(val, 8), u16(val, 0x0A))] += 1
        rel = "D > L - 12" if D > L - 12 else "D = L - 12" if D == L - 12 else "D < L - 12 by %d" % (L - 12 - D)
        C["data-area size D against the value length L"]["%s | %s" % (t, rel)] += 1
        if D > L - 12:
            note("P1 D > L - 12", "%s %s L %d D %d" % (where, t, L, D))
        r8 = (D + 7) & ~7              # run 2: is the value the header plus the data area rounded up to 8?
        C["value length L against 12 + D rounded up to 8"]["%s | %s" % (
            t, "L = 12 + roundup8(D)" if L == 12 + r8 else "L - 12 - roundup8(D) = %d" % (L - 12 - r8))] += 1
        C["D modulo 8"]["%s | %d" % (t, D % 8)] += 1
        if D < L - 12:
            tail = val[12 + D:]
            z = not any(tail)
            C["the bytes after 12 + D"]["%s | %s" % (t, "all zero" if z else "not all zero")] += 1
            if not z:
                note("P5 tail not zero 0x%x" % typ, "%s %s L %d D %d tail %s" % (where, t, L, D, tail[:16].hex()))
            note("D < L - 12 example 0x%x" % typ, "%s %s L %d D %d head %s tail %s" % (
                where, t, L, D, val[:0x18].hex(), val[-12:].hex()), 3)
        if typ == 0xC0 and L >= 0x14:
            tag, rdl = u32(val, 0x0C), u16(val, 0x10)
            want = (8 if tag & 0x80000000 else 24) + rdl
            C["reparse: D = the buffer's size (8 or 24 + ReparseDataLength)"]["yes" if D == want else "no"] += 1
            C["reparse: tag kind"]["Microsoft (bit 31)" if tag & 0x80000000 else "other (GUID buffer)"] += 1
            if D != want:
                note("P3 reparse D != buffer size", "%s tag 0x%x RDL %d buffer %d D %d L %d" % (where, tag, rdl, want, D, L))
        if typ == 0xE0:
            n, k = ea_chain_len(val, L)
            C["EA: D = the chain's length (entries parsed without D)"]["yes" if D == n else "no"] += 1
            if D != n:
                note("P4 EA D != chain length", "%s D %d chain %d (%d entries) L %d" % (where, D, n, k, L))
            if rec_eainfo is not None:
                C["EA: D = $EA_INFORMATION +0x10 of the same record"]["yes" if D == rec_eainfo else "no"] += 1

    def child_rows(val, node, cnt, ist, where):
        """The rows of an embedded INDEX node's child pages (E73): each row's value is a page reference, followed
        only when its digest verifies (rawwalk's tree(); a failure is counted in `unverified`)."""
        for j in range(cnt):
            p = node + ist + 4 * j
            if p + 4 > len(val):
                break
            rr = rawwalk.Volume.row(val, node + u16(val, p))
            if rr is None:
                continue
            for pg2 in v.tree(rr[1], False, "embedded", "%s/e%d" % (where, j), {}):
                if pg2.data[:4] != b"MSB+":
                    continue
                th2, nt2, offs2 = v.node(pg2.data)
                if nt2:
                    continue
                for ro2 in offs2:
                    r2 = v.row(pg2.data, ro2)
                    if r2 is not None:
                        yield r2

    def record(val, where, kind, rkey):
        if len(val) < 0x30:
            C["records"]["%s: value shorter than 0x30" % kind] += 1
            return
        d0 = u32(val, 0)
        if d0 < 0x28 + 0x58 or d0 + 0x28 > len(val):
            C["records"]["%s: node offset out of range" % kind] += 1
            return
        si = val[0x28:d0]
        if rkey is not None:
            rec_tag[rkey] = u32(si, 0x54)
        node = d0
        level, ist, cnt = val[node + 0x0C], u32(val, node + 0x10), u32(val, node + 0x14)
        rows = []
        if level:
            C["records"]["%s: embedded index node, child pages read" % kind] += 1
            nun = len(v.unverified)
            rows = list(child_rows(val, node, cnt, ist, where))
            if len(v.unverified) > nun:
                C["records"]["%s: a child page reference not verified" % kind] += 1
        else:
            C["records"]["%s: leaf node, rows read" % kind] += 1
            for j in range(cnt):
                p = node + ist + 4 * j
                if p + 4 > len(val):
                    break
                rr = rawwalk.Volume.row(val, node + u16(val, p))
                if rr is not None:
                    rows.append(rr)
        eainfo = None
        for k, vv, f in rows:          # $EA_INFORMATION (0xD0) first: its +0x10 for the EA row's check
            if len(k) >= 0x10 and u32(k, 8) in MARKERS and u32(k, 0x0C) & 0xFFFF == 0xD0 and len(vv) >= 0x14:
                eainfo = u32(vv, 0x10)
        for k, vv, f in rows:
            subrecord(k, vv, f, where, eainfo)

    for pg, how in v.walk():
        d = pg.data
        if d[:4] != b"MSB+":
            continue
        if pg.level == 0:
            schema_of[pg.root] = u32(d, 0x50 + 0x0C)
            if pg.root == "0x30":
                thoff = 0x50 + u32(d, 0x50)
                rd = d[0x50 + 0x28:thoff]
                heat.append((len(rd), u32(rd, 0) if len(rd) >= 4 else None))
        if schema_of.get(pg.root) != 0x130:
            continue
        thoff, ntype, offs = v.node(d)
        if ntype:
            continue
        table = int(pg.root, 16) if isinstance(pg.root, str) else None
        for ro in offs:
            rr = v.row(d, ro)
            if rr is None:
                continue
            key, val, fl = rr
            if fl & 0x40 or len(key) < 4:
                C["directory rows"]["row flag 0x40 or short key (skipped)"] += 1
                continue
            kt, kf = u16(key, 0), u16(key, 2)
            where = "%s plcn 0x%x row +0x%x" % (how, pg.plcns[0], ro)
            C["directory rows"]["key type 0x%x" % kt] += 1
            if kt == 0x30 and kf == 2:
                L = len(val)
                C["index entry: value length"][L] += 1
                if L >= 0x48:
                    attrs, w44 = u32(val, 0x40), u32(val, 0x44)
                    rp = bool(attrs & 0x400)
                    C["index entry: +0x44 against attribute 0x400"]["%d bytes | %s | %s" % (
                        L, "0x44 non-zero" if w44 else "0x44 zero", "0x400" if rp else "no 0x400")] += 1
                    if w44 and not rp or rp and not w44:
                        note("P7 0x44 and 0x400 disagree", "%s L %d attrs 0x%x 0x44 0x%x" % (where, L, attrs, w44))
                    if w44 or rp:
                        entries.append((L, attrs, w44, u64(val, 8), u64(val, 0), where))
                    if L == 72 and w44:
                        C["72-byte entries: non-zero +0x44 values"]["0x%x" % w44] += 1
            elif kt == 0x30 and kf == 1:
                record(val, where, "file record in a name row", None)
            elif kt == 0x10:
                record(val, where, "directory's own row", ("dir", table))
            elif kt == 0x40:
                fid = u64(key, 8) if len(key) >= 0x10 else None
                record(val, where, "backing record", ("file", table, fid))
    for L, attrs, w44, home, fid, where in entries:
        isdir = bool(attrs & 0x10000000)
        rk = ("dir", home) if isdir else ("file", home, fid)
        tag = rec_tag.get(rk)
        res = "record not found" if tag is None else "= the record's $SI+0x54" if tag == w44 else "!= the record's $SI+0x54"
        C["index entry +0x44 against its record's tag (entries with 0x400 or a non-zero +0x44)"][
            "%d bytes | %s | %s" % (L, "directory" if isdir else "file", res)] += 1
        if tag is not None and tag != w44:
            note("P8 0x44 != record tag", "%s L %d 0x44 0x%x record tag 0x%x" % (where, L, w44, tag))
        if tag is None:
            note("P8 record not found", "%s L %d home 0x%x fid 0x%x dir %s" % (where, L, home, fid, isdir))
    return ver, C, ex, heat


out = {"image": img, "population": "verified"}
v = rawwalk.Volume(img)
if v.state:
    out["state"] = v.state
    print(json.dumps(out, sort_keys=True))
    sys.exit(0)
ver, C, ex, heat = census(v)
if (v.state or "").startswith("no Container Table row read"):
    v = rawwalk.Volume(img, relaxed=True)
    out["population"] = "relaxed (the Container Table's root page read without its digest)"
    ver, C, ex, heat = census(v)
out.update({"version": ver, "counts": {k: {str(a): b for a, b in c.items()} for k, c in C.items()},
            "examples": dict(ex), "heat_root_data": heat, "unverified": len(v.unverified), "state": v.state})
print(json.dumps(out, sort_keys=True))
