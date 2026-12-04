# Naming scheme

## Tables

| Layer | Pattern | Example |
| --- | --- | --- |
| Bronze | `brz_<source_table>` | `brz_orders` |
| Silver | `slv_<entity>` | `slv_customer` |
| Fact | `fct_<process>[_grain]` | `fct_order_line`, `fct_account_balance_m` |
| Dimension | `dim_<entity>` | `dim_customer`, `dim_date` |
| Bridge | `brg_<left>_<right>` | `brg_policy_vehicle` |
| PIT | `pit_<entity>` | `pit_customer` |
| Vault hub/link/sat | `hub_<entity>` / `link_<a>_<b>` / `sat_<parent>_<aspect>` | `hub_customer`, `link_customer_order`, `sat_customer_details` |

- Singular entity names; no plurals, no abbreviations beyond the contract's prefix list.
- Grain in the fact name when it is not obvious: `_line`, `_m` (monthly), `_event`.
- Case per contract (`snake` default): `fct_order_line`, never `FCT_ORDER_LINE` or `fctOrderLine`.

## Columns

- Same case as tables. Timestamps end with `naming.timestamp_suffix` (`_at`): `order_placed_at`, `loaded_at`.
- Booleans as predicates: `is_current`, `is_deleted`, `has_discount`.
- Amounts: `<measure>_amount` or the business term (`net_amount`); quantities: `<thing>_quantity` or `_count`.
- Foreign keys: `<entity>_id` matching the referenced natural key name; surrogate FKs: `<entity>_hk` (vault convention) or `<entity>_key`.
- No reserved words, no leading digits, no double underscores except layer metadata (`_loaded_at`, `_source_file`).

## Views, CTEs, aliases

- Views follow the same table patterns with a `v_` prefix only when the contract allows; prefer materialized models.
- CTE names describe the step (`deduped_items`, `current_customer`), not `t1`/`tmp`.
- SQL aliases in joins: short but meaningful (`o`, `oi`, `c`) — never `a`, `b`, `x`.

## What breaks it

- `dim_customer_v2`, `fct_orders_final_FINAL` — version suffixes are a smell; fix the model or record a decision.
- Mixed case across layers — pick the contract's case and enforce via lint NM001.