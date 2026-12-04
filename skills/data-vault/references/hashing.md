# Hashing

Hash keys make vault joins engine-agnostic and keep business keys out of join predicates.

## Algorithm

- Contract `keys.hash_algo`: `md5` (default — fast, collision risk irrelevant at vault scale) or `sha256` (when compliance demands it).
- Never mix algorithms inside one project; a migration is a decision record.

## Determinism rules

1. **Fixed input order.** Concatenate inputs in a declared order with a fixed separator (e.g. `\u0001`); document the recipe per hash key in the spec or a comment on the column.
2. **Null handling declared.** A null business key hashes differently from the empty string; pick one policy (recommend: null → literal `NULL` sentinel in the concat) and apply it everywhere.
3. **No transformation before hashing** unless the source guarantees equivalence (e.g. "keys are already uppercase"). Trimming/lowering a key changes its hash — if you do it, record it as a deviation.
4. **Same recipe for the same entity across sources.** Two sources' customer ids must hash identically when they denote the same customer; if sources disagree on case/format, resolve in silver BEFORE hashing, and document the resolution.

## Collision handling

- At vault scale (millions of keys), md5 collisions are astronomically unlikely but not impossible: keep the raw business key column next to every hash key (as in the hub template) so a collision is detectable and repairable.
- Lint/reviewer check: every hash key column has its sibling raw key column.

## Engine notes

- Databricks/Snowflake/BigQuery: `md5()` / `sha256()` built-ins, hex output.
- Postgres: `md5(text)` / `sha256(text)` (pgcrypto for sha256 on older versions).
- DuckDB: `md5()` / `sha256()` built-ins.