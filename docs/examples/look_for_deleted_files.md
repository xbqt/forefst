# Look for what was deleted

[A first examination](first_examination.md), 5 of 6 · previous: [Follow the history](follow_the_history.md) · next: [Check that it is intact](check_integrity.md)

Deleted metadata remains in several places. `deleted` reads them all and says, for every entry, what it is and what
decided it:

- **the Trash table**, which holds deleted directories and files only when their data stream set holds two or
  more tables (a file with a stream snapshot, for one), until they are removed: most deletes skip
  it, so it is usually empty;
- **the checkpoint comparison**: the tree of the volume against the tree of its other checkpoint copy, often the same
  tree: on most volumes measured both copies point to the same root pages;
- **the free space of live pages**: deleting a row removes its slot from the page's index and leaves its bytes;
- with `--full`, **old pages** the live tree no longer points to, over the whole volume.

Every row found is checked against the live tree before it is called deleted: a row whose file still exists, under
the same or another name, is not a deletion: such rows are counted on the `Not listed` line and listed only with
`--with-live`. The first table tells you what you have:

```
$ forefst.py win11refstestmftecmd.raw deleted
[...]
                                    bytes in  carve     metadata  directory  empty  total
                                    the row   possible  only
    DELETED                               0         8        34         18      0     60
    DELETED OR RENAMED                    0         5        49          0      3     57
[...]
  Not listed: 1130 older rows of files that still exist (415 live under another name or place; 24
              same file, other creation time; 691 still present). Add --with-live to list them.
```

The tool states the limits of each recovery. Every entry carries one word, `Content`, and its reason. `exact`: the
bytes sat in the row and the row passed the tool's wholeness check; they come back as the row holds them.
`best-effort`: a larger file can be *carved* from the clusters its old extent map names (`export deleted DIR
--carve`) when one of them is free, never written by the live file that owns it, or held at the same offset by a
live copy with the file's size and modification time; those clusters may hold other data since, the reason says
where each one is now, and where the row stores checksums they decide. `none`: only the description was found, or
other live files hold every cluster the row names in another way (at another offset, in a file of another size, or
with another modification time), and no carve is written.

The journal can also hold records of a file that no page holds any more: the file followed in [Follow the history](follow_the_history.md) is in the journal, deleted, and
not among these rows.

Deeper: [Deletion recovery](../concepts/deletion_recovery.md) · [What survives](../concepts/what_survives.md) ·
[Snapshots](../concepts/snapshots_versioning.md)
