# Gold contract

**Purpose:** business-ready facts and dimensions — the grain the consumers ask about, with conformed dimensions shared across processes.

## Rules

1. **Reads silver only** `[LY002]`, unless the contract sets `allow_layer_skip: true` (then a decision record is mandatory).
2. **Every fact declares its grain** before any SQL exists `[GR001]`; one grain per table `[GR002]`.
3. **Facts join to dimensions, never to other facts** `[ST001]`. Cross-process analysis goes through conformed dimensions.
4. **Shape per contract:** `gold_style: star` (default), `snowflake` (only with an allowed justification `[ST002]`), or `obt` (single narrow consumer, decision record required).
5. **Conformed dimensions are reused, never forked** `[CF001]` — check `.grain/bus-matrix.yaml` before creating any `dim_*`.
6. **Every dimension attribute carries its SCD type** `[SC001]`; validity columns exist on SCD2 tables.

## Deliverables per gold model

- A `*.model.yaml` spec (see `spec/model.schema.json`) with grain, grain keys, measures + additivity, dimension refs with roles and as-of logic.
- Rendered dbt/SQLMesh/DDL per the contract's transform tool.
- Tests from `model-quality` (grain uniqueness, FK coverage, not-null on fact FKs).

## What breaks it

- A gold table with both order-level and line-level rows → two grains, two tables `[GR002]`.
- `dim_customer_v2` because "this one needs different columns" → forked conformed dimension `[CF001]`; extend the shared one or model a genuinely different entity.