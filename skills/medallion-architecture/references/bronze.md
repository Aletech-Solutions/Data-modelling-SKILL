# Bronze contract

**Purpose:** faithful, replayable landing zone. If silver is wrong or a bug is found downstream, bronze must let you rebuild everything from source without re-extracting.

## Rules

1. **Append-only.** No `UPDATE`, no `DELETE`, no merge-overwrite. Late corrections land as new rows with a later load timestamp; dedupe happens in silver.
2. **Parse, don't transform.** The only allowed type work is parsing to the warehouse's native types (string → timestamp, string → number). No casts that lose information (no rounding, no truncation), no CASE, no COALESCE beyond null-safety of the parse itself.
3. **No joins, no aggregates, no business logic.** If a bronze model contains a `JOIN`, it is not bronze — it is silver wearing a costume `[LY001]`.
4. **Keep the source shape.** One bronze model per source table/file. Column names follow the contract's naming case but are otherwise the source's names; document renames in silver instead.
5. **Load metadata columns** on every bronze table: `_loaded_at` (ingestion timestamp), and `_source_file` or equivalent when loading from files. These make reprocessing and dedupe-by-latest possible.
6. **Idempotent loads.** Re-running the load for the same batch must not duplicate rows in a way silver cannot resolve — prefer append + `_loaded_at`, and let silver dedupe by (natural key, latest `_loaded_at`).

## What breaks it

- "Just clean this one column here" → that logic belongs in silver.
- Deleting bad rows instead of appending corrected ones → you lose the audit trail.
- Renaming columns to something nicer → keep source names; silver owns the vocabulary.