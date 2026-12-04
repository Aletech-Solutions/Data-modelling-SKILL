# PIT and bridge tables

## Point-in-time (PIT) table

A PIT table pre-computes, for each hub (or link), the "current as of any timestamp" view: one row per (entity, timestamp-grain) with the satellite values valid at that instant. Facts join the PIT instead of scanning satellite history.

```sql
CREATE TABLE pit_customer (
    customer_hk     VARCHAR NOT NULL,
    snapshot_at     TIMESTAMP NOT NULL,   -- grain: one row per customer per snapshot instant
    email           VARCHAR,
    city            VARCHAR,
    segment         VARCHAR,
    PRIMARY KEY (customer_hk, snapshot_at)
);
```

- Build it from satellites with the as-of condition (`valid_from <= snapshot_at < valid_to`), at a declared cadence (daily is typical).
- The PIT's grain is a **design decision** — declare it in the spec; it is a fact-like table (periodic snapshot of dimension state) and gets its own uniqueness test.

## Bridge tables

Same rules as dimensional bridges (`dimensional-modeling/references/bridges-and-hierarchies.md`): many-to-many resolution between a fact and a dimension, with a declared fan-out policy:

1. **Measure-preserving** — count once per path; correct when filtered to one bridge attribute at a time.
2. **Measure-allocating** — split measures by a declared weight (equal or proportional).

In a vault context, bridges usually sit between the business vault and gold: they resolve link/satellite multiplicity before facts consume it.

## When to build each

| Need | Build |
| --- | --- |
| "What was the customer's segment when this order happened?" | PIT (or direct satellite as-of join at low volume) |
| Many-to-many between fact and entity | Bridge with declared policy |
| Attribute history audit | Satellite alone — no PIT needed |
| Gold dimension build | Business vault step: hub + latest/current satellite → conformed dimension |

## Rules

- PIT tables are derived; never hand-edit them, rebuild from satellites.
- A bridge's fan-out policy is part of its grain declaration — the spec carries it (`bridge_policy: preserving | allocating`).