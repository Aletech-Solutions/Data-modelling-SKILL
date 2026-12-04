---
name: model-review
description: "Reviews data models for anti-patterns — runs the linter (scripts/lint.py) over model specs, SQL or a dbt manifest, then judges what a script cannot: grain sentence vs SQL, genuine snowflake justification, invented business definitions, missing decision records. Use before declaring any model done, when the user asks for a review, or via /grain:model-review. Reports findings with rule IDs; never edits."
---

# model-review

Two passes: mechanical first (cheap, deterministic), judgment second (fresh context). Findings cite rule IDs from `references/rules/`.

## Pass 1 — Linter (mechanical)

```bash
uv run scripts/lint.py --specs models/**/*.model.yaml          # spec-based rules
uv run scripts/lint.py --manifest target/manifest.json          # dbt lineage rules
uv run scripts/lint.py --profile .grain/profile/profile.json    # data-dependent rules
# or all at once:
uv run scripts/lint.py --auto                                    # discovers what exists
```

Exit code non-zero on errors. The contract can lower a rule's severity, but only with a reason string — the linter records it.

Rules implemented (see `references/rules/` for each): GR001, GR002, LY001, LY002, ST001, ST002, DM001, SC001, MS001, CF001, NM001, KY001.

## Pass 2 — Judgment (reviewer subagent)

The linter cannot check meaning. The reviewer subagent (`agents/model-reviewer.md`, read-only, fresh context) checks:

1. **Grain sentence matches the SQL** — does the query actually produce one row per grain_keys?
2. **Snowflake justification is genuine** — cited, evidenced, and one of the allowed three (shared hierarchy / storage-merge cost / engine constraint). "More normalized" fails.
3. **Business definitions were not invented** — every definition used traces to intake or a decision record; anything else is `proposed`.
4. **Deviations have decision records** — contract breaches without an ADR are findings.
5. **Spec ↔ SQL consistency** — measures/additivity in the spec match what the SQL computes.

## Output format

Every finding: `[RULE_ID] severity: file:line — what, why, suggested fix`. Severity: error (blocks `approved`), warning (fix or record), info. End with a summary line: counts per severity and the verdict (`pass` / `fail`).

## Rules

- Review is read-only: findings only, never edits. The router or user applies fixes.
- A model is `approved` only when the linter passes with zero errors AND the reviewer pass finds no blocking issues.
- Run the reviewer before declaring done; users can invoke it directly via `/grain:model-review`.