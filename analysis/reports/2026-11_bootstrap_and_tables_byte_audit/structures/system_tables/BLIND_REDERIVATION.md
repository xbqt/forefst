# Blind re-derivation of the six system-table byte ranges

Date (UTC, `date -u`): Sun Nov 29 20:42:56 UTC 2026

Method: only `BLIND_INPUT.json` (hex rows) and the two decompilations
(`win11_26100_9818_7113ffc2/refs.decomp.c`, build 10.0.26100.9818; `win10_e38fe4ac/refs_win10.decomp.c`,
build 10.0.17134.1) were read. No reference docs, errata, register, or prior reports were opened for this
task. All byte values below were recomputed directly from the JSON with a short Python snippet (shown
inline where useful); line numbers are from the two `.decomp.c` files.

---

## object 0x500

### Explain 1: key bytes +0x00..+0x01 and +0x02..+0x07 (all three rows, all four volumes)

The key is 8 bytes. Across every row/volume:

| key hex | +0x00..+0x01 (LE u16) | +0x02..+0x07 |
|---|---|---|
| `1005000000000000` | `0x0510` | `00 00 00 00 00 00` |
| `2005000000000000` | `0x0520` | `00 00 00 00 00 00` |
| `4005000000000000` | `0x0540` | `00 00 00 00 00 00` |

Identical in all four volumes (win11refstestmftecmd, win10refsmini, win10to11refs4g, labL_5) — 12/12 rows.

**Driver**: `RefsGetVolumeInfo` (win11 26100.9818, `refs.decomp.c:132999`, `RefsGetVolumeInfo @ 140098458`)
builds exactly this key to fetch the big volume-info row:
```
local_a8 = 0x520;
local_a0 = 8;
lVar3 = MsFindRow(*(undefined8 *)(param_1 + 0x18),*(undefined8 *)(param_2 + 0x68),&local_a0);
```
`0x520` is literally the `+0x00..+0x01` value found on disk for the `"2005..."` row. `RefsSetVolumeInfo`
(`refs.decomp.c:133954`, `RefsSetVolumeInfo @ 1400973c`/`local_68 = 0x520`) writes the same row back with
the same key constant. `0x500`/`0x501` are the well-known object ids for this whole table
(`InitializeVolumeInfoTable`, `refs.decomp.c:486098`, line 486136:
`MsInitializeWellKnownObjectId(0x500,&local_50);` immediately followed by
`MsInitializeWellKnownObjectId(0x501,&uStack_40);`), and `RefsSecurityInitialize`
(`refs.decomp.c:461095`) shows the same pattern one object-id step over for a *different* table (`0x530`,
below), confirming `+0x00..+0x01` of the key is a per-row **property/row-id** selector that the driver
addresses with a bare 16-bit (practically 2-byte, zero-extended to 8) literal, not a hash or a counter.
`+0x02..+0x07` (6 bytes) is always zero in every sample; no code path was found that writes a non-zero
value there, so it reads as reserved/padding of the 8-byte key.

**Conclusion**: the 8-byte key of object 0x500 ("Volume Info[rmation] Table" — see `InitializeVolumeInfoTable`)
is `{row-id: u16 at +0x00, reserved/zero: 48 bits at +0x02..+0x07}`. Row-id `0x510` = the volume label
(UTF-16LE string, length = name length; `"win11refstestmftecmd"`, `"minirefs"`, `"win10to11refs4g"`,
`"lab..."` decode correctly), row-id `0x520` = the 448-byte `_REFS_VOLUME_INFO` structure (matches the
0x1c0 size check in `RefsGetVolumeInfo`/`RefsSetVolumeInfo`), row-id `0x540` = a small 16-byte row (two
u64: `0x23`, `0x1` — not asked, not chased further). Confidence: HIGH (driver literal matches the on-disk
bytes exactly, 12/12 rows, two builds share the `0x1c0`-sized `_REFS_VOLUME_INFO` convention — see below).

### Explain 2: in the row whose key starts `2005`, the value's u64 at +0x90

| volume | u64 @ +0x90 | as FILETIME (1601 epoch) |
|---|---|---|
| win11refstestmftecmd | `0x01dcea7a11f8f51d` | 2026-05-23 06:04:52.271 |
| win10refsmini | `0x01dce390482a1d27` | 2026-05-14 10:56:13.979 |
| win10to11refs4g | `0x01dce527151ca2dc` | 2026-05-16 11:28:13.496 |
| labL_5 | `0x01dd6c9fd121c5be` | 2026-11-04 21:02:35.523 |

All four decode as plausible Windows FILETIMEs (high byte `0x01`, matching the `0x01dX...` range any
2020s-2026 FILETIME has). The immediately following u64 at +0xA0 is always a *slightly later* FILETIME
(minutes to about a day later, same volume), and +0x98 is always zero in every sample.

**Driver**: `SetAndGetVolumeTimes` (win11 26100.9818, `refs.decomp.c:486308`,
`SetAndGetVolumeTimes @ 1402e677c`; win10 17134, `refs_win10.decomp.c:265442`,
`SetAndGetVolumeTimes @ 1c016b9e4`) loads the same 0x1c0-byte `_REFS_VOLUME_INFO` row via
`RefsGetVolumeInfo` and then:
```
lVar3 = _DAT_fffff78000000014;                               // KUSER_SHARED_DATA.SystemTime (now)
if (_DAT_fffff78000000014 == *(longlong *)(p_Var5 + 0xa0)) { // (win10: puVar4[0x14])
    lVar3 = _DAT_fffff78000000014 + 1;                        // force strictly-increasing
}
*(undefined8 *)(param_2 + 0x200) = *(undefined8 *)(p_Var5 + 0x90);   // copied out, NEVER modified
*(undefined8 *)(param_2 + 0x208) = *(undefined8 *)(p_Var5 + 0x98);
*(undefined8 *)(param_2 + 0x210) = *(undefined8 *)(p_Var5 + 0x98);
*(undefined8 *)(param_2 + 0x218) = *(undefined8 *)(p_Var5 + 0xa0);
if ((*(uint *)(param_2 + 0x18) & 0x2000000) == 0) {
    *(longlong *)(p_Var5 + 0xa0) = lVar3;                     // +0xa0 IS bumped to "now"
    *(longlong *)(param_2 + 0x218) = lVar3;
    lVar1 = RefsSetVolumeInfo(param_1,param_2,p_Var5,'\x01');  // written back to the same 0x520 row
}
```
(win10 17134 body is byte-identical modulo field-index notation — `puVar4[0x12]`=+0x90, `puVar4[0x13]`=+0x98,
`puVar4[0x14]`=+0xA0.) +0x90 is only ever *read* and copied; +0xA0 is the only one of the three fields
that is read-modify-written (bumped to "now" and persisted) by this routine, which runs from the mount
path (`InitializeVolumeInfoTable`, `refs.decomp.c:486098`, which calls `SetAndGetVolumeTimes` at line
486215, right before building `FILE_FS_VOLUME_INFORMATION`/`RefsGetVolumeInformation` for
`IRP_MJ_QUERY_VOLUME_INFORMATION`, confirmed by the adjacent `*(wchar_t **)(param_3 + 0xd90) =
L"$STANDARD_INFORMATION";` literal at line ~486212). That exactly explains why +0x90 is close to, but
distinctly older than, +0xA0 in all four samples, and why +0x98 (never written here) stays zero.

**Conclusion**: +0x90 (u64) of the object-0x500 "2005" row is a **FILETIME that the driver treats as
fixed/original** — copied unchanged into the VCB field that (together with +0x98, duplicated into two
slots) feeds the volume's reported `FILE_FS_VOLUME_INFORMATION` times, while the adjacent +0xA0 field is
the one actually advanced ("now", monotonic) on every writable mount. Read most simply: **+0x90 is the
volume's creation/format time**, +0xA0 a last-mount/last-write-style timestamp that is bumped each
mount. Confidence: HIGH for "+0x90 is a FILETIME that is read but never written by this code path, while
+0xA0 is the one that gets bumped" (directly supported, two builds). Confidence: MEDIUM for the specific
label "creation time" (inferred from behavior and from being the value exposed first in the
`FILE_FS_VOLUME_INFORMATION`-building sequence; no string literal names the field).

---

## object 0x8

### Explain 1: the key (all rows)

All 4 volumes show the identical 6 keys, as 4-byte LE u32:

`0x0000017c (380), 0x0000017d (381), 0x0000017e (382), 0x0000017f (383), 0x00000180 (384), 0x00000181 (385)`

— a strictly consecutive run. Given each row's *value* also continues seamlessly from the previous row's
last byte (see below), the key is simply a **sequential row/page index** into one long logical array that
has been split into fixed-size table rows.

### Explain 2: the value of the row whose key is `00000000`

**Not found** — no row with key `00000000` is present for object 0x8 in any of the four volumes in the
supplied input (`BLIND_INPUT.json` lists only keys `0x17c..0x181` for this table, in every volume). There
is nothing to decode for this item from the given data.

### What the bytes of the given rows show (context for the key finding, not separately asked, but needed to support it)

Decoding each row's value as consecutive little-endian u16s, the values climb by exactly **+1** per
entry across the whole 6-row run (…`0xfbc1, 0xfbc2, 0xfbc3`… continuing unbroken into the next row…),
with one clean, reproducible exception inside the last row (key `0x181`): after `…,0xff3e,0xff3f,0xff40`
the sequence does **not** continue `0xff41…`; it instead repeats `0xff21,0xff22,…,0xff3a` (26 values) and
only then resumes the +1 run at `0xff5b`. `U+FF41..FF5A` is the Unicode "Fullwidth Latin small letter a-z"
block and `U+FF21..FF3A` is "Fullwidth Latin capital letter A-Z" — i.e. the table maps lowercase fullwidth
letters to their uppercase fullwidth counterparts and is the identity map everywhere else in this range.
That is the defining behavior of a **Unicode uppercasing table ($UpCase-style)**: identity for the vast
majority of code points, with explicit case-folding only where a lower/upper pair exists.

**Driver**: `MsGetVolumeUpcaseTable` (`refs.decomp.c:156151`) is called from `RefsGetVolumeInformation`
(`refs.decomp.c:486227`, called at line 486206) and asserts the table holds exactly `0x10000` (65536)
entries — the full UTF-16 code-unit space, matching a per-code-unit uppercase table:
```
MsGetVolumeUpcaseTable(*(undefined8 *)(param_3 + 0x70),&local_60,local_68,iVar7);
if (local_68[0] != 0x10000) { /* ... guard/panic ... */ }
```
`CmsVolume::InitializeUpcaseTable` (`refs.decomp.c:70183`) builds this table via
`MsCreateDurableFailoverTableObject` into a `CmsFailoverBPlusTable`, consistent with the table being one
of minstore's regular row/value system tables (as object 0x500/0x530 are) — but the literal well-known
object id used for *this* table was not found in `refs.decomp.c` (it is held in a `CmsVolume` member set
up before this function runs, not as a literal constant in the decompiled code reachable from here).

**Conclusion**: object 0x8's key is the table's **sequential row index** (HIGH confidence — directly
observed, contiguous across all 6 rows/4 volumes). The table itself is, from the byte evidence alone
(the Fullwidth-Latin case-folding exception), almost certainly the volume's **Unicode uppercase mapping
table ($UpCase)** — HIGH confidence from the bytes, MEDIUM from the driver (table-size check of 65536
entries supports it, but the literal object-id-to-"$UpCase" binding was not located in the given files).
The second explain item ("value of key `00000000`") is **not answerable**: that row is absent from the
supplied data.

---

## object 0xa

### Explain 1: the key (both rows, all four volumes)

4-byte LE u32: `0x00000000` and `0x00000001`, identical in all four volumes.

Row `0x00000000`'s value decodes (ASCII) as: **`"Logfile Information Table"`** — i.e. the table
self-describes its own name in row 0. (This matches the same self-naming convention used by the volume
label row of object 0x500, key `0x510` — a small, fixed "identity" row alongside the real data row.)

### Explain 2: in the row whose key is `01000000`, the value's u64 at +0x18

The 01000000 row is 48 bytes (6 u64 fields). Values (u64, LE):

| volume | +0x00 | +0x08 | +0x10 (=+0x08-+0x00) | +0x18 | +0x20 (=+0x18+1) | +0x28 |
|---|---|---|---|---|---|---|
| win11refstestmftecmd | 0x8000 | 0x18000 | 0x10000 | **0x18000** | 0x18001 | 0 |
| win10refsmini | 0x10000 | 0x30000 | 0x20000 | **0x30** | 0x31 | 0 |
| win10to11refs4g | 0x20000 | 0x40000 | 0x20000 | **0x30** | 0x31 | 0 |
| labL_5 | 0x8000 | 0x18000 | 0x10000 | **0x18000** | 0x18001 | 0 |

Two invariants hold over all four volumes with zero exceptions: `+0x10 == +0x08 - +0x00` (the third field
is exactly the difference of the first two), and `+0x20 == +0x18 + 1` (the fifth field is exactly the
fourth plus one).

**Driver**: `MlLogGetLogInfo` (win11 26100.9818, `refs.decomp.c:92295`; win10 17134,
`refs_win10.decomp.c:4179`, byte-identical logic in both builds) reads an **in-memory log object** at the
exact same relative offsets +0x18 and +0x20 as a *begin/end block-number pair*, multiplying by a block
size at +0xe50 to produce byte lengths:
```
if (param_2 != 0) { *param_2 = *(undefined8 *)(param_1 + 0x18); }   // "begin"
if (param_3 != 0) { *param_3 = *(undefined8 *)(param_1 + 0x20); }   // "end"
...
lVar3 = ((ulonglong)*(uint *)(param_1 + 0x20) - (ulonglong)*(uint *)(param_1 + 0x18))
        * (ulonglong)*(uint *)(param_1 + 0xe50);
```
This in-memory structure is a *different, much larger* object (its control-area counterpart, read via
`LogCoreReadControlArea` inside `MlLogOpenLog`, `refs.decomp.c:284289`, is 0xe48 bytes — far bigger than
our 48-byte on-disk row), so this is not a byte-for-byte dump of that structure. What is notable, and is
driver evidence rather than coincidence, is that the **same relative offsets (+0x18, +0x20) hold a
begin/end pair** in both places: the in-memory log-info accessor and this persisted 48-byte
"Logfile Information Table" row. Combined with the arithmetic identity `+0x20 == +0x18 + 1` found on
every sample, the pair reads as a **begin/next-block (or begin/end) marker for the log's extent**, in
block units whose size differs by volume (large values like `0x18000`/`0x18001` versus small values like
`0x30`/`0x31` depending on the volume's cluster/log-block size) — consistent with +0x00/+0x08/+0x10 being
the log's byte-range (start, end, size = end-start) and +0x18/+0x20 being the same range re-expressed in
block units.

**Conclusion**: the `0x00000001` row of object 0xa ("Logfile Information Table") records the metadata
log's own geometry: a byte start/end/size triple at +0x00/+0x08/+0x10, and a parallel
begin/end-block-number pair at +0x18/+0x20. The u64 at **+0x18 is the log's current begin block number**
(matched in both samples by +0x20 being exactly one more, i.e. the end/next block). Confidence: MEDIUM —
the arithmetic relationships are exact and reproducible across all four volumes (HIGH on the bytes side),
and the offset match with `MlLogGetLogInfo`'s in-memory begin/end fields is suggestive and cross-build
consistent, but no code was found that reads this specific 48-byte on-disk row directly into that
in-memory structure, so the exact semantic label ("begin block of the log") is an inference, not a
literal driver statement.

---

## object 0xd

### Explain 1: the removed row's key bytes +0x08..+0x0F

Key (16 bytes, labL_5 only): `02000000000000000b07000000000000`

- +0x00..+0x07 (u64 LE) = `2`
- **+0x08..+0x0F (u64 LE) = `0x070b` = `1803`**

### Explain 2: the removed row's value (what it is)

The value is 1136 bytes — far larger and structurally different from every other row seen in this audit
(which are all small, fixed-size records). Walking it:

- It is **not** a single flat attribute record: it contains many repeated 4-byte markers `0x80000002` and
  recurring `0x28` (40)-sized sub-blocks, i.e. it looks like a **page made up of several embedded
  sub-structures**, not one row.
- It contains a readable UTF-16LE string at offset 0x150: **`"labLsnap"`** (6c 00 61 00 62 00 4c 00 73
  00 6e 00 61 00 70 00).
- It contains four 8-byte values that decode as plausible Windows FILETIMEs (high byte `0x01`, `dd`
  range matching 2026): three of them identical, `0x01dd646d2a42ea7e` (at offsets 0x24, 0x30, 0x3c), and
  one slightly different, `0x01dd646d30ed0d63` (at offset 0x28) — i.e. three matching timestamps and one
  that differs by a few seconds, the classic signature of a **freshly-created, unmodified object's
  Create/Change/Access times being equal and its Modify (or vice versa) time being marginally earlier or
  later**.
- No Windows SID pattern (the `01 05 00 00 00 00 00 05 15 00 00 00...` signature seen repeatedly in object
  0x530's values, below) is present anywhere in this value — checked directly, not present.
- It ends with the repeated sentinel `2800ffff 2800ffff 2800ffff 8800ffff`, consistent with an
  end-of-used-space / free-space marker pattern rather than live data.

**Driver**: no code in `refs.decomp.c` or `refs_win10.decomp.c` was found that creates, reads, or writes
object id `0xd` by that literal (`WellKnownObjectId(0xd,...)` and similar patterns were searched and not
found in either file) — **not found**.

**Conclusion**: the key's +0x08..+0x0F is a u64 = **1803** — most simply read as a secondary/child
identifier (page number, row ordinal, or similar) paired with a u64 "2" at +0x00..+0x07 (a
table/stream/type selector). Confidence: HIGH that the bytes decode to exactly 1803, LOW on what "1803"
indexes (not determinable from the driver files given). The removed value is, from the bytes alone, best
described as a **multi-entry index/data page (not a single row)** holding the directory/metadata record(s)
for an object literally named **"labLsnap"** (consistent with a ReFS snapshot or similarly-named child
object, given the volume's own name is "labL_5" and this value's FILETIMEs fall in the same window as
that volume's own volume-info and object-0x30 timestamps seen elsewhere in this audit), with timestamp
fields matching a just-created, not-yet-modified object. Confidence: MEDIUM on "it is a page of multiple
sub-records containing one object's metadata named labLsnap" (bytes-grounded); LOW/"not found" on the
exact table/record-type semantics, since no driver code for object 0xd was located.

---

## object 0x30

### Explain 1: in the 80-byte values, the u64 at +0x08

Every sampled row's **value begins with an exact copy of its own 16-byte key** (verified for all 80-byte
and 44-byte rows, all volumes, 0 exceptions: `value[0:16] == key[0:16]`). Since the key's own +0x08..+0x0F
is the row's small "sub-type" selector (observed values: 0, 1, 5, 0x14, 0x15, 0x22/0x34), the value's u64
at +0x08 is, for every 80-byte row sampled, simply that same sub-type value echoed back:

| volume | key sub-id | value +0x08 (u64) |
|---|---|---|
| win11refstestmftecmd | 0 | 0 |
| win11refstestmftecmd | 1 | 1 |
| win11refstestmftecmd (2nd group) | 0 | 0 |
| win10to11refs4g | 0 | 0 |
| win10to11refs4g | 1 | 1 |
| labL_5 (both groups) | 0 / 1 | 0 / 1 |

Only sub-ids 0 and 1 appear with 80-byte values in the given sample, and in every one of the 6 such rows
value+0x08 exactly equals key+0x08. No driver code specific to object 0x30 was located (no literal
`0x30` well-known-object-id creation was found in either decompiled file), so this is a pure byte-level
finding.

**Conclusion**: the u64 at +0x08 of the 80-byte values is **the row's own key (sub-type) field, restored
at the head of the value** — i.e. a self-describing "row echoes its key" convention (the same convention
seen on object 0xa's self-named row and, in modified form, on object 0x530 below). It is not independent
data; it duplicates what +0x08 of the *key* already says. Confidence: HIGH (0 exceptions across all
sampled 80-byte rows).

### Explain 2: in the 44-byte values, the bytes +0x22..+0x27

In every 44-byte value sampled (7 rows, 3 volumes: win11refstestmftecmd sub 5/0x14/0x15,
win10to11refs4g sub 5/0x22, labL_5 sub 0x14/0x15), bytes +0x22..+0x27 are **all zero** (`00 00 00 00 00
00`). Looking at the full 8-byte field they belong to (+0x20..+0x27, u64 LE): it is **`0x128` (296)
in every single one of the 7 rows**, regardless of volume or sub-type. Since 296 fits in the low 2 bytes
(`28 01` at +0x20/+0x21), bytes +0x22..+0x27 are simply the all-zero high 48 bits of that constant.

No driver code for object 0x30 was located, so there is no code-level confirmation of what the constant
`0x128` represents.

**Conclusion**: bytes +0x22..+0x27 of the 44-byte values hold the **high-order (always-zero) bytes of a
fixed 64-bit constant, `0x128` (296), that is identical across every sampled 44-byte sub-row of this
table regardless of volume or sub-type** — i.e. a shared schema/record-type constant rather than
per-instance data. Confidence: HIGH that the bytes are constant and zero in this range (0 exceptions, 7/7
samples); LOW/"not found" on what the constant 296 denotes (no driver code for object 0x30 located in the
given files).

(Context, not separately asked: the 16-byte keys of object 0x30 are `{FILETIME-like u64 at +0x00..+0x07,
small sub-type u64 at +0x08..+0x0F}`; several rows sharing the same leading FILETIME form a "group",
matching the per-group FILETIMEs seen on object 0xd's removed-row value and on object 0x500's own +0x90
row — but the table's identity/object-0x30 itself could not be pinned to specific driver code in the
given files.)

---

## object 0x530

### Explain 1: the key's u32 at +0x08

Key is 16 bytes: `{Length: u64 @0x00, u32 @0x08, Hash: u32 @0x0C}`. Across every row of every volume
(24/24 rows, 4 volumes): **the u32 at +0x08 is always `0x00000001`** — never anything else, regardless of
the descriptor's length or hash.

### Explain 2: the value's u32 at +0x00

Also checked for all 24 rows: **value+0x00 (u32) always exactly equals key+0x0C (u32)** — i.e. the
value's first 4 bytes are the row's own Hash field, echoed from the key. (Also observed, not separately
asked: value+0x04 is likewise always `0x00000001`, and value+0x08 always equals key+0x00 (Length) — the
value's first 12 bytes are a full echo of the whole 16-byte key, reordered as `{Hash, 1, Length}` instead
of the key's own `{Length, 1, Hash}` order, after which the raw security-descriptor bytes follow,
including recognisable Windows SIDs, e.g. `01 05 00 00 00 00 00 05 15 00 00 00 ...` = `S-1-5-21-...`.)

**Driver**: `RefsSecurityInitialize` (`refs.decomp.c:461095`, win11 26100.9818) creates object `0x530`
("ProtogonSecurity.c") as the security-descriptor table:
```
MsInitializeWellKnownObjectId(0x530,&local_20);
...
lVar1 = MsCreateDurableTableObject(&local_28,*(undefined8*)(param_1+0x18),&local_20,...);  // sub-object 2
...
lVar1 = MsCreateDurableTableObject(&local_28,*(undefined8*)(param_1+0x18),&local_20,...);  // sub-object 1
```
(two durable table objects are created under the same well-known id, consistent with a data stream +
an index/lookup stream, mirroring NTFS's $Secure's $SDS/$SDH/$SII split.) The insertion path,
`RefsSecurityAddDescriptorToTable` (`refs.decomp.c:460758`, signature
`RefsSecurityAddDescriptorToTable(IRP_CONTEXT*, CmsTable*, struct _SECURITY_HASH_KEY, void*, ULONG)`),
builds its row key from a `_SECURITY_HASH_KEY` value by swapping its high/low 32-bit halves before the
insert:
```
local_res18[0] = (param_3 << 0x20) + (param_3 >> 0x20);   // swap hi/lo 32-bit halves of the hash-key
...
local_20 = local_res18;  local_18 = param_5;  local_28 = 8;  local_10 = param_4;
lVar1 = MsInsertRow(*(undefined8 *)(param_1 + 0x18),param_2,&local_28,0x32);
```
This confirms the table's key is explicitly built from a combination of **a hash and a fixed-size
companion field**, swapped in order between its "natural" in-memory form and its on-disk form — matching
the byte-level finding that the on-disk key's trailing 8 bytes are `{const=1, Hash}` while the leading 8
bytes (Length) and the value's reordering to `{Hash, const=1, Length}` are exactly the kind of
"swap/reorder for the wire" operation this function performs. The exact table this particular call
targets (vs. the primary descriptor table that was actually sampled) could not be confirmed — no caller
of `RefsSecurityAddDescriptorToTable` was found in the given files, so the swap code is supporting, not
conclusive, evidence for the ordering.

**Conclusion**: the key's u32 at +0x08 is a **fixed constant, `1`**, present on every single security
table row sampled (24/24, all 4 volumes) — most simply read as a type/format/version tag for this row
kind (e.g. "resident security-descriptor row = 1"), not a variable identifier. Confidence: HIGH that it
is constant = 1 (bytes); MEDIUM on "it's a type/version tag" (driver shows this table's keys are built
from a hash-plus-fixed-field combination, consistent with, but not literally naming, this tag).
The value's u32 at +0x00 is the row's own **Hash, copied from the key into the head of the value** — the
same "row echoes its key" convention seen on objects 0xa and 0x30, letting a consumer that has only the
value bytes (no key) recover the hash without re-hashing the descriptor. Confidence: HIGH (0 exceptions,
24/24 rows).

---

# One line per listed byte range

- object 0x500, key +0x00..+0x01 (all 3 rows): row-id selector within the Volume Info Table — 0x0510 (volume label), 0x0520 (448-byte `_REFS_VOLUME_INFO`), 0x0540 (16-byte misc row); matches `RefsGetVolumeInfo`'s literal `0x520` key. HIGH confidence.
- object 0x500, key +0x02..+0x07 (all 3 rows): always zero — reserved/padding of the 8-byte key. HIGH confidence.
- object 0x500, "2005" row value u64 @+0x90: a FILETIME that `SetAndGetVolumeTimes` only ever reads (never bumps), copied out to feed `FILE_FS_VOLUME_INFORMATION`; read as the volume's creation/format time. HIGH confidence it is a static, never-bumped FILETIME; MEDIUM on the "creation time" label.
- object 0x8, key (all rows): sequential row/page index (0x17c..0x181, +1 each row). HIGH confidence.
- object 0x8, value of key 00000000: NOT FOUND — no such row is present in the supplied data for this table.
- object 0xa, key (both rows): 0x00000000 (self-naming row = ASCII "Logfile Information Table") and 0x00000001 (the log's geometry row). HIGH confidence.
- object 0xa, "01000000" row u64 @+0x18: the log's begin block number, paired with +0x20 = begin+1 (end/next block); matches the same relative offsets `MlLogGetLogInfo` uses for its in-memory begin/end block pair. MEDIUM confidence on the exact label, HIGH on the arithmetic pattern.
- object 0xd, removed-row key +0x08..+0x0F: u64 = 1803 — a secondary/child identifier paired with a u64 "2" selector at +0x00..+0x07; driver code for object 0xd not found. HIGH confidence on the number, LOW on what it indexes.
- object 0xd, removed-row value: a 1136-byte multi-entry index/data page (not a flat row) holding the metadata (including matching Create/Change/Access FILETIMEs and one differing Modify-like time) for an object literally named "labLsnap"; no SID present. MEDIUM confidence; table identity for object 0xd not found in the driver.
- object 0x30, 80-byte values u64 @+0x08: the row's own key sub-type field, echoed back at the head of the value (0 or 1, matching the key). HIGH confidence; object 0x30's table identity not found in the driver.
- object 0x30, 44-byte values bytes +0x22..+0x27: always zero — the high 48 bits of a fixed 64-bit constant 0x128 (296) shared by every 44-byte sub-row regardless of volume/sub-type. HIGH confidence on constancy; LOW/not found on meaning.
- object 0x530, key u32 @+0x08: fixed constant = 1 on every row/volume (24/24) — a type/version tag for this security-descriptor row kind; table confirmed as the Security Descriptor table (`RefsSecurityInitialize`, object 0x530, ProtogonSecurity.c). HIGH confidence on constancy, MEDIUM on "type/version tag" label.
- object 0x530, value u32 @+0x00: always equals the key's Hash field (+0x0C) — the value echoes its own key's hash at its head. HIGH confidence.
