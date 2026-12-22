# Heat Engine Table

The heat engine table (OID 0x30, schema 0xe130) holds the I/O metrics of the driver's heat engine, by 10-minute
generation.

Present from v3.10 onwards. The driver creates it at mount when it is absent, so an upgraded volume gets it at its
first mount by a Windows 11 24H2 driver or one of the first three Insider builds (the Windows 11 23H2 driver was not read for it).

The driver's heat engine (`CmsVolumeHeatEngine`) keeps its I/O metrics there one generation at a time: a generation
is opened every 600 seconds by default and kept when the volume had I/O in it, and a dismount closes one more.

The engine keeps as many generations as its history window holds, the window divided by the generation length (720
with the defaults: five days of 10-minute generations); the oldest are trimmed.

The window, the generation length and the number of metric records each container keeps (20 by default) are the
volume's heat-engine settings, kept in the Container Table's root data
([Container Table](container_table.md#compression-policy-root-page-extended-header)); the volume's I/O-metrics control
code can change them.

The table holds two kinds of rows: two generation-totals rows per generation, and one container-metrics row per
container and direction that had I/O in it. Each row's key is its value's first 16 bytes.

## Key — 16 bytes (format 3.10 and later)

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0x00 | 8 | Generation | the generation's time, a FILETIME |
| 0x08 | 8 | Row selector | 0 or 1 on a generation-totals row; the container number × 2 plus the read/write bit on a container-metrics row |

## Generation totals — 80 bytes (format 3.10 and later)

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0x00 | 8 | Generation | the key's generation time |
| 0x08 | 8 | Read/write type | 0 or 1 (which value is read and which write: not decoded) |
| 0x10 | 56 | Totals | seven u64 totals (what each counts: not decoded) |
| 0x48 | 8 | (not decoded) | 0 |

## Container metrics — 44 bytes (format 3.10 and later)

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0x00 | 8 | Generation | the key's generation time |
| 0x08 | 8 | Container and direction | the container number × 2 plus the read/write bit |
| 0x10 | 8 | First counter | what it counts: not decoded |
| 0x18 | 8 | Second counter | what it counts: not decoded |
| 0x20 | 1 | Map offset | 0x28 |
| 0x21 | 1 | Map size | in 32-bit units |
| 0x28 | 4 | Map | a 32-bit map (what it marks: not decoded) |

## Root data — 512 bytes (format 3.10 and later)

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0x04 | 4 | Generation count | the number of generations the table holds |

## What it tells

The generation times record when the volume had I/O: on a volume mounted for hours they step by
600 seconds, and a mount of a few minutes leaves about one generation. Each container row says which
part of the volume had I/O in that generation. The one volume measured that was formatted with heat gathering
disabled holds generations too (3). The table can be empty: it holds no generation on some volumes of 3.10 and later. Not
decoded: what the counters and the map count, and which read/write value is which.

## Cross-references

- [System OIDs](system_oids.md) — the reserved OIDs, this table among them
- [Schema Table](schema_table.md) — schema 0xe130
- [Container Table](container_table.md#compression-policy-root-page-extended-header) — the heat engine's settings, in the root data
- [Tiered Storage](../concepts/tiering.md) — what the heat engine counts and decides

## Evidence

The heat engine table (OID 0x30) is read in the driver's heat engine (`CmsVolumeHeatEngine::Initialize`, `Persist`,
`TrimPersistedEntries`, in Windows 11 24H2 and the first three Insider builds) and measured on every test volume of 3.10 and
later: schema 0xe130 at its root, two total rows per generation, the generation count in its root data, and 600-second
steps on the volumes mounted for hours.

The counts behind the text (how many test volumes show each value, and which) are kept, with the other values moved
off these pages, in the project's records: `analysis/site_values.md` in the repository.

See [how this was verified](../methodology.md) for the method.

<!-- findings: FS_OTBL_RA_001, FS_SCHM_RA_004 -->
