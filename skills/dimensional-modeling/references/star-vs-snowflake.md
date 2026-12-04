# Star vs snowflake — the gate

Default: **star**. A dimension is snowflaked (normalized into child tables) only when the agent cites one of the allowed justifications and records it. `[ST002]`

## Allowed justifications

1. **Shared hierarchy:** the same normalized subtree (e.g. product → category → department) is referenced by several dimensions or facts, and duplicating it invites divergence.
2. **Storage / merge cost:** the dimension is large enough that repeating a low-cardinality subtree per row costs real storage or makes merges slow — with numbers from profiling, not vibes.
3. **Engine or BI constraint:** the target engine or the consuming BI tool cannot handle the flattened form (rare; cite the tool and the limitation).

## Not a justification

- "It's more normalized." — normalization is a means, not a goal; the star exists to make grains cheap to query.
- "Cleaner design." — aesthetics do not survive contact with analyst query patterns.
- habit or team preference without a measured cost.

## Decision procedure

1. Draft the dimension flattened (star).
2. Ask: does any allowed justification apply, with evidence?
3. Yes → snowflake that level only; cite the justification in the spec (`justification:` field) and in a decision record.
4. No → keep it flat, even if it has 40 columns. A wide dimension beats a join maze.

## Consequence checklist when snowflaking

- The fact still joins the top dimension table only (no fact → snowflake-child joins).
- Conformance is preserved: the snowflaked dimension is still ONE conformed dimension, not per-fact variants.
- Lint ST002 passes because a justification string exists.