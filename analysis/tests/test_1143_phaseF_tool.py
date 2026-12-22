"""1.14.3 phase F: the study's tool corrections T1-T4 (`analysis/reports/v1.14.3/decision_report/STUDY_DECISIONS_1143.md`
section 3; predictions `analysis/reports/v1.14.3/phaseF/TOOL_PREDICTIONS_1143F.md`).
  T1  1.14.3 gave a rename or a deletion without a time of its own the time of the next log record's $SI update of
      the same object. 1.15.0 (one row per operation, `test_115_group3.py`) replaces it: a row's time is the one its
      own records carry, or the updates' that follow a name change, never a time taken from another log block; a
      deletion that carries none has none. What stays here: the labels, and that the borrowed-time code is gone
  T2  the note on a ReFS 3.7-3.10 volume says what those drivers dispatch
  T3  `usn -h` says what a record's reason and source info hold; its LastUsn sentence follows E230
  T4  `details`: a USN with no record below the journal's lowest record says that record's USN
The corpus figures (old against new on 124 logs) are in the T1 measure; this file keeps the rules and one image."""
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

sys.path.insert(0, REPO)
import forefst as F  # noqa: E402

FOREFST = os.path.join(REPO, "forefst.py")


def test_t1_no_time_is_borrowed_from_another_log_block():
    """1.15.0: the code that took the next log block's $SI time is gone (and 1.14.2's +0x140 reader, E231)."""
    for gone in ("_mlog_next_si_time", "_MLOG_PAIRED_TS_ACTIONS", "_mlog_pair_si_timestamp"):
        assert not hasattr(F, gone), gone


_TIME_SOURCES = {"the row's own records", "the updates that follow it"}
_TIME_ORDERS = {"", "; behind the log's order", "; ahead of the log's order"}


def test_t1_time_source_labels():
    t = "2026-05-16T16:55:20.9805996Z"
    assert F.mlog_time_source({"ts_str": t, "row": {"time_src": "own", "order": ""}}) == "the row's own records"
    assert F.mlog_time_source({"ts_str": t, "row": {"time_src": "follow", "order": ""}}) == "the updates that follow it"
    assert F.mlog_time_source({"ts_str": t, "row": {"time_src": "own", "order": "behind"}}) == \
        "the row's own records; behind the log's order"
    assert F.mlog_time_source({"ts_str": t, "row": {"time_src": "follow", "order": "ahead"}}) == \
        "the updates that follow it; ahead of the log's order"
    assert F.mlog_time_source({"ts_str": "", "row": {"time_src": "", "order": "no time"}}) == ""


def test_t1_on_lab314_main():
    """lab314_main `mlog --csv`: every TimeSource is one of the two labels (with the order's words), no 1.14.x label
    is left, a row has a label exactly when it has a time, and no deletion is dated by the updates that follow it
    (nothing joins a deletion)."""
    img = _corpus_image("step6/lab314_main.raw")
    if not img or not os.path.exists(img):
        pytest.skip("lab314_main not in this tree")
    out = subprocess.run([sys.executable, FOREFST, img, "mlog", "--csv"], capture_output=True, text=True, timeout=1200)
    rows = list(csv.DictReader(io.StringIO(out.stdout)))
    assert len(rows) > 1000, len(rows)
    labels = {r["TimeSource"] for r in rows}
    assert labels - {""} <= {s + o for s in _TIME_SOURCES for o in _TIME_ORDERS}, sorted(labels)
    assert {"the row's own records", "the updates that follow it"} <= labels, sorted(labels)
    assert all(bool(r["TimeSource"]) == bool(r["Timestamp"]) for r in rows)
    dele = [r for r in rows if r["DerivedAction"] == "DELETE"]
    assert dele and not [r for r in dele if r["TimeSource"].startswith("the updates that follow it")]


def test_t2_note_wording():
    src = open(FOREFST, encoding="utf-8").read()
    assert "no decompiled driver for this build" not in src
    assert "The Windows 11 21H2-23H2 drivers" in src


def test_t3_usn_help():
    out = subprocess.run([sys.executable, FOREFST, "IMG", "usn", "--help"], capture_output=True, text=True, timeout=120)
    text = " ".join((out.stdout + out.stderr).split())
    assert "Reason holds every change since the file was opened" in text
    assert "SourceInfo keeps only the marks all those changes had" in text
    assert "most recent record here" not in text
    assert "last close record that is not a deletion" in text


def test_t4_below_lowest():
    assert F._usn_record_text(("none", None)) == "   (no record at this USN in the change journal)"
    assert F._usn_record_text(("none", 312762368)) == (
        "   (no record at this USN in the change journal; below the journal's lowest surviving record, USN 312762368)")
    assert F._usn_record_doc(("none", 312762368)) == {"AtThisUSN": "none", "BelowLowestSurviving": 312762368}
    assert F._usn_record_doc(("none", None)) == {"AtThisUSN": "none"}


OVERLAY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_zero_overlay.py")


def _overlay(img, spec, *args):
    out = subprocess.run([sys.executable, OVERLAY, FOREFST, img, spec, "--"] + list(args),
                         capture_output=True, text=True, timeout=1200)
    return out.returncode, out.stdout, out.stderr


def test_p6_record_after_the_run_names_a_block_inside_it():
    """P6: the planted run of test_1142_f7 (4,096 blocks zeroed below the newest record of the public sample): the
    record after it names the run's last block as its previous record, and the statement says so."""
    img = _corpus_image("step5/win11refstestmftecmd.raw")
    if not img or not os.path.exists(img):
        pytest.skip("win11refstestmftecmd not in this tree")
    rc, out, err = _overlay(img, "0x1000000:0x8100-0x90ff", "mlog")
    text = " ".join((out + err).split())
    assert rc == 2
    assert ("The record after the run, at block 0x1100, names block 0x10ff inside it as its previous record: a record "
            "of this log was written there.") in text


def test_p5_second_copy_read_in_full():
    """P5: the Reparse Point Index's first copy (OID 0x540) unreadable, the second read in full: the warning says the
    listing is complete as the second copy holds it; both copies unreadable: the INCOMPLETE warning. Exit 2 both."""
    img = _corpus_image("step5/win11refstestmftecmd.raw")
    if not img or not os.path.exists(img):
        pytest.skip("win11refstestmftecmd not in this tree")
    rc, out, err = _overlay(img, "0:3a2c-3a2f", "reparse", "--index")            # 0x540's root page (PLCN 0x2a2c)
    assert rc == 2
    assert "could not be read; the listing above is complete as the second copy (OID 0x541) holds it:" in err
    assert "INCOMPLETE" not in err
    rc, out, err = _overlay(img, "0:3a2c-3a2f,1e34-1e37", "reparse", "--index")  # and 0x541's (PLCN 0xe34)
    assert rc == 2
    assert "INCOMPLETE" in err and "complete as the second copy" not in err


def test_p3_p4_carve_statements(tmp_path):
    """P3 / P4 on win11refs8gtest4timestamps (`export deleted --carve`): 45 rows whose map could be carved (47 before
    D1_CARVE: two read zeros from a `$DATA` key misread as a run); one map came only from 4.8 (a)'s reading and is
    named so (manifest and log); that row's 92 clusters lie in live files' extents now, 89 of them one file's; every
    carve's runs read add up to its clusters read.
    1.15.0 (the rule for a carve whose clusters have another owner now, and the shared-clusters rule with option B):
    of the 45, 34 are not carved (`Content` none, no carve written, the manifest keeps `WhereNow` and how the map was
    read): 22 name clusters that other live files ALL hold at another offset or with another size, and 12 clusters that
    a live file of their size holds at the same offsets with another modification time (class Shared, "other time":
    that form does not make a carve by itself). 4 are carved because such a holder has their modification time too
    ("same time"), and 7 from free clusters as before. This volume copies files and sets times on purpose. Until
    1.14.3 all 45 were carved."""
    img = _corpus_image("step4continuing/win11refs8gtest4timestamps.raw")
    if not img or not os.path.exists(img):
        pytest.skip("win11refs8gtest4timestamps not in this tree")
    out_dir = str(tmp_path / "x")
    r = subprocess.run([sys.executable, FOREFST, img, "export", "deleted", out_dir, "--carve"],
                       capture_output=True, text=True, timeout=1800)
    assert r.returncode == 2, r.stderr[-400:]              # as 1.14.2 on this image
    import json
    recs = json.load(open(os.path.join(out_dir, "recovery_manifest.json")))["Records"]
    carves = [x for x in recs if x.get("Carve")]
    held = [x for x in recs if x["ContentCode"] == "extent_in_live"]
    assert len(carves) == 11 and len(held) == 34
    assert sum(1 for x in carves if x["Carve"]["WhereNow"]["Shared"]) == 4
    assert sum(1 for x in held if x["WhereNow"]["Shared"]) == 12
    assert all(x["Content"] == "none" and not x["ContentFile"] and not x.get("Carve")
               and x["WhereNow"]["Clusters"] == x["WhereNow"]["Other"] + x["WhereNow"]["Shared"] >= 1
               and x["WhereNow"]["SharedForm"] in (None, "other time")
               and x["NoCarveReason"].startswith("not carved: the row names the clusters") for x in held)
    marked = [x["FileName"] for x in recs
              if (x.get("Carve") or {}).get("MapReading") or (x.get("WhereNow") or {}).get("MapReading")]
    assert marked == ["xbpt_data_mike_867562.csv"], marked
    for x in carves:
        c = x["Carve"]
        assert sum(run[1] for run in c["RunsRead"]) == c["ReadClusters"] + (c["ZeroFilledClusters"].get("past_image_end") or 0)
        assert c["WhereNow"]["Other"] < c["WhereNow"]["Clusters"]          # else it would not be carved (no checksums here)
    mike = [x for x in held if x["FileName"] == "xbpt_data_mike_867562.csv"][0]["WhereNow"]
    assert mike["Clusters"] == 92 and mike["Other"] == 92 and mike["MapReading"] == "key distances"
    assert mike["Holders"][0]["Clusters"] == 89 and mike["Holders"][0]["FullPath"].endswith("xbpt_kilo_victor_307469.bin")
    log = open(os.path.join(out_dir, "recovery_log.txt"), encoding="utf-8").read()
    assert "map read from a node whose header does not validate: its index words read as key distances" in log
    assert log.count("clusters now: ") == 11                                          # each carve says where its clusters are
    assert log.count("all of them are in other live files' extents now (") == 22     # the 22 say it in their own line


def test_f1210b_earlier_volume_root_labelled():
    """F1210B EARLIER, the root (the auditor's check of 2026-12-10, remark 5): an earlier volume's root is not today's,
    so a name in it gets no path in today's root. Today's view keeps the root's path; system objects keep their labels."""
    assert F._mlog_path_today(0x600, {0x600: "."}, None, earlier_volume=True) == "<earlier volume 0x600>"
    assert F._mlog_path_today(0x702, {0x702: "a/b"}, None, earlier_volume=True) == "<earlier volume 0x702>"
    assert not F._mlog_path_today(0x600, {0x600: "."}, None, earlier_volume=False).startswith("<earlier volume")
    assert not F._mlog_path_today(0x520, {}, None, earlier_volume=True).startswith("<earlier volume")


def test_f1210b_earlier_volume_rows_have_no_path_today():
    """win11refs2gtargeted_reformated `mlog --earlier-logs --csv`: no row of the earlier volume's log has a path in
    today's tree (1.14.3 before the fixes: 12 of 119 named an entry of today's root, `hello.txt`, `wsltests`, ..., 13
    were today's root `.`, and the change journal's creation, a row of system tables only, had its bare name)."""
    img = _corpus_image("step6/win11refs2gtargeted_reformated.raw")
    if not img or not os.path.exists(img):
        pytest.skip("win11refs2gtargeted_reformated not in this tree")
    r = subprocess.run([sys.executable, FOREFST, img, "mlog", "--earlier-logs", "--csv"],
                       capture_output=True, text=True, timeout=1800)
    assert r.returncode in (0, 2), r.stderr[-400:]
    rows = [x for x in csv.DictReader(io.StringIO(r.stdout)) if x.get("EarlierLogOf") == "earlier volume"]
    # 1.15.0 (one row per operation; in this view a row ends at its payload's end): the 119 payloads give 164 rows
    assert len({(x["PLCN"], x["Block"]) for x in rows}) == 119 and len(rows) == 164, len(rows)
    live = [(x["ParentPathToday"], x["NewParentPathToday"], x["TablePathToday"]) for x in rows
            if [p for p in (x["ParentPathToday"], x["NewParentPathToday"], x["TablePathToday"])
                if p and not p.startswith("<")]]
    assert live == [], live[:5]


def test_1143_system_only_row_has_no_path_today():
    """win10refsmini `mlog --parse --csv` and `--json`: the name `File System Metadata` is written in a system table
    (0x520); its FileName stays and it has no ParentOID / ParentPathToday (1.14.3 before the fix: PathToday was the
    bare name, which read as an entry of the root). 1.15.0 (one row per operation): the row also holds the format's
    transactions on the root, so its TableOID is 0x600, and the name is still given no directory. No row without a
    TableOID has a path today, in either form."""
    img = _corpus_image("step1/win10refsmini.raw")
    if not img or not os.path.exists(img):
        pytest.skip("win10refsmini not in this tree")
    r = subprocess.run([sys.executable, FOREFST, img, "mlog", "--parse", "--csv"],
                       capture_output=True, text=True, timeout=900)
    assert r.returncode in (0, 2), r.stderr[-400:]
    rows = list(csv.DictReader(io.StringIO(r.stdout)))
    fsm = [x for x in rows if x["FileName"] == "File System Metadata"]
    assert fsm and all(x["ParentOID"] == "" and x["ParentPathToday"] == "" and x["FileRef"] == "" for x in fsm), fsm
    assert [x for x in rows if not x["TableOID"] and (x["ParentPathToday"] or x["NewParentPathToday"]
                                                      or x["TablePathToday"])] == []
    j = subprocess.run([sys.executable, FOREFST, img, "mlog", "--json"], capture_output=True, text=True, timeout=900)
    assert j.returncode in (0, 2), j.stderr[-400:]
    tx = json.loads(j.stdout)["LogRows"]
    jf = [t for t in tx if t.get("FileName") == "File System Metadata"]
    assert jf and all(t["ParentOID"] is None and t["ParentPathToday"] is None and t["FileRef"] is None for t in jf), jf
    assert [t for t in tx if t.get("TableOID") is None and (t.get("ParentPathToday") or t.get("NewParentPathToday")
                                                             or t.get("TablePathToday"))] == []


def test_1143_earlier_volume_name_lines_give_no_path_today():
    """win11refs2gtargeted_reformated `mlog --earlier-logs --parse`: a name line of an earlier volume's row names no
    directory of today's tree (the review of 2026-12-11: 15 lines read `(in ., Directory)` and 3 `(in a table embedded in
    a row of .)` while the row's label already read `<earlier volume 0x600> -> ...`)."""
    img = _corpus_image("step6/win11refs2gtargeted_reformated.raw")
    if not img or not os.path.exists(img):
        pytest.skip("win11refs2gtargeted_reformated not in this tree")
    r = subprocess.run([sys.executable, FOREFST, img, "mlog", "--earlier-logs", "--parse"],
                       capture_output=True, text=True, timeout=1800)
    assert r.returncode in (0, 2), r.stderr[-400:]
    names = [ln for ln in r.stdout.splitlines() if ln.strip().startswith("name: ")]
    assert len(names) >= 18, len(names)
    assert [ln for ln in names if "(in ., " in ln or "a row of .)" in ln] == []


def test_1143_dated_system_only_row_has_no_path_today_in_timeline():
    """step6/win11refs2gtargeted `timeline --json`: the change journal's creation (a dated MLog row of system tables
    only) has no ParentOID, no ParentPathToday and no TableOID, as in `mlog` (format parity across the two commands).
    1.15.0: its FileRef is the journal file's, in the metadata directory 0x520."""
    img = _corpus_image("step6/win11refs2gtargeted.raw")
    if not img or not os.path.exists(img):
        pytest.skip("win11refs2gtargeted not in this tree")
    r = subprocess.run([sys.executable, FOREFST, img, "timeline", "--json"], capture_output=True, text=True,
                       timeout=1800)
    assert r.returncode in (0, 2), r.stderr[-400:]
    ev = [e for e in json.loads(r.stdout)["Events"] if e.get("FileName") == "Change Journal" and e.get("Source") == "MLog"]
    assert ev and all(e["ParentOID"] is None and e["ParentPathToday"] is None and e["TableOID"] is None
                      and e["Timestamp"] for e in ev), ev
    assert all((e["FileRef"] or "").startswith("0x520:") for e in ev), ev


@pytest.mark.parametrize("names", [[], ["a"], ["a" * 40, "b" * 40], ["a" * 30, "b" * 30, "c" * 30],
                                   ["a" * 30, "b" * 30, "c" * 30, "d"], ["x" * 120], ["y" * 70, "z" * 70, "w" * 5] + ["v"] * 9])
def test_1143_usn_top_row_wrap_keeps_every_name(names):
    """`_usn_top_row_lines`: a row over 110 columns wraps between names, under the first one; joining the continuation
    lines back gives the one-line row (no name cut, none dropped); a line is over 110 only when it holds one name."""
    lines = F._usn_top_row_lines((0x7b3, 0x5), 98, names)
    nm = " / ".join(names[:3]) + (" (+%d more)" % (len(names) - 3) if len(names) > 3 else "")
    one = "    %-24s %5d  %s" % ("0x7b3:0x5", 98, nm)
    lead = len(one) - len(nm)
    assert lines[0][:lead] == one[:lead] and all(ln[:lead] == " " * lead for ln in lines[1:])
    assert " ".join(ln[lead:] for ln in lines) == nm
    assert all(len(ln) <= 110 or " / " not in ln[lead:].rstrip(" /") for ln in lines), [len(x) for x in lines]
    if len(one) <= 110:                  # a row that fits is printed as before, on one line
        assert lines == [one]
