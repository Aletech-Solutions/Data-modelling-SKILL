---
name: conventions
description: Enforces naming and key conventions — table and column prefixes, case, surrogate key strategy (hash vs sequence), unknown-member value, timestamp suffixes. Use when creating or reviewing any model name, key column, or when the user asks how things should be named. The contract's naming and keys sections are the source of truth; this skill applies them consistently.
---

# conventions

Names and keys are contracts too. The project contract (`naming` and `keys` sections) decides; this skill makes every model obey and flags drift.

## Step 1 — Read the contract

- `naming.case` — snake (default) or pascal.
- `naming.prefixes` — bronze `brz_`, silver `slv_`, fact `fct_`, dimension `dim_`, bridge `brg_` (defaults; override allowed).
- `naming.timestamp_suffix` — `_at` (default).
- `keys.surrogate` — hash (default) or sequence.
- `keys.hash_algo` — md5 (default) or sha256.
- `keys.unknown_member_key` — `-1` (default).

## Step 2 — Apply

Table names: `<prefix><entity>` in the contract's case, singular entity (`dim_customer`, not `dim_customers`). Column names: same case; timestamps end with the suffix (`order_placed_at`); booleans read as predicates (`is_current`, `has_discount`).

Keys:

- **Hash surrogate (default):** deterministic hash of the natural key per `keys/hash_algo`; recipe documented (see `data-vault/references/hashing.md` — same determinism rules apply outside vaults).
- **Sequence surrogate:** engine-native autoincrement/identity; use when the engine's sequence is the only sane option (e.g. some legacy marts) — record why.
- **Unknown member:** every dimension carries the row with key `unknown_member_key`; every fact FK resolves to it instead of null `[DM001]`.

## Step 3 — Flag drift

Lint rule NM001 fires when a name breaks the contract's conventions; KY001 when the key strategy differs. Fix in the model, or change the contract with a decision record — never silently diverge.

## References

- `references/naming.md` — full naming scheme: tables, columns, aliases, CTEs, views.
- `references/keys.md` — surrogate strategies in depth, natural vs composite keys, key rotation.