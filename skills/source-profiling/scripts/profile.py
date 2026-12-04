# /// script
# requires-python = ">=3.10"
# dependencies = ["duckdb>=1.0"]
# ///
"""grain source profiler — read-only data grounding for modeling.

Profiles CSV, Parquet or Postgres sources with DuckDB and writes a JSON report
per input under the output directory: types, null rates, distinct counts,
candidate keys, grain proposal (smallest unique column combination), duplicate
key groups, and date ranges for late-data detection.

Usage:
    uv run profile.py --input orders.csv order_items.csv --out .grain/profile/
    uv run profile.py --dsn postgresql://user@host/db --table public.orders --out .grain/profile/
    uv run profile.py --input data/*.parquet --sample 1000000 --out .grain/profile/

Exit code is always 0 unless the profiler itself fails; findings are data, not errors.
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path

import duckdb


def relation_expr(path: Path | None, table: str | None) -> str:
    """Return a DuckDB table expression (no alias, no sample clause)."""
    if path is not None:
        if path.suffix == ".csv":
            return f"read_csv_auto('{path}')"
        return f"read_parquet('{path}')"
    if table:
        return f'"{table}"'
    raise SystemExit("provide --input and/or --dsn+--table")


def sampled(con, rel: str, sample: int | None) -> str:
    """Return a SQL expression for the (optionally sampled) relation.

    USING SAMPLE is a table-function clause in DuckDB, so it must follow the
    table function directly — not be appended inside a subquery. We materialize
    the sample into a temp view once and reuse it everywhere.
    """
    if not sample:
        return rel
    # Materialize the sample as a temp table so every downstream query is simple.
    tmp = f"_sample_{abs(hash(rel)) % 10**12}"
    con.execute(f"CREATE OR REPLACE TEMP TABLE {tmp} AS SELECT * FROM {rel} USING SAMPLE {sample} ROWS (REPEATABLE(42))")
    return tmp


def profile_relation(con, name: str, rel: str, sample: int | None) -> dict:
    out: dict = {"source": name}
    src = sampled(con, rel, sample)

    cols = con.execute(f"DESCRIBE SELECT * FROM {src}").fetchall()
    columns = [{"name": c[0], "type": c[1]} for c in cols]
    out["columns"] = columns

    total = con.execute(f"SELECT COUNT(*) FROM {src}").fetchone()[0]
    out["row_count"] = total

    nulls: dict[str, int] = {}
    distinct: dict[str, int] = {}
    for c in columns:
        row = con.execute(
            f'SELECT COUNT(*) - COUNT("{c["name"]}"), COUNT(DISTINCT "{c["name"]}") FROM {src}'
        ).fetchone()
        nulls[c["name"]] = row[0]
        distinct[c["name"]] = row[1]
    out["null_rates"] = {k: round(v / total, 4) if total else None for k, v in nulls.items()}
    out["distinct_counts"] = distinct

    # Candidate keys: single columns that are unique (ignoring nulls).
    # Exclude likely measure columns (float/decimal types) from key candidacy.
    candidates_1: list[str] = []
    for c in columns:
        t = c["type"].upper()
        is_measure_type = any(x in t for x in ("DOUBLE", "FLOAT", "DECIMAL", "NUMERIC"))
        if is_measure_type:
            continue
        n_unique = con.execute(
            f'SELECT COUNT(*) FROM (SELECT DISTINCT "{c["name"]}" FROM {src} WHERE "{c["name"]}" IS NOT NULL)'
        ).fetchone()[0]
        n_nonnull = total - nulls[c["name"]]
        if n_nonnull > 0 and n_unique == n_nonnull:
            candidates_1.append(c["name"])
    out["candidate_keys_single"] = candidates_1

    # Grain proposal: smallest unique combination (up to 3 columns) among low-cardinality ones.
    # Prefer integer/varchar keys over floats; exclude obvious measure columns.
    grain_proposal: list[str] | None = None
    if not candidates_1:
        # Filter out likely measures (float/decimal types with high cardinality)
        key_pool = []
        for c in columns:
            t = c["type"].upper()
            is_measure_type = any(x in t for x in ("DOUBLE", "FLOAT", "DECIMAL", "NUMERIC"))
            if not is_measure_type and 0 < distinct[c["name"]] <= max(1000, total // 2):
                key_pool.append(c["name"])
        key_pool.sort(key=lambda n: distinct[n])
        key_pool = key_pool[:8]
        best: tuple[int, list[str]] | None = None
        for size in (1, 2, 3):
            for combo in itertools.combinations(key_pool, size):
                sel = ", ".join(f'"{n}"' for n in combo)
                n_rows = con.execute(f"SELECT COUNT(*) FROM {src}").fetchone()[0]
                n_distinct = con.execute(
                    f"SELECT COUNT(*) FROM (SELECT DISTINCT {sel} FROM {src})"
                ).fetchone()[0]
                if n_rows == n_distinct and (best is None or size < best[0]):
                    best = (size, list(combo))
                    break
            if best:
                break
        grain_proposal = best[1] if best else None
    else:
        grain_proposal = candidates_1[:1]
    out["grain_proposal"] = grain_proposal

    # Duplicate check on the proposal AND on common key patterns (order_id+line_number style).
    dup_groups: list[dict] = []
    if grain_proposal:
        sel = ", ".join(f'"{n}"' for n in grain_proposal)
        dups = con.execute(
            f"""SELECT {sel}, COUNT(*) AS n FROM {src}
                GROUP BY {sel} HAVING COUNT(*) > 1 ORDER BY n DESC LIMIT 20"""
        ).fetchall()
        dup_groups.extend({"keys": [str(x) for x in r[:-1]], "count": r[-1]} for r in dups)

    # Also check likely composite keys: pairs of key-like columns (name suggests identity).
    # Only flag pairs where the combination is NOT unique but should plausibly be a grain.
    # Exclude obvious FK/dimension references (product_id, customer_id, etc.) — those are
    # not grain keys; only keep columns that look like row identifiers within a process.
    fk_patterns = ("product", "customer", "account", "store", "plan", "user", "city", "email")
    key_like = []
    for c in columns:
        t = c["type"].upper()
        name_lower = c["name"].lower()
        looks_like_key = any(x in name_lower for x in ("id", "key", "number", "code", "no"))
        is_fk = any(x in name_lower for x in fk_patterns)
        if ("VARCHAR" in t or "INT" in t or "INTEGER" in t or "BIGINT" in t) and distinct[c["name"]] > 1:
            if looks_like_key and not is_fk:
                key_like.append(c["name"])
    key_like = key_like[:6]
    checked = set()
    for a, b in itertools.combinations(key_like, 2):
        pair = tuple(sorted([a, b]))
        if pair in checked:
            continue
        checked.add(pair)
        sel = f'"{pair[0]}", "{pair[1]}"'
        n_distinct = con.execute(f"SELECT COUNT(*) FROM (SELECT DISTINCT {sel} FROM {src})").fetchone()[0]
        # Report only if the pair is close to unique but has a few dupes (suspicious grain violation)
        # or far from unique (not a key at all — skip, too noisy).
        if n_distinct >= total * 0.8:
            dups = con.execute(
                f"""SELECT {sel}, COUNT(*) AS n FROM {src}
                    GROUP BY {sel} HAVING COUNT(*) > 1 ORDER BY n DESC LIMIT 5"""
            ).fetchall()
            if dups:
                dup_groups.extend({"keys": [str(x) for x in r[:-1]], "count": r[-1], "note": "composite key check"} for r in dups[:3])
    out["duplicate_key_groups_sample"] = dup_groups[:20]

    # Date ranges for late-data detection.
    date_cols = [c["name"] for c in columns if "DATE" in c["type"].upper() or "TIMESTAMP" in c["type"].upper()]
    ranges: dict[str, dict] = {}
    for d in date_cols[:6]:
        lo, hi = con.execute(f'SELECT MIN("{d}"), MAX("{d}") FROM {src}').fetchone()
        ranges[d] = {"min": str(lo), "max": str(hi)}
    out["date_ranges"] = ranges

    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="grain source profiler (read-only)")
    ap.add_argument("--input", nargs="*", type=Path, help="CSV or Parquet files")
    ap.add_argument("--dsn", help="Postgres DSN (requires --table)")
    ap.add_argument("--table", help="Table to profile via --dsn")
    ap.add_argument("--sample", type=int, default=None, help="Max rows to sample (REPEATABLE seed 42)")
    ap.add_argument("--out", type=Path, default=Path(".grain/profile"), help="Output directory")
    args = ap.parse_args()

    if not args.input and not (args.dsn and args.table):
        ap.error("provide --input files or --dsn with --table")

    args.out.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    if args.dsn:
        try:
            con.execute("INSTALL postgres; LOAD postgres;")
            con.execute(f"ATTACH '{args.dsn}' AS pg (TYPE postgres)")
        except Exception as e:  # pragma: no cover
            print(f"error: cannot attach Postgres source: {e}", file=sys.stderr)
            return 1

    reports = []
    inputs: list[tuple[str, str]] = []
    for p in args.input or []:
        if not p.exists():
            print(f"warning: skipping missing file {p}", file=sys.stderr)
            continue
        inputs.append((p.stem, relation_expr(p, None)))
    if args.dsn and args.table:
        inputs.append((args.table.split(".")[-1], f'pg.{args.table}'))

    for name, rel in inputs:
        print(f"profiling {name} ...", file=sys.stderr)
        try:
            reports.append(profile_relation(con, name, rel, args.sample))
        except Exception as e:
            reports.append({"source": name, "error": str(e)})

    report_path = args.out / "profile.json"
    report_path.write_text(json.dumps(reports, indent=2, default=str))
    print(f"wrote {report_path}")
    for r in reports:
        if "error" in r:
            print(f"  {r['source']}: ERROR {r['error']}")
        else:
            g = r.get("grain_proposal")
            dups = len(r.get("duplicate_key_groups_sample", []))
            print(
                f"  {r['source']}: {r['row_count']} rows, grain proposal {g or 'none'}, "
                f"{dups} duplicate key group(s) in sample"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())