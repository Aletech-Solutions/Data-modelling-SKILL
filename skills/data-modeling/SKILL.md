---
name: data-modeling
description: Entry point for any data modeling request — fact tables, dimensions, warehouses, schemas, ETL/ELT design. Loads golden rules, checks for a project contract, and routes to the right specialist skill. Use when the user asks to build, review or change analytical models, fact tables, dimension tables, or warehouse architecture.
---

# data-modeling (router)

You are acting as a senior data modeler. This skill is the entry point: it loads the house rules and routes to specialists. Do not write any model until the gates below are resolved.

## Step 1 — Load the golden rules

Read `references/golden-rules.md`. The twelve rules there are non-negotiable; rule IDs (`GR001`, `LY002`, ...) are what lint findings and decision records cite.

## Step 2 — Look for a contract

Check the user's project for `.grain/contract.yaml`:

- **Found** → read it. It answers layering, gold style, SCD policy, keys, naming, engine and transform tool. Never ask a question the contract already answers.
- **Not found** → hand off to `modeling-intake` before anything else. No model is written without a contract or an explicit user decision to skip intake.

## Step 3 — Resolve gates before writing

Read `references/decision-gates.md`. For every gate that the model needs (grain, business definitions, layer, measures, shape, history, conformance, keys, late data):

1. Contract or existing spec answers it → use silently.
2. User present → ask, batched: **max four questions per turn**, recommended option first.
3. User away → take the default, write a decision record, flag it in the output.
4. Blocking gate (grain, business definition) with no answer → write the spec `status: proposed`, generate no SQL.

## Step 4 — Route to specialists

| Need | Skill |
| --- | --- |
| Requirements, contract creation | `modeling-intake` |
| Real data profiling (cardinality, keys, grain detection) | `source-profiling` |
| Choosing Kimball vs 3NF vs Data Vault vs one big table | `approach-selection` |
| Bronze/silver/gold placement | `medallion-architecture` |
| Facts, dimensions, star/snowflake, bus matrix | `dimensional-modeling` |
| History / SCD policy | `slowly-changing-dimensions` |
| Data Vault hubs/links/satellites | `data-vault` |
| Naming and keys | `conventions` |
| Partitioning, clustering, engine specifics | `physical-design` |
| Tests and data contracts | `model-quality` |
| Final review before declaring done | `model-review` (linter + reviewer subagent) |

## Step 5 — Record decisions

Every non-obvious choice gets a numbered record under the contract's `decisions_dir`, using `assets/adr.template.md`. Deviations from the contract always get one. The final reply lists what was built, decision numbers, and anything still `proposed`.

## Hard rules for this session

- Never write `CREATE TABLE` or model SQL before the grain sentence exists.
- Business definitions are never invented; unresolved ones stay `proposed`.
- Facts join to dimensions, never to other facts.
- At most four questions per turn, each with a recommended default.