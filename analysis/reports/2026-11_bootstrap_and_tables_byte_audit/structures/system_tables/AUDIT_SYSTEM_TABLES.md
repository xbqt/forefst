# The system tables reached through the Object Table: their byte audit (1.14.2; 2026-11-29 evening)

The maintainer moved these tables into 1.14.2 ("we could add these 2 analysis to the v1.14.2?"). Method
`../BOOTSTRAP_AUDIT_METHOD.md`. Records first: master F.4 / F.4b (the OIDs, the Volume Information key types, E129, E142,
E156, E178), E.1a (the Logfile Information Table, E121), I.1 (the Trash, E145), N (the heat table, E174), C.12 (the
security table, E181), the docs `upcase_table.md`, `trash_table.md`, `volume_info.md`, `system_oids.md`,
`security_descriptors.md`. **No record has been changed**: the proposals are for the maintainer's review
(`../decision_report/DECISIONS_TABLES.md`, sections UP, LF, TR, HE, VI, and SD's missing steps).

## The steps

| Step | Done | Result |
|---|---|---|
| 1 byte map | from the master and the docs; every byte of the Volume Information's 0x1C0-byte value mapped by the census below | the 0x520 value: the decoded fields and, for the rest, "zero on every volume" (the census) or "copied but not decoded" |
| 2 driver | the lead and an independent second reading per table: `../consolidation/second_reading_volinfo_upcase/` (Volume Information, Upcase), `../consolidation/second_reading_logfile_trash_heat_sd/` (Logfile Information, Trash, heat, security), each with its `COMPARISON.md`; the lead's lines in `../consolidation/LEAD_READINGS.md` (SD1) and in the comparisons | agree on every field both read; the frame of the Upcase loader's test corrected (the row's key, not its value); new: the 0x520 value's +0xB0 (the checksum type, written when a mount rewrites the version), +0x84's set / clear masks, the verify block's reader (`RefsScrubVerifyBlock`), the Upcase array forced to 65,536 entries on 26100 / Insider |
| 3 disk | `../census/system_tables_census.py` (`../census/system_tables/st_corpus_summary.txt`, corpus 20:20:54-20:30:42Z, 129 images, every exit 0, stderr empty; dev set first, twice: the Upcase key's frame corrected after the first run) and `../census/trash_page_census.py` (the Trash pages' free space) | below |
| 4 predictions | the pairs equal; the Upcase content one constant; the Logfile row's relations; the heat key = the value's first 16 bytes; the 0x540 row names the verify block, which holds the 0x520 value | all hold (below) |
| 5 tool | `../registry/tool_readmap.py` on a public sample: `summary` (Volume Information), `mlog --stats` (the Logfile Information row), `deleted --trash` (the Trash), `security` (the security rows) | below |
| blind 10 % | `BLIND_SEED.json` (the seed `<table>-blind-2026-11-29`, drawn before any bytes were given out): 2 fields per table; `../audit_system_tables_blind/` | 1 disagreement of 11 fields tested, decided for the records (below) |

## Step 3: the disk (the 120 verified volumes; the 4 relaxed captures the same unless said)

- **Presence and schema**: 0x7, 0x8, 0x9, 0xA, 0xD, 0x500, 0x501 on 124 of 124 (0x7 / 0x8 and 0x9 / 0xA schema 0xE090,
  0xD 0xE0D0, 0x500 / 0x501 0x150); 0x30 (0xE130) on the 108 verified volumes at 3.10 or later and the 4 relaxed
  captures, absent on the 12 at 3.4 / 3.7 / 3.9 (master N, found again).
- **The pairs hold the same rows**: 0x7 / 0x8, 0x9 / 0xA, 0x500 / 0x501 on 124 of 124 (item R9's other three pairs).
- **Upcase** (both copies): 4-byte keys 0 to n - 1 without a gap; key 0 the name "Upcase Table", key 1 the u32 65,536, keys
  2 and up the data, concatenating to 131,072 bytes with 973 non-identity entries, one SHA-256 (7412b7e1...) on 248 of 248
  copies; 387 rows on 4 KiB clusters, 27 on 64 KiB.
- **Logfile Information** (both copies): two rows on 124 of 124 -- key 0 the name "Logfile Information Table" (25 bytes),
  key 1 the 48-byte value with [1] = [0] + [2], [5] = 0, [2] >= 0x50 (master E.1a: "one row 1 per table" -- the name row
  is not in the master).
- **Trash**: no row listed on any volume (the docs); in the live root's room 4 removed rows on 4 volumes (`wininsiderrefs2t`,
  `lab314_main_step2`, `labL_5`, `labL_6`), keys {4, 0x600}, {5, 0x721}, {2, 0x70b} x2, values 1,184 / 1,336 / 1,136 bytes,
  at node +0x28 above the cursor (`trash_page_census.py`, 20:32:40-20:41:45Z) -- KNOWLEDGE_INTAKE A170 found again.
- **Heat**: 30,712 rows on the 92 verified volumes whose table is not empty (16 empty; the 4 relaxed captures 468 rows), two lengths (80 and 44 bytes); the key = the
  value's first 16 bytes on 30,712 of 30,712 (master N).
- **Volume Information** (0x500; 0x501 the same rows): three rows on 124 of 124 -- key types 0x510 (the label, 0 to 64
  bytes, UTF-16 without a terminator), 0x520 (448 bytes), 0x540 (16 bytes: the verify block at LCN 0x23, 1 cluster, on 124
  of 124). **The 0x520 value byte by byte** (124 volumes):

  | Bytes | On the corpus | The driver |
  |---|---|---|
  | +0x00..+0x7F | 0 on 124 of 124 | copied whole, no field read |
  | +0x80 / +0x81 | the volume's version (3.4, 3.7, 3.9, 3.10, 3.14; 3.14 after an upgrade; 3.14 on the hand-edited 3.15 / 6.66 captures) | rewritten at a writable mount whose version differs |
  | +0x82 / +0x83 | the version of the driver of the last writable mount: 3.4, 3.7, 3.9, 3.10 on those formats, 3.14 or 3.15 (an Insider mount) on 3.14 | `SetVolumeMounted` (0x403 / 0xE03 / 0xF03 by build) |
  | +0x84 (u32) | **0x180 on every volume formatted at 3.4, 3.7 or 3.9 and on the 4 upgraded ones; 0 on every volume formatted at 3.10 or later** | the flags word (`RefsSetClearVolumeFlag`; bit 0x4 cleared at every mount); who sets 0x80 and 0x100: not read (no 26100 caller passes them; a 3.4-3.9 format writes them) |
  | +0x86..+0x87 | 0 on 124 | the high half of the flags word +0x84 |
  | +0x88..+0x8F | 0 on 124 | not read |
  | +0x90 | the creation time | read into the VCB at mount |
  | +0x98..+0x9F | **0 on 124 of 124** | read into two VCB fields at mount; written by nothing read |
  | +0xA0 | the time of the last writable mount | written at each writable mount |
  | +0xA8..+0xAF | 0 on 124 | not read |
  | +0xB0 (u16) | **2 on exactly the 4 upgraded volumes, 0 on the other 120** | the volume's checksum type, written with +0x80 when a mount rewrites the version (an upgrade) |
  | +0xB2..+0x1BF | 0 on 124 | not read |

- **The verify block** (LCN 0x23): the 0x520 value at its head and zeros after on 124 of 124; equal to the row on 89,
  different at +0x82..+0x84 on 34 and at +0x83 alone on 1 (the docs' 89 / 35). **Why they differ** (the driver and the
  bytes): `RefsMountVolume` calls `InitializeVolumeInfoTable` (26100.9818 refs.decomp.c :429143), then
  `InitializeVerifyBlock` (:429299), which copies the value into the block, then `SetVolumeMounted` (:429345), which
  stamps +0x82 / +0x83 and clears +0x84 bit 0x4 -- so the block holds the value as the mount found it. On the 35 the
  block shows the state before: on 34 a stamp of 0 with bit 0x4 set (`000004000000` or `000084010000` at +0x82..+0x87),
  where the row holds the stamp and the bit clear; on 1 the previous driver's stamp (3.9 in the block, 3.15 in the row:
  the 3.9 volume after the Insider mount that upgraded it; bit 0x4 clear in both). No row carries bit 0x4 (124 of 124: +0x84
  is 0 or 0x180), and every block that differs in +0x84 does (34 of 34): **bit 0x4 is set until the first writable
  mount after format, which clears it** (set by the format, outside refs.sys: inference from the block, not read). So a
  block that differs from the row marks a volume whose last writable mount was the first by its driver.

## Step 5: the tool (`readmap/`, the dev tool on `win11refstestmftecmd`, 20:43:12-20:43:20Z; `../registry/tool_readmap.py`)

`summary` reads the Volume Information's 0x500 page (the 0x520 value whole, page +0x178..+0x337, and the 0x540 row), the
Logfile Information pages (both copies), the Upcase pages of both copies (each row's header: the pair check), the Trash
and security pages; `mlog --stats` the Logfile Information rows; `deleted --trash` the Trash page; `security` the security
rows. Neither 0x501 nor the heat table is read. Of the 0x520 value the tool decodes +0x80..+0x83, +0x90 and +0xA0 (dev
forefst.py :12084-12102); it does not read +0x84 (the flags) or +0xB0 (the checksum type written at an upgrade) -- an
optional tool item (VI5). No finding against the registry: every field the tool reads is one the records give.

## The blind 10 % (`../audit_system_tables_blind/`; the reader 20:42-20:56Z, sonnet, given `BLIND_INPUT.json` -- the
rows of four volumes as hex (`win11refstestmftecmd`, a public sample; `win10refsmini`; `win10to11refs4g`; `labL_5`, which
holds the Trash's removed row; `blind_input/`), with the drawn offsets -- and the decompilations, not the registry, the master or the docs)

| Table | Drawn (`BLIND_SEED.json`) | The blind reader | Against the records |
|---|---|---|---|
| Volume Information | the key's type word and +0x02..+0x07; the 0x520 value's +0x90 | the row's type (0x510 label, 0x520 the volume information, 0x540 a small row), zeros; a FILETIME read and never advanced at mount (`SetAndGetVolumeTimes` advances +0xA0), the creation time | 0 of 2 |
| Upcase | the key; key 0's value | the keys a sequence of chunk indices; **key 0's value not given** (the input held six rows, keys 0x17C-0x181: `blind_input.py` takes the first rows the walk reaches -- the input's defect, not the reader's) | 0 of 1 (1 not tested) |
| Logfile Information | the key; key 1's +0x18 | key 0 the table's name row, key 1 the log's geometry: agree; **+0x18 "the log's current begin block, +0x20 = begin + 1"**, by `MlLogGetLogInfo`'s in-memory offsets | **1 of 2**: decided for the records (control copy 0's LCN) by the driver and the disk -- `../decision_report/DECISIONS_TABLES.md` LF |
| Trash | the removed row's value; key +0x08 | a 1,136-byte record holding a file's times and its name ("labLsnap"): the file's record; key +0x08 = 0x70B, its meaning not found | 0 of 2 |
| Heat | 80-byte row +0x08; 44-byte row +0x22..+0x27 | the key's second word repeated in the value; zeros (the reader takes +0x20..+0x27 as one u64 0x128 -- the driver stores a u16 0x128 at +0x20 and zeros after, `SmsPersistedContainerMetrics` :151921, :151923-151924, the frame the master follows) | 0 of 2 |
| Security | key +0x08; value +0x00 | the constant 1, its meaning not found; value +0x00 = the key's +0x0C (the hash) | 0 of 2 |

**1 disagreement of 11 fields tested**, decided for the records; 1 field not tested (the input's defect). Per the method
(section 6) the disagreement is on the decision page (LF).

## Times

The census 20:20:54-20:30:42Z; the readings 20:00-20:16Z (second), 19:42-20:23Z (lead).
