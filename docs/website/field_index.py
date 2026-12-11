#!/usr/bin/env python3
"""
field_index.py -- the "All fields" page (content/fields.md, /fields/, in the top menu), generated at build time from
the field tables of the structure and attribute pages (docs/structures/, docs/attributes/).

Every such page the site publishes is scanned for its field tables (a markdown table whose header names an offset, a
size and a field: `| Offset | Size | Field | Description |` and the few variants listed in `classify`). Each row becomes
one line: offset, size, field, the first sentence of its description (plain text), the formats the table's heading,
caption or header states (blank when none is stated: never guessed), and a link to the row on its page; each table one
structure, under its family, with its size (as its heading or caption states it, else "size variable" or "size not
stated": never computed) and a byte strip.
There is no second hand-written source: the page says what the pages say, at every build.

  * `anchor_rows(rel, body)` gives every parsed row of a generated page a stable anchor (an empty
    `<span id="f-<table slug>-<offset>" class="fi-a">` at the start of its Field cell); build.py calls it in
    transform(). The anchor sits in the Field cell, not the Offset cell, so the byte figures' row matching (hexfig.html
    matches `<td>OFFSET</td>`) is not disturbed.
  * `render(docs, body_fn, groups)` returns (page_text, structures, skipped, notes): the content page and an account of
    every candidate table (parsed, or skipped with its reason), every row, and every value the page left out of a
    meaning (a corpus-only value, an Insider statement moved to its note, a cut meaning, a "below" turned into "on its
    page"). body_fn is build.site_body; groups build.STRUCTURE_GROUPS.
  * `write(...)` writes the page; build.py calls it after the other pages.

The page is raw HTML (goldmark `unsafe = true`) plus the shortcode `field-index-assets` (its CSS and script). It is a
page of its own, reached from the top menu ("All fields", hugo.toml); ATTRIBUTES_QUERY opens it with the Attributes
family preselected. Stdlib only, deterministic: the same docs give the same bytes
(analysis/verification/check_field_index.py renders it twice and compares).
"""
import html
import json
import os
import re

# ---------------------------------------------------------------------------------------------------------------------
# Families: the site's structure groups, the attribute pages, and the concept pages that document a structure's fields.
# Colours are in field-index.css (--fi-<key>); this order is the page's order (the maintainer's list, 2026-12-02).
FAMILIES = [
    ("bootstrap", "Bootstrap"),
    ("btree", "B+-tree"),
    ("tables", "Tables"),
    ("attributes", "Attributes"),
    ("logs", "MLog / USN"),
    ("other", "Other"),
]
FAMILY_LABEL = dict(FAMILIES)
# build.py STRUCTURE_GROUPS group name -> family
GROUP_FAMILY = {
    "Boot & bootstrap": "bootstrap",
    "B+-tree rows & pages": "btree",
    "System tables (the 13 roots)": "tables",
    "Journals & logs": "logs",
}
# c7 (round 2): only the structure and attribute pages are indexed (a concept page is not a structure)
SCAN_DIRS = ("structures", "attributes")
SCAN_FILES = ()
EXCLUDE = {"README.md"}

INDEX_REL = "fields.md"                      # where the page is written under content/ (its address: /fields/)
INDEX_URL_DEPTH = 1                          # /fields/ -> "../" reaches the site root
ATTRIBUTES_QUERY = "?fam=attributes"         # the Attributes sidebar's link: the same page, Attributes preselected

# ---------------------------------------------------------------------------------------------------------------------
# Markdown tables

_SEP = re.compile(r"^\s*\|[\s:|-]+\|\s*$")
_FENCE = re.compile(r"^\s*(```|~~~)")
_HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
_PIPE = re.compile(r"(?<!\\)\|")


def split_cells(line):
    """The cells of a table line: split on unescaped pipes, outer pipes dropped, each cell stripped. Returns the cells
    and, for each, the character index in `line` where its raw text starts (for anchor insertion)."""
    s = line.rstrip("\n")
    pipes = [m.start() for m in _PIPE.finditer(s)]
    if not pipes:
        return [], []
    # leading pipe
    if s[:pipes[0]].strip() == "":
        bounds = pipes
    else:
        bounds = [-1] + pipes
    if s[bounds[-1] + 1:].strip() != "":
        bounds = bounds + [len(s)]
    cells, starts = [], []
    for a, b in zip(bounds, bounds[1:]):
        raw = s[a + 1:b]
        lead = len(raw) - len(raw.lstrip())
        cells.append(raw.strip())
        starts.append(a + 1 + lead)
    return cells, starts


def find_tables(text):
    """Every markdown table of `text` outside code fences: dicts with the header line number (1-based), the header
    cells, the heading chain above it (list of (level, text)), the paragraph just before it (its caption, if any) and
    its rows (line number, cells)."""
    lines = text.split("\n")
    out, chain, fence = [], [], False
    i = 0
    while i < len(lines):
        ln = lines[i]
        if _FENCE.match(ln):
            fence = not fence
            i += 1
            continue
        if fence:
            i += 1
            continue
        hm = _HEADING.match(ln)
        if hm:
            lvl = len(hm.group(1))
            chain = [c for c in chain if c[0] < lvl] + [(lvl, hm.group(2).strip())]
            i += 1
            continue
        if (ln.lstrip().startswith("|") and i + 1 < len(lines) and _SEP.match(lines[i + 1])
                and (i == 0 or not lines[i - 1].lstrip().startswith("|"))):
            hdr, _ = split_cells(ln)
            rows = []
            j = i + 2
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                c, _ = split_cells(lines[j])
                rows.append((j + 1, c))
                j += 1
            out.append({"line": i + 1, "header": hdr, "chain": list(chain), "caption": _caption(lines, i),
                        "rows": rows, "end": j})
            i = j
            continue
        i += 1
    return out


def _caption(lines, i):
    """The paragraph right above a table (skipping blank lines, HTML comments and shortcode lines), joined."""
    k = i - 1
    while k >= 0 and (not lines[k].strip() or lines[k].strip().startswith(("<!--", "{{<"))):
        k -= 1
    para = []
    while k >= 0 and lines[k].strip() and not lines[k].startswith("#") and not lines[k].lstrip().startswith(("|", "```")):
        para.insert(0, lines[k].strip())
        k -= 1
    return " ".join(para)


# ---------------------------------------------------------------------------------------------------------------------
# Classification: which tables are field tables, and which columns hold what

def _hnorm(c):
    return re.sub(r"[`*_]", "", c).strip().lower()


MEANING_HEADERS = ("description", "notes", "values", "value", "meaning")


def classify(header):
    """('parse', columns) or ('skip', reason) for a table whose header names an offset; None for any other table."""
    h = [_hnorm(c) for c in header]
    if not any("offset" in c for c in h):
        return None
    off = next(i for i, c in enumerate(h) if "offset" in c)
    if off != 0:
        return ("skip", "a summary table led by another column (%s): its fields are documented in their structures' "
                        "own tables" % header[0])
    field = next((i for i, c in enumerate(h) if c == "field"), None)
    if field is None:
        if any("ntfs" in c for c in h):
            return ("skip", "a comparison with NTFS, not a ReFS field layout")
        return ("skip", "no Field column (%s)" % " | ".join(header))
    size = next((i for i, c in enumerate(h) if c == "size"), None)
    if size is None and any(c == "bytes" for c in h):
        return ("skip", "an example's bytes (a Bytes column), not a field layout: the page's byte figure shows them")
    meaning = next((i for i, c in enumerate(h) if c in MEANING_HEADERS), None)
    return ("parse", {"offset": off, "size": size, "field": field, "meaning": meaning, "ncol": len(h)})


# ---------------------------------------------------------------------------------------------------------------------
# Text: markdown cell -> plain text; first sentence; formats

_LINK_ONLY_PAREN = re.compile(
    r"\s*\(\s*(?:see\s+)?(?:(?:the\s+)?\[[^\]]+\]\([^)]*\)(?:\s*(?:,|and|or|;)\s*)?)+\s*(?:below|above)?\s*\)")
_LINK = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")


def plain(cell):
    """A markdown cell as plain text: a parenthetical that is only a link dropped, link text kept, tags, emphasis and
    code marks removed, escapes undone, whitespace collapsed."""
    t = cell.replace("\\|", "\x01")
    t = re.sub(r"<br\s*/?>", " ", t, flags=re.I)
    t = _LINK_ONLY_PAREN.sub("", t)
    t = _LINK.sub(r"\1", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = t.replace("**", "").replace("__", "")
    t = re.sub(r"(?<![\w*])\*(?=\S)(.+?)(?<=\S)\*(?![\w*])", r"\1", t)      # *emphasis*
    t = t.replace("`", "")
    t = re.sub(r"\\([\\`*_{}\[\]()#+\-.!$])", r"\1", t)
    t = t.replace("\x01", "|")
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"\s+([,;.:)])", r"\1", t)
    t = re.sub(r"\(\s+", "(", t)
    return t


_ABBR = {"e.g", "i.e", "etc", "vs", "cf", "approx", "resp", "incl", "no", "fig", "al"}


def first_sentence(t):
    """The first sentence of plain text t: up to the first '.', '!' or '?' outside parentheses that is followed by a
    space and a character that is not a lower-case letter, unless it ends an abbreviation (e.g., i.e., etc.) or a
    single letter."""
    depth = 0
    for i, ch in enumerate(t):
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth = max(0, depth - 1)
        elif ch in ".!?" and depth == 0 and t[i + 1:i + 2] == " " and t[i + 2:i + 3] and not t[i + 2].islower():
            w = re.search(r"([A-Za-z.]+)$", t[:i])
            w = w.group(1).lower() if w else ""
            if w in _ABBR or len(w) == 1:
                continue
            return t[:i + 1].strip()
    return t.strip()


MAX_MEANING = 220


def shorten(s):
    """At most MAX_MEANING characters: cut at the last '; ' that leaves 60, else at a word, and mark the cut."""
    if len(s) <= MAX_MEANING:
        return s, False
    cut = s.rfind("; ", 60, MAX_MEANING)
    if cut < 0:
        cut = s.rfind(" ", 60, MAX_MEANING)
    return s[:cut].rstrip(" ,;:—-") + " …", True


# Formats. Only an explicit statement is taken, never a clause of a sentence (a heading "... and a checkpoint's root
# references from ReFS 3.10" scopes part of its table only):
#   * a parenthetical naming a format, in the table's heading, its caption or its header: "(format 3.7 and later)",
#     "(3.7 and later)", "(v3.10+)", "(ReFS 3.14)", "(pre-v3.10)", "Offset (v3.7+)", "(the offsets hold from 3.7)";
#   * a heading that opens with a format: "Format 3.4 difference", "v3.4 -- strict separation";
#   * a caption that is a short label ending with ':' ("Key -- format 3.7 and later (24 bytes):").
_VER_RULES = [
    (re.compile(r"\bpre-v?3\.(\d{1,2})(?![\d.])"), lambda m: (None, int(m.group(1)) - 1)),
    (re.compile(r"(?<![\d.])v?3\.(\d{1,2})\s*(?:to|–|-|through)\s*v?3\.(\d{1,2})(?![\d.])"),
     lambda m: (int(m.group(1)), int(m.group(2)))),
    (re.compile(r"(?<![\d.])v?3\.(\d{1,2})\s*(?:\+|and later|or later|onwards)"), lambda m: (int(m.group(1)), None)),
    (re.compile(r"\bfrom\s+(?:ReFS\s+|format\s+|v)?3\.(\d{1,2})(?![\d.])"), lambda m: (int(m.group(1)), None)),
    (re.compile(r"(?<![\d.\w])v?3\.(\d{1,2})(?![\d.])"), lambda m: (int(m.group(1)), int(m.group(1)))),
]


def _versions(t):
    """The format ranges a short statement names, as (lo, hi) on the minor version (None: open)."""
    out, taken = [], []
    for rx, fn in _VER_RULES:
        for m in rx.finditer(t):
            if any(a < m.end() and m.start() < b for a, b in taken):
                continue
            taken.append((m.start(), m.end()))
            r = fn(m)
            if r not in out:
                out.append(r)
    return out


def formats_in(text, where):
    """The formats `text` states explicitly (see above); where = 'heading', 'caption' or 'header'."""
    t = plain(text)
    out = []
    for m in re.finditer(r"\(([^()]*)\)", t):
        inner = m.group(1)
        if re.search(r"(?:\b(?:format|ReFS|from|layout|v)\b|\bpre-v?|^|\s|\bv)3\.\d", inner) and \
                re.search(r"(?<![\d.\w])(?:pre-)?v?3\.\d{1,2}(?![\d.])", inner):
            for r in _versions(inner):
                if r not in out:
                    out.append(r)
    if where == "heading":
        m = re.match(r"^(?:[Ff]ormat\s+|ReFS\s+|v)(3\.\d{1,2}(?:\s*(?:to|–|-|and later|or later|\+)\s*(?:v?3\.\d{1,2})?)?)", t)
        if m:
            for r in _versions(m.group(1)):
                if r not in out:
                    out.append(r)
    if where == "caption":
        for m in re.finditer(r"\bformat\s+(3\.\d{1,2}(?:\s*(?:and later|or later|\+))?)", t):
            for r in _versions(m.group(1)):
                if r not in out:
                    out.append(r)
    return out


def merge_formats(fmts):
    """Drop a stated range that another stated range contains ("3.14" beside "3.7+" -> "3.7+")."""
    def inside(a, b):
        lo_a, hi_a = a
        lo_b, hi_b = b
        lo_ok = lo_b is None or (lo_a is not None and lo_a >= lo_b)
        hi_ok = hi_b is None or (hi_a is not None and hi_a <= hi_b)
        return lo_ok and hi_ok
    return [f for f in fmts if not any(g != f and inside(f, g) for g in fmts)]


def fmt_label(r):
    lo, hi = r
    if lo is None:
        return "up to 3.%d" % hi
    if hi is None:
        return "3.%d+" % lo
    if lo == hi:
        return "3.%d" % lo
    return "3.%d–3.%d" % (lo, hi)


def fmt_sortkey(r):
    lo, hi = r
    return (-(hi if hi is not None else 99), -(lo if lo is not None else 0))


# ---------------------------------------------------------------------------------------------------------------------
# Values an index cell does not carry: corpus-only values (the site rule of 2026-11-29: no count of test volumes, no
# image name, no driver build number) and Windows Insider builds (only as a separately marked note).
_CORPUS = [
    ("n_of_m", re.compile(r"(?<![\w.-])\d[\d,]*\s+of\s+(?:the\s+|all\s+|its\s+)?\d[\d,]*\b")),
    ("corpus_count", re.compile(r"(?<![\w.-])\d[\d,]*\s+(?:(?!(?:KiB|MiB|GiB|TiB|KB|MB|GB|TB|bytes?|clusters?|bits?|on|in|"
                                r"of|at|for|per|to|from|by|otherwise)\b)[\w-]+\s+){0,2}(?:volumes|images|captures)\b"
                                r"|\bcorpus'?s?\s+\d[\d,]*\b", re.I)),
    ("census_count", re.compile(r"(?<![\w.-])\d{1,3}(?:,\d{3})+\s+(?:[\w-]+\s+){0,2}(?:rows|records|files|entries|pages|"
                                r"streams|directories|names|backings|references|objects|keys|OIDs|transactions|updates|"
                                r"extents|descriptors)\b", re.I)),
    ("image_name", re.compile(r"\b(?:win1[01]\w*refs\w*|wininsider\w*|\w+\.raw)\b", re.I)),
    ("build", re.compile(r"(?<![\w.])(?:17134|22000|22621|26100|29574|29659|29683|29716)(?:\.\d{1,4})?(?![\w])")),
]
# structural constants the site's corpus-value gate allows on their pages (site_values_allow.tsv): properties of the
# structure, not counts of test volumes
_CORPUS_ALLOWED = [re.compile(r"\b65,536 entries\b"), re.compile(r"\b5,000 rows\b"),
                   re.compile(r"\b262,144 records of 4 KiB\b"), re.compile(r"\b384 of 341 bytes\b")]
_INSIDER = re.compile(r"\bInsider\b")
# 1.14.3 (P9 question 5): the pages' marked Insider note at the end of a cell
_INSIDER_NOTE = re.compile(r"(?:\*\*)?Windows Insider:(?:\*\*)?\s*(.+)$", re.S)


def _split(s, a, b, seps):
    """Spans of s[a:b] split at the separators `seps` outside parentheses (absolute positions)."""
    spans, depth, start, i = [], 0, a, a
    while i < b:
        ch = s[i]
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth = max(0, depth - 1)
        elif depth == 0:
            hit = next((sp for sp in seps if s.startswith(sp, i)), None)
            if hit:
                spans.append((start, i))
                start = i + len(hit)
                i += len(hit)
                continue
        i += 1
    spans.append((start, b))
    return spans


def _parens(s):
    spans, stack = [], []
    for i, ch in enumerate(s):
        if ch == "(":
            stack.append(i)
        elif ch == ")" and stack:
            spans.append((stack.pop(), i + 1))
    return spans


def _tidy(s):
    s = re.sub(r"\(\s*\)", "", s)
    s = re.sub(r"\s+([,;.:)])", r"\1", s)
    s = re.sub(r"\(\s+", "(", s)
    return re.sub(r"\s{2,}", " ", s).strip(" ,;")


def _unit(s, pos):
    """The smallest unit holding position pos that may be removed: an alternative (' or ', ' / ') that is not the first
    of its clause, else a clause (', ', '; ') that is not the first; returns the span to delete (the separator before
    the unit included) and the unit's text, or None when pos is in the sentence's first unit."""
    clauses = _split(s, 0, len(s), (", ", "; "))
    ci = next(k for k, c in enumerate(clauses) if c[0] <= pos <= c[1])
    alts = _split(s, clauses[ci][0], clauses[ci][1], (" or ", " / "))
    ai = next(k for k, c in enumerate(alts) if c[0] <= pos <= c[1])
    if ai > 0:
        return (alts[ai - 1][1], alts[ai][1]), s[alts[ai][0]:alts[ai][1]]
    if ci > 0:
        return (clauses[ci - 1][1], clauses[ci][1]), s[clauses[ci][0]:clauses[ci][1]]
    return None


def scrub(s):
    """(text, dropped, insider): s without its corpus-only values and with its Windows Insider statements moved out to
    the row's note. The rules, in order, for each mention (deterministic; the report lists every row they change):
      corpus value: the innermost parenthetical holding it, else its clause (not the first), else the whole text;
      Insider, inside a parenthetical P:
        a. P is a list holding the bare word "Insider" ("(Windows 11 24H2 and Insider)", "(u32, ...; Insider)"):
           that word goes (the note keeps P as written);
        b. P follows a value or says "only" ("0x40 (Insider)", "bit 5 (0x20, on ... only) = ..."): it scopes the
           value, so the smallest unit holding it goes (an alternative after ' or ' / ' / ', else a later clause);
        c. otherwise P elaborates (": on the first Insider build read: ..."): P goes;
      Insider, outside a parenthetical: the smallest unit holding it goes (an alternative, else a later clause);
      when that unit is the sentence's first, the text stays and the row is only marked."""
    dropped, insider = [], []
    for _ in range(12):
        hit = None
        for kind, rx in _CORPUS:
            for m in rx.finditer(s):
                if any(a.search(s[max(0, m.start() - 30):m.end() + 30]) for a in _CORPUS_ALLOWED):
                    continue
                hit = (kind, m)
                break
            if hit:
                break
        if not hit:
            break
        kind, m = hit
        par = [p for p in _parens(s) if p[0] <= m.start() and m.end() <= p[1]]
        if par:
            a, b = min(par, key=lambda p: p[1] - p[0])
            dropped.append((kind, s[a:b]))
            s = _tidy(s[:a] + s[b:])
            continue
        u = _unit(s, m.start())
        if u:
            (a, b), txt = u
            dropped.append((kind, txt))
            s = _tidy(s[:a] + s[b:])
        else:
            dropped.append((kind, s))
            s = ""
    marked = False
    for _ in range(8):
        m = None
        for mm in _INSIDER.finditer(s):
            m = mm
            break
        if not m:
            break
        par = [p for p in _parens(s) if p[0] <= m.start() and m.end() <= p[1]]
        if par:
            a, b = min(par, key=lambda p: p[1] - p[0])
            inner = s[a + 1:b - 1]
            parts = _split(inner, 0, len(inner), (", ", "; ", " and "))
            bare = [k for k, (x, y) in enumerate(parts) if inner[x:y].strip() == "Insider"]
            if bare and len(parts) > 1:                                              # a.
                k = bare[0]
                if k > 0:
                    cut = (parts[k - 1][1], parts[k][1])
                else:
                    cut = (parts[0][0], parts[1][0])
                insider.append(s[a:b])
                s = _tidy(s[:a + 1] + inner[:cut[0]] + inner[cut[1]:] + s[b - 1:])
                continue
            before = s[:a].rstrip()
            scoping = re.search(r"(?:0x[0-9A-Fa-f]+|\b\d+|\bbit \d+)$", before) or re.search(r"\bonly\b", inner)
            if scoping:                                                              # b.
                u = _unit(s, m.start())
                if u:
                    (x, y), txt = u
                    insider.append(txt.strip(" ,;"))
                    s = _tidy(s[:x] + s[y:])
                    continue
            insider.append(inner)                                                    # c.
            s = _tidy(s[:a] + s[b:])
            continue
        u = _unit(s, m.start())
        if u:
            (x, y), txt = u
            insider.append(txt.strip(" ,;"))
            s = _tidy(s[:x] + s[y:])
            continue
        marked = True
        break
    if marked and not insider:
        insider.append("named in this row on its page")
    return s, dropped, insider


# ---------------------------------------------------------------------------------------------------------------------
# Offsets and sizes

_TYPE_SIZE = {"u8": 1, "i8": 1, "u16": 2, "i16": 2, "u32": 4, "i32": 4, "u64": 8, "i64": 8}


def parse_offset(t):
    """(start, end_inclusive_or_None, open_ended) of an offset cell's plain text, or (None, None, False)."""
    m = re.match(r"^\+?(?:[A-Za-z_]+\s*\+\s*)?0x([0-9A-Fa-f]+)(?:\s*(?:-|–|to)\s*\+?0x([0-9A-Fa-f]+))?(\+)?", t)
    if not m:
        return None, None, False
    a = int(m.group(1), 16)
    b = int(m.group(2), 16) if m.group(2) else None
    return a, b, bool(m.group(3))


def parse_size(t):
    m = re.match(r"^(\d[\d,]*)(?:\s|$|\()", t + " ")
    if m:
        return int(m.group(1).replace(",", ""))
    return _TYPE_SIZE.get(t.strip().lower())


def slug(s, n=40):
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return s[:n].rstrip("-") or "x"


def heading_ids(text):
    """Heading id per heading line, in order, as the site's Markdown renderer forms them (GitHub style; the same rule
    as docs/check_links.py heading_ids): returns [(line_no, level, text, id)]."""
    out, seen, fence = [], {}, False
    for n, line in enumerate(text.split("\n"), 1):
        if _FENCE.match(line):
            fence = not fence
            continue
        m = None if fence else _HEADING.match(line)
        if not m:
            continue
        t = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", m.group(2))
        t = re.sub(r"<[^>]+>", "", t).strip().lower()
        base = "".join(c for c in t if c.isalnum() or c in " -_").replace(" ", "-")
        k = seen.get(base, 0)
        seen[base] = k + 1
        out.append((n, len(m.group(1)), m.group(2), base if k == 0 else "%s-%d" % (base, k)))
    return out


# ---------------------------------------------------------------------------------------------------------------------
# One page

_GENERIC_PART = re.compile(r"^(?:field layout|field layout \(\d+ bytes\))$", re.I)


def page_tables(rel, body):
    """The candidate tables of a generated page body: each with its classification, its name on the index (`part`,
    after the page title), the slug its anchors start with, and, for a parsed one, its rows (offset, size, field,
    meaning text) with each row's anchor id. Deterministic.

    Anchors (c10, the maintainer's round 2): f-<table slug>-<offset slug>, the table slug made from the table's heading
    (and, for tables sharing a heading, their caption label, their offset column's frame or their order), so renaming a
    field does not move its anchor; a row without an offset takes "row<n>"; a repeat on the page gets -2, -3..."""
    hids = heading_ids(body)
    out = []
    for t in find_tables(body):
        cls = classify(t["header"])
        if cls is None:
            continue
        rec = {"index": len(out), "line": t["line"], "header": t["header"], "chain": t["chain"],
               "caption": t["caption"], "status": cls[0], "reason": cls[1] if cls[0] == "skip" else "",
               "cols": cls[1] if cls[0] == "parse" else None, "table_rows": t["rows"], "rows": [], "bad_rows": []}
        head = [h for h in hids if h[0] < t["line"]]
        rec["heading_id"] = head[-1][3] if head else ""
        own = t["chain"][-1] if t["chain"] else None
        rec["heading"] = own[1] if own and own[0] > 1 else ""
        out.append(rec)
    parsed = [r for r in out if r["status"] == "parse"]
    for r in parsed:
        same = [x for x in parsed if x["heading"] == r["heading"]]
        lab = ""
        if len(same) > 1:
            lab = _cap_label(r["caption"]) or _header_label(r["header"])
            if not lab:
                k = same.index(r)
                lab = "%s table" % (_ORDINAL[k] if k < len(_ORDINAL) else "#%d" % (k + 1))
        part = _part_name(r["heading"])                     # shown: without its format parenthetical
        shown = "" if _GENERIC_PART.match(part) else part
        r["part"] = ((shown + " · ") if shown and lab else shown) + lab
        # the anchors' slug: the heading as written (its format parenthetical kept, so two format variants of one
        # table differ), then the label
        hs = slug(_part_name(r["heading"], keep_formats=True), 40) if r["heading"] else ""
        ls = slug(lab, 20) if lab else ""
        r["slug"] = "-".join(x for x in (hs, ls) if x) or "fields"
    used = {}
    for r in parsed:
        cols = r["cols"]
        for i, (ln, cells) in enumerate(r["table_rows"]):
            if all(not c.strip() for c in cells):
                continue
            if len(cells) != cols["ncol"]:
                r["bad_rows"].append((ln, "%d cells, the header has %d" % (len(cells), cols["ncol"])))
                continue
            off_t = plain(cells[cols["offset"]])
            size_t = plain(cells[cols["size"]]) if cols["size"] is not None else ""
            mean_raw = cells[cols["meaning"]] if cols["meaning"] is not None else ""
            field_t = plain(cells[cols["field"]])
            if cols["meaning"] is None and " — " in field_t:
                field_t, mean_t = field_t.split(" — ", 1)
            else:
                mean_t = plain(mean_raw)
            if not field_t:
                r["bad_rows"].append((ln, "an empty Field cell"))
                continue
            osl = slug(off_t, 24) if re.search(r"[0-9A-Za-z]", off_t) else "row%d" % (i + 1)
            base = "f-%s-%s" % (r["slug"], osl)
            n = used.get(base, 0) + 1
            used[base] = n
            aid = base if n == 1 else "%s-%d" % (base, n)
            r["rows"].append({"line": ln, "offset": off_t, "size": size_t, "field": field_t,
                              "meaning_full": mean_t, "anchor": aid, "field_col": cols["field"]})
    return out


def anchor_rows(rel, body):
    """`body` with an anchor at the start of the Field cell of every parsed row (see the module docstring)."""
    lines = body.split("\n")
    for t in page_tables(rel, body):
        for r in t["rows"]:
            i = r["line"] - 1
            cells, starts = split_cells(lines[i])
            p = starts[r["field_col"]]
            lines[i] = lines[i][:p] + '<span id="%s" class="fi-a"></span>' % r["anchor"] + lines[i][p:]
    out = "\n".join(lines)
    if out != body:
        # the anchors' style (offset under the sticky top bar, the target row marked): field-index.css
        out = out.rstrip("\n") + "\n\n{{< field-index-assets >}}\n"
    return out


# ---------------------------------------------------------------------------------------------------------------------
# The whole index

def published_pages(docs):
    for d in SCAN_DIRS:
        p = os.path.join(docs, d)
        if not os.path.isdir(p):
            continue
        for fn in sorted(os.listdir(p)):
            if fn.endswith(".md") and fn not in EXCLUDE:
                yield d + "/" + fn
    for fn in SCAN_FILES:
        if os.path.isfile(os.path.join(docs, fn)):
            yield fn


def page_url(rel):
    """The site address of a docs page, relative to the index page (/structures/field_index/)."""
    d, fn = os.path.split(rel)
    name = os.path.splitext(fn)[0].lower()
    up = "../" * INDEX_URL_DEPTH
    if d == "examples":
        return up + "tools/examples/%s/" % name
    if d == "methodology":
        return up + "verification/%s/" % name
    if not d:
        return up + "%s/" % name
    return up + "%s/%s/" % (d, name)


def family_of(rel, groups):
    d, fn = os.path.split(rel)
    if d == "structures":
        for g, files in groups:
            if fn in files:
                return GROUP_FAMILY.get(g, "other")
        return GROUP_FAMILY.get(groups[-1][0], "other") if groups else "other"
    if d == "attributes":
        return "attributes"
    return "other"


def page_order(rel, groups, title):
    d, fn = os.path.split(rel)
    if d == "structures":
        for gi, (g, files) in enumerate(groups):
            if fn in files:
                return (0, gi, files.index(fn), fn)
        return (0, 98, 0, fn)
    if d == "attributes":
        return (1, 0, 0, re.sub(r"^[^0-9A-Za-z]+", "", title).lower())
    return (2, 0, 0, rel)


def _part_name(head, keep_formats=False):
    """A heading as a structure's second name: its format parenthetical dropped (the Formats column has it; kept with
    keep_formats), a leading section number dropped, and a long heading cut at its first ': ' ("48 bytes (0x30),
    CRC64: every inner ..." -> "48 bytes (0x30), CRC64")."""
    s = plain(head)
    if not keep_formats:
        s = re.sub(r"\s*\([^()]*(?<![\d.\w])(?:pre-)?v?3\.\d{1,2}(?![\d.])[^()]*\)\s*$", "", s)
    s = re.sub(r"^\d+\.\s+", "", s)
    if len(s) > 50 and ": " in s:
        s = s.split(": ", 1)[0]
    return s.strip(" —-")


def _cap_label(caption):
    """A short table caption ("Key (16 bytes):", "Value:", "**Sub-record header** (...):") as a label, else ''."""
    c = plain(caption)
    if not c.endswith(":") or len(c) > 120:
        return ""
    c = c[:-1]
    c = re.split(r"\s*[(:]|\s+—\s+|,\s", c)[0].strip()
    return c if 0 < len(c) <= 40 else ""


# an offset column named after its frame ("Payload+Offset", "Key offset", "Offset (root data)") names the table
def _header_label(header):
    h = plain(header[0])
    m = re.match(r"^(\w[\w ]*?)\s*\+\s*Offset$", h, re.I) or re.match(r"^(\w[\w ]*?)\s+offset$", h, re.I) \
        or re.match(r"^Offset\s*\(([a-z][a-z ]+)\)$", h)
    return m.group(1).lower() if m else ""


_ORDINAL = ["first", "second", "third", "fourth", "fifth", "sixth"]

# "See Version values below", "(see below)", "(the table above)": the index is not the page; it points there instead
_HERE_REF = [
    (re.compile(r"\s*\((?:see\s+)?(?:the\s+(?:table|section)\s+)?(?:below|above)\)"), " (see its page)"),
    (re.compile(r"\b([Ss]ee)\s+([^.;:()]{2,60}?)\s+(?:below|above)\b"), r"\1 \2 on its page"),
]


def meaning_text(cell_plain):
    """The index's one-line meaning: the cell's first sentence, without its final period, with a reference to 'below'
    or 'above' on the page turned into one to the page."""
    t = first_sentence(cell_plain)
    for rx, rep in _HERE_REF:
        t = rx.sub(rep, t)
    if t.endswith(".") and not t.endswith("..") and not re.search(r"\b(?:etc|e\.g|i\.e)\.$", t):
        t = t[:-1]
    return t.strip()


# c16 (round 2): a structure's size, as its heading or caption states it: "N bytes", "(N bytes)", "N-byte row / value /
# record / structure / layout / entry / area", "80 bytes (...) / 88 bytes" -> "80 or 88 bytes", "(minimum 0x38 = 56
# bytes)" -> "at least 56 bytes", "variable length". "N-byte" before another word ("12-byte wrapper", "40-byte header",
# "16-byte key", "4-byte aligned", "8-byte trailing field") names a part, not the table, and is not taken.
_SIZE_RX = re.compile(r"(?:\b(minimum|at least|up to)\s+(?:0x[0-9A-Fa-f]+\s*=\s*)?)?(?<![\w.,])"
                      r"(\d{1,3}(?:,\d{3})+|\d+)(?:(-byte)\b|\s+(bytes?)\b)")
_SIZE_NOUNS = ("row", "value", "record", "structure", "layout", "entry", "area")
CAPTION_SIZE_MAX = 160          # a caption longer than this is prose about more than the table: its sizes are not taken


# a table that covers part of a structure: "(the tail of the 116-byte form)", "(...; the head of the record, one 4K log
# block)", "(part of the 448-byte blob)" -- shown as written
_PART_RX = re.compile(r"\((?:[^()]*?;\s*)?((?:the\s+)?(?:tail|head|start|end|middle|part|rest)\s+of\s+[^();]*)[;)]")


def stated_size(text):
    """The size `text` (a heading or a caption) states for its table, or None. Besides a size: "size not decoded" in a
    parenthetical; "(the tail of the 116-byte form)" and the like (a table that covers part of a structure), kept as
    written."""
    t = plain(text)
    if re.search(r"\([^()]*\bsize not decoded\b[^()]*\)", t):
        return "size not decoded"
    m = _PART_RX.search(t)
    if m:
        return m.group(1)
    if re.search(r"\bvariable[ -](?:length|size)\b", t, re.I):
        return "size variable"
    for m in _SIZE_RX.finditer(t):
        after = t[m.end():]
        if m.group(3):                                   # "N-byte <noun>"
            nm = re.match(r"\s+([a-z]+)", after)
            if not nm or nm.group(1) not in _SIZE_NOUNS:
                continue
        elif re.search(r"\bwhose\s+$", t[:m.start()]):
            continue
        n = m.group(2)
        alt = re.match(r"\s*(?:-?\s*[a-z]+\s*)?(?:\([^)]*\))?\s*/\s*(\d[\d,]*)(?:-byte\b|\s+bytes?\b)", after)
        size = ("%s or %s bytes" % (n, alt.group(1))) if alt else ("%s bytes" % n if n != "1" else "1 byte")
        if m.group(1):
            size = ("up to " if m.group(1) == "up to" else "at least ") + size
        return size
    return None


def structure_size(rec, rows):
    """(text, how, source) for a structure: how = 'stated' (the size its heading or caption states, `source` that
    text), 'variable' ("size variable": a row has no fixed size or offset), or 'none' ("size not stated"). Never a size
    computed from the rows (the maintainer, round 3: the size, as the page states it)."""
    for src in (rec["heading"], rec["caption"] if len(plain(rec["caption"])) <= CAPTION_SIZE_MAX else ""):
        if src:
            st = stated_size(src)
            if st:
                return st, "stated", plain(src)
    for r in rows:
        a, b, open_end = parse_offset(r["offset"])
        n = parse_size(r["size"]) if r["size"] else None
        if n is None and b is not None:
            n = b - a + 1
        if a is None or n is None or open_end:
            return "size variable", "variable", ""
    return "size not stated", "none", ""


def collect(docs, body_fn, groups):
    """Every candidate table of every published structure and attribute page: (structures, skipped, notes).
    body_fn(src_path) gives a page's generated body (build.site_body); the source is read for line numbers."""
    structs, skipped, notes = [], [], {"dropped": [], "insider": [], "truncated": [], "bad_rows": [],
                                        "mismatch": [], "here_refs": []}
    pages = []
    for rel in published_pages(docs):
        src_path = os.path.join(docs, rel)
        src = open(src_path, encoding="utf-8").read()
        body = body_fn(src_path)
        h1 = re.search(r"(?m)^#\s+(.+?)\s*$", body)
        title = plain(h1.group(1)) if h1 else os.path.splitext(os.path.basename(rel))[0]
        pages.append((page_order(rel, groups, title), rel, src, body, title))
    pages.sort()
    sid_used = set()
    for _o, rel, src, body, title in pages:
        site_t = page_tables(rel, body)
        src_t = [t for t in find_tables(src) if classify(t["header"]) is not None]
        if len(src_t) != len(site_t):
            notes["mismatch"].append((rel, len(src_t), len(site_t)))
        fam = family_of(rel, groups)
        for ti, t in enumerate(site_t):
            sline = src_t[ti]["line"] if ti < len(src_t) else None
            if t["status"] == "skip":
                skipped.append({"page": rel, "line": sline, "header": " | ".join(t["header"]), "reason": t["reason"]})
                continue
            part = t["part"]
            name = title + (" — " + part if part else "")
            # formats: the nearest heading stating one, then the caption (when it is a short label) and the header
            fmts = []
            for _lvl, htxt in reversed(t["chain"]):
                f = formats_in(htxt, "heading")
                if f:
                    fmts = f
                    break
            cap = plain(t["caption"])
            if cap.endswith(":") and len(cap) <= 120:
                fmts += [f for f in formats_in(t["caption"], "caption") if f not in fmts]
            fmts += [f for f in formats_in(" ".join(t["header"]), "header") if f not in fmts]
            fmts = merge_formats(fmts)
            sid = "s-" + slug(os.path.splitext(os.path.basename(rel))[0], 30) + "-" + t["slug"]
            k, base = 2, sid
            while sid in sid_used:
                sid = "%s-%d" % (base, k)
                k += 1
            sid_used.add(sid)
            rows = []
            src_rows = src_t[ti]["rows"] if ti < len(src_t) else []
            for ri, r in enumerate(t["rows"]):
                # 1.14.3 (P9 question 5): a cell that ends with "**Windows Insider:** ..." -- the pages' marked note --
                # gives that ending as the row's Insider note, before the first sentence is taken
                _mfull, _mins = r["meaning_full"], []
                _mm = _INSIDER_NOTE.search(_mfull)
                if _mm:
                    _mfull, _mins = _mfull[:_mm.start()].rstrip(), [_mm.group(1).strip(" .;")]
                fs = meaning_text(_mfull)
                srow = src_rows[ri][0] if ri < len(src_rows) else None
                if fs != first_sentence(r["meaning_full"]).rstrip(".") and re.search(r"\b(?:below|above)\b",
                                                                                      first_sentence(r["meaning_full"])):
                    notes["here_refs"].append((rel, srow, r["field"], fs))
                text, dropped, ins = scrub(fs)
                ins = _mins + ins
                field, fdrop, fins = scrub(r["field"])
                if not field:
                    field, fins = r["field"], []
                rf = list(fmts)
                fr = formats_in(r["field"], "header")
                if fr:
                    rf = fr
                short, cut = shorten(text)
                for kind, val in dropped + fdrop:
                    notes["dropped"].append((rel, srow, r["field"], kind, val))
                for val in ins + fins:
                    notes["insider"].append((rel, srow, r["field"], val, field, text))
                if cut:
                    notes["truncated"].append((rel, srow, r["field"], len(text)))
                rows.append({"rid": "r-%s-%s" % (slug(os.path.splitext(os.path.basename(rel))[0], 30), r["anchor"][2:]),
                             "offset": r["offset"], "size": r["size"], "field": field, "meaning": short,
                             "meaning_title": text if cut else "", "insider": ins + fins, "formats": rf,
                             "anchor": r["anchor"], "src_line": srow})
            for ln, why in t["bad_rows"]:
                notes["bad_rows"].append((rel, ln, why))
            size, how, size_src = structure_size(t, t["rows"])
            structs.append({"id": sid, "page": rel, "page_title": title, "name": name, "family": fam,
                            "url": page_url(rel), "heading_id": t["heading_id"], "src_line": sline,
                            "formats": fmts, "rows": rows, "size": size, "size_how": how, "size_src": size_src})
        # two structures of one page with one name (two format variants of a table, whose headings differ only by
        # their format parenthetical): each gets its stated formats, else its order, after its name
        mine = [x for x in structs if x["page"] == rel]
        names = {}
        for x in mine:
            names.setdefault(x["name"], []).append(x)
        for twins in names.values():
            if len(twins) < 2:
                continue
            sfx = [_fmt_text(y["formats"]) for y in twins]
            if len(set(sfx)) < len(sfx) or not all(sfx):
                sfx = ["%s table" % _ORDINAL[min(k, len(_ORDINAL) - 1)] for k in range(len(twins))]
            for y, x in zip(twins, sfx):
                y["name"] = "%s (%s)" % (y["name"], x)
    return structs, skipped, notes


# ---------------------------------------------------------------------------------------------------------------------
# HTML

def e(s):
    return html.escape(s, quote=True)


_MUTED = re.compile(r"^(?:reserved|unused|zero|zeros|padding|alignment padding|not decoded)\b", re.I)
BREAK_AT = 48        # a field or gap longer than this many bytes is drawn as one broken row


def strip_html(s):
    """The byte strip of a structure: rows of 16 bytes, one cell per field spanning its bytes (its width its size),
    each row labelled with its offset. A field or a gap longer than BREAK_AT bytes keeps its first row's part and its
    last row's part and is drawn in between as one broken row naming its range. A field without a fixed offset, or one
    overlapping an earlier field, is not drawn (the note under the strip counts them)."""
    rows = s["rows"]
    items = []
    for i, r in enumerate(rows):
        a, b, open_end = parse_offset(r["offset"])
        if a is None:
            continue
        n = parse_size(r["size"]) if r["size"] else None
        if n is None and b is not None:
            n = b - a + 1
        items.append([a, n, i, open_end or n is None])
    if not items:
        return ""
    items.sort(key=lambda x: (x[0], x[2]))
    # a field of variable size ends where the next placed field starts (else it is drawn 4 bytes wide, open-ended)
    for k, it in enumerate(items):
        if it[1] is None:
            nxt = next((o[0] for o in items[k + 1:] if o[0] > it[0]), None)
            it[1] = (nxt - it[0]) if nxt is not None else 4
    unplaced = len(rows) - len(items)
    segs, cursor, overl = [], (items[0][0] // 16) * 16, 0
    for a, n, i, var in items:
        if a < cursor:
            overl += 1
            continue
        if a > cursor:
            segs.append(("gap", cursor, a - cursor, None, False))
        segs.append(("f", a, n, i, var))
        cursor = a + n
    out_rows, cur, col, alt = [], [], 0, 0
    row_off = segs[0][1]
    for kind, a, n, i, var in segs:
        r = rows[i] if i is not None else None
        if kind == "f":
            alt ^= 1
        pos, left, first = a, n, True
        while left > 0:
            if col == 16:
                out_rows.append((row_off, cur))
                cur, col, row_off = [], 0, pos
            if col == 0 and left > BREAK_AT:
                whole = left - (pos + left) % 16                 # the whole rows; the last row's part follows
                cur.append(("break", kind, a, n, r, var, first, alt))
                out_rows.append((None, cur))
                cur, col = [], 0
                pos += whole
                left -= whole
                row_off = pos
                first = False
                continue
            take = min(16 - col, left)
            cur.append(("cell", kind, pos, take, r, var, first, alt))
            col += take
            pos += take
            left -= take
            first = False
    if cur:
        out_rows.append((row_off, cur))
    # J (round 3): a field drawn with a broken row is labelled once, on its first piece, with its size and range
    # ("0x58 Unused (424 bytes, 0x58–0x1FF)"); its other pieces keep its fill and carry no text (the hover title stays)
    broken = {}
    for _ro, cells in out_rows:
        for typ, kind, pos, n, r, var, first, alt in cells:
            if typ == "break" and r:
                broken[r["rid"]] = (pos, n)

    def label(r):
        lab = '<b>%s</b>%s' % (e(_short_off(r["offset"])), e(r["field"]))
        if r["rid"] in broken:
            a, n = broken[r["rid"]]
            lab += e(" (%s byte%s, 0x%02X–0x%02X)" % (_num(n), "" if n == 1 else "s", a, a + n - 1))
        return lab

    h = ['<div class="fi-strip" aria-hidden="true">']
    for ro, cells in out_rows:
        h.append('<div class="fi-sr"><span class="fi-so">%s</span>' % ("⋮" if ro is None else "0x%02X" % ro))
        for typ, kind, pos, n, r, var, first, alt in cells:
            if typ == "break":                   # pos, n: the whole field's (or gap's) start and size
                rng = "0x%02X–0x%02X" % (pos, pos + n - 1)
                if r:
                    cls = "fi-seg fi-brk fi-a%d" % alt + (" fi-mut" if _MUTED.match(r["field"]) else "") \
                        + ("" if first else " fi-cont")
                    h.append('<a class="%s" style="grid-column:2/-1" href="#%s" tabindex="-1" title="%s">%s</a>'
                             % (cls, r["rid"], e(_tip(r)), label(r) if first else ""))
                else:
                    h.append('<span class="fi-seg fi-brk fi-gap" style="grid-column:2/-1" title="%s">%s</span>'
                             % (e(gap_label(pos, n)), e(gap_label(pos, n))))
                continue
            if kind == "gap":
                h.append('<span class="fi-seg fi-gap" style="grid-column:span %d" title="%s"></span>'
                         % (n, e(gap_label(pos, n))))
                continue
            cls = "fi-seg fi-a%d" % alt + (" fi-mut" if _MUTED.match(r["field"]) else "") + (" fi-var" if var else "") \
                + ("" if first else " fi-cont")
            lab = label(r) if first else ""
            h.append('<a class="%s" style="grid-column:span %d" href="#%s" tabindex="-1" title="%s">%s</a>'
                     % (cls, n, r["rid"], e(_tip(r)), lab))
        h.append("</div>")
    h.append("</div>")
    extra = []
    if unplaced:
        extra.append("%d field%s at a variable offset" % (unplaced, "" if unplaced == 1 else "s"))
    if overl:
        extra.append("%d field%s overlapping another" % (overl, "" if overl == 1 else "s"))
    if extra:
        h.append('<p class="fi-snote">Not drawn: %s (listed below).</p>' % ", ".join(extra))
    return "\n".join(h)


def gap_label(pos, n):
    """Bytes of a structure that no row of its table documents (round 4, the maintainer: "no row in this table";
    they go in 1.14.3, when every byte gets a row): "0x11–0x13 · 3 bytes · no row in this table"."""
    rng = ("0x%02X" % pos) if n == 1 else ("0x%02X–0x%02X" % (pos, pos + n - 1))
    return "%s · %s byte%s · no row in this table" % (rng, _num(n), "" if n == 1 else "s")


def _num(n):
    return "{:,}".format(n)


def _short_off(o):
    m = re.match(r"^\+?(?:[A-Za-z_]+\s*\+\s*)?(0x[0-9A-Fa-f]+)", o)
    return (m.group(1) if m else o) + " "


def _tip(r):
    sz = r["size"]
    t = "%s · %s" % (r["offset"], r["field"])
    if sz:
        t += " · " + (sz + (" bytes" if re.fullmatch(r"\d[\d,]*", sz) and sz != "1" else " byte" if sz == "1" else ""))
    return t


def _fmt_attr(fmts):
    return " ".join("%s-%s" % ("" if lo is None else lo, "" if hi is None else hi) for lo, hi in fmts)


def _fmt_text(fmts):
    return ", ".join(fmt_label(f) for f in sorted(fmts, key=fmt_sortkey))


NEWTAB = ' target="_blank" rel="noopener"'      # c15: a link to a structure's own page opens in a new tab

PLACEHOLDER = {"fields": "a word of a field's name or meaning, or an offset", "structures": "a word of a structure's name"}


def render_html(structs):
    fams_present = [f for f, _ in FAMILIES if any(s["family"] == f for s in structs)]
    nrows = sum(len(s["rows"]) for s in structs)
    # format choices: every bound a page states, the current format first
    vers = set()
    for s in structs:
        for r in s["rows"]:
            for lo, hi in r["formats"]:
                vers.update(v for v in (lo, hi) if v is not None)
    vers = sorted(vers, reverse=True)
    h = []
    h.append('<div class="fi" id="fi">')
    h.append('<h1 class="fi-vh">%s</h1>' % e(TITLE))
    h.append('<form class="fi-filters" role="search" aria-label="Filter the fields" hidden>')
    h.append('<div class="fi-famrow">')
    h.append('<div class="fi-fams" role="group" aria-label="Family (the number: its structures)">')
    for f in fams_present:
        n = sum(1 for s in structs if s["family"] == f)                    # c12: structures, not fields
        h.append('<button type="button" class="fi-fam fam-%s" data-fam="%s" aria-pressed="true" title="%d structure%s">'
                 '%s <span class="fi-n">%d</span></button>' % (f, f, n, "" if n == 1 else "s", e(FAMILY_LABEL[f]), n))
    h.append("</div>")
    h.append('<button type="button" id="fi-reset" class="fi-reset">Reset</button>')
    h.append("</div>")
    # round 4 (the maintainer): line 1 the Structure select alone; line 2 "Search in", the text and, at the right end,
    # Format -- all one height (field-index.css); on a phone they stack
    h.append('<div class="fi-ctl fi-ctl1">')
    h.append('<label class="fi-sel-s">Structure <select id="fi-struct"><option value="">All structures</option>')
    for f in fams_present:
        h.append('<optgroup label="%s">' % e(FAMILY_LABEL[f]))
        for s in structs:
            if s["family"] == f:
                h.append('<option value="%s">%s</option>' % (s["id"], e(s["name"])))
        h.append("</optgroup>")
    h.append("</select></label>")
    h.append("</div>")
    h.append('<div class="fi-ctl fi-ctl2">')
    # c13: the free text searches one level, the structures' names (B, round 3: the default) or the fields
    h.append('<label>Search in <select id="fi-level"><option value="structures">structure names</option>'
             '<option value="fields">fields (name, meaning, offset)</option></select></label>')
    h.append('<label class="fi-qwrap">Text <input type="search" id="fi-q" placeholder="%s" data-ph-fields="%s" '
             'data-ph-structures="%s" autocomplete="off"></label>'
             % (e(PLACEHOLDER["structures"]), e(PLACEHOLDER["fields"]), e(PLACEHOLDER["structures"])))
    h.append('<label class="fi-sel-f">Format <select id="fi-format"><option value="">Any format</option>')
    for v in vers:
        h.append('<option value="%d">3.%d</option>' % (v, v))
    h.append("</select></label>")
    h.append("</div>")
    h.append('<p class="fi-count" id="fi-count" aria-live="polite">%d fields in %d structures</p>' % (nrows, len(structs)))
    h.append("</form>")
    h.append('<table class="fi-table">')
    h.append('<thead><tr><th scope="col">Offset</th><th scope="col">Size</th><th scope="col">Field</th>'
             '<th scope="col">Meaning</th><th scope="col">Formats</th></tr></thead>')
    for s in structs:
        h.append('<tbody class="fi-s fam-%s" id="%s" data-fam="%s">' % (s["family"], s["id"], s["family"]))
        link = s["url"] + ("#" + s["heading_id"] if s["heading_id"] else "")
        fm = _fmt_text(s["formats"])
        nf = "%d field%s" % (len(s["rows"]), "" if len(s["rows"]) == 1 else "s")
        if s["size"]:                                                       # c16: its size, then its fields
            tip = {"stated": "as its page states it", "variable": "a row has no fixed size or offset",
                   "none": "its page states no size"}[s["size_how"]]
            nf = '<span title="%s">%s</span> · %s' % (e(tip), e(s["size"]), nf)
        h.append('<tr class="fi-h"><td colspan="5">')
        h.append('<div class="fi-hd"><span class="fi-chip">%s</span> <a class="fi-sname" href="%s"%s>%s</a>%s'
                 ' <span class="fi-nf">%s</span></div>'
                 % (e(FAMILY_LABEL[s["family"]]), e(link), NEWTAB, e(s["name"]),
                    (' <span class="fi-sfmt" title="The formats its page states">%s</span>' % e(fm)) if fm else "", nf))
        h.append(strip_html(s))
        h.append("</td></tr>")
        for r in s["rows"]:
            fa = _fmt_attr(r["formats"])
            h.append('<tr class="fi-r" id="%s"%s>' % (r["rid"], (' data-fmt="%s"' % fa) if fa else ""))
            h.append('<td class="fi-off"><code>%s</code></td>' % e(r["offset"]))
            h.append('<td class="fi-size">%s</td>' % e(r["size"]))
            h.append('<td class="fi-field"><a href="%s#%s"%s>%s</a></td>' % (e(s["url"]), r["anchor"], NEWTAB,
                                                                            e(r["field"])))
            mt = (' title="%s"' % e(r["meaning_title"])) if r["meaning_title"] else ""
            ins = ""
            if r["insider"]:
                ins = ('<span class="fi-ins"><span class="fi-ins-l">Windows Insider</span> %s</span>'
                       % e("; ".join(r["insider"])))
            h.append('<td class="fi-mean"%s>%s%s</td>' % (mt, e(r["meaning"]), (" " + ins) if ins else ""))
            h.append('<td class="fi-fmt">%s</td>' % e(_fmt_text(r["formats"])))
            h.append("</tr>")
        h.append("</tbody>")
    h.append("</table>")
    h.append('<p class="fi-none" id="fi-none" hidden>No field matches these filters.</p>')
    # G (round 3): the labels the tables share, each to its glossary entry (build.glossary_anchors gives the ids);
    # I (round 3): what a structure without a format means
    h.append('<p class="fi-gl">%s</p>' % " · ".join(
        '<a href="%s#%s"%s>%s</a>' % (e(glossary_url()), glossary_id(t), NEWTAB, e(t)) for t in GLOSSARY_TERMS))
    h.append('<p class="fi-gl">%s</p>' % e(FORMATS_NOTE))
    h.append("</div>")
    return "\n".join(h)


TITLE = "All fields"            # the browser tab's and the top menu's name; no visible heading or lead (round 4)

# I (round 3, the maintainer): the footnote on formats, at the bottom of the page
FORMATS_NOTE = ("A structure that shows no format is the same on every format from 3.4 to 3.14; where one of its "
                "fields differs by format, the field's description says so.")

# G (round 3): the labels many tables share, linked to their glossary entries at the bottom of the page
GLOSSARY_TERMS = ("Not decoded", "Not written", "Padding", "Reserved")


def glossary_id(term):
    """The id build.py gives a glossary term on the site (build.glossary_anchors): the bold term's text formed as a
    heading id (lower-cased; letters, digits, spaces, '-' and '_' kept; each space a '-')."""
    t = re.sub(r"<[^>]+>", "", plain(term)).strip().lower()
    return "".join(c for c in t if c.isalnum() or c in " -_").replace(" ", "-")


def glossary_url():
    return "../" * INDEX_URL_DEPTH + "glossary/"


def render(docs, body_fn, groups):
    """(page_text, structs, skipped, notes): the content page and the account of what it holds."""
    structs, skipped, notes = collect(docs, body_fn, groups)
    desc = ("Every field of the ReFS on-disk structures and attributes in one table: offset, size, name, a one-line "
            "meaning and the formats, each linked to its full description; filter by family, structure or format.")
    # a page of its own (/fields/), in the top menu right after Attributes (hugo.toml "All fields"); a link with
    # ?fam=attributes opens it with the Attributes family preselected
    fm = ['---', 'title: "%s"' % TITLE, 'sort: "00"', 'description: "%s"' % desc.replace('"', '\\"'), '---', '']
    # round 4 (the maintainer): no visible H1 and no lead sentence; the page's one heading stays for screen readers
    body = ["{{< field-index-assets \"index\" >}}", "", render_html(structs), ""]
    return "\n".join(fm) + "\n" + "\n".join(body), structs, skipped, notes


def write(content_dir, docs, body_fn, groups):
    text, structs, skipped, notes = render(docs, body_fn, groups)
    p = os.path.join(content_dir, INDEX_REL)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text)
    return len(structs), sum(len(s["rows"]) for s in structs), len(skipped)


def account(structs, skipped, notes):
    """A JSON-able account of the index (the check script and the report read it)."""
    return {
        "structures": [{"id": s["id"], "page": s["page"], "line": s["src_line"], "name": s["name"], "family": s["family"],
                        "rows": len(s["rows"]), "formats": _fmt_text(s["formats"]),
                        "size": s["size"], "size_how": s["size_how"]} for s in structs],
        "skipped": skipped,
        "notes": {k: [list(x) for x in v] for k, v in notes.items()},
    }


if __name__ == "__main__":
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import build                                                    # noqa: E402
    text, structs, skipped, notes = render(build.DOCS, build.site_body, build.STRUCTURE_GROUPS)
    if "--json" in sys.argv:
        print(json.dumps(account(structs, skipped, notes), indent=1, ensure_ascii=False))
    else:
        print("%d structures, %d rows, %d tables skipped" % (len(structs), sum(len(s["rows"]) for s in structs),
                                                             len(skipped)))
