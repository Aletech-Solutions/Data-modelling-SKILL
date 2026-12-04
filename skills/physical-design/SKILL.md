---
name: physical-design
description: Engine-specific physical design — partitioning, clustering, materialization strategy for Databricks, Snowflake Data Cloud, BigQuery, Postgres and DuckDB. Use when the user asks about performance, partition schemes, cluster keys, incremental vs full refresh, or migrating marts to a specific warehouse platform (Snowflake Data Cloud, not snowflake schema — that is dimensional-modeling).
---

# physical-design

The logical model is done; this skill makes it fast and cheap on the target engine. The contract's `platform.engine` picks the reference file; ask only when the engine is unknown or changing.

## Step 1 — Confirm inputs (gate: engine, non-blocking)

- Contract `platform.engine` → use silently.
- Unknown → detect from repo (`dbt_project.yml` profile, SQLMesh dialect), else ask once.
- Dominant query patterns matter more than volume: "dashboard filters by date" and "ML scans everything" want different designs for the same table.

## Step 2 — Apply the engine reference

One reference per engine, each covering partitioning, clustering/sort keys, materialization (incremental vs full vs view), and the engine's SCD2/merge quirks:

- `references/databricks.md` — Delta: ZORDER, OPTIMIZE, liquid clustering, MERGE.
- `references/snowflake.md` — Snowflake Data Cloud: micro-partitions, clustering keys, Time Travel, zero-copy clones.
- `references/bigquery.md` — partitioned/clustered tables, streaming vs batch inserts, materialized views.
- `references/postgres.md` — declarative partitioning, BRIN/B-tree indexes, VACUUM, CTIDs.
- `references/duckdb.md` — local analytics: file formats, row groups, no server tuning needed.

## Step 3 — Record

Physical choices that deviate from the engine's defaults (e.g. skipping clustering on a huge table) get a decision record. Performance claims in the output cite the reference section used.

## Rules

- Physical design never changes the logical model: grain, keys and SCD policy are settled before this skill runs.
- Engine quirks that affect correctness (BigQuery's lack of MERGE, Postgres CTID volatility) are called out in the rendered SQL comments.
- "Snowflake" here means the platform; snowflake *schema* normalization belongs to `dimensional-modeling` and must not cross-trigger.