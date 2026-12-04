# The boot sector: the result of its byte audit (1.14.2, the second structure; 2026-11-28)

Method `../BOOTSTRAP_AUDIT_METHOD.md`; the working file with every reading, citation and the two readings compared
`WORKING.md`; the registry `../registry/vbr.tsv` (17 rows). **No record (master, register, errata, docs, tool) has been
changed**: the proposals below are for the review with the maintainer at the end of the structures.

## What was verified, and how

| Step | Done | Result |
|---|---|---|
| 1 byte map | `gen_registry.py vbr` (self-test PASS): master A.1 | 17 rows, the 512 bytes covered; a 4Kn sector's bytes 0x200-0xFFF have no row (measured, step 3) |
| 2 driver | 21 functions x 12 builds exported (`../driver_export/vbr/`); the lead (26100.9818 first; 17134, Insider 29574 each point); an independent second reading (9 questions, `../audit_vbr_second_reading/`) | every existing statement read again agrees; 3 disagreements, all the second reader's, settled by the code for the lead (2 of them for the existing records: the backup read of E122, 17134's two version bytes); the cited lines checked against the export in three runs (39, 19, 11 lines; 9 corrected before use) |
| 3 disk | `vbr_census.py` (raw: no forefst; its RED: a planted reserved byte shows), 124 ReFS volumes of the 129 images: sector 0, the last sector, the mount's read position | every row's distribution in the registry; 10 rows or parts constant on the corpus (there the disk confirms no meaning) |
| 4 predictions | the validity tests; the cluster size placing `SUPB` at LCN 0x1E; T x ss within the partition; the backup's place and content | 124/124, 124/124, 124/124; the mount's read position = the last sector 124/124; the backup equals sector 0 on 113, and the 11 others differ only where an upgrade (4) or a hand edit (7) changed sector 0 |
| 5 tool | `tool_readmap.py` with a new per-line view (`by_site`; the superblock's kept map reproduced), 6 commands on win11refstestmftecmd | the analysis commands read the driver's tested and copied set (not +0x48); four tool findings below |
| blind 10 % | rows 1 (0x03) and 6 (0x18) by a seed (`BLIND_SEED.txt`), each copy's whole sector given (`../audit_vbr_blind/`) | both agree with the registry: **disagreement 0 of 2**. One side inference of the blind reader was wrong (four volumes of equal partition size taken for one volume); it does not touch the rows |

## Proposals (current text -> proposed; the evidence; is the code path used)

New driver facts, each read twice (lead + independent) and measured where the corpus can:

1. **+0x2A is one byte.** Master A.1 row `0x2A | 2 | Checksum algorithm selector | u16`. `InitializeVcbFromBootSector`
   reads `*(byte *)(+0x2a)` (26100.9818 :61, Insider 29574 :61, 29683 :61); +0x2B has no reader or writer in the 21
   functions; +0x2B = 0 on 124 of 124. Proposed: `0x2A | 1 | Checksum algorithm selector | u8` (status kept) and a row
   `0x2B | 1 | (not decoded) | u8 | 0 on 124 of 124; no reader or writer found | NOT_TESTED`. Static + disk; used at
   every mount whose flags carry 0x40.
2. **What flag bit 1 decides.** Master A.1c bit 1: "Mount marker: set by a writable mount". Add: "with bit 0 clear, it
   turns break-on-corruption off at mount; with both clear the driver keeps its own setting; the mount that finds it
   clear sets it, and bit 0 too when the setting is on (`InitializeVcbFromBootSector`, `RefsMountVolume`: 17134,
   26100.8115 / .9818, Insider 29574)". Status kept. Static (two readings); disk: bit 1 set on 123 of 124 (clear only on
   the `refsutil fixboot` volume, flags 0x04). Used at every mount.
3. **The version ceiling on Insider.** Master A.1 "Validity": "(the version test is in RefsMountVolume, read once: major
   3 and minor <= 14, 17134: minor <= 4)". Proposed: "major 3; minor <= 14 on 26100.x, <= 15 on Insider 29574 /
   29659 / 29683, <= 4 on 17134 (read twice)". Static only (no corpus volume carries minor 15 but the hand-edited 3.15
   image); consistent with E96 (3.15 is the Insider drivers' version stamp). Used at every mount.
4. **One copy is one sector (Q38 (a)).** `RefsWriteBootSector` writes VCB+0x114 bytes, the device's sector size, at T-1
   then sector 0, and first writes zeros at the old last sector when it moved (two readings; A110's 26100.9444 reading,
   26100.9818 now). Proposed: close Q38 (a); master A.1: "each copy is one sector of the device's sector size; the
   driver tests and checksums its first +0x14 bytes".

Measured, no driver reading needed:

5. **A 4Kn sector after byte 0x200.** A row after 0x58: `0x200 | sector size - 512 (4Kn) | (not decoded) | bytes |
   outside the checksum; on the corpus's one 4Kn volume (two captures) 516 non-zero bytes at 0x200-0x60B, the same in the
   backup: UTF-16 strings of the Windows Management Infrastructure (`__MI_OPERATIONOPTIONS_*`,
   `__MI_DESTINATIONOPTIONS_DATA_LOCALE` = `en-GB`, an ActivityId) and two COM OBJREF `MEOW` signatures; who wrote them
   and why only 512 bytes were initialised: not known (the writer is not in refs.sys and was not read) | NOT_TESTED`.
   Docs (`structures/vbr.md`): one sentence, since an examiner sees these bytes in a 4Kn image: they are not part of the
   boot sector the driver checks, and on the one volume measured they hold Windows management strings, a locale among
   them (why: not known).
6. **Counts re-measured** (2026-11-28, 124 volumes; status kept): A.1b "the 16 volumes" without flag 0x40 -> 17 (12
   formatted at 3.4 / 3.7 / 3.9, 4 upgraded -- `labM_after_rebuilt` joined the corpus after E138's census --, 1
   `fixboot`); row 0x48 "93/113 ... RE-MEASURED 2026-06-18" -> "zero exactly where the flags lack 0x40 (17 of 17),
   non-zero on the other 107"; its "never modified after format or upgrade" -> "no refs.sys writer found (the 21
   boot-sector functions, 11 builds); `refsutil fixboot` zeroes it (E127)"; "Verified on all 110+ parseable disk
   images" (the checksum) -> "recomputed = stored on 124 of 124".
7. **Row 0x00.** "`00 00 00` (no x86 jump; ReFS not bootable except Insider)" reads as if an Insider volume had a
   jump: -> "`00 00 00` on 124 of 124, the Insider boot volume `winsider` included; no refs.sys reader found".

Tool findings (the ported `structure boot` view, and the reader):

8. `parse_vbr` / `volume_checksum_type` read +0x2A as a u16 where the driver reads the byte (after proposal 1): read the
   byte. Not testable on the corpus (+0x2B = 0 on 124); no output changes on it.
9. `structure boot`'s flag meanings: 0x04 "meaning not decoded" -> the schema set (master A.1c bit 2, E169, landed after
   this view's code); 0x02 "set by a writable mount" -> add proposal 2's sentence; 0x40 "reads the checksum selector"
   -> "the byte at +0x2a".
10. `structure boot --verify` lists `jump_is_zero`, `reserved_0x0B_zero`, `fsrs_is_FSRS` among its checks; refs.sys
    tests none of them (no test on those bytes in `RefsIsBootSectorOurs` or the mount): their rows should say "not a
    refs.sys test".
11. The version finding for a minor above 14 says 3.15 is a driver stamp, not a format (true); it could add that refs.sys
    26100 refuses such a boot sector at mount and Insider accepts minor 15 (proposal 3). Low priority.

Set aside (read once): 17134's mount raises a minor below 4 to 4 on a writable mount, with the 64 MiB container default
(`RefsMountVolume` 17134 :234-237; the second reader did not see it): 3.4 only, no corpus volume below 3.4. Out of scope:
the mount's clear of flag 0x10 in the volume information record (1.14.3).

## Time, for the re-estimate

19:43:22Z (the export) to 20:06:09Z, about 23 minutes of lead time with two agents in parallel (the readings 10 and
4 minutes); the tools of the superblock reused, one census script, the read map's per-line view added.
