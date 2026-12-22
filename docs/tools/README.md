# ReFS Forensic Tools — Reference

Two stdlib-only Python tools read a raw ReFS image directly — no driver, no mount, no Windows.

They are the executable counterpart to this reference: most of what the [structures](../structures/README.md),
[attributes](../attributes/README.md) and [concepts](../concepts/README.md) pages document, these tools read
from the disk.

Both read the ReFS formats 3.4 to 3.14: they read the version from the VBR and pick the layout it needs. They are
validated mainly on 3.14; 3.4, 3.7, 3.9 and 3.10 are read too (no 3.11-3.13 volume was available to test), and some
enriched fields (for example the target of a symlink whose record is split) may be incomplete on 3.4-3.10.

Both translate virtual cluster addresses through the Container Table
([virtual-address translation](../concepts/virtual_addressing.md)); without it, the bytes read would belong to other
data. Content carved for a deleted file can still come from clusters reused since.

## The tool, and the archived thesis tool

| Tool | What it is | Reach for it when you want… |
|------|------------|------------------------------|
| **[forefst.py](forefst.md)** | The **forensic tool** — a per-file metadata lister for ReFS, plus commands for recovery, logs and timelines. | a CSV / [body-file](forefst.md#body-file-format) / JSON listing of every file (MACB, sizes, owner+group SID, attributes) · deleted-file & CoW recovery · the USN journal, MLog, super-timelines and timestomp detection (these two are experimental), file extraction, security descriptors, reparse points, snapshots, integrity checking, and metadata export |
| **[refsanalysis.py](refsanalysis.md)** | The tool built during the **thesis** to analyse the structures, archived at 1.14.0 in `archive/refsanalysis-1.14.0/` with the forefst it runs with. Most of its features are now part of forefst, as `structure`, for the deep analysis of a targeted structure; its editing and repair (`bootedit`) could be added to forefst in a future version. | to check the boot-sector and superblock copies and restore a failing one from a good one (`bootedit repair`): forefst does not write to an image |

In short: **`forefst.py` for everything, `structure` to drill into one on-disk structure; the archived
`refsanalysis.py` only to repair a boot-sector or superblock copy.**

For "which command surfaces artifact X", see the [Tool-to-Artifact Map](tool_artifact_map.md). What an
`export metadata` bundle holds, and what it leaves out, is on [Metadata bundle](metadata_bundles.md).

How forefst is built, and which driver behaviour each step follows: [Internals](internals.md).

## `forefst.py` subcommands

`forefst.py <image> <subcommand> [options]` (the default subcommand is `summary`).

| Group | Subcommands |
|-------|-------------|
| **Listing & triage** | `files` (+`--filter`) · `summary` · `search` · `details` (one object) · `specials` (special-attribute files — WSL / reparse / ADS discovery) · `ads` (named streams; a shortcut for `specials ads`) |
| **Change history** | `usn` ([USN Journal](../structures/usn_journal.md)) · `mlog` ([MLog](../structures/mlog.md)) · `timeline` ([Artifact Timeline](../concepts/artifact_timeline.md)) · `timestomp` ([Timestomping Detection](../concepts/timestomp_detection.md)) |
| **Recovery & content** | `extract` · `deleted` ([Deletion Recovery](../concepts/deletion_recovery.md)) · `recyclebin` (`$RECYCLE.BIN` `$I` metadata) · `snapshots` ([Snapshots](../concepts/snapshots_versioning.md)) · `dataruns` |
| **Security & metadata** | `security` ([Security Descriptors](../structures/security_descriptors.md)) · `reparse` ([Reparse Points](../structures/reparse_points.md)) · `integrity` ([Integrity Streams](../concepts/integrity_streams.md)) · `export` · `verify-bundle` (check an `export metadata` bundle) |
| **Structures** | `structure boot` ([VBR](../structures/vbr.md)) · `supb` ([SUPB](../structures/supb.md)) · `chkp` ([CHKP](../structures/chkp.md)) · `containers` ([Container Table](../structures/container_table.md)) · `objects` ([Object Table](../structures/object_table.md)) · `schema` ([Schema Table](../structures/schema_table.md)) · `parentchild` ([Parent-Child](../structures/parent_child_table.md)) · `allocators` ([allocators](../structures/allocators.md)) · `upcase` ([Upcase](../structures/upcase_table.md)) · `heat` ([heat engine table](../structures/heat_engine_table.md)) · `all` |

`details` addresses a file by path or by its FileRef (`--id HomeOID:FileOrdinal`), and a directory or system object by path
or OID.

Per-subcommand flags and examples are on the [forefst.py](forefst.md) page, or from the tool's built-in `--help`
(`forefst.py <image> <cmd> --help`). What the tools do not read or do not
check in this release, with what to do: [Known issues in 1.15.0](known_issues.md). What a script that reads their
output must change from one release to the next: [Migrating between releases](migration.md).

## Constraints and provenance

forefst is **Python 3.7+ stdlib only** (no third-party dependencies), and so is the archived refsanalysis.

What they write:

- `forefst.py` never writes to the image; its exports write to a directory you name.
- The archived `refsanalysis.py` only reads, except three `bootedit` commands: `repair` (when it restores a copy or
  fixes the boot sector), `set` and `import`. These write to a sparse copy by default, and to the original image only
  with `--inplace`.

Work on a copy of the evidence regardless.

They are exercised across the same corpus the reference rests on. Each release runs a fixed set of commands on a tier
of that corpus (61 disk images for 1.15.0: the medium tier and the largest Windows system volume), and every form of
every command on eight small images. The fixed set:

- 49 `forefst.py` command lines (the `files` listings, `summary`, `deleted`, the USN and MLog commands, `timeline`,
  `timestomp`, `integrity`, 13 `structure` forms and others, most in text and JSON) and 4 of the archived
  `refsanalysis.py` (views with no forefst form);
- `extract` and `details` (text and JSON) of chosen files, the id forms of `usn`, `mlog --parse`, `timeline`, `details`
  and `extract`, `export resident-all`, `export recyclebin` and `snapshots --extract`;
- `deleted --full` and `export deleted --carve` on a listed part of the corpus (`deleted --full` reads the whole
  volume).

Each command's output and exit code are compared with a committed baseline, so an unintended change in the output
of those commands is caught; a command or an option outside the set is not covered.

That is a REGRESSION guarantee (the output did not change unnoticed), not a proof of correctness: it cannot detect an
answer that has been wrong since the baseline was taken.

Where a claim is independently checked against ground truth this codebase did not produce, the page says so — see
[how this was verified](../methodology.md).

Worked, image-specific runs of these tools are in [examples](../examples/README.md).
