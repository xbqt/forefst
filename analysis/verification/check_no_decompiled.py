#!/usr/bin/env python3
"""1.14.3 (the legal check, analysis/reports/v1.14.3/legal/LEGAL_CHECK.md): the published tree holds no decompiler
output of refs.sys. The project cites the driver (build, function, address or line) and describes what it does in its
own words; the website may show pseudo-code in its own notation. Verbatim decompilations stay in the private workspace.

One rule, over the whole published tree (text files and `.py` files alike: the tool's comments, the tests, the records,
the website's sources): no decompiler idiom -- Ghidra's names (param_N, uVarN, lVarN, local_N, undefinedN, FUN_/DAT_/LAB_
addresses, CONCATnn, SUBnn, ZEXTnn, sub-pieces such as `x._4_4_`), IDA's (_QWORD, LODWORD), a C cast through a pointer
(`*(longlong *)`, `(uint *)`) or of a value (`(ulonglong)`), a Ghidra function header (`// === Name @ 1400... ===`), a
Ghidra warning comment. Not read: `archive/` (the released tools frozen at 1.14.0 and cited by their SHA-256; their
comments are as released), the generated website/content and website/public, and this file (its self-test plants
the forms).
A finding names the file and line. The self-test plants each form and a passing control.

    python3 analysis/verification/check_no_decompiled.py [TREE] [--self-test]     (TREE: forefstdev (default) or a
                                                                                  published clone's root)
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IDIOM = re.compile(r"\bundefined[1-9][0-9]?\b|\bundefined\s*\*|\bparam_[0-9]+\b|\b[ulpcbsi]Var[0-9]+\b|\b[a-z]{1,2}Stack_[0-9a-f]+\b|"
                   r"\blocal_(?:res)?[0-9a-f]+\b|\bFUN_[0-9a-f]{6,}\b|\bDAT_[0-9a-f]{6,}\b|\bCONCAT[0-9]{2}\(|\bSUB[0-9]{2}\(|"
                   r"__fastcall|\bLAB_[0-9a-f]{6,}\b|\b[a-z]{0,2}_Var[0-9]+\b|\b[a-z]{0,3}[A-Z]Var[0-9]+\b|"
                   r"\bin_[A-Z][A-Z0-9]{1,3}\b|\bextraout_[A-Za-z0-9]+\b|\bunaff_[A-Za-z0-9]+\b|"
                   r"\b(?:ZEXT|SEXT)[0-9]{2,3}\(|\bSUB[0-9]{3}\(|\b_QWORD\b|\b(?:LO|HI)(?:BYTE|WORD|DWORD)\(|\b\w+\._[0-9]+_[0-9]+_(?!\w)")
CAST = re.compile(r"\*\s*\(\s*(?:__u?int(?:8|16|32|64)|u?int(?:8|16|32|64)_t|[ui](?:8|16|32|64)|u?longlong|u?long|u?int|u?short|u?char|byte|bool|undefined[0-9]?|code|void|"
                  r"_?[A-Z][A-Za-z0-9_]*)\s*\*+\s*\)|"
                  r"\(\s*(?:u?longlong|u?int|u?short|u?char|byte|undefined[0-9]?|code)\s*\*+\s*\)|\(\s*u?longlong\s*\)")
HEADER = re.compile(r"^\s*//\s*=+\s*\S+\s*@\s*(?:0x)?1[48]0[0-9a-f]{5,}\s*=+")
WARNING = re.compile(r"/\*\s*WARNING: (?:Function|Removing unreachable|Could not|Globals starting)")
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", "public", "content", "resources"}
SKIP_TOP = {"archive"}
SELF = "check_no_decompiled.py"
TEXT = (".md", ".txt", ".csv", ".tsv", ".json", ".jsonl", ".html", ".yml", ".toml", ".ini", ".body", ".svg", ".js",
        ".css", ".xml", ".py", ".sh")


def lines_of(path):
    """The file's lines, or None when it cannot be read (the scan reports it: an unread file is not a clean one)."""
    try:
        return open(path, encoding="utf-8", errors="replace").read().split("\n")
    except OSError as e:
        print("  unreadable: %s (%s)" % (path, type(e).__name__))
        return None


def check_line(line):
    return bool(IDIOM.search(line) or CAST.search(line) or HEADER.search(line) or WARNING.search(line))


check_docs_line = check_other_line = check_line      # one rule since 2026-12-04 (the names kept for the 1.14.3 scripts)


def scan(tree):
    found = []
    for d, subs, files in os.walk(tree):
        rel = os.path.relpath(d, tree)
        subs[:] = sorted(s for s in subs if s not in SKIP_DIRS and not (rel == "." and s in SKIP_TOP))
        for fn in sorted(files):
            if not fn.endswith(TEXT) or fn == SELF:
                continue
            p = os.path.join(d, fn)
            lines = lines_of(p)
            if lines is None:
                found.append((os.path.relpath(p, tree), 0, "(unreadable)"))
                continue
            for i, line in enumerate(lines, 1):
                if check_line(line):
                    found.append((os.path.relpath(p, tree), i, line.strip()[:110]))
    return found


def self_test():
    # invented forms (made-up names, values and addresses), one per idiom; none is taken from a decompilation
    bad_forms = ["*(undefined8 *)(lVar1 + 0x8) = 0;", "x = param_3 & 0x7", "uVar7 = a.size",
                 "if ((cVar4 != '\\0') && (*(short *)(p + 2) == 1))", "for (p_Var41 = a; ...)", "t = local_res18;",
                 "- `*(ulong *)p = param_1;`", "v = *(longlong *)(p + 0x8);",
                 "// === SomeFunction @ 140001000 ===", "/* WARNING: Function: f replaced with injection */",
                 "*(__int64 *)(arg1 + 0x8) = v3;", "a call (param_3 is the length)",
                 "# goto LAB_140001000", "`ushort local_10[4]`", "t = (t._4_4_:1);",
                 "x = SUB168(ZEXT816(5) / y,0);", "v = (ulonglong)x >> 3;",
                 "f(v2 + 1,(uint *)(v2 + 4), n)", "_QWORD *p = x;", "LODWORD(v3) = 1;", "reads `DAT_140001000`"]
    ok_forms = ["counter.low = old + 1          # +0x18", "VCB[+0x2ACC] = 0x38 | ((VBR[+0x2C] >> 5) & 1)",
                "`RefsLocateEaByName` finds the EA by name", "the u32 at +0x10 (a multiple of 8)",
                "ReadLatestCheckpoint at 0x1400b0c24", "the 84-byte entry's +0x48 = FCB +0xA0",
                "`t = (t[+4] (u32):1);`", "goto label@140001000", "the function's arg11",
                "the value is undefined until written", "global@140001000", "struct.unpack_from('<Q', data, 0x10)"]
    bad = ["form not flagged: %r" % x for x in bad_forms if not check_line(x)]
    bad += ["control flagged: %r" % x for x in ok_forms if check_line(x)]
    print("no-decompiled self-test: %s" % ("PASS -- %d planted forms flagged, %d controls clean"
                                         % (len(bad_forms), len(ok_forms)) if not bad else "FAIL " + "; ".join(bad)))
    return 1 if bad else 0


def main():
    if "--self-test" in sys.argv:
        return self_test()
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    tree = os.path.join(ROOT, args[0]) if args else (os.path.join(ROOT, "forefstdev")
                                                     if os.path.isdir(os.path.join(ROOT, "forefstdev")) else ROOT)
    if not os.path.isdir(os.path.join(tree, "docs")):
        print("no-decompiled: FAIL -- no docs/ under %s (not a tree)" % tree)
        return 1
    found = scan(tree)
    by_file = {}
    for f, i, l in found:
        by_file.setdefault(f, []).append((i, l))
    for f in sorted(by_file):
        print("  %s: %d line(s), first at %d: %s" % (f, len(by_file[f]), by_file[f][0][0], by_file[f][0][1]))
    print("no-decompiled: %s -- %d line(s) in %d file(s) of %s read as decompiler output"
          % ("PASS" if not found else "FAIL", len(found), len(by_file), os.path.relpath(tree, ROOT)))
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
