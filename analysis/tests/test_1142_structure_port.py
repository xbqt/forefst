"""1.14.2 (P1): `forefst <image> structure VIEW` is refsanalysis 1.14.0's view, ported. On the four public samples, the
stdout of the archived refsanalysis 1.14.0 (`archive/refsanalysis-1.14.0/`, run with the forefst 1.14.0 beside it) for
each of the four bootstrap views, at its default and its fullest verbosity, must equal the stdout of
`forefst <image> structure <the same command>` after the audit's accounted relabels (`ACCOUNTED`). (Until 1.14.3 the
samples stored refsanalysis's outputs and the test read them; the samples now hold forefst's `structure.<view>`.)
The corpus comparison (129 images, the stdout and the stderr of 1,290 runs, `analysis/reports/v1.14.2/tool/`) is the
release's proof; this test keeps it on the samples.
1.14.2 step 6 (the accepted decision items 2.8, 2.9, 3.1, 8.5) changes four of the views on purpose; each changed block of
lines must be one of `STEP6_RULES`, which checks the new lines against the old ones exactly (`_step6_accounted`), and every
other line stays equal."""
import difflib
import os
import re
import subprocess
import sys

import pytest

from _repo import REPO                                   # layout-independent; see _repo.py
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_image_holes_and_page_refs import _corpus_image  # noqa: E402

FOREFST = os.path.join(REPO, "forefst.py")
RA = os.path.join(REPO, "archive", "refsanalysis-1.14.0", "refsanalysis.py")
IMAGES = {"win11refstestmftecmd": "step5/win11refstestmftecmd.raw", "win11refs2tspecials": "step3/win11refs2tspecials.raw",
          "win11refs2tsnapshots": "step3/win11refs2tsnapshots.raw",
          "wininsiderrefs8gtest2": "step4/wininsiderrefs8gtest2.raw"}
VIEWS = ("boot", "supb", "chkp", "containers")
VIEW_OPTS = [("boot", []), ("boot", ["-vv"]), ("supb", []), ("supb", ["-vv"]), ("chkp", []), ("chkp", ["-vv"]),
             ("containers", []), ("containers", ["-v"])]      # the commands the samples stored until 1.14.3


def _cases():
    return [(name, v, opts) for name in sorted(IMAGES) for v, opts in VIEW_OPTS]


CASES = _cases()

# The differences the audit makes on purpose, each accounted (patch D, 1.14.2: the bootstrap audit's labels): the
# stored 1.14.0 text with these substitutions is what `structure` prints. The column padding of each line is kept.
ACCOUNTED = [   # (the line starts with, the text in it, the text now)
    ("Superblock version ", "Superblock version", "Generation"),          # structure supb's table: SUPB+0x68 (E119)
    ("superblock_version ", "superblock_version", "generation"),          # structure supb -v / -vv values
    ("  Superblock version ", "Superblock version", "Superblock generation"),   # structure chkp -v / -vv
    ("self_desc_length_profile ", "0x68 (ReFS 3.4)", "0x68 (104 bytes: format 3.4/3.7/3.9)"),   # the page-reference size
    ("self_desc_length_profile ", "0x30 (ReFS 3.14)", "0x30 (48 bytes: CRC64 class)"),
    ("self_desc_length_profile  0x48 ", "0x48", "0x48 (72 bytes: SHA-256)"),
]


def _relabel(line, old, new):
    """`line` with `old` replaced by `new`, the spaces after it adjusted so the columns stay."""
    i = line.find(old)
    rest = line[i + len(old):]
    pad = len(rest) - len(rest.lstrip(" "))
    d = len(new) - len(old)
    if d > 0 and pad - d >= 1:
        rest = rest[d:]
    elif d < 0:
        rest = " " * -d + rest
    elif d > 0:
        return line                       # no room: left as it is (the comparison then shows the line)
    return line[:i] + new + rest


def _expected(text):
    out = []
    for line in text.split("\n"):
        for start, old, new in ACCOUNTED:
            if line.startswith(start) and old in line:
                line = _relabel(line, old, new)
                break
        out.append(line)
    return "\n".join(out)


# 1.14.2 step 6: the accounted blocks. Each rule takes the stored lines of a changed block and the printed ones and says
# whether the change is exactly the decided one.
_FLAG_TEXTS = [   # (2.9) the 1.14.1 text of a flag bit in `boot -vv`, the 1.14.2 text
    ("0x2 set by a writable mount;", "0x2 set by a writable mount; with bit 0 clear it turns break-on-corruption off at mount;"),
    ("0x4 meaning not decoded", "0x4 schema set: 17134 mounts the volume with the schema set 0x180 / 0x1A0 / 0x190, and 26100 "
                                "refuses a volume below 3.6 without it"),
    ("0x40 refs.sys reads the checksum selector at +0x2a", "0x40 refs.sys reads the checksum selector, the byte at +0x2a"),
]
_CT_OLD = ((0x0002, "compressed"), (0x0008, "compacted"), (0x0880, "index row missing"), (0x4000, "all allocated"))
_CT_NEW = ((0x0002, "compressed"), (0x0008, "compacted"), (0x0880, "index row missing"), (0x2000, "none allocated"),
           (0x4000, "all allocated"))
_B2B_NOTICE = "not 0: no refs.sys build read reads or writes this byte"


def _b2b_row(line):
    """2.8: a +0x2B row as `structure boot` prints it: its byte, and the notice exactly when the byte is not 0."""
    n = re.match(r"^Not decoded +0x2b +([0-9a-f]{2})(?: +(.*?))? *$", line)
    return bool(n) and (n.group(2) or "") == ("" if n.group(1) == "00" else _B2B_NOTICE)


def _rule_selector_byte(old, new):
    """2.8: the boot table's +0x2A row shows one byte, and a +0x2B row follows (empty text when the byte is 0). Where the
    +0x2A row's text wraps, the two changes come as two blocks: the row alone (one line for one line), and the +0x2B
    row inserted after the wrapped lines (no line for one line)."""
    if not old and len(new) == 1:
        return _b2b_row(new[0])
    if len(old) == 1 and len(new) == 1:
        m = re.match(r"^(Checksum algorithm +0x2a +)([0-9a-f]{2}) ([0-9a-f]{2})( +.*)$", old[0])
        return bool(m) and new[0] == m.group(1) + m.group(2) + "   " + m.group(4)
    if len(old) != 1 or len(new) != 2:
        return False
    m = re.match(r"^(Checksum algorithm +0x2a +)([0-9a-f]{2}) ([0-9a-f]{2})( +.*)$", old[0])
    if m:
        n = re.match(r"^Not decoded +0x2b +([0-9a-f]{2})(?: +(.*?))? *$", new[1])
        return (new[0] == m.group(1) + m.group(2) + "   " + m.group(4) and n is not None and n.group(1) == m.group(3)
                and (n.group(2) or "") == ("" if m.group(3) == "00" else _B2B_NOTICE))
    m = re.match(r"^0x2a-0x2b( +Checksum algorithm +)([0-9a-f]{2}) ([0-9a-f]{2})( *)$", old[0])    # boot -vv's byte ranges
    return bool(m) and new[0] == "0x2a-0x2a" + m.group(1) + m.group(2) + "   " + m.group(4) and bool(
        re.match(r"^0x2b-0x2b +Not decoded +%s *$" % m.group(3), new[1]))


def _rule_flag_texts(old, new):
    """2.9: the flag texts of `boot -vv` (a table cell, wrapped by the unchanged table code, or one line): the words are
    the old ones with the three texts replaced."""
    words = " ".join(old)
    if not any(a in " ".join(words.split()) for a, _b in _FLAG_TEXTS):
        return False
    words = " ".join(words.split())
    for a, b in _FLAG_TEXTS:
        words = words.replace(a, b)
    return words == " ".join(" ".join(new).split())


def _rule_chkp_version(old, new):
    """3.1: `structure chkp`'s page-header version is the byte +0x04; a reserved row shows +0x05..+0x07."""
    if len(old) != 1 or len(new) != 2:
        return False
    m = re.match(r"^(Page hdr version +0x4 +)([0-9a-f]{2}) ([0-9a-f]{2} [0-9a-f]{2} [0-9a-f]{2})( +.*)$", old[0])
    return bool(m) and new[0] == m.group(1) + m.group(2) + " " * 9 + m.group(4) and bool(
        re.match(r"^Reserved +0x5 +%s *$" % re.escape(m.group(3)), new[1]))


def _rule_ct_type(old, new):
    """8.5: the Type column of `structure containers -v` names 0x2000 "none allocated"; the rest of each row is equal."""
    if len(old) != len(new):
        return False
    rx = re.compile(r"^(  0x[0-9a-f]+ +\S+ +(0x[0-9a-f]+) +\d+ )(.*)$")
    for a, b in zip(old, new):
        ma, mb = rx.match(a), rx.match(b)
        if not (ma and mb and ma.group(1) == mb.group(1)):
            return False
        flags = int(ma.group(2), 16)
        if (ma.group(3), mb.group(3)) != ("|".join(n for f, n in _CT_OLD if flags & f) or "-",
                                          "|".join(n for f, n in _CT_NEW if flags & f) or "-"):
            return False
    return True


def _rule_verify_not_refs_test(old, new):
    """2.10: `boot --verify`'s jump, +0x0B and FSRS rows end with "(not a refs.sys test)"; nothing else changes."""
    if len(old) != len(new) or not old:
        return False
    names = ("jump_is_zero ", "reserved_0x0B_zero ", "fsrs_is_FSRS ")
    return all(a.startswith(names) and b.rstrip() == a.rstrip() + " (not a refs.sys test)" for a, b in zip(old, new))


_IMPLAUSIBLE = ("drivers' version stamp, not a volume format)",
                "drivers' version stamp, not a volume format; refs.sys 26100 refuses such a boot sector at mount, Insider "
                "builds accept minor 15)")


def _rule_implausible_text(old, new):
    """2.11: the implausible-version text names the drivers' bounds; the words are the old ones with the clause added
    (the line may wrap again)."""
    words = " ".join(" ".join(old).split())
    if _IMPLAUSIBLE[0] not in words:
        return False
    return words.replace(_IMPLAUSIBLE[0], _IMPLAUSIBLE[1]) == " ".join(" ".join(new).split())


_CHUNK = re.compile(r"^  Chunk size:  (.*?)(?: \(default\)|  \(the volume's default\))?$")


def _rule_c111_chunk(old, new):
    """C11.1 (C) (1.14.3): the chunk line keeps its value; refsanalysis 1.14.0's "(default)" after a zero chunk is gone,
    and "(the volume's default)" follows the value when the policy flags' bit 0 is set (not visible here: either is
    accepted, the value never changes)."""
    if len(old) != 1 or len(new) != 1:
        return False
    a, b = _CHUNK.match(old[0]), _CHUNK.match(new[0])
    return bool(a and b) and a.group(1) == b.group(1) and old[0] != new[0] and not new[0].endswith(" (default)")


def _rule_c111_disabled(old, new):
    """C11.1 (B) (1.14.3): a "Compression: disabled" line added (the policy flags' bit 1), nothing else."""
    return old == [] and new == ["  Compression: disabled"]


_TID_HEAD = ("  Idx Table Name                    TID     Root LCN Physical LCN    Sig Note",
             "  Idx Table Name                 TableId     Root LCN Physical LCN    Sig Note")
_ID_HEADS = (_TID_HEAD,
             ("  Idx Table Name                  TableID     Root LCN Physical LCN    Sig Translation",
              "  Idx Table Name                  TableId     Root LCN Physical LCN    Sig Translation"),
             ("  ID       Phys LCN       Flags      Row Type", "  Id       Phys LCN       Flags      Row Type"))


def _rule_115_id_headers(old, new):
    """1.15.0 (the vocabulary: `Id` is a word): three header lines change their label -- `chkp`'s `TID` is `TableId`,
    `chkp -vv`'s `TableID` is `TableId`, `containers`' `ID` is `Id`. `TableId` is one character wider than the column
    `TID` had: in `chkp`'s table the line under the header has one more dash and every row one more space before its
    id (column 33); each row's fields are the same."""
    if len(old) != len(new) or not old:
        return False
    for a, b in zip(old, new):
        if (a, b) in _ID_HEADS:
            continue
        if a == "  " + "-" * 76 and b == "  " + "-" * 77:
            continue
        if re.match(r"^  \d+ ", a) and len(a) > 33 and b == a[:33] + " " + a[33:] and a.split() == b.split():
            continue
        return False
    return True


STEP6_RULES = (_rule_selector_byte, _rule_flag_texts, _rule_chkp_version, _rule_ct_type, _rule_verify_not_refs_test,
               _rule_implausible_text, _rule_c111_chunk, _rule_c111_disabled, _rule_115_id_headers)


def _step6_accounted(want, got):
    """None when `got` is `want` with only accounted blocks changed; else the first block no rule accounts."""
    a, b = want.split("\n"), got.split("\n")
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op != "equal" and not any(rule(a[i1:i2], b[j1:j2]) for rule in STEP6_RULES):
            return (a[i1:i2], b[j1:j2])
    return None


def test_the_step6_rules_refuse_a_wrong_change():
    """The rules are not blind (a census must be able to emit its counterexample): a wrong byte, a wrong text or a wrong
    Type name is refused."""
    row = "Checksum algorithm   0x2a    02 00      0x2 (CRC64)"
    assert _rule_selector_byte([row], ["Checksum algorithm   0x2a    02         0x2 (CRC64)", "Not decoded 0x2b 00"])
    assert not _rule_selector_byte([row], ["Checksum algorithm   0x2a    02         0x2 (CRC64)", "Not decoded 0x2b 01"])
    assert _rule_selector_byte([], ["Not decoded          0x2b    00"])
    # 1.15.0: the id headers -- the label alone, and in `chkp`'s table one space before the id of each row
    row = "  0   Object ID Table               0x2      0x13c04       0x3c04   MSB+ translated"
    wide = "  0   Object ID Table                0x2      0x13c04       0x3c04   MSB+ translated"
    assert _rule_115_id_headers([_TID_HEAD[0], "  " + "-" * 76, row], [_TID_HEAD[1], "  " + "-" * 77, wide])
    assert not _rule_115_id_headers([row], [wide.replace("0x2 ", "0x3 ")])                      # another id
    assert not _rule_115_id_headers([row], [row[:20] + " " + row[20:]])                         # a space elsewhere
    assert not _rule_115_id_headers([_TID_HEAD[0]], [_TID_HEAD[1].replace("Root LCN", "Root lcn")])
    assert not _rule_115_id_headers([row], [])                                                  # a row dropped
    assert not _rule_selector_byte([], ["Not decoded          0x2b    07"])                   # a non-zero byte needs the notice
    assert not _rule_selector_byte([row.replace("02 00", "02 07")],
                                   ["Checksum algorithm   0x2a    02         0x2 (CRC64)", "Not decoded 0x2b 07"])
    assert not _rule_flag_texts(["0x4 meaning not decoded"], ["0x4 schema set"])
    assert not _rule_ct_type(["  0xd      0x28000        0x2040     160 -"], ["  0xd      0x28000        0x2040     160 all allocated"])
    assert _rule_ct_type(["  0xd      0x28000        0x2040     160 -"], ["  0xd      0x28000        0x2040     160 none allocated"])
    assert _rule_verify_not_refs_test(["fsrs_is_FSRS          OK      stored=FSRS   "], ["fsrs_is_FSRS          OK      stored=FSRS (not a refs.sys test)"])
    assert not _rule_verify_not_refs_test(["fsrs_is_FSRS          OK      stored=FSRS"], ["fsrs_is_FSRS          FAIL    stored=FSRS (not a refs.sys test)"])
    assert not _rule_implausible_text(["the boot sector declares ReFS 3.15; 3.14 is the newest"], ["something else"])
    assert _rule_c111_chunk(["  Chunk size:  0 (default)"], ["  Chunk size:  0"])
    assert _rule_c111_chunk(["  Chunk size:  64 KiB"], ["  Chunk size:  64 KiB  (the volume's default)"])
    assert not _rule_c111_chunk(["  Chunk size:  0 (default)"], ["  Chunk size:  4 KiB"])            # a value changed
    assert not _rule_c111_chunk(["  Chunk size:  64 KiB"], ["  Chunk size:  64 KiB"])                # nothing changed
    assert _rule_c111_disabled([], ["  Compression: disabled"])
    assert not _rule_c111_disabled(["  Format:      LZ4"], ["  Compression: disabled"])


def test_the_cases_cover_the_four_views():
    """Every bootstrap view, at its default and its fullest verbosity, on every sample; the archived tool is in the tree."""
    assert {(n, v) for n, v, _o in CASES} == {(n, v) for n in IMAGES for v in VIEWS}
    assert len(CASES) == 4 * 8
    assert os.path.exists(RA), RA


@pytest.mark.parametrize("name,view,opts", CASES, ids=["%s:%s%s" % (c[0], c[1], "".join(c[2])) for c in CASES])
def test_structure_view_equals_refsanalysis_1140(name, view, opts):
    img = _corpus_image(IMAGES[name])
    if img is None:
        pytest.skip("%s not in this tree" % IMAGES[name])
    ra = subprocess.run([sys.executable, "-B", RA, img, view] + opts, capture_output=True, timeout=600)
    assert ra.returncode in (0, 2), ra.stderr.decode("utf-8", "replace")[-400:]
    want = _expected(ra.stdout.decode("utf-8", "replace"))
    r = subprocess.run([sys.executable, "-B", FOREFST, img, "structure", view] + opts, capture_output=True, timeout=600)
    got = r.stdout.decode("utf-8", "replace")
    bad = _step6_accounted(want, got)
    assert bad is None, "%s %s: a change no step-6 rule accounts: %r" % (name, " ".join([view] + opts), bad)
