-- SCD Type 2 merge — PostgreSQL (CTE pattern; MERGE exists in PG15+ but CTE works everywhere)
WITH src AS (
  SELECT {{natural_key}}, {{hash_col}}, {{as_of}} /*, ...attributes*/ FROM {{source}}
),
changed AS (
  SELECT src.*
  FROM src
  JOIN {{target}} tgt
    ON tgt.{{natural_key}} = src.{{natural_key}}
   AND tgt.is_current
  WHERE tgt.{{hash_col}} IS DISTINCT FROM src.{{hash_col}}
),
closed AS (
  UPDATE {{target}} tgt
  SET valid_to = c.{{as_of}}, is_current = FALSE
  FROM changed c
  WHERE tgt.{{natural_key}} = c.{{natural_key}} AND tgt.is_current
  RETURNING tgt.{{natural_key}}
)
INSERT INTO {{target}} ({{natural_key}}, {{hash_col}}, valid_from, valid_to, is_current /*, ...attributes*/)
SELECT s.{{natural_key}}, s.{{hash_col}}, s.{{as_of}}, '9999-12-31'::timestamp, TRUE /*, ...*/
FROM src s
WHERE NOT EXISTS (SELECT 1 FROM closed c WHERE c.{{natural_key}} = s.{{natural_key}})
   OR EXISTS (SELECT 1 FROM changed ch WHERE ch.{{natural_key}} = s.{{natural_key}});

-- Note: the INSERT must re-check `changed` because a key can be both changed and
-- need a new current row; the pattern above inserts for every changed or new key.
-- For strict correctness under concurrency, run inside a SERIALIZABLE transaction
-- or add a unique index on ({{natural_key}}, valid_from).