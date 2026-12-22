"""1.15.0, parity part 2, first half (analysis/reports/v1.15/parity/PARITY_DESIGN.md part 2, PREDICTION_parity2a.md):

- `snapshots` writes one row per snapshot version, the same in CSV, JSON (`Rows`) and JSONL, each with the file's
  FileRef (until 1.14.3 the JSON was a list of files with nested versions and a file had no FileRef);
- `security --csv` writes one row per descriptor (it was refused); a JSON descriptor row holds every column;
- `reparse --index`: a directory's row gives FileOrdinal 0x0, and every row its key's length.
Each test fails on the tool before the step (label/work/forefst_v9.py, a66a5242)."""
import csv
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
from test_115_parity1 import _cell, _gaps                 # noqa: E402  (the CSV form of a JSON value; the name comparison)

FOREFST = os.path.join(REPO, "forefst.py")
SNAPS = "step3/win11refs2tsnapshots.raw"                  # five files with stream snapshots, ten versions
SPECIALS = "step3/win11refs2tspecials.raw"                # reparse points (344 index rows, all of files)
JUNCTIONS = "step6/win11refs8g.raw"                       # 16 index rows, 3 of them a directory's (measured 2026-12-17)
SNAP_COLS = ["FileRef", "WindowsFileId128", "FullPath", "Created", "Modified", "SnapshotName", "SnapshotCreated",
             "StreamSize", "ValidDataLength", "AllocatedSize", "DataSubId", "RecordPlacement", "OtherNames",
             "RecordValueBytes"]
SEC_COLS = ["SecurityId", "OwnerSID", "GroupSID", "Control", "ControlHex", "Revision", "Size", "DACL", "SACL",
            "SDHash", "ComputedHash", "HashValid", "Generation", "KeyHex", "KeyLength", "ValueLength", "ValueHex",
            "Note", "Error"]


def _img(rel):
    p = _corpus_image(rel)
    if not p or not os.path.exists(p):
        pytest.skip("%s not in this tree" % rel)
    return p


def _run(*args, cwd=None, timeout=1800):
    r = subprocess.run([sys.executable, FOREFST] + list(args), capture_output=True, text=True, timeout=timeout,
                       cwd=cwd)
    return r.returncode, r.stdout, r.stderr


# ── snapshots: one row per version, three formats ─────────────────────────────────────────────────────────────

def _snap_json(*args):
    rc, out, err = _run(_img(SNAPS), "snapshots", "--json", *args)
    assert rc == 0, err[-600:]
    return json.loads(out)


def test_snapshots_json_is_one_row_per_version_with_the_files_fileref():
    d = _snap_json()
    assert list(d) == ["Image", "ReFSVersion", "ClusterSize", "FilesWithSnapshots", "TotalSnapshots", "Rows",
                       "Statements"], list(d)                   # the statements: the last key of every document
    rows = d["Rows"]
    assert d["FilesWithSnapshots"] == 5 and d["TotalSnapshots"] == 10 == len(rows)
    assert all(list(r) == SNAP_COLS for r in rows), [list(r) for r in rows if list(r) != SNAP_COLS][:1]
    refs = {r["FileRef"] for r in rows}
    assert len(refs) == 5 and all(re.match(r"^0x[0-9a-f]+:0x[0-9a-f]+$", x) and not x.endswith(":0x0") for x in refs), refs
    for r in rows:                                          # the long form is the same reference
        hi, lo = (int(x, 16) for x in r["FileRef"].split(":"))
        assert int(r["WindowsFileId128"], 16) == (hi << 64) | lo, r


def test_snapshots_fileref_is_the_one_files_gives():
    rc, out, err = _run(_img(SNAPS), "files", "-q", "--csv")
    want = {r["FullPath"]: r["FileRef"] for r in csv.DictReader(io.StringIO(out)) if int(r["SnapshotCount"] or 0)}
    got = {r["FullPath"]: r["FileRef"] for r in _snap_json()["Rows"]}
    assert got == want, (got, want)


@pytest.mark.parametrize("fmt", ["--csv", "--jsonl"])
def test_snapshots_csv_and_jsonl_are_the_json_rows(fmt):
    jrows = _snap_json()["Rows"]
    rc, out, err = _run(_img(SNAPS), "snapshots", fmt)
    assert rc == 0, err[-600:]
    if fmt == "--csv":
        rows = list(csv.DictReader(io.StringIO(out, newline="")))
        assert list(rows[0]) == SNAP_COLS and _gaps(list(rows[0]), jrows) == ([], [])
        bad = [(i, k, r[k], _cell(j[k])) for i, (r, j) in enumerate(zip(rows, jrows)) for k in SNAP_COLS if r[k] != _cell(j[k])]
        assert len(rows) == len(jrows) and not bad, bad[:5]
    else:
        rows = [json.loads(x) for x in out.splitlines() if x.strip()]
        assert rows == jrows
    # what is not a row is stated beside the export (on stderr when the rows are on stdout)
    assert "10 version(s) of 5 file(s)" in err and "version(s) of" not in out, err[-300:]


def test_snapshots_csv_to_a_file_states_the_counts_on_stdout(tmp_path):
    p = str(tmp_path / "snap.csv")
    rc, out, err = _run(_img(SNAPS), "snapshots", "--csv", p)
    assert rc == 0 and "10 version(s) of 5 file(s)" in out, (rc, out[-300:], err[-300:])
    assert len(list(csv.DictReader(open(p, newline="")))) == 10


def test_snapshots_selection_applies_to_the_rows():
    rows = _snap_json("--file", "lasttest", "--snapshot", "2")["Rows"]
    assert [(r["FullPath"], r["SnapshotName"]) for r in rows] == [("testsnapshots/lasttest.txt", "sameaslastversion")], rows


# ── security --csv: the descriptor rows ───────────────────────────────────────────────────────────────────────

def test_security_csv_is_the_descriptor_rows():
    img = _img(SPECIALS)
    rc, out, err = _run(img, "security", "--csv")
    assert rc in (0, 2), err[-600:]
    rows = list(csv.DictReader(io.StringIO(out, newline="")))
    rj, outj, errj = _run(img, "security", "--json")
    jrows = json.loads(outj)["SecurityDescriptors"]
    assert rj == rc and rows and len(rows) == len(jrows), (rc, rj, len(rows), len(jrows))
    assert list(rows[0]) == SEC_COLS
    assert all(list(j) == SEC_COLS for j in jrows), [list(j) for j in jrows if list(j) != SEC_COLS][:1]   # R1, the same order
    bad = [(i, k, r[k], _cell(j[k])) for i, (r, j) in enumerate(zip(rows, jrows)) for k in SEC_COLS if r[k] != _cell(j[k])]
    assert not bad, bad[:5]
    assert any(r["DACL"].startswith("[{") for r in rows), "no descriptor's DACL is written as JSON text"


def test_security_csv_with_files_is_still_the_file_rows_and_the_audit_is_refused():
    img = _img(SPECIALS)
    rc, out, err = _run(img, "security", "--files", "--csv")
    assert rc in (0, 2) and out.splitlines()[0].startswith("FileRef,FullPath,SecurityId"), out[:200]
    rc, out, err = _run(img, "security", "--audit", "--csv")
    assert rc == 1 and not out and "verdict" in err, (rc, err[-300:])


# ── reparse --index: a directory's ordinal, every row's key length ────────────────────────────────────────────

def test_reparse_index_gives_a_directory_ordinal_0x0_and_every_key_length():
    img = _img(JUNCTIONS)
    rc, out, err = _run(img, "reparse", "--index", "--json")
    assert rc in (0, 2), err[-600:]
    rows = json.loads(out)["ReparseIndex"]
    dirs = [r for r in rows if str(r.get("FileRef") or "").endswith(":0x0")]
    assert dirs, "the image holds no directory row in the index: the test proves nothing"
    assert all(r["FileOrdinal"] == "0x0" and r["HomeOID"] is None for r in dirs), dirs[:2]
    assert all(r["KeyLength"] == len(r["KeyHex"]) // 2 for r in rows), [r for r in rows if r.get("KeyLength") != len(r["KeyHex"]) // 2][:2]
    rc, out, err = _run(img, "reparse", "--index", "--csv")
    crows = list(csv.DictReader(io.StringIO(out, newline="")))
    assert list(crows[0]) == ["ReparseTag", "ReparseTagHex", "FileRef", "HomeOID", "FileOrdinal", "Marker", "KeyHex",
                              "KeyLength", "ValueLength"]
    assert [c["FileOrdinal"] for c in crows] == [_cell(r["FileOrdinal"]) for r in rows]
