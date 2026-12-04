# SCD types

## Type 1 — Overwrite

The row is updated in place; no history.

- **Use for:** corrections, typos, attributes with no analytical meaning over time (last_login_at when nobody asks "what was it last month").
- **Cost:** none. **Risk:** silent loss of truth — irreversible.

## Type 2 — New row with validity window

A changed attribute value inserts a new row; the old row is closed with `valid_to`. Columns: surrogate key (changes per version), natural/business key (stable), `valid_from`, `valid_to`, `is_current`.

- **Use for:** attributes that change the meaning of history — customer segment, address, plan tier, employee department.
- **Join rule:** facts join as-of the event date (`BETWEEN valid_from AND valid_to`), never to `is_current` alone unless the question is explicitly "today".
- **Cost:** row growth; every fact join needs the as-of condition. **Risk:** joining without as-of silently rewrites history.

## Type 3 — Previous value column

One extra column holds the prior value (`previous_city`, `previous_city_changed_at`). One row per member.

- **Use for:** rare "compare to last state" questions; cheap but shallow — only ONE previous version, and only for attributes you chose at design time.
- **Risk:** teams forget it exists and sum across versions wrongly.

## Type 6 — 1 + 2 + 3 combined

SCD2 rows plus current-value and previous-value columns on each row: "what is it now" and "what was it when this version was current" answerable from one row.

- **Use for:** compliance-heavy dimensions where both current-state and point-in-time queries are common.
- **Cost:** widest tables; declare which columns carry which semantics.

## Decision defaults (grain's opinionated stance)

| Attribute kind | Default |
| --- | --- |
| Business-meaningful (segment, tier, address, status) | Type 2 |
| Corrections / typos / volatile-but-meaningless | Type 1 |
| "Compare to previous" explicitly requested | Type 3 or 6 |
| Unknown | Ask (gate: history); contract `default_scd` when set |

## Validity column conventions

- `valid_from`: timestamp of the change (inclusive).
- `valid_to`: timestamp the row stops being current (exclusive upper bound preferred; open sentinel `9999-12-31` for engines without nullable ranges — state which in the spec).
- `is_current`: boolean convenience; derived, never the source of truth for joins.