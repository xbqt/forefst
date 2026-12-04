Sat Nov 28 21:31:52 UTC 2026

# Blind re-derivation: `_SmsIndexRoot` descriptor, ranges R1 (0x00-0x03) and R2 (0x10-0x13)

Inputs used: `BLIND_BYTES_FULL.txt` (8 root pages); decompiled driver code under
`analysis/reports/v1.14.2/driver_export/table_root/{CreateIndex,PrepareWriteRoot,MsParseEmbeddedTableInfoFromRow}/`
and `analysis/reports/v1.14.2/driver_export/node_header/FindIndexHeaderInPage/`; full mass decompilations
`win10_e38fe4ac` (17134) and `win11_26100_9818_7113ffc2` (26100.9818) consulted for cross-checks.
No file under `audit_table_root/`, `audit_node_header/`, `registry/`, `census/`, `forclaude/`, `forefst*/`
or `v1.13.2/` was opened.

All offsets below are relative to the descriptor start, which the byte dump places at page-offset 0x50
(so e.g. desc+0x00 is at absolute page offset 0x50, desc+0x10 is at absolute page offset 0x60).

## Extracted bytes, all 8 pages

| page | desc+0x00..03 (R1) | desc+0x04..07 | desc+0x0C..0F | desc+0x10..13 (R2) | R2==+0x0C? |
|---|---|---|---|---|---|
| 1 | `28 02 00 00` = 0x00000228 | `28 00 00 00` | `c0 e0 00 00` = 0x0000e0c0 | `c0 e0 00 00` = 0x0000e0c0 | yes |
| 2 | `28 02 00 00` = 0x00000228 | `28 00 00 00` | `30 e0 00 00` = 0x0000e030 | `30 e0 00 00` = 0x0000e030 | yes |
| 3 | `28 02 00 00` = 0x00000228 | `28 00 10 e0` (anomalous, not analysed here) | `10 e0 00 00` = 0x0000e010 | `10 e0 00 00` = 0x0000e010 | yes |
| 4 | `f0 00 00 00` = 0x000000f0 | `28 00 00 00` | `60 e0 00 00` = 0x0000e060 | `60 e0 00 00` = 0x0000e060 | yes |
| 5 | `28 02 00 00` = 0x00000228 | `28 00 00 00` | `40 e0 00 00` = 0x0000e040 | `40 e0 00 00` = 0x0000e040 | yes |
| 6 | `28 02 00 00` = 0x00000228 | `28 00 00 00` | `b0 e0 00 00` = 0x0000e0b0 | `b0 e0 00 00` = 0x0000e0b0 | yes |
| 7 | `28 02 00 00` = 0x00000228 | `28 00 00 00` | `00 e1 00 00` = 0x0000e100 | `00 e1 00 00` = 0x0000e100 | yes |
| 8 | `28 02 00 00` = 0x00000228 | `28 00 00 00` | `80 e0 00 00` = 0x0000e080 | `80 e0 00 00` = 0x0000e080 | yes |

R1 is 0x228 (552) on 7 of 8 pages and 0xf0 (240) on page 4 only — it is a per-table value, not a constant.
R2 is bit-identical to desc+0x0C on 8 of 8 pages, and every one of those shared values is an exact multiple
of 4 (see test below).

---

## R1 — desc+0x00..0x03 (4 bytes)

### (a) Functions / builds that write or read it

**Write**, `CmsBPlusTable::CreateIndex`, 17134, file
`analysis/reports/v1.14.2/driver_export/table_root/CreateIndex/17134@1c00415b0.c`:

- line 141: `*(uint *)local_78 = *(int *)(*(longlong *)(this + 0x18) + 0x1c) + 0x28;`
  (`local_78` is typed `_SmsIndexRoot *`, i.e. the descriptor pointer; this stores a u32 at desc+0x00.)
- line 181 (same function, same path): `p_Var23 = (_SmsIndexHeader *)(local_78 + *(uint *)local_78);`
  (`p_Var23` is typed `_SmsIndexHeader *`, the node header pointer.)

**Read**, `CmsCompositeBase::FindIndexHeaderInPage`, build 26100.9818, file
`analysis/reports/v1.14.2/driver_export/node_header/FindIndexHeaderInPage/26100.9818.c`, lines 41-44:

```
if (*(CmsCompositeBase **)(*(longlong *)(param_2 + 0x60) + 0x70) == this) {
    p_Var4 = (_SmsIndexHeader *)
             ((ulonglong)*(uint *)(*(longlong *)(param_2 + 0x68) + 0x50) +
             *(longlong *)(param_2 + 0x68) + 0x50);
}
```

Here `param_2` is the `SmsPage *`, `*(longlong*)(param_2+0x68)` is the page's mapped data buffer
(call it `pageBase`). `*(uint *)(pageBase + 0x50)` reads the u32 at page+0x50 — exactly R1 — and the
function's result is `pageBase + 0x50 + R1`. Width: 4 bytes (`*(uint *)` cast) in both citations.

Two independent functions, two different builds (17134 and 26100.9818), one on the "create new root"
side and one on the generic "find the node header given a page" side, agree on the same read/write
pattern.

### (b) Where the value comes from, and what readers do with it

On the write side, R1 = `*(this+0x18 + 0x1c)` (a per-table geometry value, call it `extra`) + `0x28`
(line 141). 0x28 (40 decimal) is also the value independently observed at desc+0x04 on 7/8 pages, i.e.
the descriptor's own declared size — so R1 is built as (sizeof-descriptor) + (some table-specific extra
byte count), not a fixed constant.

On the read side (both functions), R1 is used as a **byte offset added to the descriptor's own address
(page+0x50)** to land on the `_SmsIndexHeader` (node header) that follows the descriptor in the same
page. It is never treated as a cluster/LCN quantity, a count, or a flag field in either citation — only
as an offset used in pointer arithmetic.

### (c) Value on each page and a test of the reading

Computed node-header address = page-offset 0x50 + R1. Testing against the raw bytes: a node header's
first 4 bytes are elsewhere observed in this same dump to read `28 00 00 00` (0x28 = 40) at the very
start of every node header region that is visible past the descriptor (this is the one per-page
regularity visible at the tail of every page in the dump, right after the trailing run of `00` bytes).

| page | R1 | predicted node-header offset (0x50+R1) | bytes at that absolute offset | match |
|---|---|---|---|---|
| 1 | 0x228 | 0x278 | `28 00 00 00 78 2b 00 00` | starts `28 00 00 00` — yes |
| 2 | 0x228 | 0x278 | `28 00 00 00 08 01 00 00` | yes |
| 3 | 0x228 | 0x278 | `28 00 00 00 08 01 00 00` | yes |
| 4 | 0xf0  | 0x140 | `28 00 00 00 f0 0b 00 00` | yes |
| 5 | 0x228 | 0x278 | `28 00 00 00 68 35 00 00` | yes |
| 6 | 0x228 | 0x278 | `28 00 00 00 38 03 00 00` | yes |
| 7 | 0x228 | 0x278 | `28 00 00 00 28 00 00 00` | yes |
| 8 | 0x228 | 0x278 | `28 00 00 00 50 00 00 00` | yes |

8/8 pages: the byte immediately at `page+0x50+R1` is `28 00 00 00`, the recognizable leading field of the
node header, for both the "normal" value 0x228 (pages 1,2,3,5,6,7,8) and the outlier 0xf0 (page 4, whose
page is otherwise laid out identically but with far less embedded extent/entry data before its node
header, consistent with `extra` at this+0x18+0x1c being smaller for that table). Arithmetic check for
page 4: 0x50 + 0xf0 = 0x140, and the dump line at `0140:` begins `28 00 00 00 f0 0b 00 00 ...` — exact.

### (d) Conclusion

R1 (desc+0x00..0x03) is a **4-byte unsigned integer, type: byte offset / relative pointer**, measured
from the start of the `_SmsIndexRoot` descriptor (page+0x50) to the start of the page's `_SmsIndexHeader`
(node header). It is written as `(table-specific extra size at this+0x18+0x1c) + 0x28` at index-creation
time (`CreateIndex`, 17134@1c00415b0.c:141) and consumed identically — `descriptor_base + R1` — both
immediately afterward in the same function (line 181) and independently in the general-purpose
`FindIndexHeaderInPage` on a different build (26100.9818.c:41-44). The disk bytes at `page+0x50+R1` begin
with the node header's recognizable leading field (`28 00 00 00`) on all 8 sample pages, including the
one page (page 4) whose R1 differs from the rest (0xf0 vs 0x228), which is strong, build-independent
confirmation.

**Not settled:** what exactly `this+0x18+0x1c` represents (I did not have `CreateIndexRoot`, the callee
that actually allocates/fills that region, in the supplied inputs) — i.e. *why* the extra byte count is
0x200 for 7 of the 8 tables and 0xc8 for the table on page 4. I can state what the extra bytes are used
for (room between the descriptor and the node header, apparently holding extent/entry data for the
table's root bucket) but not a byte-level breakdown of that region, since that goes beyond R1 itself.

---

## R2 — desc+0x10..0x13 (4 bytes)

### (a) Functions / builds that write or read it

**Write**, `CmsBPlusTable::CreateIndex`, 17134, same file as above, lines 167-169:

```
uVar7 = 0x28;
*(uint *)(local_78 + 0xc) = *(uint *)(*(longlong *)(this + 0x18) + 0x10);
*(uint *)(local_78 + 0x10) = *(uint *)(*(longlong *)(this + 0x18) + 0xc);
```

`local_78 + 0x10` is desc+0x10 = R2; it is assigned from `*(this+0x18 + 0xc)` (a per-table/schema field),
width u32 (`*(uint *)` cast). Note the companion field desc+0x0C is assigned, in the same two lines, from
the *other* schema offset (`this+0x18+0x10`) — the two source offsets are swapped relative to the two
destination offsets.

**Read/validate**, same function, lines 296-297 (the "open/attach an existing root" branch, reached via
`CmsCowRootComposite::PinRoot` at line 266-274, as opposed to the "create new root" branch above):

```
if ((*(uint *)(local_78 + 0xc) != *(uint *)(*(longlong *)(this + 0x18) + 0x10)) ||
   (*(uint *)(local_78 + 0x10) != *(uint *)(*(longlong *)(this + 0x18) + 0xc))) {
  lVar6 = -0x3ffffff3;
  goto LAB_1c004198d;
}
```

`-0x3ffffff3` as a 32-bit value is `0xC000000D` (STATUS_INVALID_PARAMETER as an NTSTATUS bit pattern) —
i.e. a mismatch here makes `CreateIndex` reject the existing on-disk root outright.

**Cross-build confirmation**, `CmsBPlusTable::CreateIndex`, build 26100.9818, file
`analysis/reports/v1.14.2/driver_export/table_root/CreateIndex/26100.9818@140075b10.c`, lines 103-104
(same shape, different local variable name `p_Var14` for the descriptor pointer):

```
if ((*(uint *)(p_Var14 + 0xc) == *(uint *)(*(longlong *)(this + 0x18) + 0x10)) &&
   (*(uint *)(p_Var14 + 0x10) == *(uint *)(*(longlong *)(this + 0x18) + 0xc))) {
```

Same two offsets (desc+0xC, desc+0x10), same two schema source offsets (this+0x18+0x10, this+0x18+0xc),
same crossed pairing, same u32 width, now written as a positive match test instead of a mismatch-reject
test — this is the identical check, confirmed independently on a second build 8 major driver revisions
later.

### (b) Where the value comes from, and what readers do with it

The value does not come from the page or from an address computed off the page (unlike R1); it comes
from a **table-level in-memory object** reached via `this+0x18` (a pointer at a fixed offset of the
`CmsBPlusTable` object), at byte offsets +0xc and +0x10 of that object. I do not have the decompiled
source of whatever populates `this+0x18` itself (not in the supplied inputs), so I cannot name that
struct or its field semantics beyond "two adjacent u32 table/schema parameters."

What the driver does with R2 is strictly **compare, never compute an address from it**: on creating a
brand new root, R2 is initialized by copying one of these two schema fields in; on re-opening an
already-existing root (the common "attach to an on-disk table" path), R2 (and its partner desc+0x0C) are
checked against the current in-memory schema's expected values, and any mismatch is treated as
unacceptable (an error status is returned and the index is not used). This is a **structural/identity
validation field**, not an offset and not obviously a size.

### (c) Value on each page and a test of the reading

As tabulated above, on every one of the 8 pages, desc+0x10 is byte-identical to desc+0x0C. Treating the
shared 32-bit value as a cluster count (the pages are all 16384 bytes = 4 clusters at a 4096-byte cluster
size) and dividing by 4:

| page | R2 (=desc+0x0C) | value/4 |
|---|---|---|
| 1 | 0x0000e0c0 (57536) | 14384 |
| 2 | 0x0000e030 (57392) | 14348 |
| 3 | 0x0000e010 (57360) | 14340 |
| 4 | 0x0000e060 (57440) | 14360 |
| 5 | 0x0000e040 (57408) | 14352 |
| 6 | 0x0000e0b0 (57520) | 14380 |
| 7 | 0x0000e100 (57600) | 14400 |
| 8 | 0x0000e080 (57472) | 14368 |

8/8 values divide evenly by 4 (no remainder), and all 8 cluster
numbers fall in a tight band (14340-14400, a span of 60 clusters) — consistent with 8 small root-bucket
tables whose root pages were allocated close together in the same region of the volume. This is the
behavior expected of a **page/extent location value** (an LCN or VCN of a 4-cluster-aligned page), not of
a small fixed geometry constant (e.g. a key or row size), which would be expected to repeat a handful of
small values (such as 0x18, 0x28, 0x50) rather than cluster-granular numbers in the tens of thousands that
differ page-to-page.

### (d) Conclusion

R2 (desc+0x10..0x13) is a **4-byte unsigned integer**, read and written exclusively by comparison/copy
against a table-level in-memory schema field (`this+0x18+0xc`), never used as a pointer or byte-offset
arithmetic operand in any of the three cited sites. It forms a validated pair with its neighbour at
desc+0x0C (each checked independently, with the two source schema offsets swapped between the two
destination descriptor offsets), and on every one of the 8 sampled pages it is bit-identical to desc+0x0C,
with the shared value being an exact multiple of 4 and landing in a narrow band of plausible cluster
numbers for these small test tables. My best-supported reading: R2 and desc+0x0C together encode this
root page's own storage location (a VCN/LCN-style pair for its single, unfragmented extent), which the
driver uses on table attach/create to assert that the loaded root page is the one the table object
expects — i.e. an identity/placement check rather than a navigational field (no code in any of the three
citations uses it to go anywhere).

**Not settled:**
- Which of the two fields (desc+0x0C vs desc+0x10) is "VCN" and which is "LCN" (or whether that naming
  even applies) — the decompiled code only shows two schema-object offsets (+0xc, +0x10) copied in
  crossed order into the two descriptor offsets, with no field names or type information recovered for
  the `this+0x18` object in the supplied inputs.
- Whether the two fields are *always* equal by construction (e.g. because these are single-page,
  unfragmented root buckets where VCN trivially equals LCN for their one extent) or whether the equality
  I observed is a property of this particular 8-page sample rather than a structural invariant — all 8
  sample pages are single-page roots, so I have no page in this sample where the two differ and no
  contrary case to test.
- The identity of the `this+0x18` object and the meaning of its other offsets referenced nearby (+0x08,
  +0x18, +0x1c) was not resolved — `CreateIndexRoot`, the function that actually populates the region
  between the descriptor and the node header (and plausibly initializes this schema object), was not
  among the supplied inputs.

Sat Nov 28 21:38:03 UTC 2026
