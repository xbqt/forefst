"""1.15.0 (release close): the golden dedup must not replace a completed row with a re-run that was killed.

The release golden's second dedup pass re-ran `winsiderv2 | deleted --full` alone with the caps x1. The parallel run
had completed it (exit 0, caps x2); the serial re-run was killed at the cap, and the script wrote the killed line in
the completed row's place, printing only `re-ran` (analysis/reports/v1.15/release_close/dedup_killed/PREDICTION.md).

Planted: the REAL dedup script, copied beside a planted generator that emits the row as a killed run (or, for the
control, as a completed run with another hash). No image is read."""
import os
import shutil
import subprocess
import sys

import pytest

REPO = os.environ.get("FOREFST_REPO") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

IMG = "analysis/rawdisk/disks/step7/winsiderv2.raw"      # a key only: the planted generator reads nothing
FORM = "forefst.py deleted --full"
GEN = r'''#!/bin/bash
# planted golden_gen.sh: emits the one row it is asked for, with the value of the file `value` beside it
set -u
printf '%s|%s|%s\n' "$4" "forefst.py deleted --full" "$(cat "$(dirname "$0")/value")"
'''


def _verification_dir():
    d = os.environ.get("G2C_VERIFICATION_DIR") or os.path.join(os.path.dirname(REPO), "analysis", "verification")
    if not os.path.isfile(os.path.join(d, "golden_dedup_flakes.py")):
        pytest.skip("no analysis/verification harness beside this tree (%s)" % d)
    return d


def _run(tmp_path, rerun_value, parallel_value, base_value):
    d = tmp_path / "ver"
    d.mkdir()
    shutil.copy(os.path.join(_verification_dir(), "golden_dedup_flakes.py"), str(d))
    (d / "golden_gen.sh").write_text(GEN)
    (d / "corpus.lst").write_text(IMG + "\n")
    (d / "value").write_text(rerun_value)
    fresh, base = tmp_path / "fresh.txt", tmp_path / "base.txt"
    fresh.write_text("%s|%s|%s\n" % (IMG, FORM, parallel_value))
    base.write_text("%s|%s|%s\n" % (IMG, FORM, base_value))
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONUNBUFFERED", "GOLDEN_ONLY_ROWS")}
    r = subprocess.run([sys.executable, str(d / "golden_dedup_flakes.py"), str(fresh), str(base)], env=env,
                       cwd=str(tmp_path), capture_output=True, text=True)
    assert r.returncode == 0 and "Traceback" not in r.stderr, r.stderr[-2000:]
    return r.stdout + r.stderr, fresh.read_text().strip()


COMPLETED = "rc=0|" + "1" * 64
BASE = "rc=0|" + "0" * 64


def test_a_killed_rerun_keeps_the_completed_row_and_says_so(tmp_path):
    out, fresh = _run(tmp_path, "rc=124|KILLED-RC124", COMPLETED, BASE)
    assert fresh == "%s|%s|%s" % (IMG, FORM, COMPLETED), "the completed row was replaced:\n%s\n%s" % (fresh, out)
    assert "RE-RUN-KILLED %s|%s" % (IMG, FORM) in out and "re-ran" not in out, out


def test_an_empty_rerun_keeps_the_completed_row_and_says_so(tmp_path):
    out, fresh = _run(tmp_path, "rc=0|EMPTY-OUTPUT", COMPLETED, BASE)
    assert fresh == "%s|%s|%s" % (IMG, FORM, COMPLETED), "the completed row was replaced:\n%s\n%s" % (fresh, out)
    assert "RE-RUN-KILLED %s|%s" % (IMG, FORM) in out, out


def test_control_a_completed_rerun_with_another_value_still_replaces_the_row(tmp_path):
    other = "rc=0|" + "2" * 64
    out, fresh = _run(tmp_path, other, COMPLETED, BASE)
    assert fresh == "%s|%s|%s" % (IMG, FORM, other) and "re-ran" in out and "RE-RUN-KILLED" not in out, out


def test_control_a_row_killed_in_parallel_still_takes_its_rerun(tmp_path):
    out, fresh = _run(tmp_path, COMPLETED, "rc=124|KILLED-RC124", BASE)
    assert fresh == "%s|%s|%s" % (IMG, FORM, COMPLETED) and "KILLED-RE-RUN" in out, out
