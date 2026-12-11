An open-source, pure-Python tool that reads a raw ReFS image directly — no driver, no mount, no
dependencies — plus worked, end-to-end examples against real disk images.

- **forefst.py** is the forensic tool, the ReFS counterpart of MFTECmd: a full file listing (CSV / body file / JSON),
  and commands for deleted-file and copy-on-write recovery, the USN and MLog journals, super-timelines and timestomp
  detection (both experimental), security descriptors, reparse points, and stream snapshots.
- Its **structure** command decodes one on-disk structure at a time (boot sector, superblock, checkpoint, the
  B+-tree system tables, the upcase table, and more), for learning the format.
- Beside its help page: its internals, migrating between releases, the known issues of this release, the list of
  releases, and the page of **refsanalysis.py**, the tool built during the thesis to analyse the structures
  (archived at 1.14.0; most of its features are now forefst's `structure`, its boot-sector and superblock repair is not
  in forefst yet).

The **Examples** below are step-by-step forensic walkthroughs: a first examination, then deeper ones, and a boot
sector decoded by hand.
