---
name: medallion-architecture
description: Places models in the bronze/silver/gold layers and enforces layer contracts — what each layer holds, what it may read, and the layer-skip policy. Use when deciding where a model belongs, mapping to dbt staging/intermediate/marts, or when a model reads from the wrong layer. Golden rules LY001 and LY002 apply.
---

# medallion-architecture

Three layers, three contracts. Read `references/bronze.md`, `silver.md`, `gold.md` for the full contract of each; this file is the router.

## Layer contracts (summary)

| Layer | Holds | May read from | May NOT |
| --- | --- | --- | --- |
| **Bronze** (`brz_*`) | Raw source, append-only, parsed types only | Sources | Business logic, joins, aggregates, deletes, renames beyond parsing `[LY001]` |
| **Silver** (`slv_*`) | Typed, cleaned, deduplicated, conformed entities | Bronze | Serving-shaped joins across processes; business definitions invented here |
| **Gold** (`fct_*`, `dim_*`, `brg_*`) | Facts and dimensions for consumers | Silver only `[LY002]` | Reading bronze unless the contract sets `allow_layer_skip: true` |

## Step 1 — Place each model

For every model in scope, decide its layer:

1. Contract's `architecture.layering` says which scheme: `medallion`, `dbt-layers` (staging/intermediate/marts — same contracts, different names), or `none`.
2. Path or prefix already implies it (`models/staging/`, `brz_` prefix) → use silently.
3. Otherwise ask (gate: layer, non-blocking; default silver).

## Step 2 — Enforce read rules

- Gold reading bronze is a **layer skip**: allowed only when `allow_layer_skip: true` in the contract, and then it gets a decision record explaining why (rule LY002).
- A model reading more than one layer upstream (e.g. silver table joining bronze + silver) fails lint LY002 — restructure so each layer reads exactly one layer down.

## Step 3 — Map to the transform tool

`references/dbt-layer-mapping.md` maps layers to dbt folders/prefixes and SQLMesh schemas. When rendering, follow the mapping so linter lineage checks work.

## Naming

Prefixes come from the contract (`naming.prefixes`). Bronze `brz_`, silver `slv_`, facts `fct_`, dimensions `dim_`, bridges `brg_`. The `conventions` skill owns the full naming scheme; this skill only places models in layers.