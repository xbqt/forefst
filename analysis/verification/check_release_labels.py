#!/usr/bin/env python3
"""1.14.2 (PLAN_1.14.2 G step 9, STEP9_CONSISTENCY_REVIEW.md finding 16): the known-issues page is the current release's,
and so is every page that names it. 1.14.2's review found the page titled "Known issues in 1.14.1" and docs/README.md
linking it as "Known issues in 1.14.0": the sync dates the changelog but sets no other release label, so the label went
stale two releases running.

This gate reads VERSION from the tree's forefst.py and fails on every "Known issues in X.Y.Z" in README.md and the
docs that names another release. The history pages (changelog.md, migration.md) and the generated site content
(docs/website/content, built from docs/ by build.py) are not read.

    python3 analysis/verification/check_release_labels.py [--self-test]    (from the repository root)
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from check_retired_claims import _tree  # noqa: E402

LABEL = re.compile(r"Known issues in\s+(\d+\.\d+\.\d+)")
SKIP_FILES = ("changelog.md", "migration.md")
SKIP_DIRS = (os.path.join("website", "content"), os.path.join("website", "public"))


def version(tree):
    for line in open(os.path.join(tree, "forefst.py"), encoding="utf-8"):
        m = re.match(r'VERSION = "([^"]+)"', line)
        if m:
            return m.group(1)
    raise SystemExit("check_release_labels: no VERSION line in %s/forefst.py" % tree)


def pages(tree):
    yield os.path.join(tree, "README.md")
    docs = os.path.join(tree, "docs")
    for d, subs, files in os.walk(docs):
        rel = os.path.relpath(d, docs)
        if any(rel == s or rel.startswith(s + os.sep) for s in SKIP_DIRS):
            subs[:] = []
            continue
        subs.sort()
        for fn in sorted(files):
            if fn.endswith(".md") and fn not in SKIP_FILES:
                yield os.path.join(d, fn)


def stale(text, ver):
    """(line number, label) for every known-issues label that names another release."""
    out = []
    for m in LABEL.finditer(text):
        if m.group(1) != ver:
            out.append((text.count("\n", 0, m.start()) + 1, m.group(0)))
    return out


def self_test():
    planted = "# Known issues in 1.9.0\n\nsee [Known issues in\n1.9.0](known_issues.md)\n"
    control = "# Known issues in 2.0.0\n\nsee [Known issues in 2.0.0](known_issues.md)\n"
    bad = []
    if len(stale(planted, "2.0.0")) != 2:
        bad.append("planted labels not flagged (a wrapped one included)")
    if stale(control, "2.0.0"):
        bad.append("control flagged")
    print("release labels self-test: %s" % ("PASS -- 2 planted labels flagged (one wrapped), control clean"
                                            if not bad else "FAIL " + "; ".join(bad)))
    return 1 if bad else 0


def main():
    if "--self-test" in sys.argv:
        return self_test()
    tree = _tree()
    ver = version(tree)
    found, n = [], 0
    for p in pages(tree):
        if not os.path.exists(p):
            continue
        n += 1
        for line, lab in stale(open(p, encoding="utf-8").read(), ver):
            found.append("%s:%d: %r (the tool is %s)" % (os.path.relpath(p, tree), line, lab, ver))
    for f in found:
        print("  STALE " + f)
    if found:
        print("release labels: FAIL -- %d stale known-issues label(s) on %d pages read (the tool is %s)" % (len(found), n, ver))
        return 1
    print("release labels: PASS -- %d pages read, every known-issues label names %s" % (n, ver))
    return 0


if __name__ == "__main__":
    sys.exit(main())
