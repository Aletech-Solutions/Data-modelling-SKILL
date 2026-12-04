# Golden rules

Twelve non-negotiables. The rule ID in brackets is what lint findings and decision records cite. Rules 1–10 are machine-checkable (see `model-review/scripts/lint.py`); rules 11–12 are judgment calls owned by the reviewer subagent.

1. Every fact table declares a grain sentence and its grain keys. `[GR001]`
2. One grain per fact table; order-level and line-level rows never share a table. `[GR002]`
3. Bronze is raw and append-only: no business logic, no deletes, no type coercion beyond parsing. `[LY001]`
4. No layer skipping: gold reads silver, never bronze, unless the contract allows it. `[LY002]`
5. Facts join to dimensions, never to other facts; cross-process analysis drills across conformed dimensions. `[ST001]`
6. Fact foreign keys are never null; missing members map to the unknown row. `[DM001]`
7. History is a decision: every dimension attribute has a declared SCD type. `[SC001]`
8. A snowflaked dimension cites an allowed justification. `[ST002]`
9. Semi-additive measures are never summed across time; non-additive measures are never summed. `[MS001]`
10. Conformed dimensions are reused, never copied or forked. `[CF001]`
11. Business definitions are never invented; unresolved ones stay `proposed`.
12. Any deviation from the contract gets a decision record.

## Allowed snowflake justifications (rule 8)

The agent must cite exactly one of:

- a hierarchy shared by several dimensions;
- a dimension large enough that a repeated low-cardinality subtree costs real storage or merge time;
- an engine or BI tool constraint.

"It's more normalized" is **not** on the list.