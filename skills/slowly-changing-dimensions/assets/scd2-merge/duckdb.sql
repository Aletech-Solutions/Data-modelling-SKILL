-- SCD Type 2 merge — DuckDB (MERGE supported since 0.10)
MERGE INTO {{target}} AS tgt
USING {{source}} AS src
ON tgt.{{natural_key}} = src.{{natural_key}}
   AND tgt.is_current = TRUE
WHEN MATCHED AND tgt.{{hash_col}} IS DISTINCT FROM src.{{hash_col}} THEN
  UPDATE SET
    valid_to = src.{{as_of}},
    is_current = FALSE
WHEN NOT MATCHED THEN
  INSERT ({{natural_key}}, {{hash_col}}, valid_from, valid_to, is_current /*, ...attributes*/)
  VALUES (src.{{natural_key}}, src.{{hash_col}}, src.{{as_of}}, TIMESTAMP '9999-12-31 00:00:00', TRUE /*, ...*/);

-- DuckDB MERGE evaluates all clauses per row; a key that is both matched-changed and
-- needs insert in the same batch is not possible (one row per natural key per batch),
-- so dedupe the source per {{natural_key}} (keep latest {{as_of}}) before merging.