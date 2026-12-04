---
name: slowly-changing-dimensions
description: Decides and implements history policy for dimension attributes — which attributes keep history, with which SCD type (1 overwrite, 2 new row with validity window, 3 previous value, 6 combined), plus late-arriving facts and early-arriving rows for unknown members. Use when the user asks about history tracking, auditing attribute changes, "what did the customer's address used to be", or when a dimension needs SCD2 validity columns. Golden rule SC001 applies.
---

# slowly-changing-dimensions

History is a decision, not a default `[SC001]`. Every dimension attribute gets a declared SCD type; the contract's `modeling.default_scd` and `scd2_entities` seed the answer.

## Step 1 — Ask (gate: history, non-blocking)

Batch into one card when the contract is silent:

1. Which attributes must keep history? (default: contract's `scd2_entities`, else none)
2. For each: Type 2 (recommended for business-meaningful changes), Type 1 (overwrite — fine for corrections and typos), or Type 3 (previous value only, rare)?

`references/scd-types.md` has the full comparison and the merge semantics per type.

## Step 2 — Implement

- **SCD2 tables** get validity columns: `valid_from`, `valid_to` (open-ended sentinel per engine, e.g. `9999-12-31`), plus `is_current`. The linter checks SC001: SCD2 table without validity columns fails.
- **Merges** use the engine template in `assets/scd2-merge/` (databricks, snowflake, bigquery, postgres, duckdb). Never hand-roll a SCD2 merge when a template exists — the templates handle the close-current / insert-new-row dance correctly.
- **Facts join with as-of logic:** `fact.dim_key = dim.surrogate_key AND fact.event_at BETWEEN dim.valid_from AND dim.valid_to`. The spec records this per dimension ref (`scd: 2, as_of: order_placed_at`).

## Step 3 — Late and early data (gate: late-data)

- **Late facts** (event older than current dimension state): join as-of the event date — SCD2 makes this correct automatically. If history was not kept (Type 1), say so in the output.
- **Early-arriving facts** (fact references a member the dimension has never seen): insert an **inferred member row** with known attributes and `valid_from` = fact date, or point the FK at the unknown member `-1`. Default: inferred row + unknown key fallback; record which was used.

## Rules

- Never invent history that was not captured — Type 2 from today forward only; backfilling "what it used to be" requires source evidence.
- Attribute-level typing: one dimension can mix types (address SCD2, phone SCD1). Declare per attribute in the spec or dimension doc.
- Every history decision gets a decision record when it deviates from the contract default.