"""1.14.3 phase F: the tool defects the 2026-12-08 labs found, and their follow-ups
(`analysis/reports/v1.14.3/phaseF/tool/`: D1_CARVE, D2_REKEY, D3_SIFRAG, D4_STALE, D5_SCHEMA, VERIFY_1208, F1210_*).

  D1   the marker scan read a `$DATA` attribute key (marker | 0x000E0080 | sub-stream id) as a run: labW_O1's three
       16 MiB deleted files were carved as zeros from VLCN 0xe0080
  D1b  the marker scan is gone: it read any multi-instance attribute key as a run (0x000E00C0 too)
  D2   a re-key of an upgraded volume's old object (RedoDeleteTable, the same place opened again and filled, in one
       transaction) is TABLE_REKEYED, not DELETE
  D2b  a TABLE_REKEYED row is not dated by the records that write earlier data back (the rebuild's `$SI` root data, an
       entry deleted and inserted again): 5 of labV1_after_step1b's 6 rows were dated May 2026 for December conversions
  D3   a `$SI` update of part of the record (value 1 = its offset) is dated only by the time fields it covers whole
  D4   the records an older log generation left past the log end, out of log order, are marked (`PastLogEnd`), with
       the label `past the log end: left by an older log generation, out of log order` (D4 label, F1210)
  D4b  `timeline` marks the same MLog rows in their Event
  D5   `details` gives the schema id each row's table descriptor carries, not a label made from the attribute type
  F1210B NAME       a path-less row's value 0 names a row only in the `$OBJ_LINK` and named-stream key forms; a
                    stream's name does not name the row (labW_A3 Seq 121 printed "0\u0200")
  F1210B EARLIER    `--earlier-logs`: an earlier volume's user directories are `<earlier volume 0x..>`, not today's
  F1210B PATHTODAY  a rename-class row's old name names nothing today: no PathToday (it joined it to the old
                    directory)
  F1210B texts      the phase F review's tool texts (W1, O2, I1, I2)
Synthetic cases first (no image), then one or two images each; an image test skips when its image is absent."""
import csv
import io
import os
import struct
import subprocess
import sys
import types

import pytest

from _repo import REPO                                   # layout-independent; see _repo.py
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import forefst as F                                      # noqa: E402
from test_image_holes_and_page_refs import _corpus_image  # noqa: E402
import test_1132_red_waveb_mlog as WB                    # noqa: E402
from test_1132_g1b_mlog import _parse, _csv, _blocks, table_path, _volume_information  # noqa: E402,F401
from test_1132_g1_mlog import comp_table, dir_key, DIR_A, DIR_B  # noqa: E402

FOREFST = os.path.join(REPO, "forefst.py")
LABEL = "past the log end: left by an older log generation, out of log order"


def _img(rel):
    p = _corpus_image(rel)
    if not p or not os.path.exists(p):
        pytest.skip("%s not in this tree" % rel)
    return p


def _run(*args, timeout=1800):
    r = subprocess.run([sys.executable, FOREFST] + list(args), capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout, r.stderr


# ═══ D1 / D1b: no attribute key is read as a run ═══════════════════════════════════════════════════════════════════

class _IdTr(object):
    """Identity translator: every VLCN lies below the first container id, so `_vlcn_mappable` says mappable."""
    shift, map, mask, _first_cid = 32, {}, 0xFFFFFFFF, 2

    def tr(self, v):
        return v


def _marker_sub(word, count):
    r = bytearray(0x40)
    struct.pack_into("<I", r, 0, 0x40)
    struct.pack_into("<IIQ", r, 0x10, 0x80000002, word, count)
    return bytes(r)


def _table_sub(rows, marker=None):
    """A sub-record with one extent-table header at +4 (start 0x20, end, capacity 0x100, count) and 24-byte rows
    (vlcn, file_vcn, run); `marker`: (word, count) of a 0x80000002 marker after the rows."""
    n = len(rows)
    v = bytearray(4 + 0x20 + 24 * n + 0x40)
    struct.pack_into("<II", v, 4, 0x20, 0x20 + 24 * n)
    struct.pack_into("<I", v, 4 + 12, 0x100)
    struct.pack_into("<I", v, 4 + 20, n)
    for i, (vlcn, fvcn, run) in enumerate(rows):
        o = 4 + 0x20 + 24 * i
        struct.pack_into("<QHHII", v, o, vlcn, 0, 24, fvcn, 0)
        struct.pack_into("<I", v, o + 20, run)
    if marker:
        struct.pack_into("<IIQ", v, len(v) - 0x20, 0x80000002, marker[0], marker[1])
    return bytes(v)


def _scan(vd, needed):
    res = {"extents": []}
    F._find_extents_in_subrecord(vd, 0, len(vd), needed, _IdTr(), 4096, res)
    return [(e["vlcn"], e["file_vcn"], e["clusters"]) for e in res["extents"]]


@pytest.mark.parametrize("word,count", [(0x000E0080, 0x1000),      # the $DATA key, sub-stream 0x1000 (labW_O1)
                                        (0x000E0080, 8),           # the $DATA key, sub-stream 8
                                        (0x000E00C0, 8),           # another multi-instance type's key (VERIFY_1208)
                                        (0x00010080, 0x10),
                                        (0x00005000, 0x1000)])     # the form D1 kept: a key all the same
def test_d1b_no_marker_form_gives_a_map(word, count):
    assert _scan(_marker_sub(word, count), count) == []


def test_d1b_control_a_structural_extent_table_still_decodes():
    want = [(0x1000, 0, 2), (0x2000, 2, 1)]
    assert _scan(_table_sub([(0x1000, 0, 2), (0x2000, 2, 1)]), 3) == want
    assert _scan(_table_sub([(0x1000, 0, 2), (0x2000, 2, 1)], marker=(0x5000, 3)), 3) == want


def test_d1b_the_scan_and_its_register_are_gone():
    import inspect
    for name in ("_MARKER_SCAN_WINS", "_marker_scan_summary", "_DATA_ATTR_MARKER"):
        assert not hasattr(F, name), name
    assert "_MARKER_SCAN_WINS" not in F._MODULE_REGISTERS
    for fn in (F._find_extents_in_subrecord, F._parse_extents_from_type40, F._decode_holder_extents):
        assert "allow_marker_scan" not in inspect.signature(fn).parameters, fn.__name__


def test_d1_labW_O1_deleted_grades_the_three_key_misreads_metadata_only():
    """labW_O1: src.bin, clone.bin, clone2.bin (16 MiB each) had their `$DATA` key read as one run (VLCN 0xe0080 x
    0x1000) and were carved as zeros; their holder's rows are superseded, so no map survives: metadata only."""
    img = _img("step8v2/labW_O1.raw")
    rc, out, err = _run(img, "deleted")
    assert rc == 0, err[-600:]
    for name in ("src.bin", "clone.bin", "clone2.bin"):
        lines = [ln for ln in out.splitlines() if ln.rstrip().endswith(name) or (" %s " % name) in ln]
        assert lines and all("metadata only" in ln for ln in lines), (name, lines)
    assert "carves the 8 whose extent map survives" in out
    assert "heuristic marker scan" not in err


# ═══ D2 / D2b: TABLE_REKEYED and its time ════════════════════════════════════════════════════════════════════════

FT_OLD = WB.filetime(2026, 5, 14, 10, 58, 26, 8128578)      # an object's own (earlier) time, written back
FT_NEW = WB.filetime(2026, 12, 8, 14, 11, 55, 5927257)      # a record of the payload that is not a write-back
FT_NEW_ISO = "2026-12-08T14:11:55.5927257Z"


def _own(schema):
    """A directory's own row (key type 0x10) holding its embedded table of `schema`."""
    return struct.pack("<III", 0x130, schema, 0) + struct.pack("<I", 0x10)


def _namerow(name, schema):
    return struct.pack("<III", 0x130, schema, 0) + struct.pack("<HH", 0x30, 1) + name.encode("utf-16-le")


def _si(ft=0):
    """A RedoUpdateDataWithRoot value: 40 bytes, `ft` at +0x08 (a time slot the value covers whole, D3)."""
    v = bytearray(40)
    if ft:
        struct.pack_into("<Q", v, 8, ft)
    return bytes(v)


def _entry(ft):
    """An 84-byte directory index entry value with `ft` at +0x10 (Created; an entry's times are +0x10..+0x28)."""
    v = bytearray(84)
    struct.pack_into("<Q", v, 0x10, ft)
    return bytes(v)


def _rekey_dir(d=DIR_A, ft=0):
    return [(0x0F, [comp_table(d), _own(0x190)], []),
            (0x02, [comp_table(d)], [struct.pack("<I", 0x10)]),
            (0x00, [comp_table(d), _own(0x1F0)], []),
            (0x04, [], [_si(ft)]),
            (0x01, [], [b"\x01" * 16, _si()]),
            (0x01, [], [b"\x02" * 24, _si()])]


def _rekey_file(name, d=DIR_A, ft=0):
    return [(0x0F, [comp_table(d), _namerow(name, 0x180)], []),
            (0x02, [comp_table(d)], [dir_key(name)]),
            (0x00, [comp_table(d), _namerow(name, 0x1E0)], []),
            (0x04, [], [_si(ft)]),
            (0x01, [], [b"\x01" * 16, _si()])]


def _delete_file(name, d=DIR_A):
    return [(0x0F, [comp_table(d), _namerow(name, 0x180)], []),
            (0x02, [comp_table(d)], [dir_key(name)])]


def test_d2_a_directory_rekey_is_table_rekeyed(monkeypatch, tmp_path):
    rows, out = _parse(monkeypatch, tmp_path, _blocks(_rekey_dir()))
    assert [a for a, _ in rows] == ["TABLE_REKEYED"], (rows, out[-1500:])
    assert "(object table rebuilt in place, schema 0x190 → 0x1f0;" in rows[0][1], rows
    assert "TABLE_REKEYED" in out.split("Action summary")[1]


def test_d2_a_file_rekey_removes_no_entry(monkeypatch, tmp_path):
    rows, out = _parse(monkeypatch, tmp_path, _blocks(_rekey_file("x.txt")))
    assert [a for a, _ in rows] == ["TABLE_REKEYED"], (rows, out[-1500:])
    assert "schema 0x180 → 0x1e0" in rows[0][1] and "also" not in rows[0][1], rows


def test_d2_a_genuine_delete_stays_delete(monkeypatch, tmp_path):
    rows, out = _parse(monkeypatch, tmp_path, _blocks(_delete_file("x.txt")))
    assert rows[0][0] == "DELETE" and "(object table destroyed; also removed x.txt (0x700))" in rows[0][1], rows


def test_d2_a_reopen_in_another_transaction_is_delete(monkeypatch, tmp_path):
    t = _rekey_file("x.txt")
    rows, out = _parse(monkeypatch, tmp_path, _blocks(t[:2], t[2:]))
    assert rows[0][0] == "DELETE", rows


def test_d2_a_reopen_without_an_insert_is_delete(monkeypatch, tmp_path):
    rows, out = _parse(monkeypatch, tmp_path, _blocks(_rekey_file("x.txt")[:4]))
    assert rows[0][0] == "DELETE", rows


def test_d2_a_reparent_onto_the_place_is_delete(monkeypatch, tmp_path):
    t = _delete_file("b.txt") + [(0x05, [comp_table(DIR_A), _namerow("a.txt", 0x1E0)],
                                  [table_path(comp_table(DIR_A)), dir_key("b.txt")]),
                                 (0x00, [comp_table(DIR_A), _namerow("b.txt", 0x1E0)], []),
                                 (0x01, [], [b"\x01" * 16, _si()])]
    rows, out = _parse(monkeypatch, tmp_path, _blocks(t))
    assert rows[0][0] == "DELETE", rows


def test_d2_a_rekey_beside_a_genuine_delete_is_delete(monkeypatch, tmp_path):
    rows, out = _parse(monkeypatch, tmp_path, _blocks(_rekey_dir() + _delete_file("y.txt")))
    assert rows[0][0] == "DELETE", rows


def test_d2_the_class_is_low_level_and_not_paired():
    assert "TABLE_REKEYED" in F.MLOG_LOW_LEVEL and "TABLE_REKEYED" not in F._MLOG_PAIRED_TS_ACTIONS
    assert "TABLE_REKEYED" in F._MLOG_INFO_TEXT and "TABLE_REKEYED" in " ".join(F.CMD_HELP["mlog"]["desc"])


def test_d2b_the_written_back_time_does_not_date_the_row(monkeypatch, tmp_path):
    """The rebuild's `$SI` root data (0x04) carries the object's earlier time: the row has no time, and says why."""
    rows = _csv(monkeypatch, tmp_path, _blocks(_rekey_dir(ft=FT_OLD)))
    assert [(r["DerivedAction"], r["Timestamp"], r["TimeSource"]) for r in rows] == [("TABLE_REKEYED", "", "")], rows
    prows, out = _parse(monkeypatch, tmp_path, _blocks(_rekey_dir(ft=FT_OLD)))
    assert "the data it writes back keeps the object's earlier times, which do not date the row" in prows[0][1]
    assert "2026-05-14" not in prows[0][1]
    assert "1 more carries only the times a table rebuild writes back" in out


def test_d2b_another_record_of_the_payload_dates_the_row(monkeypatch, tmp_path):
    """A dated record outside the rebuild (another transaction's `$SI` update) dates the row, though the written-back
    time is later."""
    later_old = WB.filetime(2026, 12, 9, 0, 0, 0, 0)
    rows = _csv(monkeypatch, tmp_path, _blocks(_rekey_dir(ft=later_old), [(0x04, [comp_table(DIR_B)], [_si(FT_NEW)])]))
    assert [(r["DerivedAction"], r["Timestamp"]) for r in rows] == [("TABLE_REKEYED", FT_NEW_ISO)], rows
    assert rows[0]["TimeSource"] == "latest FILETIME of the log payload"


def test_d2b_an_entry_written_back_does_not_date_the_row(monkeypatch, tmp_path):
    """labM_after_rebuilt `coucou → fsutil.txt`: the entry `ciao` deleted and inserted again in the payload's first
    transaction carries `ciao`'s own earlier time: not the row's."""
    wb = [(0x02, [comp_table(DIR_A)], [dir_key("ciao")]), (0x01, [], [dir_key("ciao"), _entry(FT_OLD)])]
    rows = _csv(monkeypatch, tmp_path, _blocks(wb, _rekey_file("fsutil.txt", ft=FT_OLD)))
    assert [(r["DerivedAction"], r["Timestamp"]) for r in rows] == [("TABLE_REKEYED", "")], rows


def test_d2b_control_a_delete_keeps_its_own_time(monkeypatch, tmp_path):
    rows = _csv(monkeypatch, tmp_path, _blocks(_delete_file("x.txt") + [(0x04, [comp_table(DIR_B)], [_si(FT_NEW)])]))
    assert [(r["DerivedAction"], r["Timestamp"]) for r in rows] == [("DELETE", FT_NEW_ISO)], rows


def test_d2b_written_back_names_the_rebuild_and_the_entry():
    recs = [{"opcode": op, "op_name": nm, "txn_start": i in (0, 2), "tpl": tpl, "entry": en, "table_depth": dp,
             "table_oid": DIR_A, "target_oid": DIR_A, "reparent": None, "objlink": None}
            for i, (op, nm, tpl, en, dp) in enumerate([
                (0x02, "RedoDeleteRow", 1, "ciao", 1), (0x01, "RedoInsertRow", 0, "ciao", 1),
                (0x0F, "RedoDeleteTable", 2, None, 2), (0x02, "RedoDeleteRow", 1, "f.txt", 1),
                (0x00, "OpenTableFromTablePath", 2, None, 2), (0x04, "RedoUpdateDataWithRoot", 0, None, 2),
                (0x01, "RedoInsertRow", 0, None, 2)])]
    p1, p_old, p_new = (comp_table(DIR_A),), (comp_table(DIR_A), _namerow("f.txt", 0x180)), \
        (comp_table(DIR_A), _namerow("f.txt", 0x1E0))
    paths = [p1, p1, p_old, p1, p_new, p_new, p_new]
    ent = F._mlog_entry_changes(recs, paths)
    assert set(ent["rebuilt"]) == {2}
    assert ent["written_back"] == {1, 4, 5, 6}, ent["written_back"]


# ═══ D3: a `$SI` fragment is dated only by the time fields it covers ══════════════════════════════════════════════

def _redo(opcode, values, tpl=1):
    head = 0x38 + 8 * tpl + 8 * len(values)
    blobs = [b"\x00" * 28] * tpl + list(values)
    pairs, off = [], head
    for b in blobs:
        pairs.append((off, len(b)))
        off += len(b)
    rec = bytearray(off)
    struct.pack_into("<IIII", rec, 0, off, opcode, tpl, 0)
    struct.pack_into("<I", rec, 0x10, len(values))
    for i, (o, n) in enumerate(pairs):
        struct.pack_into("<II", rec, 0x38 + 8 * i, o, n)
    p = head
    for b in blobs:
        rec[p:p + len(b)] = b
        p += len(b)
    return bytes(rec)


def _value(n, times=()):
    b = bytearray(n)
    for o, t in times:
        struct.pack_into("<Q", b, o, t)
    return bytes(b)


T1, T2, T3 = WB.filetime(2026, 5, 19, 19, 0, 0, 0), WB.filetime(2026, 5, 19, 20, 0, 0, 0), WB.filetime(2026, 5, 20, 8, 0, 0, 0)
JID = WB.filetime(2026, 12, 8, 14, 57, 11, 0)


@pytest.mark.parametrize("rec,want", [
    (_redo(4, [struct.pack("<QQ", 8056, JID), struct.pack("<I", 0x40)], 2), 0),          # LastUsn + journal id
    (_redo(4, [_value(124, [(0, T1), (8, T2), (0x10, T3), (0x18, T1), (0x48, JID)])], 2), T3),
    (_redo(4, [struct.pack("<QQ", T2, T3), struct.pack("<I", 0x08)], 2), T3),            # Modified, Changed
    (_redo(4, [struct.pack("<IQI", 0, T1, 0), struct.pack("<I", 0x14)], 2), T1),         # covers +0x18 only
    (_redo(4, [_value(32, [(0, T1), (8, T2)]), struct.pack("<I", 0x0C)], 3), 0),
    (_redo(4, [struct.pack("<QQ", T2, T3), b"\x08\x00"], 2), 0),                         # value 1 too short
    (_redo(4, [_value(124, [(8, T2)]), struct.pack("<I", 0)], 2), T2),                   # offset 0: as one value
    (_redo(4, [struct.pack("<Q", T1)], 2), T1),
    (_redo(4, [b"\x01\x00\x00\x00", struct.pack("<I", 0x70)], 2), 0)])
def test_d3_si_update_time_slots(rec, want):
    rs, op, tpl = struct.unpack_from("<III", rec, 0)
    vc = struct.unpack_from("<I", rec, 0x10)[0]
    assert F._mlog_extract_timestamp(rec, rs, op, tpl, vc, 0x38 + tpl * 8) == want


def test_d3_labW_A3_the_journal_id_dates_no_row():
    """labW_A3 rows 133 (MODIFY labW/d1) and 160 (DELETE SVI/EFS0.LOG) were dated 14:57:11.4969987Z, the journal id
    their 16-byte write at `$SI` +0x40 carries; the change journal puts both changes later."""
    img = _img("step8v2/labW_A3.raw")
    rc, out, err = _run(img, "mlog", "--parse", "--csv", "-")
    assert rc in (0, 2), err[-600:]
    rows = {r["Seq"]: r for r in csv.DictReader(io.StringIO(out))}
    assert rows["133"]["DerivedAction"] == "MODIFY" and rows["133"]["Timestamp"] == "", rows["133"]
    assert rows["160"]["DerivedAction"] == "DELETE" and rows["160"]["Timestamp"] == "", rows["160"]
    # control: the journal's own creation (rows 108 / 109, the Change Journal created then) keeps that time
    assert rows["108"]["Timestamp"] == "2026-12-08T14:57:11.4969987Z", rows["108"]


# ═══ D4 / D4 label / D4b: records left past the log end ═══════════════════════════════════════════════════════════

_MI = {"data_start_lcn": 0x100, "data_size_clusters": 32, "data_end_lcn": 0x120}


def _L(g, o):
    return (g << 32) | o


@pytest.mark.parametrize("recs,end,want", [
    ([(14, o) for o in range(0, 4)] + [(15, 4), (15, 5)] + [(14, o) for o in range(6, 9)], _L(15, 6), [6, 7, 8]),
    ([(1, o) for o in range(0, 4)] + [(2, 4), (2, 5)], _L(2, 6), []),                             # clean restart
    ([(1, o) for o in range(0, 4)] + [(2, 4), (2, 5), (2, 6)], _L(2, 6), []),                     # current gen past end
    ([(1, o) for o in range(0, 4)] + [(2, 4), (2, 5)] + [(1, o) for o in range(6, 9)], _L(2, 5), [6, 7, 8]),
    ([(3, o) for o in range(10, 32)] + [(4, o) for o in range(0, 10)], _L(4, 10), []),            # wrapped, in order
    ([(5, o) for o in range(20, 32)] + [(6, o) for o in range(0, 8)] + [(7, 8), (7, 9)] +
     [(6, o) for o in range(10, 13)] + [(4, o) for o in range(13, 20)], _L(7, 10), [10, 11, 12]),  # wrapped + crash
    ([(12, 0), (12, 1), (13, 2), (13, 3), (14, 4), (15, 5)] + [(14, o) for o in (6, 7)] +
     [(13, o) for o in range(8, 12)], _L(15, 6), [6, 7, 8, 9, 10, 11]),                           # two crashes
    ([(14, o) for o in range(0, 4)] + [(15, 4)] + [(14, 5), (14, 7)], _L(15, 5), [5]),            # a gap stops the run
    ([(1, o) for o in range(0, 4)], _L(2, 40), []),                                                # end past the area
    ([(1, o) for o in range(0, 32)], _L(1, 32), []),                                               # end at the area's end
    ([], _L(2, 3), [])])
def test_d4_mlog_past_end_rule(recs, end, want):
    split = types.SimpleNamespace(own=[(_L(g, o), 1) for g, o in recs])
    got, lines = F.mlog_past_end(_MI, {"log_end": end}, 4096, split)
    assert sorted(b - 0x100 for b, _ in got) == want
    assert bool(lines) == bool(want)
    if want:
        assert ("marked '%s'" % LABEL) in lines[0]


def test_d4_label_wording():
    """F1210 D4 label: what sets the rows apart is that they are out of log order (unmarked older-generation records
    past the log end exist too, in order); the label must not imply the unmarked rows are the current log."""
    assert F.MLOG_PAST_END_LABEL == LABEL
    assert "current log" not in F.MLOG_PAST_END_LABEL


def test_d4_power_off_image_marks_rows_324_to_326():
    img = _img("step8v2/labWto20_poweroff_afterrebootreadonly.raw")
    rc, out, err = _run(img, "mlog", "--parse", "--csv", "-")
    assert rc == 0, err[-600:]
    rows = list(csv.DictReader(io.StringIO(out)))
    assert len(rows) == 326
    assert [r["Seq"] for r in rows if r["PastLogEnd"]] == ["324", "325", "326"]
    assert {r["PastLogEnd"] for r in rows if r["PastLogEnd"]} == {LABEL}
    assert "3 log block(s) past the log end 0x0000000f00000144" in err


def test_d4_control_no_column_where_nothing_is_left_behind():
    img = _img("step8v2/labWto20_poweroff.raw")              # its newest record sits at its log end
    rc, out, err = _run(img, "mlog", "--parse", "--csv", "-")
    assert rc == 0, err[-600:]
    assert "PastLogEnd" not in out.splitlines()[0] and "past the log end" not in err


def test_d4b_timeline_marks_the_same_rows():
    img = _img("step8v2/labWto20_poweroff_afterrebootreadonly.raw")
    rc, out, err = _run(img, "timeline", "--source", "MLOG", "--csv", "-")
    rows = list(csv.DictReader(io.StringIO(out)))
    marked = [r for r in rows if r["Event"].endswith(" [%s]" % LABEL)]
    assert [(r["Timestamp"], r["Event"].split(" ")[0]) for r in marked] == [
        ("2026-12-08T16:00:55.1932909Z", "MODIFY"), ("2026-12-08T16:00:55.1932909Z", "DATA_OR_REPARSE_WRITE")], marked
    assert sum(1 for r in rows if LABEL in r["Event"]) == 2
    assert "3 log block(s) past the log end 0x0000000f00000144" in err
    assert LABEL.split(",")[0] in " ".join(F.CMD_HELP["timeline"]["desc"])          # the help names the suffix


def test_d4b_control_no_mark_where_nothing_is_left_behind():
    img = _img("step8v2/labWto20_poweroff.raw")
    rc, out, err = _run(img, "timeline", "--source", "MLOG", "--csv", "-")
    assert "past the log end" not in out and "past the log end" not in err


# ═══ D2 / D2b on images ═══════════════════════════════════════════════════════════════════════════════════════════

def test_d2_d2b_upgraded_corpus_volume():
    """win10to11refs4g (3.4 -> 3.14): the 5 re-key payloads are TABLE_REKEYED, DELETE 113; no key gives their
    conversion time and their records carry only the times they write back: no time."""
    img = _img("step3/win10to11refs4g.raw")
    rc, out, err = _run(img, "mlog", "--parse", "--csv", "-")
    rows = list(csv.DictReader(io.StringIO(out)))
    rk = [r for r in rows if r["DerivedAction"] == "TABLE_REKEYED"]
    assert len(rk) == 5 and sum(1 for r in rows if r["DerivedAction"] == "DELETE") == 113
    assert all(r["Timestamp"] == "" and r["TimeSource"] == "" for r in rk), rk


def test_d2_d2b_lab_m_rebuilt():
    """labM_after_rebuilt: 14 TABLE_REKEYED rows; the two dated by another record of their payload keep 21:10:08 (the
    lab's inventory ran at 21:10:07, the disk went offline at 21:10:30); the 12 others have no time; `coucou →
    fsutil.txt` is named by the table it rebuilds; `timeline` places no TABLE_REKEYED event in May 2026."""
    img = _img("step8/labM_after_rebuilt.raw")
    rc, out, err = _run(img, "mlog", "--parse", "--csv", "-")
    rk = [r for r in csv.DictReader(io.StringIO(out)) if r["DerivedAction"] == "TABLE_REKEYED"]
    assert len(rk) == 14
    dated = sorted((r["PathToday"], r["Timestamp"]) for r in rk if r["Timestamp"])
    assert dated == [("coucou/arg.txt", "2026-11-05T21:10:08.8145104Z"),
                     ("test/intest/bbb.txt", "2026-11-05T21:10:08.8145104Z")], dated
    assert any(r["PathToday"] == "coucou/fsutil.txt" and r["Timestamp"] == "" for r in rk)
    rc, out, err = _run(img, "timeline", "--source", "MLOG", "--csv", "-")
    ev = [r for r in csv.DictReader(io.StringIO(out)) if r["Event"].startswith("TABLE_REKEYED")]
    assert len(ev) == 2 and all(r["Timestamp"].startswith("2026-11-05T21:10:08") for r in ev), ev
    assert "12 table rebuild(s) (TABLE_REKEYED) carry only the object's earlier times" in err


# ═══ D5: the schema id each row's descriptor carries ═════════════════════════════════════════════════════════════

def _desc(node, sid, n=0xC0):
    v = bytearray(n)
    struct.pack_into("<IHHIII", v, 0, node, 0x28, 1, 1, sid, sid)
    return bytes(v)


def test_d5_embedded_schema_id():
    E = F._embedded_schema_id
    assert E(_desc(0xA8, 0x1F0)) == 0x1F0 and E(_desc(0x88, 0x200)) == 0x200
    assert E(_desc(0xA8, 0x1F0, 0xA0)) is None             # node offset beyond the value
    assert E(_desc(0x90, 0x1F0)) is None                   # another node offset
    assert E(b"\x00" * 32) is None and E(b"") is None      # a reverse-index row, an empty value
    v = bytearray(_desc(0xA8, 0x180))
    struct.pack_into("<H", v, 4, 0x30)
    assert E(bytes(v)) is None                             # a descriptor size other than 0x28


def test_d5_a_group_of_two_ids_names_each_entry(monkeypatch, capsys):
    rows = [(struct.pack("<HH", 0x40, 0) + b"\x01" * 8, _desc(0xA8, 0x1E0)),
            (struct.pack("<HH", 0x40, 0) + b"\x02" * 8, _desc(0xA8, 0x180)),
            (struct.pack("<HH", 0x40, 0) + b"\x03" * 8, b"\x07" * 0x70),
            (struct.pack("<HH", 0x20, 0) + b"\x04" * 8, b"\x00" * 32)]
    monkeypatch.setattr(F, "walk_bplus", lambda *a, **k: rows)
    d = F.cmd_oid_detail(None, 0, 4096, None, {0x777: [1]}, 3, 14, 0x777)
    assert d["attributes"]["0x40"]["schema"] == ["0x180", "0x1e0"]
    assert [e.get("schema") for e in d["attributes"]["0x40"]["entries"]] == ["0x1e0", "0x180", None]
    assert d["attributes"]["0x20"]["schema"] == [] and "schema" not in d["attributes"]["0x20"]["entries"][0]
    capsys.readouterr()
    F._print_oid_detail(d)
    out = capsys.readouterr().out
    assert "— Schema 0x180, 0x1e0 — 3 entries" in out and out.count("    Schema:           ") == 2
    assert "Type 0x20 (Reverse Index) — 1 entry" in out


def test_d5_images():
    img = _img("step1/win11refsmini.raw")
    rc, out, err = _run(img, "details", "0x701")
    assert rc in (0, 2), err[-600:]
    t10 = [ln for ln in out.splitlines() if "Type 0x10" in ln]
    assert t10 and "— Schema 0x1f0 —" in t10[0], t10
    assert "Schema 0x120" not in out
    img = _img("step1/win10refsmini.raw")
    rc, out, err = _run(img, "details", "0x7")
    assert "— Schema" not in out


def test_d5_labM_mixed_group():
    img = _img("step8/labM_after_rebuilt.raw")
    rc, out, err = _run(img, "details", "0x520")
    assert "Schema 0x180, 0x1e0" in out and out.count("Schema:") == 4, out[-2000:]


# ═══ F1210B (2026-12-10): three `mlog` output defects the tool comparison found, and the review's tool texts ═══════
# (analysis/reports/v1.14.3/phaseF/tool/F1210B.md: NAME, EARLIER, PATHTODAY, the review's W1 / O2 / I1 / I2 / Y8)

from test_1132_g1_mlog import rec, comp_row, csv_rows, run as _g1run   # noqa: E402
from test_1132_g1b_mlog import (split_txn, change_txn, objlink_key, objlink_value,  # noqa: E402
                                PATHS, log_of as _log_of)

# labW_A3 Records[582]'s value 0 (an InsertRow into data.txt's table, after its stream `notes`'s key is deleted): no
# name; the scan read "0" U+0200 at +0x26
_V0_MARKER3 = bytes.fromhex(
    "2800000000000000" "03000000000000000000" "0c000200200000000100080028000000" "0e0018003000"
    "0002000000000000" "00f0000000000000" "0800000000000000" "0800000000000000" "0100000000000000")


def _stream_key(name, q0=0x6a):
    return struct.pack("<QIHH", q0, 0x80000002, 0xB0, 5) + name.encode("utf-16-le")


def test_f1210b_name_another_key_form_is_no_name():
    assert len(_V0_MARKER3) == 0x50
    r = F.parse_mlog_deep_record(bytes(rec(0x01, [], [_V0_MARKER3, b"\0\x10" + b"\0" * 38, b"\0" * 4, b"\x04\0"],
                                           flags=0)), F.REDO_OPS_V314)
    assert r["filename"] == "", r["filename"]


def test_f1210b_name_the_two_key_forms_that_hold_a_name():
    r = F.parse_mlog_deep_record(bytes(rec(0x01, [], [_stream_key("hidden_7326"), b"\0" * 40, b"\0" * 4, b"\x04\0"],
                                           flags=0)), F.REDO_OPS_V314)
    assert r["filename"] == "hidden_7326" and r.get("name_kind") == "stream", r
    r = F.parse_mlog_deep_record(bytes(rec(0x01, [], [objlink_key(DIR_A, "wsltests"), objlink_value(DIR_A, "wsltests"),
                                                      b"\0" * 4, b"\0" * 2], flags=0)), F.REDO_OPS_V314)
    assert r["filename"] == "wsltests" and r.get("name_kind") is None, r


def test_f1210b_name_a_streams_key_does_not_name_the_row(monkeypatch, tmp_path):
    """A row whose only name is a named stream's key shows the directory, not `dirA/<stream>` (win11refs2g printed
    `test/hidden_1514`, a stream of test/xbpt_tango_archive_828215.dat)."""
    blk = [[rec(0x03, [comp_table(DIR_A), comp_row("data.txt")], [b"\0" * 8], flags=1),
            rec(0x01, [], [_stream_key("hidden_1514"), b"\0" * 40, b"\0" * 4, b"\x04\0"], flags=2)]]
    rc, out, err = _g1run(monkeypatch, _log_of(tmp_path, [blk]), "mlog", "--csv", paths=PATHS)
    rows = csv_rows(out)
    assert len(rows) == 1 and rows[0]["Name"] == "" and rows[0]["PathToday"] == "dirA", rows
    rc, out, err = _g1run(monkeypatch, _log_of(tmp_path, [blk]), "mlog", "--parse", paths=PATHS)
    assert 'name: "hidden_1514" (a named stream, in a table embedded in a row of dirA)' in out, out[-1500:]


def test_f1210b_name_labw_a3_seq_121():
    img = _img("step8v2/labW_A3.raw")
    rc, out, err = _run(img, "mlog", "--csv", "-")
    rows = {r["Seq"]: r for r in csv.DictReader(io.StringIO(out))}
    r = rows["121"]
    assert (r["DerivedAction"], r["Name"], r["PathToday"], r["ParentPathToday"]) == ("STREAM_UPD", "", "labW/d1",
                                                                                     "labW"), r
    rc, out, err = _run(img, "mlog", "--parse", "-v")
    assert "Ȁ" not in out


def test_f1210b_earlier_path_today_rule():
    P = F._PathMap(F.KNOWN_SYSTEM_OIDS) if hasattr(F, "_PathMap") else {}
    P.update({0x600: ".", 0x701: "/System Volume Information", 0x705: "/test"})
    assert F._mlog_path_today(0x705, P, None, True) == "<earlier volume 0x705>"
    assert F._mlog_path_today(0x706, P, None, True) == "<earlier volume 0x706>"
    assert F._mlog_path_today(0x600, P, None, True) == "<earlier volume 0x600>"   # the root: its OID is fixed, the earlier root is not today's
    assert F._mlog_path_today(0x705, P, None, False) == "test"           # the log in use, an earlier log of this volume


def test_f1210b_earlier_volume_rows_take_no_path_from_todays_tree():
    """win11refs2gtargeted_reformated: the earlier volume's `link1_to_file1.txt` was printed in today's `test` (0x705)
    and its 0x702 (`wsltests` there) as today's `System Volume Information/ClientRecoveryPasswordRotation`."""
    img = _img("step6/win11refs2gtargeted_reformated.raw")
    rc, out, err = _run(img, "mlog", "--earlier-logs", "--csv", "-")
    rows = list(csv.DictReader(io.StringIO(out)))
    assert len(rows) == 119 and {r["EarlierLogOf"] for r in rows} == {"earlier volume"}
    link1 = [r for r in rows if r["Name"] == "link1_to_file1.txt"]
    assert [(r["PathToday"], r["ParentPathToday"]) for r in link1] == [
        ("<earlier volume 0x705>/link1_to_file1.txt", "<earlier volume 0x705>")], link1
    assert not [r for r in rows if r["PathToday"].startswith(("test/", "System Volume Information"))]
    assert any(r["PathToday"] == "<earlier volume 0x600>/hardlinktests" and r["DerivedAction"] == "CREATE"
               for r in rows)                                          # the earlier root, not today's "."
    rc, out, err = _run(img, "mlog", "--earlier-logs", "--parse")
    assert '"testfifo" (Directory)' in out and "ClientRecoveryPasswordRotation, Directory" not in out
    rc, out, err = _run(img, "mlog", "--csv", "-")
    assert "<earlier volume" not in out                                    # the log in use is today's volume


def test_f1210b_pathtoday_a_moved_files_row_has_no_path(monkeypatch, tmp_path):
    """The row shows the old entry (Name t.bin, OID dirA, the text label); the old name names nothing after the move,
    so PathToday / ParentPathToday are empty (they read dirA/t.bin, dirA); the new name and directory are in the text
    detail and `--json` Entries.Pairs."""
    blk = _blocks(split_txn(DIR_A, "t.bin", 4), change_txn(DIR_A, "t.bin", 4, DIR_B, "u.bin"))
    rows = _csv(monkeypatch, tmp_path, blk)
    assert len(rows) == 1 and rows[0]["DerivedAction"] == "MOVE_AND_RENAME", rows
    assert (rows[0]["PathToday"], rows[0]["ParentPathToday"], rows[0]["Name"], rows[0]["OID"]) == (
        "", "", "t.bin", "0x700"), rows[0]
    prow, out = _parse(monkeypatch, tmp_path, blk)
    assert prow == [("MOVE_AND_RENAME", "dirA → t.bin  (parent 0x700 → 0x800: t.bin → u.bin)")], prow


def test_f1210b_pathtoday_labw_a3_b01_b02_b06_b07():
    img = _img("step8v2/labW_A3.raw")
    rc, out, err = _run(img, "mlog", "--csv", "-")
    rows = {r["Seq"]: r for r in csv.DictReader(io.StringIO(out))}
    got = {s: (rows[s]["DerivedAction"], rows[s]["PathToday"], rows[s]["ParentPathToday"], rows[s]["Name"],
               rows[s]["OID"]) for s in ("200", "202", "204", "205")}
    assert got == {"200": ("RENAME", "", "", "f1.txt", "0x70c"),               # B01 p1\f1 -> p1\g1
                   "202": ("MOVE", "", "", "f2.txt", "0x70c"),                 # B02 p1\f2 -> p2\f2
                   "204": ("RENAME", "", "", "p1", "0x70b"),                   # B06 the directory p1 -> q1
                   "205": ("MOVE", "", "", "q1", "0x70b")}, got                # B07 q1 into p2
    assert rows["203"]["PathToday"] == "<unlinked 0x70c>/f3.txt"               # DELETE (its move only after `also`)


def test_f1210b_pathtoday_unpaired_rename_has_no_path():
    """A 3.4 directory's rename is read from its directory sets only (names not paired)."""
    img = _img("step1/win10refsmini.raw")
    rc, out, err = _run(img, "mlog", "--csv", "-")
    r = [r for r in csv.DictReader(io.StringIO(out)) if r["DerivedAction"] == "RENAME"]
    assert [(x["PathToday"], x["ParentPathToday"], x["Name"]) for x in r] == [("", "", "cia")], r


def test_f1210b_review_tool_texts():
    """The phase F review's tool texts (REVIEW_FIX.md, 'For the lead'): W1, O2, I1, I2."""
    mh = " ".join(F.CMD_HELP["mlog"]["desc"])
    assert "(each writable mount begins a generation;" in mh and "each mount begins" not in mh
    assert "0x2d on Insider 29683 / 29716, said on stderr" in mh
    uh = " ".join(F.CMD_HELP["usn"]["desc"])
    assert ("last close record that is not a deletion, for a file closed when the volume was captured (an open "
            "file's can name a record without CLOSE)") in uh
    assert "Every writable mount begins the next generation" in F.mlog_past_end.__doc__
    assert "0x29 (22621.378 /" in F._redo_ops_for_version.__doc__ and "refused with 0xC0000427" in \
        F._redo_ops_for_version.__doc__
    img = _img("step4/win1121h2test.raw")
    rc, out, err = _run(img, "mlog")
    assert ("drivers dispatch the 3.14 table's operations up to 0x23 (21H2) or 0x29 (22H2, 23H2), a few under other "
            "names, and replay 0x17, which 3.14 refuses.") in err, err[-800:]
