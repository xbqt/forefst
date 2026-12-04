#!/usr/bin/env python3
"""Which embedded nodes a value's scan finds are LIVE (the auditor's round 2b, F12 / R3: "a scan is not a walk").

`embedded_node_census.py` and `embedded_child_census.py` find embedded nodes by scanning every 4-aligned offset of a
row's value (`nodes_in`). This module walks the value instead: the value's own table (its descriptor at value +0), then,
on a leaf node, the value of each row the node's key index lists -- a nested table's descriptor at the start of that
row value -- recursively. A node the walk reaches is "listed". Every other node the scan found is placed by where its
descriptor lies in the innermost live node around it:
  - "in a listed row, not at its value start"
  - "in unlisted row bytes" (the node's data area, outside every listed row: a removed row's bytes)
  - "in the free area" (between the data area's end, node +0x04, and the key index, node +0x10)
  - "in the key index or past it"
  - "outside every live node" (the value's own table does not validate, or the descriptor lies before its node)
Row sizes: u32 row +0x00; on a row with flag 0x40 (no common header) the u16 at +0x0A rounded up to 8, as the free-space
census reads them. Read-only helper; no image access.

Limits (the review of 2026-11-30, finding 12; none of these cases occurs on the corpus -- 0 nodes in the four non-live
classes other than the free area):
  - a header-less row (flag 0x40) is never descended, so a nested table in its value would be classed "in a listed row,
    not at its value start";
  - a live nested table that does not start at its row's value start gets the same class;
  - the class is keyed by the node offset: a stale descriptor whose offset field lands on a live node's header would be
    classed "listed" (descriptors sharing a node offset were not counted).
"""
import struct


def _u16(b, o):
    return struct.unpack_from("<H", b, o)[0]


def _u32(b, o):
    return struct.unpack_from("<I", b, o)[0]


def classify(val, found):
    """found: [(p, t)] -- descriptor offset, node offset -- as nodes_in() yields them for val.
    Returns {t: class} for every t in found."""
    pos = {p: t for p, t in found}
    live = {}          # t -> p
    tables = []        # (t, data_start, data_end, index_start, index_end, [(row_start, row_end)])
    L = len(val)

    def visit(p):
        t = pos.get(p)
        if t is None or t in live:
            return
        live[t] = p
        level = val[t + 0xC]
        ds, de = _u32(val, t), _u32(val, t + 4)
        ist, cnt, iend = _u32(val, t + 0x10), _u32(val, t + 0x14), _u32(val, t + 0x20)
        rows = []
        nested = []
        for j in range(cnt):
            if t + ist + 4 * j + 4 > L:
                break
            e = _u32(val, t + ist + 4 * j)
            o = t + (e & 0xFFFF)
            if o + 0x10 > L:
                continue
            if _u16(val, o + 8) & 0x40:
                sz = (_u16(val, o + 0xA) + 7) & ~7
                rows.append((o, o + sz))
                continue
            sz = _u32(val, o)
            rows.append((o, o + sz))
            if level == 0:
                q = o + _u16(val, o + 0xA)
                if q in pos:
                    nested.append(q)
        tables.append((t, t + ds, t + de, t + ist, t + iend, rows))
        for q in nested:
            visit(q)

    visit(0)
    out = {}
    for p, t in found:
        if t in live:
            out[t] = "listed"
            continue
        around = [tb for tb in tables if tb[0] <= p < tb[4]]
        if not around:
            out[t] = "outside every live node"
            continue
        tb = max(around, key=lambda x: x[0])
        _t, ds, de, ist, iend, rows = tb
        if any(a <= p < b for a, b in rows):
            out[t] = "in a listed row, not at its value start"
        elif ds <= p < de:
            out[t] = "in unlisted row bytes"
        elif de <= p < ist:
            out[t] = "in the free area"
        else:
            out[t] = "in the key index or past it"
    return out
