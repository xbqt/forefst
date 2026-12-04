# The common page header: the result of its byte audit (1.14.2, the third structure; 2026-11-28)

Method `../BOOTSTRAP_AUDIT_METHOD.md`; the working file `WORKING.md`; the registry `../registry/page_header.tsv` (13
rows); citations `../registry/page_header.cites.tsv` (check 2: all found). **No record has been changed**: the proposals
are for the review with the maintainer.

## What was verified, and how

| Step | Done | Result |
|---|---|---|
| 1 byte map | `gen_registry.py page_header`: master A.2 | 13 rows, the 0x50 bytes covered (the writers clear exactly 0x50 bytes) |
| 2 driver | 7 functions x 12 builds (`../driver_export/page_header/`); the lead and an independent reading (8 questions) | every existing statement agrees; one point the lead had wrong first (the read path's `CheckPage` calls), corrected the same hour; no disagreement left |
| 3 disk | a new independent raw walker (`../census/rawwalk.py`: every page reached by a reference whose digest verifies; the driver's strict / second checkpoint pass) and `page_header_census.py`; 129 images | verified population: 120 volumes, 163,790 pages; relaxed population (the 4 `millionsofactions` captures, whose Container Table root no copy verifies): 1,696 pages |
| 4 predictions | the slots = the reference's; +0x0C = the volume signature; +0x10 <= the checkpoint clock; +0x48 = the object's OID; the roots' table ids = A.4b | all hold, 0 counterexamples in both populations |
| 5 tool | `tool_readmap.py`, extended to follow pages assembled from cluster reads (its kept maps reproduced), 6 commands, 6 headers on win11refstestmftecmd | the tool reads +0x00, +0x20..+0x3F, and in `integrity` +0x0C / +0x10; two findings below |
| blind 10 % | rows 5 (+0x10) and 8 (+0x28) by a seed (`BLIND_SEED.txt`), each header whole with its reference and the checkpoint's first 0x70 bytes (`../audit_page_header_blind/`) | both agree with the registry: **disagreement 0 of 2** (+0x10 the checkpoint clock at format time, <= the checkpoint's +0x60 on 9 of 9; +0x28 slot 1 of the tuple, = the reference's on 9 of 9, 0 on the 64 KiB pages) |

## Proposals (current text -> proposed; the evidence; is the code path used)

1. **+0x04 is a byte.** Master A.2 `0x04 | 4 | Page header version | u32 | Always 0x00000002`. Written as the byte 2
   (`FormatPageHeaderInternal` 26100.9818 :39, `FormatSuperPageHeader` :26, 17134 `FormatPageHeader` :27) and tested as
   a byte (`CheckPage` 26100.9818 :60, 17134 :23 -- the u32 load is cut to its low byte; `ValidateSuperBlock`: byte
   +0x04 != 0); +0x05..+0x07 are zeroed and never written or read (two readings). Proposed: `0x04 | 1 | Page header
   version | u8 | 2` and `0x05 | 3 | Reserved | bytes | zeroed and never assigned; 0 on the same pages` (as the row
   0x09 states for its 3 bytes, status as there). Disk: u32 = 2 on 163,790 of 163,790. Used on every page read.
2. **When the driver tests the header.** Master A.2 +0x20: "Driver: `CmsBPlusTable::CheckPage` compares these 0x20 bytes
   with the page's LCN tuple (26100.9444, one reading; it runs only when a global flag is set)". Proposed: "...
   `CheckPage` tests them, with +0x00, the byte +0x04 and +0x0C, on the read path once the page's checksum verifies
   (`MakePageResident`, 17134, 26100.9818, Insider 29574); its tests are on by default: on 26100.x and Insider unless
   the registry value `RefsEnableMetadataValidation` clears bit 0 (`MsInitializeLibrary` sets it, 26100.9818
   `refs.decomp.c` :199631; `RefsUpdateDynamicRegistrySettings` :433045-433051), on 17134 always; a failure returns
   0xC0000518 (26100.x, Insider) or 0xC0000470 (17134)". Two readings. "It runs only when a global flag is set" reads
   as "off by default", which the code contradicts: an amendment of the row, not a new fact about the bytes.
3. **Counts re-measured** (status kept; for the rows' evidence, the master's dated figures stay true for their
   populations): the registry carries the 2026-11-28 census -- 163,790 pages on 120 volumes, every row's prediction
   holding; the master could cite it once, in the section's lead, rather than per row.

Tool findings (`integrity`'s page check, `_check_page`):

4. A page whose +0x0C is 0 is counted as matching the volume signature; refs.sys requires equality and the signature
   is never 0 (`CalculateVolumeSignature` gives 1 for a zero XOR): a 0 should be a mismatch. No corpus page carries 0
   (163,790 of 163,790 equal the volume's): no output changes on the corpus.
5. Byte +0x04 is not tested; refs.sys requires 2. Adding the test changes no corpus output (2 on every page).

Noted, not yet a finding: `_check_page`'s self-address test is "the four slots are consecutive", refs.sys's "they
equal the reference's"; the walk makes the driver's test. Whether `integrity`'s page list holds the reference: to read.

## Time

The walker built for this structure and the next five (its first corpus version's file time 20:02:05Z), the export of
the 7 functions 20:07:54Z (file time), to 20:53:04Z; two corpus runs (20:01-20:18Z and 20:20-20:43Z) included.
