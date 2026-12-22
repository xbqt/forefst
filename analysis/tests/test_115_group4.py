"""1.15.0, group 4 (analysis/reports/v1.15/group4/RESULT_group4.md): the statements -- what a command says beside its
rows, with a kind, a topic and a basis; `Statements` in every JSON document; the fixed INCOMPLETE line; -q; a volume
that was not dismounted (analysis/reports/v1.15/design/DESIGN_STATEMENTS.md).

Each test of a change fails on the tool before the group (f1c2471e); the controls pass on both.
FOREFST_UNDER_TEST names another copy of the tool to run (the group's working copy, before its install)."""
import csv
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys

import pytest

from _repo import REPO                                   # layout-independent; see _repo.py
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_image_holes_and_page_refs import _corpus_image  # noqa: E402

FOREFST = os.environ.get("FOREFST_UNDER_TEST") or os.path.join(REPO, "forefst.py")
csv.field_size_limit(10 ** 9)

_MINI = "step1/win11refsmini.raw"                        # dismounted, a journal, nothing flagged
_SAMPLE = "step6/win11refs8g.raw"                        # the journal's numbering restarted: a finding (exit 2)
_SUPB = "step4continuing/win11refsmini_aftercorruption.raw"   # primary superblock damaged; no change journal
_NOT_DISMOUNTED = "step8v4/labU_07_P0.raw"               # 19 log payloads after the checkpoint
_DISMOUNTED_LAB = "step8v4/labU_06_D3.raw"               # the same lab, dismounted: none
_FIXED = "[forefst] INCOMPLETE: %d unit(s) of work could not be done; the output does not show them."
_FIELDS = ["Basis", "Kind", "Text", "Topic"]


def _img(rel):
    p = _corpus_image(rel)
    if not p or not os.path.exists(p):
        pytest.skip("%s not in this tree" % rel)
    return p


def _run(*args, timeout=1800):
    r = subprocess.run([sys.executable, "-B", FOREFST] + list(args), capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout, r.stderr


def _tool():
    """A fresh module each time: the statements are registers of the run."""
    spec = importlib.util.spec_from_file_location("forefst_under_test_g4", FOREFST)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _doc(*args):
    rc, out, err = _run(*args)
    assert rc in (0, 2), err[-1500:]
    return rc, json.loads(out), err


@pytest.fixture(scope="module")
def zeroed_dir(tmp_path_factory):
    """A copy of the small image with the root page of one directory (OID 0x702) zeroed: a listing that is incomplete."""
    src = _img(_MINI)
    dst = str(tmp_path_factory.mktemp("g4") / "mini_dirpage_zeroed.raw")
    subprocess.run(["cp", "--sparse=always", src, dst], check=True)
    F = _tool()
    f, ps, cs, tr, _roots, obj_map, _a, _b, _c = F.bootstrap(dst, None)
    plcns = [tr.tr(v) for v in obj_map[0x702]]
    f.close()
    with open(dst, "r+b") as g:
        g.seek(ps + plcns[0] * cs)
        assert g.read(4) == b"MSB+"
        g.seek(ps + plcns[0] * cs)
        g.write(b"\0" * cs * len(plcns))
    yield dst
    shutil.rmtree(os.path.dirname(dst), ignore_errors=True)


# ── the recorder ─────────────────────────────────────────────────────────────────────────────────

def test_a_statement_has_a_kind_a_topic_a_basis_and_a_text():
    F = _tool()
    F._say("count", "", "3 rows")
    F._say("note", "journal state", "no journal")              # a topic with a row: its basis
    F._say("note", "a topic nobody listed", "x")               # no row: the weaker basis
    F._say("incomplete", "any stage", "a page was not read")
    F._finding("page-reference mismatch", "a page differs")
    st = F._statements()
    assert [sorted(s) for s in st] == [_FIELDS] * 5
    assert [(s["Kind"], s["Basis"]) for s in st] == [("count", "read"), ("note", "read"), ("note", "derived"),
                                                    ("incomplete", "not known"), ("finding", "read")]
    assert st[-1]["Topic"] == "page-reference mismatch"
    # a count's empty topic is null in a JSON document
    assert F._statements_doc()[0]["Topic"] is None
    with pytest.raises(ValueError):
        F._say("remark", "", "x")


def test_a_statement_is_listed_once():
    F = _tool()
    F._finding("extract", "'a': 5 byte(s) written as zeros", said=True)       # printed beside, in a fuller sentence
    F._say("finding", "extract", "5 bytes of 'a' are in runs the file's map marks never written")
    F._finding("holes", "a stream drew from holes")                           # not printed: listed from the register
    F._say("finding", "holes", "a stream drew from holes.")                   # the same words, a full stop more
    texts = [s["Text"] for s in F._statements()]
    assert texts == ["5 bytes of 'a' are in runs the file's map marks never written", "a stream drew from holes."]
    assert F.rc_escalate(0) == 2                                              # the record still decides the exit


def test_the_fixed_line_follows_the_statements():
    F = _tool()
    assert F._incomplete_units() == 0
    F._say("note", "journal state", "no journal")
    assert not [s for s in F._statements() if s["Kind"] == "incomplete"]
    F._skip_note("extract", "a cluster", OSError("x"))
    assert F._incomplete_units() == 1
    # the skip's own line, and the tally the run ends with (the count, when the lines are cut after three)
    st = [s for s in F._statements() if s["Topic"] == "extract"]
    assert [s["Kind"] for s in st] == ["incomplete", "incomplete"] and st[1]["Text"] == "extract: 1 x OSError"


def test_a_declined_stream_is_one_unit_of_work_not_done():
    """The review of group 4: a declined stream was not counted, and the fixed line then counted its two lines."""
    F = _tool()
    F._DEFERRALS.append(("a stream", "why"))
    assert F._incomplete_units() == 1
    st = [s for s in F._statements() if s["Kind"] == "incomplete"]
    assert len(st) == 1 and st[0]["Topic"] == "declined streams" and "1 stream(s) were DECLINED" in st[0]["Text"]


def test_a_second_command_in_one_process_starts_as_the_first(tmp_path):
    """The review of group 4: the first command's finding was in the second command's document and exit code."""
    import contextlib
    F = _tool()

    def run(image, dest):
        old, rc = sys.argv, 0
        sys.argv = ["forefst", image, "files", "--json", dest]
        try:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as e:
                try:
                    rc = F.main()
                except SystemExit as x:
                    rc = x.code or 0
        finally:
            sys.argv = old
        return F.rc_escalate(rc or 0), json.load(open(dest, encoding="utf-8"))["Statements"], e.getvalue()

    rc1, st1, err1 = run(_img(_SUPB), str(tmp_path / "a.json"))
    rc2, st2, _err2 = run(_img(_MINI), str(tmp_path / "b.json"))
    rc3, st3, err3 = run(_img(_SUPB), str(tmp_path / "c.json"))
    assert rc1 == 2 and [s for s in st1 if s["Kind"] == "finding"]
    assert rc2 == 0 and not [s for s in st2 if s["Kind"] != "count"]
    # the first image again: the same findings, and the warning is said again
    assert rc3 == 2 and [s["Text"] for s in st3 if s["Kind"] == "finding"] == [s["Text"] for s in st1 if s["Kind"] == "finding"]
    assert "not usable" in err1 and "not usable" in err3


def test_iso_ft_is_the_inverse_of_ft_iso():
    F = _tool()
    for ft in (1, 132000000000000000, 134232137663621292, 0x7FFFFFFFFFFFFFFF):
        assert F.iso_ft(F.ft_iso(ft)) == ft, ft
    assert F.iso_ft("") == 0 and F.iso_ft(None) == 0 and F.iso_ft("yesterday") == 0
    assert F.iso_ft("2026-13-45T00:00:00.0000000Z") == 0          # the form, no such date
    assert F.iso_ft("0xzz") == 0 and F.iso_ft("0x%016x" % (1 << 63)) == 1 << 63


def test_the_container_caveat_is_listed_before_it_is_printed():
    """Said at exit; a JSON document written before must hold it (the review of group 4)."""
    F = _tool()

    class _Tr(object):
        misses, _warned, _image, ct_absent = 3, False, "", False
    tr = _Tr()
    F._ALL_TRS.append(tr)
    st = [x for x in F._statements() if x["Topic"] == "container mapping"]
    assert len(st) == 1 and st[0]["Kind"] == "note" and st[0]["Text"].startswith("3 VLCN(s) had no container mapping")
    err = io.StringIO()
    import contextlib
    with contextlib.redirect_stderr(err):
        F._warn_translator(tr)
    assert st[0]["Text"] in err.getvalue() and len([x for x in F._statements() if x["Topic"] == "container mapping"]) == 1


def test_more_than_eight_zeroed_root_pages_are_printed_as_eight_and_one_line(monkeypatch):
    F = _tool()
    monkeypatch.setattr(F, "object_root_digest_matches", lambda oid, data: False)
    for oid in range(0x710, 0x71B):                               # eleven objects
        F._OBJ_ROOT_REF[oid] = object()
    err = io.StringIO()
    import contextlib
    with contextlib.redirect_stderr(err):
        for oid in range(0x710, 0x71B):
            assert F.verify_object_root(oid, b"\0" * 64) is True
    lines = err.getvalue().splitlines()
    assert sum(1 for ln in lines if "reads as all zeros" in ln and "root page of object" in ln) == 8
    assert sum(1 for ln in lines if "more root pages read as all zeros" in ln) == 1 and len(lines) == 9
    st = [x for x in F._statements() if x["Topic"] == "root page absent"]
    assert len(st) == 11 and all(x["Kind"] == "finding" for x in st) and F.rc_escalate(0) == 2


def test_a_block_of_the_chain_that_cannot_be_read_gives_at_least(monkeypatch):
    """The review of group 4: the count stopped at a block that could not be read, and nothing said so."""
    F = _tool()
    img = _img(_NOT_DISMOUNTED)
    f, ps, cs, tr, _roots, obj_map, _a, _b, chk = F.bootstrap(img, None)
    real, seen = F._seek_read, []

    def logged(fh, off, n):
        if n == F.MLOG_BLOCK:
            seen.append(off)
        return real(fh, off, n)
    monkeypatch.setattr(F, "_seek_read", logged)
    assert F.mlog_after_checkpoint(f, ps, cs, tr, obj_map, chk) == (19, False)
    chain = seen[-20:]                                            # the 19 records, then the block that ends the chain
    assert len(set(chain)) == 20

    def short(fh, off, n):
        return b"" if (n == F.MLOG_BLOCK and off == chain[5]) else real(fh, off, n)     # the sixth block cannot be read
    monkeypatch.setattr(F, "_seek_read", short)
    assert F.mlog_after_checkpoint(f, ps, cs, tr, obj_map, chk) == (5, True)
    f.close()
    text = F.mlog_after_checkpoint_text(5, True)
    assert text.startswith("At least 5 log payloads lie after the checkpoint") and text.endswith("so more may follow.")
    assert F.mlog_after_checkpoint_text(1).startswith("1 log payload lies after")


def test_every_topic_the_source_names_has_a_row():
    """`check_statement_topics.py` on the tool under test, and its planted failures."""
    chk = os.path.join(REPO, "..", "analysis", "verification", "check_statement_topics.py")
    if not os.path.exists(chk):
        pytest.skip("check_statement_topics.py not in this tree")
    r = subprocess.run([sys.executable, chk, "--self-test"], capture_output=True, text=True)
    assert r.returncode == 0 and "PASS" in r.stdout, r.stdout[-800:]
    r = subprocess.run([sys.executable, chk, "--tool", FOREFST], capture_output=True, text=True)
    assert r.returncode == 0 and "findings: 0" in r.stdout, r.stdout[-1500:]


# ── the JSON documents ───────────────────────────────────────────────────────────────────────────

_BARE = ["files", "search a", "ads", "specials", "dataruns", "deleted", "recyclebin"]
_OBJECTS = ["usn", "timeline", "reparse", "security", "snapshots", "timestomp", "integrity", "summary", "fastsummary",
            "mlog", "details 0x600"]


@pytest.mark.parametrize("cmd", _BARE)
def test_the_seven_lists_are_rows_and_statements(cmd):
    _rc, d, _err = _doc(_img(_MINI), *(cmd.split() + ["--json"]))
    assert isinstance(d, dict) and list(d) == ["Rows", "Statements"], type(d)
    assert isinstance(d["Rows"], list) and isinstance(d["Statements"], list)
    assert all(sorted(s) == _FIELDS for s in d["Statements"])


@pytest.mark.parametrize("cmd", _OBJECTS)
def test_every_other_document_carries_statements(cmd):
    _rc, d, _err = _doc(_img(_MINI), *(cmd.split() + ["--json"]))
    assert isinstance(d, dict) and list(d)[-1] == "Statements"
    assert all(sorted(s) == _FIELDS and s["Kind"] in ("count", "note", "finding", "incomplete")
               and s["Basis"] in ("read", "derived", "not known") for s in d["Statements"])


def test_structure_allocators_json_carries_statements():
    _rc, d, _err = _doc(_img(_MINI), "structure", "allocators", "--json")
    assert isinstance(d, dict) and list(d)[-1] == "Statements" and isinstance(d["Statements"], list)


def test_q_hides_a_count_said_beside_an_export():
    """`timeline --csv` says how many journal records it read, beside the export: a count, hidden by -q."""
    rc, out, err = _run(_img(_SAMPLE), "timeline", "--fast", "--csv")
    rcq, outq, errq = _run(_img(_SAMPLE), "timeline", "--fast", "-q", "--csv")
    assert rc == rcq and out == outq and "Change journal:" in err and "Change journal:" not in errq
    assert "numbering restarted" in errq                          # the finding stays


def test_jsonl_is_rows_only():
    """A control: it passes on the tool before the change too."""
    rc, out, err = _run(_img(_MINI), "files", "--jsonl")
    assert rc == 0, err[-800:]
    assert all("Statements" not in json.loads(ln) for ln in out.splitlines()[:50])


@pytest.mark.parametrize("cmd", ["usn", "timeline", "timestomp"])
def test_exit_2_comes_with_a_finding_in_the_document(cmd):
    """The public sample's journal restarted its numbering: exit 2, and the document says why."""
    rc, d, _err = _doc(_img(_SAMPLE), cmd, "--json")
    assert rc == 2
    hard = [s for s in d["Statements"] if s["Kind"] in ("finding", "incomplete")]
    assert hard and any("numbering restarted" in s["Text"] for s in hard)
    assert not [s for s in d["Statements"] if s["Kind"] == "incomplete"]


def test_a_clean_run_has_no_finding_and_no_fixed_line():
    rc, d, err = _doc(_img(_MINI), "files", "--json")
    assert rc == 0 and not [s for s in d["Statements"] if s["Kind"] in ("finding", "incomplete")]
    assert "INCOMPLETE:" not in err


@pytest.mark.parametrize("cmd", ["summary", "fastsummary", "integrity", "files"])
def test_a_damaged_superblock_is_a_finding_in_every_document(cmd):
    rc, d, err = _doc(_img(_SUPB), cmd, "--json")
    assert rc == 2
    assert any(s["Kind"] == "finding" and "superblock" in s["Text"] for s in d["Statements"])
    assert "INCOMPLETE:" not in err                      # the backup copy is read: nothing was left undone


def test_usn_without_a_journal_says_so_in_its_empty_document():
    rc, d, err = _doc(_img(_SUPB), "usn", "--json")
    assert d["Records"] == [] and d["RecordCount"] == 0
    notes = [s for s in d["Statements"] if s["Topic"] == "journal state"]
    assert len(notes) == 1 and notes[0]["Kind"] == "note" and "No Change Journal found" in notes[0]["Text"]
    assert "No Change Journal found" in err              # and on stderr, beside the document


# ── work that could not be done ──────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("argv", [["files", "--json"], ["files", "-q", "--csv"], ["dataruns", "--json"]])
def test_an_incomplete_listing_ends_with_the_fixed_line(zeroed_dir, argv):
    rc, out, err = _run(zeroed_dir, *argv)
    assert rc == 2
    lines = [ln for ln in err.splitlines() if ln.strip()]
    assert lines[-1] == _FIXED % 1 and sum(1 for ln in lines if "INCOMPLETE:" in ln and ln.startswith("[forefst] INC")) == 1
    if "--json" in argv:
        d = json.loads(out)
        assert [s for s in d["Statements"] if s["Kind"] == "incomplete" and s["Basis"] == "not known"]


def test_a_finding_listed_in_the_document_is_printed_too(zeroed_dir):
    """The check's P: the zeroed root page was a finding in the JSON document (and exit 2) that no line printed."""
    rc, out, err = _run(zeroed_dir, "files", "--json")
    said = "the root page of object 0x702 reads as all zeros"
    st = [s for s in json.loads(out)["Statements"] if said in s["Text"]]
    assert rc == 2 and len(st) == 1 and st[0]["Kind"] == "finding" and err.count(said) == 1
    rc, _out, err = _run(zeroed_dir, "files", "-q", "--csv")
    assert rc == 2 and err.count(said) == 1                       # -q does not hide a finding


def test_integrity_says_its_verdict_and_its_issues(zeroed_dir):
    rc, out, _err = _run(zeroed_dir, "integrity", "--json")
    assert rc == 2
    # beside the JSON document the verdict and the issues are on stderr too (it printed nothing of them)
    assert "WARNING: Verdict: FAIL" in _err and "Invalid signature" in _err
    st = json.loads(out)["Statements"]
    assert [s["Kind"] for s in st if s["Topic"] == "integrity verdict"] == ["finding"]
    assert any(s["Topic"] == "integrity issue" and "Invalid signature" in s["Text"] for s in st)
    # control: the same command on the image as it was
    rc, out, _err = _run(_img(_MINI), "integrity", "--json")
    assert rc == 0 and not [s for s in json.loads(out)["Statements"] if s["Kind"] != "note"]


# ── -q ───────────────────────────────────────────────────────────────────────────────────────────

def test_q_hides_the_progress_lines_and_the_counts():
    """The maintainer, 2026-12-18: counts are hidden too. A note, a finding and the fixed line are not."""
    rc, out, err = _run(_img(_MINI), "files", "--csv")
    rcq, outq, errq = _run(_img(_MINI), "files", "-q", "--csv")
    assert rc == rcq == 0 and out == outq
    assert "Opening" in err and "Walking directory tree" in err and "Done." in err
    assert len([ln for ln in err.splitlines() if " dirs, " in ln or "hard-linked:" in ln or "IsMoved:" in ln]) == 3
    assert errq.strip() == ""
    # the JSON document lists the counts all the same
    _rc, d, _e = _doc(_img(_MINI), "files", "-q", "--json")
    assert [s for s in d["Statements"] if s["Kind"] == "count" and " dirs, " in s["Text"]]
    # a note stays: the volume that was not dismounted
    rcq, _o, errq = _run(_img(_NOT_DISMOUNTED), "files", "-q", "--csv")
    lines = [ln for ln in errq.splitlines() if ln.strip()]
    assert sum(1 for ln in lines if "19 log payloads lie after the checkpoint" in ln) == 1
    assert not [ln for ln in lines if " dirs, " in ln or "Opening" in ln or "Done." in ln]
    # a finding stays: the public sample's journal
    rcq, _o, errq = _run(_img(_SAMPLE), "usn", "-q", "--csv")
    assert rcq == 2 and "numbering restarted" in errq and "Opening" not in errq and "Wrote" not in errq


@pytest.mark.parametrize("cmd", ["usn", "mlog", "deleted", "timeline", "dataruns"])
def test_q_is_accepted_by_every_command(cmd):
    rc, out, err = _run(_img(_MINI), cmd, "--csv")
    rcq, outq, errq = _run(_img(_MINI), cmd, "-q", "--csv")
    assert rcq == rc and rc in (0, 2), errq[-600:]
    assert outq == out and "Opening" in err and "Opening" not in errq


# ── beside an export: the statements only ────────────────────────────────────────────────────────

def test_deleted_beside_an_export_says_its_statements_only(tmp_path):
    """The maintainer, 2026-12-18. It printed its whole text report on stderr (113 lines on this image)."""
    img = _img(_SAMPLE)
    rc, out, err = _run(img, "deleted", "--csv")
    assert rc in (0, 2) and out.splitlines()[0].count(",") > 10
    lines = [ln for ln in err.splitlines() if ln.strip()]
    assert len(lines) <= 8 and "ReFS Deleted File Finder" not in err and "RECOVER " not in err
    said = [ln[len("[forefst] "):] for ln in lines if "entries listed" in ln or ln.startswith("[forefst] Not listed:")
            or ln.startswith("[forefst] Scanned ") or ln.startswith("[forefst] Mode:")]
    assert len(said) == 4, lines
    # the same statements beside a FILE (on stdout, wrapped), and in the JSON document
    dest = str(tmp_path / "d.csv")
    rc2, out2, _err2 = _run(img, "deleted", "--csv", dest)
    flat = " ".join(out2.split())
    assert rc2 == rc and all(" ".join(t.split()) in flat for t in said) and "ReFS Deleted File Finder" not in out2
    assert open(dest, encoding="utf-8").read() == out
    _rc, d, _e = _doc(img, "deleted", "--json")
    texts = [s["Text"] for s in d["Statements"]]
    assert all(t in texts for t in said)
    # the text view keeps its report
    rc3, out3, _err3 = _run(img, "deleted")
    assert "ReFS Deleted File Finder" in out3 and "RECOVER " in out3
    assert all(w in out3 for w in ("  Not listed: 279 older rows", "  Scanned 164 live pages", "  Mode: recovery."))


def test_deleted_beside_an_export_keeps_what_only_its_report_said(tmp_path):
    """The review of group 4: with the report not printed, the lines only the report held were lost -- the notice that
    `--extract` is deprecated, what the export wrote, the rows left out."""
    img = _img(_MINI)
    rc, _out, err = _run(img, "deleted", "--csv", "--extract", str(tmp_path / "x"), "--carve")
    assert rc in (0, 2)
    for word in ("'deleted --extract DIR' is deprecated", "Content recovered:", "Carves read from extent maps:",
                 "Recovery log", "entries indexed", "Not listed:"):
        assert word in err, word
    # -q hides the counts and keeps the notes: the rows left out, the deprecated option, what was scanned
    rcq, _o, errq = _run(img, "deleted", "-q", "--csv")
    assert "Not listed: 7 older rows" in errq and "Scanned " in errq and "entries listed" not in errq
    # the JSON document holds them
    _rc, d, _e = _doc(img, "deleted", "--json")
    assert [s for s in d["Statements"] if s["Topic"] == "rows not listed" and s["Kind"] == "note"]


def test_q_hides_what_extract_says_of_the_size_and_keeps_the_bytes():
    img = _img(_MINI)
    rc, out, _e = _run(img, "files", "--csv")
    rows = [r for r in csv.DictReader(io.StringIO(out)) if r["IsDirectory"].lower() == "false" and r["FileSize"] not in ("", "0")]
    path = "/" + rows[0]["FullPath"]
    r1 = subprocess.run([sys.executable, "-B", FOREFST, img, "extract", path], capture_output=True)
    r2 = subprocess.run([sys.executable, "-B", FOREFST, img, "extract", "-q", path], capture_output=True)
    assert r1.returncode == r2.returncode == 0 and r1.stdout == r2.stdout and len(r1.stdout) > 0
    assert b"Extracting" in r1.stderr and r2.stderr.strip() == b""


def test_what_is_said_at_exit_is_in_the_document():
    """The review of group 4: `--verify-pages`' report is printed at exit, after the document was written."""
    rc, d, err = _doc(_img(_MINI), "files", "--json", "--verify-pages")
    said = [ln.split("] ", 1)[1].strip() for ln in err.splitlines() if "--verify-pages:" in ln or "This covers the pages" in ln]
    texts = [" ".join(s["Text"].split()) for s in d["Statements"]]
    assert len(said) >= 2 and all(" ".join(t.split()) in texts for t in said), (said, texts)


def test_usn_says_the_same_beside_a_file_and_on_stdout(tmp_path):
    """`usn --csv FILE` printed its activity summary on stdout; `usn --csv` said none of it."""
    img = _img(_SAMPLE)
    rc, out, err = _run(img, "usn", "--csv")
    dest = str(tmp_path / "u.csv")
    rc2, out2, err2 = _run(img, "usn", "--csv", dest)
    assert rc == rc2 == 2 and open(dest, encoding="utf-8").read() == out
    assert "Top " not in out2 and "Reason" not in out2            # no activity summary beside the file
    assert "Journal instances:" in out2 and "Journal instances:" in err
    # the text view keeps it
    rc3, out3, _e = _run(img, "usn")
    assert "Journal instances:" in out3 and len(out3.splitlines()) > 20


# ── `details` of a directory no parent names: the CSV gives what the text and the JSON give ──────

@pytest.mark.parametrize("fmt", ["--csv", "--jsonl"])
def test_details_of_the_root_directory_has_a_row_in_csv_and_jsonl(fmt):
    """The maintainer, 2026-12-18. `details 0x600 --csv` ended with exit 1 ("not a directory in the tree") where the
    text and the JSON show the root directory: it has no name row in a parent, and the row was taken from one."""
    img = _img(_MINI)
    rc, out, err = _run(img, "details", "0x600", fmt)
    assert rc == 0, err[-600:]
    row = (list(csv.DictReader(io.StringIO(out))) if fmt == "--csv" else [json.loads(ln) for ln in out.splitlines()])
    assert len(row) == 1
    row = row[0]
    _rc, d, _e = _doc(img, "details", "0x600", "--json")
    rc3, text, _e3 = _run(img, "details", "0x600")
    assert row["FileRef"] == d["FileRef"] == "0x600:0x0" and row["FullPath"] == d["FullPath"] == "."
    assert row["OwnerSID"] == d["OwnerSID"] and row["GroupSID"] == d["GroupSID"] and row["DACLSummary"] == d["DACLSummary"]
    assert str(row["IsDirectory"]).lower() == "true" and row["FileName"] in ("", None) and row["ParentOID"] in ("", None)
    for label, col in (("Created:", "Created"), ("Modified:", "Modified"), ("Changed:", "Changed"), ("Accessed:", "Accessed")):
        shown = next(ln.split()[1] for ln in text.splitlines() if ln.strip().startswith(label))
        assert row[col] == shown, (col, row[col], shown)
    assert "has no name row in a parent directory" in err


@pytest.mark.parametrize("word", ["/", "."])
def test_details_takes_the_root_directory_by_its_path(word):
    """`details /` and `details .` ended with "path not found" in every form."""
    img = _img(_MINI)
    rc, out, err = _run(img, "details", word, "--csv")
    assert rc == 0, err[-400:]
    rc2, out2, _e = _run(img, "details", "0x600", "--csv")
    assert out == out2 and list(csv.DictReader(io.StringIO(out)))[0]["FileRef"] == "0x600:0x0"
    # control: a path that is not there is still refused
    rc3, _o, err3 = _run(img, "details", "/no_such_name_here", "--csv")
    assert rc3 == 1 and "path not found" in err3


def test_details_of_a_directory_in_the_tree_keeps_its_row():
    """A control: a directory a parent names gives the row `files` gives, and no note."""
    img = _img(_MINI)
    rc, out, err = _run(img, "details", "0x702", "--csv")
    rc2, files, _e = _run(img, "files", "--csv")
    row = list(csv.DictReader(io.StringIO(out)))
    same = [r for r in csv.DictReader(io.StringIO(files)) if r["FileRef"] == "0x702:0x0"]
    assert rc == 0 and len(row) == 1 and row == same and "no name row" not in err


# ── a volume that was not dismounted ─────────────────────────────────────────────────────────────

def _chain(F, recs, nblocks, ref):
    at = {lsn & 0xFFFFFFFF: (lsn, n) for lsn, n in recs}
    return F.mlog_replay_chain(at.get, nblocks, ref)


def test_the_replay_chain_on_planted_logs():
    F = _tool()
    g = 5 << 32
    recs = [(g | 10, 1), (g | 11, 2), (g | 13, 1)]
    assert _chain(F, recs, 100, g | 10) == [g | 10, g | 11, g | 13]
    assert _chain(F, recs, 100, g | 11) == [g | 11, g | 13]
    assert _chain(F, recs, 100, g | 14) == []                      # a dismounted volume: the reference is the log's end
    assert _chain(F, recs, 100, g | 12) == []                      # no record begins there
    # a record of another generation at the expected block is an older log's: the chain ends before it
    assert _chain(F, recs + [((4 << 32) | 14, 1)], 100, g | 10) == [g | 10, g | 11, g | 13]
    # a record whose position is not its block is not followed
    assert _chain(F, [(g | 10, 1), (g | 99, 1)], 100, g | 10) == [g | 10]
    # at the area's last block the log goes on at its first block, with the same or the next generation
    wrap = [(g | 98, 2), ((6 << 32) | 0, 1), ((6 << 32) | 1, 1)]
    assert _chain(F, wrap, 100, g | 98) == [g | 98, (6 << 32) | 0, (6 << 32) | 1]
    assert _chain(F, [(g | 98, 2), (g | 0, 1)], 100, g | 98) == [g | 98, g | 0]
    assert _chain(F, [(g | 98, 2), ((8 << 32) | 0, 1)], 100, g | 98) == [g | 98]
    # a reference outside the data area, or none
    assert _chain(F, recs, 100, g | 100) == [] and _chain(F, recs, 100, None) == []


def test_mlog_marks_the_rows_a_mount_would_replay():
    rc, out, err = _run(_img(_NOT_DISMOUNTED), "mlog", "--csv")
    assert rc in (0, 2), err[-800:]
    rows = list(csv.DictReader(io.StringIO(out)))
    assert sum(1 for r in rows if r["AfterCheckpoint"] == "true") == 22
    assert all(r["AfterCheckpoint"] in ("true", "false") for r in rows)
    assert "19 log payloads lie at or after the log reference" in err
    # they are the log's last rows
    last = [r["AfterCheckpoint"] for r in rows][-22:]
    assert last == ["true"] * 22
    # the same lab, dismounted: none, and nothing said
    rc, out, err = _run(_img(_DISMOUNTED_LAB), "mlog", "--csv")
    rows = list(csv.DictReader(io.StringIO(out)))
    assert rows and all(r["AfterCheckpoint"] == "false" for r in rows) and "after the log reference" not in err


@pytest.mark.parametrize("argv", [["files", "--csv"], ["deleted", "--csv"], ["dataruns", "--csv"], ["summary"],
                                  ["timeline", "--csv"], ["details", "0x600"], ["specials"], ["recyclebin"]])
def test_a_command_that_reads_the_tree_says_the_volume_was_not_dismounted(argv):
    said = "19 log payloads lie after the checkpoint this listing was read from"
    rc, _out, err = _run(_img(_NOT_DISMOUNTED), *argv)
    assert rc in (0, 2) and err.count(said) == 1, err[-800:]
    rc, _out, err = _run(_img(_DISMOUNTED_LAB), *argv)
    assert rc in (0, 2) and "after the checkpoint this listing" not in err


def test_the_note_is_in_the_document_and_is_no_finding():
    rc, d, _err = _doc(_img(_NOT_DISMOUNTED), "files", "--json")
    notes = [s for s in d["Statements"] if s["Topic"] == "volume not dismounted"]
    assert len(notes) == 1 and notes[0]["Kind"] == "note" and notes[0]["Basis"] == "derived"
    assert rc == 0 or [s for s in d["Statements"] if s["Kind"] in ("finding", "incomplete")]


def test_mlog_json_and_text_carry_the_mark():
    rc, d, _err = _doc(_img(_NOT_DISMOUNTED), "mlog", "--json")
    rows = d["LogRows"]
    assert sum(1 for r in rows if r["AfterCheckpoint"] is True) == 22
    assert any(s["Topic"] == "volume not dismounted" and s["Kind"] == "note" for s in d["Statements"])
    rc, out, _err = _run(_img(_NOT_DISMOUNTED), "mlog", "--parse")
    assert out.count("[after the checkpoint: a mount would replay it]") == 22
