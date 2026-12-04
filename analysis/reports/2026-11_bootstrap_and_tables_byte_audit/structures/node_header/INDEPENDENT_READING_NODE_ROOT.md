Sat Nov 28 20:53:38 UTC 2026

# Independent second reading: `_SmsIndexHeader` node header and `_SmsIndexRoot` table root descriptor

Scope and method: driver code only, read via `rg`/`sed`/`grep` over
`analysis/reports/v1.14.2/driver_export/{node_header,table_root,page_header}/` and the three full
decompilations named in the brief (`win10_e38fe4ac` = 17134, `win11_26100_9818_7113ffc2` = 26100.9818,
`insider_67a922ae` = 29574). No disk image was opened, no tool was run on an image, no sub-agent/fork
was spawned, and no file other than this report was written. Every offset below is a byte offset from
the start of the struct pointer as the decompiler types it (Ghidra types `_SmsIndexHeader`/`_SmsIndexRoot`
as a 1-byte-sized opaque struct, so `this + N` / `param_1[N]` on a `uint*` typed copy both mean byte
offset `N` unless stated otherwise). File:line citations into `driver_export/...` files are to the line
number **within that extracted file** (each one restarts at line 1); citations into the full
decompilations use the real source line number and are marked as such.

---

## PART A — `_SmsIndexHeader` (0x28-byte node header)

### Q3 and Q1 combined: `InitializeIndexHeader` — what each offset is set to

Source: `driver_export/node_header/InitializeIndexHeader/26100.9818.c` and `.../29574.c` (17134: "not
located" per that function's `IDENTITY.tsv` — not settled for 17134 under this name).

`_SmsIndexHeader::InitializeIndexHeader(_SmsIndexHeader *this, _SmsPropertyDef *param_1, ulong param_2,
uchar param_3, _EMS_INDEX_IH_FLAGS param_4, __uint64 param_5)` (26100.9818.c:7-32, 29574.c:7-31, byte-
identical logic, only statement order differs):

```
26100.9818.c:13   if (8 < param_2 - 0x28) {
26100.9818.c:14     *(undefined8 *)(this + (param_2 - 8)) = 0;      // zero the last 8 bytes of the buffer
26100.9818.c:16   this[0xc] = (_SmsIndexHeader)param_3;              // +0x0C = param_3 (1 byte)
26100.9818.c:17   *(undefined4 *)(this + 0x14) = 0;                  // +0x14 = 0
26100.9818.c:18   *(undefined4 *)(this + 0x24) = 0;                  // +0x24 = 0
26100.9818.c:19   *(undefined2 *)(this + 0xe) = 0;                   // +0x0E = 0
26100.9818.c:20   *(__uint64 *)(this + 0x18) = param_5;              // +0x18 (u64) = param_5
26100.9818.c:21   *(undefined4 *)this = 0x28;                        // +0x00 = 0x28 (constant)
26100.9818.c:22   *(undefined4 *)(this + 4) = 0x28;                  // +0x04 = 0x28 (constant, == +0x00)
26100.9818.c:23   *(ulong *)(this + 8) = param_2 - 0x28;             // +0x08 = param_2 - 0x28
26100.9818.c:24   this[0xd] = (_SmsIndexHeader)(undefined1)param_4;  // +0x0D (low byte) = param_4
26100.9818.c:25   *(ulong *)(this + 0x10) = param_2;                 // +0x10 = param_2
26100.9818.c:26   *(ulong *)(this + 0x20) = param_2;                 // +0x20 = param_2 (== +0x10)
26100.9818.c:27   if ((*(uint *)(param_1 + 0x2c) & 2) == 0) { return; }
26100.9818.c:30   this[0xd] = (_SmsIndexHeader)((undefined1)param_4 | 4);  // +0x0D |= 4 if propertydef+0x2c bit1 set
```
29574.c is the same statements in a slightly different order (lines 13-31), byte-identical semantics.

So at init (`param_2` = the node's total allocated byte length, passed in by the caller):
- +0x00 (u32) = 0x28 — constant, the fixed header size.
- +0x04 (u32) = 0x28 — equals +0x00 (empty node: "end of used entry data" == header size).
- +0x08 (u32) = `param_2 - 0x28` — remaining capacity for entry data + offset-table growth.
- +0x0C (1 byte) = `param_3` as passed by the caller (see Q3 below — this is the B+-tree node level).
- +0x0D (1 byte) = low byte of `param_4` (an `_EMS_INDEX_IH_FLAGS`), with bit `0x04` forced on if the
  owning table's `_SmsPropertyDef+0x2c` has bit `0x02` set.
- +0x0E (u16) = 0.
- +0x10 (u32) = `param_2` — equals total node size at init (slot/offset table starts at the very end;
  see Q5/Q6 below, it only moves toward 0x28 as rows are added).
- +0x14 (u32) = 0 — slot/offset-table entry count.
- +0x18 (u64) = `param_5` as passed by the caller (see Q6).
- +0x20 (u32) = `param_2` — equals +0x10 at init (both ends of the as-yet-empty slot table coincide with
  the buffer end).
- +0x24 (u32) = 0.
- bytes `0x28..param_2-8` (if `param_2-0x28 > 8`) are zeroed (last 8 bytes of the buffer only, per the
  `if` guard — not the whole body).

### Q3: callers of `InitializeIndexHeader` — what is passed for `param_3` (→ +0x0C)

Searched `_SmsIndexHeader::InitializeIndexHeader` across the full decompilations. Call sites found and
their enclosing function (26100.9818, `refs.decomp.c`, via `.decomp.index.tsv`):

| caller (26100.9818) | src line | `param_3` expression | meaning |
|---|---|---|---|
| `DeleteIndexEntry` | 20410 | `'\0'` (constant 0) | re-init a leaf node to empty on delete-to-zero |
| `InsertWithBucketSplit` | 142281 | `(uchar)_Var19` where `_Var19 = this_00[0xc]` | copy of the **split-off sibling's own level** (same level as source) |
| `PopIndexRoot` | 222600 | `(uchar)CVar6` where `CVar6 = this[0xd4] + -1` | tree-depth counter minus 1 (tree shrinks, level decreases) |
| `PushIndexRoot` | 222838 | `(uchar)param_2[0xc]` | copy of the **old root's level**, for the demoted child |
| `PushIndexRoot` | 222846 | `(char)param_2[0xc] + '\x01'` | **old level + 1**, for the new root (tree grows) |
| `UpdateEmbeddedTableSchema` | 224074 | `(uchar)p_Var7[0xc]` | copy of the old root's level, when resizing the embedded root |

(`refs.decomp.c:20351-20420` = `CmsBPlusTable::DeleteIndexEntry`; `:142105` =
`CmsBPlusTable::InsertWithBucketSplit`; `:222565` = `PopIndexRoot`; `:222693` = `PushIndexRoot`;
`:223980` = `UpdateEmbeddedTableSchema`.)

29574 (`winsider-refs.decomp.c`) shows the same caller set by name/role (`CreateIndex` line 36576,
`InsertWithBucketSplit` line 289939, `PopIndexRoot` line 290450, `PushIndexRoot` lines 290656/290664,
`UpdateEmbeddedTableSchema` line 291629, plus `AbortUndoRecords` line 195627 and an unnamed
`FUN_1401f2370` at 456581 that 26100.9818 exposes as `DeleteIndexEntry`/`FUN_1401c9c70` respectively —
the decompiler's symbol recovery differs slightly between builds but the call pattern (level 0 on
delete/abort-reinit; copy-level on split/schema-resize; level±1 on root push/pop) is the same).

**Conclusion (both builds agree): +0x0C is the B+-tree node's level — 0 for a leaf, incrementing by one
toward the root.** This is independently corroborated by `CheckIndexHeaderRecurse`'s own test on +0x0C
(Q2 below): bit `0x01` of +0x0D gates whether +0x0C must be `0` (leaf) or in `1..0xf7` (non-leaf).

### Q4: +0x0D bits

Writers:
- `InitializeIndexHeader` sets the low byte from the caller's `param_4` and forces bit `0x04` on when the
  owning `_SmsPropertyDef+0x2c` has bit `0x02` set (`26100.9818.c:27-30`, `29574.c:27-28`).
- `RemoveOffsetEntries` (26100.9818, `refs.decomp.c:89462-89481`) / the inlined equivalent in
  `MarkIndexEntryDeleted` (29574, `winsider-refs.decomp.c:164985-165013`): when the slot count drops to
  0, or drops to 1 while bit `0x01` is already set, **clears bit `0x08`** and zeroes +0x18:
  ```
  refs.decomp.c:89477   if ((iVar1 == 0) || ((((byte)this[0xd] & 1) != 0 && (iVar1 == 1)))) {
  refs.decomp.c:89478     this[0xd] = (_SmsIndexHeader)((byte)this[0xd] & 0xf7);
  refs.decomp.c:89479     *(undefined8 *)(this + 0x18) = 0;
  ```
  (`winsider-refs.decomp.c:165009-165011`, identical.)

Readers, in `CheckIndexHeaderRecurse` (`driver_export/node_header/CheckIndexHeaderRecurse/26100.9818.c`):
- bit `0x01` (line 86-92): if clear, +0x0C must be `0`; if set, `(byte)(+0x0C - 1)` must be `<= 0xf6`
  (i.e. +0x0C in `1..0xf7`) — ties level-is-nonzero to this bit (effectively "this is not a leaf node").
- bit `0x02` (line 566, "`((byte)param_1[0xd] & 2) == 0`" guarding the last-entry/upper-bound check at
  the end of the function) — gates a check that only runs when this bit is clear; not conclusively named
  from this read, but it is tested together with "is this the last live slot" (`(int)uVar30 == 0`), so it
  behaves as something like "this node is the tree's rightmost node" (skip the upper-bound-vs-table-key
  check for the rightmost node). Effect if the gated checks fail: `CheckIndexHeaderRecurse` returns
  `0xc0000518`.
- bit `0x08` (lines 568/577, and the table-root's `CheckIndexRootRecurse`/`CheckPage` paths, see Part B):
  gates whether the slot table's second u16 (the "stream index" secondary field) is checked against
  +0x18-derived values at all; also gated by the owning property's `+0x2c` bit `0x02`.
  ```
  26100.9818.c:576  if (((*(uint *)(param_3 + 0x2c) & 2) != 0) && (((byte)param_1[0xd] & 8) != 0)) {
  26100.9818.c:577    for (p_Var41 = p_Var42; ...)
  26100.9818.c:579      if ((ulonglong)*(ushort *)(p_Var41 + 2) + *(longlong *)(param_1 + 0x18) != lVar35)
  26100.9818.c:580      goto LAB_14007c8c4;
  ```
  and the complementary branch (bit clear ⇒ +0x18 must be zero, when formatted since 0x30f):
  ```
  26100.9818.c:586  (((byte)param_1[0xd] & 8) != 0 || (bVar19 = CmsVolume::FormattedSinceVersion(this,0x30f), !bVar19))
  26100.9818.c:587       || (*(longlong *)(param_1 + 0x18) == 0)))) && ...
  ```
  29574 reproduces the same two conditions verbatim (`29574.c:383, 390-391, ...`, confirmed in the full
  decompilation reading above).

Also used by `MmsMoveIndexEntriesLow` (both builds, see Q6): property+0x2c bit `0x02` AND destination
+0x0D bit `0x08` gate whether a moved entry's secondary slot field is computed from +0x18 or set to `-1`.

### Q5: +0x08 — what it counts, every writer found

Writers found:
- `InitializeIndexHeader`: `+0x08 = param_2 - 0x28` (capacity after the header).
- `AllocateIndexEntrySpace(this, param_1)` (`driver_export/node_header/AllocateIndexEntrySpace/26100.9818.c:9-10`,
  identical in `29574.c`):
  ```
  *(ulong *)(this + 4) = *(int *)(this + 4) + param_1;   // +0x04 += param_1
  *(ulong *)(this + 8) = *(int *)(this + 8) - param_1;   // +0x08 -= param_1
  ```
  (called from `AllocateNextIndexEntry`, `refs.decomp.c:10914-10926`, a thin wrapper.)
- `MarkIndexEntryDeleted` (`refs.decomp.c:88587-88614`, 26100.9818): on deleting an entry of resolved
  byte-length `uVar2`, `*(uint *)(this + 8) = *(int *)(this + 8) + uVar2;` (+0x08 grows back by the
  entry's own byte length), *and separately* calls `RemoveOffsetEntries(this, param_2, 1)`.
- `RemoveOffsetEntries(this, shift_count, remove_count)` (`refs.decomp.c:89462-89481`, 26100.9818):
  `*(ulong *)(this + 8) = *(int *)(this + 8) + remove_count * 4;` — +0x08 also grows by 4 bytes per
  removed slot-table entry.
  (On 29574 the same two effects — `+0x08 += entry_len`, then `+0x08 += 4` — are both inlined directly
  into `MarkIndexEntryDeleted` as a single `+ uVar2 + 4` addition: `winsider-refs.decomp.c:165004`
  `*(uint *)(this + 8) = *(int *)(this + 8) + uVar2 + 4;` — functionally identical to 26100.9818's two
  separate additions, just not factored into a separate `RemoveOffsetEntries` symbol in that build.)
- `MmsMoveIndexEntriesLow(param_1, srcIdx, count, param_4, param_5)` (`refs.decomp.c:97741-97808`,
  26100.9818; `winsider-refs.decomp.c:150147-...`, 29574): on the **destination** node, per entry moved:
  `*(uint *)(param_4 + 8) = *(int *)(param_4 + 8) + (-4 - uVar2);` — +0x08 shrinks by `entry_len + 4`
  (4 bytes for the new slot-table entry, `uVar2` bytes for the entry data) — the exact mirror image of
  the delete-side growth above.

**+0x08 is free/remaining capacity in bytes for entry data plus the 4-byte-per-row slot/offset table** —
confirmed directly by the arithmetic in all four writer functions, consistent in both builds.

`CheckIndexHeaderRecurse` reads it only as a cross-check, never writes it: e.g.
`26100.9818.c:177 if (*(uint *)(param_1 + 8) < uVar26) goto LAB_14007c8c4;` and the final leaf-path
consistency test `26100.9818.c:302-304`
`if (((param_1[0xc] != 0) || (*(uint *)(param_1 + 8) != uVar26)) || (*(uint*)(param_1+0x14) != uVar43)) goto FAIL;`
(uVar26 there is the sum of hole/deleted-row sizes freed within the node, uVar43 the live-slot count —
i.e. the check demands +0x08 equal the *computed* free-space total and +0x14 equal the *computed*
live-slot count, independently of the value init wrote).

### Q1/Q6: +0x10 and +0x14 — writers besides Initialize

- `RemoveOffsetEntries` (26100.9818, `refs.decomp.c:89468-89476`):
  ```
  if ((param_1 != 0) && (param_2 != 0)) {
    memmove(this + *(uint *)(this + 0x10) + param_2 * 4, this + *(uint *)(this + 0x10), param_1 << 2);
  }
  *(ulong *)(this + 0x10) = *(int *)(this + 0x10) + param_2 * 4;   // +0x10 += remove_count*4
  iVar1 = *(int *)(this + 0x14) - param_2;
  *(int *)(this + 0x14) = iVar1;                                   // +0x14 -= remove_count
  ```
  (29574's inlined `MarkIndexEntryDeleted`, `winsider-refs.decomp.c:165005-165008`, does the same:
  `memmove(this + *(this+0x10) + 4, this + *(this+0x10), count*4); *(this+0x10) += 4; *(this+0x14) -= 1;`)
- `MmsMoveIndexEntriesLow` (26100.9818, `refs.decomp.c:97759-97761`; 29574,
  `winsider-refs.decomp.c:150166-150167`):
  ```
  *(ulong *)(param_4 + 0x14) = *(int *)(param_4 + 0x14) + param_3;      // +0x14 += entries moved in
  *(ulong *)(param_4 + 0x10) = *(int *)(param_4 + 0x10) + param_3 * -4; // +0x10 -= 4*entries moved in
  ```
  then for each moved entry it writes one new slot-table record at `param_4 + *(+0x10) + running_index*4`
  (two u16s: the new in-node offset, and either `-1` or `(entry_field - *(longlong*)(param_4+0x18))` as
  the secondary field, per the +0x0D bit-8/property+0x2c-bit-2 gate described under Q4).

**Conclusion: +0x10 is the byte offset, from the start of the node, where the slot/offset table begins,
and +0x14 is the number of 4-byte slot entries in that table.** The table is allocated from the *high*
end of the node and grows toward the entry-data area as rows are added (+0x10 decreases by 4 per row
added — `MmsMoveIndexEntriesLow`'s `-4` step — and increases by 4 per row removed —
`RemoveOffsetEntries`'s `+4` step), while +0x20 (buffer end, see below) stays fixed at the node's total
size from `InitializeIndexHeader` through ordinary insert/delete (no writer to +0x20 other than
`InitializeIndexHeader` was found in this reading — not settled whether any resize path besides a full
re-`InitializeIndexHeader` call ever changes it).

Each slot is 4 bytes: a little-endian u16 "entry offset within the node" at slot+0, and a second u16 at
slot+2 used only when the stream/ADS cross-check (Q4, +0x0D bit 0x08) applies — this is directly visible
in `CheckIndexHeaderRecurse`'s slot loop (`26100.9818.c:466-469` builds `p_Var42` from +0x10 and steps by
4; `26100.9818.c:579` reads `*(ushort *)(p_Var41 + 2)` as the slot's second field) and in
`MmsMoveIndexEntriesLow`'s per-entry write of the same two u16s.

### Q2: every test `CheckIndexHeaderRecurse` makes on the header, and who calls it

Source: `driver_export/node_header/CheckIndexHeaderRecurse/26100.9818.c` (605 lines) and `.../29574.c`
(434 lines). 17134: not located under this name — `page_header/CheckPage/17134.c` (see Part B) does only
a coarse size check on the **root**, and contains no call to any function performing this per-entry node
validation; **not settled whether 17134 has an equivalent node-header validator under a different name**
within the files read.

Sequential header-level tests (26100.9818.c line numbers; 29574.c is the same checks against
`param_1[0]/[1]/[3]/[4]/[5]/[8]` since `param_1` is typed `uint*` there — verified identical at
`29574.c:49-77`):

| line | test | effect |
|---|---|---|
| 63-65 | `+0x00 < 0x28` | fail `0xc0000518` |
| 67-69 | `+0x04 < +0x00` | fail |
| 71-73 | `+0x10 < +0x04` | fail |
| 75-77 | `+0x20 < +0x10` | fail |
| 79-81 | `(+0x20 − +0x10) < (+0x14 << 2)` | fail — slot table region must hold `+0x14` 4-byte slots |
| 82-84 | `param_2 (buffer length passed in) < +0x20` | fail |
| 86-92 | +0x0D bit `0x01` clear ⇒ +0x0C must `== 0`; set ⇒ `(byte)(+0x0C−1) <= 0xf6` | fail otherwise (ties level-nonzero to the bit) |
| 93-94 | `+0x04 > CmsVolume+0xcf4` (max node size for the volume) | fail |
| 96-98 | `(+0x00 & 7) != 0` | fail — +0x00 (and by the equal-at-init relation, the header size) must be 8-byte aligned |
| ~302-305 (stream-entry path) / ~463-466 (plain-entry path) | `+0x0C==0` requires accumulated hole-bytes `== +0x08` and live-slot count `== +0x14`; `+0x0C!=0` requires exactly one child-bit-set slot | fail |
| 568, 577 | +0x18 cross-checked against each slot's secondary field (bit-0x08/property-bit-0x02 gated, see Q4/Q6) | fail |

Who calls it (26100.9818, `refs.decomp.c`):
- `CmsBPlusTable::CheckPage` (`refs.decomp.c:108273-108448`, exported at
  `driver_export/page_header/CheckPage/26100.9818.c`) calls it directly at line 108375 after locating the
  embedded node at `page+0x50+root[0x00]` and checking that blob's own `+0x0D` bit `0x02`.
- `CheckIndexRootRecurse` (`refs.decomp.c:108417-108448`) calls it at line 108440, after its own root-
  descriptor checks (Part B); `CheckIndexRootRecurse` is itself called (a) from `CheckPage` for the
  page's own root and (b) from **within** `CheckIndexHeaderRecurse`'s own entry-walk (line 448,
  `driver_export/.../26100.9818.c:446`: `CheckIndexRootRecurse(p_Var41 + uVar23, uVar31, pSVar27, param_4)`)
  for an **embedded root found as a row's value** — i.e. the two functions are mutually recursive, walking
  nested/embedded tables.

29574 reproduces the same call graph: `CmsBPlusTable::CheckPage`
(`driver_export/page_header/CheckPage/29574.c`) calls `CheckIndexRootRecurse` directly (not
`CheckIndexHeaderRecurse` directly, in this build's code shape — `CheckIndexRootRecurse` itself then
calls `CheckIndexHeaderRecurse` once its own root checks pass), and `CheckIndexHeaderRecurse`'s own
entry-walk calls `CheckIndexRootRecurse` for embedded roots (confirmed by the identical
`CheckIndexRootRecurse` body quoted under Part B Q8/Q9 below, present verbatim in the file read from
`analysis/static/decompiled/insider_67a922ae/winsider-refs.decomp.c` alongside
`CheckIndexHeaderRecurse`).

### Q6: +0x0E, +0x18, +0x24 — writers and readers

- **+0x0E** (u16): only writer found is `InitializeIndexHeader` (`= 0`, both builds). No other writer or
  reader of this offset was found in `node_header/`, `page_header/CheckPage`, or the
  `CheckIndexHeaderRecurse` body in either build. **Not settled by this code read** what, if anything,
  reads or changes +0x0E after init.
- **+0x18** (u64): writer = `InitializeIndexHeader` (`= param_5`, caller-supplied — see below);
  `RemoveOffsetEntries`/inlined-`MarkIndexEntryDeleted` zero it when the node becomes empty/near-empty
  (Q4). `MmsMoveIndexEntriesLow` reads the **destination** node's +0x18 to compute each moved stream
  entry's secondary slot field:
  ```
  refs.decomp.c:97762-97773 (26100.9818):
    if ((((*(uint *)(param_5 + 0x2c) & 2) == 0) || (((byte)param_4[0xd] & 8) == 0)) ||
       ((*(ushort *)(_Dst + 8) & 2) != 0)) {
      sVar3 = -1;
    } else {
      uVar4 = ...;                                   // offset within the moved entry
      sVar3 = *(short *)(_Dst + uVar4) - *(short *)(param_4 + 0x18);
    }
  ```
  `CheckIndexHeaderRecurse` reads +0x18 as the cross-check base for every slot's secondary field when
  +0x0D bit `0x08` and the owning property's `+0x2c` bit `0x02` are both set
  (`26100.9818.c:576-580`), and requires it to be **zero** when that bit is clear and the volume is
  `FormattedSinceVersion(0x30f)` (`26100.9818.c:584-588`; `29574` reproduces the same version-gated
  zero-check in its tail block). Who supplies `param_5` into `InitializeIndexHeader` (the initial value
  of +0x18): every caller found under Q3 except the split/schema-resize ones passes literal `0`
  (`DeleteIndexEntry`, `PopIndexRoot`, `PushIndexRoot`'s first call); `InsertWithBucketSplit`'s call also
  passes `0`. **Not settled by this read which call path ever initializes +0x18 to a non-zero value** —
  only the post-init mutation inside `MmsMoveIndexEntriesLow` (via a *separate* assignment to the slot's
  secondary field, not to +0x18 itself) and the zero-the-whole-field path in `RemoveOffsetEntries` were
  found to touch it after creation; no call site passing a non-zero `param_5` was found in either build's
  `node_header` or the grep'd call sites above.
- **+0x24** (u32): writer = `InitializeIndexHeader` (`= 0`, both builds). No other writer found. Reader:
  `CheckIndexHeaderRecurse` uses a **local** flag it names via `param_4` (the caller's scratch/context
  block) at `+0x24`/`+0x25` of *that* context struct for an unrelated purpose — this is not the node
  header's own +0x24 and should not be confused with it (the node header's `param_1 + 0x24` was not seen
  read anywhere in the `CheckIndexHeaderRecurse` body; all `+0x24` accesses found inside that function are
  on `param_4`, the caller-supplied check-context pointer, not on `param_1`, the node header). **Not
  settled by this code read what consumes the node header's own +0x24** after it is zeroed at init.

---

## PART B — `_SmsIndexRoot` (0x28-byte table root descriptor at page+0x50)

The `page + 0x50` idiom is directly confirmed in all three builds:
- 26100.9818, `CmsCowRootComposite::CreateNewRoot`, `refs.decomp.c:102834`:
  `*param_4 = (_SmsIndexRoot *)(*(longlong *)(*param_5 + 0x68) + 0x50);`
- 26100.9818, `CmsBPlusTable::CheckPage`, `refs.decomp.c:108326`:
  `puVar18 = (uint *)(piVar5 + 0x14);` where `piVar5 = *(int **)(param_1 + 0x68)` is the page's mapped
  data pointer — `piVar5 + 0x14` on an `int*` is byte offset `0x50`.
- 17134, `CmsCowRootComposite::PrepareWriteRoot`,
  `driver_export/table_root/PrepareWriteRoot/17134@1c00027c0.c`: `p_Var5 = (_SmsIndexRoot *)(local_res18 + 0x50);`
  where `local_res18` is typed `_SmsPageHeader*` (one less pointer indirection than the 26100.x idiom —
  the page-header object type differs across these builds, but the `+0x50` offset to the root is the
  same).

`CreateIndex`'s two per-build symbols: the 78-byte one (`CmsAutoTriageBPlusTable::CreateIndex` /
`CmsFailoverBPlusTable::CreateIndex`) is a thin retry/failover wrapper around the ~1.4KB
`CmsBPlusTable::CreateIndex`, and does not itself touch `_SmsIndexRoot` fields — all findings below are
from the large `CmsBPlusTable::CreateIndex`.

`CopyStateToTreeUpdateGeneration`: **not located by name in any build read** (`IDENTITY.tsv`: "not
located" for all 13 builds). A further grep of the full 26100.9818 and 29574 decompilations for
"TreeUpdateGeneration" found no symbol of that name either. **Not settled by this code read.**

### Q7: writers of each root field, and from what

The clearest, directly-identified writer of on-disk root bytes is `PrepareWriteRoot` (17134 only — not
located in 26100.x/29574 under this name, see note at the end of this section):

`CmsCowRootComposite::PrepareWriteRoot` and `CmsEmbeddedComposite::PrepareWriteRoot`
(`driver_export/table_root/PrepareWriteRoot/17134@1c00027c0.c` and `.../17134@1c0004b80.c`), both contain
the identical tail:
```
if (*(short *)(*param_3 + 0x14) == 0) {
  *(undefined2 *)(*param_3 + 0x14) = 2;
  *(undefined2 *)(*param_3 + 0x16) = 0;
}
```
`*param_3` is the pinned, on-disk root pointer (`page+0x50`, set a few lines earlier in the same function
from the just-pinned page). **+0x14 (u16) is lazily set to `2`, and +0x16 (u16) to `0`, the first time the
root is prepared for a write while +0x14 is still `0`.** This runs on every call to `PrepareWriteRoot`
(i.e. whenever the composite is about to modify its root page), not only at table creation.

`CmsCowRootComposite::CreateNewRoot` (26100.9818, `refs.decomp.c:102810-102837`) formats a brand new
*page-resident* root: it pins a fresh page (`CmsVolume::Pin(..., flags=7, ...)`, flag 7 observed
elsewhere to mean "allocate/zero-fill new page"), then writes only to the in-memory composite object
`this` (**not** demonstrably through `*param_4`, which is the actual `page+0x50` out-pointer and is
assigned but never dereferenced for a write in this function):
```
this[0xd] = (CmsCowRootComposite)((byte)this[0xd] | 1);
this[9]   = (CmsCowRootComposite)0x1;
*(int *)(this + 0x18) = *(int *)(*param5 + 0x120) + -0x50;   // page_size - 0x50
*param_4  = (_SmsIndexRoot *)(*(longlong *)(*param_5 + 0x68) + 0x50);
```
Because a freshly `Pin`'d-with-format page is zero-filled by the formatter (`FormatPageHeaderInternal`,
`refs.decomp.c:93867-93913`, zeroes bytes `0x00-0x4F` of the page but stops at the page **header**, i.e.
does **not** itself reach `+0x50`), the on-disk root bytes for a brand-new page-resident root are left at
whatever the page-allocation zero-fill left them (presumably all-zero, consistent with the root being
treated as "created, +0x14 still 0" until the first `PrepareWriteRoot` call sets +0x14/+0x16 as above) —
**this read did not find the function that explicitly zero-initializes/formats `_SmsIndexRoot`'s own
bytes the way `InitializeIndexHeader` does for the node header; not settled whether such a function
exists under a different name**, or whether the root is simply left as page-zero-fill plus the lazy
`PrepareWriteRoot` touch-up.

`this+0x9`/`this+0xd`/`this+0x18` here are fields of the **in-memory `CmsCowRootComposite` object**, at
the *same* byte offsets as fields independently read off a genuine on-disk embedded root descriptor
elsewhere in `CmsBPlusTable::CreateIndex` (next paragraph) — strongly suggestive that the in-memory
composite mirrors the on-disk layout for the fields it caches, but **this code read does not independently
prove the on-disk root's own +0x09/+0x18 are written the same way for the plain (non-embedded) case** —
flagged here rather than asserted.

`CmsBPlusTable::CreateIndex`, embedded-adopt path (26100.9818, `refs.decomp.c:102320-102400`), reads an
**existing, on-disk** embedded root (`p_Var14`, computed as `row_entry + (u16 value-offset at
entry+0x0A)` — i.e. genuinely the bytes of an `_SmsIndexRoot` embedded in a row's value) and copies
several of its fields into the owning `CmsBPlusTable` object's own cache fields:
```
refs.decomp.c:102388   this[0xd4] = *(CmsBPlusTable *)(p_Var14 + uVar2 + 0xc);
refs.decomp.c:102389   *(undefined8 *)(this + 0x30) = *(undefined8 *)(local_a8 + 0x20);
refs.decomp.c:102390   *(undefined8 *)(this + 0x38) = *(undefined8 *)(local_a8 + 0x18);
refs.decomp.c:102391   CVar16 = (CmsBPlusTable)(((byte)local_a8[8] & 4) << 3 | (byte)this[0xf] & 0xdf);
refs.decomp.c:102392   this[0xf] = CVar16;
refs.decomp.c:102393   this[0x10] = (CmsBPlusTable)(((byte)local_a8[8] & 8) * '\x02' | (byte)this[0x10] & 0xef);
refs.decomp.c:102395   *(undefined2 *)(this + 0xd0) = *(undefined2 *)(local_a8 + 0x14);
refs.decomp.c:102396   *(undefined2 *)(this + 0xd2) = *(undefined2 *)(local_a8 + 0x16);
```
(`local_a8 == p_Var14`, the on-disk embedded root.) This is a **read**, not a write, of the root's
+0x18, +0x08, +0x14, +0x16 (and the already-read +0x0C/+0x10 geometry pair, see Q8) — it establishes
field *identity* (same offsets matter) rather than who writes them; the companion write side for these
same fields on the page-resident path was not found beyond what `CreateNewRoot`/`PrepareWriteRoot`
show above. **Not settled by this read who performs the very first on-disk write of root +0x00, +0x04,
+0x0C, +0x10, +0x20, +0x24** (no writer to those six offsets through an `_SmsIndexRoot*`-typed pointer
was found in either build) beyond the general page zero-fill at creation and the inference, from
`CheckIndexRootRecurse`'s checks (Q8), that +0x00 is meant to equal the fixed/true size of the
descriptor once the embedded node directly follows it.

Build-scope note: `PrepareWriteRoot` is only found by name in 17134 (`IDENTITY.tsv`: "not located" for
every other build). A targeted grep for the same `+0x14)==0 → set 2 / +0x16=0` idiom in the full
26100.9818 and 29574 decompilations found no match — **not settled whether this lazy-init still exists
on 26100.x/29574 under a different function name/shape**, or was restructured away.

### Q8: what is read/tested at a table's root being checked/opened, per offset

`CheckIndexRootRecurse` (present, same role, in both 26100.9818 and 29574 — this is the function that
actually validates an `_SmsIndexRoot`-shaped blob, called both for the page's own root from `CheckPage`
and for an embedded root found as a row's value from inside `CheckIndexHeaderRecurse`'s own entry walk).
29574 body (`analysis/static/decompiled/insider_67a922ae/winsider-refs.decomp.c:36692-36710`,
`param_1` typed `uint*`):
```
if (*(byte *)(param_4 + 0x22) < 3) {
  uVar1 = (ushort)param_1[1];                                  // +0x04 (low u16)
  if (0x27 < uVar1) {                                          // +0x04 > 0x27  (>= 0x28)
    uVar2 = *param_1;                                          // +0x00 (u32)
    uVar4 = (ulonglong)uVar2;
    if (((((uVar1 < uVar2) && (*(uint *)(param_3 + 0x1c) <= uVar2 - uVar1)) &&
         (uVar4 + 0x28 < (ulonglong)param_2)) &&
        (((param_1[3] == *(ulong *)(param_3 + 0x10) && (param_1[4] == *(uint *)(param_3 + 0xc)))
         || (param_3 = CmsSchemaTable::GetPropertyDef(..., param_1[3]), param_3 != NULL)))) &&
       ((*(byte *)((longlong)param_1 + uVar4 + 0xd) & 2) != 0)) {
      return CheckIndexHeaderRecurse((longlong)param_1 + uVar4, param_2 - uVar2, param_3, param_4);
    }
  }
}
return 0xc0000518;
```
26100.9818's `CheckIndexHeaderRecurse`'s own embedded-row call to this function (`driver_export/node_header/CheckIndexHeaderRecurse/26100.9818.c:446`) and `CheckPage`'s direct root check
(`refs.decomp.c:108391-108436`, inlined rather than calling `CheckIndexRootRecurse` as a separate symbol
in that build's code shape, but testing the identical offsets) agree field-for-field:

| offset | test | effect |
|---|---|---|
| +0x00 (u32) | must be `>` +0x04, and `+0x00 − +0x04 ≥` the owning property's `+0x1c` (a declared minimum size), and `+0x00 + 0x28 <` available page space | fail `0xc0000518`/`0xc0000470` otherwise |
| +0x04 (u16, low half of the u32 word) | must be `> 0x27` (≥ 0x28) | fail otherwise |
| +0x0C (u32) | compared to the active property/schema def's `+0x10`; on mismatch, falls back to `CmsSchemaTable::GetPropertyDef(root+0x0C)` and fails if that lookup returns null | fail |
| +0x10 (u32) | compared to the active property/schema def's `+0x0C` (note the **crossed** pairing with +0x0C vs propdef+0x10) | part of the same fail condition as +0x0C |
| byte at `(root + root[0x00]) + 0x0D`, bit `0x02` | must be set | treats `root + root[0x00]` as the start of an embedded `_SmsIndexHeader` node and recurses into `CheckIndexHeaderRecurse` there; otherwise fails |

i.e. **+0x00 is the byte offset, from the start of the root descriptor, to the embedded `_SmsIndexHeader`
node that follows it** (checked to be large enough, and the resulting node location's own +0x0D sanity
bit is checked before recursing); **+0x04 is a fixed lower bound (≥0x28) that +0x00 must exceed by at
least the schema's declared minimum**; **+0x0C/+0x10 are a two-field schema/property identity pair**
checked against the live schema definition with a lookup-by-+0x0C fallback.

Also confirmed independently at table creation/adopt time, `CmsBPlusTable::CreateIndex`
(26100.9818, `refs.decomp.c:102321-102327`):
```
if ((*(uint *)(p_Var14 + 0xc) == *(uint *)(*(longlong *)(this + 0x18) + 0x10)) &&
   (*(uint *)(p_Var14 + 0x10) == *(uint *)(*(longlong *)(this + 0x18) + 0xc))) {
```
— the same +0x0C-vs-X+0x10 / +0x10-vs-X+0xc crossed pairing, here against the owning table/volume
object's own `+0x10`/`+0xc`, corroborating that +0x0C and +0x10 together form an identity/geometry pair
checked for agreement wherever the root is adopted.

- **+0x06**: no read or write of this offset was found anywhere in `table_root/`, `page_header/CheckPage`,
  or the embedded `CheckIndexRootRecurse` bodies in either build. **Not settled by this code read.**
- **+0x08** (1 byte, flags): read at adopt time in `CmsBPlusTable::CreateIndex`
  (`refs.decomp.c:102391-102393`, quoted under Q7): bits `0x04` and `0x08` are copied into the owning
  table object's own flag bytes (`this[0xf]` bit `0x20`, `this[0x10]` bit `0x10` respectively). No other
  bits of +0x08 were seen tested in this reading.
- **+0x14 / +0x16** (u16 pair): lazily defaulted by `PrepareWriteRoot` to `{2, 0}` (Q7, 17134 only).
  Tested at adopt time in `CmsBPlusTable::CreateIndex` (`refs.decomp.c:102401-102410`):
  ```
  if (*(ushort *)(local_a8 + 0x16) < 0xff) {
    if (*(ushort *)(local_a8 + 0x14) == (ushort)*(byte *)(*(longlong *)(param_1 + 8) + 0x58)) {
      if (((byte)local_a8[8] & 2) != 0) { this[0xf] = (CmsBPlusTable)((byte)CVar16 | 4); }
    } else {
      iVar7 = -0x3fffff45;
    }
  } else {
    iVar7 = -0x3fffffce;
  }
  ```
  i.e. **+0x16 must be `< 0xFF`** (else fail `-0x3fffffce`), and **+0x14 must equal a byte read from the
  transaction/volume context at offset `+0x58`** (else fail `-0x3fffff45`). This is the same
  `CmsVolume+0x58` byte seen selecting a checksum-size table elsewhere in `CheckIndexHeaderRecurse`
  (Part A); **not settled from this read alone that +0x14 is specifically "checksum algorithm"**, only
  that it must match that volume byte.
- **+0x18**: see Q9.
- **+0x20**: the only use found touching an address built from `root + root[0x00] + 0x20` is actually
  `node+0x20` (the **embedded node's** own +0x20, i.e. `(root + root[0x00])` is the node, so `+0x20` there
  is the node-header field already covered in Part A), not the root descriptor's *own* +0x20:
  ```
  refs.decomp.c:102326 (CreateIndex):  if (*(int *)(p_Var14 + (ulonglong)uVar2 + 0x20) + uVar2 < 0xffff) {
  ```
  (`uVar2 = *p_Var14` = root+0x00, so `p_Var14 + uVar2 + 0x20` = `(root + root[0x00]) + 0x20` = node+0x20;
  this checks `node_total_size + root_header_offset < 0xFFFF`, a packing-size sanity bound for an embedded
  root+node pair, not a read of the root's own +0x20 field.) **No direct read or write of the root
  descriptor's own +0x20 was found in this code read; not settled.**

### Q9: +0x18 and +0x20 — when updated, what they count

- **+0x18**: the only concrete numeric write found is to the **in-memory composite object** at the same
  offset (`CmsCowRootComposite::CreateNewRoot`, `refs.decomp.c:102833`,
  `*(int *)(this + 0x18) = *(int *)(*param_5 + 0x120) + -0x50;`, i.e. `page_size - 0x50` — the capacity
  available after the fixed 0x50-byte page header; and the matching read in the `CreateIndex` "compact"
  branch, `refs.decomp.c:102511`, `*(uint *)(local_a8 + 0x18) = *(int *)(local_a0 + 0x120) - 0x50;` on
  what that code's own typing makes the composite object again, not demonstrably the raw page bytes — see
  the Q7 caveat). The **on-disk** root's +0x18 is read, not written, in `CreateIndex`'s embedded-adopt
  path (`refs.decomp.c:102389`, `*(undefined8 *)(this + 0x38) = *(undefined8 *)(local_a8 + 0x18);` —
  copied into the owning table object's own `+0x38` cache field). Taken together, **+0x18 behaves as a
  per-root capacity value equal to `(page or embedded-buffer size) − 0x50`**, set once when the root/page
  is created and read back at adopt/open time; this read found no insert/delete/split/merge path that
  recomputes it afterward (consistent with it being a fixed capacity rather than a running counter,
  unlike the node header's +0x08). **Not settled whether a checkpoint or any other event updates it.**
- **+0x20**: no read or write of the root descriptor's own +0x20 was found in this code read (see Q8).
  **Not settled by this code read** what updates it or what it counts, at insert, delete, split, merge,
  or checkpoint.

### Build-difference note (17134 vs 26100.9818/29574), `CheckPage`

17134's `CmsBPlusTable::CheckPage` (`driver_export/page_header/CheckPage/17134.c`, 258 bytes) is
considerably coarser than the later builds': it reads only `uVar1 = *(uint *)(page+0x70-deref + 0x50)`
(root +0x00) and checks, depending on which of two checksum-compare branches is taken, either
`uVar1 > 0x27` or `uVar1 > 7`, then `uVar1 + 0x28 < available_space`:
```
17134.c:21   uVar1 = *(uint *)(*(longlong *)(param_2 + 0x70) + 0x50);
17134.c:22   if (iVar4 == 0) {
17134.c:23     if (0x27 < uVar1) {
17134.c:24       return ~-(uint)((ulonglong)uVar1 + 0x28 < (ulonglong)(iVar5 - 0x50)) & 0xc0000470;
17134.c:25     }
17134.c:26   } else if (7 < uVar1) {
17134.c:27     return ~-(uint)((ulonglong)uVar1 + 0x28 < (ulonglong)(iVar5 - 0x50)) & 0xc0000470;
17134.c:28   }
```
It does **not** read +0x04, +0x0C, or +0x10, and does not call any node-header-recursion function by a
name located in this build's export. This is a genuine, citable difference in validation depth between
17134 and 26100.9818/29574, not merely a renaming — **not settled whether 17134 performs the equivalent
finer-grained checks somewhere else** (e.g. inlined into a caller not covered by this task's function
list).

---

## Summary of "not settled by this code read" items

- Node header +0x0E: no reader/writer found beyond `InitializeIndexHeader`'s zeroing.
- Node header +0x18: no call site found passing a non-zero initial value; only the zero-the-whole-field
  path (`RemoveOffsetEntries`) and the slot-field derivation inside `MmsMoveIndexEntriesLow` touch it
  post-init.
- Node header +0x24: no reader of the node header's own +0x24 found (all `+0x24` accesses inside
  `CheckIndexHeaderRecurse` are on the caller-supplied context struct, not the node header).
- `CopyStateToTreeUpdateGeneration`: not located under this name in any build.
- `PrepareWriteRoot`: not located under this name in 26100.x/29574; the lazy +0x14/+0x16 default was
  confirmed only on 17134.
- Root descriptor +0x06, +0x20: no read or write found in either build.
- Root descriptor +0x00/+0x04/+0x0C/+0x10/+0x18/+0x24's very first on-disk write (as opposed to the
  checks that are made on them, and the in-memory composite mirror that shares some of their offsets):
  not found beyond page zero-fill at allocation and the lazy `PrepareWriteRoot` touch-up of +0x14/+0x16.
- 17134's coarser `CheckPage`: whether an equivalent to the 26100.x/29574 field-by-field root check
  (+0x04, +0x0C, +0x10) exists elsewhere in 17134 is not settled by this read.

Sat Nov 28 21:07:06 UTC 2026

## Citation check (added by the lead 2026-11-29, after the auditor's answer check, section 3.4 point 4)

`../decision_report/check_reading_citations.py` matched each quoted driver line of this reading against the shared
export (`../driver_export/<structure>/<function>/<build>.c`). 12 quotes are at other lines than cited; the text above is
left as written (it is the reading's record), and the export's lines are, each read by the lead around the quote:

| Cited here | The export's line | Quote (start) |
|---|---|---|
| 26100.9818.c:576 | `node_header/CheckIndexHeaderRecurse/26100.9818.c` :552 | `if (((*(uint *)(param_3 + 0x2c) & 2) != 0) && (((byte)param_1[0xd] & 8) != 0))` |
| 26100.9818.c:577 | :553 | `for (p_Var41 = p_Var42; ...` |
| 26100.9818.c:579 | :568 | `if ((ulonglong)*(ushort *)(p_Var41 + 2) + *(longlong *)(param_1 + 0x18) != lVar35)` |
| 26100.9818.c:580 | :569 | `goto LAB_14007c8c4;` (the one after :568; the label is the target of many lines) |
| 26100.9818.c:586 | :575-576 | `(((byte)param_1[0xd] & 8) != 0 \|\| (bVar19 = CmsVolume::FormattedSinceVersion(this,0x30f), !bVar19))` |
| 26100.9818.c:587 | :577 | `\|\| (*(longlong *)(param_1 + 0x18) == 0)))) &&` |
| 17134.c:21 | `page_header/CheckPage/17134.c` :27 | `uVar1 = *(uint *)(*(longlong *)(param_2 + 0x70) + 0x50);` |
| 17134.c:22 | :28 | `if (iVar4 == 0) {` |
| 17134.c:23 | :29 | `if (0x27 < uVar1) {` |
| 17134.c:24 | :30 | `return ~-(uint)((ulonglong)uVar1 + 0x28 < (ulonglong)(iVar5 - 0x50)) & 0xc0000470;` |
| 17134.c:26 | :32-33 | `} else if (7 < uVar1) {` (two lines in the export) |
| 17134.c:27 | :34 | `return ~-(uint)(...) & 0xc0000470;` |

The decision items resting on these lines: 4.4, 4.5, 4.6 and 4.7 (the key-base test, export :552-577; the lead read
the same lines on 26100.9818, 26100.8115 :742-774 and 29574 :383-415, `../audit_node_header/KEYBASE_READING.md`), and
3.2 (17134's `CheckPage` and its failure code 0xC0000470, export :27-34). The citations of this reading that quote no
line are not checked by the script.
