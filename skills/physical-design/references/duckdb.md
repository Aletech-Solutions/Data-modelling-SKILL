# DuckDB

Local analytics engine — the examples and tests of this repo run on it, so design for it first when prototyping.

## Storage

- Prefer **Parquet** for persistent tables (columnar, compressed, portable); CSV only for exchange with sources that emit it.
- Single-file databases (`mydb.duckdb`) for scratch; attach Parquet directly for read-only analytics — no import step at all.

## Performance knobs (few)

- Row groups are automatic; no partitioning/clustering to configure. For very large analytic scans, `PRAGMA file_search` or external Parquet with stats helps the planner.
- `SET threads = N` and `SET memory = '8GB'` for big joins; defaults are fine for examples.
- `COPY ... TO ... (FORMAT PARQUET)` to export gold tables for other engines.

## Materialization

- Everything is "full refresh" at this scale — incremental logic only matters when the same SQL runs on a warehouse engine. Keep the spec tool-agnostic so the same model renders as incremental elsewhere.
- SCD2 merges use `slowly-changing-dimensions/assets/scd2-merge/duckdb.sql` (MERGE supported since 0.10).

## Quirks

- No server: concurrency is single-writer; fine for dev/test, not for shared production.
- Types: DuckDB infers aggressively — pin types in DDL when the model matters (the specs do this).
- `9999-12-31` sentinel works for SCD2 open-ended validity, same as other engines.