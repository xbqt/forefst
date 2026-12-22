"""1.15.0, items 1-7 of the plan check (2026-12-21; the maintainer: "Decisions about items 1-7, ok for 1.15.0").

M03      `mlog --json` Records[] carry `KeyKind`: "named stream" where `--parse`'s name line says "a named stream", "name"
         for any other key, null without a key.
NAME     `mlog --earlier-logs --parse`: an earlier volume's directory is named in the name line by its label,
         `(in <earlier volume 0x..>, Directory)`; "(Directory)" alone read as if the entry were a directory.
CLASSES  beside `mlog --csv`, one statement line per DerivedAction class the rows use (stdout beside a file, stderr when
         stdout carries the CSV).
PASTEND  `mlog -v`'s two tables mark a record an older generation left past the log end, as `--parse` does.
LEGEND   the `timestomp` legend states no API behaviour (FEATURES_1.15 section 15.1): the labs' calls, as run.
T02      a rename row is kept by its name by `timeline --file` (the identity review).

The tests of a change fail on the tool before it (916aed5d); the controls pass on both.
FOREFST_UNDER_TEST names another copy of the tool to run."""
import csv
import importlib.util
import io
import json
import os
import re
import subprocess
import sys

import pytest

from _repo import REPO                                   # layout-independent; see _repo.py
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_image_holes_and_page_refs import _corpus_image  # noqa: E402

FOREFST = os.environ.get("FOREFST_UNDER_TEST") or os.path.join(REPO, "forefst.py")
PAST_END = "past the log end: left by an older log generation"


def _tool_module():
    spec = importlib.util.spec_from_file_location("forefst_under_test_items17", FOREFST)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


F = _tool_module()


def _img(rel):
    p = _corpus_image(rel)
    if not p or not os.path.exists(p):
        pytest.skip("%s not in this tree" % rel)
    return p


def _run(*args, cwd=None, timeout=1800):
    r = subprocess.run([sys.executable, FOREFST] + list(args), capture_output=True, text=True, timeout=timeout,
                       cwd=cwd)
    return r.returncode, r.stdout, r.stderr


# ═══ M03 ═════════════════════════════════════════════════════════════════════════════════════════════════════════════

def test_m03_records_carry_keykind_and_mark_a_named_stream():
    img = _img("step2/win11refs2g.raw")              # its log names streams by their keys (`--parse`: 4 name lines)
    rc, out, err = _run(img, "mlog", "--json", "-")
    assert rc in (0, 2), err[-600:]
    recs = json.loads(out)["Records"]
    assert recs and all("KeyKind" in r for r in recs)
    assert {r["KeyKind"] for r in recs} <= {"named stream", "name", None}
    assert all((r["KeyKind"] is None) == (r["Key"] is None) for r in recs)
    streams = sum(1 for r in recs if r["KeyKind"] == "named stream")
    rc, txt, err = _run(img, "mlog", "--parse")
    # parity: as many records marked a named stream as name lines the text marks so (labW_A3, the first choice, has none)
    assert streams > 0 and streams == txt.count("a named stream"), (streams, txt.count("a named stream"))


# ═══ NAME ════════════════════════════════════════════════════════════════════════════════════════════════════════════

def test_name_line_names_the_earlier_volume_by_its_label():
    img = _img("step6/win11refs2gtargeted_reformated.raw")
    rc, out, err = _run(img, "mlog", "--earlier-logs", "--parse")
    assert re.search(r'"testfifo" \(in <earlier volume 0x[0-9a-f]+>, Directory\)', out), out[:3000]
    assert '"testfifo" (Directory)' not in out
    assert "ClientRecoveryPasswordRotation, Directory" not in out


# ═══ CLASSES ═════════════════════════════════════════════════════════════════════════════════════════════════════════

def test_class_lines_unit():
    assert set(F.MLOG_CLASS_LINES) == set(F.MLOG_FILE_OPS + F.MLOG_LOW_LEVEL)
    got = F.mlog_class_statements({"OP", "MODIFY", "CREATE"})
    assert [g.split(":")[0] for g in got] == ["DerivedAction CREATE", "DerivedAction MODIFY", "DerivedAction OP"]
    assert F.mlog_class_statements(set()) == []


def test_class_lines_beside_a_csv_file_and_on_stderr_beside_stdout(tmp_path):
    img = _img("win11refstestmftecmd.raw")
    dst = str(tmp_path / "m.csv")
    rc, out, err = _run(img, "mlog", "--csv", dst)
    assert rc in (0, 2), err[-600:]
    with open(dst, newline="", encoding="utf-8") as fh:
        used = {r["DerivedAction"] for r in csv.DictReader(fh) if r["DerivedAction"]}
    said = set(re.findall(r"DerivedAction ([A-Z_]+):", out))
    assert used and said == used, (sorted(used), sorted(said))
    rc, out2, err2 = _run(img, "mlog", "--csv", "-")
    assert set(re.findall(r"DerivedAction ([A-Z_]+):", err2)) == used
    assert not [ln for ln in out2.splitlines() if ln.startswith("DerivedAction ")]     # the CSV itself is unchanged


# ═══ PASTEND ═════════════════════════════════════════════════════════════════════════════════════════════════════════

def test_v_tables_mark_records_past_the_log_end():
    img = _img("step8v2/labWto20_poweroff_afterrebootreadonly.raw")      # 3 log blocks past its log end (D4)
    rc, out, err = _run(img, "mlog", "-v")
    assert "[%s]" % PAST_END in out


def test_v_tables_control_no_mark_where_nothing_is_left_behind():
    img = _img("step8v2/labWto20_poweroff.raw")
    rc, out, err = _run(img, "mlog", "-v")
    assert PAST_END not in out


# ═══ LEGEND ══════════════════════════════════════════════════════════════════════════════════════════════════════════

def test_timestomp_legend_states_the_labs_calls_not_an_api():
    img = _img("win11refstestmftecmd.raw")
    rc, out, err = _run(img, "timestomp")
    assert "CHANGE_LATE" in out
    assert "SetFileTime" not in out and "native-API" not in out and "can't reach change-time" not in out
    assert "the labs' .NET and PowerShell" in re.sub(r"\s+", " ", out)


# ═══ T02 ═════════════════════════════════════════════════════════════════════════════════════════════════════════════

def test_t02_a_rename_row_is_kept_by_its_name(tmp_path):
    img = _img("win11refstestmftecmd.raw")
    rc, out, err = _run(img, "mlog", "--csv", "-")
    rows = [r for r in csv.DictReader(io.StringIO(out))
            if r["DerivedAction"] in ("RENAME", "MOVE", "MOVE_AND_RENAME") and r["FileName"] and r["Timestamp"]]
    if not rows:
        pytest.skip("no dated rename row on this image")
    r0 = rows[0]
    rc, tl, err = _run(img, "timeline", "--csv", "--source", "MLOG", "--file", r0["FileName"])
    kept = [t for t in csv.DictReader(io.StringIO(tl))
            if t["Timestamp"] == r0["Timestamp"] and t["Event"].split(" ")[0] == r0["DerivedAction"]]
    assert kept, (r0["FileName"], r0["DerivedAction"], tl[:2000])
