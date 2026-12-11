#!/usr/bin/env python3
"""1.14.2 (PLAN_1.14.2 G step 8, the maintainer's website rule of 2026-11-29): a site page states the rule and its known
exceptions in words; values true only of the test corpus -- counts of the corpus's volumes, rows or records, the corpus
images' names, the driver builds a statement was read on -- go to the master, the register, the errata, the reports and
the lab pages. This gate flags, on every page the site publishes (docs/{concepts,structures,attributes,tools,examples},
glossary.md), the sentences that carry one:

  n_of_m        "N of M" (a census count)
  corpus_count  "N [two words] volumes / images / captures" (not a size: "64 KiB volumes"), "the corpus's N"
  census_count  a comma-grouped count of rows, records, files, entries, pages, streams, names... ("1,448 records")
  image_name    a corpus image's name (corpus.lst), outside docs/examples/ (an example names the image it runs on) and
                but the four public samples, which ship with the tool
  (on docs/examples/ an "N of M" is the example volume's own count and is not flagged; a count of volumes or images is)
  build         a driver build number (17134, 22000, 22621, 26100 with or without its revision, the Insider 29574 /
                29659 / 29683): the site names the Windows release

1.14.3 (P8, the maintainer 2026-12-07): a share or count of the test corpus may stand on the site when its sentence says
it is one -- "in our tests", "our test volumes", "on two test volumes", "our one real ... installation", "a planted
test": the reader is told it is the project's tests, not a general rule (`SCOPED`; counts, not image names or builds).
A sentence may stay when `site_values_allow.tsv` names it: page, kind, a fragment of the sentence, the reason (a row
that matches nothing is itself a failure: a stale exemption). Matching joins hard wraps (the sentence splitter of
check_retired_claims). Exit 1 on any unexplained sentence or stale row.

    python3 analysis/verification/check_site_corpus_values.py [--list]    (from the repository root)
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from check_retired_claims import sentences, _tree  # noqa: E402

TREE = _tree()
DOCS = os.path.join(TREE, "docs")
ALLOW = os.path.join(HERE, "site_values_allow.tsv")
SUBDIRS = ("concepts", "structures", "attributes", "tools", "examples")
EXTRA = ("glossary.md",)


def pages():
    for sub in SUBDIRS:
        d = os.path.join(DOCS, sub)
        for fn in sorted(os.listdir(d)):
            if fn.endswith(".md") and fn != "README.md":
                yield os.path.join(d, fn)
    for fn in EXTRA:
        p = os.path.join(DOCS, fn)
        if os.path.exists(p):
            yield p


# the four public samples ship with the tool (analysis/samples/disks/): a reader can run every command on them, so a page
# may name one as the input of what it shows
PUBLIC_SAMPLES = {"win11refstestmftecmd", "win11refs2tspecials", "win11refs2tsnapshots", "wininsiderrefs8gtest2"}


def corpus_names():
    names = set()
    lst = os.path.join(ROOT, "analysis", "verification", "corpus.lst")
    if not os.path.exists(lst):          # a published clone carries no corpus list: the image-name check needs it
        return names
    for line in open(lst, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#"):
            names.add(os.path.splitext(os.path.basename(line))[0])
    return names - PUBLIC_SAMPLES


def kinds():
    names = sorted((re.escape(n) for n in corpus_names()), key=len, reverse=True) or ["(?!x)x"]   # none: matches nothing
    return [
        ("n_of_m", re.compile(r"(?<![\w.-])\d[\d,]*\s+of\s+(?:the\s+|all\s+|its\s+)?\d[\d,]*\b(?!\s*·)")),
        ("corpus_count", re.compile(r"(?<![\w.-])\d[\d,]*\s+(?:(?!(?:KiB|MiB|GiB|TiB|KB|MB|GB|TB|bytes?|clusters?|bits?|on|in|of|at|for|per|to|from|by|otherwise)\b)[\w-]+\s+){0,2}"
                                    r"(?:volumes|images|image\s+paths|captures)\b"
                                    r"|\bcorpus'?s?\s+\d[\d,]*\b|\bof\s+the\s+corpus\s+\(\d", re.I)),
        # a census count: a comma-grouped number of rows, records, files... (the review of the sweep, finding 28)
        ("census_count", re.compile(r"(?<![\w.-])\d{1,3}(?:,\d{3})+\s+(?:[\w-]+\s+){0,2}(?:rows|records|files|entries|pages|"
                                    r"streams|directories|names|backings|references|objects|keys|OIDs|transactions|updates|"
                                    r"extents|descriptors)\b", re.I)),
        ("image_name", re.compile(r"(?<![\w/.-])(?:" + "|".join(names) + r")(?![\w-])")),
        ("build", re.compile(r"(?<![\w.])(?:17134|22000|22621|26100|29574|29659|29683|29716)(?:\.\d{1,4})?(?![\w])")),
    ]


def load_allow():
    rows = []
    if os.path.exists(ALLOW):
        for line in open(ALLOW, encoding="utf-8"):
            if not line.strip() or line.startswith("#"):
                continue
            p = line.rstrip("\n").split("\t")
            if p[0] == "page":
                continue
            if len(p) != 4:
                sys.exit("site values: FAIL -- %s row %r has %d column(s), 4 expected (page, kind, fragment, reason)"
                         % (os.path.basename(ALLOW), p[0], len(p)))
            rows.append({"page": p[0], "kind": p[1], "fragment": p[2], "reason": p[3]})
    return rows


# P8 (1.14.3): the words that scope a corpus value to the project's tests
SCOPED = re.compile(r"\bin our tests\b|\bour (?:ReFS [0-9.]+ )?test (?:volumes?|logs?|files|images?)\b|\btest volumes?\b|"
                    r"\btest images?\b|\bour one real\b|\bplanted test\b|\(our tests\)", re.I)
SCOPABLE = ("n_of_m", "corpus_count", "census_count")


def norm(s):
    return " ".join(s.split())


def scan():
    allow = load_allow()
    used = set()
    out = []
    ks = kinds()
    scan.scoped = 0
    for path in pages():
        rel = os.path.relpath(path, DOCS)
        text = open(path, encoding="utf-8", errors="replace").read()
        for sent, ln in sentences(text):
            for kind, rx in ks:
                if kind in ("image_name", "n_of_m", "census_count") and rel.startswith("examples" + os.sep):
                    continue                     # an example names its input and counts what its own volume shows
                if not rx.search(sent):
                    continue
                hit = next((i for i, a in enumerate(allow) if a["page"] == rel and a["kind"] == kind
                            and norm(a["fragment"]) in norm(sent)), None)
                if hit is not None:
                    used.add(hit)
                    continue
                if kind in SCOPABLE and SCOPED.search(sent):
                    scan.scoped += 1             # P8: the sentence says the value is our tests'
                    continue
                out.append((rel, ln, kind, norm(sent)))
    stale = [a for i, a in enumerate(allow) if i not in used]
    return out, stale


def self_test():
    """The gate can fail: one planted sentence of each kind is flagged, and the clean controls are not."""
    ks = kinds()
    plant = {"n_of_m": "The bit is set on 12 of 124 volumes.", "corpus_count": "Measured over the 124 corpus volumes.",
             "image_name": "On `win10refsmini` the row reads 2.", "build": "Read in refs.sys 26100.9818 and 17134."}
    clean = ["The key is the value's first 16 bytes.", "SHA-256 volumes use a 32-byte digest.",
             "[A first examination](first_examination.md), 3 of 6 · next", "On `win11refstestmftecmd` (a public sample) it reads 2."]
    bad = [k for k, t in plant.items() if not any(rx.search(t) for kk, rx in ks if kk == k)]
    # P8: a scoped count is allowed by SCOPED, an unscoped one is not
    if not SCOPED.search("The bit is set on 12 of 124 volumes in our tests.") or SCOPED.search(plant["n_of_m"]):
        bad.append("SCOPED")
    bad += ["clean flagged: %r" % c for c in clean if any(rx.search(c) for _k, rx in ks)]
    print("site values self-test: %s" % ("PASS -- 4 planted kinds flagged, 4 controls clean" if not bad else "FAIL " + repr(bad)))
    return 1 if bad else 0


def main():
    if "--self-test" in sys.argv:
        return self_test()
    out, stale = scan()
    if "--list" in sys.argv:
        for rel, ln, kind, sent in out:
            print("%s:%d\t%s\t%s" % (rel, ln, kind, sent[:300]))
    pages_hit = len({o[0] for o in out})
    if out or stale:
        print("site values: FAIL -- %d sentence(s) on %d page(s) carry a corpus-only value; %d stale allow row(s)"
              % (len(out), pages_hit, len(stale)))
        for a in stale[:20]:
            print("   stale: %s %s %r" % (a["page"], a["kind"], a["fragment"][:80]))
        return 1
    print("site values: PASS -- every site page states its rules without corpus counts, image names or build lists "
          "(%d allow-listed sentence(s), each with its reason; %d value(s) scoped \"in our tests\")"
          % (len(load_allow()), scan.scoped))
    return 0


if __name__ == "__main__":
    sys.exit(main())
