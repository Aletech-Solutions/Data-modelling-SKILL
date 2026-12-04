# dbt / SQLMesh layer mapping

The contract's `architecture.layering` picks the vocabulary; the contracts themselves are identical.

| grain layer | dbt folder | dbt prefix/config | SQLMesh schema | Notes |
| --- | --- | --- | --- | --- |
| Bronze | `models/staging/` (raw sources) or `models/bronze/` | `+meta: {layer: bronze}` | `bronze` | One model per source table; append-only |
| Silver | `models/intermediate/` or `models/silver/` | `+meta: {layer: silver}` | `silver` | Deduped, typed, conformed entities |
| Gold | `models/marts/` | `+meta: {layer: gold}` | `gold` | Facts + dimensions only |

## Rules for rendering

1. Put `layer` in `config.meta` on every model — the linter reads lineage and layer from there (`GR001`/`LY002` need it).
2. Folder names follow the contract's `naming.prefixes`; dbt selectors can then target a whole layer (`--select layer:gold`).
3. In SQLMesh, map layers to schemas so cross-layer reads are visible in the DAG and fail lint LY002 early.
4. When `layering: none`, skip folders entirely but keep prefixes — the linter infers layer from the prefix.

## dbt-only teams

Teams that will not adopt standalone `*.model.yaml` specs keep dbt `config.meta` as their spec source (`grain: {kind: fact, grain: "...", ...}`); the linter reads both forms. The standalone spec remains canonical when present.