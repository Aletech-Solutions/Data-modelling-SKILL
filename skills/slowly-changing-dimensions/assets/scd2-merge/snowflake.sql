-- SCD Type 2 merge — Snowflake
-- Params: {{target}}, {{source}}, {{natural_key}}, {{hash_col}}, {{as_of}}.
MERGE INTO {{target}} AS tgt
USING {{source}} AS src
ON tgt.{{natural_key}} = src.{{natural_key}}
   AND tgt.is_current = TRUE
WHEN MATCHED AND tgt.{{hash_col}} <> src.{{hash_col}} THEN
  UPDATE SET
    tgt.valid_to = src.{{as_of}},
    tgt.is_current = FALSE
WHEN NOT MATCHED THEN
  INSERT ({{natural_key}}, {{hash_col}}, valid_from, valid_to, is_current /*, ...attributes*/)
  VALUES (src.{{natural_key}}, src.{{hash_col}}, src.{{as_of}}, '9999-12-31 00:00:00', TRUE /*, ...*/);

-- Note: Snowflake MERGE cannot UPDATE and INSERT the same target row in one statement;
-- when a batch contains both a change and a first-seen key for the same natural key,
-- split into two statements (close first, then insert) or dedupe the source per key.