#!/usr/bin/env python3
"""An independent raw walker of a ReFS volume's metadata trees, for the byte audits' censuses (1.14.2, method step 3: the
bootstrap structures located from raw bytes, not through forefst's `bootstrap` / `walk_bplus`). Written from the
master's layouts (forclaude/reference/structure_reference.md A.1-A.4, B.1, B.3, C.0, D.1), not from the tool's code.
Read-only; stdlib only.

What it follows, and how each step is checked by the bytes themselves:
  boot sector (partition sector 0) -> superblock at LCN 0x1E (its self-checksum recomputed; a failing primary falls
  back to the backups N-2, N-3) -> the two checkpoints at the superblock's +0xC0 / +0xC8 (self-checksums recomputed;
  the valid copy with the strictly highest +0x60 in slot order) -> the root references (+0x90 count; the offsets at
  +0x94, or through the table +0x94 / +0x98 when flag +0x78 & 0x200) -> each root's tree; roots 7, 8 and 12 by physical
  LCN, the others through the Container Table (root 7's leaf rows: key u64 = container id, value u32 +0x18 = clusters
  per container, the physical start = u64 at value[len-16]); then every object the Object Table (root 0) lists, by
  the page reference at its value +0x20.
  A page reference is followed only when its digest verifies: the page its LCN slots address, read whole (16 KiB =
  4 clusters on 4 KiB clusters, 64 KiB = 1 cluster), checksummed with the reference's own type (+0x22: 2 CRC64, 4
  SHA-256) equals the digest at +0x28 (length +0x24). A reference that does not verify is counted (`unverified`) with
  its reason, never followed: every page the walk yields was reached by a reference that proves it.
  Inner rows (node type byte != 0): each row's value is a child page reference. Rows from the node's row-pointer array
  (thoff + u32 +0x10 .. thoff + u32 +0x20, 4-byte slots, low u16 = the row's offset from the node header).

    walk(image_path, partition_offset=None) -> Volume (see the class); pages() yields (Page, how_reached)
"""
import hashlib, struct

REFS = b"ReFS\x00\x00\x00\x00"
u16 = lambda b, o: struct.unpack_from("<H", b, o)[0]
u32 = lambda b, o: struct.unpack_from("<I", b, o)[0]
u64 = lambda b, o: struct.unpack_from("<Q", b, o)[0]


def _table(poly, width):
    t = []
    for i in range(256):
        c = i
        for _ in range(8):
            c = (c >> 1) ^ poly if c & 1 else c >> 1
        t.append(c & ((1 << width) - 1))
    return t


T32, T64 = _table(0x82F63B78, 32), _table(0x9A6C9329AC4BC9B5, 64)


def crc32c(data):
    c = 0xFFFFFFFF
    for x in data:
        c = T32[(c ^ x) & 0xFF] ^ (c >> 8)
    return c ^ 0xFFFFFFFF


def crc64(data):
    c = 0xFFFFFFFFFFFFFFFF
    for x in data:
        c = T64[(c ^ x) & 0xFF] ^ (c >> 8)
    return c ^ 0xFFFFFFFFFFFFFFFF


def digest(kind, data):
    """The digest bytes of `data` for a checksum type (1 CRC32-C, 2 CRC64, 4 SHA-256), or None for another type."""
    if kind == 1:
        return struct.pack("<I", crc32c(data))
    if kind == 2:
        return struct.pack("<Q", crc64(data))
    if kind == 4:
        return hashlib.sha256(data).digest()
    return None


def self_checksum_ok(block, desc_off, desc_len):
    """SUPB / CHKP self-checksum (master D.2): the descriptor zeroed, the whole block checksummed with the descriptor's
    type (+0x22), against its digest (+0x28, length +0x24)."""
    if desc_off + 0x28 > len(block) or desc_off + desc_len > len(block):
        return False
    d = block[desc_off:desc_off + desc_len]
    kind, n = d[0x22], u32(d, 0x24)
    stored = d[0x28:0x28 + n]
    z = bytearray(block)
    z[desc_off:desc_off + desc_len] = b"\x00" * desc_len
    calc = digest(kind, bytes(z))
    return calc is not None and calc[:n] == stored and n > 0


def find_partition(f, given=None):
    """(offset, length or None, how) -- the first partition whose first sector reads ReFS at +3."""
    def rd(o, n):
        f.seek(o)
        return f.read(n)
    if given is not None:
        return given, None, "given"
    if rd(0, 11)[3:11] == REFS:
        return 0, None, "raw volume"
    for ss in (512, 4096):
        h = rd(ss, 92)
        if h[:8] == b"EFI PART":
            lba, cnt, esz = u64(h, 0x48), u32(h, 0x50), u32(h, 0x54)
            for i in range(min(cnt, 256)):
                e = rd(lba * ss + i * esz, esz)
                if len(e) < 0x30 or e[:16] == b"\x00" * 16:
                    continue
                first, last = u64(e, 0x20), u64(e, 0x28)
                if rd(first * ss, 11)[3:11] == REFS:
                    return first * ss, (last - first + 1) * ss, "GPT entry %d" % i
            return None, None, "GPT without a ReFS partition"
    mbr = rd(0, 512)
    if mbr[510:512] == b"\x55\xaa":
        for i in range(4):
            st, cnt = u32(mbr, 0x1BE + 16 * i + 8), u32(mbr, 0x1BE + 16 * i + 12)
            if st and rd(st * 512, 11)[3:11] == REFS:
                return st * 512, cnt * 512, "MBR entry %d" % i
    return None, None, "no ReFS boot sector found"


class Page:
    __slots__ = ("data", "slots", "plcns", "ref_type", "root", "level", "parent", "relaxed")

    def __init__(self, data, slots, plcns, ref_type, root, level, parent, relaxed=False):
        self.data, self.slots, self.plcns, self.ref_type = data, slots, plcns, ref_type
        self.root, self.level, self.parent, self.relaxed = root, level, parent, relaxed


class Volume:
    def __init__(self, path, partition=None, relaxed=False):
        self.path = path
        self.relaxed = relaxed        # read the Container Table's root unverified when no copy's root 7 / 8 verifies
        self.relaxed_used = False
        self.f = open(path, "rb")
        self.ps, self.plen, self.how = find_partition(self.f, partition)
        self.state = None
        self.unverified = []          # (where, reason)
        self.notes = []
        if self.ps is None:
            self.state = self.how
            return
        b = self._rd(self.ps, 512)
        self.ss, self.spc, self.T = u32(b, 0x20), u32(b, 0x24), u64(b, 0x18)
        self.cs = self.ss * self.spc
        self.vbr = b
        self.page = 0x4000 if self.cs == 0x1000 else self.cs          # master E1: 16 KiB on 4K clusters, 64 KiB on 64K
        self.cpp = self.page // self.cs                               # clusters per page: 4 or 1
        self.N = (self.T * self.ss) // self.cs
        self.cmap = None                                              # container id -> physical start
        self.cpc = None
        self._supb()
        if self.state:
            return
        self._chkp()

    def _rd(self, off, n):
        self.f.seek(off)
        return self.f.read(n)

    def cluster(self, plcn, n=1):
        return self._rd(self.ps + plcn * self.cs, self.cs * n)

    def _supb(self):
        self.supb = None
        for slot, lcn in enumerate((0x1E, self.N - 2, self.N - 3)):
            c = self.cluster(lcn)
            if len(c) == self.cs and c[:4] == b"SUPB" and self_checksum_ok(c, u32(c, 0x78), u32(c, 0x7C)):
                self.supb, self.supb_slot, self.supb_lcn = c, slot, lcn
                break
        if self.supb is None:
            self.state = "no superblock copy passes its self-checksum"
            return
        g = self.supb[0x50:0x60]
        x = u32(g, 0) ^ u32(g, 4) ^ u32(g, 8) ^ u32(g, 12)
        self.volsig = x or 1                                          # master A.2 +0x0C
        ro = u32(self.supb, 0x70)
        self.chkp_lcns = [u64(self.supb, ro + 8 * i) for i in range(u32(self.supb, 0x74))]

    @staticmethod
    def _roots(c):
        n, flags, rsz = u32(c, 0x90), u32(c, 0x78), u32(c, 0x5C)
        if flags & 0x200:
            tbl = u32(c, 0x94)
            offs = [u32(c, tbl + 4 * i) for i in range(n)]
        else:
            offs = [u32(c, 0x94 + 4 * i) for i in range(n)]
        return offs, rsz, [c[o:o + rsz] for o in offs]

    def _chkp(self):
        """The driver's choice (master A.4, 26100.x): copies in slot order, a copy whose self-checksum fails skipped, the
        strictly higher +0x60 wins; a first, strict pass also rejects a copy whose root 7, 8 or 0xC does not verify (its
        physical page read and its digest recomputed); a second pass without that test only if no copy passes."""
        self.chkp_copies, valid = [], []
        for slot, lcn in enumerate(self.chkp_lcns):
            c = self.cluster(lcn)
            ok = len(c) == self.cs and c[:4] == b"CHKP" and self_checksum_ok(c, u32(c, 0x58), u32(c, 0x5C))
            roots_ok = None
            if ok:
                refs = self._roots(c)[2]
                held = len(self.unverified)
                roots_ok = all(self.read_ref(refs[i], True, "chkp slot %d root %d" % (slot, i)) is not None
                               for i in (0xC, 7, 8) if i < len(refs))
                del self.unverified[held:]                     # the strict pass's reads are not the walk's
                valid.append((slot, lcn, c, roots_ok))
            self.chkp_copies.append((slot, lcn, ok, u64(c, 0x60) if len(c) >= 0x68 else None, roots_ok))
        best = None
        for strict in (True, False):
            for slot, lcn, c, roots_ok in valid:
                if strict and not roots_ok:
                    continue
                if best is None or u64(c, 0x60) > u64(best[2], 0x60):
                    best = (slot, lcn, c)
            if best is not None:
                self.chkp_pass = "strict" if strict else "second (no copy's roots 7, 8, 0xC verify)"
                break
        if best is None:
            self.state = "no checkpoint copy passes its self-checksum"
            return
        self.chkp_slot, self.chkp_lcn, self.chkp = best
        self.root_offsets, self.ref_size, self.root_refs = self._roots(self.chkp)

    # --- references and pages -------------------------------------------------------------------------------------
    def plcn(self, vlcn):
        """master B.1: container = vlcn >> CPC.bit_length(); physical = start + (vlcn & (CPC - 1))."""
        if self.cmap is None:
            return None
        start = self.cmap.get(vlcn >> self.cpc.bit_length())
        return None if start is None else start + (vlcn & (self.cpc - 1))

    def read_ref(self, ref, physical, where, verify=True):
        """The page a reference addresses, if its digest verifies: (Page data, slots, plcns) or None (counted).
        verify=False (the relaxed pass, the Container Table's root page only): the page is read by its slots alone."""
        if len(ref) < 0x28:
            self.unverified.append((where, "reference shorter than 0x28"))
            return None
        slots = [u64(ref, 8 * i) for i in range(4)]
        kind, n = ref[0x22], u32(ref, 0x24)
        stored = ref[0x28:0x28 + n]
        used = slots[:self.cpp]
        if any(s == 0 for s in used) or any(s for s in slots[self.cpp:]):
            self.unverified.append((where, "LCN slots %s do not name one %d-cluster page" % (slots, self.cpp)))
            return None
        plcns = used if physical else [self.plcn(s) for s in used]
        if any(p is None or p >= self.N for p in plcns):
            self.unverified.append((where, "an LCN slot does not translate inside the volume: %s -> %s" % (used, plcns)))
            return None
        data = b"".join(self.cluster(p) for p in plcns)
        if not verify:
            return data, slots, plcns, kind
        calc = digest(kind, data)
        if calc is None:
            self.unverified.append((where, "checksum type %d not computed here" % kind))
            return None
        if n == 0 or calc[:n] != stored:
            self.unverified.append((where, "digest does not verify (type %d, length %d)%s" % (
                kind, n, "; the page reads as zeros" if not any(data) else "")))
            return None
        return data, slots, plcns, kind

    def node(self, data):
        """(thoff, node type byte, row offsets) of an MSB+ page (master A.2a)."""
        thoff = 0x50 + u32(data, 0x50)
        if thoff + 0x28 > len(data):
            return thoff, None, []
        a, e, kind = u32(data, thoff + 0x10), u32(data, thoff + 0x20), data[thoff + 0x0C]
        rows = []
        for p in range(thoff + a, min(thoff + e, len(data) - 3), 4):
            rows.append(thoff + u16(data, p))
        return thoff, kind, rows

    @staticmethod
    def row(data, off):
        """(key bytes, value bytes, flags) of a row (master C.0), or None if it does not fit."""
        if off + 0x10 > len(data):
            return None
        ko, kl, fl, vo, vl = u16(data, off + 4), u16(data, off + 6), u16(data, off + 8), u16(data, off + 0xA), u16(data, off + 0xC)
        if off + ko + kl > len(data) or off + vo + vl > len(data):
            return None
        return data[off + ko:off + ko + kl], data[off + vo:off + vo + vl], fl

    def tree(self, ref, physical, root, where, seen, trust_root=False):
        """Every page of the tree under a reference: yields Page objects (each once per walk: `seen` holds plcn tuples).
        trust_root: the root page is read without its digest (the relaxed pass); its pages are marked `relaxed`."""
        stack = [(ref, 0, None, where)]
        while stack:
            r, level, parent, w = stack.pop()
            got = self.read_ref(r, physical, w, verify=not (trust_root and level == 0))
            if got is None:
                continue
            data, slots, plcns, kind = got
            key = tuple(plcns)
            if key in seen:
                seen[key] += 1
                continue
            seen[key] = 1
            pg = Page(data, slots, plcns, kind, root, level, parent, relaxed=trust_root)
            yield pg
            if data[:4] != b"MSB+":
                self.notes.append("%s: a verified page without MSB+ at plcn %s" % (w, plcns))
                continue
            thoff, ntype, rows = self.node(data)
            if ntype:                                                  # an inner node: each row's value is a child ref
                for i, ro in enumerate(rows):
                    rr = self.row(data, ro)
                    if rr is None:
                        self.unverified.append((w + "/row%d" % i, "inner row does not fit the page"))
                        continue
                    stack.append((rr[1], level + 1, key, "%s/c%d" % (w, i)))

    def leaf_rows(self, pages):
        for pg in pages:
            if pg.data[:4] != b"MSB+":
                continue
            thoff, ntype, rows = self.node(pg.data)
            if ntype == 0:
                for ro in rows:
                    rr = self.row(pg.data, ro)
                    if rr is not None:
                        yield pg, rr

    def walk(self):
        """Yields (Page, how): the 13 roots' trees, then every object the Object Table lists. `how` = 'root N' or
        'object 0xOID'. The Container Table (root 7, physical) is walked first: the map it gives serves the rest."""
        if self.state:
            return
        seen = {}
        self.seen = seen
        self.objects = 0
        self.ct_root = None
        for ri in (7, 8):              # the Container Table, then its second copy (root 8) when root 7 does not verify
            ct = list(self.tree(self.root_refs[ri], True, ri, "root%d" % ri, seen))
            self.cmap = {}
            for pg, (k, v, fl) in self.leaf_rows(ct):
                if len(k) >= 8 and len(v) >= 0x20:
                    self.cmap[u64(k, 0)] = u64(v, len(v) - 16)
                    self.cpc = self.cpc or u32(v, 0x18)
            if self.cpc:
                self.ct_root = ri
                break
            self.notes.append("root %d gave no Container Table row" % ri)
        if not self.cpc and self.relaxed:
            ct = list(self.tree(self.root_refs[7], True, 7, "root7-relaxed", seen, trust_root=True))
            self.cmap = {}
            for pg, (k, v, fl) in self.leaf_rows(ct):
                if len(k) >= 8 and len(v) >= 0x20:
                    self.cmap[u64(k, 0)] = u64(v, len(v) - 16)
                    self.cpc = self.cpc or u32(v, 0x18)
            if self.cpc:
                self.ct_root, self.relaxed_used = 7, True
                self.notes.append("relaxed: root 7's page read without its digest")
        if not self.cpc:
            self.state = "no Container Table row read (roots 7 and 8)"
            return
        for pg in ct:
            yield pg, "root %d" % self.ct_root
        for i, r in enumerate(self.root_refs):
            if i == self.ct_root or (i == 7 and self.ct_root == 8):     # root 7 already tried (and counted) above
                continue
            for pg in self.tree(r, i in (7, 8, 12), i, "root%d" % i, seen):    # roots 7, 8, 12: physical LCNs
                yield pg, "root %d" % i
        ot = [pg for pg in self._cached_root_pages(0)]
        for pg, (k, v, fl) in self.leaf_rows(ot):
            if len(k) < 16 or len(v) < 0x48:
                continue
            oid = u64(k, 8)
            self.objects += 1
            for p in self.tree(v[0x20:], False, "0x%x" % oid, "oid0x%x" % oid, seen):
                yield p, "object 0x%x" % oid

    def _cached_root_pages(self, i):
        # root 0's pages, read again (cheap: the walk keeps no page bytes); not added to `seen`
        return list(self.tree(self.root_refs[i], False, i, "root%d-again" % i, {}))
