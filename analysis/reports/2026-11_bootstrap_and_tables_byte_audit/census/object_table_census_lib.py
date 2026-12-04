"""container_map(v): the Container Table map a census needs before it reads virtual roots (as rawwalk.walk loads it);
the same function as object_table_census.py's."""
import rawwalk
u32, u64 = rawwalk.u32, rawwalk.u64


def container_map(v):
    """Load the Container Table map the virtual roots need (as rawwalk.walk does); False when no copy gives one."""
    for ri in (7, 8):
        ct = list(v.tree(v.root_refs[ri], True, ri, "root%d" % ri, {}))
        v.cmap = {}
        for pg, (k, val, fl) in v.leaf_rows(ct):
            if len(k) >= 8 and len(val) >= 0x20:
                v.cmap[u64(k, 0)] = u64(val, len(val) - 16)
                v.cpc = v.cpc or u32(val, 0x18)
        if v.cpc:
            return True
    if v.relaxed:
        ct = list(v.tree(v.root_refs[7], True, 7, "root7-relaxed", {}, trust_root=True))
        for pg, (k, val, fl) in v.leaf_rows(ct):
            if len(k) >= 8 and len(val) >= 0x20:
                v.cmap[u64(k, 0)] = u64(val, len(val) - 16)
                v.cpc = v.cpc or u32(val, 0x18)
        return bool(v.cpc)
    return False
