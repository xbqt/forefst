#!/usr/bin/env python3
"""The Trash Table's pages (object 0xD), whole: the rows its key index lists, and the row-shaped records anywhere in the
node's room between the header and the key-index array -- below the data cursor (+0x04) and above it, where a row the
driver removed last stays (`MarkIndexEntryDeleted` lowers +0x04 when the row ends at it). A record is taken where its
u32 size, key offset / length and value offset / length fit inside it and inside the room, with a 16-byte key (the
table's key); the scan then skips the record (its size rounded up to 8), else moves 8 bytes. Read-only; one image.
    python3 trash_page_census.py IMAGE"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk  # noqa: E402

u16, u32, u64 = rawwalk.u16, rawwalk.u32, rawwalk.u64
img = sys.argv[1]
out = {"image": img, "population": "verified"}
v = rawwalk.Volume(img)
if v.state:
    out["state"] = v.state
    print(json.dumps(out, sort_keys=True))
    sys.exit(0)


def scan(v):
    pages, listed, found = 0, [], []
    seen_trash = False
    for pg, how in v.walk():
        if not how.startswith("object"):
            continue
        oid = int(how.split()[1], 16)
        if oid != 0xD:
            continue                              # (no early stop: the walk visits the Object Table's pages in stack order)
        seen_trash = True
        d = pg.data
        if d[:4] != b"MSB+":
            continue
        pages += 1
        t, ntype, offs = v.node(d)
        lo = t + u32(d, t + 0x10)                 # the key-index array's start: the room ends there
        cur = t + u32(d, t + 4)
        for ro in offs:
            rr = v.row(d, ro)
            if rr is not None:
                listed.append({"key": rr[0].hex(), "value_len": len(rr[1]), "plcn": pg.plcns[0]})
        off = t + 0x28
        while off + 0x10 <= lo:
            sz, ko, kl, fl, vo, vl = u32(d, off), u16(d, off + 4), u16(d, off + 6), u16(d, off + 8), u16(d, off + 0xA), u16(d, off + 0xC)
            ok = (0x10 <= sz <= lo - off and kl == 16 and 0x10 <= ko and ko + kl <= sz and vo + vl <= sz)
            if ok:
                if off not in offs:
                    k = d[off + ko:off + ko + kl]
                    found.append({"plcn": pg.plcns[0], "at": "+0x%x" % (off - t), "above_cursor": off >= cur,
                                  "flags": fl, "key": k.hex(), "value_len": vl,
                                  "value_head": d[off + vo:off + vo + min(vl, 0x60)].hex()})
                off += (sz + 7) & ~7
            else:
                off += 8
    return pages, listed, found


pages, listed, found = scan(v)
if not pages and (v.state or "").startswith("no Container Table row read"):
    v = rawwalk.Volume(img, relaxed=True)
    out["population"] = "relaxed"
    pages, listed, found = scan(v)
out.update({"version": "%d.%d" % (v.vbr[0x28], v.vbr[0x29]), "pages": pages, "listed": listed, "removed": found})
print(json.dumps(out, sort_keys=True))
