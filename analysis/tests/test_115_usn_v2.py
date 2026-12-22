"""1.15.0: the change journal's parser refuses a V2 / V4 record only when its own layout holds (the labY read-out of
part F, 2026-12-19; analysis/reports/v1.15/usn_v2/PREDICTION_usn_v2.md).

On labU_02_T3 (the change journal created again) and every later labU / labY image, the ring space past the last
record held old bytes whose words read as a record length and a version 2: 27 places, refused as V2 records (a
warning and one unit of work skipped) though no record is there. A version word alone is not a record now; a record
laid out as V2 or V4 is still refused and counted.

The tests of the change fail on the tool before it (4e508f16); the controls pass on both.
FOREFST_UNDER_TEST names another copy of the tool to run (the working copy, before its install)."""
import importlib.util
import os
import struct
import subprocess
import sys

import pytest

from _repo import REPO                                   # layout-independent; see _repo.py
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_image_holes_and_page_refs import _corpus_image  # noqa: E402

FOREFST = os.environ.get("FOREFST_UNDER_TEST") or os.path.join(REPO, "forefst.py")
NONV3_GAP = "whose version is not V3"


def _tool_module():
    spec = importlib.util.spec_from_file_location("forefst_under_test_usn", FOREFST)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _v3(usn, name="a"):
    nm = name.encode("utf-16-le")
    rl = (0x4C + len(nm) + 7) & ~7
    r = bytearray(rl)
    struct.pack_into("<IHH", r, 0, rl, 3, 0)
    struct.pack_into("<Q", r, 0x28, usn)
    struct.pack_into("<HH", r, 0x48, len(nm), 0x4C)
    r[0x4C:0x4C + len(nm)] = nm
    return bytes(r)


def _v2(usn, name="b_ten_char"):
    """A USN_RECORD_V2 as NTFS writes it: 64-bit references, Usn at +0x18, the name at +0x3C (a name of 10
    characters: the parser's shortest record is 0x50 bytes)."""
    nm = name.encode("utf-16-le")
    rl = (0x3C + len(nm) + 7) & ~7
    r = bytearray(rl)
    struct.pack_into("<IHH", r, 0, rl, 2, 0)
    struct.pack_into("<Q", r, 0x18, usn)
    struct.pack_into("<HH", r, 0x38, len(nm), 0x3C)
    r[0x3C:0x3C + len(nm)] = nm
    return bytes(r)


def _v4(usn, extents=1):
    """A USN_RECORD_V4: Usn at +0x28, NumberOfExtents at +0x3C, ExtentSize 16 at +0x3E, the extents from +0x40."""
    rl = 0x40 + 16 * extents
    r = bytearray(rl)
    struct.pack_into("<IHH", r, 0, rl, 4, 0)
    struct.pack_into("<Q", r, 0x28, usn)
    struct.pack_into("<HH", r, 0x3C, extents, 16)
    return bytes(r)


def _stale(rl=0xE010, major=2):
    """Old bytes that read as a length and a version word and as nothing else (labY_05_F's places: a length of
    57,360, version 2, a name offset of 0)."""
    r = bytearray(0x40)
    struct.pack_into("<IHH", r, 0, rl, major, 0)
    struct.pack_into("<Q", r, 0x18, 0x7FE0)
    return bytes(r)


def _ring(alloc, at):
    buf = bytearray(alloc)
    for off, b in at:
        buf[off:off + len(b)] = b
    return bytes(buf)


def _gaps(F, data, alloc):
    return " ".join(F.parse_usn_records(data, alloc=alloc, report=False).span_gaps)


def test_a_version_word_alone_past_the_last_record_is_not_a_record():
    F = _tool_module()
    alloc = 0x40000
    data = _ring(alloc, [(0, _v3(0)), (0x100, _v3(0x100)), (0x20060, _stale())])
    assert NONV3_GAP not in _gaps(F, data, alloc)
    recs = F.parse_usn_records(data, alloc=alloc, report=False)
    assert [r.usn for r in recs] == [0, 0x100]


def test_a_version_4_word_alone_is_not_a_record():
    F = _tool_module()
    alloc = 0x40000
    data = _ring(alloc, [(0, _v3(0)), (0x20060, _stale(rl=0x58, major=4))])
    assert NONV3_GAP not in _gaps(F, data, alloc)


def test_the_layout_check():
    F = _tool_module()
    for b, off, alloc, want in ((_v2(0x200), 0x200, 0x1000, True), (_v4(0x200), 0x200, 0x1000, True),
                                (_v2(0x300), 0x200, 0x1000, False),            # its USN is not its offset
                                (_v2(0x300), 0x200, None, True),               # no size: the USN is not checked
                                (_stale(rl=0x40), 0, None, False), (_stale(rl=0x58, major=4), 0, None, False)):
        buf = bytearray(0x1000)
        buf[off:off + len(b)] = b
        rl = struct.unpack_from("<I", buf, off)[0]
        major = struct.unpack_from("<H", buf, off + 4)[0]
        assert F._usn_nonv3_layout_holds(bytes(buf), off, rl, major, alloc) is want, (b[:8].hex(), off, alloc)


def test_control_a_v2_and_a_v4_record_are_still_refused_and_counted():
    F = _tool_module()
    alloc = 0x10000
    data = _ring(alloc, [(0, _v3(0)), (0x100, _v2(0x100)), (0x200, _v4(0x200)), (0x300, _v3(0x300))])
    assert "2 record(s) whose version is not V3" in _gaps(F, data, alloc)
    assert [r.usn for r in F.parse_usn_records(data, alloc=alloc, report=False)] == [0, 0x300]


def test_image_labY_05_F_refuses_no_record():
    p = _corpus_image("step8v4/labY_05_F.raw")
    if not p or not os.path.exists(p):
        pytest.skip("labY_05_F not in this tree")
    r = subprocess.run([sys.executable, FOREFST, p, "usn", "--csv", os.devnull], capture_output=True, text=True,
                       timeout=1200)
    both = r.stdout + r.stderr
    assert NONV3_GAP not in both and "V2 encountered" not in both and "INCOMPLETE" not in both, both[-1500:]
    # the old bytes are said, as ring space not written: a note, on stdout beside an export to a FILE (the statements
    # rule of 2026-11-12; the export here is os.devnull)
    assert "BEYOND the last record" in r.stdout, (r.stdout[-1500:], r.stderr[-1500:])
