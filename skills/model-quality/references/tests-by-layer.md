# Tests by layer

## Bronze

| Test | Enforces | SQL sketch |
| --- | --- | --- |
| `not_empty` | Load produced rows | `SELECT COUNT(*) > 0 FROM brz_orders` |
| `loaded_at_not_null` | Audit column present | `SELECT COUNT(*) FROM brz_orders WHERE _loaded_at IS NULL = 0` |
| `schema_stable` | No silent column drift | Compare column set to previous load (manifest check) |
| `no_dupes_by_source_batch` | Append-only integrity | `(source_file, _loaded_at, natural_key)` unique per batch |

## Silver

| Test | Enforces | SQL sketch |
| --- | --- | --- |
| `natural_key_unique` | Dedupe worked | `GROUP BY customer_id HAVING COUNT(*) > 1` → 0 rows |
| `types_conform` | Final types applied | Column type check against spec (manifest/meta) |
| `fk_coverage` | Parent entity exists | `slv_order.customer_id` ∈ `slv_customer` at ≥ threshold % |
| `no_null_business_key` | Key column filled | `customer_id IS NULL` → 0 rows |

## Gold facts

| Test | Enforces | SQL sketch |
| --- | --- | --- |
| `grain_unique` | GR001/GR002 | `GROUP BY grain_keys HAVING COUNT(*) > 1` → 0 rows |
| `fk_not_null` | DM001 | Every fact FK column: `IS NULL` → 0 rows (unknown `-1` allowed) |
| `fk_resolves` | Referential integrity | FK values exist in the dimension (or are `-1`) |
| `measure_sanity` | Declared bounds | `quantity >= 0`, `net_amount IS NOT NULL` per spec |
| `row_reconciliation` | Layer boundary | silver rows ≥ gold rows, or declared fan-out factor |

## Gold dimensions

| Test | Enforces | SQL sketch |
| --- | --- | --- |
| `surrogate_unique` | Key strategy | `GROUP BY dim_key HAVING COUNT(*) > 1` → 0 |
| `scd2_validity` | SC001 | `valid_from < valid_to`; no overlapping windows per natural key; exactly one `is_current` |
| `unknown_member_exists` | DM001 fallback | Row with key `-1` present |
| `conformed_not_forked` | CF001 | No second table on the same natural key (spec-level check) |

## Running them

- dbt: `tests:` blocks or generic tests (`unique`, `not_null`, `relationships`) + custom singular tests for grain/reconciliation.
- SQLMesh: audits (`unique_columns`, `not_null_columns`, `outliers`, `row_count`).
- Plain SQL/DDL: the sketches above as `.sql` files under the model folder; CI runs them against the example datasets.

Every test names its rule ID in a comment — lint and reviewers cite the same IDs.