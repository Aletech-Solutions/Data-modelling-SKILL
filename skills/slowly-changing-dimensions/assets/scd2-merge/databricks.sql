-- SCD Type 2 merge — Databricks (Delta Lake)
-- Params: {{target}} target table, {{source}} staging relation, {{natural_key}} business key column,
--         {{hash_col}} hash of tracked attributes, {{as_of}} event timestamp column in source.
MERGE INTO {{target}} AS tgt
USING {{source}} AS src
ON tgt.{{natural_key}} = src.{{natural_key}}
   AND tgt.is_current = TRUE
WHEN MATCHED AND (tgt.{{hash_col}} <> src.{{hash_col}} OR tgt.{{hash_col}} IS NULL) THEN
  UPDATE SET
    tgt.valid_to = src.{{as_of}},
    tgt.is_current = FALSE
WHEN NOT MATCHED THEN
  INSERT ({{natural_key}}, {{hash_col}}, valid_from, valid_to, is_current /*, ...attributes*/)
  VALUES (src.{{natural_key}}, src.{{hash_col}}, src.{{as_of}}, TIMESTAMP '9999-12-31 00:00:00', TRUE /*, ...*/);

-- Two-step variant when a single MERGE must both close and insert (same batch changes twice):
-- run the UPDATE-close first, then INSERT new current rows. Delta's MERGE handles
-- match-then-insert in one pass only when keys are unique per batch; dedupe source first.