"""1.15.0, parity part 1 (analysis/reports/v1.15/parity/PARITY_DESIGN.md): the CSV and the JSON of a command carry
the same names and the same values.

- `ads` / `specials TYPE`: a JSON row holds the 15 columns of the CSV (it held only its type's);
- `reparse`, `reparse --index`, `security --files` get a CSV: the JSON's rows, the same names in the same order, a
  nested value as JSON text;
- what is not a row is stated beside the CSV (the reparse counts; `timeline`'s count of journal records read).
Each test of a new form fails on the tool before the step (carryins/work/forefst_v7a.py, c0ef5468)."""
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

FOREFST = os.path.join(REPO, "forefst.py")
SPECIALS = "step3/win11refs2tspecials.raw"                # reparse points, named streams, hard links, WSL files
WORKLOAD = "step5/win11refstestmftecmd.raw"               # a change journal


def _img(rel):
    p = _corpus_image(rel)
    if not p or not os.path.exists(p):
        pytest.skip("%s not in this tree" % rel)
    return p


def _run(*args, cwd=None, timeout=1800):
    r = subprocess.run([sys.executable, FOREFST] + list(args), capture_output=True, text=True, timeout=timeout,
                       cwd=cwd)
    return r.returncode, r.stdout, r.stderr


def _cell(v):
    """A JSON value as the CSV writes it (PARITY_DESIGN R2)."""
    if v is None:
        return ""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, dict) or (isinstance(v, list) and any(isinstance(x, (dict, list)) for x in v)):
        return json.dumps(v, ensure_ascii=False, separators=(",", ":"))
    if isinstance(v, list):
        return ";".join(str(x) for x in v)
    return str(v)


def _gaps(header, json_rows):
    """What differs between a CSV header and the keys of the JSON rows: (names only in the CSV, names only in JSON)."""
    keys = []
    for r in json_rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    return [h for h in header if h not in keys], [k for k in keys if k not in header]


def test_control_the_name_comparison_sees_a_missing_column():
    """A planted missing column on either side is reported (the check is not blind)."""
    assert _gaps(["A", "B"], [{"A": 1, "B": 2}]) == ([], [])
    assert _gaps(["A", "B", "C"], [{"A": 1, "B": 2}]) == (["C"], [])
    assert _gaps(["A"], [{"A": 1}, {"A": 1, "B": 2}]) == ([], ["B"])
    assert _cell({"a": [1]}) == '{"a":[1]}' and _cell(["x", "y"]) == "x;y" and _cell(None) == "" and _cell(True) == "true"


NEW_CSV = [("reparse", "ReparsePoints"), ("reparse --index", "ReparseIndex"), ("security --files", "FileMappings")]


@pytest.mark.parametrize("cmd,key", NEW_CSV, ids=[c for c, _k in NEW_CSV])
def test_the_new_csv_is_the_json_rows(cmd, key):
    img = _img(SPECIALS)
    rc, out, err = _run(img, *(cmd.split() + ["--csv"]))
    assert rc in (0, 2), err[-600:]
    rows = list(csv.DictReader(io.StringIO(out, newline="")))
    rj, outj, errj = _run(img, *(cmd.split() + ["--json"]))
    assert rj == rc, (rj, rc)
    jrows = json.loads(outj)[key]
    assert rows and len(rows) == len(jrows), (len(rows), len(jrows))
    header = list(rows[0])
    assert _gaps(header, jrows) == ([], []), _gaps(header, jrows)
    assert header == list(jrows[0]), (header, list(jrows[0]))                 # the same order
    bad = [(i, k, r[k], _cell(j[k])) for i, (r, j) in enumerate(zip(rows, jrows)) for k in header if r[k] != _cell(j[k])]
    assert not bad, bad[:5]
    assert all(r["FileRef"] for r in rows), "a row without its FileRef"


def test_reparse_csv_to_a_file_states_the_counts_on_stdout(tmp_path):
    img = _img(SPECIALS)
    rc, out, err = _run(img, "reparse", "--csv", "r.csv", cwd=str(tmp_path))
    assert rc == 0, err[-600:]
    rows = list(csv.DictReader(open(os.path.join(str(tmp_path), "r.csv"), newline="", encoding="utf-8")))
    summary = json.loads(_run(img, "reparse", "--json")[1])["Summary"]
    assert len(rows) == summary["Listed"]
    assert "Reparse points: %d name" % summary["ReparsePointNames"] in out, out[-400:]
    assert "%d object" % summary["ReparsePointObjects"] in out and "listed: %d." % summary["Listed"] in out, out[-400:]
    rc2, out2, err2 = _run(img, "reparse", "--csv")                            # on stdout: the counts on stderr
    assert "Reparse points: " in err2 and "Reparse points: " not in out2


def test_security_audit_has_no_csv():
    # 1.15.0 (parity, part 2): `security --csv` alone writes the descriptor rows (test_115_parity2.py)
    rc, out, err = _run(_img(SPECIALS), "security", "--audit", "--csv")
    assert rc == 1 and not out, (rc, err[-300:])


@pytest.mark.parametrize("form", ["ads", "specials reparse", "specials hardlink", "specials all"])
def test_a_specials_json_row_holds_every_column_of_the_csv(form):
    img = _img(SPECIALS)
    rc, out, err = _run(img, *(form.split() + ["--csv"]))
    assert rc == 0, err[-600:]
    rows = list(csv.DictReader(io.StringIO(out, newline="")))
    header = list(rows[0])
    assert len(header) == 15, header
    jrows = json.loads(_run(img, *(form.split() + ["--json"]))[1])["Rows"]      # the statements: under `Rows`
    assert len(jrows) == len(rows) and all(list(j) == header for j in jrows), [list(j) for j in jrows if list(j) != header][:2]
    bad = [(i, k) for i, (r, j) in enumerate(zip(rows, jrows)) for k in header if r[k] != _cell(j[k])]
    assert not bad, bad[:5]
    lrows = [json.loads(ln) for ln in _run(img, *(form.split() + ["--jsonl"]))[1].splitlines() if ln.strip()]
    assert lrows == jrows


def test_timeline_states_the_journal_records_read_beside_a_csv():
    img = _img(WORKLOAD)
    n = json.loads(_run(img, "timeline", "--fast", "--json")[1])["USNRecordsRead"]
    assert n > 0
    for fmt in ("--csv", "--jsonl"):
        rc, out, err = _run(img, "timeline", "--fast", fmt)
        assert "Change journal: %d records read." % n in err, err[-500:]
        assert "Change journal:" not in out


def test_control_dataruns_json_holds_every_csv_column():
    img = _img(SPECIALS)
    rows = list(csv.DictReader(io.StringIO(_run(img, "dataruns", "--csv")[1], newline="")))
    jrows = json.loads(_run(img, "dataruns", "--json")[1])["Rows"]
    only_csv, only_json = _gaps(list(rows[0]), jrows)
    assert only_csv == [] and only_json == ["Runs"], (only_csv, only_json)      # Runs: the extents as objects (declared)
