#!/usr/bin/env python3
"""The totals of checkpoint_census.py's JSON lines: per copy, every fixed field's distribution, the predictions with
their counterexamples, the root references' verification, the bytes nothing covers, and +0x5C by the format the volume
was created at (read from the checkpoint's own native-format flag 0x080 and the boot sector's version).

    python3 checkpoint_summary.py chkp_corpus.jsonl > chkp_corpus_summary.txt
"""
import collections, json, struct, sys

rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
name = lambda r: r["image"].split("/")[-1]
u16 = lambda b, o: struct.unpack_from("<H", b, o)[0]
u32 = lambda b, o: struct.unpack_from("<I", b, o)[0]
u64 = lambda b, o: struct.unpack_from("<Q", b, o)[0]
vols = [r for r in rows if "copies" in r]
print("images %d; volumes %d; copies %d; no ReFS volume: %s" % (len(rows), len(vols), sum(len(r["copies"]) for r in vols),
                                                                sorted(name(r) for r in rows if "copies" not in r)))
C = collections.defaultdict(collections.Counter)
BAD = collections.defaultdict(list)


def test(t, ok, what):
    C[t][ok] += 1
    if not ok:
        BAD[t].append(what)


for r in vols:
    for c in r["copies"]:
        where = "%s slot %d" % (name(r), c["slot"])
        if "fixed" not in c:
            C["copy without CHKP"][c.get("sig")] += 1
            continue
        f = bytes.fromhex(c["fixed"])           # bytes 0x50..0xAB
        echo, mj, mn = u32(f, 0), u16(f, 4), u16(f, 6)
        C["+0x50 echo"]["0x%x" % echo] += 1
        C["+0x54/+0x56 version"]["%d.%d" % (mj, mn)] += 1
        C["+0x58 self-descriptor offset"]["0x%x" % c["self_off"]] += 1
        C["+0x70 oldest log record (zero)"][u64(f, 0x20) == 0] += 1
        C["+0x78 flags"]["0x%x" % c["flags"]] += 1
        C["+0x7C..+0x87 (12 bytes) zero"][f[0x2C:0x38] == b"\x00" * 12] += 1
        C["+0x88/+0x8C area"]["%s" % c["area"]] += 1
        C["+0x90 root count"][c["n"]] += 1
        C["+0x9C..+0xAB (raw)"][f[0x4C:0x5C].hex()] += 1
        native = bool(c["flags"] & 0x80)
        C["+0x5C by native-format flag 0x080 and boot-sector version"][(native, "%d.%d" % tuple(r["vbr_version"]),
                                                                        "0x%x" % c["ref_size"])] += 1
        test("selfsum", c["selfsum"], where)
        test("hdr_clock_eq_body", c["hdr_clock"] == c["vclock"], "%s: 0x%x / 0x%x" % (where, c["hdr_clock"], c["vclock"]))
        test("alloc_le_virtual", c["aclock"] <= c["vclock"], "%s: 0x%x / 0x%x" % (where, c["aclock"], c["vclock"]))
        test("version_eq_vbr", [mj, mn] == r["vbr_version"], "%s: %d.%d, boot sector %s" % (where, mj, mn, r["vbr_version"]))
        test("echo_is_version_or_0", echo in (0, mn << 16 | mj), "%s: 0x%x" % (where, echo))
        test("root_count", 4 < c["n"] <= r["cs"] // 4, "%s: %d" % (where, c["n"]))
        test("offsets_in_record", not c["offsets_bad"], "%s: %s" % (where, c["offsets_bad"]))
        test("nothing_uncovered", c["uncovered_nonzero"] == 0, "%s: %d bytes, first %s" % (
            where, c["uncovered_nonzero"], c["uncovered_first"]))
        for d in c["refs"]:
            C["root reference: verify (root, result)"][(d["i"], d["verify"].split(";")[0])] += 1
            C["root reference: padding after the digest, non-zero bytes"][d["pad_nonzero"]] += 1
            C["root reference: checksum header (hex), by root size"][("0x%x" % c["ref_size"], d["hdr"])] += 1
for k in sorted(C):
    c = C[k]
    print("\n%s: %d value(s)%s" % (k, len(c), " -- constant" if len(c) == 1 else ""))
    for v, n in sorted(c.items(), key=lambda kv: (-kv[1], str(kv[0])))[:40]:
        print("  %-80s %d" % (v, n))
print("\ncounterexamples:")
for t, b in sorted(BAD.items()):
    print("  %s: %d -- %s" % (t, len(b), b[:12]))
