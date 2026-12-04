# The Security Descriptor table rows (OID 0x530): the result of their byte audit (1.14.3 scope; 2026-11-29T06:55:00Z)

Master C.12 (the key only; E181), docs `structures/security_descriptors.md` (the key and the value: a 12-byte wrapper and
a self-relative SECURITY_DESCRIPTOR). **No record has been changed**: the proposals are for the review.

| Step | Done | Result |
|---|---|---|
| 1 byte map | the master's key table (16 bytes); the value from the docs | the master has no value table |
| 2 driver | the lead, briefly: `RefsSecurityAddDescriptorToTable` (26100.9818 refs.decomp.c :460758 on) inserts the row with the 8-byte id (its halves swapped, :460778) as the key it passes and the caller's buffer as the value (E181's reading found again); the wrapper's writer (the caller) not read; no second reading | -- |
| 3 disk | `../census/security_census.py` (dev set: its first frame took the descriptor at value +0x00 -- the census's error, kept as `security_census.py.devset1` --, fixed to the docs' +0x0C); corpus 06:53:51-06:54:35Z, 129 images, `security/sd_corpus_summary.txt` | 4,349 rows on 120 volumes |
| 4 predictions | key +0x00 = the value's length (E181); the wrapper (+0x00 = key +0x0C, +0x04 = key +0x08, +0x08 = the length); the descriptor (revision 1, self-relative, owner / group SIDs and the ACLs inside the value, the ACEs inside their ACL); ids unique | **all hold on 4,349 of 4,349**; nothing after the last structure on any row; the generation (key +0x08) 1 on all (no hash collision on the corpus); SACL offset 0 with the SACL-present bit on 275 rows (a NULL SACL) |
| 5 tool / blind | not run for this table (a standard Windows structure in a wrapper the docs already give) | -- |

## Proposals

1. **The master gains the value's layout the docs already give** (master C.12 has the key only): the 12-byte wrapper (u32
   hash = key +0x0C, u32 generation = key +0x08, u32 entry size = the value's length) and the SECURITY_DESCRIPTOR at
   +0x0C; disk 4,349 of 4,349. An addition (the master follows its docs).
2. **Counts** (status kept): E181's "4,405 of 4,405 corpus rows" (key +0x00 = the value's length) -> 4,349 of 4,349 on the
   120 verified volumes (2026-11-29; the populations differ).
