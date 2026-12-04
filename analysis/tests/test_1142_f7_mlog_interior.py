"""1.14.2, the auditor's F7 on 1.14.1: records missing INSIDE the volume's MLog (between its oldest and newest record)
are a finding (exit 2) of `mlog`, `timeline` and `summary --mlog`, and `mlog --stats` states their count on every
volume. 1.14.1 checked only the newest record to the log end: with 4,096 of the 4,824 record blocks of the public sample
win11refstestmftecmd zeroed below the newest one, it exited 0 with "none missing". Damage is simulated in process
(`_zero_overlay.py`: the chosen blocks read as zeros, no damaged copy is written). The sample's data area starts at
file offset 0x1000000 + 0x8000 * 0x1000 (the auditor's offsets; the census of 2026-11-28 found its 4,824 records on
blocks 0x1-0x12d8)."""
import os
import re
import subprocess
import sys

import pytest

from _repo import REPO                                   # layout-independent; see _repo.py
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_image_holes_and_page_refs import _corpus_image  # noqa: E402

FOREFST = os.path.join(REPO, "forefst.py")
OVERLAY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_zero_overlay.py")
IMG = "step5/win11refstestmftecmd.raw"
MID = "0x1000000:0x8100-0x90ff"                          # 4,096 blocks below the newest record
NEWEST7 = "0x1000000:0x92d2-0x92d8"                      # the 7 newest record blocks
COUNT = re.compile(r"Blocks without a record inside this log \(between its oldest and newest record\): (\d+)")


def _img():
    p = _corpus_image(IMG)
    if p is None:
        pytest.skip("%s not in this tree" % IMG)
    return p


def _run(img, args, zero=None):
    argv = ([sys.executable, "-B", OVERLAY, FOREFST, img, zero, "--"] if zero else [sys.executable, "-B", FOREFST, img])
    p = subprocess.run(argv + args, capture_output=True, text=True, timeout=1800)
    return p.returncode, p.stdout + p.stderr


def test_undamaged_log_is_clean():
    """Control (1.14.1 does the same): the undamaged log is no finding."""
    rc, out = _run(_img(), ["mlog", "--stats"])
    assert rc == 0, out[-600:]
    assert "missing inside" not in out


def test_undamaged_log_states_zero():
    rc, out = _run(_img(), ["mlog", "--stats"])
    m = COUNT.search(out)
    assert m and m.group(1) == "0", "the count line is missing or not 0"


def test_gap_inside_the_log_is_a_finding():
    rc, out = _run(_img(), ["mlog", "--stats"], zero=MID)
    assert rc == 2, out[-600:]
    assert "records are missing inside this volume's log: 4096 log block(s)" in out
    m = COUNT.search(out)
    assert m and m.group(1) == "4096"


def test_gap_inside_the_log_in_summary():
    rc, out = _run(_img(), ["summary", "--mlog"], zero=MID)
    assert rc == 2, out[-600:]
    assert "records are missing inside this volume's log: 4096" in out


def test_newest_records_missing_is_the_tail_case():
    """Control (1.14.1 does the same): the 7 newest blocks zeroed is the tail check's finding, not an interior gap."""
    rc, out = _run(_img(), ["mlog", "--stats"], zero=NEWEST7)
    assert rc == 2, out[-600:]
    assert "records are missing from 7 log block(s)" in out
    assert "missing inside" not in out


def test_newest_records_missing_counts_no_interior_gap():
    rc, out = _run(_img(), ["mlog", "--stats"], zero=NEWEST7)
    m = COUNT.search(out)
    assert m and m.group(1) == "0"
