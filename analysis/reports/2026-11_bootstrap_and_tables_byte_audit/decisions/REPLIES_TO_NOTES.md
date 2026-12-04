# Claude's replies to the maintainer's notes on the decision page

Written 2026-11-30 from the page's database as read at 14:56Z (`date -u`): 32 decisions, 9 of them with a note. Each
reply says what was done with the note, and where the item's text changed. The auditor's final note, which the
maintainer relayed the same day, is answered on the four items it names (4.8, VI3, 8.9, O7). `build_decisions_html.py`
shows each reply on its card. Before-copies of the files changed for these replies: `*.before_maintainer_notes`.

## Bootstrap structures (`DECISIONS.md`)

### boot-2.1
- **Reply.** Yes. Item 2.8 now includes it: the new +0x2B row of `structure boot` says so when the byte is not 0 ("not 0:
  no refs.sys build read reads or writes this byte"). No refs.sys build read touches it, so the tool reports the value
  and does not interpret it. It prints nowhere on the corpus (the byte is 0 on every volume).

### boot-2.4
- **Reply.** Yes. His round-1 remark ("the first N bytes, N the u16 at +0x14", not "+0x14 bytes") is in the proposed text:
  "checksums bytes 3 to N - 1, N the u16 at +0x14 ..., leaving out the checksum at +0x16". One thing to know: the
  "agree" in this card's auditor box was saved from your view at 14:39:05Z, 38 s before your note. It is not his. His
  verdict is the quoted round-1 one above. I can clear that row if you want.

### boot-2.7
- **Reply.** Done. The field's text now states the rule only: "`00 00 00`: no x86 jump, also on a volume an Insider
  build boots from; no refs.sys reader found". The count (124 of 124) goes to the register's disk notes. The docs cell
  (`vbr.md` :24) loses "the corpus's Insider 29574": that was a corpus value on the website.

### boot-3.2
- **Reply.** Yes to both.
  - **Your rule.** Since round 2, every item that changes a page has a "Website text" written under your rule of
    2026-11-29. Here it names no build: the builds and the lines stay in the master and the register.
  - **The auditor's answer.** His round-1 scope change is applied: the builds read are named (17134, 26100.9818,
    Insider 29574), and 26100.9444 was read again after his review. Same flag, same tests.

### boot-3.6
- **Reply.** When you wrote this (29 Nov, 16:45Z), the item was new: it was made from his own finding F10, so he had
  not yet given a verdict on it. He has since: round 2b, "agree: the proposed scope (`MSB+`, `SUPB`, `CHKP` only; a log
  block in the tests) is the fix asked for". Both his finding and his verdict are quoted on the card.

### boot-4.6
- **Reply.** Applied in round 2: the Website text has no counts and gives the rule and the known exception in words.
  Today I also removed the list of formats ("seen on 3.4, 3.9 and 3.10") from it. The formats and the counts stay in
  the master.

### boot-4.7
- **Reply.** Consolidated in rounds 2 and 3, as the auditor asked:
  - the census gives both directions, by flagged / unflagged and by page / embedded;
  - the 0 on a new root's last entry was read twice (`PushIndexRoot`);
  - the figures are split into nodes reached through listed rows and bytes in free areas.

  He agrees: round 2b, with one sentence, which was added; round 3, "as asked". Evidence: Settled. Two points stay
  open, stated in the text and not proposed: how 17134 writes a new root's entry, and why some embedded roots hold
  0xFFFF on a 3.14 volume. Neither changes the proposal.

### boot-8.5
- **Reply.** Consolidated in rounds 2 and 2b:
  - The text now rests on the auditor's stronger test: each container's clusters counted from the allocator, which
    matched on 696,446 of 696,446 rows.
  - The writers were read three times.
  - 0x0200 was tied on disk to the Container allocator's containers.

  Evidence: Settled. What stays open needs a lab (item 8.3: why root 8 lacks both bits on upgraded volumes) or is
  stated as INFERRED (what 0x0001 means beyond its writer).

  One choice is still yours: the optional tool label, "none allocated" in `structure containers`. It is correct, but
  it changes the Type column on most rows of every volume formatted at 3.7 or later. Should it go into 1.14.2 (golden
  accounted), or later?

### boot-4.8
- **Reply.** The auditor's final note: accept this only with the golden differences accounted and the carve-yield
  check, or defer it to 1.14.3. The recommendation now says exactly that: in 1.14.2 under both conditions, for (a) and
  (b); a change that fails them moves to 1.14.3. The release plan's step 6 carries the condition.

### boot-8.9
- **Reply.** The auditor's final note: the 21H2 / 22H2 statements rest on one reading each, so either add the
  reservation or get a second reading first. Done: an independent second reading of the 21H2, 22H2 and 23H2 drivers
  (`../consolidation/second_reading_older_drivers/READING.md`) agrees on every width: u64 on 21H2, u32 from 22H2.

  It also found what the first reading had left open: the line that writes the all-ones value. When a row is created
  on a volume whose counts have moved to the allocator, 21H2 writes all ones at +0x20 and +0x28 as two u64. That
  explains the all-ones +0x2C of the 3.7 volume. Evidence: Settled.

  The website sentence names Windows releases only, no build numbers. The remaining reservation (the files read are
  later updates of those releases) stays in the master and the driver register.

## Global and system tables (`DECISIONS_TABLES.md`)

### tables-R2
- **Reply.** Yes. In round 1 the auditor accepted it "as Consolidate": the directory form then rested on one blind
  reading. In round 2 I read it at its source: a directory opened by its id gets the reference {0, its id}
  (`RefsExecuteUnderOpenedDirectoryById`).
  - **Static:** the blind reader, my reading, and the second reading, which sees the case.
  - **Disk:** on 269 of 269 rows the tag is in the object's own row, and on 0 of the 3,794 others.

  Evidence: Settled. In his final note the auditor says he would accept: he could check only the tool's outputs, not
  the corpus.

### tables-VI3
- **Reply.** The auditor's final note: say "an indication", not "a mark". Done. The website sentence now reads: "A block
  that differs from the row in those bytes shows that the last writable mount changed them: an indication that this
  mount was the first by its driver (after the format, or after another driver), not a record of the volume's mount
  history."

### tables-O7
- **Reply.** Same as 8.9: the second reading of the 21H2 and 22H2 writers agrees. The record is written up to the
  payload, the last 8 bytes are zeroed, and 32 bytes between are left unwritten; the 23H2 driver leaves no gap. It also
  makes the offset exact: the 32 bytes start after the payload rounded up to 8, so the master row now says so.
  Evidence: Settled. The website sentence names no driver.
