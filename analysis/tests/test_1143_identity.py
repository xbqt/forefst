"""1.14.3: the identity audit's fixes (analysis/reports/v1.15/identity_audit/IDENTITY_AUDIT.md, its review
REVIEW_IDENTITY_FIXES.md T01). The maintainer, 2026-12-10: a file is identified by its FileRef (HomeOID:FileID; a
directory's is OID:0x0), never by an OID or a FileID alone, and an OID printed for a container says so.

- W04 / C01: `usn --stats` ranks objects by FileRef, with the names their records carry (no empty name);
- W07 / I02 / W09: `structure parentchild` names every user OID a directory, and an FS Metadata file by its FileRef;
- W09 (JSON): `fastsummary --json` gives each FS Metadata file its FileRef beside its FileID;
- W11 / C02: a backing looked up with `home` must carry that home at key+0x10; without one, the ordinal decides;
- the help texts: no "containing directory" for HomeOID, `export file --id`, the mlog / timeline OID definitions.
Each test fails on the tool before the fixes (analysis/reports/v1.15/identity_audit/forefst.py.before_identity_1143)."""
import json
import os
import re
import struct
import subprocess
import sys

import pytest

from _repo import REPO                                   # layout-independent; see _repo.py
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import forefst as F                                      # noqa: E402
from test_image_holes_and_page_refs import _corpus_image  # noqa: E402

FOREFST = os.path.join(REPO, "forefst.py")
ATTR2 = "step4continuing/win11refs4gattributestest2.raw"   # hard links, moves, a change journal


def _img(rel):
    p = _corpus_image(rel)
    if not p or not os.path.exists(p):
        pytest.skip("%s not in this tree" % rel)
    return p


def _run(*args, timeout=1800):
    r = subprocess.run([sys.executable, FOREFST] + list(args), capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout, r.stderr


def test_usn_stats_ranks_objects_by_fileref():
    """W04: one line per FileRef; a file renamed and hard-linked many times is ONE entry with its names (0x7b2:0x2,
    158 records); the objects are counted; a record without a name adds none (C01)."""
    rc, out, err = _run(_img(ATTR2), "usn", "--stats")
    assert rc in (0, 2), err[-800:]
    assert "Top files by record count" not in out
    head = "  Top objects by record count (FileRef, records, the names its records carry):"
    assert head in out, out[:2000]
    lines = out.split(head, 1)[1].split("\n\n", 1)[0].strip("\n").split("\n")
    # 1.14.3 (after the gate): a row over 110 columns continues under its first name; joined back it is one row
    block = []
    for ln in lines:
        if ln.startswith(" " * 36) and block:
            block[-1] += " " + ln.strip()
        else:
            block.append(ln)
    assert 1 <= len(block) <= 15
    assert all(len(ln) <= 110 for ln in lines), [len(x) for x in lines]
    rows = [re.match(r"^    (0x[0-9a-f]+:0x[0-9a-f]+) +(\d+)  (.*)$", ln) for ln in block]
    assert all(rows), block
    refs = [m.group(1) for m in rows]
    assert len(set(refs)) == len(refs)                                    # one line per object
    top = rows[0]
    assert top.group(1) == "0x7b2:0x2" and int(top.group(2)) == 158, block[0]
    assert " / " in top.group(3) and "(+" in top.group(3)                # its names, not one name
    assert not any(" /  / " in m.group(3) or m.group(3).startswith(" / ") or m.group(3).endswith(" / ")
                   for m in rows), block
    assert re.search(r"(?m)^  Unique objects: +\d+ \(by FileRef\)$", out), out[-1500:]


def test_parentchild_names_user_oids_directories_and_fs_metadata_files_by_fileref():
    """W07 / I02: every OID from 0x700 up in the Parent-Child Table is a directory (a file has no OID); W09: an FS
    Metadata file is given by its FileRef, not its FileID alone as "file id"."""
    img = _img(ATTR2)
    rc, out, err = _run(img, "structure", "parentchild", "-v")
    assert rc in (0, 2), err[-800:]
    assert "Dir/File" not in out
    assert not re.search(r"Object 0x([0-9a-f]+)", out) or all(
        int(h, 16) < 0x700 for h in re.findall(r"Object 0x([0-9a-f]+)", out)), "a user OID labelled Object"
    assert "Directory (0x701)" in out
    assert "(file id " not in out
    assert re.search(r"(?m)^  Change Journal  \(FileRef 0x520:0x501, streams: \d+\)$", out), \
        [ln for ln in out.split("\n") if "Change Journal" in ln]


def test_fastsummary_json_gives_fs_metadata_files_their_fileref():
    """W09 (JSON, parity with the text): FSMetadata.Children[] carries the file's `FileRef` beside its FileID."""
    rc, out, err = _run(_img(ATTR2), "fastsummary", "--json")
    assert rc in (0, 2), err[-800:]
    kids = json.loads(out)["FSMetadata"]["Children"]
    cj = [k for k in kids if k.get("Name") == "Change Journal"]
    assert cj and cj[0]["FileOrdinal"] == "0x501" and cj[0]["FileRef"] == "0x520:0x501", kids
    assert all(k.get("FileRef") for k in kids if k.get("FileOrdinal")), kids
    assert not any("FileID" in k for k in kids), kids                 # 1.15.0: the half is the file ordinal


class _Walk(object):
    """walk_bplus stand-in: the rows of one table, (key, value)."""
    def __init__(self, rows):
        self.rows = rows

    def __call__(self, f, ps, cs, tr, root, oid=None):
        return iter(self.rows)


def _backing_key(ordinal, home):
    return struct.pack("<HHIQQ", 0x40, 0, 0, ordinal, home)


def test_backing_lookup_with_home_matches_the_home_half(monkeypatch):
    """W11: outside the home directory a lookup by ordinal alone could return another file's backing; with `home` the
    key's +0x10 must match, so a wrong home gives none. C02: `home=None` (unknown) keeps the ordinal-only match."""
    rows = [(_backing_key(5, 0x701), b"A" * 0x60), (_backing_key(5, 0x702), b"B" * 0x60)]
    monkeypatch.setattr(F, "walk_bplus", _Walk(rows))
    om = {0x703: object()}
    assert F.fetch_t40_backing(None, 0, 0, None, om, 0x703, 5, home=0x702) == b"B" * 0x60
    assert F.fetch_t40_backing(None, 0, 0, None, om, 0x703, 5, home=0x701) == b"A" * 0x60
    assert F.fetch_t40_backing(None, 0, 0, None, om, 0x703, 5, home=0x7ff) is None
    assert F.fetch_t40_backing(None, 0, 0, None, om, 0x703, 5) == b"A" * 0x60            # no home: as before
    assert F.fetch_t40_backing(None, 0, 0, None, om, 0x703, 6, home=0x701) is None


def test_ea_record_passes_the_home_to_the_parent_fallback(monkeypatch):
    """W11 / C02 at the caller: the fallback in the parent's table carries the file's home, or None when unknown."""
    calls = []
    monkeypatch.setattr(F, "fetch_t40_backing",
                        lambda f, ps, cs, tr, om, d, fid, fsz=None, status=None, home=None: calls.append((d, fid, home)))
    F.ea_record(None, 0, 0, None, {}, {"home_oid": 0x701, "parent_oid": 0x705, "file_id": 3, "file_size": 1})
    assert calls == [(0x701, 3, None), (0x705, 3, 0x701)], calls
    calls.clear()
    F.ea_record(None, 0, 0, None, {}, {"home_oid": 0, "parent_oid": 0x705, "file_id": 3, "file_size": 1})
    assert calls[-1] == (0x705, 3, None), calls


def _help(cmd):
    r = subprocess.run([sys.executable, FOREFST, "IMG", cmd, "--help"], capture_output=True, text=True, timeout=120)
    return r.stdout + r.stderr


@pytest.mark.parametrize("cmd", sorted(F.CMD_HELP))
def test_no_help_text_uses_a_name_the_rename_retired(cmd):
    """1.15.0 (the rename): `ObjectRef` is `FileRef`, mlog's `TargetOID` / `target_oid` is `TableOID` / `table_oid`.
    After the first gate that followed the rename, `target_oid` was found still in mlog's `-v` help line (the
    inventory had searched `target_oid=`), and the review of that fix found `target OID` one line further. Closure,
    not recognition: every command's help, read whole, holds none of the old names, in any spelling."""
    r = subprocess.run([sys.executable, FOREFST, "IMG", cmd, "--help"], capture_output=True, text=True, timeout=120)
    out = r.stdout + r.stderr
    # a help text did come back: a crash prints no old name either
    assert r.returncode == 0 and (" %s " % cmd) in out.splitlines()[0] and "Traceback" not in out, out[-600:]
    old = sorted(set(m.group(0) for m in re.finditer(r"(?i)object[ _]?ref|target[ _]?oid", out)))
    assert not old, "%s --help still says %s" % (cmd, old)


def test_help_names_what_each_oid_is():
    """W03 / W05 / W02a / W01a / U01-U02 (and the review's R04): HomeOID is where a file was created, export file takes
    a FileRef, and every OID the mlog / timeline outputs print is defined as the container it is, never the file."""
    usn = re.sub(r"\s+", " ", _help("usn"))
    assert "containing directory for a file" not in usn
    assert "is the directory a file was created in, unchanged by a move or a hard link" in usn
    exp = re.sub(r"\s+", " ", _help("export"))
    assert "file <path> | --id HomeOID:FileOrdinal" in exp and "| --oid O" not in exp
    mlog = re.sub(r"\s+", " ", _help("mlog"))
    assert "TableOID = the first user table the row's records change" in mlog and "never the file" in mlog
    assert "TableOID is the table its key path names" in mlog
    tl = re.sub(r"\s+", " ", _help("timeline"))
    # 1.15.0 (the log rows): the timeline's OID column is FileRef (the file's own reference) and TableOID (a table)
    assert "FileRef = the file's reference on a $SI or USN row (a directory: its OID and 0)" in tl
    assert "TableOID = on an MLog row, the first user table its records change" in tl
    # 1.15.0 (the maintainer's decision): the name and its directory, never a joined path
    assert "FileName = the name the source carries" in tl
    assert ("ParentPathToday = that directory's path today (never joined to the name: the path at the event is not "
            "read)") in tl
