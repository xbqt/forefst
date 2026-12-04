# The superblock: the result of its byte audit (1.14.2, the first structure; 2026-11-28)

Method `../BOOTSTRAP_AUDIT_METHOD.md`; the working file with every reading and citation `WORKING.md`; the registry
`../registry/superblock.tsv` (34 rows: one per byte range, six measured variants of the tail). The maintainer accepted the proposals below (PLAN_1.14.2 section E); landed
2026-11-28 (RUNNING_LOG N700): erratum E183, master A.3 (+0x7C, two rows), register FS_SUPB_006 (K266-K268),
`docs/structures/supb.md`, KNOWLEDGE_INTAKE A213; facts 3 and 4 in the registry only, fact 5 no record.

## What was verified, and how

| Step | Done | Result |
|---|---|---|
| 1 byte map | `gen_registry.py` (self-test PASS): master A.3 + D.1 at 0xD0 | two ranges had no row: 0x80-0xBF, and the cluster after the descriptor; now rows, coverage complete in each of the 6 variants (cluster size x checksum type x descriptor length) |
| 2 driver | 8 functions x 12 builds exported (`../driver_export/supb/`); two readings (the lead; an independent agent given open questions) | 10 points compared, 8 agree; the 2 disagreements were the second reader's (MoveSuperBlock writes 2 copies, not 3; a valid primary is never replaced) and the code settles both as E119 states. No existing row contradicted |
| 3 disk | `supb_census.py` (raw: no forefst), 372 copies of the 124 ReFS volumes | every row's distribution in the registry; 13 fields constant on the corpus (the disk does not confirm their meaning: the driver reading carries it) |
| 4 predictions | the header's LCN tuple, descriptor slot 0, both checkpoint references, the self-checksum recomputed | 372/372, 372/372, 372/372, 370/372 -- the 2 failures are the deliberately corrupted primaries of win11refsmini_aftercorruption*, so the census shows the counterexample it must |
| 5 tool | `tool_readmap.py` (its RED passes), 5 commands on win11refstestmftecmd | the tool reads the driver's tested set and the signature (classification only); it reads no byte the registry calls not decoded |
| blind 10 % | 3 rows by a seed (`BLIND_SEED.txt`) | first run: 2 of 3 agree, the third not placed because the input lacked +0x78 (protocol fixed in the method: the whole structure's bytes are given); re-run: 3 of 3 agree. **Disagreement rate: 0 of 3** after the input fix |

## Tool finding, fixed (patch D, `../tool/patch_1142_d.py`)

The ported `structure` views (refsanalysis 1.14.0's code) labelled SUPB+0x68 "Superblock version" and the
descriptor length by a format version. Relabelled "Generation" / "Superblock generation" and by the length's size
(104 / 48 / 72 bytes). Development-set A/B: only those lines differ (98 of 323 runs), 0 exit codes; the port test's
ACCOUNTED list; docs (changelog, migration, refsanalysis.md, internals.md).

## New facts (two readings each; for the records, after the maintainer's review)

1. **0x80-0xBF and +0x60..+0x67**: no constant-offset access in the 8 functions on the 11 builds with symbols; carried
   by the whole-cluster copies (heal, move) and covered by the self-checksum; 0 on 372 of 372 copies. -> a master row
   "0x80-0xBF: not decoded; no reader in the builds read; 0 on the corpus".
2. **The cluster after the descriptor** (to 4 KiB or 64 KiB): the same, 0 on 372 of 372. -> a master row.
3. **The descriptor's four slots** are set to the copy's LCN tuple in memory after compute and after verify; the
   stored value is not compared by the driver (it equals the copy's LCN on 372 of 372).
4. **The checksum header** (descriptor +0x20..+0x27) is written by the volume's checksum object when the digest is
   computed (`InitChecksumBlob`: flags u16 = 0, the type, data offset 8, the length) and restored as read when verified.
5. **Insider 29574 / 29659 / 29683** call `MsKmeAuthorizeSelfChecksumBlock` on the digest after a successful verify
   and fail the copy on a negative result; 17134 and 26100 do not. What it tests: not read.

## A record narrower than the evidence (no error)

Master A.3, +0x7C: "0x68 (v3.4), 0x30 (v3.14 CRC64), 0x48 (SHA-256)". The census: 0x68 on every copy of the volumes
formatted at 3.4, 3.7 and 3.9, the four upgraded to 3.14 included; 0x30 on the CRC64-class volumes formatted at 3.10 or
later; 0x48 on SHA-256. Proposed: "the page-reference size of the volume's format, kept after an upgrade: 0x68 (formats
3.4 / 3.7 / 3.9), 0x30 (CRC64 class, 3.10 or later), 0x48 (SHA-256)" -- with the counts.

## Time, for the re-estimate

17:23:40Z (the export) to 18:26:24Z: about one hour, including the shared tools built once (the registry generator,
the read map, the census pattern) and two agent readings. The next structures reuse them.
