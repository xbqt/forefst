#!/usr/bin/env python3
"""Public golden for the four sample volumes — runnable from a clone, no private corpus needed.

The maintainer's gate pins 3,498 output fingerprints across ~100 images, none of which ship. That makes the
published claims unreproducible by anyone else, so this pins the same kind of fingerprint for the four
volumes that ARE published (the pack refs-main of the Zenodo record, DOI 10.5281/zenodo.24747110) and can be run
by anyone.

  python3 analysis/verification/verify_samples.py --images DIR      # check against the committed golden
  python3 analysis/verification/verify_samples.py --images DIR --generate   # re-bless (maintainer)

DIR is searched recursively for the sample .raw files. Rows are keyed by BASENAME, not by path, so the
images can live anywhere. The tool VERSION is normalised out of the captured output, so a version bump alone
produces a zero-row diff and only real behaviour changes show up.

ALL FOUR images must be present: the script exits non-zero naming the missing ones rather than checking a
subset, because a partial run that reported PASS would certify less than it appears to. Extract refs-main.tar.zst
with GNU tar (`zstd -dc refs-main.tar.zst | tar -xSf -`, which keeps the images sparse) and point --images at
refs-main/images/github_samples.

Exit 0 when every row matches (or, with --generate, when the golden is written).

refsanalysis 1.14.0 is archived in archive/refsanalysis-1.14.0/ with the forefst 1.14.0 it imports, so its rows run
from a clone. It refuses any other forefst beside it at import (exit 1, one line): should that ever happen, its rows are
not run and not compared, and the result line says so; only that exact refusal does this -- any other refsanalysis
failure is compared like a forefst row.
"""
import argparse
import hashlib
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))          # analysis/verification -> analysis -> repo
GOLDEN = os.path.join(HERE, "golden_samples.txt")

SAMPLES = ("win11refs2tsnapshots.raw", "win11refs2tspecials.raw",
           "win11refstestmftecmd.raw", "wininsiderrefs8gtest2.raw")

# The same shape as the maintainer's golden: one row per (image, command), hashing stdout+stderr together.
FE_CMDS = ("files --csv", "files --json", "summary --json", "fastsummary --json", "deleted",
           "usn --stats", "timeline --csv", "timestomp --csv", "specials --json", "ads --json",
           "security --files", "reparse --index", "snapshots -v", "integrity", "integrity --checksums",
           "dataruns", "search a",
           # 1.13.1: fixes no pinned command reached (the attribution critic's coverage list): the text summary
           # (K066 wording, K186 line), the USN path column (K072), snapshot recovery (K027).
           "summary", "usn --csv", "snapshots --show",
           # 1.14.3: the structure views (refsanalysis 1.14.0's, now forefst's); the six that replaced its rows, then four
           "structure boot -vv", "structure supb -vv", "structure chkp -vv", "structure objects", "structure schema",
           "structure containers", "structure parentchild", "structure allocators", "structure upcase", "structure heat")
# `integrity --checksums` is listed separately from `integrity`: the page-reference verification it gates is
# never reached by the plain command, so without this row the feature has no public coverage at all.
# 1.14.3: the archived refsanalysis 1.14.0 keeps the views forefst has no form of; its structure views are forefst rows
RA_CMDS = ("summary --json",
           "summary++")   # 1.13.1: the refsanalysis capacity text (K066)


def find_images(root):
    found = {}
    for dirpath, _dirs, files in os.walk(root):
        for fn in files:
            if fn in SAMPLES and fn not in found:
                found[fn] = os.path.join(dirpath, fn)
    return found


def tool_version():
    try:
        with open(os.path.join(REPO, "forefst.py"), encoding="utf-8") as fh:
            m = re.search(r'^VERSION\s*=\s*"([^"]+)"', fh.read(), re.M)
        return m.group(1) if m else "?"
    except OSError:
        return "?"


REFUSAL = re.compile(r"^refsanalysis (\S+) runs only with forefst \1; this forefst is ", re.M)


# 1.14.3: refsanalysis is the archived 1.14.0 tool, run from archive/ with the forefst 1.14.0 beside it; the rows keep
# their label `refsanalysis.py <command>`
TOOL_PATH = {"forefst.py": ("forefst.py",), "refsanalysis.py": ("archive", "refsanalysis-1.14.0", "refsanalysis.py")}


def refsanalysis_refusal():
    """refsanalysis's own refusal line when it will not run beside this tree's forefst, else None. It refuses at import,
    before reading any image, so a run with no argument answers."""
    path = os.path.join(REPO, *TOOL_PATH["refsanalysis.py"])
    if not os.path.exists(path):
        return None
    r = subprocess.run([sys.executable, path], capture_output=True, text=True, timeout=300)
    m = REFUSAL.search(r.stderr or "")
    return r.stderr[m.start():].split("\n")[0] if (r.returncode == 1 and m) else None


def rows(images, ver, skip_ra=False):
    pat = re.compile(r"\[forefst v" + re.escape(ver) + r"\]")
    for name in SAMPLES:
        img = images.get(name)
        if img is None:
            continue
        for tool, cmds in (("forefst.py", FE_CMDS), ("refsanalysis.py", RA_CMDS)):
            if skip_ra and tool == "refsanalysis.py":
                continue
            path = os.path.join(REPO, *TOOL_PATH[tool])
            if not os.path.exists(path):
                continue
            for c in cmds:
                r = subprocess.run([sys.executable, path, img] + c.split(),
                                   capture_output=True, text=True, timeout=1800)
                out = pat.sub("[forefst v@VER@]", (r.stdout or "") + (r.stderr or ""))
                # The image PATH is printed by several commands (`refsanalysis boot -vv` prints an
                # "Image:" line), so without this the fingerprint depends on where the caller keeps the
                # images -- the golden would only ever match in the tree it was blessed in, which is the
                # opposite of what this file is for. Normalise the directory, keeping the basename, which
                # is the part that identifies the volume.
                out = out.replace(img, "@IMG@/" + name)
                d = os.path.dirname(os.path.abspath(img))
                if d:
                    out = out.replace(d, "@IMG@")
                yield "%s|%s %s|rc=%d|%s" % (name, tool, c, r.returncode,
                                             hashlib.sha256(out.encode("utf-8", "replace")).hexdigest())


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--images", required=True,
                    help="directory searched recursively for the sample .raw files; ALL FOUR must be present")
    ap.add_argument("--generate", action="store_true", help="write the golden instead of checking it")
    a = ap.parse_args()
    images = find_images(a.images)
    missing = [s for s in SAMPLES if s not in images]
    if missing:
        print("MISSING sample image(s) under %s: %s" % (a.images, ", ".join(missing)))
        print("A partial run cannot certify the release; extract refs-main from the Zenodo record "
              "(DOI 10.5281/zenodo.24747110) and retry.")
        return 2
    refused = refsanalysis_refusal()
    if refused and a.generate:
        print("refusing to write the golden: refsanalysis does not run here (%s); bless from the development layout"
              % refused)
        return 1
    got = sorted(rows(images, tool_version(), skip_ra=bool(refused)))
    if a.generate:
        with open(GOLDEN, "w", encoding="utf-8") as fh:
            fh.write("\n".join(got) + "\n")
        print("wrote %s (%d rows) for %d images" % (GOLDEN, len(got), len(images)))
        return 0
    if not os.path.exists(GOLDEN):
        print("no golden at %s — run with --generate first" % GOLDEN)
        return 1
    want = [l.rstrip("\n") for l in open(GOLDEN, encoding="utf-8") if l.strip()]
    note = ""
    if refused:
        n_ra = sum(1 for l in want if "|refsanalysis.py " in l)
        want = [l for l in want if "|refsanalysis.py " not in l]
        note = "; %d refsanalysis rows not run (%s)" % (n_ra, refused.split(" (")[0])
    if got == want:
        print("PASS — %d rows, 0 changed (%d images, tool v%s)%s" % (len(got), len(images), tool_version(), note))
        return 0
    wset, gset = set(want), set(got)
    changed = sorted(gset - wset)
    print("FAIL — %d of %d rows differ%s" % (len(changed), len(want), note))
    # Every changed row: the list is at most one row per (image, command), and a capped listing reported
    # "22 differ" while naming 20 -- the two it dropped are exactly the rows a reviewer then cannot account for.
    for row in changed:
        print("   now: %s" % row)
    return 1


if __name__ == "__main__":
    sys.exit(main())
