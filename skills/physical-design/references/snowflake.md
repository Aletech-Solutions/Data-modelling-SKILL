# Snowflake Data Cloud

(Snowflake the platform — not snowflake schema; that is `dimensional-modeling`.)

## Partitioning

- Snowflake auto-partitions into micro-partitions; **do not** try to control it. Instead:
- **Clustering keys:** `ALTER TABLE ... CLUSTER BY (col)` on the 1–3 columns most used in predicates/joins for tables >100MB. Re-clustering is automatic as data changes; no manual OPTIMIZE equivalent needed.
- Choose clustering keys from actual query patterns (query profile / access history), not guesses.

## Materialization

- **Incremental** via MERGE for facts and SCD2 (`slowly-changing-dimensions/assets/scd2-merge/snowflake.sql`).
- **Full refresh** for small dimensions; Snowflake's storage is cheap — recompute beats clever incremental logic at small scale.
- Dynamic tables for derived aggregates when refresh cadence fits (minutes-to-hours); otherwise dbt models.

## Features to use

- **Time Travel** (1–90 days by edition) for audit/recovery — pair with SCD2 for full history reconstruction.
- **Zero-copy clones** for test environments and backfills: `CREATE TABLE ... CLONE` costs nothing until written.
- **Secure views / masking policies** when gold serves PII to multiple consumers.

## Quirks

- MERGE cannot UPDATE + INSERT the same row in one statement — split or dedupe (template notes).
- Warehouse sizing matters more than table design for ad-hoc speed: X-Small for dev, Medium+ for BI concurrency.
- `VARIANT`/semi-structured columns bypass clustering — flatten what you filter on.