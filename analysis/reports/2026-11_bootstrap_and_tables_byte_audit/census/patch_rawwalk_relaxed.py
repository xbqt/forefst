#!/usr/bin/env python3
"""rawwalk.py, second population (2026-11-28): where no checkpoint copy's roots 7 / 8 verify (the driver's relaxed second
pass, master A.4), `Volume(path, relaxed=True)` reads the Container Table's root page by its LCN slots without its digest
-- the root page only; every reference below it, and every other root, is verified as before -- and marks every page
under it `relaxed`. The default (relaxed=False) is unchanged. Exact replacements, asserted once each.
    python3 patch_rawwalk_relaxed.py
"""
P = "analysis/reports/v1.14.2/census/rawwalk.py"
s = open(P, encoding="utf-8").read()
REPS = [
('''class Page:
    __slots__ = ("data", "slots", "plcns", "ref_type", "root", "level", "parent")

    def __init__(self, data, slots, plcns, ref_type, root, level, parent):
        self.data, self.slots, self.plcns, self.ref_type = data, slots, plcns, ref_type
        self.root, self.level, self.parent = root, level, parent
''',
'''class Page:
    __slots__ = ("data", "slots", "plcns", "ref_type", "root", "level", "parent", "relaxed")

    def __init__(self, data, slots, plcns, ref_type, root, level, parent, relaxed=False):
        self.data, self.slots, self.plcns, self.ref_type = data, slots, plcns, ref_type
        self.root, self.level, self.parent, self.relaxed = root, level, parent, relaxed
'''),
('''    def __init__(self, path, partition=None):
        self.path = path
''',
'''    def __init__(self, path, partition=None, relaxed=False):
        self.path = path
        self.relaxed = relaxed        # read the Container Table's root unverified when no copy's root 7 / 8 verifies
        self.relaxed_used = False
'''),
('''    def read_ref(self, ref, physical, where):
        """The page a reference addresses, if its digest verifies: (Page data, slots, plcns) or None (counted)."""''',
'''    def read_ref(self, ref, physical, where, verify=True):
        """The page a reference addresses, if its digest verifies: (Page data, slots, plcns) or None (counted).
        verify=False (the relaxed pass, the Container Table's root page only): the page is read by its slots alone."""'''),
('''        data = b"".join(self.cluster(p) for p in plcns)
        calc = digest(kind, data)''',
'''        data = b"".join(self.cluster(p) for p in plcns)
        if not verify:
            return data, slots, plcns, kind
        calc = digest(kind, data)'''),
('''    def tree(self, ref, physical, root, where, seen):
        """Every page of the tree under a reference: yields Page objects (each once per walk: `seen` holds plcn tuples)."""
        stack = [(ref, 0, None, where)]
        while stack:
            r, level, parent, w = stack.pop()
            got = self.read_ref(r, physical, w)''',
'''    def tree(self, ref, physical, root, where, seen, trust_root=False):
        """Every page of the tree under a reference: yields Page objects (each once per walk: `seen` holds plcn tuples).
        trust_root: the root page is read without its digest (the relaxed pass); its pages are marked `relaxed`."""
        stack = [(ref, 0, None, where)]
        while stack:
            r, level, parent, w = stack.pop()
            got = self.read_ref(r, physical, w, verify=not (trust_root and level == 0))'''),
('''            pg = Page(data, slots, plcns, kind, root, level, parent)''',
'''            pg = Page(data, slots, plcns, kind, root, level, parent, relaxed=trust_root)'''),
('''        if not self.cpc:
            self.state = "no Container Table row read (roots 7 and 8)"
            return''',
'''        if not self.cpc and self.relaxed:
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
            return'''),
]
for a, b in REPS:
    assert s.count(a) == 1, a[:60]
    s = s.replace(a, b)
open(P, "w", encoding="utf-8").write(s)
print("written", P)
