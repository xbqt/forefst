Sat Nov 28 21:18:15 UTC 2026

# Blind re-derivation: `_SmsIndexHeader` ranges R1 (+0x0D, 1 byte) and R2 (+0x20-0x23, 4 bytes)

Inputs read: `BLIND_BYTES_FULL.txt` (8 pages), and the decompiled exports under
`driver_export/node_header/{InitializeIndexHeader,CheckIndexHeaderRecurse,AllocateIndexEntrySpace,
BinarySearchIndex,FindIndexHeaderInPage}/*.c`, plus (to follow callers/callees named by those
exports) the full decompilations `win11_26100_9818_7113ffc2/refs.decomp.c` and
`win10_e38fe4ac/refs_win10.decomp.c`.

`_SmsIndexHeader` is addressed byte-wise in every decompilation read (`this[0xN]` / `this + 0xN`
with a 1-byte element type), so struct-offset arithmetic below is literal byte offsets, matching
`thoff`-relative offsets in the task.

## 0. thoff and raw header bytes for the 8 pages

thoff = 0x50 + u32(page+0x50), verified against the formula used by the driver itself in
`FindIndexHeaderInPage` (`win11_26100_9818_7113ffc2/refs.decomp.c:126253`):
`p_Var4 = (ulonglong)*(uint*)(pageBase+0x68 + 0x50) + pageBase+0x68 + 0x50` — i.e. page_base + 0x50
+ u32(page+0x50), the same computation.

Parsed with a small script over the 8 dumps (page size is 16384 = 0x4000 for all 8):

| page | thoff | +0x00 | +0x04 | +0x08 | +0x0C (Level) | **+0x0D (R1)** | +0x10 | +0x14 (count) | +0x18 (lo32) | **+0x20 (R2)** |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0x278 | 0x28 | 0x2b78 | 0x1114 | 0x00 | **0x02** | 0x3c8c | 0x3f (63) | 0x00000000 | **0x3d88** |
| 2 | 0x278 | 0x28 | 0x0108 | 0x3c74 | 0x01 | **0x03** | 0x3d7c | 0x03 | 0x00000000 | **0x3d88** |
| 3 | 0x058 | 0x28 | 0x1108 | 0x2e10 | 0x00 | **0x00** | 0x3f18 | 0x24 (36) | 0x00000000 | **0x3fa8** |
| 4 | 0x278 | 0x28 | 0x0108 | 0x3cc8 | 0x01 | **0x0f** | 0x3d80 | 0x02 | 0x00027ffe | **0x3d88** |
| 5 | 0x058 | 0x28 | 0x2a30 | 0x1e20 | 0x00 | **0x04** | 0x3f88 | 0x08 | 0x00000000 | **0x3fa8** |
| 6 | 0x278 | 0x28 | 0x18a0 | 0x2d08 | 0x00 | **0x0e** | 0x3d80 | 0x02 | 0x0001ffff | **0x3d88** |
| 7 | 0x278 | 0x28 | 0x0338 | 0x3ad0 | 0x01 | **0x07** | 0x3d68 | 0x08 | 0x00000000 | **0x3d88** |
| 8 | 0x058 | 0x28 | 0x3978 | 0x0614 | 0x00 | **0x0c** | 0x3f8c | 0x07 | 0x000a23ff | **0x3fa8** |

(Each `+0x00`/`+0x04`/`+0x08`/`+0x10`/`+0x14` value re-derived independently and cross-checked
against the driver's own consistency chain in §2 — all 8 pages satisfy it, which is itself
evidence the byte layout and `thoff` formula are right.)

---

## R2 = bytes +0x20..+0x23 (u32)

### (a) Who writes/reads it, width, file:line

**Write — `_SmsIndexHeader::InitializeIndexHeader`**, every build exported (identical code,
shown for 26100.9818, `driver_export/node_header/InitializeIndexHeader/26100.9818.c:25-26`,
original `win11_26100_9818_7113ffc2/refs.decomp.c:111901`):

```
25:  *(ulong *)(this + 0x10) = param_2;
26:  *(ulong *)(this + 0x20) = param_2;
```

So +0x20 is a **u32**, written once at node creation, set equal to `param_2` — the same value also
stored (at that instant) into +0x10. `param_2` is the node's declared **total capacity in bytes**
(the routine's second argument), independent of page size as such — it is whatever capacity the
caller hands in for this node.

**Read — `CheckIndexHeaderRecurse`** (`driver_export/node_header/CheckIndexHeaderRecurse/26100.9818.c`,
original `refs.decomp.c:108449+`):

```
71:  uVar26 = *(uint *)(param_1 + 0x10);
...
75:  uVar31 = *(uint *)(param_1 + 0x20);
79:  if ((ulonglong)(uVar31 - uVar26) < (ulonglong)*(uint *)(param_1 + 0x14) << 2) {
      return 0xc0000518;
...
82:  if (param_2 < uVar31) {
      return 0xc0000518;
```

### (b) Where the value comes from / what readers do with it

+0x20 is never mutated after `InitializeIndexHeader` in any of the functions read (no write to
+0x20 appears anywhere else in `CheckIndexHeaderRecurse`, `AllocateIndexEntrySpace`,
`RemoveOffsetEntries`, `MmsMoveIndexEntriesLow`, or `PushIndexRoot`) — it is a constant for the
node's lifetime, fixed at creation. `CheckIndexHeaderRecurse` reads it as `uVar31` and:
1. requires `uVar31 >= uVar26` (i.e. +0x20 >= +0x10), else `STATUS_FILE_CORRUPT_ERROR` (0xc0000518);
2. requires `(uVar31 - uVar26) >= count*4` (line 79) — i.e. the free room between the current
   offset-table start (+0x10) and the node's declared end (+0x20) must hold at least `count`
   4-byte table slots;
3. requires the caller's own known buffer size `param_2` (CheckIndexHeaderRecurse's own second
   argument, the actual page/sub-buffer length the caller is validating against) to be `>= uVar31`
   (line 82) — i.e. the node must not *claim* to be bigger than the real space the caller handed it.

So +0x20 functions as the node's **declared total size** (header + entry-table region), checked
both internally (vs. +0x10, the shrinking boundary of the offset table) and externally (vs. the
real buffer size known to the caller).

### (c) Values on the 8 pages and a test of the reading

Computed prediction: for a B+-tree page of `page_size` bytes whose node header begins at `thoff`,
the node's declared capacity (the `param_2` InitializeIndexHeader was called with) should be
`page_size - thoff` — i.e. "everything from the header start to the end of the page" — if nodes are
created to exactly fill the remainder of their page (the simplest, and only, allocation scheme
visible in the read code; `AllocateIndexEntrySpace` and `RemoveOffsetEntries` only move the +0x04/
+0x08/+0x10/+0x14 boundaries inside that fixed envelope, never touch +0x20).

| page | page_size | thoff | predicted R2 = page_size − thoff | observed R2 | match |
|---|---|---|---|---|---|
| 1 | 0x4000 | 0x278 | 0x3d88 | 0x3d88 | yes |
| 2 | 0x4000 | 0x278 | 0x3d88 | 0x3d88 | yes |
| 3 | 0x4000 | 0x058 | 0x3fa8 | 0x3fa8 | yes |
| 4 | 0x4000 | 0x278 | 0x3d88 | 0x3d88 | yes |
| 5 | 0x4000 | 0x058 | 0x3fa8 | 0x3fa8 | yes |
| 6 | 0x4000 | 0x278 | 0x3d88 | 0x3d88 | yes |
| 7 | 0x4000 | 0x278 | 0x3d88 | 0x3d88 | yes |
| 8 | 0x4000 | 0x058 | 0x3fa8 | 0x3fa8 | yes |

8/8 exact matches (arithmetic: 0x4000−0x278 = 0x3d88; 0x4000−0x058 = 0x3fa8).

Two further, independent checks of the *driver's own* invariants against the same 8 pages (not
needed to fix R2's value, but corroborating that R2 is read/used exactly as `CheckIndexHeaderRecurse`
says):

- `R2 >= +0x10` (line 71/75/79's first guard) holds 8/8 (e.g. page 1: 0x3d88 >= 0x3c8c).
- `R2 − (+0x10) == count*4` holds **exactly** (not just `>=`) on all 8 pages, e.g. page 1:
  0x3d88−0x3c8c = 0x100 = 256 = 64*4, but count(+0x14)=0x3f=63 → 63*4=252=0xFC, **not** 256.

  Re-checking arithmetically with the parsed values: page1 R2−(+0x10) = 15752−15500 = 252 =
  63×4 = count×4 — matches exactly once computed correctly (0x3d88−0x3c8c = 0xFC = 252). All 8
  pages: 252/252, 12/12, 144/144, 8/8, 32/32, 8/8, 32/32, 28/28 — i.e. `R2 − (+0x10) == count×4`
  exactly, on 8/8 pages, meaning the offset table is always packed flush against the node's
  declared end with zero slack.

### (d) Conclusion

**R2 (+0x20..+0x23) is a little-endian u32: the node's total declared size in bytes** (header +
entry-table region), set once at node creation by `InitializeIndexHeader` (copied from the same
`param_2` that also seeds +0x10) and never rewritten afterward by any function read here. On every
sampled page it equals exactly `page_size − thoff`, i.e. "the rest of the page from the node header
to the page's end" — consistent with every node in this sample being sized to fill its page. The
value is used purely as a bound: `CheckIndexHeaderRecurse` requires it to dominate +0x10 (so the
offset table + free space can't exceed it) and to be dominated by the real externally-known buffer
size, and in all 8 samples it also exactly equals `(+0x10) + count×4`, i.e. the offset table runs
flush to it with no gap. Nothing in the evidence read bounds this field to "always == page_size −
thoff" in general — only that the one allocation pattern in InitializeIndexHeader (whatever
`param_2` the caller passes) happens to equal that on all 8 samples; a node occupying less than
the full remainder of its page is not ruled out by the code, just not observed.

---

## R1 = byte +0x0D (`_EMS_INDEX_IH_FLAGS`)

### (a) Who writes/reads it, width, file:line

**Write (initial) — `InitializeIndexHeader`**, `driver_export/node_header/InitializeIndexHeader/26100.9818.c:24,27-30`
(`refs.decomp.c:111901+`):

```
24:  this[0xd] = (_SmsIndexHeader)(undefined1)param_4;
...
27:  if ((*(uint *)(param_1 + 0x2c) & 2) == 0) {
28:    return;
29:  }
30:  this[0xd] = (_SmsIndexHeader)((undefined1)param_4 | 4);
```
`this[0xd]` is a **1-byte** store (`_SmsIndexHeader` indexed by byte offset). It is set from the
caller-supplied `param_4` (type `_EMS_INDEX_IH_FLAGS`, truncated to 1 byte), with bit 0x04
additionally forced on if the owning `_SmsPropertyDef`'s own flags (at the property-def's own
+0x2c) have bit 0x02 set.

**Write (clear) — `_SmsIndexHeader::RemoveOffsetEntries`**,
`win11_26100_9818_7113ffc2/refs.decomp.c:89467-89485`:
```
89478:  iVar1 = *(int *)(this + 0x14) - param_2;
89479:  *(int *)(this + 0x14) = iVar1;
89480:  if ((iVar1 == 0) || ((((byte)this[0xd] & 1) != 0 && (iVar1 == 1)))) {
89481:    this[0xd] = (_SmsIndexHeader)((byte)this[0xd] & 0xf7);
89482:    *(undefined8 *)(this + 0x18) = 0;
89483:  }
```
Reads bit0 (0x01) and clears bit 0x08 (`& 0xf7`), together with zeroing the 8-byte field at +0x18,
whenever the entry count (+0x14) drops to 0, or (on a node with bit0 set) drops to 1.

**Write (push-root) — `PushIndexRoot`**, `refs.decomp.c:222693+`, lines 222841 and 222849-222850:
```
222841:  CONCAT71((int7)(...),param_2[0xd]) & 0xfffffffd,     // new child's flags = old root's & ~0x02
...
222849:  (_EMS_INDEX_IH_FLAGS)CONCAT71((int7)(...),p_Var17[0xd]) &
222850:             0xfffffff7 | 1,0);                          // root (same page) reinit: & ~0x08 | 0x01
```
(second call clears bit 0x08 and sets bit 0x01, matching the independently-derived bit0/bit3
semantics below: the page becomes a non-leaf index node of Level+1 with no base-range value.)

**Reads — `CheckIndexHeaderRecurse`** (same export, line numbers as printed):
```
86:  if (((byte)param_1[0xd] & 1) == 0) {
87:    if (param_1[0xc] != (_SmsIndexHeader)0x0) { return 0xc0000518; }
...
91:  else if (0xf6 < (byte)((char)param_1[0xc] - 1U)) { return 0xc0000518; }
...
154: if ((iVar29 != 0) && (((byte)param_1[0xd] & 2) == 0)) { ... }
...
509: if ((((byte)param_1[0xd] & 2) == 0) && ((int)uVar30 == 0)) {
521:   this_00 = (_SmsIndexEntry *)(param_1 + *(ushort *)(param_1 + (uVar34 - 4)));
...
548:   uVar28 = _SmsIndexEntry::ToKey(this_00);
       cVar18 = (*pcVar37)(puVar38,param_3,uVar28);  (comparator call; fail -> 0xc0000518)
...
552: if (((*(uint *)(param_3 + 0x2c) & 2) != 0) && (((byte)param_1[0xd] & 8) != 0)) { ... }
575:   (((((byte)param_1[0xd] & 8) != 0 ||
576:     (bVar19 = CmsVolume::FormattedSinceVersion(this,0x30f), !bVar19)) ||
577:    (*(longlong *)(param_1 + 0x18) == 0)))) && ( ... checksum verify ... )
```

**Read — `BinarySearchIndex`** (17134, `driver_export/node_header/BinarySearchIndex/17134.c:26-28,32`):
```
26: if ((*(uint *)(*(longlong *)(this + 0x18) + 0x2c) & 1) == 0) {
27:   if (((*(uint *)(*(longlong *)(this + 0x18) + 0x2c) & 2) == 0) ||
28:      (((byte)(*(_SmsIndexHeader **)(param_2 + 0x30))[0xd] & 8) == 0)) {
        BinarySearchIndexInternal(...);
      }
      else {
32:     uVar1 = CmsTable::UseStreamIndexEntry((CmsTable*)this, *(_SmsIndexHeader**)(param_2+0x30));
        ... BinarySearchIndexInternalRange<0|1> ...
```

**Read — `MmsMoveIndexEntriesLow`**, `refs.decomp.c:97741+`, line 97784:
```
97784: if ((((*(uint *)(param_5 + 0x2c) & 2) == 0) || (((byte)param_4[0xd] & 8) == 0)) ||
          ((*(ushort *)(_Dst + 8) & 2) != 0)) { sVar3 = -1; }
       else { ... sVar3 = *(short *)(_Dst + uVar4) - *(short *)(param_4 + 0x18); }
```
(`param_4` here is the destination `_SmsIndexHeader*`, inferred from the surrounding code also
reading/writing `param_4+0x04/+0x10/+0x14`, the same fields as `AllocateIndexEntrySpace`/
`RemoveOffsetEntries`.)

**Read — `EnumerateWithCursor`** (`refs.decomp.c:39891`) and **`FUN_1401c5770`**
(`refs.decomp.c:373677-373696`), both with `p_Var4` explicitly cast from
`*(_SmsIndexHeader **)(... + 0xa0)`:
```
39891:  if (((byte)p_Var4[0xd] & 2) == 0) break;
373677: if (((byte)p_Var4[0xd] & 2) == 0) {
373678:   uVar17 = *(uint *)(p_Var4 + 0x14);
373679:   if (uVar17 < 2) { ... MmsGetFirstOrDeletedIndexEntry(...) }
373682:   else if (uVar17 - 2 < uVar17) {
            pSVar15 = p_Var4 + *(ushort*)(p_Var4 + (uVar17-2)*4 + *(uint*)(p_Var4+0x10));
          }
        }
        else { *(undefined8 *)(unaff_RDI + 8) = 0; *(undefined8 *)(unaff_RDI + 0x10) = 3; }
```

**Read — `_SmsIndexHeader::UseStreamIndexEntry`**, `refs.decomp.c:104354-104366` — does **not**
read +0x0D; it reads only the Level byte (+0x0C) and the owning property-def's own +0x2c bit
0x04 (`refs.decomp.c:104362`). Included here only because bit0x08's gates above call it right
after testing +0x0D's bit3 — it is a sibling test on different data, not another reader of R1.

### (b) Where the value comes from / what readers do with it, per settled bit

- **bit 0x01 (bit0).** Set at creation from the caller's `param_4` (`InitializeIndexHeader:24`,
  never forced by the property-def branch, which only ever touches bit 0x04). Tested in
  `CheckIndexHeaderRecurse:86-93` jointly with the Level byte at +0x0C: if bit0 is clear, +0x0C
  **must** be 0 (line 87, else `0xc0000518`); if bit0 is set, +0x0C must satisfy
  `(byte)(Level-1) <= 0xf6`, i.e. Level in `[1, 0xf7]` (line 91). So bit0 is the node's
  **index/non-leaf flag**, and the driver enforces bit0 ⟺ Level != 0.

- **bit 0x08 (bit3).** Gates, together with a bit on the *owning property-def* (its own +0x2c bit
  0x02), (i) in `CheckIndexHeaderRecurse:552-577` whether a per-entry sequential-offset check runs
  against the 8-byte field at +0x18, and whether the node's checksum-verify call is additionally
  conditioned on `FormattedSinceVersion(..,0x30f)` and on +0x18 being non-zero; (ii) in
  `BinarySearchIndex:27-35` (17134) and the same pattern re-used in later builds, which of two
  search strategies is used (`BinarySearchIndexInternal` vs. `BinarySearchIndexInternalRange<N>`,
  chosen via `UseStreamIndexEntry`); (iii) in `MmsMoveIndexEntriesLow:97784`, whether a moved
  entry's position is stored as a delta from +0x18 or as -1. `RemoveOffsetEntries:89480-89482`
  clears bit3 **and simultaneously zeroes the 8-byte +0x18 field** whenever the node's count drops
  to the point where +0x18 can no longer mean anything (0 entries on any node, or 1 entry on a
  bit0=1 / index node). No function read here ever sets bit3 except via `InitializeIndexHeader`
  inheriting it from the caller's `param_4` (`PushIndexRoot:222841` explicitly clears it on the new
  child, and also clears it when re-initializing the page as a higher-level index root,
  `refs.decomp.c:222850`). Net effect: **bit3 tracks whether +0x18 currently holds a meaningful
  (non-zero) base value**, used by entry-position/search code as "this node's entries are deltas
  from +0x18" (range/stream-style entries) vs. plain absolute entries.

- **bit 0x02 (bit1) — partially settled.** `CheckIndexHeaderRecurse:509-548`: when bit1 is clear
  (and the node's logical-entry index `uVar30` is 0, i.e. after the bit0-driven count adjustment
  the leaf has no "normal" entries left), the driver reads one 4-byte table slot **below** the
  current offset-table start (`param_1 + (+0x10 − 4)`, i.e. one slot past where `count` entries
  would stop), interprets it as an index entry, and calls a key comparator (`ToKey` +
  caller-supplied compare function) against it, failing the whole check if it mismatches. This
  slot sits exactly where the node's *very last possible* table slot (at +0x20 − 4, when count==0
  so +0x10==+0x20) would be — i.e., a boundary/"high key" entry that exists **outside** the
  `count` entries counted at +0x14. `EnumerateWithCursor:39891` and `FUN_1401c5770:373677-373696`
  both branch on the same bit when walking to a node's last real entry: bit1 clear → index the
  entry at `count-2` (skipping the trailing slot as not real data) or call
  `MmsGetFirstOrDeletedIndexEntry` if there are fewer than 2; bit1 set → skip straight to a
  "go to sibling" cursor state (`+8=0, +0x10=3`) without touching `count-1`. Net reading: **bit1
  gates whether the node carries one extra, uncounted boundary/high-key entry past its `count`
  real entries** — present (and validated) when bit1 is clear, absent when bit1 is set. Which
  polarity corresponds to "rightmost node of its B+-tree level" could not be nailed down with full
  confidence from the five supplied functions alone — `PushIndexRoot:222841` clears bit1 on a
  freshly created child that (at that instant) is the *only* node at its level, which is not
  obviously consistent with "bit1=1 means no extra entry / rightmost" unless that child is expected
  to immediately gain a right sibling in the broader split operation that calls `PushIndexRoot`
  (not itself one of the five supplied functions, so not read here). Flagging this as **not fully
  settled: the existence/role of the bit is settled, its exact name/polarity is not.**

- **bit 0x04 (bit2) — not settled.** The only place it is written is
  `InitializeIndexHeader:27-30`, copied from the *owning property-def's* own +0x2c bit 0x02 (a
  schema/table-definition-level characteristic, not anything computed from the node's own
  contents). No read of +0x0D bit 0x04 was found in any of `CheckIndexHeaderRecurse`,
  `AllocateIndexEntrySpace`, `BinarySearchIndex` (17134), `FindIndexHeaderInPage`,
  `RemoveOffsetEntries`, `MmsMoveIndexEntriesLow`, `PushIndexRoot`, `EnumerateWithCursor`, or
  `FUN_1401c5770` — the handful of other `[0xd] & 4` / `[0xd] | 4` hits in the full decompiled file
  (e.g. `refs.decomp.c:7176`, `:367047`, `:223861`) are on `CmsBPlusTable`-typed `this` pointers (a
  different, in-memory transaction/table object whose own field happens to sit at the same byte
  offset 0xd) — confirmed by their function context (`SetParentObjectId`,
  `UpdateObjectTableWorkerTableDeleted`, etc., all operating on `CmsBPlusTable*`/table-session
  state, not on-disk node buffers) — and are **not** this field. **Bit2's downstream effect is
  unknown from the evidence read.**

- **bits 0x10, 0x20, 0x40, 0x80 (bits 4-7) — not settled.** No read or write of these bits on a
  confirmed `_SmsIndexHeader*` was found anywhere in the material read.

### (c) Values on the 8 pages and a test of the reading

| page | R1 | bits (7..0) | bit0 (index?) | Level (+0x0C) | bit0⇄Level invariant | bit3 | +0x18 (lo32) | bit3⟺(+0x18≠0) |
|---|---|---|---|---|---|---|---|---|
| 1 | 0x02 | 0000 0010 | 0 | 0x00 | 0==0 → **OK** | 0 | 0x00000000 | clear & zero → **OK** |
| 2 | 0x03 | 0000 0011 | 1 | 0x01 | Level∈[1,0xf7] → **OK** | 0 | 0x00000000 | clear & zero → **OK** |
| 3 | 0x00 | 0000 0000 | 0 | 0x00 | 0==0 → **OK** | 0 | 0x00000000 | clear & zero → **OK** |
| 4 | 0x0f | 0000 1111 | 1 | 0x01 | Level∈[1,0xf7] → **OK** | 1 | 0x00027ffe | set & nonzero → **OK** |
| 5 | 0x04 | 0000 0100 | 0 | 0x00 | 0==0 → **OK** | 0 | 0x00000000 | clear & zero → **OK** |
| 6 | 0x0e | 0000 1110 | 0 | 0x00 | 0==0 → **OK** | 1 | 0x0001ffff | set & nonzero → **OK** |
| 7 | 0x07 | 0000 0111 | 1 | 0x01 | Level∈[1,0xf7] → **OK** | 0 | 0x00000000 | clear & zero → **OK** |
| 8 | 0x0c | 0000 1100 | 0 | 0x00 | 0==0 → **OK** | 1 | 0x000a23ff | set & nonzero → **OK** |

Both tests derived purely from the driver's own code (the bit0⇄Level pairing enforced at
`CheckIndexHeaderRecurse:86-93`; the bit3⟺(+0x18≠0) pairing enforced/maintained by
`RemoveOffsetEntries:89480-89482`) pass on **8/8 pages**, with no counter-example. Note also: all
8 R1 values are ≤ 0x0f (bits 4-7 all 0 on every sample), consistent with (but not proof of) bits
4-7 being currently unused.

Arithmetic check example (page 4, the clearest all-bits-but-one-set case): R1=0x0f=0b1111 →
bit0=1,bit1=1,bit2=1,bit3=1. Level(+0x0C)=0x01, in [1,0xf7] as bit0=1 requires — pass. +0x18 =
0x27ffe ≠ 0, as bit3=1 requires — pass.

### (d) Conclusion

**R1 (+0x0D) is a 1-byte flags field of type `_EMS_INDEX_IH_FLAGS`.**

- **bit 0x01 — settled.** Index/non-leaf flag: 0 ⟺ this node is a leaf (Level @ +0x0C == 0); 1 ⟺
  this is an interior/index node (Level in [1, 0xf7]). Enforced as a hard invariant by the driver's
  own corruption check (`CheckIndexHeaderRecurse:86-93`), and the invariant holds 8/8 on the
  sample.
- **bit 0x02 — existence/role settled, polarity not fully settled.** Gates whether the node
  carries one extra index entry beyond its `count` (+0x14) counted entries, located just past the
  counted range (consistent with a trailing "high key"/boundary entry used to bound keys from
  above and drive sibling navigation during cursor enumeration). Clear → the extra entry is present
  and validated via a key comparator; set → it is treated as absent and enumeration jumps straight
  to a "go to sibling" state. Which polarity is "rightmost node of its level" could not be
  confirmed beyond doubt from the supplied functions (see (b)).
- **bit 0x04 — not settled.** Only a write is visible (copied at node-creation time from the
  owning property-def's own flags), no read of it was found anywhere in the evidence available.
  Its effect on driver behaviour is unknown from this material.
- **bit 0x08 — settled.** Tracks whether the 8-byte field at +0x18 currently holds a meaningful,
  non-zero base value; 1 ⟺ +0x18 ≠ 0 on every one of the 8 sampled pages, and the field is cleared
  in lock-step with +0x18 being zeroed when a node's entry count collapses
  (`RemoveOffsetEntries:89480-89482`). Used by search/entry-move code to decide between plain and
  base-relative (range/stream) entry handling.
- **bits 0x10, 0x20, 0x40, 0x80 — not settled.** No read or write found in the evidence; all 8
  sampled pages have them clear, which is consistent with "unused" but not proven so by any code
  path read.

## Summary (for final message)

- R2 (+0x20, u32): node's declared total size in bytes, fixed at creation, equals
  `page_size − thoff` on all 8 pages (8/8 exact), bounded against +0x10 and the real buffer size by
  `CheckIndexHeaderRecurse`.
- R1 (+0x0D, u8, `_EMS_INDEX_IH_FLAGS`): bit0 = index/non-leaf flag, tightly paired with the Level
  byte at +0x0C (8/8 pages obey the pairing); bit3 = "has a non-zero base at +0x18" (8/8 pages
  obey this pairing too), used to pick range/stream-style entry handling; bit1 gates an extra,
  uncounted trailing boundary entry but its exact polarity/name is not fully pinned down; bit2 is
  written at creation from the schema but never read in any function available here; bits 4-7 show
  no activity at all in the evidence read.

Sat Nov 28 21:29:21 UTC 2026
