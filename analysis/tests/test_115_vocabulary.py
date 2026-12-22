"""1.15.0: the identity vocabulary (the maintainer, 2026-12-15; analysis/reports/v1.15/vocab/VOCAB_RULE.md).

- OID: the 64-bit number of an object; file ordinal (`FileOrdinal`): the number a directory gives each file, 0 for
  a directory; FileRef: `OID:ordinal`. `FileID` leaves the outputs.
- `WindowsFileId128`: the FileRef in the long form Windows prints as a file ID, in `files`, `details` and `usn`.
- A directory is pointed to by its OID: `usn` has no second half of the parent.
- `usn` reads IsDirectory from the record's attributes.
- An ordinal is never written without its FileRef in the same row.
- `Id` is a word (`SecurityId`, `USNJournalId`); an acronym stays in capitals (`OwnerSID`, `HomeOID`).
- `--id` takes the short form, a bare OID and the long form.
Each test fails on the tool before the step (analysis/reports/v1.15/item3/work/forefst_v5.py, 477d8449)."""
import ast
import csv
import io
import json
import os
import re
import subprocess
import sys

import pytest

from _repo import REPO                                   # layout-independent; see _repo.py
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import forefst as F                                      # noqa: E402
from test_image_holes_and_page_refs import _corpus_image  # noqa: E402

FOREFST = os.path.join(REPO, "forefst.py")
WORKLOAD = "step5/win11refstestmftecmd.raw"               # a change journal, moves, hard links, 237 directories
TARGET = "0x754:0x4"                                      # its golden target (id_targets.tsv)


def _img(rel):
    p = _corpus_image(rel)
    if not p or not os.path.exists(p):
        pytest.skip("%s not in this tree" % rel)
    return p


def _run(*args, timeout=1800):
    r = subprocess.run([sys.executable, FOREFST] + list(args), capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout, r.stderr


def _rows(text):
    return list(csv.DictReader(io.StringIO(text, newline="")))


def _long(ref):
    a, b = ref.split(":")
    return "0x%016x%016x" % (int(a, 16), int(b, 16))


@pytest.fixture(scope="module")
def files_rows():
    rc, out, err = _run(_img(WORKLOAD), "files", "--csv")
    assert rc == 0, err[-800:]
    return _rows(out)


@pytest.fixture(scope="module")
def usn_rows():
    rc, out, err = _run(_img(WORKLOAD), "usn", "--csv")
    assert rc in (0, 2), err[-800:]
    return _rows(out)


def test_files_long_form_follows_fileref_and_equals_it(files_rows):
    hdr = list(files_rows[0].keys())
    assert hdr[:2] == ["FileRef", "WindowsFileId128"], hdr[:4]
    assert "FileID" not in hdr and "FileOrdinal" in hdr
    assert len(files_rows) > 1000
    for r in files_rows:
        assert re.fullmatch(r"0x[0-9a-f]{32}", r["WindowsFileId128"]), r["WindowsFileId128"]
        assert r["WindowsFileId128"] == _long(r["FileRef"]), (r["FileRef"], r["WindowsFileId128"])


def test_files_directory_row_ordinal_zero_home_and_creation_dir_empty(files_rows):
    dirs = [r for r in files_rows if r["IsDirectory"] == "true"]
    assert len(dirs) > 100
    for r in dirs:
        assert r["FileRef"].endswith(":0x0") and r["FileOrdinal"] == "0x0", (r["FileRef"], r["FileOrdinal"])
        assert r["HomeOID"] == "" and r["CreationDir"] == "", (r["FullPath"], r["HomeOID"], r["CreationDir"])
    files = [r for r in files_rows if r["IsDirectory"] == "false"]
    assert all(r["FileOrdinal"] not in ("", "0x0") and r["FileRef"].split(":")[1] == r["FileOrdinal"] for r in files)


def test_usn_both_forms_no_second_half_of_the_parent(usn_rows):
    hdr = list(usn_rows[0].keys())
    i = hdr.index("FileRef")
    assert hdr[i + 1] == "WindowsFileId128", hdr
    assert not any(h.startswith("ParentFile") for h in hdr), hdr          # a parent is its OID: ParentOID
    assert "ParentOID" in hdr and "FileOrdinal" in hdr and "FileID" not in hdr
    for r in usn_rows:
        assert r["WindowsFileId128"] == _long(r["FileRef"]), (r["USN"], r["FileRef"], r["WindowsFileId128"])


def test_usn_isdirectory_is_the_records_attribute_and_a_directory_has_no_home(usn_rows):
    assert len(usn_rows) > 5000
    n_dir = 0
    for r in usn_rows:
        is_dir = bool(int(r["FileAttributesHex"], 16) & 0x10)
        assert (r["IsDirectory"] == "true") == is_dir, r
        if is_dir:
            n_dir += 1
            assert r["FileOrdinal"] == "0x0" and r["HomeOID"] == "", (r["USN"], r["FileRef"], r["HomeOID"])
        else:
            assert r["HomeOID"] == r["FileRef"].split(":")[0]
    assert n_dir > 500


def test_usn_identity_counts_say_a_disagreeing_record_and_a_parent_with_a_second_half():
    """The counts behind `usn`'s two statements, on planted records: a directory attribute with a non-zero ordinal,
    a file with ordinal 0, a parent reference whose second half is not 0."""
    class R:                                              # the fields `_usn_identity_counts` reads
        def __init__(self, usn, attrs, idx, pidx):
            self.usn, self.file_attrs, self.file_idx, self.parent_idx = usn, attrs, idx, pidx
    recs = [R(1, 0x10, 0, 0), R(2, 0x20, 5, 0), R(3, 0x10, 7, 0), R(4, 0x20, 0, 0), R(5, 0x20, 6, 9)]
    assert F._usn_identity_counts(recs) == (2, 1, 3, 5)
    assert F._usn_identity_counts(recs[:2]) == (0, 0, None, None)
    assert F.usn_is_directory(recs[2]) and not F.usn_is_directory(recs[3])


def test_details_text_and_json_carry_the_long_form_for_a_file_and_a_directory():
    img = _img(WORKLOAD)
    rc, out, err = _run(img, "details", "--id", TARGET)
    assert rc == 0, err[-800:]
    assert re.search(r"(?m)^  WindowsFileId128:   %s " % _long(TARGET), out), out[:900]
    assert re.search(r"(?m)^  FileOrdinal: +0x4$", out) and "FileID" not in out, out[:1500]
    rc, out, err = _run(img, "details", "--id", TARGET, "--json")
    assert rc == 0 and json.loads(out)["WindowsFileId128"] == _long(TARGET)
    rc, out, err = _run(img, "details", "0x779")                      # a directory, text then JSON: the same key
    assert rc == 0 and re.search(r"(?m)^  WindowsFileId128:   %s " % _long("0x779:0x0"), out), out[:900]
    rc, out, err = _run(img, "details", "0x779", "--json")
    doc = json.loads(out)
    assert rc == 0 and doc["FileRef"] == "0x779:0x0" and doc["WindowsFileId128"] == _long("0x779:0x0")


def test_id_takes_the_long_form_with_and_without_0x():
    img = _img(WORKLOAD)
    long = _long(TARGET)
    outs = [_run(img, "details", "--id", v) for v in (TARGET, long, long[2:])]
    assert all(rc == 0 for rc, _o, _e in outs)
    assert outs[0][1] == outs[1][1] == outs[2][1]
    rc, out, err = _run(img, "details", "--id", "0x1234567890123456789")
    assert rc == 1 and "longer than an OID" in err and "32 digits" in err, err[-400:]
    assert F._parse_id_ref(long) == F._parse_id_ref(long[2:]) == F._parse_id_ref(TARGET) == (0x754, 4)
    assert F._parse_id_ref("0x703") == (0x703, 0)


def _walk(o, path=""):
    if isinstance(o, dict):
        yield path, o
        for k, v in o.items():
            yield from _walk(v, path + "/" + k)
    elif isinstance(o, list):
        for v in o:
            yield from _walk(v, path)


@pytest.mark.parametrize("form", [("files", "--jsonl"), ("usn", "--json"), ("summary", "--json"),
                                  ("fastsummary", "--json"), ("reparse", "--index", "--json"),
                                  ("details", "--id", TARGET, "--json")])
def test_an_ordinal_is_never_written_without_its_fileref_in_the_same_row(form):
    """The rule that keeps `0x501` (the change journal's ordinal in directory 0x520) from reading as the object
    0x501: wherever `FileOrdinal` is written, `FileRef` is in the same object, and it ends with that ordinal."""
    rc, out, err = _run(_img(WORKLOAD), *form)
    assert rc in (0, 2), err[-800:]
    docs = [json.loads(l) for l in out.splitlines() if l.strip()] if "--jsonl" in form else [json.loads(out)]
    seen = 0
    for doc in docs:
        for path, d in _walk(doc):
            if d.get("FileOrdinal") not in (None, ""):
                seen += 1
                assert d.get("FileRef"), "%s: FileOrdinal %r with no FileRef" % (path, d["FileOrdinal"])
                assert int(d["FileRef"].split(":")[1], 16) == int(d["FileOrdinal"], 16), (path, d["FileRef"])
    assert seen > 0, "no FileOrdinal in %s: the test checked nothing" % " ".join(form)


def test_the_rule_can_fail_on_a_planted_row():
    doc = {"Children": [{"Name": "Change Journal", "FileOrdinal": "0x501"}]}
    bad = [p for p, d in _walk(doc) if d.get("FileOrdinal") not in (None, "") and not d.get("FileRef")]
    assert bad == ["/Children"]


def test_spelling_id_is_a_word_and_acronyms_stay_in_capitals(files_rows, usn_rows):
    hdr = set(files_rows[0]) | set(usn_rows[0])
    assert {"SecurityId", "OwnerSID", "GroupSID", "HomeOID", "ParentOID"} <= hdr, sorted(hdr)
    bad = sorted(h for h in hdr if re.search(r"(?<![OSUG])IDs?(?![a-z])|Sid(?![a-z])|Oid(?![a-z])", h))
    assert not bad, bad
    assert F.out_key("usn_journal_id") == "USNJournalId" and F.out_key("type_id") == "TypeId"
    assert F.out_key("owner_sid") == "OwnerSID" and F.out_key("home_oid") == "HomeOID"
    assert F.out_key("windows_file_id128") == "WindowsFileId128"


@pytest.mark.parametrize("cmd", sorted(F.CMD_HELP))
def test_no_help_text_uses_a_name_the_vocabulary_retired(cmd):
    r = subprocess.run([sys.executable, FOREFST, "IMG", cmd, "--help"], capture_output=True, text=True, timeout=120)
    out = r.stdout + r.stderr
    # a help text did come back: a crash prints no old name either
    assert r.returncode == 0 and (" %s " % cmd) in out.splitlines()[0] and "Traceback" not in out, out[-600:]
    old = sorted(set(m.group(0) for m in re.finditer(
        r"\bFileID\b|\bFileId\b|\bfile id\b|\bOwnerSid\b|\bGroupSid\b|ParentFileI[Dd]|\b[A-Z][A-Za-z]*[a-z]ID\b", out)))
    assert not old, "%s --help still says %s" % (cmd, old)


# -- 1.15.0: no printed string of the tool keeps "file id" (the golden of the vocabulary step found a reworded
#    sentence; the search it led to found five messages the step had missed: vocab/RESULT_golden.md section 6) --
_FILE_ID_WORD = re.compile(r"(?i)(?<![A-Za-z0-9])file[ _-]?ids?(?![A-Za-z0-9_])")
_WINDOWS_OWN_NAME = re.compile(r"as a file ID\b")          # Windows' own name for its long form: kept on purpose


def _printed_file_id(source):
    """(line, text) of every string of a source that says "file id" in some spelling (file id, file-ID, FILEID,
    file_id) and can be printed: not a docstring, not an internal key (the whole string is one identifier AND it is
    not a piece of an f-string: `f"dir {a} file_id {b}"` has the piece " file_id "), not Windows' own name."""
    tree = ast.parse(source)
    doc, piece = set(), set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)) and n.body \
                and isinstance(n.body[0], ast.Expr) and isinstance(getattr(n.body[0], "value", None), ast.Constant) \
                and isinstance(n.body[0].value.value, str):
            doc.add(id(n.body[0].value))
        if isinstance(n, ast.JoinedStr):
            piece.update(id(v) for v in n.values)
    out = []
    for n in ast.walk(tree):
        if not (isinstance(n, ast.Constant) and isinstance(n.value, str)) or id(n) in doc:
            continue
        if id(n) not in piece and re.fullmatch(r"\w+", n.value):
            continue
        allowed = [m.span() for m in _WINDOWS_OWN_NAME.finditer(n.value)]
        for m in _FILE_ID_WORD.finditer(n.value):
            if not any(a <= m.start() and m.end() <= b for a, b in allowed):
                out.append((n.lineno, n.value[max(0, m.start() - 40): m.end() + 30]))
    return sorted(out)


def test_no_printed_string_of_the_tool_says_file_id():
    with open(FOREFST, encoding="utf-8") as fh:
        bad = _printed_file_id(fh.read())
    assert not bad, "printed strings that keep the old word: %r" % (bad,)


def test_the_string_rule_can_fail_on_planted_messages():
    planted = (
        'def f(a, b):\n'
        '    "a docstring may say file id"\n'
        '    d = {"file_id": 1}\n'
        '    print("the parent file-ID ordinal is 0")\n'
        '    die("--fileref wants HOMEOID:FILEID")\n'
        '    note(f"dir 0x{a:x} file_id {b}")\n'
        '    print("the long form Windows prints as a file ID")\n'
        '    print("WindowsFileId128 and ParentFileID are names, not the word")\n')
    assert [line for line, _ in _printed_file_id(planted)] == [4, 5, 6]



# -- 1.15.0 (the review of 2026-12-16, B9): the rule above reads one retired WORD. This one reads every retired NAME
#    (ObjectRef, FileID, ParentFileID, TargetOID, OwnerSid, GroupSid, HomeBackref, a name ending in ID where Id is a
#    word, a name ending in Oid or Sid) in every string of the tool, docstrings apart: as a whole string (a column, a
#    key) or inside a sentence. Measured when written: 97 in the published 1.14.3, none in this tool. --
_RETIRED_NAME = re.compile(
    r"\bObjectRef\b|(?<![A-Za-z])FileI[Dd](?![A-Za-z0-9])|\bParentFile(?:I[Dd]|Ref)\b|\bTargetOID\b|\btarget_oid="
    r"|\b(?:Owner|Group)Sid\b|\bHomeBackref\b|\b[A-Z][A-Za-z]*[a-z]ID\b|\b[A-Za-z]+(?:Oid|Sid)\b")


def _strings_with_a_retired_name(source):
    """(line, name) of every string constant of a source, docstrings apart, that holds a name the vocabulary retired."""
    tree = ast.parse(source)
    doc = set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)) and n.body \
                and isinstance(n.body[0], ast.Expr) and isinstance(getattr(n.body[0], "value", None), ast.Constant) \
                and isinstance(n.body[0].value.value, str):
            doc.add(id(n.body[0].value))
    out = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in doc:
            out += [(n.lineno, m.group(0)) for m in _RETIRED_NAME.finditer(n.value)]
    return sorted(out)


def test_no_string_of_the_tool_keeps_a_retired_name():
    with open(FOREFST, encoding="utf-8") as fh:
        bad = _strings_with_a_retired_name(fh.read())
    assert not bad, "strings that keep a retired name: %r" % (bad[:20],)


def test_the_name_rule_can_fail_on_planted_strings():
    planted = (
        'def f(row):\n'
        '    "a docstring may name ObjectRef and FileID"\n'
        '    cols = ["FileRef", "ObjectRef", "FileOrdinal", "FileID"]\n'
        '    print("the OwnerSid of the file, and its GroupSid")\n'
        '    key = "USNJournalID"\n'
        '    note(f"record {row} target_oid=0x700, ParentFileID 0")\n'
        '    good = ["WindowsFileId128", "OwnerSID", "HomeOID", "TableOID", "JournalId", "SecurityId", "GUID"]\n'
        '    print("the long form Windows prints as a file ID; ParentOID is a directory")\n')
    assert _strings_with_a_retired_name(planted) == [
        (3, "FileID"), (3, "ObjectRef"), (4, "GroupSid"), (4, "OwnerSid"), (5, "USNJournalID"),
        (6, "ParentFileID"), (6, "target_oid=")]


@pytest.mark.parametrize("args,said", [
    (("timeline", "--fileref", "0x600"), "--fileref wants HomeOID:FileOrdinal"),
    (("extract", "--id", "0x600"), "refers to a DIRECTORY (file ordinal 0)"),
    (("extract", "--id", "0x600:0xfffffff"), "no file found for --id 0x600:0xfffffff (HomeOID:FileOrdinal)"),
])
def test_refusals_name_the_parts_of_a_fileref_as_the_vocabulary_does(args, said):
    rc, out, err = _run(_img(WORKLOAD), *args)
    assert rc == 1 and said in err, (rc, err[-400:])
    assert not _FILE_ID_WORD.search(err), err[-400:]


def test_usn_info_note_says_file_ordinal():
    rc, out, err = _run(_img(WORKLOAD), "usn", "--info")
    assert rc in (0, 2), err[-400:]
    assert "and the parent's file ordinal is 0" in out and not _FILE_ID_WORD.search(out), out[-1200:]

