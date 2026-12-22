"""1.14.2, PLAN_1.14.2 §G step 6: the tool changes of the accepted decision items, each on synthetic bytes (no corpus
image needed). Item numbers are the decision page's (analysis/reports/v1.14.2/decision_report/)."""
import struct

import forefst


def _report():
    keys = ("pages_checked", "pages_valid_sig", "pages_invalid_sig", "pages_volsig_match", "pages_volsig_mismatch",
            "pages_vc_ok", "pages_vc_exceed", "pages_selfaddr_ok", "pages_selfaddr_bad", "btree_inner_ok",
            "btree_leaf_ok", "btree_struct_error")
    r = {k: 0 for k in keys}
    r["issues"] = []
    r["page_details"] = []
    return r


def _page(sig=b"MSB+", version=2, volsig=0x1234ABCD, vc=5, lcn=0x40):
    p = bytearray(0x4000)
    p[0:4] = sig
    p[4] = version
    struct.pack_into("<I", p, 0x0C, volsig)
    struct.pack_into("<Q", p, 0x10, vc)
    for i in range(4):
        struct.pack_into("<Q", p, 0x20 + 8 * i, lcn + i)
    struct.pack_into("<I", p, 0x50, 0x28)          # descriptor -> node header at 0x78
    struct.pack_into("<10I", p, 0x78, 0x28, 0x28, 0, 0, 0x100, 0, 0, 0, 0x100, 0)
    return bytes(p)


# 3.4 -- a volume signature of 0 is a mismatch
def test_3_4_zero_volume_signature_is_a_mismatch():
    r = _report()
    forefst._check_page(_page(volsig=0), 0x40, 0x1234ABCD, 10, r, False)
    assert r["pages_volsig_mismatch"] == 1 and r["pages_volsig_match"] == 0
    assert any("Volume sig mismatch" in t for _s, _l, t in r["issues"])


def test_3_4_matching_volume_signature_passes():
    r = _report()
    forefst._check_page(_page(), 0x40, 0x1234ABCD, 10, r, False)
    assert r["pages_volsig_match"] == 1 and not r["issues"]


# 3.5 -- the page-header version byte is tested
def test_3_5_version_byte_not_2_is_a_warning():
    r = _report()
    forefst._check_page(_page(version=3), 0x40, 0x1234ABCD, 10, r, False)
    assert r.get("pages_version_bad") == 1
    assert any("Page header version" in t for _s, _l, t in r["issues"])


def test_3_5_no_new_key_on_a_good_page():
    r = _report()
    forefst._check_page(_page(), 0x40, 0x1234ABCD, 10, r, False)
    assert "pages_version_bad" not in r                       # decision 38: the key only where it occurs


# 3.6 -- a log block is not given the page header's tests
def test_3_6_log_block_gets_no_page_header_tests():
    blk = bytearray(0x1000)
    blk[0:4] = b"MLog"
    struct.pack_into("<I", blk, 0x04, 0x1234ABCD)    # a log block: +0x04 the volume signature
    struct.pack_into("<I", blk, 0x0C, 0x1000)        # +0x0C 0x1000
    struct.pack_into("<Q", blk, 0x10, 0xFFFFFFFF)    # what a page-header test would read as a clock ahead
    r = _report()
    forefst._check_page(bytes(blk), 0x8001, 0x1234ABCD, 10, r, False)
    assert r["pages_valid_sig"] == 1
    assert r["pages_volsig_mismatch"] == 0 and r["pages_vc_exceed"] == 0 and "pages_version_bad" not in r
    assert not r["issues"]
    # the sum forefst.md states: matches + mismatches + log blocks = valid signatures
    assert r["pages_volsig_match"] + r["pages_volsig_mismatch"] + r.get("pages_log_blocks", 0) == r["pages_valid_sig"]
    assert r["pages_log_blocks"] == 1


# 2.8 -- the checksum selector is one byte; +0x2B does not change it
def test_2_8_selector_is_one_byte():
    bs = bytearray(512)
    bs[0x2A] = 2
    bs[0x2B] = 0x7F                                   # not decoded: refs.sys reads the low byte only
    struct.pack_into("<I", bs, 0x2C, 0x66)
    t, name, note = forefst.volume_checksum_type(bytes(bs))
    assert (t, name, note) == (2, "CRC64", None)


# O9 -- the Object Table row is read through its own offsets (a planted row: no corpus row has +0x08 other than 0x18)
def _ot_row(at=0x18, dig_off=8, digest=b"\x11" * 8, lsn=0x1234, slots=(0x40, 0, 0, 0)):
    v = bytearray(at + 0x28 + max(8, dig_off) + len(digest) + 8)
    v[0] = 2
    struct.pack_into("<I", v, 0x08, at)
    struct.pack_into("<Q", v, at, lsn)
    for j, s in enumerate(slots):
        struct.pack_into("<Q", v, at + 8 + 8 * j, s)
    desc = at + 0x28
    v[desc + 2] = 2 if len(digest) == 8 else 4
    v[desc + 3] = dig_off
    struct.pack_into("<I", v, desc + 4, len(digest))
    v[desc + dig_off:desc + dig_off + len(digest)] = digest
    return bytes(v)


def test_o9_corpus_layout_reads_as_before():
    v = _ot_row()
    assert forefst.object_row_block(v) == (0x1234, [0x40, 0, 0, 0], 8, b"\x11" * 8)
    assert forefst.object_row_block(v)[:3] == (forefst.le64(v, 0x18), [forefst.le64(v, 0x20 + 8 * j) for j in range(4)],
                                                forefst.le32(v, 0x44))


def test_o9_planted_block_offset_is_followed():
    v = _ot_row(at=0x30, digest=b"\x22" * 32, lsn=0x99, slots=(0x77, 0x78, 0x79, 0x7A))
    assert forefst.object_row_block(v) == (0x99, [0x77, 0x78, 0x79, 0x7A], 32, b"\x22" * 32)
    assert forefst.le64(v, 0x18) != 0x99                       # the fixed offset would have read other bytes


def test_o9_planted_digest_offset_is_followed():
    v = _ot_row(dig_off=0x10, digest=b"\x33" * 8)
    assert forefst.object_row_block(v)[3] == b"\x33" * 8
    assert v[0x48:0x50] != b"\x33" * 8


def test_o9_short_value_is_not_read():
    v = _ot_row()
    assert forefst.object_row_block(v[:0x3F]) is None
    assert forefst.object_row_block(v[:0x40]) == (0x1234, [0x40, 0, 0, 0], 0, None)    # no descriptor: no digest
    big = bytearray(v)
    struct.pack_into("<I", big, 0x08, 0x1000)                  # +0x08 past the value
    assert forefst.object_row_block(bytes(big)) is None


def test_o9_build_object_map_follows_the_row(monkeypatch):
    key = struct.pack("<QQ", 0, 0x701)
    v = _ot_row(at=0x30, digest=b"\x44" * 8, lsn=0x5555, slots=(0x90, 0, 0, 0))
    monkeypatch.setattr(forefst, "walk_bplus", lambda *a, **k: iter([(key, v)]))
    m = forefst.build_object_map(None, 0, 4096, None, [0x10])
    assert m[0x701] == [0x90]
    assert forefst._OBJ_ROOT_REF[0x701] == (8, b"\x44" * 8)
    assert forefst._OT_MAX_LSN == [0x5555]


# VI5 -- the $VOLUME_INFORMATION value's +0x84 and +0xB0
def test_vi5_volume_information_fields():
    vd = bytearray(0x1C0)
    vd[0x80:0x84] = bytes((3, 14, 3, 14))
    struct.pack_into("<I", vd, 0x84, 0x180)
    struct.pack_into("<H", vd, 0xB0, 2)
    d = forefst.volume_information_fields(bytes(vd))
    assert (d["vol_flags"], d["upgrade_checksum_type"]) == (0x180, 2)
    assert forefst.volume_information_fields(bytes(vd[:0xB0]))["upgrade_checksum_type"] is None
    assert forefst.volume_information_fields(bytes(vd[:0xA7])) == {}


# R8 -- the Reparse Point Index: a directory's row named as `files` names it; 0x541 when 0x540 cannot be read
def _ri_key(tag, file_id, oid):
    return struct.pack("<IIQQ", 0x80000001, tag, file_id, oid)


def test_r8a_directory_row_is_oid_colon_0(monkeypatch):
    rows = [(_ri_key(0xA0000003, 0, 0x64E3), b""), (_ri_key(0x8000001B, 2, 0x9408), b"")]
    monkeypatch.setattr(forefst, "walk_bplus", lambda *a, **k: iter(rows))
    entries, err, (used, bad) = forefst._parse_reparse_index(None, 0, 4096, None, {0x540: [1], 0x541: [2]})
    assert err is None and used == 0x540 and not bad
    d, f = entries
    # as `files` gives it; 1.15.0: a directory's file ordinal is 0 (the cell was empty), its HomeOID stays empty
    assert (d["object_ref"], d["home_oid"], d["file_id"]) == ("0x64e3:0x0", None, 0)
    assert (f["object_ref"], f["home_oid"], f["file_id"]) == ("0x9408:0x2", 0x9408, 2)


def test_r8b_second_copy_when_the_first_raises(monkeypatch):
    def walk(f, ps, cs, tr, vlcns, oid=None):
        if oid == 0x540:
            raise OSError("planted: 0x540 unreadable")
        return iter([(_ri_key(0xA000000C, 0, 0x701), b"")])
    monkeypatch.setattr(forefst, "walk_bplus", walk)
    rows, used, bad = forefst.reparse_index_walk(None, 0, 4096, None, {0x540: [1], 0x541: [2]}, "test")
    assert used == 0x541 and not bad and len(rows) == 1


def test_r8b_second_copy_when_the_first_is_damaged(monkeypatch):
    damage = [0]
    def walk(f, ps, cs, tr, vlcns, oid=None):
        if oid == 0x540:
            damage[0] += 1                                    # a page the walk could not read
            return iter([])
        return iter([(_ri_key(0xA000000C, 0, 0x701), b"")])
    monkeypatch.setattr(forefst, "walk_bplus", walk)
    monkeypatch.setattr(forefst, "_walk_damage_count", lambda: damage[0])
    rows, used, bad = forefst.reparse_index_walk(None, 0, 4096, None, {0x540: [1], 0x541: [2]}, "test")
    assert used == 0x541 and not bad and len(rows) == 1


def test_r8b_first_copy_kept_when_both_fail(monkeypatch):
    damage = [0]
    def walk(f, ps, cs, tr, vlcns, oid=None):
        damage[0] += 1
        return iter([(_ri_key(0xA000000C, 0, oid), b"")])
    monkeypatch.setattr(forefst, "walk_bplus", walk)
    monkeypatch.setattr(forefst, "_walk_damage_count", lambda: damage[0])
    rows, used, bad = forefst.reparse_index_walk(None, 0, 4096, None, {0x540: [1], 0x541: [2]}, "test")
    assert used == 0x540 and bad and len(rows) == 1


class _NoFile:
    def close(self):
        pass


def _run_reparse_index(monkeypatch, capsys, walk):
    monkeypatch.setattr(forefst, "bootstrap",
                        lambda image, ps: (_NoFile(), 0, 4096, None, {}, {0x540: [1], 0x541: [2]}, 3, 14, (0, 0)))
    monkeypatch.setattr(forefst, "walk_bplus", walk)
    rc = forefst.cmd_reparse("planted.img", ["--index"], 0)
    return rc, capsys.readouterr().out


def test_r8b_text_names_the_copy_read(monkeypatch, capsys):
    # step 9 (finding 15): the header and the total line name the OID the rows came from, as the Copy: line does
    def walk(f, ps, cs, tr, vlcns, oid=None):
        if oid == 0x540:
            raise OSError("planted: 0x540 unreadable")
        return iter([(_ri_key(0xA000000C, 0, 0x701), b"")])
    rc, out = _run_reparse_index(monkeypatch, capsys, walk)
    assert "ReFS Reparse Point Index (OID 0x541)" in out
    assert "(rows in the OID 0x541 reparse index table)" in out
    assert "Copy:         read from OID 0x541, the second copy" in out
    assert "OID 0x540)" not in out and "OID 0x540 reparse index table" not in out


def test_r8b_text_names_0x540_when_it_reads(monkeypatch, capsys):
    rc, out = _run_reparse_index(monkeypatch, capsys, lambda *a, **k: iter([(_ri_key(0xA000000C, 0, 0x701), b"")]))
    assert "ReFS Reparse Point Index (OID 0x540)" in out
    assert "(rows in the OID 0x540 reparse index table)" in out
    assert "Copy:" not in out


def test_r8b_neither_copy():
    assert forefst.reparse_index_walk(None, 0, 4096, None, {}, "test") == ([], None, False)
    entries, err, (used, bad) = forefst._parse_reparse_index(None, 0, 4096, None, forefst.ObjectMap())
    assert entries == [] and err and used is None


# 4.8 (a) -- a planted remnant: a holder node whose header does not validate, +0x0D bit 0x8, its index words (offset,
# key distance); no other reading gives its map
class _Tr:
    shift, mask, ct, map = 12, 0xFFF, None, {1: 0x50, 2: 0x60}

    def tr(self, v):
        return v + 0x100000


def _remnant(bit8=True, distances_ok=True):
    vd = bytearray(0x300)
    struct.pack_into("<Q", vd, 0x60, 3 * 4096)                 # allocation: 3 clusters
    struct.pack_into("<I", vd, 0x100, 0x20)                    # holder at 0x100, its node at +0x20
    struct.pack_into("<I", vd, 0x104, 0x00010028)              # the $DATA descriptor
    N = 0x120
    struct.pack_into("<I", vd, N, 0x28)
    struct.pack_into("<I", vd, N + 0x10, 0xC0)                 # index array 0xC0..0xC8, 2 rows ...
    struct.pack_into("<I", vd, N + 0x14, 2)
    struct.pack_into("<I", vd, N + 0x20, 0xC8)                 # ... whose words are zeros: the header does not validate
    vd[N + 0x0D] = 0x08 if bit8 else 0
    struct.pack_into("<Q", vd, N + 0x18, 0)                    # the node's +0x18: file VCN base 0
    for off, vlcn, vcn, run in ((0x28, 0x1004, 0, 1), (0x40, 0x2008, 1, 2)):
        struct.pack_into("<QHHQI", vd, N + off, vlcn, 0, 24, vcn, run)
    struct.pack_into("<HHHH", vd, N + 0xA0, 0x28, 0, 0x40, 1 if distances_ok else 7)   # (offset, distance) words
    return bytes(vd)


def test_4_8a_planted_remnant_gains_its_map():
    exts = forefst._decode_holder_extents(_remnant(), 4096, _Tr())
    assert [(e["file_vcn"], e["vlcn"], e["clusters"]) for e in exts] == [(0, 0x1004, 1), (1, 0x2008, 2)]
    assert forefst._parse_inline_holder_extents(_remnant(), 4096, _Tr()) == []     # the 0xffff scan finds no map


def test_4_8a_needs_bit_0x8_and_matching_distances():
    assert forefst._decode_holder_extents(_remnant(bit8=False), 4096, _Tr()) == []
    assert forefst._decode_holder_extents(_remnant(distances_ok=False), 4096, _Tr()) == []


# 4.8 (b) -- the salvage scan: a valid leaf header's listed rows the backward scan does not reach
def _leaf(last_zero=True, index=False, only_zero=False):
    vd = bytearray(0x200)
    base = 0x28
    struct.pack_into("<I", vd, 0, base)
    vd[base + 0x0D] = 0x01 if index else 0
    lo = 0x200 - base - 8
    struct.pack_into("<I", vd, base + 0x10, lo + (4 if only_zero else 0))
    struct.pack_into("<I", vd, base + 0x14, 1 if only_zero else 2)
    struct.pack_into("<I", vd, base + 0x20, 0x200 - base)
    struct.pack_into("<I6H", vd, base + 0x30, 0x30, 0x10, 4, 0, 0x14, 4, 0)            # a row: key @+0x10, value @+0x14
    vd[base + 0x40:base + 0x44] = b"KEY1"
    vd[base + 0x44:base + 0x48] = b"VAL1"
    if not only_zero:
        struct.pack_into("<HH", vd, base + lo, 0x30, 0xFFFF)
    struct.pack_into("<I", vd, base + lo + 4, 0 if last_zero else 0xFFFF0030)
    return bytes(vd)


def test_4_8b_zero_word_no_longer_hides_a_listed_row():
    assert forefst.parse_resident_btree_rows(_leaf(), None, salvage=True) == [(b"KEY1", b"VAL1")]
    assert forefst.parse_resident_btree_rows(_leaf(), None, salvage=False) == [(b"KEY1", b"VAL1")]   # live: the header


def test_4_8b_nothing_added_for_a_zero_word_alone_or_an_index_node():
    assert forefst.parse_resident_btree_rows(_leaf(only_zero=True), None, salvage=True) == []
    assert forefst.parse_resident_btree_rows(_leaf(index=True), None, salvage=True) == []
