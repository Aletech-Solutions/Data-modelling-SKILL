# BigQuery

## Partitioning

- **Partition by event date** (`_PARTITION BY DATE(order_placed_at)`) on every large fact — queries filter by date, and partition pruning is the single biggest cost lever.
- ingestion-time partitioning (`_PARTITION BY _PARTITIONDATE`) only when the table is append-only and queries do not filter the event date.
- Cap partitions: use logical partitioning (`OPTIONS(partition_expiration_days=...)`) or monthly partitions for very long histories.

## Clustering

- `CLUSTER BY col1, col2` on the next most-filtered columns after the partition key (customer_id, product_id). Up to 4 columns; each adds cost — justify with query patterns.

## Materialization

- **Incremental:** BigQuery has no MERGE on standard tables — use the two-statement pattern (delete+insert by partition) or `MERGE` only on Delta-shaped external tables. The SCD2 template `slowly-changing-dimensions/assets/scd2-merge/bigquery.sql` implements the two-statement pattern.
- **Materialized views** for hot aggregates (dashboard summary tables); they refresh automatically but have query-pattern restrictions — check before relying on them.
- Partition + cluster + materialized view stack is the standard serving design.

## Quirks

- No transactions across statements: wrap multi-statement loads in a client-side transaction or accept eventual consistency.
- Streaming inserts cost more and arrive late; batch load (`LOAD DATA` / `WRITE_APPEND` from Storage) for bulk.
- `TIMESTAMP` is UTC nanoseconds; `DATE`/`DATETIME` have no zone — convert explicitly at render time.