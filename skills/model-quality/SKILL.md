---
name: model-quality
description: Defines tests and data contracts per layer and row reconciliation across layers — grain uniqueness, FK coverage, not-null on fact keys, freshness SLAs and tolerances. Use when writing or reviewing tests for models, when the user asks how to validate a warehouse, or when a model needs a data contract (ODCS-style). Golden rules GR001/GR002/DM001 are enforced here as tests.
---

# model-quality

Tests are the enforcement layer between the spec and reality. Every model ships with the tests its kind requires; `references/tests-by-layer.md` lists them, `references/odcs-mapping.md` maps to data contracts.

## Step 1 — Tests per layer (from the reference)

Minimum set every model carries:

| Layer | Required tests |
| --- | --- |
| Bronze | Row count > 0 after load; `_loaded_at` not null; no schema drift vs previous load (column set check) |
| Silver | Natural key uniqueness (dedupe verified); type conformance; FK coverage to parent entities |
| Gold facts | **Grain uniqueness** (`GR001`/`GR002` as a test: grain_keys distinct); fact FKs not null `[DM001]`; measure sanity (non-negative where declared) |
| Gold dimensions | Surrogate + natural key uniqueness; SCD2 validity columns present and non-overlapping `[SC001]`; unknown member row exists |

## Step 2 — Row reconciliation across layers

Every layer boundary gets a reconciliation: bronze rows ≥ silver rows (dedupe removes), silver rows ≥ gold fact rows (joins may drop or fan out — declare which). A drop that is not explained by a declared rule is a finding, not a surprise. Tolerances come from the contract or a decision record.

## Step 3 — Freshness SLAs

Ask (gate: consumer, non-blocking; default BI → daily): how fresh does each gold model need to be? Record as `freshness_sla` in the spec or contract; wire it to the scheduler (dbt source freshness, Airflow DAG, cron) per the transform tool.

## Step 4 — Data contracts

When the user wants machine-readable contracts (ODCS-style), map the tests to a contract file per `references/odcs-mapping.md`. Contracts are generated from the same test definitions — never hand-maintain two copies.

## Rules

- A test that cannot fail is not a test — every test names the rule it enforces (GR001, DM001, ...).
- Tests run in CI on every example's expected output; a failing test blocks the model from `approved` status.