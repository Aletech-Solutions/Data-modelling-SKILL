---
name: approach-selection
description: Chooses the modeling approach per layer — Kimball dimensional (star), Inmon/3NF, Data Vault 2.0, one big table, or hybrid. Use when the user asks which methodology fits, compares approaches, or when sources are numerous, volatile or audit-heavy enough that the default star is not obviously right. Asks about source count, audit needs, change rate and consumer type first.
---

# approach-selection

One approach rarely fits every layer. Decide per layer, record the choice, and cite `references/tradeoffs.md` in the decision record.

## Step 1 — Ask (batched, max four)

Read `references/decision-tree.md` for the full tree. Core questions:

1. **How many source systems**, and how fast do they change? (drives Data Vault interest)
2. **Audit needs** — must every historical change be reconstructible and attributable? (Data Vault / SCD2 territory)
3. **Consumer type** — BI analysts, ML features, operational apps? (one big table only for narrow serving)
4. **Team familiarity** — does the team know Kimball? (an approach nobody can maintain loses)

## Step 2 — Decide per layer

The usual hybrid, and the default recommendation:

| Layer | Recommended | Why |
| --- | --- | --- |
| Bronze | Raw landing, no modeling | Fidelity first; reprocessing is cheap insurance |
| Silver | Kimball-normalized dimensions **or** Data Vault 2.0 | DV when many volatile sources + audit; normalized Kimball otherwise |
| Gold | Star (snowflake only with justification) | BI and ML consume grains, not relations |

Fuller comparison in `references/tradeoffs.md`: Kimball vs Inmon/3NF vs Data Vault 2.0 vs one big table vs hybrid — what each optimizes, what it costs, and the symptoms that you picked wrong.

## Step 3 — Record

Write the choice as a decision record (gate: other / shape) citing the tradeoff section. If the contract's `architecture.silver_style` already says `normalized` or `data-vault`, use it silently — this skill only fires when the contract is silent or the user asks.