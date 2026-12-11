"""1.14.2 (P1, P2; the maintainer's decision of 2026-11-28): the golden's new rows, measured with the fake tool of
test_1132_red_waveb_harness.py, which writes "<OUT> <args>" to stdout and then "<ERR> <args>" to stderr, so the hash of
each row is known:
- the five id rows ride id_targets.tsv, and each hashes its command with the committed id (the label names the object);
- `export recyclebin` folds its normalised output with the manifest of what it wrote, as `export resident-all` does;
- the seven `structure` forms are forefst rows, and the seven refsanalysis rows they replace are gone;
- golden_gen.sh refuses to run without id_targets.tsv, or with a line that is not one image, one path, one id."""
import hashlib
import os
import re
import shutil
import subprocess
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_1132_red_waveb_harness as WB                 # noqa: E402  (the fake tool and the golden runner)

IMG = WB._ALL_EMITTERS_IMG
STRUCTURE = ("boot -vv", "supb -vv", "chkp -vv", "containers", "boot --verify", "supb --verify", "chkp --verify",
             # 1.14.3: the six table views, ported (refsanalysis's `oid30` is `heat`); their refsanalysis rows are gone
             "objects", "schema", "parentchild", "allocators", "upcase", "heat")
RA_KEPT = ("summary --json", "files", "attributes", "bootedit repair --dry-run")
ID_FORMS = ("usn --id", "mlog --parse --id", "timeline --id", "details", "extract")   # the label's command; the id follows


def _sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def _generic_hash(args, out="X", err="E1"):
    return _sha(WB._merged(out, err, "forefst.py " + args))


def _committed_id(img):
    with open(WB._harness_file("golden_gen.sh"), encoding="utf-8") as fh:
        root = re.search(r"^ROOT=(\S+)$", fh.read(), re.M).group(1)
    with open(os.path.join(root, "analysis/verification/id_targets.tsv"), encoding="utf-8") as fh:
        for line in fh:
            p = line.rstrip("\n").split("\t")
            if p[0] == img:
                return p[1], p[2]
    pytest.fail("id_targets.tsv has no row for %s" % img)


def test_id_rows_hash_the_command_with_the_committed_id(tmp_path_factory):
    path, ref = _committed_id(IMG)
    rows = WB._golden_one(tmp_path_factory, "X", "E1", IMG)
    name = "<id:%s>" % os.path.basename(path)
    assert {c for c in rows if " <id:" in c} == {"forefst.py %s %s" % (f, name) for f in ID_FORMS}
    for f in ID_FORMS:
        h = rows["forefst.py %s %s" % (f, name)][3]
        if f == "extract":                    # stdout alone, hashed from the file it was written to (emit_extract's form)
            assert h == _sha("X extract %s\n" % ref), f
        else:
            assert h == _generic_hash("%s %s" % (f, ref)), f


def test_export_recyclebin_folds_its_output_with_the_manifest(tmp_path_factory):
    rows = WB._golden_one(tmp_path_factory, "X", "E1", IMG)
    empty_manifest = _sha("")                 # the fake writes nothing: the sorted listing of an empty directory
    for cmd in ("export resident-all", "export recyclebin"):    # resident-all: the control (the same fold)
        out = "X %s <outdir>\nE1 %s <outdir>" % (cmd, cmd)
        assert rows["forefst.py " + cmd][3] == _sha("%s\n%s" % (out, empty_manifest)), cmd


def test_structure_forms_replace_the_refsanalysis_rows(tmp_path_factory):
    rows = WB._golden_one(tmp_path_factory, "X", "E1")
    for f in STRUCTURE:
        assert rows.get("forefst.py structure " + f, [None] * 4)[3] == _generic_hash("structure " + f), f
    assert sorted(c[len("refsanalysis.py "):] for c in rows if c.startswith("refsanalysis.py ")) == sorted(RA_KEPT)


def _planted_root(tmp_path, table):
    """A tree with golden_gen.sh's three committed lists (the id table as given; None: absent) and a copy of the
    generator whose ROOT is that tree; returns (generator, fake tool directory)."""
    root = tmp_path / "root"
    v = root / "analysis" / "verification"
    v.mkdir(parents=True)
    (v / "e4_carve_images.txt").write_text("")
    (v / "extract_targets.tsv").write_text("")
    if table is not None:
        (v / "id_targets.tsv").write_text(table)
    g = tmp_path / "gen"
    g.mkdir()
    with open(WB._harness_file("golden_gen.sh"), encoding="utf-8") as fh:
        text = re.sub(r"^ROOT=\S+$", "ROOT=%s" % root, fh.read(), count=1, flags=re.M)
    (g / "golden_gen.sh").write_text(text)
    shutil.copy(WB._harness_file("golden_run_hash.py"), str(g))
    tools = tmp_path / "tools"
    tools.mkdir()
    for n in ("forefst.py", "refsanalysis.py"):
        (tools / n).write_text(WB._FAKE)
    return str(g / "golden_gen.sh"), str(tools)


def _run(gen, tools):
    return subprocess.run(["bash", gen, os.devnull, tools, "--one", WB._FAKE_IMG], capture_output=True, text=True,
                          timeout=300, env=dict(os.environ, FAKE_OUT="X", FAKE_ERR="E1"))


@pytest.mark.parametrize("table", [None, "%s\tdir/a.txt\n", "%s\tdir/a.txt\t0x701:0x9\textra\n",
                                   "%s\tdir/a.txt\t0x701:0x9\n%s\tdir/b.txt\t0x701:0xa\n"],
                         ids=["missing", "two-fields", "four-fields", "image-twice"])
def test_golden_gen_refuses_a_missing_or_malformed_id_table(tmp_path, table):
    gen, tools = _planted_root(tmp_path, None if table is None else table.replace("%s", WB._FAKE_IMG))
    r = _run(gen, tools)
    assert r.returncode == 5 and "id_targets.tsv" in r.stderr, (r.returncode, r.stderr[-500:])
    assert not r.stdout.strip()


def test_control_a_well_formed_id_table_gives_the_id_rows(tmp_path):
    gen, tools = _planted_root(tmp_path, "# a comment\n%s\tdir/a.txt\t0x701:0x9\n" % WB._FAKE_IMG)
    r = _run(gen, tools)
    assert r.returncode == 0, r.stderr[-500:]
    rows = {p[1]: p for p in (ln.split("|") for ln in r.stdout.splitlines())}
    assert rows["forefst.py usn --id <id:a.txt>"][3] == _generic_hash("usn --id 0x701:0x9")
    assert rows["forefst.py extract <id:a.txt>"][3] == _sha("X extract 0x701:0x9\n")
