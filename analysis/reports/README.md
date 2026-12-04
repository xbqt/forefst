# Reports: the project's validation record

**What is current.** The register (`analysis/reference_table.csv`), the errata (`analysis/errata.md`), the
documentation and the tools state what is true now. A new audit of the register, row by row, is planned for release
1.14.5; it will be published here, with each row's June 2026 verdict beside its own.

**The validations of the current releases**, one section each:

| When | What it checked | Folder |
|---|---|---|
| November-December 2026 (release 1.14.2) | every field and byte range of the bootstrap structures, the global tables, the system tables and the reparse index, against the driver and the disk; the auditor's review and pre-publication check | [`2026-11_bootstrap_and_tables_byte_audit/`](2026-11_bootstrap_and_tables_byte_audit/README.md) |

**What is archived.** Everything in [`archive/`](archive/README.md) checked an earlier release or an earlier register.
Each folder is named by when it was made and what it checked, and is kept as it was, as part of the method's history
(the Methodology page, *How the method grew*); a later record does not erase an earlier one. Record paths in them that
point outside this repository name the project's working records.

| When | What it checked | Folder |
|---|---|---|
| June 2026 | the claim register as it stood (409 rows), the analysis tree, the documentation and the tools of that time | [`archive/2026-06_claim_audit/`](archive/2026-06_claim_audit/README.md) |
| June-July 2026 | generated verification reports and the scripts that wrote them | [`archive/2026-06_generated_reports/`](archive/2026-06_generated_reports/README.md) |
| July 2026 | two self-validations, of releases 3.5.0 and 3.6.0 | [`archive/2026-07_self_validations/`](archive/2026-07_self_validations/README.md) |
| September-November 2026 | the answer to the blind audit of release 1.12.3 (215 findings), generated at release 1.14.0 | [`archive/2026-09_blind_audit_of_1.12.3/`](archive/2026-09_blind_audit_of_1.12.3/README.md) |

See also: [repo README](../../README.md)
