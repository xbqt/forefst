"""1.15.0, the decided columns (analysis/reports/v1.15/decisions/): the maintainer's decision of 2026-12-15 on the event
commands' path columns -- `FileName` and `ParentPathToday` (with `ParentOID`, `FileRef`), never a joined path; and
`WindowsFileId128` beside `FileRef` in `mlog` and `timeline` -- found coded for `mlog` only on 2026-12-19, and the slip
the decision check found (`deleted --json` gave the CSV's names in another order). The decision check itself
(analysis/verification/check_decisions.py) is run by the gate; its self-test is run here.

Each test of a change fails on the tool before it (4b6e830c); the controls pass on both.
FOREFST_UNDER_TEST names another copy of the tool to run (the working copy, before its install)."""
import csv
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

_MINI = "step1/win11refsmini.raw"                        # small, no journal
_SAMPLE = "step6/win11refs8g.raw"                        # a journal (3,972 records), a log, deleted rows

_TL_COLS = ["Timestamp", "TimeSource", "TimeBefore", "TimeAfter", "Source", "FileRef", "WindowsFileId128", "TableOID",
            "FileName", "ParentOID", "ParentPathToday", "Event"]


def _img(rel):
    p = _corpus_image(rel)
    if not p or not os.path.exists(p):
        pytest.skip("%s not in this tree" % rel)
    return p


def _run(*args, timeout=1800):
    r = subprocess.run([sys.executable, "-B", FOREFST] + list(args), capture_output=True, timeout=timeout)
    return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")


def _rows(*args):
    rc, out, err = _run(*args)
    assert rc in (0, 2), err[-1500:]
    return list(csv.DictReader(io.StringIO(out)))


def _header(*args):
    rc, out, err = _run(*args)
    assert rc in (0, 2), err[-1500:]
    return next(csv.reader(io.StringIO(out.split("\n", 1)[0])))


def _long(ref):
    o, i = ref.split(":")
    return "0x%016x%016x" % (int(o, 16), int(i, 16))


@pytest.fixture(scope="module")
def sample():
    return _img(_SAMPLE)


@pytest.fixture(scope="module")
def usn_rows(sample):
    return _rows(sample, "usn", "--csv")


@pytest.fixture(scope="module")
def timeline_rows(sample):
    return _rows(sample, "timeline", "--csv")


# ---- usn

def test_usn_gives_parent_path_today_in_the_place_of_full_path(sample):
    h = _header(sample, "usn", "--csv")
    assert "FullPath" not in h and "PathToday" not in h
    assert h.index("ParentPathToday") == h.index("ParentOID") + 1 == 11       # FullPath's place
    assert len(h) == 19


def test_usn_parent_path_today_is_the_parents_path_not_joined(usn_rows):
    root = [r for r in usn_rows if r["ParentOID"] == "0x600"]
    assert root and all(r["ParentPathToday"] == "." for r in root)              # the root, as mlog and files give it
    sub = [r for r in usn_rows if r["ParentOID"] not in ("", "0x600") and not r["ParentPathToday"].startswith("<")]
    assert sub
    # never the name joined to the directory
    assert not any(r["FileName"] and r["ParentPathToday"].endswith("/" + r["FileName"]) for r in sub)


def test_usn_parent_path_today_equals_files_parent_path_for_a_live_parent(sample, usn_rows):
    files = _rows(sample, "files", "--csv")
    dir_path = {r["FileRef"].split(":")[0]: r["FullPath"] for r in files if r["IsDirectory"] == "true"}
    checked = 0
    for r in usn_rows:
        p = r["ParentOID"]
        if p in dir_path:
            assert r["ParentPathToday"] == dir_path[p], r
            checked += 1
    assert checked > 100


def test_usn_list_v_has_no_path_line(sample):
    rc, out, err = _run(sample, "usn", "--list", "-v")
    assert rc in (0, 2)
    assert "\n    Path:    " not in out
    assert "\n    Parent:  0x" in out                                           # the parent and its path today


def test_usn_json_record_has_the_csv_keys(sample):
    rc, out, err = _run(sample, "usn", "--json")
    rec = json.loads(out)["Records"][0]
    assert list(rec.keys()) == _header(sample, "usn", "--csv")


# ---- timeline

def test_timeline_has_the_decided_columns(timeline_rows, sample):
    assert _header(sample, "timeline", "--csv") == _TL_COLS


def test_timeline_long_form_is_the_fileref(timeline_rows):
    for r in timeline_rows[:3000]:
        if r["FileRef"]:
            assert r["WindowsFileId128"] == _long(r["FileRef"])
        else:
            assert r["WindowsFileId128"] == ""


def test_timeline_usn_rows_give_usn_s_name_and_parent(timeline_rows, usn_rows):
    tl = [(r["FileRef"], r["FileName"], r["ParentOID"], r["ParentPathToday"]) for r in timeline_rows
          if r["Source"] == "USN"]
    us = [(r["FileRef"], r["FileName"], r["ParentOID"], r["ParentPathToday"]) for r in usn_rows]
    assert sorted(tl) == sorted(us)


def test_timeline_si_rows_give_files_name_and_directory(sample, timeline_rows):
    names = {}                                   # a file with hard links has one FileRef and several names
    for f in _rows(sample, "files", "--csv"):
        names.setdefault(f["FileRef"], set()).add((f["FileName"], f["ParentOID"], f["ParentPath"]))
    si = [r for r in timeline_rows if r["Source"] == "$SI"]
    assert si
    checked = 0
    for r in si:
        if r["FileRef"] in names:
            assert (r["FileName"], r["ParentOID"], r["ParentPathToday"]) in names[r["FileRef"]], r
            checked += 1
    assert checked > 100


def test_timeline_mlog_rows_give_mlog_s_name_and_directory(sample, timeline_rows):
    ml = _rows(sample, "mlog", "--csv")
    want = sorted((r["FileName"], r["ParentOID"], r["ParentPathToday"]) for r in ml)
    got = sorted((r["FileName"], r["ParentOID"], r["ParentPathToday"]) for r in timeline_rows if r["Source"] == "MLog")
    assert got == want


def test_timeline_parent_path_today_only_with_parent_oid(timeline_rows):
    assert all(r["ParentOID"] or not r["ParentPathToday"] for r in timeline_rows)


def test_timeline_text_shows_directory_then_name(sample):
    rc, out, err = _run(sample, "timeline", "--fast")
    assert rc in (0, 2)
    assert "Directory today → name" in out and "Path today / name" not in out


def test_timeline_json_events_have_the_csv_keys(sample):
    rc, out, err = _run(sample, "timeline", "--fast", "--json")
    assert list(json.loads(out)["Events"][0].keys()) == _TL_COLS


# ---- mlog

def test_mlog_gives_the_long_form_after_fileref(sample):
    h = _header(sample, "mlog", "--csv")
    assert h.index("WindowsFileId128") == h.index("FileRef") + 1 and len(h) == 31 and h[-1] == "AfterCheckpoint"
    for r in _rows(sample, "mlog", "--csv"):
        assert r["WindowsFileId128"] == (_long(r["FileRef"]) if r["FileRef"] else "")


def test_mlog_json_row_has_the_long_form(sample):
    rc, out, err = _run(sample, "mlog", "--json")
    row = json.loads(out)["LogRows"][0]
    keys = list(row.keys())
    assert keys.index("WindowsFileId128") == keys.index("FileRef") + 1


# ---- deleted

def test_deleted_json_row_follows_the_csv_order(sample):
    h = _header(sample, "deleted", "--csv")
    rc, out, err = _run(sample, "deleted", "--json")
    rows = json.loads(out)["Rows"]
    assert rows and list(rows[0].keys()) == h
    rc, out, err = _run(sample, "deleted", "--jsonl")
    assert list(json.loads(out.split("\n", 1)[0]).keys()) == h


def test_deleted_csv_is_unchanged_control(sample):
    h = _header(sample, "deleted", "--csv")
    assert h[:6] == ["FileName", "IsDirectory", "FoundIn", "FoundInPath", "Content", "ContentReason"]


# ---- the decision check

def test_decision_check_self_test():
    # the workspace's verification folder sits beside forefstdev/ (REPO), not inside it
    cands = [os.path.join(REPO, "..", "analysis", "verification", "check_decisions.py"),
             os.path.join(REPO, "analysis", "verification", "check_decisions.py")]
    chk = next((c for c in cands if os.path.exists(c)), None)
    if chk is None:
        pytest.skip("check_decisions.py not in this tree")
    r = subprocess.run([sys.executable, chk, "--self-test"], capture_output=True, text=True, timeout=120)
    assert r.returncode == 0 and "PASS" in r.stdout, r.stdout + r.stderr
