# Tradeoffs

## Kimball dimensional (star / snowflake)

- **Optimizes:** query speed and analyst comprehension at the serving layer.
- **Costs:** upstream integration work; conformed dimensions must be governed or they fork.
- **Fits:** BI-heavy organizations, moderate source count, consumers who think in "sales by product by month".

## Inmon / 3NF enterprise warehouse

- **Optimizes:** single source of truth, no redundancy, enterprise integration.
- **Costs:** slow to deliver; analysts fight joins; dimensional layer usually still gets built on top anyway.
- **Fits:** canonical-model mandates, heavy regulatory integration, long horizons.

## Data Vault 2.0

- **Optimizes:** auditability, absorbency of schema drift, parallel loading of many sources.
- **Costs:** every answer needs a pivot/business vault step; steeper learning curve; overkill for small stable source sets.
- **Fits:** many volatile sources, lineage/regulatory requirements, integration-heavy platforms.

## One big table (OBT)

- **Optimizes:** zero join cost for one consumer; trivial to reason about at small scale.
- **Costs:** redundancy everywhere, update anomalies, every new consumer re-implements dedupe logic.
- **Fits:** single narrow serving target (one dashboard, one API), prototyping. Never as a warehouse architecture.

## Hybrid (the grain default)

Bronze raw → silver normalized or Data Vault → gold star. Each layer plays to its strength; the contract's `architecture` and `modeling.gold_style` pin the choice so sessions do not relitigate it.