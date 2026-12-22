"""1.15.0 (release close): beside an export to a FILE, a note or a count goes to stdout (the maintainer's rule of
2026-11-12, confirmed 2026-12-16: "stderr when stdout carries the export, stdout when the export goes to a file").
Before this, the notes printed through the common printer went to stderr whatever the destination
(analysis/reports/v1.15/release_close/tooltext/PREDICTION.md, change 4).

On `win10refsmini` (ReFS 3.4) every command prints the format note "ReFS 3.4 (<3.14) -- some enriched fields may be
incomplete". The tests read where it goes. FOREFST_UNDER_TEST names another copy of the tool (the working copy)."""
import os
import subprocess
import sys

import pytest

from _repo import REPO                                   # layout-independent; see _repo.py
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_image_holes_and_page_refs import _corpus_image  # noqa: E402

FOREFST = os.environ.get("FOREFST_UNDER_TEST") or os.path.join(REPO, "forefst.py")
NOTE = "some enriched fields may be incomplete"


def _img():
    p = _corpus_image("step1/win10refsmini.raw")
    if not p or not os.path.isfile(p):
        pytest.skip("win10refsmini.raw not available")
    return p


def _run(args, cwd):
    return subprocess.run([sys.executable, FOREFST, _img()] + args, capture_output=True, text=True, cwd=str(cwd),
                          timeout=600)


@pytest.mark.parametrize("cmd", [["files", "--csv"], ["search", "a", "--csv"], ["files", "--json"]])
def test_a_note_beside_an_export_to_a_file_goes_to_stdout(cmd, tmp_path):
    r = _run(cmd + ["out.x"], tmp_path)
    assert r.returncode == 0, r.stderr[-2000:]
    assert NOTE in r.stdout and NOTE not in r.stderr, "stdout: %r\nstderr: %r" % (r.stdout[-600:], r.stderr[-600:])
    assert os.path.getsize(os.path.join(str(tmp_path), "out.x")) > 0


@pytest.mark.parametrize("cmd", [["files", "--csv"], ["search", "a", "--csv"]])
def test_control_a_note_beside_an_export_on_stdout_goes_to_stderr(cmd, tmp_path):
    r = _run(cmd, tmp_path)
    assert r.returncode == 0, r.stderr[-2000:]
    assert NOTE in r.stderr and NOTE not in r.stdout


def test_control_the_text_view_keeps_its_note_on_stderr(tmp_path):
    r = _run(["summary"], tmp_path)
    assert r.returncode == 0, r.stderr[-2000:]
    assert NOTE in r.stderr and NOTE not in r.stdout


def test_control_the_file_is_the_same_with_the_note_moved(tmp_path):
    a = tmp_path / "a"
    a.mkdir()
    r1 = _run(["files", "--csv", "x.csv"], a)
    r2 = _run(["files", "--csv"], tmp_path)
    assert r1.returncode == r2.returncode == 0
    assert open(os.path.join(str(a), "x.csv"), encoding="utf-8").read() == r2.stdout


def test_export_to_file_reads_the_command_line_as_the_rule_says():
    import importlib.util
    spec = importlib.util.spec_from_file_location("forefst_under_test_stmt", FOREFST)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    f = mod._export_to_file
    assert f(["files", "--csv", "out.csv"]) and f(["usn", "--json", "o.json", "-q"]) and f(["mlog", "--jsonl", "x"])
    assert not f(["files", "--csv"]) and not f(["files", "--csv", "-"]) and not f(["deleted", "--csv", "--full"])
    assert not f(["export", "deleted", "dir", "--csv", "x"]) and not f(["summary"])
