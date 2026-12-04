# The maintainer's decisions on the 94 items (1.14.2)

Snapshot of the page's database (`decisions` collection), exported 2026-11-30T15:34:25Z (`date -u`) into `maintainer_decisions_2026-11-30/`.

- **Result:** 94 items: 93 accept, 1 later at the export; VI5 then moved to accept (answer 4 below): **94 accepted**.
- **Decided on the page by the maintainer (27):** boot-2.1, boot-2.2, boot-2.3, boot-2.4, boot-2.5, boot-2.6, boot-2.8-2.11, boot-3.1, boot-3.3, boot-4.8, boot-5.4, boot-6.3, boot-8.3, boot-8.5, boot-8.6, tables-A5, tables-A8, tables-B1, tables-B5, tables-C3, tables-O8, tables-P3, tables-R7, tables-R8, tables-R9, tables-S5, tables-SD2.
- **Recorded by Claude from the conversation of 2026-11-30 (67)**, the maintainer's words "I think i can accept the whole pack" (field `via` on each row): boot-2.7, boot-3.2, boot-3.4-3.5, boot-3.6, boot-3.7, boot-4.1, boot-4.2, boot-4.3, boot-4.4, boot-4.5, boot-4.6, boot-4.7, boot-5.1, boot-5.2, boot-5.3, boot-6.1, boot-6.2, boot-6.4, boot-6.5, boot-7.1, boot-8.1, boot-8.2, boot-8.4, boot-8.7, boot-8.8, boot-8.9, boot-9.1, tables-A1, tables-A2, tables-A3, tables-A4, tables-A6, tables-A7, tables-B2, tables-B3, tables-B4, tables-C1, tables-C2, tables-DA1, tables-LF1, tables-O1, tables-O2, tables-O3, tables-O4, tables-O5, tables-O6, tables-O7, tables-O9, tables-P1, tables-P2, tables-R1, tables-R2, tables-R3, tables-R4, tables-R5, tables-R6, tables-S1, tables-S2, tables-S3, tables-S4, tables-SD1, tables-UP1, tables-VI1, tables-VI2, tables-VI3, tables-VI4, tables-VI5. The six "to discuss" items among them (2.7, 3.2, 3.6, 4.6, 4.7, R2) were answered on their cards first (`REPLIES_TO_NOTES.md`). VI5 was first recorded "later" (its recommendation), then accepted (answer 4).

## Answers given in the conversation (2026-11-30)

1. **4.8:** in 1.14.2 under the auditor's conditions -- its test, the golden differences accounted one by one, the carve-yield check before and after; a change that fails them moves to 1.14.3.
2. **8.5's tool label** (`structure containers`: 0x2000 "none allocated"): in 1.14.2, the golden change accounted.
3. **Counts:** "keep all the details in the master and detailed pages, you also need details in information about labs, etc. But in content not directly related to the number of disk images, it is not necessary." So: the master, the register, the errata, the reports and the lab pages keep their counts; a field's description (2.7's cell) and the website give the rule; no sweep of the master's existing counts.
4. **VI5** (`summary` shows +0xB0 and +0x84): in 1.14.2 after all ("i think we could add V15 in this current release, not later"); the row set to accept (version 2). So: **94 accepted**.
5. The stray "agree" in 2.4's auditor box: cleared (deleted 2026-11-30).
6. "Continue to do high quality validation. And keep information for the auditor so he will validate before the v1.14.2 publication." -> PLAN_1.14.2 section G: the auditor's check moves before the sync (step 10).

Scope note: O9's and R8's recommendations say "in 1.14.3"; they were written before the tables moved into 1.14.2 (2026-11-29), and PLAN_1.14.2 G step 6 lists both in 1.14.2. They land in 1.14.2.

## The maintainer's notes (kept on the rows)

- **boot-2.1:** we could detect and give the information if a value is set someday?
- **boot-2.4:** did you integrate the remark from the auditor?
- **boot-2.7:** i don't want to write values correct for the corpus: '124 of 124' for example.
- **boot-3.2:** ok but again, don't write too much details only true with our corpus. keep the information about builds on the detailled github content but not the website. / Do you have updated the content after the auditor's answer?
- **boot-3.6:** seems ok but why no auditor's answer?
- **boot-4.6:** we can write that level of details in master, github but on the website (gitlab), i think we don't need to mention "11 allocators leaves' for example, we can say that we found exceptions and explain the what are the exceptions if we know them. But i don't want to write value only valid with our corpus.
- **boot-4.7:** to consolidate
- **boot-8.5:** to consolidate
- **tables-R2:** have you consolidate, deeper analysis this one? - if yes, i can accept
