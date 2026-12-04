"""1.14.2 (the auditor's check of 1.14.1, observation in section 4; the maintainer's OK 2026-11-28): `extract` reads a
target that reads as an id -- an OID, or a FileRef HomeOID:FileID -- as the id, the rule `details` follows since 1.14.1.
1.14.1 read `extract 0x819:0xd` as `name:stream` and answered "file '0x819' not found" (exit 1), while `details 0x819:0xd`
worked. A name that reads as an id is still reached as a path, with its leading slash. Volume: the public sample
win11refstestmftecmd (step5), FileRef 0x819:0xd (150,451 bytes)."""
import csv
import io
import os
import subprocess
import sys

import pytest

from _repo import REPO                                   # layout-independent; see _repo.py
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_image_holes_and_page_refs import _corpus_image  # noqa: E402

FOREFST = os.path.join(REPO, "forefst.py")
IMG = "step5/win11refstestmftecmd.raw"
REF = "0x819:0xd"


def _img():
    p = _corpus_image(IMG)
    if p is None:
        pytest.skip("%s not in this tree" % IMG)
    return p


def _run(argv):
    return subprocess.run([sys.executable, "-B", FOREFST] + argv, capture_output=True, timeout=1800)


def _extract(img, tmp_path, name, *target):
    out = tmp_path / name
    r = _run([img, "extract"] + list(target) + ["-o", str(out)])
    return r, (out.read_bytes() if out.exists() else None)


def test_bare_fileref_is_the_id(tmp_path):
    img = _img()
    r_bare, b_bare = _extract(img, tmp_path, "bare", REF)
    r_id, b_id = _extract(img, tmp_path, "id", "--id", REF)
    assert r_id.returncode == 0, r_id.stderr[-400:]
    assert r_bare.returncode == r_id.returncode, r_bare.stderr[-400:]
    assert b_bare is not None and b_bare == b_id and len(b_bare) == 150451


def test_bare_fileref_equals_its_path(tmp_path):
    img = _img()
    r = _run([img, "files", "--csv"])
    assert r.returncode in (0, 2), r.stderr[-400:]
    rows = [row for row in csv.DictReader(io.StringIO(r.stdout.decode("utf-8", "replace"))) if row.get("ObjectRef") == REF]
    assert rows, "ObjectRef %s: no row" % REF          # 5 rows on the sample: one file with five names (hard links)
    path = rows[0]["FullPath"]
    _r1, b_bare = _extract(img, tmp_path, "bare", REF)
    r2, b_path = _extract(img, tmp_path, "path", "/" + path.lstrip("/"))
    assert r2.returncode == 0, r2.stderr[-400:]
    assert b_bare == b_path


def test_bare_oid_is_a_directory_as_with_id(tmp_path):
    img = _img()
    r_bare, _ = _extract(img, tmp_path, "bare", "0x819")
    r_id, _ = _extract(img, tmp_path, "id", "--id", "0x819")
    assert r_bare.returncode == r_id.returncode != 0
    assert b"DIRECTORY" in r_bare.stderr and b"DIRECTORY" in r_id.stderr


def test_leading_slash_keeps_the_path_reading(tmp_path):
    """A name that reads as an id is reached with its leading slash: '/0x819:0xd' is the path /0x819 with the stream
    0xd, not the id; the sample holds no such file, so it is not found."""
    img = _img()
    r, b = _extract(img, tmp_path, "slash", "/" + REF)
    assert r.returncode != 0 and b is None
    assert b"not found" in r.stderr
