# The reparse index rows (OIDs 0x540 / 0x541): the result of their byte audit (1.14.3 scope; 2026-11-29)

Method `../BOOTSTRAP_AUDIT_METHOD.md`; the working file `WORKING.md`; the registry `../registry/reparse_index_key.tsv`
(filled by hand: master C.8's key table has four columns). **No record has been changed**: the proposals are for the review. Reviewed with the decision report's section R
(`../decision_report/REVIEW_OF_SD_R.md`, applied here too; before: `AUDIT_REPARSE_INDEX.md.before_review`).

## What was verified, and how

| Step | Done | Result |
|---|---|---|
| 1 byte map | master C.8 "Reparse Index Table": 4 rows, 24 bytes, no gap; the value empty | complete |
| 2 driver | `../driver_export/reparse_index/` (11 functions x 12 builds); the key-rules table read from the 26100.9818 binary (`key_rules_table.py`); the lead and an independent reading (`../audit_reparse_index_second_reading/`) | agree on every point both read; the second reading adds the pair's dispatch, 17134's duplicate insert, Insider's re-key and the row counter's floor; the lead re-read the floor and the re-key and the 26100.9444 machine code (proposal 7) |
| 3 disk | `../census/reparse_index_census.py` (06:55:29-06:56:11Z), `reparse_index_order_census.py` (07:18:16-07:18:59Z), `reparse_index_dir_census.py` (07:22:31-07:23:21Z), 129 images, the dev set first | 8,126 rows (4,063 per table) on 120 volumes; every prediction holds |
| 4 predictions | +0x00 = 0x80000001; the tag's bit 31; +0x10 an Object Table OID; the value empty; 0x540 = 0x541; the rows in KEY_PAIR order; a +0x08 of 0 names the reparse directory itself | all hold: 8,126 of 8,126; 120 of 120 copies equal; 118 of 118 leaf pages in order; 269 of 269 directory rows |
| 5 tool | `tool_readmap.py`, the first and last rows of 0x540 and 0x541 on win11refstestmftecmd, `reparse --index`, `reparse`, `files --csv` (07:20:12-07:20:20Z) | each reads the whole key of 0x540's rows; none reads 0x541; one output finding (proposal 8) |
| blind 10 % | rows 0 (+0x00) and 3 (+0x10) by a seed (`BLIND_SEED.txt`), 6 rows of 2 volumes | **disagreement 0 of 2** with the readings and the censuses; both ranges disagree with the master's text (`../audit_reparse_index_blind/BLIND_REDERIVATION.md`, 07:21:52-07:32:55Z) |

## Proposals (current text -> proposed; the evidence; is the code path used)

1. **+0x00 is read as two u16** (master :1687 "Single-instance embedded-subrecord marker. (A u16/u16 split reads
   `0x0001`/`0x8000` in LE -- coincidental, not two fields.)"; register FS_REPS_RA_001 "the key_type=0x0001/key_flags=0x8000
   split is just a coincidental LE re-read of this u32"). Proposed: "written as the one u32 0x80000001 by every writer
   (17134, 26100.x, Insider); the table's comparator, key rules 9 = `CmsRulesKEY_PAIR` on every build read, reads it as two
   u16: +0x00 (1) compared first, and bit 15 of +0x02 (0x8000), which selects the binary comparison of the key's u32 words
   from +0x04 (a clear bit would select an upcased UTF-16 comparison); the other 15 bits are written 0 and never read; no
   reader returns +0x00..+0x03." Static: two readings and the blind reader (26100.9818 refs.decomp.c :45415-45420, :45425,
   :45499-45535; 17134 refs_win10.decomp.c :111838-111845 and `AddKeyRules(9, KEY_PAIR)` :115769-115773; 29574
   `global@1401fe350[9]`). Disk: +0x02 bit 15 on 8,126 of 8,126. An erratum (the parenthesis and the register's notes). For
   later, no claim here: the directory tables' file-id rows use the same form (0x80000020, `RefsFindFileId` 26100.9818
   :460399), so the per-object audit (C.0b) should test whether the "markers" 0x80000001 / 0x80000002 are key types with
   this flag.
2. **+0x08 / +0x10 are the object's file reference: for a directory its own OID and 0** (master :1689-1690: +0x08 "Small on
   disk (2..32 observed)", +0x10 "FileRef word1 = home (creation) directory OID ... ReFS files have no own OID, so this is a
   directory's OID, not a per-file OID"; docs `reparse_points.md` :23-24 the same). Proposed: "+0x08..+0x17 = the
   reparse-bearing object's 16-byte file reference (FileInternalInformation returns its packed 64-bit form,
   `RefsPackFileId`): for a file its id in its home directory and that directory's OID (E67); for a directory -- a
   junction, a directory symlink -- 0 and its own OID". Static: the 16-byte reference two readings and the blind reader
   (copied from the FCB, 26100.9818 :500181-500182); a directory's reference {0, its OID} the blind reader
   (`RefsReadUsnWorker` :420657-420662) and the disk. Disk (`../census/reparse_index_dir_census.py`, 0x540): +0x08 = 0 on
   269 of 4,063 rows, on 15 volumes (0xA0000003 161, 0xA000000C 108), and on 269 of 269 the tag's 4 bytes occur in the
   object's own row (key type 0x10) at +0x10; on 0 of the 3,794 other rows. An erratum (narrower than the evidence; E67 untouched).
3. **The row order** (master :1681 "Indexed by reparse tag + file reference"; docs :26 "Sorting by `(tag, ...)`"). Proposed:
   "in KEY_PAIR binary order: +0x00's u16, then the u32 words +0x04 (the tag), +0x08, +0x0C, +0x10, +0x14 -- each u64 low
   half first, so not a numeric u64 order above 2^32; on every corpus row the high halves are 0, and the order is (tag,
   +0x08, +0x10)". Static: two readings and the blind reader. Disk (`../census/reparse_index_order_census.py`): 118 of 118
   leaf pages with two rows or more; the byte-string order fails on 22, (tag, +0x10, +0x08) on 116. An addition.
4. **The pair: both written, 0x540 read** (master C.8 names the pair only; register FS_OTBL_RA_005 "a failover pair
   (neither copy a primary, E129)"). Add: "every insert and delete runs on 0x540 then 0x541; enumeration reads 0x540
   unless it fails, and a failed copy is rebuilt from the other when the volume allows it" (the second reading:
   `InvokeTableMethodInternal` 26100.9818 :58255-58333, `InitializeTables` :58761-58817; 17134 :60053-60075, :60638-60679;
   the lead read the pair's creation, `InitializeReparseIndexTable` :489642-489695). Disk: 0x540 = 0x541 on 120 of 120. An
   addition (one reading for the dispatch), as the Container Table's pair is read by slot.
5. **Duplicates and tag changes by build** (master :1694 "Inserted once ... An in-place tag change is rejected
   (`STATUS_IO_REPARSE_TAG_MISMATCH`), so the row is create/delete only"). Proposed: "a duplicate insert does nothing on
   17134 (0x40000000) and is deleted and inserted again on 26100 / Insider; a tag change is refused (0xC0000277) on 17134 and
   26100.8115-.9818 (not located on .9974); on Insider 29574 / 29659 / 29683 a caller that passes the expected old tag gets the old row deleted and the new one
   inserted". Static: the 26100 retry two readings (26100.9818 export :51-62); 17134's 0x40000000 the second reading
   (refs_win10.decomp.c :71203-71205); Insider's re-key: the calls read twice (29574 export :471-473), the conditions once
   (:397-475). No corpus case can show it. An erratum (Insider) and an addition.
6. **Why the 3.4 reparse index counts one row too many** (master :200 "on the v3.4 reparse-index table (OID 0x540/0x541)
   `+0x20` reads one higher than the leaf-walk (4 vs 3) on 30/34,207 tables -- a stored-vs-walked off-by-one on that one table
   type, not a field reassignment"). Add the cause: "17134's delete restores the table's row count when its old value was
   below 2 (`DeleteFromIndexInternal`, refs_win10.decomp.c :70779-70790; its undo the same): deleting a table's last row
   leaves the count at 1, and the offset stays; 26100 and Insider stop at 0 (refs.decomp.c :20326-20335)". Two readings.
   Disk: the 14 root pages one higher (the table root's census, `DECISIONS.md` 5.4) are all reparse indexes of the volumes
   formatted at 3.4 -- each exactly one higher, as the floor predicts (that each lost its last row under 17134 is the
   inference). An addition (master A.2b and C.8).
7. **The docs' "26100.9444 does not create a missing one" is a decompiler artifact** (docs `reparse_points.md` :63, website
   copy :71: "26100.9444 does not create a missing one; 17134 and Insider 29574 create it at mount when a mount condition
   holds"). The 26100.8115-.9818 decompilations show a literal 0 for `InitializeReparseIndexTable`'s create argument; the
   machine code passes a computed byte: 26100.9818 `mov r8b, bl` before the call at 0x140290069, bl = ([rsp+0xbc] >> 2) &
   r13b (the second reading); 26100.9444 the same at 0x14028daf2 / 0x14028dafb, bl from [rsp+0xd4] = ([rsp+0xb4] >> 2) & dil
   (0x14028d6aa-0x14028d6b9, read by the lead with r2); r13b and dil are the constant 1 (`lea r13d, [r14+1]` / `lea edi,
   [r14+1]` after `xor r14d, r14d`; the review, read again by the lead). Proposed: "every build read creates the missing
   pair at mount when bit 2 of the mount's flags is set: 17134, 26100.9444 / .9818 / .9974, Insider 29574". Two
   readings (different builds). Docs only (the master does not carry the claim).
8. **Tool** (no corpus output change for (b)): (a) `reparse --index -v` prints "ObjectRef=(none)" for a directory's row
   (`_object_ref` gives '' for an ordinal 0, forefst.py :11075-11077), where `files` prints the same directory as
   `0x64e3:0x0` -- 269 rows on 15 volumes (winsider 78, measured 07:23:52Z); proposed: print `OID:0x0` as `files` does, and
   the same in the JSON's `ObjectRef` (printed null today); a directory row's JSON `HomeOID` / `FileID` (today its own OID
   and "0x0") as `files` gives them (empty), the comment at :21251-21253 corrected (a golden change on those rows, to account). (b) the tool reads 0x540 only
   (`_parse_reparse_index` :21241, the directory walk :10414, `fastsummary` :11922-11927): read 0x541 when 0x540 cannot be
   read, as the driver does.
9. **Counts** (status kept): 8,126 rows (4,063 per table) on 120 volumes; tags 0xA000000C 7,632, 0xA0000003 322, 0x8000001B
   144, 0xA000001D 16, 0x80000024 6, 0x80000023 / 0x80000025 / 0x80000026 2 each; FS_OTBL_RA_005's "117/117" -> 0x540 =
   0x541 on 120 of 120 (also master :2397, docs `attributes/REPARSE.md` :63); the master's "(2..32 observed)" -> 0 on 0x540's
   269 directory rows (538 of the pair's 8,126), below 0x10000 on all 8,126.

Not proposed: refsanalysis `summary` "Symlinks" counts the 0xA000000C rows of 0x540 (refsanalysis.py :656-660) -- one per
object, Windows symlinks only (not 0xA000001D); a label question for refsanalysis, which `structure` replaces.

## Time

The census 06:55:29-06:56:11Z; the export 07:13:44Z; the dev set 07:17:52-07:17:56Z; the order census
07:18:16-07:18:59Z; the read map 07:20:12-07:20:20Z; the blind input 07:21:11Z, the blind reading 07:21:52-07:32:55Z; the
directory census 07:22:31-07:23:21Z; the second reading 07:17:28Z to 07:44:52Z (the file's last write; its own End line, 07:49:30Z, is later than that write and is not a clock reading); the lead's checks of the floor, the re-key and the 26100.9444 code between the clock reads 07:45:02Z and 07:48:16Z; to 07:48:16Z.
