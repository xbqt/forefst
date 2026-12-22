"""1.15.0: the shared-clusters rule of `deleted` and Q1 (the maintainer, 2026-12-18 and 2026-12-19; the design:
analysis/reports/v1.15/readout_labY/FABLE_BRIEF_SHARED_CLUSTERS.md section 7; the decisions:
readout_labY/DECISIONS_SHARED_CLUSTERS.md; the ground truth: readout_labY/READOUT_LABY_CD.md).

Per cluster of a deleted row's map, in this order: N (every live holder marks it never written), S (a live file holds
it at the same file offset, has written it, and its stream has the row's size), F (no live file), O (everything
else). One cluster N, S or F: `best-effort`; all O: `none`. Option B (the maintainer 2026-12-19,
shared_rule/DECISION_S_OTHER_TIME.md): S with a holder of another modification time does not make a row `best-effort`
by itself (its clusters count as O; the clause stays). Where every cluster is in live files' extents and the row
stores a checksum for each, the checksums decide (the view up to 64 MiB).

Each test of a change fails on the tool before it (d9ccf846); the controls pass on both.
FOREFST_UNDER_TEST names another copy of the tool to run (the working copy, before its install)."""
import collections
import csv
import importlib.util
import io
import json
import os
import subprocess
import sys

import pytest

from _repo import REPO                                   # layout-independent; see _repo.py
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_image_holes_and_page_refs import _corpus_image  # noqa: E402

FOREFST = os.environ.get("FOREFST_UNDER_TEST") or os.path.join(REPO, "forefst.py")

S_SAME = ("with this file's size and modification time: a copy that shares them, or this file under another name "
          "or with other times")
S_OTHER = ("with this file's size and another modification time: a clone or a copy that shares them, or this file "
           "under another name; they are not this file's bytes if that file wrote them in place since, or if it is a "
           "later file of the same size")
N_WORDS = ("but never written by them: Windows reads zeros there, and the image holds what was there before (this "
           "file's bytes if nothing else wrote there in between)")
O_WORDS = ("at another offset or in a file of another size: the bytes there are those files'; they are this file's too "
           "only if the range was cloned from it (the maps do not tell)")
ALL_O = ("all of them are in other live files' extents now (%s), at another offset or in a file of another size: the "
         "bytes there are those files'; they are this file's too only if a range was cloned from it (the maps do not "
         "tell)")


def _img(rel):
    p = _corpus_image(rel)
    if not p or not os.path.exists(p):
        pytest.skip("%s not in this tree" % rel)
    return p


def _run(*args, timeout=1800):
    r = subprocess.run([sys.executable, FOREFST] + list(args), capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout, r.stderr


def _tool_module():
    spec = importlib.util.spec_from_file_location("forefst_under_test_sr", FOREFST)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _acc():
    C = collections.Counter
    return {"same": 0, "live_other": 0, "other": 0, "none": 0, "holders": C(), "nw": 0, "nw_holders": C(),
            "shared": 0, "shared_holders": C(), "shared_other_time": 0}


def _chk(**kw):
    d = {"refuse": None, "clusters": 0, "same": 0, "live_other": 0, "other": 0, "none": 0, "unmapped": 0,
         "holders": [], "unread": 0, "undecoded": 0, "unread_pages": 0, "nw": 0, "nw_holders": [], "shared": 0,
         "shared_holders": [], "shared_other_time": 0}
    d.update(kw)
    return d


# ── the classes, cluster by cluster (`_LiveClusterIndex.place`) ─────────────────────────────────────────────────────

def test_the_four_classes_in_their_order():
    F = _tool_module()
    ix = F._LiveClusterIndex()
    ix.add(100, 2, "0x800:0x1", "a/copy.bin", 0, size=8192, mtime=5)                     # same offsets, written
    ix.add(200, 2, "0x800:0x2", "a/alloc.bin", 7, never_written=True, size=1 << 20, mtime=9)
    ix.add(300, 1, "0x800:0x3", "a/other.bin", 0, size=8192, mtime=5)                    # row offset 5, holder 0
    acc = _acc()
    ix.place(100, 2, 0, set(), acc, 8192, 5)
    ix.place(200, 2, 2, set(), acc, 8192, 5)
    ix.place(300, 1, 5, set(), acc, 8192, 5)
    ix.place(400, 1, 6, set(), acc, 8192, 5)
    assert (acc["shared"], acc["nw"], acc["other"], acc["none"], acc["shared_other_time"]) == (2, 2, 1, 1, 0)


def test_the_guard_a_holder_at_the_same_offset_of_another_size_is_class_O():
    """`labT_12_DEL1`: a one-cluster file's freed cluster became another file's cluster 0 (the same offset 0)."""
    F = _tool_module()
    ix = F._LiveClusterIndex()
    ix.add(500, 1, "0x800:0x4", "j/t2_link.txt", 0, size=3000, mtime=7)
    acc = _acc()
    ix.place(500, 1, 0, set(), acc, 2500, 7)
    assert (acc["shared"], acc["other"]) == (0, 1)


def test_never_written_comes_before_shared():
    """Fable's order: a cluster every live holder marks never written is N, even at the same offset."""
    F = _tool_module()
    ix = F._LiveClusterIndex()
    ix.add(600, 3, "0x800:0x5", "a/alloc_same.bin", 0, never_written=True, size=12288, mtime=5)
    acc = _acc()
    ix.place(600, 3, 0, set(), acc, 12288, 5)
    assert (acc["nw"], acc["shared"]) == (3, 0)


def test_another_modification_time_is_counted():
    F = _tool_module()
    ix = F._LiveClusterIndex()
    ix.add(700, 4, "0x800:0x6", "a/clone.bin", 0, size=16384, mtime=99)
    acc = _acc()
    ix.place(700, 4, 0, set(), acc, 16384, 5)
    assert (acc["shared"], acc["shared_other_time"]) == (4, 4)


def test_the_row_own_live_file_is_still_counted_first():
    """Control: a live file of the row itself (a renamed file) keeps `same`, as before the rule."""
    F = _tool_module()
    ix = F._LiveClusterIndex()
    ix.add(800, 2, "0x800:0x7", "a/renamed.bin", 0, size=8192, mtime=5)
    acc = _acc()
    ix.place(800, 2, 0, {"0x800:0x7"}, acc, 8192, 5)
    assert (acc["same"], acc["shared"]) == (2, 0)


# ── the words and the verdict ───────────────────────────────────────────────────────────────────────────────────────

def test_one_clause_per_class():
    F = _tool_module()
    w = F._where_words(_chk(clusters=10, shared=4, shared_holders=[("a/copy.bin", 4)], nw=3,
                            nw_holders=[("a/alloc.bin", 3)], none=2, other=1, holders=[("a/new.bin", 1)]))
    assert w == ("4 are held at the same offsets by a/copy.bin, " + S_SAME + "; 3 are owned by a/alloc.bin " + N_WORDS
                 + "; 2 are in no live file's extents now; 1 is in other live files' extents (a/new.bin), " + O_WORDS)
    w = F._where_words(_chk(clusters=4, shared=4, shared_holders=[("a/clone.bin", 4)], shared_other_time=4))
    assert w == "4 are held at the same offsets by a/clone.bin, " + S_OTHER


def test_a_row_whose_clusters_are_all_free_keeps_its_sentence():
    """Control: the same words on d9ccf846 and after the rule."""
    F = _tool_module()
    assert F._where_words(_chk(clusters=4, none=4)) == "no live file's extents hold them now"


def _verdict(F, chk):
    orig = F._entry_carve_plan
    F._entry_carve_plan = lambda e, cs, tr: {"refuse": None, "source": "inline holder"}
    try:
        return F._carve_verdict({"status": "deleted", "_where": chk}, 4096, None)
    finally:
        F._entry_carve_plan = orig


def test_the_verdict_by_class():
    F = _tool_module()
    code, words, _b = _verdict(F, _chk(clusters=2, other=2, holders=[("a/new.bin", 2)]))
    assert code == "extent_in_live" and F._CONTENT_OF[code] == "none"
    assert words == "the row names the clusters that held the data; " + ALL_O % "a/new.bin"
    code, words, _b = _verdict(F, _chk(clusters=489, shared=488, shared_holders=[("c/copy.bin", 488)], other=1,
                                       holders=[("c/new_4.bin", 1)]))
    assert code == "extent_backed" and F._CONTENT_OF[code] == "best-effort" and S_SAME in words
    code, words, _b = _verdict(F, _chk(clusters=8, nw=8, nw_holders=[("d/alloc.bin", 8)]))
    assert code == "extent_backed" and N_WORDS in words


def test_option_b_another_modification_time_alone_is_not_a_carve():
    """Option B: the clusters of "S, other time" count as O; N, F or "S, same time" still make the row a carve."""
    F = _tool_module()
    code, words, _b = _verdict(F, _chk(clusters=2, shared=2, shared_holders=[("p/later.bin", 2)], shared_other_time=2))
    assert code == "extent_in_live" and F._CONTENT_OF[code] == "none"
    assert words == "the row names the clusters that held the data; 2 are held at the same offsets by p/later.bin, " + S_OTHER
    code, words, _b = _verdict(F, _chk(clusters=3, shared=2, shared_holders=[("p/later.bin", 2)], shared_other_time=2,
                                       other=1, holders=[("p/new.bin", 1)]))
    assert code == "extent_in_live" and S_OTHER in words and O_WORDS in words
    code, words, _b = _verdict(F, _chk(clusters=512, shared=256, shared_holders=[("d/clone.bin", 256)],
                                       shared_other_time=256, nw=256, nw_holders=[("d/clone.bin", 256)]))
    assert code == "extent_backed" and S_OTHER in words and N_WORDS in words
    code, words, _b = _verdict(F, _chk(clusters=3, shared=2, shared_holders=[("p/later.bin", 2)], shared_other_time=2,
                                       none=1))
    assert code == "extent_backed"
    code, words, _b = _verdict(F, _chk(clusters=2, shared=2, shared_holders=[("c/copy.bin", 2)]))     # same time
    assert code == "extent_backed" and S_SAME in words


def test_the_checksums_decide_where_every_cluster_is_in_live_files():
    F = _tool_module()
    base = dict(clusters=2, other=2, holders=[("a/new.bin", 2)])
    q = {"clusters": 2, "compared": 2, "differ": 0, "first_differ": None, "above_cap": False}
    code, words, _b = _verdict(F, _chk(crc=q, **base))
    assert code == "extent_backed" and "it stores a checksum for each of its 2 clusters, and every one matches the " \
                                       "bytes there now" in words
    code, words, _b = _verdict(F, _chk(crc=dict(q, differ=1, first_differ=1), **base))
    assert code == "extent_in_live" and "1 does not match the bytes there now (the first at file offset 0x1000): " \
                                        "those bytes are not this file's" in words
    code, words, _b = _verdict(F, _chk(crc=dict(q, clusters=1, compared=1), **dict(base, clusters=1, other=1)))
    assert code == "extent_backed" and "it stores a checksum for its one cluster, and it matches" in words


def test_above_the_cap_the_classes_decide_and_the_sentence_says_so():
    F = _tool_module()
    q = {"clusters": 20000, "compared": 0, "differ": 0, "first_differ": None, "above_cap": True}
    code, words, _b = _verdict(F, _chk(clusters=20000, other=20000, holders=[("a/big.bin", 20000)], crc=q))
    assert code == "extent_in_live" and words.endswith(
        "; the checksums the row stores were not compared (its clusters hold more than 64 MiB; `export deleted "
        "--carve` compares them)")


def _plan(crcs, vlcn=1):
    return {"refuse": None, "declared": len(crcs), "stream_size": 4096 * len(crcs),
            "runs": [{"kind": "data", "file_vcn": 0, "clusters": len(crcs), "vlcn": vlcn, "crcs": crcs}]}


def test_q1_compares_each_cluster_and_honours_the_cap():
    F = _tool_module()
    blocks = [bytes([i + 1]) * 4096 for i in range(3)]
    img = io.BytesIO(b"\0" * 4096 + b"".join(blocks))
    good = [F._crc32c(b) for b in blocks]
    assert F._q1_checksums(img, 0, 4096, None, _plan(good)) == {
        "clusters": 3, "compared": 3, "differ": 0, "first_differ": None, "above_cap": False}
    bad = good[:1] + [good[1] ^ 1] + good[2:]
    r = F._q1_checksums(img, 0, 4096, None, _plan(bad))
    assert (r["differ"], r["first_differ"]) == (1, 1)
    assert F._q1_checksums(img, 0, 4096, None, _plan(good), cap=8192)["above_cap"] is True
    assert F._q1_checksums(img, 0, 4096, None, _plan(good[:2] + [F._INTEGRITY_UNSET])) is None   # not every cluster
    assert F._q1_checksums(img, 0, 4096, None, _plan([])) is None


# ── the lab images (ground truth: readout_labY/READOUT_LABY_CD.md) ──────────────────────────────────────────────────

def _rows(img):
    rc, out, err = _run(img, "deleted", "--full", "--csv")
    assert rc == 0, err[-300:]
    return list(csv.DictReader(io.StringIO(out)))


def _one(rows, name, path):
    hit = [r for r in rows if r["FileName"] == name and r["FoundInPath"] == path]
    assert len(hit) == 1, (name, len(hit))
    return hit[0]


def test_part_c_a_copy_shares_the_deleted_source_clusters():
    rows = _rows(_img("step8v4/labY_02_C2.raw"))
    for name, form in (("cmd_2m.bin", S_SAME), ("rev_2m_copy.bin", S_SAME)):
        r = _one(rows, name, "labY/c")
        assert r["Content"] == "best-effort" and form in r["ContentReason"], (name, r["ContentReason"])
    r = _one(rows, "dup_2m.bin", "labY/c")                        # option B: the clone's holder has another time
    assert r["Content"] == "none" and S_OTHER in r["ContentReason"] and "dup_2m_clone.bin" in r["ContentReason"]
    r = _one(rows, "plain_2m.bin", "labY/c")                      # control: best-effort on d9ccf846 too
    assert r["Content"] == "best-effort"


def test_part_d_never_written_and_shared_clusters():
    rows = _rows(_img("step8v4/labY_04_D2.raw"))
    want = {"p_src.bin": (S_OTHER, N_WORDS), "p_sh_src.bin": (S_OTHER, N_WORDS), "p_part_src.bin": (N_WORDS, O_WORDS),
            "nw_del.bin": (N_WORDS,)}
    for name, words in want.items():
        r = _one(rows, name, "labY/d/plain")
        assert r["Content"] == "best-effort" and all(w in r["ContentReason"] for w in words), (name, r["ContentReason"])


def test_known_reuses_never_read_as_shared():
    """Fable's check before the install: files of labU deleted before labY, whose clusters part C's new files took."""
    rows = _rows(_img("step8v4/labY_01_C1.raw"))
    reuses = [r for r in rows if r["FileName"] in ("o_2m_flush.bin", "o_5k_flush.bin", "o_70k_flush.bin", "d_1.bin",
                                                   "d_2.bin", "del_G2.bin", "del_G4.bin")]
    assert len(reuses) >= 7
    assert not [r["FileName"] for r in reuses if "held at the same offsets" in r["ContentReason"]]


def test_option_b_the_known_reuses_of_labu_are_not_carved():
    """The brief's check on the labU images: 5000-byte files whose two clusters later files of that size took
    (labU/files.txt, labU/steps.txt). They are "S, other time"; option B gives them `none`, with the clause."""
    for rel, want in (("step8v4/labU_07_P0.raw", {"d_1.bin": "labU/p/del_G2.bin", "d_2.bin": "labU/p/del_G6.bin",
                                                  "o_5k_flush.bin": "labU/p/del_G2.bin"}),
                      ("step8v4/labU_04_D1.raw", {"o_5k_flush.bin": "labU/d/d_1.bin"})):
        rows = _rows(_img(rel))
        for name, holder in want.items():
            hit = [r for r in rows if r["FileName"] == name and "held at the same offsets" in r["ContentReason"]]
            assert hit, (rel, name)
            assert all(r["Content"] == "none" and S_OTHER in r["ContentReason"] and holder in r["ContentReason"]
                       for r in hit), (rel, name, [r["Content"] for r in hit])


def test_a_one_cluster_reuse_stays_none():
    rows = _rows(_img("step8v4/labT_12_DEL1.raw"))
    hit = [r for r in rows if r["FileName"] == "k1r.txt" and r["ContentReason"].startswith("the row names the clusters")]
    assert hit and all(r["Content"] == "none" and "t2_link.txt" in r["ContentReason"] for r in hit)


def test_q1_on_the_public_sample():
    """Group 2's measure: one row whose checksum matches the cluster today, one whose checksum differs."""
    rows = _rows(_img("step5/win11refstestmftecmd.raw"))
    m = _one(rows, "xbpt_papa_echo_912265.md", [r for r in rows if r["FileName"] == "xbpt_papa_echo_912265.md"][0]["FoundInPath"])
    assert m["Content"] == "best-effort" and "it stores a checksum for its one cluster, and it matches" in m["ContentReason"]
    d = [r for r in rows if r["FileName"] == "xbpt_whiskey_alpha_896270.bak"]
    assert d and all(r["Content"] == "none" and "it does not match the bytes there now: those bytes are not this "
                     "file's" in r["ContentReason"] for r in d)


def test_the_manifest_gives_the_class_counts(tmp_path):
    img = _img("step8v4/labY_02_C2.raw")
    d = str(tmp_path / "x")
    rc, out, err = _run(img, "export", "deleted", d, "--full")
    assert rc == 0, err[-300:]
    text = open(os.path.join(d, "recovery_manifest.json"), encoding="utf-8").read()
    assert "InOtherLiveFiles" not in text
    recs = json.loads(text)["Records"]
    c = [r for r in recs if r["FileName"] == "cmd_2m.bin"]
    assert len(c) == 1 and c[0]["Content"] == "best-effort" and c[0]["ContentFile"]
    w = c[0]["Carve"]["WhereNow"]
    assert (w["Clusters"], w["Shared"], w["NeverWritten"], w["InNoLiveFile"], w["Other"], w["Unmapped"],
            w["InThisLiveFile"], w["SharedForm"]) == (489, 488, 0, 0, 1, 0, 0, "same time")
    assert [(h["FullPath"], h["Clusters"], h["Class"]) for h in w["Holders"]] == [
        ("labY/c/cmd_2m_copy.bin", 488, "Shared"), ("labY/c/new_4.bin", 1, "Other")]
    assert "MapReading" not in w                                  # a carve gives it once, in `Carve.MapReading`
    held = [r for r in recs if r["ContentCode"] == "extent_in_live"]
    assert held and all(r["WhereNow"]["Other"] + r["WhereNow"]["Shared"] == r["WhereNow"]["Clusters"]
                        and "Checksums" in r["WhereNow"] and "MapReading" in r["WhereNow"] for r in held)
    dup = [r for r in held if r["FileName"] == "dup_2m.bin"]      # option B: "S, other time" alone is not carved
    assert len(dup) == 1 and dup[0]["WhereNow"]["SharedForm"] == "other time" and not dup[0]["ContentFile"]
    assert [(h["FullPath"], h["Class"]) for h in dup[0]["WhereNow"]["Holders"]] == [("labY/c/dup_2m_clone.bin", "Shared")]
