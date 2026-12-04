# Bridges and hierarchies

## Many-to-many: bridge tables

When a fact relates to a dimension through a many-to-many relation (one policy covers many vehicles; one vehicle appears in many policies), insert a bridge (`brg_*`) between fact and dimension.

Two fan-out policies — pick one, declare it, never mix silently:

1. **Measure-preserving:** each fact row is counted once per bridge path; sums are correct only when filtered to one bridge attribute at a time. Use when the question is "how many X relate to Y".
2. **Measure-allocating:** fact measures are split across bridge members by a declared weight (equal, or proportional to something real). Use for revenue attribution; document the weight.

Bridge grain rules: the bridge has its own grain ("one row per policy per vehicle"), its own uniqueness test, and facts never join the dimension directly when a bridge exists.

## Hierarchies

Two implementations:

1. **Flattened (star default):** parent columns on the dimension (`category`, `subcategory`, `department`). Simple, fast, fine for stable shallow hierarchies.
2. **Snowflaked:** child tables per level — only with an allowed justification `[ST002]` (shared hierarchy across dimensions, storage/merge cost, engine constraint).

Deep or changing hierarchies (org charts, product taxonomies that restructure) may justify a bridge or a dedicated hierarchy dimension instead of either extreme.

## Unknown members

Every dimension gets an unknown row (key `-1` per contract). Fact FKs point there when the real member is missing — keeps `[DM001]` satisfiable and late-arriving facts loadable. Late facts for not-yet-seen members use inferred member rows (see `slowly-changing-dimensions`).