# Fact types

## Transaction grain

One row per event. The default and the simplest: facts are added, never updated. Date dimension plays the central role; late-arriving events are normal here.

- **Watch for:** mixed grains hiding in one table (header rows + line rows) — split them `[GR002]`.
- **Measures** are usually additive; balances that appear here are usually a snapshot mislabeled as a transaction.

## Periodic snapshot grain

One row per entity per fixed period (day/week/month), capturing state: balances, counts, positions.

- Measures are typically **semi-additive**: sum across entities, never across time — the period IS the time axis `[MS001]`.
- Every snapshot needs a declared "as of" instant; partial periods must be distinguishable from complete ones.
- **Watch for:** storing deltas instead of states (or vice versa) without saying which — consumers will sum them wrong.

## Accumulating snapshot grain

One row per process instance (an order's lifecycle, a claim's journey), with milestone date columns that fill in as the process advances; rows get updated as milestones complete.

- Measures the **pipeline**: counts of orders at each stage, durations between milestones.
- Null milestone dates are meaningful (not yet reached) — document them; do not COALESCE to zero.
- **Watch for:** using it when a transaction grain + views would do; updates make it fragile under late data.

## Factless fact table

Rows record associations or coverage with no additive measure: which promotions ran in which stores, which students attended which sessions.

- COUNT of rows is the measure; additivity questions mostly vanish.
- **Watch for:** inventing a dummy `1` measure column — the row count is the fact.

## Choosing wrong — symptoms

| Symptom | Likely fix |
| --- | --- |
| Fact table keeps gaining "current state" columns | It is an accumulating snapshot; say so and model milestones explicitly |
| Balances summed across months give nonsense | Semi-additive measure on a transaction-grain table; move to periodic snapshot |
| One table answers both "how many orders" and "what did each line cost" | Two grains, two tables `[GR002]` |