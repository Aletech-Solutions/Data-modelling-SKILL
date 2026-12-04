# ODCS mapping (data contracts)

Open Data Contract Standard (ODCS) is one common contract format; `grain` does not require it, but when a team wants machine-readable contracts, map the model spec + tests to ODCS fields like this:

| grain concept | ODCS field | Notes |
| --- | --- | --- |
| Model name | `dataProduct.name` / `entities[].name` | One entity per model |
| Layer | `properties.layer` (custom) or schema namespace | bronze/silver/gold |
| Grain | `entities[].fields` + custom `grain` property | The grain sentence lives here verbatim |
| Columns + types | `entities[].fields[]` (name, physicalType, logicalType) | From the spec's declared columns |
| Keys | `entities[].fields[].primaryKey` / `unique` | Natural + surrogate per `keys` contract |
| FKs | `entities[].fields[].references` | Dimension refs with as-of logic noted in description |
| Tests | `quality.dimensions[]` or custom `tests[]` | Each test becomes a quality check with its rule ID |
| Freshness SLA | `availability.sla.freshness` | From the contract/spe c |
| Ownership | `dataProduct.properties.owner` / `contract.source` | Team or person |
| Definitions | `entities[].fields[].description` + custom `definitions` block | Business definitions with `proposed` status flagged |

## Rules

1. **Generate, never hand-maintain.** The contract file is rendered from the model spec + test definitions; two hand-written copies drift.
2. **Rule IDs travel with tests.** A quality check that fails cites GR001/DM001/... so the reviewer and the linter agree on what broke.
3. **`proposed` stays visible.** Definitions or gates still proposed are marked in the contract (`status: proposed`) — a contract that hides uncertainty is worse than none.
4. Other formats (dbt schema.yml, SQLMesh audits, Great Expectations) map the same way: spec is canonical, format is a render target.