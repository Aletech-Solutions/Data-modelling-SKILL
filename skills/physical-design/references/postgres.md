# PostgreSQL

## Partitioning

- **Declarative range partitioning** by event date (`PARTITION BY RANGE (order_placed_at)`) for facts >50M rows — keeps indexes small and enables partition pruning.
- List partitioning for multi-tenant tables (one partition per tenant) when tenants are few and stable.
- Partition count: monthly for most; weekly only when a single month exceeds ~10GB.

## Indexes

- B-tree on foreign keys and filter columns (`order_placed_at`, `customer_id`) — the workhorse.
- **BRIN** on append-only tables with naturally ordered columns (event time) — tiny indexes, great for range scans on monotonic data.
- Partial indexes for hot subsets (`WHERE is_current` on SCD2 dimensions).
- Every index costs write throughput: justify each one against a real query.

## Materialization

- **Incremental:** CTE-based upserts (see `slowly-changing-dimensions/assets/scd2-merge/postgres.sql`) or `INSERT ... ON CONFLICT` for idempotent loads.
- **Materialized views** with `REFRESH MATERIALIZED VIEW CONCURRENTLY` for dashboard aggregates — requires a unique index on the view.
- Plain views for pass-throughs; never for logic that needs tests.

## Maintenance

- Autovacuum tuned for high-churn tables (`autovacuum_vacuum_scale_factor` lower); SCD2 dimensions churn constantly.
- `VACUUM FULL` only in maintenance windows (locks the table); prefer plain VACUUM + REINDEX CONCURRENTLY.
- CTIDs are volatile — never store them as keys; use real surrogates.

## Quirks

- MERGE exists in PG15+ but the CTE pattern works on all versions and is what the templates ship.
- `TIMESTAMPTZ` stores UTC and renders in session zone — pick one convention per project and state it in the spec.