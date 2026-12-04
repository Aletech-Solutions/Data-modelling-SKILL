---
name: source-profiling
description: Profiles real source data before modeling — cardinality, null rates, candidate keys, grain detection and foreign-key inference using DuckDB. Use when the user points at CSV, Parquet or database sources and the design needs grounding in actual data rather than assumptions. Runs scripts/profile.py; asks which sources and sample size first.
---

# source-profiling

Design grounded in real data beats design grounded in hope. Run this before proposing grains or keys.

## Step 1 — Ask (two questions max)

1. **Which sources?** List files/tables the user named, or discover them (`*.csv`, `*.parquet` in the project).
2. **Sample size?** Default: full profile under 5M rows; above that, sample 1M rows stratified by date if a date column exists.

## Step 2 — Profile

Run the profiler (declares deps inline, PEP 723):

```bash
uv run scripts/profile.py --input orders.csv order_items.csv --out .grain/profile/
# Postgres source:
uv run scripts/profile.py --dsn "postgresql://..." --table public.orders --out .grain/profile/
```

For each input it reports:

- row count, column list with inferred types
- null rate per column
- distinct counts and candidate keys (columns or column combos that are unique)
- **grain detection**: the smallest unique combination of columns — a proposal for the grain sentence, never a decision
- duplicate key groups (the classic trap: `(order_id, line_number)` appearing twice)
- FK inference: columns whose value set matches another table's key at high coverage
- min/max of date columns (late-data detection: facts older than dimension history)

## Step 3 — Report findings as questions

Every finding that changes the design becomes one batched question with a recommended default:

- Duplicate grain keys → "Dedupe by latest `loaded_at` (recommended), or keep both and add a version column?"
- Header-level columns on a line-grain file → "Allocate to lines by net amount, or split into an order-grain fact?"
- Customer appearing after its orders → "Inferred member rows with unknown key `-1` (recommended), or reject late facts?"

Findings that do not change the design go in the profile output only.

## Rules

- Never modify source data; profiling is read-only.
- Profiling may **propose** a grain (it resolves the blocking gate's "no default" only as a proposal the user confirms).
- Save outputs under `.grain/profile/` so later sessions reuse them instead of re-scanning.