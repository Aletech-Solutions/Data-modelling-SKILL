# Databricks (Delta Lake)

## Partitioning

- Partition only when queries filter a column with high selectivity AND the table is large (>100M rows or >100GB): typically `dt` (event date) or `country`.
- Prefer **liquid clustering** (`CLUSTER BY (col1, col2)`) over static partitioning on Delta — it adapts as data grows and avoids the small-file problem of over-partitioning.
- Never partition on low-cardinality columns (status, type) — creates tiny partitions and metadata overhead.

## Clustering / ZORDER

- `ZORDER BY` on the columns most used in filters and joins (customer_id, product_id, order_date).
- Run `OPTIMIZE` + `ZORDER` after bulk loads; schedule permissively (daily or per-load for hot tables).
- Liquid clustering replaces ZORDER on new tables; pick one scheme per table and document it.

## Materialization

- **Incremental** (`incremental` strategy in dbt, MERGE-based) for facts and SCD2 dimensions — the SCD2 merge templates in `slowly-changing-dimensions/assets/scd2-merge/databricks.sql` assume Delta MERGE.
- **Full refresh** for small dimensions (<1M rows) — simpler and cheap.
- Views only for trivial pass-throughs; never for logic that should be tested.

## Maintenance

- `OPTIMIZE` + `ZORDER` schedule; `VACUUM` per retention policy (default 7 days — longer breaks Time Travel).
- Deletion vectors on for MERGE-heavy tables to cut rewrite cost.

## Quirks

- MERGE cannot UPDATE and INSERT the same target row in one statement when a batch changes a key twice — dedupe source first (see template notes).
- Timestamps: store UTC; Delta's `TIMESTAMP` is micros since epoch — no timezone, so convert at render time if the source has zone info.