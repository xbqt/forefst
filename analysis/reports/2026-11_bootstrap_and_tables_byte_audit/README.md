# The bootstrap and tables byte audit (release 1.14.2, November-December 2026)

**What it checked.** Every field and every byte range of the structures a reader meets first, each against the
`refs.sys` driver's code and the bytes of the test volumes:

- the bootstrap structures: the boot sector, the superblock, the checkpoint and its root references, the page header,
  the node header and the table root, the Container Table;
- the global tables: the Object Table, the allocators (with the Integrity State table), the Schema table, the
  Parent-Child table, the Block Refcount table and the Container Index;
- the system tables reached through the Object Table (Upcase, Logfile, Trash, the heat engine table, Volume
  Information, security) and the reparse index.

**How.** The method is [`method/BOOTSTRAP_AUDIT_METHOD.md`](method/BOOTSTRAP_AUDIT_METHOD.md); the auditor validated
it before the audit began, with six changes that were adopted. For each structure:

- the lead's audit: every field read in the driver and measured on the corpus, with a census script;
- an independent second reading of the driver;
- a blind re-derivation: a reader given the structure's bytes without the reference, whose reading is compared with
  the reference's.

Where these disagreed, the disk decided until the driver explained it.

**What came of it.** 94 decision items, each with what the records said, what the bytes and the driver show, the
proposal and its impact. The maintainer accepted all 94. They landed as errata E183-E215, register corrections,
documentation changes and tool changes in 1.14.2. Each change made after the decisions has a row in the
pre-publication ledger.

**The auditor's review.** The auditor reviewed the audit in rounds (1, 2, 2b, 3), then checked the release four
times before publication: the pre-publication package, the changes after it, and the last changes before the push
(two checks). Every review is here with our answers. The last two checks gave three readings of the sub-record header
and the index entry; they were measured on the corpus, prediction first, and landed in 1.14.2 (erratum E216):
[`auditor/final_delta_readings/`](auditor/final_delta_readings/).

## Contents

| Folder | What it holds |
|---|---|
| [`method/`](method/) | the audit method |
| [`structures/`](structures/) | per structure: the lead's audit (`AUDIT_*.md`), and where made the second reading (`INDEPENDENT_READING_*.md`) and the blind re-derivation (`BLIND_REDERIVATION*.md`) |
| [`decisions/`](decisions/) | the decision reports (`DECISIONS.md` for the bootstrap structures, `DECISIONS_TABLES.md` for the tables), each item's fields and evidence (`ITEM_FIELDS.md`), the maintainer's decisions and the replies to their notes, and what was done after the pre-publication check (`AFTER_THE_PREPUBLICATION_CHECK.md`) |
| [`auditor/`](auditor/) | the auditor's reviews (`forefst-1.14.2-*.md`) and our answers (`ANSWERS*.md`; for the release checks, the ledger's rows); `final_delta_readings/`: the census of the auditor's last readings, its prediction, report and review |
| [`release/`](release/) | the pre-publication ledger (every change and its check), the golden prediction written before the release gate, and the golden's bless record |
| [`census/`](census/) | the census scripts that measured the corpus, and their summary scripts |

The census scripts read the project's test images. 39 of those images are published on Zenodo
([10.5281/zenodo.24747110](https://doi.org/10.5281/zenodo.24747110)); the list is in
[`../../test_images.md`](../../test_images.md). The census outputs are not included.

Where a record quotes the driver, the quote is in the project's notation, not the decompiler's: an offset as
`X[+0x10]` with its width, an argument as `arg2`, a local as `v9`; the line or function cited is the reference.
Two of the auditor's reports in `auditor/` (`forefst-1.14.2-byte-audit-review.md`, `forefst-1.14.2-answers-check.md`)
are the versions the auditor revised for publication on 2026-12-04, each with a dated line saying so; a hash that another
record gives for them is the hash of the copy first sent.

The records keep the paths of the working folder they were written in (`analysis/reports/v1.14.2/` of the project's
workspace). A path such as `../census/...`, `../consolidation/...`, `../driver_export/...`, `../auditor/review_1142/...`,
`landing/...` or `analysis/reports/v1.14.2/...` names a working record, which is not part of the repository, even
where it would resolve inside this folder. The records this folder does hold are the ones the table above lists:
the auditor's reviews in `auditor/`, the ledger and the golden records in `release/`, the decisions in `decisions/`.
