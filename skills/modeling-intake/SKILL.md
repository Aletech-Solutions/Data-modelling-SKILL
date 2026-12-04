---
name: modeling-intake
description: Elicits data modeling requirements and writes the project contract (.grain/contract.yaml). Use at the start of any modeling project when no contract exists, or when the user describes new sources, consumers or business processes that change the design. Asks about business process, consumers, layering, engine, transform tool and history policy — never more than four questions per turn.
---

# modeling-intake

Goal: one conversation, at most a few batched question cards, ending in a written `.grain/contract.yaml`. The contract is what stops later sessions from asking the same questions twice.

## Step 1 — Detect what you can

Before asking anything, look for evidence in the repo:

- `dbt_project.yml` → transform tool is dbt; read `profiles.yml` reference for the engine.
- SQLMesh config (`sqlmesh_def.yaml`, `DBT_DIALECT` env) → sqlmesh.
- Existing `.grain/contract.yaml` → never overwrite silently; propose a diff instead.
- Source files present (CSV, Parquet, connection strings) → note them for `source-profiling`.

Everything detected is skipped in the questions below and recorded as "detected from repo" in the contract header comment.

## Step 2 — Ask (batched, max four per turn)

Read `references/question-bank.md` for wording and defaults. The core set:

1. **Business process** — what event or snapshot does this model capture? (free text; drives grain proposals later)
2. **Consumers** — BI tool, ML features, reverse ETL, API? (default: BI)
3. **Layering** — medallion (recommended), dbt-layers, or none?
4. **Gold style** — star (recommended), snowflake, or one big table?

Second card if needed:

5. **History policy** — which entities keep history; SCD2 for customer/product is the usual recommendation.
6. **Engine and transform tool** — only if not detected.

Each question ships with a recommended option so the user answers with one click. Blocking gates (business definitions like "active customer", "revenue") are asked here too, or explicitly deferred to `proposed` status.

## Step 3 — Write the contract

Copy `assets/contract.template.yaml`, fill every field from answers + detections, and write it to `.grain/contract.yaml` in the user's project. Also create:

- `.grain/bus-matrix.yaml` (empty grid: business processes × conformed dimensions)
- the `decisions_dir` folder from the contract (default `docs/modeling-decisions`)

## Step 4 — Hand off

Tell the router (`data-modeling`) intake is done and list what is still `proposed`. Next natural step is usually `source-profiling` on the real sources.