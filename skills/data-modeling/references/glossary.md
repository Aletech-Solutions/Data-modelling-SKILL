# Glossary

- **Grain** — what one row of a fact table represents, stated as "one row per ___ per ___". The first design decision; everything else follows from it.
- **Fact table** — table of measurable events or snapshots, keyed by foreign keys to dimensions. Types: transaction, periodic snapshot, accumulating snapshot, factless.
- **Dimension table** — context for the facts: who, what, where, when, why. Normalized (snowflake) or denormalized (star).
- **Conformed dimension** — a dimension defined once and reused across business processes (e.g. `dim_date`, `dim_customer`). Never forked.
- **Bus matrix** — grid of business processes × conformed dimensions; the roadmap for a dimensional warehouse.
- **Medallion architecture** — bronze (raw, append-only) → silver (typed, cleaned, deduplicated) → gold (business-ready facts and dimensions).
- **SCD (slowly changing dimension)** — policy for keeping history of dimension attribute changes: Type 1 (overwrite), Type 2 (new row with validity window), Type 3 (previous value column), Type 6 (1+2+3).
- **Data Vault 2.0** — hub (business key), link (relationship), satellite (attributes over time) model; raw and auditable silver layer.
- **PIT table** — point-in-time table that pre-joins links/satellites so facts can get "as of" dimension attributes without scanning history.
- **Bridge table** — many-to-many resolution between a fact and a dimension, with measure-preserving or measure-allocating fan-out policies.
- **Additivity** — whether a measure can be summed: additive (amounts), semi-additive (balances, across some dimensions only), non-additive (ratios, prices).
- **Degenerate dimension** — key that lives in the fact table with no dimension of its own (e.g. order number, invoice id).
- **Unknown member row** — sentinel row (key `-1`) that foreign keys point to when the real member does not exist yet; keeps fact FKs non-null.
- **Late-arriving fact** — a fact whose event date precedes the dimension history; handled with inferred member rows or backfill policy.
- **Contract** — `.grain/contract.yaml` in the user's project: layering, styles, keys, naming, engine, transform tool. Read first by every skill.
- **Model spec** — `*.model.yaml`, the tool-agnostic intermediate representation a skill writes and a renderer turns into dbt/SQLMesh/DDL.
- **Decision record** — numbered ADR under `decisions_dir`; required for deviations from the contract and for defaults taken while unattended.