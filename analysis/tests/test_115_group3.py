"""1.15.0, group 3 (analysis/reports/v1.15/group3/RESULT_group3.md): the log rows -- one row per operation, in the
log's own order, with the order of times (analysis/reports/v1.15/design/DESIGN_LOG_ROWS.md 2.1, 4.2, 5).

Each test of a change fails on the tool before the group (d590dd36); the controls pass on both.
FOREFST_UNDER_TEST names another copy of the tool to run (the group's working copy, before its install)."""
import csv
import importlib.util
import io
import json
import os
import subprocess
import sys

import pytest

from _repo import REPO                                   # layout-independent; see _repo.py
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_image_holes_and_page_refs import _corpus_image  # noqa: E402

FOREFST = os.environ.get("FOREFST_UNDER_TEST") or os.path.join(REPO, "forefst.py")
csv.field_size_limit(10 ** 9)


def _img(rel):
    p = _corpus_image(rel)
    if not p or not os.path.exists(p):
        pytest.skip("%s not in this tree" % rel)
    return p


def _run(*args, timeout=1800):
    r = subprocess.run([sys.executable, "-B", FOREFST] + list(args), capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout, r.stderr


_MOD = []


def _tool():
    if not _MOD:
        spec = importlib.util.spec_from_file_location("forefst_under_test_g3", FOREFST)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _MOD.append(mod)
    return _MOD[0]


# ── the row rule on planted transactions (DESIGN_LOG_ROWS.md 2.1) ───────────────────────────────────────────────────

_NAMED = ("CREATE", "RENAME", "MOVE", "MOVE_AND_RENAME", "DELETE", "ENTRY_REMOVE")


def _fact(cls, t=0, user=(), chg=(), named=None):
    return {"class": cls, "time": t, "user": set(user), "chg": set(chg),
            "named": cls in _NAMED if named is None else named}


def _rows(facts, starts=(0,), ends=(), cross=True):
    g, tm, src = _tool()._mlog_group_rows(facts, set(starts), set(ends), cross)
    assert sorted(i for x in g for i in x) == list(range(len(facts))), "a transaction is lost or in two rows"
    return g, tm, src


def test_a_transaction_without_a_time_on_another_directory_is_a_row_of_its_own():
    """A rename in directory 0x700 (no time), a transaction without a time on directory 0x800, the rename's update
    (time 9, directory 0x700), then one without a time on no user table. Until 1.15.0 all four were one row."""
    f = [_fact("RENAME", 0, {0x700}, {0x700}), _fact("STREAM_UPD", 0, {0x800}), _fact("MODIFY", 9, {0x700}),
         _fact("ALLOCATE", 0)]
    g, tm, src = _rows(f)
    assert g == [[0], [1], [2, 3]] and tm == [0, 0, 9] and src == ["", "", "own"]
    # the same directory: one row, dated by the update that follows the rename
    f[1] = _fact("STREAM_UPD", 0, {0x700})
    g, tm, src = _rows(f)
    assert g == [[0, 1, 2, 3]] and tm == [9] and src == ["follow"]
    # a timed transaction on another table starts a row; the one with the same time joins that row
    f[1] = _fact("STREAM_UPD", 9, {0x800})
    assert _rows(f)[:2] == ([[0], [1, 2, 3]], [0, 9])


def test_rule_3_b_and_c_as_their_words_say():
    """A row that touches no user table does not take a transaction without a time on a directory (3 b); the timed
    transaction on that directory then joins the new row (3 c)."""
    f = [_fact("MODIFY", 5), _fact("MODIFY", 5), _fact("STREAM_UPD", 0, {0x701}), _fact("MODIFY", 7, {0x701})]
    assert _rows(f)[:2] == ([[0, 1], [2, 3]], [5, 7])


def test_a_row_ends_where_the_log_is_not_continuous():
    f = [_fact("MODIFY", 5, {0x701}), _fact("MODIFY", 0, {0x701}), _fact("MODIFY", 5, {0x701})]
    assert _rows(f, ends=(1,))[:2] == ([[0], [1, 2]], [5, 5])
    assert _rows(f)[:2] == ([[0, 1, 2]], [5])                   # control: continuous, one row
    # a move does not join its table move over such a place
    m = [_fact("TABLE_REPARENTED", 0, {0x700}, named=False), _fact("MOVE", 0, {0x700}, {0x700})]
    assert _rows(m)[0] == [[0, 1]] and _rows(m, ends=(1,))[0] == [[0], [1]]


def test_a_payloads_end_ends_no_row_except_in_the_earlier_logs_view():
    """Payload 1 = [RENAME(5 in its own records: no time), MODIFY 9], payload 2 = [MODIFY -, MODIFY 9, MODIFY 12],
    payload 3 = [MODIFY 12]."""
    f = [_fact("RENAME", 0, {0x700}, {0x700})] + [_fact("MODIFY", t, {0x700}) for t in (9, 0, 9, 12, 12)]
    assert _rows(f, starts=(0, 2, 5))[0] == [[0, 1, 2, 3], [4, 5]]
    assert _rows(f, starts=(0, 2, 5), cross=False)[0] == [[0, 1], [2, 3], [4], [5]]


def test_a_creation_keeps_its_own_time_until_an_update_gives_one():
    # the parent's update with the creation's time joins, on another table (rule 3 a): the row's time is then that
    # update's (rule 5: the first transaction that joins with a time), the same value here
    f = [_fact("CREATE", 5, {0x701}, {0x701}), _fact("MODIFY", 5, {0x600}), _fact("MODIFY", 0, {0x701})]
    assert _rows(f) == ([[0, 1, 2]], [5], ["follow"])
    # a creation followed by its update with another time, on its directory: the update's time (rule 5)
    f = [_fact("CREATE", 5, {0x701}, {0x701}), _fact("MODIFY", 6, {0x701})]
    assert _rows(f) == ([[0, 1]], [6], ["follow"])
    # a creation alone
    assert _rows([_fact("CREATE", 7, {0x700}, {0x700})]) == ([[0]], [7], ["own"])


def test_nothing_joins_a_deletion_and_a_table_move_starts_its_move():
    f = [_fact("RENAME", 0, {0x700}, {0x700}), _fact("MODIFY", 9, {0x700}), _fact("MODIFY", 0, {0x700}),
         _fact("MODIFY", 12, {0x700}), _fact("TABLE_REPARENTED", 0, {0x700}, named=False),
         _fact("MOVE", 0, {0x700}, {0x700}), _fact("MODIFY", 15, {0x700}), _fact("DELETE", 0, {0x700}, {0x700}),
         _fact("MODIFY", 0, {0x700})]
    g, tm, src = _rows(f)
    assert g == [[0, 1, 2], [3], [4, 5, 6], [7], [8]] and tm == [9, 12, 15, 0, 0]
    assert src == ["follow", "own", "follow", "", ""]


def test_the_transactions_of_a_payload():
    F = _tool()
    recs = [{"txn_start": s} for s in (False, False, True, False, True)]
    assert F._mlog_transactions(recs) == [[0, 1], [2, 3], [4]]      # the first piece goes on from the payload before
    assert F._mlog_transactions([{"txn_start": True}]) == [[0]] and F._mlog_transactions([]) == []


def test_the_logs_segments_on_made_up_records(monkeypatch):
    """An area of 10 blocks: a mount (another generation, where the one before ends), missing records, the wrap (the
    next generation at block 0 after the area's last block: continuous), and a next generation at block 0 that is
    not a wrap."""
    F = _tool()
    monkeypatch.setattr(F, "mlog_data_range", lambda info, ctrl, cs: (100, 110))

    class _S:
        pass

    def segs(own):
        sp = _S()
        sp.own = own
        lsns, seg, gap = F.mlog_payload_positions(None, None, 4096, sp,
                                                  [{"plcn": 100 + (l & 0xffffffff), "block": 0} for l, _n in own])
        assert lsns == [l for l, _n in own]
        return seg, gap

    g = lambda gen, off: (gen << 32) | off                    # noqa: E731
    assert segs([(g(1, 0), 1), (g(1, 1), 2), (g(1, 3), 1)]) == ([0, 0, 0], [False] * 3)
    assert segs([(g(1, 0), 1), (g(1, 1), 1), (g(2, 2), 1)]) == ([0, 0, 1], [False, False, False])     # a mount
    assert segs([(g(1, 0), 1), (g(1, 5), 1)]) == ([0, 1], [False, True])                               # records missing
    assert segs([(g(1, 8), 1), (g(1, 9), 1), (g(2, 0), 1), (g(2, 1), 1)]) == ([0, 0, 0, 0], [False] * 4)   # the wrap
    assert segs([(g(1, 7), 1), (g(1, 8), 1), (g(2, 0), 1)]) == ([0, 0, 1], [False, False, True])


# ── the order of times (DESIGN_LOG_ROWS.md 4.2) ─────────────────────────────────────────────────────────────────────

def _order(times):
    return [x[0] for x in _tool().mlog_time_order(times)]


def test_a_time_set_into_the_future_does_not_put_the_rows_after_it_behind():
    """Two rows dated far ahead among rows of one day (a public image holds two rows dated 2099): they are ahead, and
    every row after them keeps its own order."""
    t = [10, 11, 9000, 9001, 12, 13, 14, 15]
    assert _order(t) == ["", "", "ahead", "ahead", "", "", "", ""]
    b = _tool().mlog_time_order(t)
    assert b[2][1:] == (1, 4) and b[3][1:] == (1, 4)             # between the rows dated 11 and 12
    assert b[4][1:] == (None, None)                              # a row in order gets no bound


def test_a_row_behind_and_a_row_without_a_time_get_the_two_times_around_them():
    t = [10, 11, 5, 0, 12]
    assert _order(t) == ["", "", "behind", "no time", ""]
    b = _tool().mlog_time_order(t)
    assert b[2][1:] == (1, 4) and b[3][1:] == (1, 4)
    assert _tool().mlog_time_order([0, 5])[0] == ("no time", None, 1)       # nothing in order before it
    # a log with no dated row, and an empty one
    assert _tool().mlog_time_order([0, 0]) == [("no time", None, None)] * 2 and _tool().mlog_time_order([]) == []
    assert _tool().mlog_time_order([5, 0])[1] == ("no time", 0, None)       # nothing in order after it


def test_a_row_with_its_true_time_is_not_left_out_for_two_rows_stamped_just_before():
    """A creation at 100 after a row at 98, then a row that carries an older time (40) and one stamped a little
    earlier (99). Two runs are as long (98, 100, 101, 102 and 98, 99, 101, 102): the one that keeps the earlier rows
    is taken, so the creation stays in order and the two others are behind."""
    assert _order([98, 100, 40, 99, 101, 102]) == ["", "", "behind", "behind", "", ""]
    # the limit the pages state: when TWO rows after it were stamped earlier and both lengthen the run, the row with
    # its true time reads ahead
    assert _order([10, 100, 40, 99, 101, 102]) == ["", "ahead", "", "", "", ""]


def test_a_time_ahead_that_the_log_passes_later_does_not_put_the_rows_between_behind():
    t = [10, 11, 500, 12, 13, 14, 15, 16, 600]
    assert _order(t) == ["", "", "ahead", "", "", "", "", "", ""]


def test_many_rows_with_one_same_time_count_once():
    """Files' times set at once to one value cannot be taken for the log's order: the run is strict."""
    t = [50, 50, 50, 50, 10, 11, 12]
    assert _order(t) == ["ahead", "ahead", "ahead", "ahead", "", "", ""]


# ── the outputs, on the public images ───────────────────────────────────────────────────────────────────────────────

_COLS = ["Seq", "Part", "Parts", "Payloads", "LSN", "Timestamp", "TimeSource", "TimeBefore", "TimeAfter",
         "NameChangeTime", "DerivedAction", "FileName", "FileRef", "WindowsFileId128", "ParentOID", "ParentPathToday",
         "NewFileName", "NewParentOID",
         "NewParentPathToday", "TableOID", "TablePathToday", "Transactions", "RecordCount", "Opcodes", "OpcodesHex", "PLCN", "Block",
         "RedoBlock", "PastLogEnd", "LogStart", "AfterCheckpoint"]
_MINI = "step1/win10refsmini.raw"


def _csv_rows(text):
    return list(csv.DictReader(io.StringIO(text)))


def test_the_rows_of_the_small_image_and_their_columns():
    """`win10refsmini`: 56 log payloads, 115 transactions, 28 rows (it listed 56 rows, one per payload)."""
    rc, out, err = _run(_img(_MINI), "mlog", "--csv")
    assert rc == 0, err[-2000:]
    rows = _csv_rows(out)
    assert list(rows[0]) == _COLS and len(rows) == 28
    assert sum(int(r["Transactions"]) for r in rows) == 115 and sum(int(r["RecordCount"]) for r in rows) == 246
    # (the review of 2026-12-18, F4) the log never wrapped: its first record opens a mount session (its previous-record
    # field is 0), so no earlier part of the first row's operation can be gone
    assert [r["LogStart"] for r in rows] == ["false"] * 28
    dele = [r for r in rows if r["DerivedAction"] == "DELETE"]
    assert len(dele) == 1 and dele[0]["FileName"] == "supersecret.txt" and dele[0]["ParentOID"] == "0x704"
    assert dele[0]["Timestamp"] == "" and dele[0]["TimeSource"] == ""           # a deletion borrows no time
    assert dele[0]["TimeBefore"] < dele[0]["TimeAfter"] and dele[0]["TimeBefore"].startswith("2026-05-14T10:59:34")
    behind = [r for r in rows if r["TimeSource"].endswith("behind the log's order")]
    assert len(behind) == 3 and all(r["TimeBefore"] > r["Timestamp"] for r in behind)
    assert all(not (r["TimeBefore"] or r["TimeAfter"]) for r in rows if r["Timestamp"] and r not in behind)
    lsn = [int(r["LSN"], 16) for r in rows]
    assert lsn == sorted(lsn)


def test_the_json_gives_the_csvs_rows_and_each_record_its_row():
    rc, out, err = _run(_img(_MINI), "mlog", "--json")
    assert rc == 0, err[-2000:]
    d = json.loads(out)
    assert "Transactions" not in d and d["RowCounts"] == {
        "Rows": 28, "WithTime": 27, "WithoutTime": 1, "BehindLogOrder": 3, "AheadOfLogOrder": 0, "LogPayloads": 56,
        "Transactions": 115}
    rows = _csv_rows(_run(_img(_MINI), "mlog", "--csv")[1])
    for c, t in zip(rows, d["LogRows"]):
        for k, v in c.items():
            j = t[k]
            j = ";".join(j) if isinstance(j, list) else ("true" if j is True else "false" if j is False
                                                         else "" if j is None else str(j))
            assert j == v, (k, v, j)
    at = {}
    for t in d["LogRows"]:
        ids = t.get("RecordIndices") or list(range(t["FirstRecordIndex"], t["FirstRecordIndex"] + t["RecordCount"]))
        for i in ids:
            assert i not in at, "a record is in two rows"
            at[i] = (t["Seq"], t["Part"])
    assert len(at) == len(d["Records"]) == 246                                   # every record in exactly one row
    assert all(at[i] == (r["Seq"], r["Part"]) for i, r in enumerate(d["Records"]))
    ent = [t for t in d["LogRows"] if t["DerivedAction"] == "DELETE"][0]["Entries"]
    assert ent["Removed"] == [{"ParentOID": "0x704", "FileName": "supersecret.txt"}]


def _names_outside_their_directory(d):
    """The rows of an `mlog --json` document that give a name a directory (ParentOID) none of their records puts it
    in: no record of the row carries the name as a key of that table, and no entry the row lists names it there."""
    bad = []
    for t in d["LogRows"]:
        if not (t["FileName"] and t["ParentOID"]):
            continue
        ids = t.get("RecordIndices") or list(range(t["FirstRecordIndex"], t["FirstRecordIndex"] + t["RecordCount"]))
        recs = [d["Records"][i] for i in ids]
        there = {(r.get("TableOID") or r.get("InheritedTableOID"), r["Key"]) for r in recs if r.get("Key")}
        e = t["Entries"]
        there |= {(x["ParentOID"], x["FileName"]) for x in e["Added"] + e["Removed"] + e["Pairs"]}
        if (t["ParentOID"], t["FileName"]) not in there:
            bad.append((t["Seq"], t["Part"], t["FileName"], t["ParentOID"]))
    return bad


@pytest.mark.parametrize("rel", [_MINI, "step1/win11refsmini.raw"])
def test_a_name_is_given_no_directory_its_records_do_not_put_it_in(rel):
    """A row of several transactions can hold a name written in another table than the row's first user table. On
    `win10refsmini` the first row holds the format's transactions on the root (0x600) and the name `File System
    Metadata`, written in the system table 0x520: the row keeps the name and gives it no directory and no path today
    (it read `. -> File System Metadata`, an entry of the root)."""
    rc, out, err = _run(_img(rel), "mlog", "--json")
    assert rc == 0, err[-2000:]
    d = json.loads(out)
    named = [t for t in d["LogRows"] if t["FileName"] and t["ParentOID"]]
    assert len(named) >= 7 and _names_outside_their_directory(d) == []
    if rel == _MINI:
        fsm = [t for t in d["LogRows"] if t["FileName"] == "File System Metadata"]
        assert len(fsm) == 1 and fsm[0]["ParentOID"] is None and fsm[0]["ParentPathToday"] is None
        assert fsm[0]["TableOID"] == "0x600" and fsm[0]["Seq"] == 1
        text = _run(_img(rel), "mlog", "--parse")[1]
        assert "] File System Metadata  " in text and ". → File System Metadata" not in text


def test_the_text_view_says_what_a_row_without_a_time_lies_between_and_v_prints_the_columns():
    rc, out, err = _run(_img(_MINI), "mlog", "--parse", "-v")
    assert rc == 0, err[-2000:]
    assert "  Log payloads: 56; transactions: 115; rows: 28" in out
    assert "  (27 with a time, 1 without, 3 behind the log's order, 0 ahead of it)" in out
    line = [ln for ln in out.splitlines() if ln.startswith("  [DELETE")]
    assert len(line) == 1 and "(no time: between 2026-05-14T10:59:34" in line[0] and "supersecret.txt" in line[0]
    assert out.count("behind the log's order: between ") == 3
    for c in _COLS:                                                              # each column a label of the text
        assert ("\n      %s:" % c) in out, c
    assert "also " not in out.split("Action summary")[0].replace("also added ciao", "")


def test_the_timeline_lists_every_log_row_and_places_those_out_of_the_logs_order():
    rc, out, err = _run(_img(_MINI), "timeline", "--source", "MLOG", "--csv")
    assert rc == 0, err[-2000:]
    rows = _csv_rows(out)
    assert list(rows[0]) == ["Timestamp", "TimeSource", "TimeBefore", "TimeAfter", "Source", "FileRef",
                             "WindowsFileId128", "TableOID", "FileName", "ParentOID", "ParentPathToday", "Event"]
    assert len(rows) == 28                                                       # it listed the dated payloads only
    dele = [r for r in rows if r["Event"].startswith("DELETE")]
    assert len(dele) == 1 and dele[0]["Timestamp"] == "" and dele[0]["FileRef"] == "0x704:0x2"
    assert dele[0]["TimeSource"] == ""            # no time shown: no source, as in `mlog --csv`
    i = rows.index(dele[0])
    assert rows[i - 1]["Timestamp"] <= dele[0]["TimeAfter"] and dele[0]["TimeBefore"] <= rows[i + 1]["Timestamp"]
    placed = [r for r in rows if r["TimeBefore"] or r["TimeAfter"]]
    assert len(placed) == 4
    in_order = [r["Timestamp"] for r in rows if r not in placed]
    assert in_order == sorted(in_order)
    assert "placed by the log's order" in err and "are left out" not in err


def test_the_two_larger_public_images_have_the_designs_row_counts():
    """`win11refs8g`: 2,917 rows (2,303 with a time; 371 behind, 5 ahead: the two rows dated 2099 among them);
    the public sample: 8,252 (6,318; 1,331; 1). DESIGN_LOG_ROWS.md 2.3 and 4.1."""
    for rel, want in (("step6/win11refs8g.raw", (2917, 2303, 614, 371, 5)),
                      ("step5/win11refstestmftecmd.raw", (8252, 6318, 1934, 1331, 1))):
        rc, out, err = _run(_img(rel), "mlog", "--csv")
        assert rc in (0, 2), err[-2000:]
        rows = _csv_rows(out)
        got = (len(rows), sum(1 for r in rows if r["Timestamp"]), sum(1 for r in rows if not r["Timestamp"]),
               sum(1 for r in rows if r["TimeSource"].endswith("behind the log's order")),
               sum(1 for r in rows if r["TimeSource"].endswith("ahead of the log's order")))
        assert got == want, (rel, got)
        if rel.endswith("8g.raw"):
            far = [r for r in rows if r["Timestamp"].startswith("2099")]
            assert len(far) == 2 and all(r["TimeSource"].endswith("ahead of the log's order") for r in far)
            assert all(r["TimeBefore"].startswith("2026-07-05") and r["TimeAfter"].startswith("2026-07-05") for r in far)


# ── the proofs of DESIGN_LOG_ROWS.md section 7, on the tool's own outputs ───────────────────────────────────────────

def _ticks(s):
    import datetime
    d, _, frac = s.rstrip("Z").partition(".")
    dt = datetime.datetime.strptime(d, "%Y-%m-%dT%H:%M:%S") - datetime.datetime(1601, 1, 1)
    return (dt.days * 86400 + dt.seconds) * 10 ** 7 + int((frac + "0000000")[:7])


def _mlog_csv(rel):
    rc, out, err = _run(_img(rel), "mlog", "--csv")
    assert rc in (0, 2), err[-2000:]
    rows = _csv_rows(out)
    for r in rows:
        r["_t"] = _ticks(r["Timestamp"]) if r["Timestamp"] else None
        r["_b"] = _ticks(r["TimeBefore"]) if r["TimeBefore"] else None
        r["_a"] = _ticks(r["TimeAfter"]) if r["TimeAfter"] else None
        r["_state"] = ("no time" if not r["Timestamp"] else "behind" if r["TimeSource"].endswith("behind the log's order")
                       else "ahead" if r["TimeSource"].endswith("ahead of the log's order") else "in order")
    return rows


@pytest.mark.parametrize("rel,want", [("step6/win11refs8g.raw", 154), ("step5/win11refstestmftecmd.raw", 398)])
def test_every_rename_and_move_has_the_journals_time(rel, want):
    """The change journal as a witness: every rename or move row whose new name has ONE RENAME_NEW_NAME time in the
    journal, after the journal's first record, has that time (within 0.1 s) -- none earlier, later or undated."""
    import collections
    rc, out, err = _run(_img(rel), "usn", "--csv")
    assert rc in (0, 2), err[-2000:]
    names, jstart = collections.defaultdict(set), None
    for r in _csv_rows(out):
        x = _ticks(r["Timestamp"])
        jstart = x if jstart is None or x < jstart else jstart
        if "RENAME_NEW_NAME" in r["Reason"]:
            names[r["FileName"]].add(x)
    res, seen = collections.Counter(), 0
    for r in _mlog_csv(rel):
        if r["_state"] == "in order":
            seen = max(seen, r["_t"])
        if not r["NewFileName"] or seen < jstart or len(names.get(r["NewFileName"], ())) != 1:
            continue
        d = (r["_t"] or 0) - next(iter(names[r["NewFileName"]]))
        res["no time" if not r["_t"] else "the journal's time" if abs(d) <= 10 ** 6 else "another time"] += 1
    assert dict(res) == {"the journal's time": want}, dict(res)


def _steps(rel):
    win = {}
    with open(os.path.join(os.path.dirname(_img(rel[0])), rel[1]), encoding="utf-8", errors="replace") as fh:
        for ln in fh:
            p = ln.rstrip("\n").split("|", 2)
            if len(p) == 3 and p[2].startswith("BEGIN "):
                win[p[1]] = [p[0], None]
            elif len(p) == 3 and p[2].startswith("END ") and p[1] in win:
                win[p[1]][1] = p[0]
    return win


_LAB_K = ("step8v3/labR_20_K2.raw", "logsvm/labR/steps.txt",
          "K01,CREATE,k1.txt K04,RENAME,k1.txt K05,MOVE,k1r.txt K06,CREATE,k1_link.txt K12a,RENAME,b "
          "K13,ENTRY_REMOVE,k1_link.txt K14b,DELETE,k1r.txt K15,CREATE,k1.txt K20,CREATE,k2.bin K22,CREATE,k3.txt "
          "K24,CREATE,k2c.bin", (10, 1))
_LAB_B = ("step8v2/labW_A3.raw", "lab1208/labW/steps.txt",
          "B01,RENAME,f1.txt B02,MOVE,f2.txt B03,MOVE_AND_RENAME,f3.txt B04,DELETE,f4.txt B05,ENTRY_REMOVE,f8.txt "
          "B06,RENAME,p1 B07,MOVE,q1 B08,RENAME,f5.txt B09,DELETE,f6.txt B10,DELETE,f7.txt B10,DELETE,g1.txt "
          "B10,DELETE,g5.txt B10,ENTRY_REMOVE,q1", (8, 5))


@pytest.mark.parametrize("lab", [_LAB_K, _LAB_B], ids=["lab-K", "lab-B"])
def test_the_labs_name_changes_are_dated_inside_their_step_or_enclosed(lab):
    """The two labs' written steps (24 name changes): a row in the log's order is dated inside its step (18); a row
    with no time lies between two times that enclose the step (6); none is wrong."""
    rel, steps, exp, (n_in, n_enclosed) = lab
    if not os.path.exists(os.path.join(os.path.dirname(_img(rel)), steps)):
        pytest.skip("the lab's step list is not in this tree")
    win, rows, res = _steps((rel, steps)), _mlog_csv(rel), {"inside": 0, "enclosed": 0}
    for item in exp.split():
        step, cls, name = item.split(",")
        bt, et = _ticks(win[step][0]), _ticks(win[step][1])
        hit = [r for r in rows if r["DerivedAction"] == cls and r["FileName"] == name]
        assert hit, item
        r = next((x for x in hit if x["_t"] is not None and bt <= x["_t"] <= et), hit[-1])
        if r["_state"] == "in order":
            assert bt <= r["_t"] <= et, (item, r["Timestamp"])
            res["inside"] += 1
        else:
            assert (r["_b"] is None or r["_b"] <= et) and (r["_a"] is None or r["_a"] >= bt), (item, r["_state"])
            res["enclosed"] += 1
    assert (res["inside"], res["enclosed"]) == (n_in, n_enclosed), res


def test_a_deletions_two_times_enclose_the_journals_time_of_it():
    """The power-off lab image: the seven deletions the journal dates have no time in the log, and the journal's
    time of each lies between the row's TimeBefore and TimeAfter."""
    rel = "step8v4/labU_07_P0.raw"
    rc, out, err = _run(_img(rel), "usn", "--csv")
    assert rc in (0, 2), err[-2000:]
    jt = {r["FileName"]: _ticks(r["Timestamp"]) for r in _csv_rows(out) if "FILE_DELETE" in r["Reason"]}
    hit = [r for r in _mlog_csv(rel) if r["DerivedAction"] == "DELETE" and r["FileName"] in jt
           and r["FileName"].startswith(("del_G", "d_"))]
    assert len(hit) == 7 and all(r["_state"] == "no time" for r in hit)
    assert all((r["_b"] is None or r["_b"] <= jt[r["FileName"]]) and (r["_a"] is None or jt[r["FileName"]] <= r["_a"])
               for r in hit)


def test_a_call_that_set_the_times_back_is_behind_the_logs_order_where_it_was_made():
    """The lab's call that set a file's four times to 2026-11-03: its row carries the set time, says it is behind the
    log's order, and lies between the two times around the call (the journal dates the call 14:40:22.730)."""
    back = [r for r in _mlog_csv("step8v4/labU_01_T1.raw") if r["Timestamp"].startswith("2026-11-03")]
    assert back and all(r["_state"] == "behind" for r in back)
    call = _ticks("2026-12-17T14:40:22.7301440Z")
    assert any(r["_b"] <= call <= r["_a"] for r in back)
    assert all(r["TimeBefore"].startswith("2026-12-17T14:40") for r in back)


def test_a_table_rebuild_is_not_dated_by_the_data_it_writes_back():
    """An upgraded volume's old objects rebuilt at a later mount (1.14.3, D2b), kept inside the row rule: no
    TABLE_REKEYED row carries the object's earlier times (months before the conversion), on its own transaction or
    on the one that follows it."""
    rows = _mlog_csv("step8/labM_after_rebuilt.raw")
    rk = [r for r in rows if r["DerivedAction"] == "TABLE_REKEYED"]
    assert len(rows) == 126 and len(rk) == 10
    assert sorted({r["Timestamp"][:10] for r in rk if r["Timestamp"]}) == ["2026-11-05"]
    assert sum(1 for r in rk if not r["Timestamp"]) == 8


def _rows_in_process(rel):
    F = _tool()
    f, ps, cs, tr, _roots, obj_map, _vmaj, vmin, _chkp = F.bootstrap(_img(rel), None)
    try:
        redo_ops = F._redo_ops_for_version(vmin)
        info = F.get_mlog_info(f, ps, cs, tr, obj_map)
        vmagic = F.volume_format_magic(f, ps, cs)
        ctrl = F.mlog_control_copies(f, ps, cs, info, magic=vmagic)[0]["ctrl"]
        split = F.MLogSplit(ctrl, earlier=False, magic=vmagic)
        txns = F.extract_mlog_transactions(split.pages(F.scan_mlog_data_area(f, ps, cs, tr, info, ctrl)), redo_ops)
        return F, txns, F.mlog_payload_positions(info, ctrl, cs, split, txns), F.mlog_rows(txns, info, ctrl, cs, split)
    finally:
        f.close()


def _conservation(txns, positions, rows):
    """(records in no row or in two, rows whose records are not consecutive in the log, rows that lie over a place
    where the log is not continuous)."""
    lsns, segs, _gaps = positions
    order = sorted(range(len(txns)), key=lambda p: lsns[p])
    place, n = {}, 0
    for p in order:
        for r in txns[p]["records"]:
            place[id(r)] = (n, segs[p])
            n += 1
    seen, twice, broken, over = set(), 0, 0, 0
    for row in rows:
        at = [place[id(r)] for r in row["records"]]
        twice += sum(1 for r in row["records"] if id(r) in seen)
        seen |= {id(r) for r in row["records"]}
        broken += [a[0] for a in at] != list(range(at[0][0], at[0][0] + len(at)))
        over += len({a[1] for a in at}) > 1
    return (n - len(seen)) + twice, broken, over


def test_every_record_is_in_one_row_and_no_row_lies_over_a_break_of_the_log(monkeypatch):
    """Conservation on the lab image whose log has records missing between generations (55 generations): each record
    in exactly one row, a row's records one after the other in the log's order, no row over a place where the log is
    not continuous. Two planted builds must fail it: one that drops a record, and one that ignores where a
    generation begins (8 rows then lie over such a place)."""
    F, txns, pos, rows = _rows_in_process("step8v4/labU_08_P1.raw")
    assert _conservation(txns, pos, rows) == (0, 0, 0)
    # planted: a record dropped from a row
    cut = [dict(r, records=r["records"][:-1]) if i == 5 else r for i, r in enumerate(rows)]
    assert _conservation(txns, pos, cut)[0] == 1
    # planted: a build that does not end a row where a generation begins
    real = F.mlog_payload_positions
    monkeypatch.setattr(F, "mlog_payload_positions", lambda *a, **k: (lambda l, s, g: (l, [0] * len(s), [False] * len(g)))(*real(*a, **k)))
    _F2, txns2, _pos2, rows2 = _rows_in_process("step8v4/labU_08_P1.raw")
    monkeypatch.undo()
    # (judged with the real positions: the payloads are read in the same order both times)
    assert len(txns2) == len(txns) and _conservation(txns2, pos, rows2)[2] == 8


# ── the rows as a stream (`mlog --json` on a log of any size: the memory bound of `test_1132_red_waveb_mlog.py`'s
# LB66 test is kept with the rows) ───────────────────────────────────────────────────────────────────────────────

def test_the_rows_are_made_as_a_stream_that_holds_the_open_row_only(monkeypatch):
    """`_mlog_rows_iter` on 3,000 planted payloads of two transactions each: it gives the rows of the list rule
    (`_mlog_group_rows`), numbered by the payload each begins in, and it has read no more than a few payloads past
    a row when it gives it (a build that gathers every payload first reads all 3,000 before its first row)."""
    F = _tool()
    monkeypatch.setattr(F, "_mlog_transactions", lambda recs: [[i] for i in range(len(recs))])
    monkeypatch.setattr(F, "_mlog_tx_facts", lambda sub, pth: sub[0]["fact"])
    monkeypatch.setattr(F, "_mlog_entry_changes", lambda recs, paths: {})
    monkeypatch.setattr(F, "classify_mlog_transaction", lambda recs, ent: "MODIFY")
    facts = []
    for p in range(3000):
        d = 0x700 + p % 7
        facts += [_fact("RENAME", 0, {d}, {d}) if p % 3 == 0 else _fact("MODIFY", 1000 + p, {d}),
                  _fact("MODIFY", 0 if p % 5 else 1000 + p, {d})]
    read = [0]

    def source():
        for p in range(3000):
            read[0] = p + 1
            yield ({"plcn": 0x100 + p, "block": 0, "instance": None, "paths": None,
                    "records": [{"fact": facts[2 * p], "timestamp": 0}, {"fact": facts[2 * p + 1], "timestamp": 0}]},
                   p, 0, False)
    want, tms, src = F._mlog_group_rows(facts, set(range(0, 6000, 2)), set())
    got, ahead = [], 0
    for row in F._mlog_rows_iter(source()):
        got.append(row)
        ahead = max(ahead, read[0] - (row["seq"] + row["payloads"] - 1))
    assert [r["transactions"] for r in got] == [len(g) for g in want] and len(got) > 1000
    assert [r["row_time"] for r in got] == tms and [r["time_src"] for r in got] == [s if t else "" for s, t in zip(src, tms)]
    assert [r["seq"] for r in got] == [g[0] // 2 + 1 for g in want]
    begun = {}
    for g in want:
        begun[g[0] // 2 + 1] = begun.get(g[0] // 2 + 1, 0) + 1
    assert all(r["parts"] == begun[r["seq"]] and 1 <= r["part"] <= r["parts"] for r in got)
    assert ahead <= 2, "a row was given only after %d more payloads were read" % ahead


def _in_process(argv, patch=None):
    """One command of the tool under test in this process: (exit code, stdout)."""
    import contextlib
    F = _tool()
    undo = patch(F) if patch else None
    old, out, rc = sys.argv, io.StringIO(), 0
    sys.argv = ["forefst"] + argv
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            try:
                F.main()
            except SystemExit as e:
                rc = e.code or 0
    finally:
        sys.argv = old
        if undo:
            undo()
    return rc, out.getvalue()


def test_the_json_document_is_the_same_when_the_logs_order_cannot_be_streamed():
    """`mlog --json` reads the log one block at a time in the log's order. When a block does not hold the record the
    scan placed there, it holds the payloads and orders them as `--csv` does: the document is the same. Planted: the
    first reading of the records' places gives one record another LSN."""
    img = _img(_MINI)
    made = {"streams": 0, "held": 0, "calls": 0}

    def patch(F, spoil):
        o_pos, o_iter, o_rows = F._mlog_log_positions, F._mlog_rows_iter, F.mlog_rows

        def pos(*a, **k):
            at, ds, bpc = o_pos(*a, **k)
            made["calls"] += 1
            if spoil and made["calls"] == 1:
                k0 = min(at)
                at = dict(at)
                at[k0] = (at[k0][0] ^ (1 << 40),) + at[k0][1:]
            return at, ds, bpc

        def it(*a, **k):
            made["streams"] += 1
            return o_iter(*a, **k)

        def rows(*a, **k):
            made["held"] += 1
            return o_rows(*a, **k)
        F._mlog_log_positions, F._mlog_rows_iter, F.mlog_rows = pos, it, rows

        def undo():
            F._mlog_log_positions, F._mlog_rows_iter, F.mlog_rows = o_pos, o_iter, o_rows
        return undo
    rc, plain = _in_process([img, "mlog", "--json"], lambda F: patch(F, False))
    assert rc == 0 and made["held"] == 0 and made["streams"] == 2          # streamed: the rows are read twice
    made.update(streams=0, held=0, calls=0)
    rc2, spoiled = _in_process([img, "mlog", "--json"], lambda F: patch(F, True))
    assert rc2 == 0 and made["held"] == 1, made
    assert spoiled == plain and len(json.loads(plain)["LogRows"]) == 28


# ── the maintainer's decisions of 2026-12-18 ──────────────────────────────────────────────────────

def test_a_row_without_a_name_gives_its_tables_own_path():
    """A row without a name is its table: TableOID and TablePathToday (the path `files` gives that directory), with no
    ParentOID and no ParentPathToday (those are the directory of a NAME). The text view showed the table's path and
    the CSV and JSON gave only its OID and its parent's path. The same cells in CSV and JSON; `-v` prints it."""
    rc, out, err = _run(_img(_MINI), "mlog", "--csv")
    rows = _csv_rows(out)
    rc, fout, err = _run(_img(_MINI), "files", "--csv")
    dirs = {"0x600": "."}
    for r in csv.DictReader(io.StringIO(fout.lstrip("﻿"), newline="")):
        if r["IsDirectory"] == "true" and r["FileRef"].endswith(":0x0"):
            dirs[r["FileRef"].split(":")[0]] = r["FullPath"]
    bare = [r for r in rows if not r["FileName"] and r["TableOID"]]
    assert len(bare) >= 10 and all(r["ParentOID"] == "" and r["ParentPathToday"] == "" for r in bare)
    known = [r for r in rows if r["TableOID"] in dirs]
    assert len(known) >= 20 and all(r["TablePathToday"] == dirs[r["TableOID"]] for r in known), \
        [(r["Seq"], r["TableOID"], r["TablePathToday"]) for r in known if r["TablePathToday"] != dirs[r["TableOID"]]][:3]
    assert all(bool(r["ParentOID"]) == bool(r["ParentPathToday"]) for r in rows)
    assert all(not r["TablePathToday"] for r in rows if not r["TableOID"])
    d = json.loads(_run(_img(_MINI), "mlog", "--json")[1])
    assert [t["TablePathToday"] or "" for t in d["LogRows"]] == [r["TablePathToday"] for r in rows]
    assert "TablePathToday:" in _run(_img(_MINI), "mlog", "--parse", "-v")[1]


def test_a_time_earlier_than_the_volumes_creation_is_shown_in_the_timeline():
    """`timeline` shows an MLog row's time that is earlier than the volume's creation, as `mlog` does, marks the
    event, places the row by the log's order, and says what is read, what is derived and what the log does not tell
    (until 2026-12-18 it hid the time: "so it is not shown"). Planted on `win10refsmini`: the volume's creation is
    given as 10:58:00, inside the log's times, and the one-day margin is taken away."""
    import datetime
    planted = int((datetime.datetime(2026, 5, 14, 10, 58, 0) - datetime.datetime(1601, 1, 1)).total_seconds()) * 10 ** 7

    def patch(F):
        o_read, o_margin = F.volume_information_read, F.TS_MARGIN_100NS

        def read(*a, **k):
            v, why = o_read(*a, **k)
            v = dict(v or {})
            v["vol_create_time"] = planted
            return v, why
        F.volume_information_read, F.TS_MARGIN_100NS = read, 0

        def undo():
            F.volume_information_read, F.TS_MARGIN_100NS = o_read, o_margin
        return undo
    rc, out = _in_process([_img(_MINI), "timeline", "--source", "MLOG", "--json"], patch)
    d = json.loads(out)
    ev = d["Events"]
    early = [e for e in ev if e["Timestamp"] and e["Timestamp"] < "2026-05-14T10:58:00"]
    assert len(ev) == 28 and len(early) >= 5
    assert all("[time earlier than the volume's creation]" in e["Event"] for e in early)
    assert not [e for e in ev if e not in early and "earlier than the volume" in e["Event"]]
    assert all(e["TimeSource"].startswith(("the row's own records", "the updates that follow it")) for e in early)
    # placed by the log's order: each gives the time after it (the log's first rows have none before them)
    assert all(e["TimeAfter"] and e["TimeAfter"] >= "2026-05-14T10:58:00" for e in early), early[:2]
    assert d["MLogRowsBeforeVolume"] == len(early) and "MLogRowsUndated" not in d
    said = [s["Text"] for s in d["Statements"] if " MLog row(s) carry a time earlier than the volume's creation" in s["Text"]]
    assert len(said) == 1 and said[0].startswith("%d MLog row(s) carry a time earlier" % len(early))
    # (the log's first rows are dated before the planted creation: they bound no row, and the statement on the rows
    # placed by the log's order counts them)
    assert not [e for e in ev if (e["TimeBefore"] or "z") < "2026-05-14T10:58:00"
                or (e["TimeAfter"] or "z") < "2026-05-14T10:58:00"]
    assert [s for s in d["Statements"] if "more carry a time earlier than the volume's creation" in s["Text"]]
    assert "(READ)" in said[0] and "(DERIVED)" in said[0] and "is not told by the log" in said[0]
    # the control: without the planted time no event is marked and nothing is said
    rc, out = _in_process([_img(_MINI), "timeline", "--source", "MLOG", "--json"])
    d = json.loads(out)
    assert not [e for e in d["Events"] if "earlier than the volume" in e["Event"]] and "MLogRowsBeforeVolume" not in d


def test_a_row_that_shows_a_name_it_removed_keeps_its_directory_in_the_timeline():
    """1.15.0 (the maintainer's decision of 2026-12-15): `timeline` gives a row's name and its directory (ParentOID and
    that directory's path today), never a joined path, so a row that shows a name it removed (a deletion, a rename's
    or a move's old name) keeps its directory, as `mlog` gives it; a creation too."""
    img = _img("step1/win11refsmini.raw")
    rc, out, err = _run(img, "timeline", "--fast", "--source", "MLOG", "--csv")
    assert rc == 0, err[-2000:]
    rows = _csv_rows(out)
    gone = [r for r in rows if r["Event"].split(" ")[0] in ("DELETE", "ENTRY_REMOVE", "RENAME", "MOVE",
                                                            "MOVE_AND_RENAME", "MOVE_OR_RENAME") and r["FileName"]]
    dele = [r for r in gone if r["Event"].startswith("DELETE")]
    assert len(dele) == 22 and all(r["ParentOID"] and r["ParentPathToday"] for r in dele), dele[:1]
    made = [r for r in rows if r["Event"].startswith("CREATE") and r["FileName"]]
    assert made and all(r["ParentOID"] and r["ParentPathToday"] for r in made), made[:1]
    assert not [r for r in rows if "/" in r["FileName"]]
    rc, out, err = _run(img, "mlog", "--csv", "-")
    assert rc == 0, err[-2000:]
    mrows = _csv_rows(out)

    def key(r):
        return r["FileName"], r["ParentOID"], r["ParentPathToday"]
    assert sorted(key(r) for r in rows) == sorted(key(r) for r in mrows)


# ── the review of 2026-12-18 (REVIEW_group3.md) ─────────────────────────────────────────────────────────────

def test_v_shows_the_name_changes_own_time_and_the_records_that_gave_the_rows_time():
    """Decided 2026-12-16: `-v` shows the time a name change's own records carry (the object's time before this
    operation) and which records gave the row's time. `win11refsmini`: the directory `New folder`, created at
    06:29:26.36, is renamed `test` at 06:29:29.14. The rename's own records carry the creation's time; the updates
    that follow it give the row's time."""
    img = _img("step1/win11refsmini.raw")
    rc, out, err = _run(img, "mlog", "--csv", "-")
    assert rc == 0, err[-2000:]
    rows = _csv_rows(out)
    ren = [r for r in rows if r["DerivedAction"] == "RENAME" and r["FileName"] == "New folder"]
    assert len(ren) == 1 and ren[0]["NameChangeTime"] == "2026-05-14T06:29:26.3621292Z"
    assert ren[0]["Timestamp"] == "2026-05-14T06:29:29.1475531Z" and ren[0]["TimeSource"] == "the updates that follow it"
    made = [r for r in rows if r["DerivedAction"] == "CREATE" and r["FileName"] == "New folder"]
    assert len(made) == 1 and made[0]["Timestamp"] == ren[0]["NameChangeTime"]      # the object's time before the rename
    # a row that changes no name has none; a deletion's own records carry none
    assert not [r for r in rows if r["NameChangeTime"] and r["DerivedAction"] in ("MODIFY", "STREAM_UPD", "DELETE")]
    # the JSON row gives it too (null when empty)
    rc, jout, err = _run(img, "mlog", "--json")
    jrows = json.loads(jout)["LogRows"]
    assert [r["NameChangeTime"] for r in jrows] == [r["NameChangeTime"] or None for r in rows]
    # -v: each record's own time, and the ones that gave the row's time
    rc, out, err = _run(img, "mlog", "--parse", "-v")
    assert rc == 0, err[-2000:]
    block = out.split("  [RENAME      ] . → New folder")[1].split("\n\n")[0]
    assert "      NameChangeTime:     2026-05-14T06:29:26.3621292Z" in block
    recs = [ln for ln in block.splitlines() if ln.startswith("      0x")]
    assert [ln for ln in recs if "time=2026-05-14T06:29:26.3621292Z" in ln and "(the row's time)" not in ln]
    assert [ln for ln in recs if ln.endswith("time=2026-05-14T06:29:29.1475531Z (the row's time)")]


def _plant_first_rows(first_time, second_time):
    """A patch: the log's first row carries `first_time`, the second `second_time` (0: none); the order of times is
    worked out again with the tool's own function."""
    def patch(F):
        o_rows, o_read, o_margin = F.mlog_rows, F.volume_information_read, F.TS_MARGIN_100NS

        def rows(txns, mlog_info, ctrl, cs, split, cross=True):
            got = o_rows(txns, mlog_info, ctrl, cs, split, cross)
            if cross:
                got[0]["row_time"], got[0]["time_src"] = first_time, "own"
                got[1]["row_time"], got[1]["time_src"] = second_time, "own" if second_time else ""
                for r, (st, b, a) in zip(got, F.mlog_time_order([r["row_time"] for r in got])):
                    r["order"] = st
                    r["time_before"] = got[b]["row_time"] if b is not None else 0
                    r["time_after"] = got[a]["row_time"] if a is not None else 0
            return got
        F.mlog_rows = rows

        def undo():
            F.mlog_rows, F.volume_information_read, F.TS_MARGIN_100NS = o_rows, o_read, o_margin
        return undo
    return patch


def test_a_time_earlier_than_the_volume_bounds_no_other_row_in_the_timeline():
    """The review's F2 and F3. Planted on `win11refsmini`: the log's first row carries a time of 2020 (the volume is
    of 2026), the second none. The first row's time is in the log's order (nothing earlier is carried), so the
    second row took 2020 as its TimeBefore and was listed first, at 2020, before the row it follows in the log."""
    import datetime
    ft2020 = int((datetime.datetime(2020, 1, 1) - datetime.datetime(1601, 1, 1)).total_seconds()) * 10 ** 7
    rc, out = _in_process([_img("step1/win11refsmini.raw"), "timeline", "--fast", "--source", "MLOG", "--json"],
                          _plant_first_rows(ft2020, 0))
    d = json.loads(out)
    ev = d["Events"]
    first, second = ev[0], ev[1]
    assert first["Timestamp"].startswith("2020-01-01") and "[time earlier than the volume's creation]" in first["Event"]
    assert second["Timestamp"] is None and second["Event"].startswith("CREATE")       # the log's order is kept
    for e in (first, second):
        assert e["TimeBefore"] is None and e["TimeAfter"] and e["TimeAfter"].startswith("2026-05-14"), e
    assert not [e for e in ev if (e["TimeBefore"] or "").startswith("2020") or (e["TimeAfter"] or "").startswith("2020")]
    placed = [e for e in ev if e["TimeBefore"] or e["TimeAfter"]]
    said = [x["Text"] for x in d["Statements"] if "are placed by the log's order" in x["Text"]]
    assert len(said) == 1 and said[0].startswith("%d MLog row(s) are placed" % len(placed)), (len(placed), said)
    assert "; 1 more carry a time earlier than the volume's creation" in said[0]
    assert "not a proof of an interval" in said[0]
    assert d["MLogRowsBeforeVolume"] == 1


def test_a_row_that_begins_a_mount_session_is_not_marked_as_the_logs_start(monkeypatch):
    """The review's F4. `LogStart` says an earlier part of the row's operation may be gone. A record whose
    previous-record field is 0 opens a mount session: nothing of its session precedes it. Made-up payloads, each a
    row: the log's first, one in sequence, and one right after missing records; then the first and the last with
    that field at 0."""
    F = _tool()
    monkeypatch.setattr(F, "_mlog_transactions", lambda recs: [[i] for i in range(len(recs))])
    monkeypatch.setattr(F, "_mlog_tx_facts", lambda sub, pth: sub[0]["fact"])
    monkeypatch.setattr(F, "_mlog_entry_changes", lambda recs, paths: {})
    monkeypatch.setattr(F, "classify_mlog_transaction", lambda recs, ent: "MODIFY")

    def starts(opens):
        src = [({"plcn": 0x100 + p, "block": 0, "instance": None, "paths": None,
                 "records": [{"fact": _fact("MODIFY", 1000 + p, {0x700 + p}), "timestamp": 0}]}, lsn, seg, gap)
               for p, (lsn, seg, gap) in enumerate([(0x100000001, 0, False), (0x100000002, 0, False),
                                                    (0x200000009, 1, True)])]
        return [r["log_start"] for r in F._mlog_rows_iter(iter(src), opens=opens)]
    assert starts(None) == [True, False, True]
    assert starts({0x100000001, 0x200000009}) == [False, False, False]
    assert starts({0x100000002}) == [True, False, True]


def test_the_csvs_closing_line_counts_the_whole_log_when_an_id_is_given(tmp_path):
    """The review's F5: `mlog --csv FILE --id` gave the payloads and transactions of the whole log and the time counts
    of the rows kept, in one parenthesis. The line is on stdout: the statements rule (2026-11-12), an export to a FILE."""
    img = _img("step1/win11refsmini.raw")
    rc, out, err = _run(img, "mlog", "--csv", str(tmp_path / "m.csv"), "--id", "0x70b:0x4")
    assert rc == 0, err[-2000:]
    flat = " ".join(out.split())                  # on stdout a statement is wrapped at the text width
    assert flat.count("Wrote ") == 1 and "Wrote 3 rows to " in flat and (
        "(the whole log: log payloads: 145; transactions: 362; rows: 118; 75 with a time, 43 without, 16 behind the "
        "log's order, 0 ahead of it).") in flat, out[-1500:]
    rc, out, err = _run(img, "mlog", "--csv", str(tmp_path / "n.csv"))
    flat = " ".join(out.split())
    assert "Wrote 118 rows to " in flat and (
        "(log payloads: 145; transactions: 362; 75 with a time, 43 without, 16 behind the log's order, 0 ahead of it).") \
        in flat, out[-1500:]


def test_a_log_whose_order_cannot_be_used_says_so_and_exits_2():
    """The review's F6. When a payload lies in a block no record's log position names, the rows stay in block order.
    Nothing said so, and the header reads "in the log's own order". Planted: one record's position is dropped."""
    img = _img(_MINI)

    def patch(F):
        o_pos = F._mlog_log_positions

        def pos(*a, **k):
            at, ds, bpc = o_pos(*a, **k)
            at = dict(at)
            at.pop(sorted(at)[3])
            return at, ds, bpc
        F._mlog_log_positions = pos

        def undo():
            F._mlog_log_positions = o_pos
            del F._FINDINGS[:], F._VIEW_FINDINGS[:]
        return undo
    for argv in (["mlog", "--parse"], ["timeline", "--fast", "--source", "MLOG"]):
        rc, out = _in_process([img] + argv, patch)
        text = " ".join(out.split())
        assert rc == 2, (argv, rc)
        assert "1 payload of this log lies in a block that no record's log position names" in text, argv
        assert "The log's own order could not be used: the rows are read in block order" in text
        rc, out = _in_process([img] + argv)
        assert rc == 0 and "could not be used" not in out, (argv, rc)


def test_the_rule_as_the_help_tells_it_on_three_planted_cases():
    """The review's F8: three cases where the help's words gave other rows than the code. The help now says that a
    transaction that only moves a table starts a row, and gives (c) whole."""
    # a table move (no name changed) after an update on the same directory: a row of its own
    assert _rows([_fact("MODIFY", 5, {0x700}), _fact("TABLE_REPARENTED", 0, {0x700})])[0] == [[0], [1]]
    # a dated update joins a row that has no time and touches no table
    assert _rows([_fact("ALLOCATE", 0), _fact("MODIFY", 9, {0x701})])[0] == [[0, 1]]
    # a row whose only name change is in a system table touches that table: a dated update elsewhere does not join it
    assert _rows([_fact("CREATE", 0, (), {0x520}), _fact("MODIFY", 9, {0x701})])[0] == [[0], [1]]
    rc, out, err = _run("x", "mlog", "-h")
    h = " ".join(out.split())
    assert "and so does one that only moves a file's table (the move that follows it joins that row)" in h
    assert "or it touches no user table, or the row touches no table; otherwise it starts a row" in h
