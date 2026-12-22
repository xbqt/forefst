"""1.15.0, group 1 (analysis/reports/v1.15/group1/RESULT_group1.md): the small changes after parity.

- `details --oid` / `--OID`: the hidden spellings of --id are gone (the maintainer, 2026-12-17); the commands that take
  a directory's OID keep their `--oid`;
- `mlog --id` / `timeline --id`: a row matched on the file's ordinal in its home directory says "its FileRef".
Each test of a change fails on the tool before the group (parity/work/forefst_v10a.py, 7141a433); the controls pass on
both. FOREFST_UNDER_TEST names another copy of the tool to run (the group's working copy, before its install)."""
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

FOREFST = os.environ.get("FOREFST_UNDER_TEST") or os.path.join(REPO, "forefst.py")
SAMPLE = "step5/win11refstestmftecmd.raw"                 # the public workload sample: journal, log, moves, hard links


def _img(rel):
    p = _corpus_image(rel)
    if not p or not os.path.exists(p):
        pytest.skip("%s not in this tree" % rel)
    return p


def _run(*args, timeout=1800):
    r = subprocess.run([sys.executable, FOREFST] + list(args), capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout, r.stderr


def _a_file(img):
    """(FileRef, HomeOID) of the first file row of `files --csv`."""
    rc, out, err = _run(img, "files", "--csv")
    assert rc in (0, 2), err[-400:]
    for r in csv.DictReader(io.StringIO(out.lstrip("﻿"), newline="")):
        if r["IsDirectory"] in ("False", "false", "0", "") and r["FileRef"] and not r["FileRef"].endswith(":0x0"):
            return r["FileRef"], r["HomeOID"]
    pytest.fail("no file row")


# ── the hidden --oid / --OID spellings of `details --id` ───────────────────────────────

@pytest.mark.parametrize("opt", ["--oid", "--OID"])
def test_details_oid_is_refused_and_names_id(opt):
    img = _img(SAMPLE)
    ref, _home = _a_file(img)
    rc, out, err = _run(img, "details", opt, ref)
    assert rc == 1 and not out, (rc, out[:200])
    assert "--oid is not an option of this command" in err and "--id" in err, err[-300:]


def test_details_id_and_its_two_kept_spellings_give_one_output():
    img = _img(SAMPLE)
    ref, _home = _a_file(img)
    outs = [_run(img, "details", opt, ref) for opt in ("--id", "--ID", "--FileRef")]
    assert all(rc == 0 for rc, _o, _e in outs), [(rc, e[-200:]) for rc, _o, e in outs]
    assert outs[0][1] and outs[0][1] == outs[1][1] == outs[2][1]


def test_control_the_commands_that_take_a_directory_keep_oid():
    img = _img(SAMPLE)
    _ref, home = _a_file(img)
    rc, out, err = _run(img, "dataruns", "--oid", home, "--depth", "0")
    assert rc in (0, 2) and "unrecognized" not in err and "not an option" not in err, err[-300:]
    rc, out, err = _run(img, "timeline", "--oid", home, "--source", "SI", "--csv")
    assert rc in (0, 2) and out.lstrip("﻿").startswith("Timestamp,"), (rc, out[:120], err[-300:])


def test_the_refusal_outside_details_names_id_not_oid():
    rc, out, err = _run(_img(SAMPLE), "files", "--id", "0x701")
    assert rc == 1 and "--id/--path are only valid" in err and "--oid" not in err, err[-300:]


# ── MatchedBy: the FileRef, not "its file ordinal" ─────────────────────────────────

def test_mlog_id_says_its_fileref():
    img = _img(SAMPLE)
    rc, out, err = _run(img, "mlog", "--json")
    assert rc in (0, 2), err[-400:]
    # a file the log names: take the FileRef of a file that `files` lists and that some payload matches
    rc, fout, err = _run(img, "files", "--csv")
    refs = [r["FileRef"] for r in csv.DictReader(io.StringIO(fout.lstrip("﻿"), newline=""))
            if r["FileRef"] and not r["FileRef"].endswith(":0x0")]
    seen = set()
    for ref in refs[:400]:
        rc, out, err = _run(img, "mlog", "--id", ref, "--json")
        if rc not in (0, 2):
            continue
        rows = json.loads(out).get("LogRows") or []       # 1.15.0 (the log rows): the rows' key (was Transactions)
        seen |= {r.get("MatchedBy") for r in rows}
        if "its FileRef" in seen or "its file ordinal" in seen:
            break
    assert "its FileRef" in seen and "its file ordinal" not in seen, seen


# ── a file's row carries its FileRef: dataruns, recyclebin, the children `details` lists, the files `integrity` names ──

BIN = "step6/win11refs8g.raw"                            # a Recycle Bin with content; files and directories under the root
L64 = "step8v4/lab64a.raw"                               # one integrity file `integrity --checksums` does not examine


def _files_refs(img):
    """{FullPath: FileRef} of `files --csv`."""
    rc, out, err = _run(img, "files", "--csv")
    assert rc in (0, 2), err[-400:]
    return {r["FullPath"]: r["FileRef"] for r in csv.DictReader(io.StringIO(out.lstrip("﻿"), newline=""))}


def test_dataruns_rows_carry_the_fileref_files_gives():
    img = _img(BIN)
    want = _files_refs(img)
    rc, out, err = _run(img, "dataruns", "--csv")
    rows = list(csv.DictReader(io.StringIO(out.lstrip("﻿"), newline="")))
    assert rows and list(rows[0])[:2] == ["FileRef", "FullPath"], list(rows[0])[:3]
    bad = [(r["FullPath"], r["FileRef"], want.get(r["FullPath"])) for r in rows if r["FileRef"] != want.get(r["FullPath"])]
    assert not bad, bad[:3]
    rc, out, err = _run(img, "dataruns", "--json")
    jrows = json.loads(out)
    jrows = jrows if isinstance(jrows, list) else next(v for v in jrows.values() if isinstance(v, list))
    assert [j["FileRef"] for j in jrows] == [r["FileRef"] for r in rows]


def test_recyclebin_rows_carry_the_two_filerefs():
    img = _img(BIN)
    want = _files_refs(img)
    rc, out, err = _run(img, "recyclebin", "--csv")
    rows = list(csv.DictReader(io.StringIO(out.lstrip("﻿"), newline="")))
    assert rows and list(rows[0])[:5] == ["UserSID", "IFile", "IFileRef", "RFile", "RFileRef"], list(rows[0])
    by_name = {}
    for p, ref in want.items():
        if p.startswith("$RECYCLE.BIN/"):
            by_name[p.rsplit("/", 1)[-1]] = ref
    for r in rows:
        assert r["IFileRef"] == by_name.get(r["IFile"]), (r["IFile"], r["IFileRef"], by_name.get(r["IFile"]))
        if r["RFilePresent"] in ("true", "True"):
            assert r["RFileRef"] == by_name.get(r["RFile"]), (r["RFile"], r["RFileRef"], by_name.get(r["RFile"]))
        else:
            assert r["RFileRef"] == ""
    rc, out, err = _run(img, "recyclebin")
    assert out.count("    FileRef:        $I ") == len(rows), out[-600:]


def test_details_gives_each_child_its_fileref():
    img = _img(BIN)
    want = _files_refs(img)
    rc, out, err = _run(img, "details", "0x600", "--json")
    assert rc in (0, 2), err[-400:]
    found = []

    def walk(o):
        if isinstance(o, dict):
            if "FileName" in o and "FileRef" in o:
                found.append((o["FileName"], o["FileRef"]))
                return
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(json.loads(out))
    assert found, "details lists no child with a FileRef"
    bad = [(n, ref, want.get(n)) for n, ref in found if n in want and ref != want[n]]
    assert not bad and any(n in want for n, _r in found), (bad[:3], found[:3])
    rc, out, err = _run(img, "details", "0x600")
    assert out.count("    FileRef:          0x") >= len([1 for n, _r in found if n in want])


def test_integrity_names_a_file_with_its_fileref():
    img = _img(L64)
    want = _files_refs(img)
    rc, out, err = _run(img, "integrity", "--checksums")
    line = next((ln for ln in out.splitlines() if "not examined  " in ln), "")
    assert line, out[-800:]
    rest = line.split("not examined  ", 1)[1]
    path = rest.split("  [FileRef ", 1)[0]
    # the FileRef follows the path; the reason a file is not examined may follow it (the 64 KiB rows, gate fixes T1)
    assert path in want and rest.startswith("%s  [FileRef %s]" % (path, want[path])), (line, want.get(path))


# ── the `-v` text: every column of each row, under its name, with the CSV's cell (parity, part 2) ─────────────

V_PAIRS = {
    "dataruns": (["dataruns", "--csv"], ["dataruns", "-v"]),
    "search": (["search", "a", "--csv"], ["search", "a", "-v"]),
    "timestomp": (["timestomp", "--min", "INFO", "--csv"], ["timestomp", "--min", "INFO", "-v"]),
    "reparse": (["reparse", "--csv"], ["reparse", "-v"]),
    "reparse --index": (["reparse", "--index", "--csv"], ["reparse", "--index", "-v"]),
    "security --files": (["security", "--files", "--csv"], ["security", "--files", "-v"]),
}


def _blocks(text, cols):
    """The row blocks of a `-v` text: each run of len(cols) lines that are `cols` in order, as {column: value}."""
    w = max(len(c) for c in cols) + 1
    lines = [ln.strip() for ln in text.splitlines()]
    out, i = [], 0
    while i <= len(lines) - len(cols):
        if all(lines[i + k] == cols[k] + ":" or lines[i + k].startswith(cols[k] + ": ") or
               lines[i + k].startswith((cols[k] + ":").ljust(w) + " ") for k in range(len(cols))):
            out.append({c: lines[i + k][w + 1:].strip() if len(lines[i + k]) > w else "" for k, c in enumerate(cols)})
            i += len(cols)
        else:
            i += 1
    return out


@pytest.mark.parametrize("name", sorted(V_PAIRS))
def test_verbose_text_holds_each_csv_row_under_its_column_names(name):
    img = _img(BIN)
    csv_argv, v_argv = V_PAIRS[name]
    rc, out, err = _run(img, *csv_argv)
    assert rc in (0, 2), err[-400:]
    rows = list(csv.DictReader(io.StringIO(out.lstrip("﻿"), newline="")))
    assert rows, "%s lists no row on this image: the test proves nothing" % name
    cols = list(rows[0])
    rc, text, err = _run(img, *v_argv)
    assert rc in (0, 2), err[-400:]
    blocks = _blocks(text, cols)
    assert len(blocks) == len(rows), (name, len(blocks), len(rows), text[:400])
    want = [{c: (r[c] or "").strip() for c in cols} for r in rows]
    bad = [(b, w_) for b, w_ in zip(blocks, want) if b != w_]
    assert not bad, bad[:1]


@pytest.mark.parametrize("argv", [["ads"], ["specials", "hardlink"]])
def test_typed_listing_verbose_block_holds_the_columns_that_have_a_value(argv):
    # the maintainer, 2026-12-17: a typed listing's block has its type's columns, not the empty ones of the others
    img = _img(BIN)
    rc, out, err = _run(img, *argv, "--csv")
    rows = list(csv.DictReader(io.StringIO(out.lstrip("\ufeff"), newline="")))
    assert rows
    rc, text, err = _run(img, *argv, "-v")
    blocks, cur = [], None
    for ln in text.split("Each row, every column:", 1)[1].splitlines():
        t = ln.strip()
        if t.startswith("Type:"):
            cur = {}
            blocks.append(cur)
        if cur is not None and ":" in t:
            k, v = t.split(":", 1)
            cur[k] = v.strip()
    want = [{c: v.strip() for c, v in r.items() if (v or "") != ""} for r in rows]
    assert blocks == want, (len(blocks), len(want), blocks[:1], want[:1])


def test_usn_list_verbose_shows_every_value_of_the_csv_row_without_a_block():
    img = _img(BIN)
    rc, out, err = _run(img, "usn", "--csv")
    rows = list(csv.DictReader(io.StringIO(out.lstrip("\ufeff"), newline="")))
    rc, text, err = _run(img, "usn", "--list", "-v")
    recs = text.split("\n  USN ")[1:]
    assert len(recs) == len(rows) > 0, (len(recs), len(rows))
    assert "WindowsFileId128:" not in text and "ReasonHex:" not in text          # no block
    cols = ["USN", "Timestamp", "Reason", "ReasonHex", "FileName", "FileRef", "WindowsFileId128", "ParentOID",
            "ParentPathToday", "HomeOID", "FileAttributes", "FileAttributesHex", "RecordLength", "StreamOffset"]
    for r, t in list(zip(rows, recs))[:400]:
        t = "USN " + t
        miss = [c for c in cols if r[c] != "" and r[c] not in t]
        assert not miss, (miss, r, t[:400])
        assert ("(directory)" in t) == (r["IsDirectory"] == "true")
        for c in ("SecurityId", "SourceInfoHex"):
            assert r[c] in ("0x0", "") or r[c] in t, (c, r[c], t[:300])
    # a file's record gives its HomeOID on its own line; a directory's has none. 1.15.0 (the maintainer's decision):
    # the directory's path today follows ParentOID on the Parent line; no joined path
    assert any("\n    HomeOID: " in t for t in recs) and not any("\n    Path:    " in t for t in recs)
    assert any(re.search(r"\n    Parent:  0x[0-9a-f]+  -> \S", t) for t in recs)


def test_recyclebin_verbose_says_there_is_nothing_more_and_the_view_holds_each_csv_value():
    img = _img(BIN)
    rc, out, err = _run(img, "recyclebin", "--csv")
    rows = list(csv.DictReader(io.StringIO(out.lstrip("\ufeff"), newline="")))
    rc, plain, err = _run(img, "recyclebin")
    rc, text, err = _run(img, "recyclebin", "-v")
    assert text == plain + "  -v: this view already shows every column of the CSV; there is no further detail.\n"
    items = plain.split("\n\n  $I")[1:]
    assert len(items) == len(rows) > 0
    for r, t in zip(rows, items):
        t = "$I" + t
        for c in ("UserSID", "IFile", "IFileRef", "RFile", "RFileRef", "OriginalPath", "DeletionTime", "Size"):
            assert r[c] == "" or r[c] in t, (c, r[c], t)
        assert ("present" in t) == (r["RFilePresent"] == "true")


def test_control_the_plain_text_views_are_unchanged_without_v():
    # the block is -v's: a view without -v prints no column label of its CSV as a line
    img = _img(BIN)
    rc, out, err = _run(img, "search", "a")
    assert "FullPath:" not in out and "DataResidency:" not in out
    rc, out, err = _run(img, "recyclebin")
    assert "RFilePresent:" not in out


# ── `usn`: the two identity statements are findings (exit 2) ────────────────────────────

def _tool_module():
    """The tool under test, loaded as a module (its registers are the run's own)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("forefst_under_test_g1", FOREFST)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize("counts", [(1, 0, 5, None), (0, 2, None, 7)])
def test_usn_identity_statements_are_findings(counts, capsys):
    # no corpus image holds such a record, so the count is planted and the real command runs over a real journal
    img = _img(BIN)
    mod = _tool_module()
    mod._usn_identity_counts = lambda records: counts
    rc = mod.cmd_usn(img, ["--csv"], None)
    cap = capsys.readouterr()
    assert cap.out.lstrip("﻿").startswith("USN,"), cap.out[:80]
    said = "the directory attribute and the file ordinal disagree" if counts[0] else "the parent reference has a second half"
    assert said in cap.err, cap.err[-400:]                 # on stderr: stdout carries the export
    assert mod._findings("usn identity"), mod._findings()
    assert mod.rc_escalate(0 if rc is None else rc) == 2


def test_control_usn_without_such_a_record_records_no_identity_finding(capsys):
    img = _img(BIN)
    mod = _tool_module()
    mod.cmd_usn(img, ["--csv"], None)
    capsys.readouterr()
    assert mod._findings("usn identity") == []


# ── `dataruns`: a run the map marks never written is said so, in the three formats (the lab read-out, A345 b) ─────

VSS = "step8v3/labR_23_N2_VSS.raw"                       # shadow-copy storage files and two lab files with such runs


@pytest.mark.parametrize("rel", [VSS, BIN])           # BIN: a sparse file in the Recycle Bin has such runs too
def test_dataruns_marks_a_run_never_written_in_text_csv_and_json(rel):
    img = _img(rel)
    rc, out, err = _run(img, "dataruns", "--json")
    assert rc in (0, 2), err[-400:]
    rows = json.loads(out)["Rows"]
    marked = {r["FullPath"]: sum(1 for x in r["Runs"] if x["NeverWritten"]) for r in rows
              if any(x["NeverWritten"] for x in r["Runs"])}
    assert marked, "no run marked never written on this image: the test proves nothing"
    assert all("NeverWritten" in x and not (x["IsHole"] and x["NeverWritten"]) for r in rows for x in r["Runs"])
    # a file with no such run is not marked: the mark is per run, not per image
    assert any(r["Runs"] and not any(x["NeverWritten"] for x in r["Runs"]) for r in rows)
    rc, out, err = _run(img, "dataruns", "--csv")
    crows = {r["FullPath"]: r["Extents"].count(",NEVER-WRITTEN")
             for r in csv.DictReader(io.StringIO(out.lstrip("\ufeff"), newline=""))}
    assert {p: n for p, n in crows.items() if n} == marked
    rc, out, err = _run(img, "dataruns", "-v")
    assert out.count("(marked never written: reads as zeros, whatever the clusters hold)") == sum(marked.values())


# ── `extract`: runs the map marks never written are stated; --later-data writes their clusters' bytes (A345 b) ───

def test_extract_states_runs_never_written_and_keeps_the_zeros(tmp_path):
    img = _img(VSS)
    out_f = str(tmp_path / "k2.bin")
    rc, out, err = _run(img, "extract", "labR/k/k2.bin", "-o", out_f)
    assert rc == 2, (rc, err[-400:])
    assert "2097152 bytes (512 clusters) of 'k2.bin' are in runs the file's map marks never written" in err
    assert "written as zeros, as Windows reads them" in err and "non-zero byte" in err and "--later-data" in err
    data = open(out_f, "rb").read()
    assert len(data) == 3145728 and data[0x100000:0x300000].count(0) == 0x200000      # the marked run is zeros
    assert data[:0x100000].count(0) < 0x100000                                         # the written run is data


def test_extract_later_data_writes_the_clusters_bytes_and_says_so(tmp_path):
    img = _img(VSS)
    a, b = str(tmp_path / "a.bin"), str(tmp_path / "b.bin")
    _run(img, "extract", "labR/k/k2.bin", "-o", a)
    rc, out, err = _run(img, "extract", "labR/k/k2.bin", "--later-data", "-o", b)
    assert rc == 2 and "--later-data: the output holds the bytes their clusters hold" in err, (rc, err[-400:])
    da, db = open(a, "rb").read(), open(b, "rb").read()
    assert len(da) == len(db) and da[:0x100000] == db[:0x100000]                       # outside the run: the same
    assert db[0x100000:0x300000].count(0) < 0x200000                                   # inside: the clusters' bytes


def test_control_extract_of_a_file_without_such_runs_says_nothing_of_them(tmp_path):
    img = _img(BIN)
    rc, out, err = _run(img, "extract", "forefst_test2/hardlinks/hl1_a.txt", "-o", str(tmp_path / "h.txt"))
    assert rc == 0 and "never written" not in err, (rc, err[-300:])
    rc, out, err = _run(img, "extract", "forefst_test2/hardlinks/hl1_a.txt", "--later-data", "-o", str(tmp_path / "h2.txt"))
    assert rc == 0 and "never written" not in err
    assert open(str(tmp_path / "h.txt"), "rb").read() == open(str(tmp_path / "h2.txt"), "rb").read()


@pytest.mark.parametrize("later", [False, True])
def test_extract_streamed_path_gives_the_bytes_of_the_in_memory_path(later, tmp_path, capsys):
    # a file above the streaming threshold is written by another path (`_StreamedContent`): the threshold is lowered
    # in a module of the tool so that the lab file takes it, and the bytes are compared with the in-memory path's
    img = _img(VSS)
    opt = ["--later-data"] if later else []
    a, b = str(tmp_path / "mem.bin"), str(tmp_path / "stream.bin")
    rc, out, err = _run(img, "extract", "labR/k/k2.bin", *opt, "-o", a)
    assert rc == 2
    mod = _tool_module()
    mod._EXTRACT_STREAM_MIN = 1 << 20
    mod.cmd_extract(img, ["labR/k/k2.bin"] + opt + ["-o", b], None)
    cap = capsys.readouterr()
    assert "are in runs the file's map marks never written" in cap.err
    da, db = open(a, "rb").read(), open(b, "rb").read()
    assert len(da) == len(db) == 3145728 and da == db
    assert (db[0x100000:0x300000].count(0) < 0x200000) == later


# ── `extract -o -` is the standard output (it wrote a file named `-`) ─────────────────────

def test_extract_o_dash_writes_to_stdout_and_makes_no_file(tmp_path):
    img = _img(BIN)
    r1 = subprocess.run([sys.executable, FOREFST, img, "extract", "forefst_test2/hardlinks/hl1_a.txt", "-o", "-"],
                        capture_output=True, cwd=str(tmp_path), timeout=600)
    r2 = subprocess.run([sys.executable, FOREFST, img, "extract", "forefst_test2/hardlinks/hl1_a.txt"],
                        capture_output=True, cwd=str(tmp_path), timeout=600)
    assert r1.returncode == r2.returncode == 0
    assert r1.stdout == r2.stdout and len(r1.stdout) == 400
    assert os.listdir(str(tmp_path)) == []


# ── after the review of the group (group1/REVIEW_group1.md) ───────────────────────────────────

def test_export_recyclebin_states_the_runs_never_written_as_extract_does(tmp_path):
    # the same payload was stated by `extract` and not by `export recyclebin`
    img = _img(BIN)
    rc, out, err = _run(img, "export", "recyclebin", str(tmp_path / "rb"))
    said = [ln for ln in err.splitlines() if "are in runs the file's map marks never written" in ln]
    assert rc == 2 and len(said) == 1, (rc, err[-600:])
    assert "$RECYCLE.BIN/" in said[0] and "non-zero byte" in said[0] and "`extract <that path> --later-data`" in said[0]
    rc2, out2, err2 = _run(img, "export", "recyclebin", str(tmp_path / "rb2"), "--later-data")
    assert rc2 == 1 and "later-data" in err2                # not an option of this command: refused, not ignored


def test_extract_says_nothing_of_runs_never_written_whose_clusters_hold_only_zeros():
    # two thirds of the public sample's files have such a run: a line on each `extract` told nothing the output lacks
    img = _img(SAMPLE)
    rc, out, err = _run(img, "dataruns", "--json")
    path = next(r["FullPath"] for r in json.loads(out)["Rows"] if any(x["NeverWritten"] for x in r["Runs"]))
    r = subprocess.run([sys.executable, FOREFST, img, "extract", path], capture_output=True, timeout=600)
    assert r.returncode == 0 and b"never written" not in r.stderr, r.stderr[-400:]
    assert len(r.stdout) > 4096


@pytest.mark.parametrize("argv", [["ads", "-v", "--csv"], ["search", "a", "-v", "--json"], ["recyclebin", "-v", "--jsonl"],
                                  ["reparse", "-v", "--json"], ["dataruns", "-v", "--csv"]])
def test_verbose_with_a_machine_format_is_said_and_changes_no_byte(argv):
    img = _img(BIN)
    rc, out, err = _run(img, *argv)
    rc0, out0, err0 = _run(img, *[a for a in argv if a != "-v"])
    assert out == out0 and rc == rc0
    line = "-v adds to the text view only"
    assert err.count(line) == 1 and line not in err0, err[-300:]


def test_control_verbose_alone_and_a_search_for_the_name_v_get_no_such_line():
    img = _img(BIN)
    for argv in (["ads", "-v"], ["search", "--csv", "--", "-v"], ["files", "--csv"]):
        rc, out, err = _run(img, *argv)
        assert "-v adds to the text view only" not in err, (argv, err[-300:])


def test_specials_verbose_without_a_type_says_there_is_nothing_more():
    img = _img(BIN)
    rc, out, err = _run(img, "specials", "-v")
    rc0, out0, err0 = _run(img, "specials")
    assert rc == rc0 == 0
    assert out.startswith(out0) and out[len(out0):].strip().startswith("-v: the counts have no further detail")


def test_help_of_export_names_later_data_and_help_of_dataruns_the_extents_cell():
    rc, out, err = _run("help", "export")
    assert "--later-data" in out
    rc, out, err = _run("help", "dataruns")
    assert "NEVER-WRITTEN" in out and "NeverWritten" in out


def test_usn_identity_counts_follow_the_two_conditions():
    # the rule itself, on records made here (no corpus journal holds such a record)
    class R:
        def __init__(self, usn, attrs, idx, parent_idx):
            self.usn, self.file_attrs, self.file_idx, self.parent_idx = usn, attrs, idx, parent_idx
    mod = _tool_module()
    ok = [R(1, 0x10, 0, 0), R(2, 0x20, 5, 0)]              # a directory at ordinal 0, a file at ordinal 5
    assert mod._usn_identity_counts(ok) == (0, 0, None, None)
    assert mod._usn_identity_counts(ok + [R(3, 0x10, 7, 0)]) == (1, 0, 3, None)      # a directory with an ordinal
    assert mod._usn_identity_counts(ok + [R(4, 0x20, 0, 0)]) == (1, 0, 4, None)      # a file at ordinal 0
    assert mod._usn_identity_counts(ok + [R(5, 0x20, 5, 9)]) == (0, 1, None, 5)      # a parent with a second half


# ── after the auditor's letter of 2026-12-17 (section 3, point 6) ─────────────────────────────

def test_a_bundle_manifest_carries_the_version_of_the_tool_that_made_it(tmp_path):
    # the proof runner and the forms golden mask this value before they compare: no instrument read it
    img = _img("step1/win10refsmini.raw")
    rc, out, err = _run(img, "export", "metadata", "-o", str(tmp_path / "b"), "--what", "vbr,chkp")
    assert rc == 0, err[-400:]
    prov = json.load(open(str(tmp_path / "b" / "manifest.json"), encoding="utf-8"))["Provenance"]
    rc, out, err = _run("--version")
    import re
    version = re.search(r"v(\d+\.\d+\.\d+)", out + err).group(1)
    assert prov["ToolVersion"] == version, (prov.get("ToolVersion"), version)


def test_never_written_census_counts_a_cluster_that_cannot_be_read(capsys):
    # the branch no image reaches: the clusters of a run marked never written cannot be read
    mod = _tool_module()

    def _fail(f, off, n):
        raise OSError("planted: cannot read")
    mod._seek_read = _fail
    ext = {"file_vcn": 0, "clusters": 2, "plcn": 0x100, "vlcn": 0x100, "flags": 0x40, "is_hole": False}
    assert mod._ext_unwritten_allocated(ext)
    nw = mod._never_written_census(None, 0, 4096, [ext], 8192, "x.bin", "extract")
    assert nw == {"bytes": 8192, "clusters": 2, "nonzero": 0, "unread": 8192}
    assert "planted: cannot read" in capsys.readouterr().err                  # said once
    nw = mod._never_written_census(None, 0, 4096, [ext], 8192, "x.bin", "extract", quiet=True)
    assert nw["unread"] == 8192 and "planted" not in capsys.readouterr().err   # --later-data: the write pass says it
    mod._never_written_statement(nw, "x.bin", "extract")
    assert "could not be read" in capsys.readouterr().err and mod._findings("extract")
