# Silver contract

**Purpose:** typed, cleaned, deduplicated, conformed entities — the "single version of the truth" for each business object, before any serving shape is imposed.

## Rules

1. **Reads bronze only.** One layer down, never two `[LY002]`.
2. **Dedupe by natural key**, keeping the latest `_loaded_at`. The profiler's duplicate-key findings are exactly what this step resolves.
3. **Type fully.** Every column has its final warehouse type; nulls are handled with declared policy (contract or decision record), never silently.
4. **Conform entities across sources.** Two sources describing customers produce ONE silver customer — resolved keys, unified enums, documented conflicts. This is where conformed dimensions get their single definition.
5. **No serving joins.** Silver models business objects, not dashboards. A silver table that only exists to feed one gold query is gold in disguise.
6. **Style per contract:** `silver_style: normalized` (Kimball-ish entity tables) or `data-vault` (hubs/links/satellites — see the `data-vault` skill). Either is fine; mixing both in one project needs a decision record.

## Deliverables per silver model

- Natural key declared (and validated by profiling where possible).
- Dedupe policy stated (which column breaks ties).
- Every transformation from bronze explainable in one sentence — if it takes a paragraph, it is two models.

## What breaks it

- Business definitions ("active customer") computed here without intake pinning them → rule 11 violation, stays `proposed`.
- Silver tables named after consumers (`slv_monthly_sales_by_region`) → that is gold.