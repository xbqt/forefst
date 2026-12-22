"""1.15.0, the release gate's fixes (2026-12-20).

T1: on a volume of 64 KiB clusters an integrity stream's extent rows carry four checksums per cluster, one per 16 KiB:
24 + 32 x run bytes on a CRC64 volume (lab64a), 24 + 128 x run on a SHA-256 volume (lab64b), with flags 0x80. Such a row
is stepped over by its own declared size, and its clusters are counted as not verified (this tool verifies CRC-32C
only); the statements say why. Until 1.15.0 the nested-node reader refused these rows, so `dataruns` decoded no map for
the file and said nothing, while `extract` gave the right bytes through another reader.
T3: a read error in the check that says a volume was not dismounted is said (a WARNING, the work counted as not done);
it was dropped, which read as "the volume was dismounted".

The tests of a change fail on the tool before it (0413ec71); the controls pass on both.
FOREFST_UNDER_TEST names another copy of the tool to run."""
import hashlib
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
# the lab's truth table (Windows' SHA-256 of the file, the same on both volumes)
INTEGRITY_ON_SHA256 = "88f15e636652eb5cde6ba46593f5fbdbf1d16cfb83bf806bc37da1c84c29a32c"
LAB64 = {"lab64a": ("step8v4/lab64a.raw", 32), "lab64b": ("step8v4/lab64b.raw", 128)}


def _tool_module():
    spec = importlib.util.spec_from_file_location("forefst_under_test_gate_fixes", FOREFST)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


F = _tool_module()


def _row(flags, run, size):
    return struct.pack("<QHHQI", 0x1234, flags, size, 0, run) + b"\0" * max(0, size - 24)


# ═══ T1: the size rule, on rows built here ══════════════════════════════════════════════════════════════════════════

@pytest.mark.parametrize("flags,run,size,want", [
    (0x0080, 1, 24 + 32 * 1, 56),         # a CRC64 volume of 64 KiB clusters: four CRC64 values per cluster
    (0x0080, 4, 24 + 32 * 4, 152),
    (0x0080, 1, 24 + 128 * 1, 152),       # a SHA-256 volume of 64 KiB clusters: four SHA-256 digests per cluster
    (0x0080, 4, 24 + 128 * 4, 536),
    (0x0100, 1, 24 + 32 * 1, 56),         # the same sizes with the other bit (the driver's 26100.9444 reading)
    (0x0180, 1, 24 + 32 * 1, 0),          # both bits: no form
    (0x0000, 1, 24 + 32 * 1, 0),          # no checksum bit: the size is not declared by the flags
    (0x0080, 1, 24 + 16 * 1, 0),          # 16 bytes per cluster: no known checksum size
    (0x0080, 3, 24 + 8 * 3, 0),           # 8 bytes per cluster with 0x80: still refused (S10: 0x100 alone)
    (0x0080, 3, 24 + 4 * 3, 36),          # control: one CRC-32C per cluster
    (0x0000, 3, 24, 24),                  # control: a plain run
])
def test_t1_an_extent_rows_size_is_24_plus_run_times_its_checksum_bytes(flags, run, size, want):
    v = _row(flags, run, size)
    assert F._extent_row_size(v, 0, run) == want
    assert F._extent_row_step(v, 0, run) == ((want + 7) & ~7 if want else 0)


@pytest.mark.parametrize("size_per_cluster", [32, 128])
def test_t1_a_64k_integrity_row_is_a_known_form_with_no_crc32c(size_per_cluster):
    """No CRC-32C to verify, and no "disagreement" between its flag and its size."""
    v = _row(0x00D0, 2, 24 + size_per_cluster * 2)
    assert F._extent_row_crcs(v, 0, 2) == ([], None)


# ═══ T1: the two 64 KiB lab volumes ═════════════════════════════════════════════════════════════════════════════════

def _lab(name):
    p = _corpus_image(LAB64[name][0])
    if not p or not os.path.exists(p):
        pytest.skip("%s not in this tree" % name)
    return p


def _run(*args):
    return subprocess.run([sys.executable, "-B", FOREFST] + list(args), capture_output=True, text=True, timeout=1800)


@pytest.mark.parametrize("name", sorted(LAB64))
def test_t1_image_dataruns_lists_the_integrity_files_five_clusters(name):
    r = _run(_lab(name), "dataruns", "--oid", "0x705")
    assert r.returncode == 0, r.stderr[-1500:]
    assert "With decoded extents:   5" in r.stdout, r.stdout[:1500]
    blk = r.stdout.split("integrity_on.bin", 1)
    assert len(blk) == 2 and "extents=2, clusters=5" in blk[1].split("\n", 2)[1], r.stdout[-2500:]


@pytest.mark.parametrize("name", sorted(LAB64))
def test_t1_image_extract_gives_the_files_bytes_and_says_they_are_not_verified(name, tmp_path):
    out = tmp_path / "integrity_on.bin"
    r = _run(_lab(name), "extract", "fix/special/integrity_on.bin", "-o", str(out))
    with open(out, "rb") as fh:
        assert hashlib.sha256(fh.read()).hexdigest() == INTEGRITY_ON_SHA256
    k = LAB64[name][1]
    assert r.returncode == 2 and ("another checksum than one CRC-32C per cluster (%d bytes per cluster, 5 clusters)" % k
                                  in r.stderr), (r.returncode, r.stderr[-1500:])


@pytest.mark.parametrize("name", sorted(LAB64))
def test_t1_image_integrity_counts_the_clusters_it_does_not_verify(name):
    r = _run(_lab(name), "integrity", "--checksums")
    assert "Other checksums:         5 (" in r.stdout and "%d bytes per cluster" % LAB64[name][1] in r.stdout, \
        r.stdout[-2500:]


# ═══ T3: a read error in the not-dismounted check ═══════════════════════════════════════════════════════════════════

def test_t3_a_read_error_in_the_not_dismounted_check_is_said():
    code = ("import importlib.util, sys\n"
            "s = importlib.util.spec_from_file_location('f', %r); F = importlib.util.module_from_spec(s); "
            "s.loader.exec_module(F)\n"
            "def boom(*a, **k): raise OSError('planted')\n"
            "F.get_mlog_info = boom\n"
            "print('RESULT', F.mlog_after_checkpoint(None, 0, 4096, None, {}, []))\n" % FOREFST)
    r = subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True, timeout=300)
    assert "RESULT None" in r.stdout, (r.stdout[-500:], r.stderr[-1500:])
    assert "WARNING: not-dismounted check skipped the log after the checkpoint: OSError: planted" in r.stderr, \
        r.stderr[-1500:]
