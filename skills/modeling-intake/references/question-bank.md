# Question bank

Wording for intake questions. Every question carries a recommended default. Max four per turn; batch related ones.

## Card 1 — the essentials

**Q1. Business process.** "What does this model capture — one sentence about the event or snapshot? (e.g. 'customer orders and their lines', 'monthly subscription state')"
→ Free text. Do not propose a grain yet; that comes after profiling.

**Q2. Consumers.** "Who consumes this? Pick all that apply."
- BI dashboards (recommended)
- ML feature pipelines
- Reverse ETL / operational apps
- Public API

**Q3. Layering.** "How should the warehouse be layered?"
- Medallion: bronze → silver → gold (recommended)
- dbt staging/intermediate/marts naming, same idea
- None — single layer, model straight from sources

**Q4. Gold style.** "What shape for the serving layer?"
- Star schema (recommended)
- Snowflake schema — only with a justification (shared hierarchy, storage cost, engine constraint)
- One big table (only for a single narrow consumer)

## Card 2 — policy (ask only if not obvious)

**Q5. History.** "Which dimensions must keep history of attribute changes?"
- Customer and product as SCD Type 2 (recommended for most retail/SaaS)
- Everything Type 1 (overwrite; simplest)
- Nothing yet — decide per dimension later

**Q6. Engine and tool.** "Which warehouse and transform tool?" — skip entirely if detected from the repo.
- Databricks + dbt / Snowflake + dbt / BigQuery + dbt / Postgres / DuckDB …

## Blocking definitions (ask when the user's words hide one)

Trigger phrases and the definition to pin down:

| User says | Ask |
| --- | --- |
| "active customer" | "Active = ordered in the last N days? Or has an unpaid invoice? Give the exact rule." |
| "revenue" | "Gross or net of discounts/refunds? Recognized at order, shipment or payment?" |
| "churned" | "No orders for N days, explicit cancellation, or subscription end event?" |
| "current customers" | "As of today, or as of the fact's date?" |

If the user cannot answer, mark the definition `proposed` in the contract and never invent it.

## Never ask

- Anything the contract already answers.
- More than four questions in one turn.
- Questions whose answer you can detect from the repo (engine, tool, existing layer prefixes).