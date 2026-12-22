"""1.14.3: refsanalysis 1.14.0's table views, ported into `structure` -- `objects`, `schema`, `parentchild`, `allocators`,
`upcase`, and `oid30` as `heat` -- and `structure all`. On the four public samples, each view at its default and its
fullest verbosity, the stdout of the archived refsanalysis 1.14.0 (`archive/refsanalysis-1.14.0/`, run with the forefst
1.14.0 beside it) must equal the stdout of `forefst <image> structure <the same command>`, after the accounted relabels:
S2 of the tables byte audit (`ACCOUNTED`, the Schema Table definition's head) and refsanalysis 1.14.0's known issue
fixed (`objects`: an entry from 0x701 up is a directory, not "Directory/File"). Both tools run here (1.14.3: the samples
no longer hold refsanalysis's outputs of these views, which are forefst's `structure.<view>` samples now).
The corpus comparison (129 images, the stdout, stderr and exit code of 2,193 pairs, `analysis/reports/v1.14.3/port/`)
is the release's proof; this test keeps it on the samples.
`structure all` runs every view, each section what the view prints run alone; the four messages that named a
refsanalysis command (which refuses to run with this forefst) name the view that reads in their case, tried on planted
sparse copies of a small corpus image."""
import os
import re
import shutil
import struct
import subprocess
import sys

import pytest

from _repo import REPO                                   # layout-independent; see _repo.py
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_image_holes_and_page_refs import _corpus_image  # noqa: E402

FOREFST = os.path.join(REPO, "forefst.py")
IMAGES = {"win11refstestmftecmd": "step5/win11refstestmftecmd.raw", "win11refs2tspecials": "step3/win11refs2tspecials.raw",
          "win11refs2tsnapshots": "step3/win11refs2tsnapshots.raw",
          "wininsiderrefs8gtest2": "step4/wininsiderrefs8gtest2.raw"}
RA = os.path.join(REPO, "archive", "refsanalysis-1.14.0", "refsanalysis.py")
VIEW_OPTS = [("objects", []), ("objects", ["-vv"]), ("schema", []), ("schema", ["-vv"]), ("parentchild", []),
             ("parentchild", ["-vv"]), ("upcase", []), ("upcase", ["-vv"]), ("oid30", []), ("oid30", ["-v"]),
             ("allocators", []), ("allocators", ["-v"])]
VIEW_NAME = {"oid30": "heat"}
ALL_VIEWS = ["boot", "supb", "chkp", "containers", "objects", "schema", "parentchild", "allocators", "upcase", "heat"]

# S2 (the tables byte audit): u32[0] is the definition's size, u32[1] the descriptor's offset (`schema -vv`)
ACCOUNTED = [("    descriptor_size:     ", "    definition_size:     "),
             ("    key_desc_size:       ", "    descriptor_offset:   ")]
# 1.15.0 (the vocabulary: `Id` is a word): the two labels of the `schema` table's header line, and nothing else
_SCHEMA_HEADER = re.compile(r"^(  Type)ID(   Name +u32\[8\]   Self)ID$")
# refsanalysis 1.14.0's known issue, fixed: an Object Table entry from 0x701 up is a directory (`objects`); in the table
# the name column keeps its width, in the -vv headings the name ends the line
_DIR_IN_TABLE = re.compile(r"Directory/File (\(0x[0-9a-f]+\))(  +)")
_DIR_AT_END = re.compile(r"Directory/File (\(0x[0-9a-f]+\))$")
# identity audit (1.14.3), `parentchild` only: an entry from 0x700 up is a directory (refsanalysis: "Dir/File (0x…)" up to
# 0x7FF, "Object 0x…" above; W07 and the review's I02; in the table and the per-parent summary the name column keeps its
# width), and an FS Metadata file is given its FileRef where refsanalysis gave its FileID alone as "file id" (W09; the
# three files sit in the FS Metadata directory 0x520)
_PC_DIR_PADDED = re.compile(r"Dir/File (\(0x[0-9a-f]+\))(  +)")
_PC_DIR = re.compile(r"Dir/File (\(0x[0-9a-f]+\))")
_PC_OBJ_PADDED = re.compile(r"Object (0x[0-9a-f]+)( +)")
_PC_OBJ = re.compile(r"Object (0x[0-9a-f]+)")
_PC_FILE_ID = re.compile(r"\(file id (0x[0-9a-f]+)")


def _pc_obj(m, padded):
    if int(m.group(1), 16) < 0x700:
        return m.group(0)
    sp = m.group(2) if padded else ""
    return "Directory (%s)%s" % (m.group(1), sp[5:] if len(sp) > 5 else sp)


def _cases():
    return [(name, v, opts) for name in sorted(IMAGES) for v, opts in VIEW_OPTS]


CASES = _cases()


def _expected(text, view=None):
    out = []
    for line in text.split("\n"):
        for old, new in ACCOUNTED:
            if line.startswith(old):
                line = new + line[len(old):]
                break
        line = _SCHEMA_HEADER.sub(r"\1Id\2Id", line)
        line = _DIR_IN_TABLE.sub(lambda m: "Directory %s%s" % (m.group(1), m.group(2) + " " * 5), line)
        line = _DIR_AT_END.sub(r"Directory \1", line)
        if view == "parentchild":
            line = _PC_DIR_PADDED.sub(lambda m: "Directory %s%s" % (m.group(1), m.group(2)[1:]), line)
            line = _PC_DIR.sub(r"Directory \1", line)
            line = _PC_OBJ_PADDED.sub(lambda m: _pc_obj(m, True), line)
            line = _PC_OBJ.sub(lambda m: _pc_obj(m, False), line)
            line = _PC_FILE_ID.sub(r"(FileRef 0x520:\1", line)
        out.append(line)
    return "\n".join(out)


def _run(args, timeout=900):
    return subprocess.run([sys.executable, "-B", FOREFST] + args, capture_output=True, timeout=timeout)


def test_the_cases_cover_the_six_views():
    """Every ported view, at its default and its fullest verbosity, on every sample; the archived tool is in the tree."""
    assert {(n, v) for n, v, _o in CASES} == {(n, v) for n in IMAGES for v, _o in VIEW_OPTS}
    assert len(CASES) == 4 * 12
    assert os.path.exists(RA), RA


def test_the_relabels_are_exact():
    """The accounted relabels touch their labels only, and keep the columns."""
    assert _expected("    descriptor_size:     0x50 (80)") == "    definition_size:     0x50 (80)"
    assert _expected("    key_desc_size:       0x18 (24)") == "    descriptor_offset:   0x18 (24)"
    assert _expected("  descriptor_size:     0x50") == "  descriptor_size:     0x50"          # another indent: kept
    hdr = "  TypeID   Name                                           u32[8]   SelfID"
    assert _expected(hdr) == "  TypeId   Name                                           u32[8]   SelfId"
    assert _expected("    TypeID: 0x10") == "    TypeID: 0x10"                               # not the header: kept
    row = "  0x701    Directory/File (0x701)            0x1003c         0x3c   MSB+  +168"
    assert _expected(row) == "  0x701    Directory (0x701)                 0x1003c         0x3c   MSB+  +168"
    assert _expected("  OID 0x705 — Directory/File (0x705)") == "  OID 0x705 — Directory (0x705)"
    pc = "  0x600          → 0x8a2            Root Directory            → Object 0x8a2"
    assert _expected(pc, "parentchild") == "  0x600          → 0x8a2            Root Directory            → Directory (0x8a2)"
    assert _expected("  0x8a2 Object 0x8a2             → 2 children", "parentchild") == \
        "  0x8a2 Directory (0x8a2)        → 2 children"
    assert _expected("  0x8a2 Object 0x8a2             → 2 children") == "  0x8a2 Object 0x8a2             → 2 children"


@pytest.mark.parametrize("name,view,opts", CASES, ids=["%s:%s%s" % (c[0], c[1], "".join(c[2])) for c in CASES])
def test_structure_view_equals_refsanalysis_1140(name, view, opts):
    img = _corpus_image(IMAGES[name])
    if img is None:
        pytest.skip("%s not in this tree" % IMAGES[name])
    ra = subprocess.run([sys.executable, "-B", RA, img, view] + opts, capture_output=True, timeout=600)
    assert ra.returncode in (0, 2), ra.stderr.decode("utf-8", "replace")[-400:]
    want = _expected(ra.stdout.decode("utf-8", "replace"), view)
    r = _run([img, "structure", VIEW_NAME.get(view, view)] + opts, timeout=600)
    got = r.stdout.decode("utf-8", "replace")
    assert r.returncode == ra.returncode, (r.returncode, ra.returncode)
    assert got == want, "%s structure %s differs from refsanalysis 1.14.0's" % (name, " ".join([view] + opts))


def test_the_view_table():
    """Ten views and `all`, in this order; `oid30` is not a view name (it is `heat`)."""
    sys.path.insert(0, REPO)
    import importlib.util
    spec = importlib.util.spec_from_file_location("forefst_1143_views", FOREFST)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    assert list(m.STRUCTURE_VIEWS) == ALL_VIEWS + ["all"]
    for key in ("upcase", "schema", "parent_child"):
        assert all(c.startswith("structure ") for c in m.REQUIRED_STRUCTURES[key][2]), m.REQUIRED_STRUCTURES[key]
    assert not any("refsanalysis" in c for v in m.REQUIRED_STRUCTURES.values() for c in v[2])


def test_structure_all_is_each_view_alone():
    """`structure all`: the ten views in order, each section the view's own stdout, one opening line on stderr, and the
    exit the most serious section's (1 when every view exits 1, 2 when any exits non-zero, else 0)."""
    img = _corpus_image(IMAGES["win11refstestmftecmd"])
    if img is None:
        pytest.skip("win11refstestmftecmd not in this tree")
    r = _run([img, "structure", "all"])
    out, err = r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
    parts = re.split(r"\n?={78}\n  structure (\S+)\n={78}\n\n", out)
    names, bodies = parts[1::2], parts[2::2]
    assert names == ALL_VIEWS
    rcs = []
    for n, body in zip(names, bodies):
        q = _run([img, "structure", n])
        rcs.append(q.returncode)
        assert body == q.stdout.decode("utf-8", "replace"), "structure all's %s section differs from the view alone" % n
    assert err.count("] Opening ") == 1
    want = 1 if all(c == 1 for c in rcs) else (2 if any(rcs) else 0)
    assert r.returncode == want


def test_structure_all_takes_no_option():
    img = _corpus_image(IMAGES["win11refstestmftecmd"])
    if img is None:
        pytest.skip("win11refstestmftecmd not in this tree")
    r = _run([img, "structure", "all", "-v"])
    assert r.returncode == 1 and b"structure all: takes no option" in r.stderr


# ── the four messages, on planted sparse copies of win10refsmini (3.4, 4 KiB clusters, partition at 0x1000000) ─────────
_PS = 0x1000000


def _planted(tmp_path, name, plant):
    src = _corpus_image("step1/win10refsmini.raw")
    if src is None:
        pytest.skip("step1/win10refsmini.raw not in this tree")
    if not shutil.which("cp"):
        pytest.skip("no `cp --sparse=always` here (a plain copy writes the image's 2 GiB)")
    dst = str(tmp_path / (name + ".raw"))
    subprocess.run(["cp", "--sparse=always", os.path.realpath(src), dst], check=True)     # about 2 MiB on disk
    with open(dst, "r+b") as f:
        f.seek(_PS)
        vbr = f.read(512)
        tot, bps, spc = struct.unpack_from("<Q", vbr, 0x18)[0], *struct.unpack_from("<II", vbr, 0x20)
        plant(f, tot, bps, bps * spc)
    return dst


def test_implausible_cluster_size_names_structure_boot(tmp_path):
    """Both boot sector copies with 3 sectors per cluster: the message names `structure boot --verify`, which reads the
    copy (exit 2, the checksum FAIL) instead of refusing."""
    def plant(f, tot, bps, cs):
        for off in (_PS, _PS + (tot - 1) * bps):
            f.seek(off + 0x24)
            f.write(struct.pack("<I", 3))
    img = _planted(tmp_path, "vbr_spc", plant)
    r = _run([img, "fastsummary"])
    err = r.stderr.decode("utf-8", "replace")
    assert r.returncode == 1 and "implausible ReFS cluster size" in err and "`structure boot --verify`" in err
    assert "refsanalysis" not in err
    assert _run([img, "structure", "boot", "--verify"]).returncode == 2


def test_no_superblock_names_structure_boot(tmp_path):
    """No superblock copy carries its signature: the message names `structure boot -v` (the boot sector the locations
    come from), which reads; `structure supb -v` cannot (it stops with the same error)."""
    def plant(f, tot, bps, cs):
        n = tot * bps // cs
        for lcn in (0x1e, n - 2, n - 3):
            f.seek(_PS + lcn * cs)
            f.write(b"XXXX")
    img = _planted(tmp_path, "supb_all", plant)
    r = _run([img, "fastsummary"])
    err = r.stderr.decode("utf-8", "replace")
    assert r.returncode == 1 and "superblock (SUPB) not found" in err and "`structure boot -v`" in err
    assert "refsanalysis" not in err
    assert _run([img, "structure", "boot", "-v"]).returncode == 0


def test_no_checkpoint_names_structure_supb(tmp_path):
    """Neither checkpoint copy carries its signature: the message names `structure supb -v`, which shows both copies
    unreadable (exit 2; refsanalysis 1.14.0's `supb` printed these warnings on stdout, as the view does)."""
    def plant(f, tot, bps, cs):
        f.seek(_PS + 0x1e * cs)
        supb = f.read(cs)
        off, cnt = struct.unpack_from("<II", supb, 0x70)
        for i in range(cnt):
            lcn = struct.unpack_from("<Q", supb, off + 8 * i)[0]
            f.seek(_PS + lcn * cs)
            f.write(b"XXXX")
    img = _planted(tmp_path, "chkp_both", plant)
    r = _run([img, "fastsummary"])
    err = r.stderr.decode("utf-8", "replace")
    assert r.returncode == 1 and "no valid checkpoint could be parsed" in err and "`structure supb -v`" in err
    assert "refsanalysis" not in err
    q = _run([img, "structure", "supb", "-v"])
    both = (q.stdout + q.stderr).decode("utf-8", "replace")             # the view prints its warnings on stdout
    assert q.returncode == 2 and both.count("is unreadable: it carries no CHKP signature") == 2


def test_no_message_names_a_refsanalysis_command():
    """No text forefst can print sends the user to refsanalysis (it refuses to run with this forefst): no
    `refsanalysis.py <image> ...` instruction is left in the tool."""
    src = open(FOREFST, encoding="utf-8").read()
    assert "refsanalysis.py <image>" not in src
