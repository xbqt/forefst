"""1.15.0: `export deleted` and `export snapshots` refuse `--extract` (the defect found 2026-12-15,
analysis/reports/v1.15/gate/ACCOUNT_quick_rename.md section 7).

`--extract DIR` is the option of the views `deleted` and `snapshots`. Given to `export`, the tool printed "no output
directory given -- writing to ./forefst_export_deleted_<date-time>/", wrote into DIR, and never created the folder it
named: a false statement in the output. `export TARGET DIR --extract OTHER` wrote into OTHER without a word. The
folder of an export is the word after the target; `export` now refuses `--extract` and says so, before it writes.
Each refusal test fails on the tool before the step (analysis/reports/v1.15/vocab/work/forefst_v6c.py, 499376c6)."""
import os
import subprocess
import sys

import pytest

from _repo import REPO                                   # layout-independent; see _repo.py
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_image_holes_and_page_refs import _corpus_image  # noqa: E402

FOREFST = os.path.join(REPO, "forefst.py")
MINI = "step1/win11refsmini.raw"


def _img(rel):
    p = _corpus_image(rel)
    if not p or not os.path.exists(p):
        pytest.skip("%s not in this tree" % rel)
    return p


def _run(cwd, *args, timeout=900):
    r = subprocess.run([sys.executable, FOREFST] + list(args), capture_output=True, text=True, timeout=timeout,
                       cwd=str(cwd))
    return r.returncode, r.stdout, r.stderr


REFUSED = [("deleted", ["deleted", "--extract", "mydir"]),
           ("snapshots", ["snapshots", "--extract", "mydir"]),
           ("snapshot", ["snapshot", "--extract", "mydir"]),                 # the alias
           ("deleted", ["--deleted", "--extract", "mydir"]),                 # the target as a flag
           ("deleted", ["deleted", "out", "--extract", "mydir"]),            # with a folder: OTHER won without a word
           ("snapshots", ["snapshots", "out", "--extract", "mydir"]),
           ("deleted", ["deleted", "--extract=mydir"])]


@pytest.mark.parametrize("target,argv", REFUSED, ids=[" ".join(a) for _t, a in REFUSED])
def test_export_refuses_extract_before_it_writes(tmp_path, target, argv):
    rc, out, err = _run(tmp_path, _img(MINI), "export", *argv)
    assert rc == 1, (rc, err[-600:])
    assert "--extract" in err and ("export %s DIR" % target) in err, err[-600:]
    assert "writing to" not in err and "no output directory given" not in err, err[-600:]
    assert os.listdir(str(tmp_path)) == [], os.listdir(str(tmp_path))       # no folder: the one named, or any other


def test_control_export_with_a_folder_still_writes_it(tmp_path):
    rc, out, err = _run(tmp_path, _img(MINI), "export", "snapshots", "out")
    assert rc in (0, 2), err[-600:]
    assert os.listdir(str(tmp_path)) == ["out"], os.listdir(str(tmp_path))


def test_control_export_without_a_folder_names_the_one_it_creates(tmp_path):
    rc, out, err = _run(tmp_path, _img(MINI), "export", "snapshots")
    assert rc in (0, 2), err[-600:]
    made = os.listdir(str(tmp_path))
    assert len(made) == 1 and made[0].startswith("forefst_export_snapshots_"), made
    assert ("writing to ./%s/" % made[0]) in err, err[-600:]


def test_control_the_views_keep_their_own_extract(tmp_path):
    rc, out, err = _run(tmp_path, _img(MINI), "snapshots", "--extract", "viewdir")
    assert rc in (0, 2), err[-600:]
    assert os.listdir(str(tmp_path)) == ["viewdir"], os.listdir(str(tmp_path))


def test_control_the_help_of_export_names_no_extract():
    r = subprocess.run([sys.executable, FOREFST, "help", "export"], capture_output=True, text=True, timeout=120)
    assert r.returncode == 0 and "--extract" not in r.stdout, [ln for ln in r.stdout.splitlines() if "--extract" in ln]
