---
name: dimensional-modeling
description: Designs star schemas and their snowflake variant — Kimball's four steps, fact types (transaction, periodic snapshot, accumulating snapshot, factless), dimension patterns, conformed dimensions and the bus matrix. Use for any fact table or dimension table design, grain decisions, measure additivity, or "should this be its own table" questions. Says "snowflake schema (normalized dimensions)" — for the Snowflake data platform use physical-design instead.
---

# dimensional-modeling

The core skill: facts, dimensions, grain. Read the references as needed — they are the depth; this file is the procedure.

## Step 1 — Grain first (blocking gate)

Before any table design, state the grain in one sentence: **"One row per ___ per ___."**

- Profiling may propose a candidate (`source-profiling` output), but the user confirms it.
- No grain sentence → no SQL, spec stays `status: proposed`. `[GR001]`
- One grain per fact table; if the request mixes grains (order + line), split into two facts and say so. `[GR002]`

## Step 2 — Kimball's four steps

Read `references/fact-types.md` for the full detail; the order never changes:

1. **Declare the grain** (step 1 above).
2. **Declare the dimensions** — who, what, where, when, why, how. Each becomes a conformed dimension reference; check `.grain/bus-matrix.yaml` first — reuse, never fork `[CF001]`.
3. **Declare the facts (measures)** — each with additivity: additive (amounts), semi-additive (balances — never summed across time `[MS001]`), non-additive (ratios, prices). `references/dimension-patterns.md` covers role-playing and junk dimensions.
4. **Render the schema** — star by default; snowflake only when a justification from `references/star-vs-snowflake.md` is cited `[ST002]`.

## Step 3 — Fact type

| Type | One row per | Example |
| --- | --- | --- |
| Transaction | Each event | Order line shipped |
| Periodic snapshot | Entity × period | Monthly account balance |
| Accumulating snapshot | Process instance, milestones as columns | Order fulfillment pipeline |
| Factless | Association with no measure | Promotions × stores |

## Step 4 — Write the spec

One `*.model.yaml` per model (schema in `spec/model.schema.json`): name, layer, kind, fact_type, grain, grain_keys, sources, dimensions (with role + as-of), measures (with additivity), degenerate keys, decision refs. Then render via the contract's transform tool.

## References

- `references/fact-types.md` — the four types in depth, when each misleads.
- `references/dimension-patterns.md` — role-playing, junk, degenerate, outiggers, mini-dimensions.
- `references/bridges-and-hierarchies.md` — many-to-many and hierarchical dimensions.
- `references/star-vs-snowflake.md` — the gate: allowed justifications only.
- `references/bus-matrix.md` — how to read and extend `.grain/bus-matrix.yaml`.

## Hard rules

- Facts join to dimensions, never to other facts `[ST001]`; cross-process analysis drills across conformed dimensions.
- Fact foreign keys are never null; missing members map to the unknown row `-1` `[DM001]`.
- "It's more normalized" is not a snowflake justification.