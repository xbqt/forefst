"""1.15.0, group 2 (analysis/reports/v1.15/group2/RESULT_group2.md): the `deleted` break and the rules the labs add.

Each test of a change fails on the tool before the group (efa6369b); the controls pass on both.
FOREFST_UNDER_TEST names another copy of the tool to run (the group's working copy, before its install)."""
import ast
import csv
import importlib.util
import io
import os
import re
import struct
import subprocess
import sys

import pytest

from _repo import REPO                                   # layout-independent; see _repo.py
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_image_holes_and_page_refs import _corpus_image  # noqa: E402

FOREFST = os.environ.get("FOREFST_UNDER_TEST") or os.path.join(REPO, "forefst.py")


def _img(rel):
    p = _corpus_image(rel)
    if not p or not os.path.exists(p):
        pytest.skip("%s not in this tree" % rel)
    return p


def _run(*args, timeout=1800):
    r = subprocess.run([sys.executable, FOREFST] + list(args), capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout, r.stderr


def _tool_module():
    spec = importlib.util.spec_from_file_location("forefst_under_test_g2", FOREFST)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ── separator keys of an index node listed as files (the lab read-out of 2026-12-16, intake A345 a) ─────────────────

def _name_row(name, vl):
    """A row as the scanner reads it: 16-byte header, a type-0x30 key with `name`, a value of `vl` zero bytes."""
    key = struct.pack("<HH", 0x30, 0) + name.encode("utf-16-le")
    key += b"\x00" * (-len(key) % 8)
    vo = 0x10 + len(key)
    size = vo + vl
    return struct.pack("<I6H", size, 0x10, len(key), 0, vo, vl, 0) + key + b"\x00" * vl


def _page(inner, listed_rows, free_rows):
    """A 16 KiB page: the rows of `listed_rows` named by the index array, those of `free_rows` in its free space."""
    page = bytearray(0x4000)
    page[:4] = b"MSB+"
    struct.pack_into("<I", page, 0x50, 0x28)                 # the node header follows the 40-byte descriptor
    thoff = 0x50 + 0x28
    off, listed = thoff + 0x28, []
    for r in listed_rows:
        page[off:off + len(r)] = r
        listed.append(off - thoff)
        off += len(r) + (-len(r) % 8)
    off += 0x100                                             # free space, then the rows no index entry names
    for r in free_rows:
        page[off:off + len(r)] = r
        off += len(r) + (-len(r) % 8)
    astart = 0x3f00 - thoff
    for i, o in enumerate(listed):
        struct.pack_into("<I", page, thoff + astart + 4 * i, o)
    aend = astart + 4 * len(listed)
    struct.pack_into("<10I", page, thoff, 0x28, off - thoff, 0, 0x100 if inner else 0, astart, len(listed), 0, 0, aend, 0)
    return bytes(page)


def _keyless(vl):
    """The leftmost child's row of an index node: no key, a page reference as value."""
    return struct.pack("<I6H", 0x10 + vl, 0x10, 0, 0, 0x10, vl, 0) + b"\x11" * vl


def test_separator_rows_in_the_free_space_of_an_index_node_with_one_keyless_row_are_not_entries():
    mod = _tool_module()
    page = _page(True, [_keyless(48)], [_name_row("a0:", 48), _name_row("b01/", 48)])
    aside = __import__("collections").Counter()
    got = mod._scan_page_slack(page, 0x1234, "slack", aside=aside)
    assert [e["name"] for e in got] == [] and aside["separator"] == 2, ([e["name"] for e in got], dict(aside))


def test_control_the_same_rows_on_a_leaf_are_read_as_entries():
    # the planted page can show its counterexample: with the index flag clear the two rows are entries
    mod = _tool_module()
    page = _page(False, [_keyless(48)], [_name_row("a0:", 48), _name_row("b01/", 48)])
    got = mod._scan_page_slack(page, 0x1234, "slack")
    assert sorted(e["name"] for e in got) == ["a0:", "b01/"]


def test_an_entry_row_left_in_an_index_node_is_still_read_beside_a_separator():
    # an index node's free space also keeps whole entry rows of the leaf it was before a split: another value length
    mod = _tool_module()
    page = _page(True, [_keyless(48)], [_name_row("a0:", 48), _name_row("kept.txt", 84)])
    got = mod._scan_page_slack(page, 0x1234, "slack")
    assert [e["name"] for e in got] == ["kept.txt"]


def test_the_lab_image_no_longer_lists_the_three_separator_keys():
    img = _img("step8v4/labT_12_DEL1.raw")
    rc, out, err = _run(img, "deleted", "--full", "--csv")
    assert rc in (0, 2), err[-400:]
    names = [r["FileName"] for r in csv.DictReader(io.StringIO(out.lstrip("﻿"), newline=""))]
    assert not [n for n in names if n in ("a0:", "b01/", "b03/")], [n for n in names if n in ("a0:", "b01/", "b03/")]
    assert len(names) > 100                                 # the listing is still there


# ── the `deleted` break: statuses, `--with-live`, the columns (decisions D1, D2, D5, D6 of 2026-12-13 / 2026-12-17) ──

class _Live(dict):
    """A live-identity index as `_classify_remnants` reads it: {(name, creation time): directories}, plus `refs`
    and `times`."""
    refs, times = {}, {}


def _remnant(name, ct, table, **more):
    e = {"name": name, "create_time": ct, "modify_time": ct, "owning_table_oid": table, "vd": b"\x01" * 0x60,
         "plcn": 0x100, "page_off": 0x200, "tag": "slack of a live page", "confidence": "high"}
    e.update(more)
    return e


T0 = 134000000000000000          # a plausible time (2025)


def test_a_row_of_a_live_file_found_in_another_directory_is_live_under_another_name_or_place():
    """The lab read-out (A345 e): the old row of a moved file read "still present". The entries are split by place."""
    F = _tool_module()
    live = _Live({("a.txt", T0): {0x710}})
    raw = [_remnant("a.txt", T0, 0x710), _remnant("a.txt", T0, 0x720, page_off=0x400)]
    ents = F._classify_remnants(raw, live, {0x710: "new", 0x720: "old"}, {0x710: [1], 0x720: [2]})
    assert sorted((e["status"], e["owning_table_oid"]) for e in ents) == [
        ("live under another name or place", 0x720), ("still present", 0x710)]
    assert all(e["live_paths"] == ["new/a.txt"] for e in ents)


def test_the_status_words_of_the_break():
    F = _tool_module()
    assert F._ST_DELETED_OR_RENAMED == "deleted or renamed"
    assert F._ST_ELSEWHERE == "live under another name or place"
    assert F._LIVE_STATUSES == ("live under another name or place", "same file, other creation time", "still present")
    assert not hasattr(F, "_ST_RENAMED")


def test_the_line_for_the_rows_not_listed_and_the_table_without_them():
    F = _tool_module()
    assert F._not_listed_line({}) == [] and F._not_listed_line(None) == []
    ln = F._not_listed_line({"still present": 812, "live under another name or place": 183,
                             "same file, other creation time": 24})
    assert ln == ["  Not listed: 1019 older rows of files that still exist (183 live under another name or place; "
                  "24 same file, other creation time; 812 still present). Add --with-live to list them."]
    e = {"status": "deleted"}
    t = "\n".join(F._view_table([e], lambda x: "metadata_only", False))
    assert "DELETED OR RENAMED" in t and "STILL PRESENT" not in t and "LIVE UNDER" not in t
    t = "\n".join(F._view_table([e], lambda x: "metadata_only", True))
    assert "STILL PRESENT" in t and "LIVE UNDER ANOTHER NAME OR PLACE" in t


def test_the_columns_of_the_break_and_no_made_up_path():
    F = _tool_module()
    cols = F.DELETED_CSV_COLUMNS
    assert cols[:6] == ["FileName", "IsDirectory", "FoundIn", "FoundInPath", "Content", "ContentReason"]
    assert not {"RecoverySource", "RecoveredFrom", "Recoverability", "Reliability"} & set(cols)
    assert F.EARLIER_CSV_COLUMNS[3] == "FoundIn"
    # a row found in a page of a directory that is gone: no path, the table's id, and the parent said gone
    ents = F._classify_remnants([_remnant("gone.txt", T0, 0x7ff)], _Live(), {0x710: "kept"}, {0x710: [1]})
    row = F._deleted_entry_row(ents[0])
    assert row["FoundInPath"] == [] and row["FoundInTable"] == "0x7ff" and ents[0].get("parent_deleted")
    assert set(row) == set(cols)
    assert row["Content"] == "none" and row["ContentReason"] == "only the description of the file was found"
    assert row["Status"] == "deleted or renamed"


def test_every_verdict_code_has_a_content_word():
    F = _tool_module()
    assert set(F._CONTENT_OF.values()) == {"exact", "best-effort", "none", "not-applicable"}
    for code in ("recoverable_inline", "inline_not_whole", "extent_backed", "extent_in_live", "metadata_only",
                 "map_not_carveable", "content_zero_or_absent", "fragment_only", "live_file_map", "live_file_inline",
                 "directory", "empty", "empty_symlink"):
        assert code in F._CONTENT_OF and code in F._VIEW_COLUMN, code
    assert F._CONTENT_OF["recoverable_inline"] == "exact" and F._CONTENT_OF["inline_not_whole"] == "best-effort"
    assert F._CONTENT_OF["extent_in_live"] == "none" and F._CONTENT_OF["directory"] == "not-applicable"


# ── rule 2.2: a carve whose clusters are all in live files' extents (D4) ───────────────────────────────────────────

def test_where_the_clusters_are_now_is_part_of_the_reason():
    F = _tool_module()
    chk = {"refuse": None, "clusters": 4, "same": 0, "live_other": 0, "other": 0, "none": 4, "unmapped": 0,
           "holders": [], "unread": 0, "undecoded": 0, "unread_pages": 0}
    assert F._where_words(chk) == "no live file's extents hold them now"
    chk.update(other=3, none=1, holders=[("a/b.bin", 3)])
    # 1.15.0 (the shared-clusters rule): one clause per class
    assert F._where_words(chk) == ("1 is in no live file's extents now; 3 are in other live files' extents (a/b.bin), "
                                   "at another offset or in a file of another size: the bytes there are those files'; "
                                   "they are this file's too only if the range was cloned from it (the maps do not tell)")
    assert F._where_words(None) == "whether live files' extents hold them now was not checked"
    chk.update(unread=2)
    assert F._where_words(chk).endswith("(not checked: the files of 2 objects could not be read)")


# ── rule 2.3: the wholeness check behind `exact` (the lab read-out, A351) ──────────────────────────────────────────

def _blank_page(n=0x10000):
    return bytearray(b"\xaa" * n)


def test_the_wholeness_check_on_planted_rows():
    F = _tool_module()
    # 80 zero bytes that begin exactly at a 4 KiB block start inside the row, the byte before not zero: not whole
    page = _blank_page()
    page[0x2000:0x2000 + 80] = b"\x00" * 80
    assert F._row_not_whole(page, 0x1f00, 0x40, 0x2200, []) == ("zeros", 0x2000 - 0x1f40, 80)
    # the planted counterexample: the row's own zeros run across the block start (the byte before is zero too)
    page = _blank_page()
    page[0x1ff0:0x2000 + 80] = b"\x00" * (0x10 + 80)
    assert F._row_not_whole(page, 0x1f00, 0x40, 0x2200, []) is None
    # 79 zero bytes are not enough; zeros that begin after the block start are not at it
    page = _blank_page()
    page[0x2000:0x2000 + 79] = b"\x00" * 79
    assert F._row_not_whole(page, 0x1f00, 0x40, 0x2200, []) is None
    page = _blank_page()
    page[0x2004:0x2004 + 200] = b"\x00" * 200
    assert F._row_not_whole(page, 0x1f00, 0x40, 0x2200, []) is None
    # a row the page lists begins inside the span: not whole; one that begins at the span's end is another row
    page = _blank_page()
    assert F._row_not_whole(page, 0x1f00, 0x40, 0x2200, [0x100, 0x2100, 0x3000]) == ("listed row", 0x2100 - 0x1f40, 0)
    assert F._row_not_whole(page, 0x1f00, 0x40, 0x2200, [0x1f00, 0x2200]) is None     # itself, and the row after it
    # a row that crosses no block start passes
    assert F._row_not_whole(_blank_page(), 0x1100, 0x40, 0x1300, []) is None


def test_the_reason_of_a_row_that_is_not_whole_names_the_place_in_the_files_bytes():
    F = _tool_module()
    vd = 0x100                              # the place of the file's bytes in the row's value, as the decoder gives it
    decoded = b"FILEBYTES" * 20
    w = F._not_whole_words(("zeros", 0x100 + 0x10, 80), vd, decoded)
    assert w == ("the row holds the bytes, but 80 of them (at offset 0x10) read as zeros at a block boundary of its "
                 "page: they are not the file's")
    # a run that begins before the bytes and ends inside them: only the bytes it covers are counted
    w = F._not_whole_words(("zeros", 0x100 - 44, 80), vd, decoded)
    assert w.startswith("the row holds the bytes, but 36 of them (at offset 0x0) read as zeros")
    # a run that goes past the end of the bytes
    assert F._not_whole_words(("zeros", 0x100 + 170, 80), vd, decoded).startswith(
        "the row holds the bytes, but 10 of them (at offset 0xaa)")
    assert F._not_whole_words(None, vd, decoded) is None
    assert "the row is not whole" in F._not_whole_words(("zeros", 0x4, 80), vd, decoded)      # in the row, before the bytes
    assert "another row the page lists" in F._not_whole_words(("listed row", 0x100 + 0x40, 0), vd, decoded)


def test_the_three_wrong_exact_contents_of_the_64k_labs_are_best_effort():
    """The lab truth (READOUT_STEP8V4 section 6): 1 and 2 contents labelled EXACT were not the file's."""
    for rel, n in (("step8v4/lab64a.raw", 1), ("step8v4/lab64b.raw", 2)):
        rc, out, err = _run(_img(rel), "deleted", "--full", "--csv")
        rows = list(csv.DictReader(io.StringIO(out.lstrip("﻿"), newline="")))
        nw = [r for r in rows if r["ContentReason"].startswith("the row holds the bytes, but")]
        assert rc == 0 and len(nw) == n and all(r["Content"] == "best-effort" for r in nw), (rel, rc, len(nw))
        assert all("wholeness check" in r["ContentReason"] for r in rows if r["Content"] == "exact")


# ── rule 2.4: an earlier version says so ──────────────────────────────────────────────────────────────────────────

def test_an_earlier_version_of_a_deleted_file_says_so():
    F = _tool_module()
    old = {"name": "a.doc", "status": "deleted", "identity_ref": "0x720:0x3", "modify_time": T0, "vd": b"",
           "copies": [{"times": (T0, T0, T0, T0)}]}
    new = {"name": "b.doc", "status": "deleted", "identity_ref": "0x720:0x3", "modify_time": T0 + 10**9, "vd": b"",
           "copies": [{"times": (T0, T0 + 10**9, T0, T0)}]}
    other = {"name": "c.doc", "status": "deleted", "identity_ref": "0x720:0x4", "modify_time": T0, "vd": b""}
    lone = {"name": "d.doc", "status": "deleted or renamed", "modify_time": T0, "vd": b"",
            "copies": [{"times": (T0, T0, T0, T0)}, {"times": (T0, T0 + 5, T0, T0)}]}
    livee = {"name": "e.doc", "status": "still present", "identity_ref": "0x720:0x3", "modify_time": T0 - 5, "vd": b""}
    F._mark_earlier_versions([old, new, other, lone, livee])
    assert old.get("_earlier_than") == T0 + 10**9 and "_earlier_than" not in new and "_earlier_than" not in other
    assert lone.get("_earlier_than") == T0 + 5              # a later copy of the same entry
    assert "_earlier_than" not in livee                     # a live file's row is not judged here
    code, words, _b = F._deleted_recoverability(old)
    assert words.endswith("; an earlier version: a later row of the same file was found (modified %s)"
                          % F.ft_iso(T0 + 10**9))
    assert F._deleted_recoverability(new)[1].count("an earlier version") == 0


# ── the row set and the detailed text, on a lab image ─────────────────────────────────────────────────────────────

def test_deleted_lists_no_live_file_row_without_with_live_and_says_how_many():
    img = _img("step8v4/labT_12_DEL1.raw")
    rc, out, err = _run(img, "deleted", "--csv")
    rows = list(csv.DictReader(io.StringIO(out.lstrip("﻿"), newline="")))
    assert rc == 0 and rows and {r["Status"] for r in rows} <= {"deleted", "deleted or renamed"}
    assert "Not listed: " in err and "Add --with-live to list them." in err.replace("\n", " ").replace("  ", " ")
    rc2, out2, _e2 = _run(img, "deleted", "--with-live", "--csv")
    rows2 = list(csv.DictReader(io.StringIO(out2.lstrip("﻿"), newline="")))
    live = {"live under another name or place", "same file, other creation time", "still present"}
    assert rc2 == 0 and len(rows2) > len(rows) and {r["Status"] for r in rows2} & live
    assert [r for r in rows2 if r["Status"] not in live] == rows        # the deleted rows are the same rows


def test_deleted_v_prints_the_columns_of_the_csv_under_each_row():
    img = _img("step8v4/labT_12_DEL1.raw")
    rc, out, _e = _run(img, "deleted", "--csv")
    rows = list(csv.DictReader(io.StringIO(out.lstrip("﻿"), newline="")))
    rc2, text, _e2 = _run(img, "deleted", "-v")
    assert rc == 0 and rc2 == 0
    valued = [c for c in rows[0] if any(r[c] != "" for r in rows)]
    import re
    labels = set(re.findall(r"(?m)^\s*([A-Za-z][A-Za-z0-9_]*):", text))
    assert not [c for c in valued if c not in labels], [c for c in valued if c not in labels]
    assert text.count("ContentReason:") >= len([r for r in rows if r["FoundIn"] != "checkpoint comparison"])


# ── the statements no tool run reaches (the executed-lines check of the group): each run here, in process ──────────

def test_the_row_builders_of_the_other_kinds_of_row():
    F = _tool_module()
    cols = set(F.DELETED_CSV_COLUMNS)
    t = F._deleted_trash_row({"object_ref": "0x701:0x2", "key_hex": "aa", "value_hex": "bb"})
    assert set(t) == cols and t["FoundIn"] == "Trash table" and t["Content"] == "none" and t["RawKey"] == "aa"
    assert t["ContentReason"] == "a raw key/value row of the Trash table" and t["FileRef"] == "0x701:0x2"
    k = F._deleted_ckpt_row("removed", ["a/b.txt"], [], "0x701:0x2", "previous")
    assert set(k) == cols and k["FileName"] == "b.txt" and k["PreviousPaths"] == ["a/b.txt"] and k["LiveFile"] == []
    assert k["Content"] == "none" and k["Status"] == "in the previous checkpoint only"
    assert F._deleted_ckpt_row("added", [], ["x"], "name:x")["FileRef"] == ""
    o = F._deleted_orphan_row({"name": "DIR_OID_0x7ff", "oid": 0x7ff, "create_time": T0})
    assert set(o) == cols and o["Content"] == "not-applicable" and o["FileRef"] == "0x7ff:0x0" and o["IsDirectory"] is True
    # an entry that carries only its own path (no list of every copy's)
    e = _remnant("p.txt", T0, 0x710, status="deleted or renamed", owning_path="kept/sub")
    assert F._deleted_entry_row(e)["FoundInPath"] == ["kept/sub"]


def test_the_wholeness_check_edges_and_the_backing_row():
    F = _tool_module()
    assert F._row_not_whole(_blank_page(), 0x1f00, 0x40, 0, []) is None               # a span that is not known
    vd = b"\x11" * 0x100 + b"FILEBYTES" * 20
    w = F._not_whole_words(("listed row", 0x10, 0), 0x100, b"FILEBYTES" * 20)         # the other row begins before the bytes
    assert w == ("the row holds the bytes, but another row the page lists begins inside the row (at offset 0x10 of "
                 "its value): the row is not whole")
    # a split file's bytes held in its backing row: exact when the backing passes, best effort with the reason when not
    assert F._backing_inline_verdict(b"abc", False)[0] == "recoverable_inline"
    assert F._backing_inline_verdict(b"abc", False, "why")[:2] == ("inline_not_whole", "why")
    assert F._backing_inline_verdict(b"abc", True, "why")[0] == "live_file_inline"     # a live file's row stays held back
    e = {"name": "s.bin", "status": "deleted", "vd": b"\x01" * 0x50, "resident": False, "t40_inline": b"FILEBYTES" * 20,
         "t40_backing": vd, "t40_not_whole": ("zeros", 0x100 + 9, 80)}
    orig = F._backing_inline_data
    F._backing_inline_data = lambda v, **k: (k["_place"].append(0x100), b"FILEBYTES" * 20)[1]   # the decoder's place
    try:
        code, words, got = F._deleted_recoverability(e)
    finally:
        F._backing_inline_data = orig
    assert code == "inline_not_whole" and got == b"FILEBYTES" * 20 and "80 of them (at offset 0x9)" in words
    # the place is the decoder's, not the first copy of the bytes in the value (a short content can occur twice)
    assert "at offset 0x3" in F._not_whole_words(("zeros", 0x113, 80), 0x110, b"AB" * 60)
    assert "the row is not whole" in F._not_whole_words(("zeros", 0x113, 80), None, b"AB" * 60)
    assert F._CONTENT_OF[code] == "best-effort"
    # the backing-row scanner carries the check's answer
    key = struct.pack("<HHHH", 0x40, 0, 0, 0) + struct.pack("<QQ", 5, 0x710)
    row = struct.pack("<I6H", 0x28 + 0x400, 0x10, len(key), 0, 0x28, 0x400, 0) + key + b"\x55" * 0x400
    page = bytearray(b"\x00" * 0x4000)
    page[:4] = b"MSB+"
    struct.pack_into("<I", page, 0x50, 0x28)
    struct.pack_into("<10I", page, 0x78, 0x28, 0x100, 0, 0, 0x3e00, 0, 0, 0, 0x3e00, 0)      # a leaf that lists no row
    at = 0x1e00
    page[at:at + len(row)] = row
    page[0x2000:0x2000 + 80] = b"\x00" * 80                                             # zeros at the block start
    got = F._scan_page_slack_t40(bytes(page))
    assert len(got) == 1 and got[0]["file_id"] == 5 and got[0]["not_whole"] == ("zeros", 0x2000 - (at + 0x28), 80)
    page[0x2000:0x2000 + 80] = b"\x55" * 80
    assert F._scan_page_slack_t40(bytes(page))[0]["not_whole"] is None


# ── after the review of the group (REVIEW_group2.md): each finding has its test ───────────────────────────────────

def _run_in_process(argv, patch=None):
    """One command of the tool under test in this process: (exit code, stdout, stderr)."""
    import contextlib
    F = _tool_module()
    if patch:
        patch(F)
    old_argv, out, err, rc = sys.argv, io.StringIO(), io.StringIO(), 0
    sys.argv = ["forefst"] + argv
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                F.main()
            except SystemExit as e:
                rc = e.code or 0
    finally:
        sys.argv = old_argv
    return rc, out.getvalue(), err.getvalue()


def test_a_read_error_in_the_live_files_index_gives_exit_2_whatever_entry_needs_it_first():
    """F1: a deleted row built the index held and a live row not, and the first to need it decided the exit code."""
    img = _img("step8v4/labT_12_DEL1.raw")

    def patch(F):
        orig_build, orig = F._build_live_cluster_index, F._analyze_dir_extents
        state = {"armed": False, "hit": None}

        def build(*a, **k):
            state["armed"] = True
            try:
                return orig_build(*a, **k)
            finally:
                state["armed"] = False

        def ade(f, ps, cs, tr, obj_map, oid, **k):
            r = orig(f, ps, cs, tr, obj_map, oid, **k)
            if state["armed"] and state["hit"] in (None, oid) and r:
                state["hit"] = oid
                raise OSError("planted read error")
            return r
        F._build_live_cluster_index, F._analyze_dir_extents = build, ade
    for extra in ([], ["--with-live"], ["--with-live", "--search", "b04.bin"], ["--with-live", "--search", "b0"]):
        rc, out, err = _run_in_process([img, "deleted"] + extra, patch)
        assert rc == 2, (extra, rc)
        assert "live files' clusters" in out + err, extra
    rc, _o, _e = _run_in_process([img, "deleted"])              # the control: no planted error, exit 0
    assert rc == 0


def test_a_row_an_old_page_lists_is_put_through_the_wholeness_check():
    """F2: only the rows in free space were checked, and every `exact` row said it had passed."""
    F = _tool_module()
    row = bytearray(_name_row("old.txt", 0x400))
    page = bytearray(_page(False, [bytes(row)], []))
    at = 0x78 + struct.unpack_from("<I", page, 0x3f00)[0]             # where the listed row lies
    filler = bytes(range(1, 256)) * 0x40
    page = bytearray(0x4000)
    # the same leaf with its one listed row placed so that it crosses the block start 0x2000
    page[:4] = b"MSB+"
    struct.pack_into("<I", page, 0x50, 0x28)
    thoff, off = 0x78, 0x1f00
    page[off:off + len(row)] = row
    page[off + 0x30:off + len(row)] = filler[:len(row) - 0x30]          # the value: no zero byte
    struct.pack_into("<I", page, thoff + 0x3e00, off - thoff)
    struct.pack_into("<10I", page, thoff, 0x28, 0x100, 0, 0, 0x3e00, 1, 0, 0, 0x3e04, 0)
    got = F._scan_page_slack(bytes(page), 0x55, "slack of an old page", listed=True)
    assert [e["name"] for e in got] == ["old.txt"] and got[0]["listed"] and "not_whole" not in got[0]
    page[0x2000:0x2000 + 80] = b"\x00" * 80                            # 80 zero bytes at the block start, inside it
    got = F._scan_page_slack(bytes(page), 0x55, "slack of an old page", listed=True)
    assert got[0]["listed"] and got[0]["not_whole"][0] == "zeros" and got[0]["not_whole"][2] == 80
    # the same row in free space (the page lists nothing) gets the same answer
    struct.pack_into("<10I", page, thoff, 0x28, 0x100, 0, 0, 0x3e00, 0, 0, 0, 0x3e00, 0)
    got2 = F._scan_page_slack(bytes(page), 0x55, "slack of an old page", listed=True)
    assert not got2[0]["listed"] and got2[0]["not_whole"] == got[0]["not_whole"]


def test_search_does_not_change_what_a_row_says():
    """F3: the earlier-version note was computed after the name filter."""
    img = _img("step8v4/lab64b.raw")
    rc, out, _e = _run(img, "deleted", "--full", "--csv")
    rows = {(r["FileName"], r["Cluster"], r["Offset"]): r for r in csv.DictReader(io.StringIO(out.lstrip("\ufeff"), newline=""))}
    noted = [k for k, r in rows.items() if "an earlier version" in r["ContentReason"]]
    assert rc == 0 and noted
    name = noted[0][0]
    rc2, out2, _e2 = _run(img, "deleted", "--full", "--search", name[:12], "--csv")
    rows2 = list(csv.DictReader(io.StringIO(out2.lstrip("\ufeff"), newline="")))
    assert rc2 == 0 and rows2
    for r in rows2:
        assert r == rows[(r["FileName"], r["Cluster"], r["Offset"])], r["FileName"]


def test_a_gone_directorys_name_is_said_only_where_it_was_looked_for():
    """F4: every row of the orphaned-page name scan said "its name did not survive in slack" without a search."""
    F = _tool_module()
    e = {"owning_table_oid": 0x7ff, "owning_path": "", "parent_deleted": True}
    t = "\n".join(F._found_in_text(e, False))
    assert "a directory no longer on the volume" in t and "did not survive" not in t
    t = "\n".join(F._found_in_text(dict(e, parent_name_candidates=[]), False))
    assert "its name did not survive in slack" in t
    t = "\n".join(F._found_in_text(dict(e, parent_name_candidates=["gone"]), False))
    assert "its name in slack (best-effort): gone" in t


def test_the_shown_rows_directory_is_first_when_it_has_no_path():
    """F5: FoundInPath named another copy's directory while the table, cluster and offset were the shown row's."""
    F = _tool_module()
    long_gone = _remnant("m.txt", T0, 0x7ff, vd=b"\x01" * 0x80, plcn=0x900)          # the longest copy: shown
    short_kept = _remnant("m.txt", T0, 0x710, vd=b"\x01" * 0x60, plcn=0x100)
    ents = F._classify_remnants([long_gone, short_kept], _Live(), {0x710: "kept"}, {0x710: [1]})
    assert len(ents) == 1
    row = F._deleted_entry_row(ents[0])
    assert row["FoundInPath"] == ["", "kept"] and row["FoundInTable"] == "0x7ff" and row["Cluster"] == "0x900"
    # the usual cases are unchanged: one place with a path; one place without
    assert F._deleted_entry_row(F._classify_remnants([short_kept], _Live(), {0x710: "kept"}, {0x710: [1]})[0])["FoundInPath"] == ["kept"]
    assert F._deleted_entry_row(F._classify_remnants([_remnant("g.txt", T0, 0x7ff)], _Live(), {}, {})[0])["FoundInPath"] == []


def test_the_carve_verdict_by_where_the_clusters_are_now():
    """The review's blind spot: `_carve_verdict` choosing `none` when live files hold every cluster."""
    F = _tool_module()
    orig = F._entry_carve_plan
    F._entry_carve_plan = lambda e, cs, tr: {"refuse": None, "source": "inline holder"}
    try:
        chk = {"refuse": None, "clusters": 4, "same": 0, "live_other": 0, "other": 4, "none": 0, "unmapped": 0,
               "holders": [("a/b.bin", 4)], "unread": 0, "undecoded": 0, "unread_pages": 0}
        code, words, _b = F._carve_verdict({"status": "deleted", "_where": chk}, None, None)
        assert code == "extent_in_live" and F._CONTENT_OF[code] == "none" and "(a/b.bin)" in words
        code, words, _b = F._carve_verdict({"status": "deleted", "_where": dict(chk, other=3, none=1)}, None, None)
        assert code == "extent_backed" and "3 are in other live files' extents (a/b.bin)" in words
        code, words, _b = F._carve_verdict({"status": "deleted"}, None, None)
        assert code == "extent_backed" and words.endswith("whether live files' extents hold them now was not checked")
    finally:
        F._entry_carve_plan = orig


def test_a_row_that_is_not_whole_keeps_its_tags():
    """F7: the EFS and implausible-times tags were lost on a row that fails the wholeness check."""
    F = _tool_module()
    orig = F.get_resident_data_content
    F.get_resident_data_content = lambda vd, salvage=False, _place=None: ((_place.append(0x10) if _place is not None else None), b"CIPHER" * 40)[1]
    try:
        e = {"name": "e.bin", "status": "deleted", "vd": b"\x01" * 0x200, "resident": True, "file_attrs": 0x4000,
             "confidence": "partial"}
        code, words, _b = F._deleted_recoverability(e)
        assert code == "recoverable_inline" and "CIPHERTEXT" in words and "corroborate" in words
        code, words, _b = F._deleted_recoverability(dict(e, not_whole=("zeros", 0x20, 80)))
        assert code == "inline_not_whole" and words.startswith("the row holds the bytes, but 80 of them (at offset 0x10)")
        assert "CIPHERTEXT" in words and "corroborate" in words
    finally:
        F.get_resident_data_content = orig


def test_the_export_of_a_row_whose_clusters_live_files_hold_and_what_the_run_left_out(tmp_path):
    """The review's blind spots: no carve written, the manifest's reason and files, the counts of the summary (F6),
    the log's and the manifest's account of the rows not listed (F9, F11)."""
    import json
    img = _img("step8v4/lab64b.raw")
    d = str(tmp_path / "x")
    rc, out, err = _run(img, "export", "deleted", d, "--full")
    assert rc == 0, err[-300:]
    m = json.load(open(os.path.join(d, "recovery_manifest.json"), encoding="utf-8"))
    recs = m["Records"]
    held = [r for r in recs if r["ContentCode"] == "extent_in_live"]
    assert len(held) == 3 and all(r["Content"] == "none" and not r["ContentFile"] for r in held)
    assert all(r["NoCarveReason"].startswith("not carved: the row names the clusters") and r["WhereNow"]["Holders"]
               and r["WhereNow"]["Other"] == r["WhereNow"]["Clusters"] for r in held)
    assert m["WithLive"] is False and m["NotListed"] and all(set(x) == {"Status", "Rows"} for x in m["NotListed"])
    left = sum(x["Rows"] for x in m["NotListed"])
    inline = [r for r in recs if r["ContentCode"] in ("recoverable_inline", "inline_not_whole") and r["ContentFile"]]
    assert "Content recovered: %d inline" % len(inline) in " ".join(out.split())
    log = open(os.path.join(d, "recovery_log.txt"), encoding="utf-8").read()
    assert left > 0 and "Not listed: %d older rows" % left in log
    # the view's "To recover" line counts the rows whose bytes the export writes, the two that are not whole too
    rc2, out2, _e2 = _run(img, "deleted", "--full")
    assert rc2 == 0 and "writes the %d with bytes in the row" % len(inline) in " ".join(out2.split())


# ── no string of the tool keeps a word the break retired (docstrings apart) ─────────────────────────────────────────

_RETIRED_G2 = re.compile(r"RecoverySource|RecoveredFrom|Recoverability|\bReliability\b|DELETED, OR RENAMED"
                         r"|deleted, or renamed|Recoverable:|metadata \+ carve|\$DELETED/DIR_OID|\bNO CONTENT\b")


def _strings_with_a_retired_word(source):
    """(line, word) of every string constant of a source, docstrings apart, that holds a word the break retired."""
    tree = ast.parse(source)
    doc = set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)) and n.body \
                and isinstance(n.body[0], ast.Expr) and isinstance(getattr(n.body[0], "value", None), ast.Constant) \
                and isinstance(n.body[0].value.value, str):
            doc.add(id(n.body[0].value))
    return sorted((n.lineno, m.group(0)) for n in ast.walk(tree)
                  if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in doc
                  for m in _RETIRED_G2.finditer(n.value))


def test_no_string_of_the_tool_keeps_a_word_the_break_retired():
    with open(FOREFST, encoding="utf-8") as fh:
        bad = _strings_with_a_retired_word(fh.read())
    assert not bad, "strings that keep a retired word: %r" % (bad[:20],)


def test_the_retired_word_rule_can_fail_on_planted_strings():
    planted = ('def f(row):\n'
               '    "a docstring may name Recoverability and RecoverySource"\n'
               '    cols = ["FoundIn", "RecoverySource", "Content", "Reliability"]\n'
               '    print("  DELETED, OR RENAMED: 3")\n'
               '    print("      Recoverable: metadata + carve")\n'
               '    good = ["ContentReason", "deleted or renamed", "a recoverable extent map", "reliable"]\n')
    assert [line for line, _ in _strings_with_a_retired_word(planted)] == [3, 3, 4, 5, 5]
