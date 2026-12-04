-- SCD Type 2 — BigQuery (no MERGE on non-Delta tables; use a two-statement pattern)
-- Statement 1: close changed current rows.
UPDATE `{{project}}.{{dataset}}.{{target}}` AS tgt
SET valid_to = src.{{as_of}}, is_current = FALSE
FROM `{{project}}.{{dataset}}.{{source}}` AS src
WHERE tgt.{{natural_key}} = src.{{natural_key}}
  AND tgt.is_current
  AND tgt.{{hash_col}} <> src.{{hash_col}};

-- Statement 2: insert new current rows (first-seen keys and changed keys).
INSERT INTO `{{project}}.{{dataset}}.{{target}}`
  ({{natural_key}}, {{hash_col}}, valid_from, valid_to, is_current /*, ...attributes*/)
SELECT src.{{natural_key}}, src.{{hash_col}}, src.{{as_of}},
       TIMESTAMP '9999-12-31 00:00:00', TRUE /*, ...*/
FROM `{{project}}.{{dataset}}.{{source}}` AS src
LEFT JOIN `{{project}}.{{dataset}}.{{target}}` AS tgt
  ON tgt.{{natural_key}} = src.{{natural_key}} AND tgt.is_current
WHERE tgt.{{natural_key}} IS NULL
   OR tgt.{{hash_col}} <> src.{{hash_col}};

-- BigQuery UPDATE ... FROM requires the target to be a standard table in a dataset
-- (not a view or external table). Wrap both statements in one transaction script
-- when atomicity matters: BEGIN...COMMIT is not supported; use a transaction
-- via the client API or accept eventual consistency between the two statements.