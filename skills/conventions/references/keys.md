# Keys

## Natural vs surrogate

- **Natural key:** the business key from the source (order number, customer id). Always kept as a column — it is the audit anchor.
- **Surrogate key:** the warehouse's own key for the row/version. Strategy per contract `keys.surrogate`.

## Hash surrogate (default)

`hash(natural_key)` with the determinism rules from `data-vault/references/hashing.md`: fixed input order, declared null policy, no silent transformation, same recipe across sources for the same entity.

- Pros: deterministic across environments and reloads; no sequence coordination; works for SCD2 versions (hash of natural key + version discriminator).
- Cons: opaque in ad-hoc queries — always keep the natural key column next to it.

## Sequence surrogate

Engine-native identity/autoincrement. Use when the engine demands it or when keys must be short and human-readable. Record the choice as a decision (KY001 fires on divergence from the contract).

- Pros: compact, index-friendly, familiar.
- Cons: not reproducible across environments; SCD2 versions need care (one sequence per table, not per version).

## Composite keys

Allowed for bridges and many-to-many resolution (`brg_policy_vehicle`: policy_id + vehicle_id). For facts, prefer a single surrogate grain key when the grain is composite — it simplifies joins and tests.

## Unknown member

Every dimension has the row with key `keys.unknown_member_key` (`-1` default). Fact FKs resolve to it when the real member is missing `[DM001]`. The unknown row carries placeholder attributes ("Unknown", current timestamp) and is excluded from "real member" counts by convention — document the exclusion in the dimension's spec.

## Key rotation

When a natural key format changes (source migration), do NOT re-hash history silently: add the new key as a column, backfill with a decision record, and deprecate the old one. Rotating a surrogate invalidates every fact FK — treat it as a project, not a refactor.