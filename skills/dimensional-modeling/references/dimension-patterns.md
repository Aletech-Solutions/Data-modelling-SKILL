# Dimension patterns

## Role-playing dimensions

One physical dimension referenced multiple times by the same fact with different roles: `dim_date` as order_date, ship_date, delivery_date. Implement with role aliases in the spec (`role: order_date`), not by copying the table.

## Junk dimensions

Small,杂 bundle of low-cardinality flags/indicators that do not deserve their own dimension (payment method + delivery type + promo flag on one fact). One narrow table, documented as junk. Do not let it grow into a real dimension without renaming it.

## Degenerate dimensions

Keys with no dimension table of their own: order number, invoice id, card authorization code. They live in the fact table; list them under `degenerate` in the spec so lint and reviewers see them.

## Outtrigger dimensions

A dimension that captures events too fine-grained for the main fact (individual web page views feeding a session-level fact). Separate grain, separate table; joins through a conformed key.

## Mini-dimensions

Combining high-cardinality + low-cardinality attributes into one dimension keyed by a combination (e.g. customer × loyalty-tier instead of one giant customer dimension with tier columns). Use when the "one" attribute changes often and the combination is stable.

## Multi-valued dimensions / bridges

See `bridges-and-hierarchies.md`. Never fake many-to-many with a repeated column.

## Conformed dimensions

Defined once (silver or gold, per contract), reused by every fact that shares the meaning. The bus matrix lists them; `[CF001]` forbids forks. When two teams need different columns on the same entity, extend the shared dimension — do not clone it.

## Slowly changing

Every attribute carries an SCD type (`slowly-changing-dimensions` skill owns the policy). Validity columns on SCD2 tables; facts join with an as-of condition.