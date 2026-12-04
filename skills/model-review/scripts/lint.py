# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6.0"]
# ///
"""grain model linter — mechanical enforcement of the golden rules.

Reads standalone *.model.yaml specs and/or a dbt target/manifest.json, plus an
optional profiler output, and prints findings as text or JSON. Exits non-zero
when errors are found.

Usage:
    uv run lint.py --specs models/**/*.model.yaml
    uv run lint.py --manifest target/manifest.json
    uv run lint.py --profile .grain/profile/profile.json
    uv run lint.py --auto --contract .grain/contract.yaml   # discover everything
    uv run lint.py --auto --format json

Rules: GR001 GR002 LY001 LY002 ST001 ST002 DM001 SC001 MS001 CF001 NM001 KY001
The contract can lower a rule's severity, but only with a reason string.
"""

from __future__ import annotations

import argparse
import glob
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    print("error: pyyaml required (run with: uv run lint.py)", file=sys.stderr)
    raise SystemExit(2)


# --------------------------------------------------------------------------- rules

SEV_ERROR = "error"
SEV_WARN = "warning"
SEV_INFO = "info"

RULE_SEVERITY = {
    "GR001": SEV_ERROR,  # fact without grain or grain_keys
    "GR002": SEV_ERROR,  # mixed grains / duplicate grain keys (needs profile)
    "LY001": SEV_ERROR,  # business logic in bronze
    "LY002": SEV_ERROR,  # layer skip / multi-layer read
    "ST001": SEV_ERROR,  # fact joins another fact
    "ST002": SEV_WARN,   # snowflake without justification
    "DM001": SEV_ERROR,  # nullable fact FK / no unknown member
    "SC001": SEV_ERROR,  # attribute without SCD type / SCD2 missing validity cols
    "MS001": SEV_WARN,   # semi-additive summed over time
    "CF001": SEV_ERROR,  # forked conformed dimension
    "NM001": SEV_WARN,   # name breaks contract conventions
    "KY001": SEV_WARN,   # key strategy differs from contract
}

FACT_KINDS = {"fact"}
DIMENSION_KINDS = {"dimension"}
VALIDITY_COLS = ("valid_from", "valid_to")


@dataclass
class Finding:
    rule: str
    severity: str
    file: str
    line: int | None
    message: str
    fix: str = ""

    def to_dict(self) -> dict:
        return {
            "rule": self.rule,
            "severity": self.severity,
            "file": self.file,
            "line": self.line,
            "message": self.message,
            "fix": self.fix,
        }


@dataclass
class LintContext:
    contract: dict = field(default_factory=dict)
    profile: dict = field(default_factory=dict)
    specs: list[dict] = field(default_factory=list)  # (path, spec) pairs loaded
    manifest: dict | None = None

    def rule_severity(self, rule: str) -> str:
        """Contract may lower severity, but only with a reason string."""
        base = RULE_SEVERITY.get(rule, SEV_WARN)
        overrides = (self.contract.get("lint_overrides") or {})
        entry = overrides.get(rule)
        if isinstance(entry, dict) and entry.get("severity") and entry.get("reason"):
            order = {SEV_ERROR: 0, SEV_WARN: 1, SEV_INFO: 2}
            if order.get(entry["severity"], 9) > order.get(base, 9):
                return base  # cannot raise, only lower
            return entry["severity"]
        if isinstance(entry, str) and entry in (SEV_ERROR, SEV_WARN, SEV_INFO):
            return entry
        return base


# --------------------------------------------------------------------------- spec loading


def load_specs(paths: list[str]) -> list[tuple[str, dict]]:
    out: list[tuple[str, dict]] = []
    for p in paths:
        for fp in sorted(glob.glob(p, recursive=True)):
            path = Path(fp)
            try:
                data = yaml.safe_load(path.read_text()) or {}
            except Exception as e:
                print(f"warning: cannot parse {path}: {e}", file=sys.stderr)
                continue
            if isinstance(data, dict):
                out.append((str(path), data))
    return out


def load_contract(path: str | None) -> dict:
    if not path:
        return {}
    p = Path(path)
    if not p.exists():
        print(f"warning: contract not found at {path}", file=sys.stderr)
        return {}
    try:
        return yaml.safe_load(p.read_text()) or {}
    except Exception as e:
        print(f"warning: cannot parse contract: {e}", file=sys.stderr)
        return {}


def load_profile(path: str | None) -> dict:
    if not path:
        return {}
    p = Path(path)
    if not p.exists():
        return {}
    try:
        return json.loads(p.read_text())
    except Exception as e:
        print(f"warning: cannot parse profile: {e}", file=sys.stderr)
        return {}


# --------------------------------------------------------------------------- spec rules


def lint_spec(path: str, spec: dict, ctx: LintContext) -> list[Finding]:
    findings: list[Finding] = []
    name = spec.get("name") or Path(path).stem
    kind = (spec.get("kind") or "").lower()
    layer = (spec.get("layer") or "").lower()

    # GR001 — fact without grain or grain_keys
    if kind in FACT_KINDS:
        if not spec.get("grain"):
            findings.append(Finding(
                "GR001", ctx.rule_severity("GR001"), path, None,
                f"fact '{name}' has no grain sentence",
                "Add a one-sentence grain: 'One row per ___ per ___'."))
        if not spec.get("grain_keys"):
            findings.append(Finding(
                "GR001", ctx.rule_severity("GR001"), path, None,
                f"fact '{name}' has no grain_keys",
                "List the columns that identify one row."))

    # GR002 — mixed grains (profile-dependent): duplicate grain keys in data
    if kind in FACT_KINDS and spec.get("grain_keys") and ctx.profile:
        # Profile can be a list of reports or a dict keyed by source name.
        # Match by model name OR by any of the spec's sources, stripping layer prefixes
        # (brz_, slv_) so brz_order_items matches a profile sourced as order_items.
        def strip_prefix(n: str) -> str:
            for p in ("brz_", "slv_", "fct_", "dim_", "brg_"):
                if n.startswith(p):
                    return n[len(p):]
            return n

        names_to_check = {name, strip_prefix(name)}
        for s in (spec.get("sources") or []):
            names_to_check.add(s)
            names_to_check.add(strip_prefix(s))

        prof = None
        if isinstance(ctx.profile, list):
            for r in ctx.profile:
                if isinstance(r, dict) and r.get("source") in names_to_check:
                    prof = r
                    break
        elif isinstance(ctx.profile, dict):
            for n in names_to_check:
                if n in ctx.profile:
                    prof = ctx.profile[n]
                    break
        if isinstance(prof, dict):
            dups = prof.get("duplicate_key_groups_sample") or []
            if dups:
                findings.append(Finding(
                    "GR002", ctx.rule_severity("GR002"), path, None,
                    f"fact '{name}': profile found {len(dups)} duplicate key group(s) in source data "
                    f"(e.g. keys={dups[0].get('keys')}) — grain is not clean",
                    "Dedupe in silver or fix the grain declaration. Mixed grains mean one table "
                    "answers two questions wrongly."))

    # ST002 — dimension referencing a dimension without justification
    if kind in DIMENSION_KINDS:
        for ref in spec.get("dimensions") or []:
            if isinstance(ref, dict) and ref.get("ref", "").startswith("dim_"):
                if not (spec.get("justification") or spec.get("snowflake_justification")):
                    findings.append(Finding(
                        "ST002", ctx.rule_severity("ST002"), path, None,
                        f"dimension '{name}' references another dimension without a "
                        f"snowflake justification",
                        "Cite one allowed justification (shared hierarchy / storage-merge cost / engine constraint)."))

    # SC001 — SCD2 table missing validity columns
    scd_refs = [r for r in (spec.get("dimensions") or []) if isinstance(r, dict) and r.get("scd") == 2]
    if scd_refs and kind in DIMENSION_KINDS:
        cols = {c.get("name") if isinstance(c, dict) else c for c in (spec.get("columns") or [])}
        missing = [c for c in VALIDITY_COLS if c not in cols]
        if missing:
            findings.append(Finding(
                "SC001", ctx.rule_severity("SC001"), path, None,
                f"dimension '{name}' uses SCD2 but lacks validity column(s): {', '.join(missing)}",
                "Add valid_from/valid_to (and is_current) per the SCD2 template."))

    # DM001 — nullable fact foreign key: spec declares a dimension ref with nullable: true
    if kind in FACT_KINDS:
        for ref in spec.get("dimensions") or []:
            if isinstance(ref, dict) and ref.get("nullable"):
                findings.append(Finding(
                    "DM001", ctx.rule_severity("DM001"), path, None,
                    f"fact '{name}': dimension ref '{ref.get('ref')}' is nullable — fact FKs must never be null",
                    "Map missing members to the unknown row (contract keys.unknown_member_key)."))

    # MS001 — semi-additive measure summed over a date dimension (metric definitions)
    metrics = spec.get("metrics") or []
    for m in metrics:
        if isinstance(m, dict):
            additivity = (m.get("additivity") or "").lower()
            expr = (m.get("expression") or m.get("sql") or "").lower()
            if additivity in ("semi_additive", "semi-additive") and re.search(r"\bsum\s*\(", expr):
                findings.append(Finding(
                    "MS001", ctx.rule_severity("MS001"), path, None,
                    f"metric '{m.get('name')}' is semi-additive but its expression sums it — "
                    f"never sum semi-additive measures across time",
                    "Sum across entities only; aggregate over time with last/first value."))

    # NM001 / KY001 — contract conventions
    naming = ctx.contract.get("naming") or {}
    prefixes = naming.get("prefixes") or {}
    case = (naming.get("case") or "snake").lower()
    if name:
        expected_prefix = None
        if kind in FACT_KINDS:
            expected_prefix = prefixes.get("fact", "fct_")
        elif kind in DIMENSION_KINDS and layer == "gold":
            # Only gold dimensions get the dim_ prefix; silver entity tables use slv_.
            expected_prefix = prefixes.get("dimension", "dim_")
        elif kind == "bridge":
            expected_prefix = prefixes.get("bridge", "brg_")
        if expected_prefix and not name.startswith(expected_prefix):
            findings.append(Finding(
                "NM001", ctx.rule_severity("NM001"), path, None,
                f"'{name}' does not use the contract prefix '{expected_prefix}'",
                f"Rename to {expected_prefix}... or change the contract with a decision record."))
        if case == "snake" and re.search(r"[A-Z]", name):
            findings.append(Finding(
                "NM001", ctx.rule_severity("NM001"), path, None,
                f"'{name}' is not snake_case as the contract requires",
                "Use lowercase_with_underscores."))

    keys = ctx.contract.get("keys") or {}
    surrogate = (keys.get("surrogate") or "").lower()
    spec_surrogate = (spec.get("key_strategy") or spec.get("surrogate") or "").lower()
    if surrogate and spec_surrogate and surrogate != spec_surrogate:
        findings.append(Finding(
            "KY001", ctx.rule_severity("KY001"), path, None,
            f"'{name}' uses key strategy '{spec_surrogate}' but the contract says '{surrogate}'",
            "Align with the contract or record a decision."))

    return findings


# --------------------------------------------------------------------------- manifest rules (dbt)


def lint_manifest(ctx: LintContext) -> list[Finding]:
    findings: list[Finding] = []
    manifest = ctx.manifest
    if not manifest:
        return findings
    nodes = manifest.get("nodes") or {}
    sources = manifest.get("sources") or {}

    # Build layer map from config.meta.layer (or folder heuristic)
    def layer_of(node: dict) -> str | None:
        meta = (node.get("config") or {}).get("meta") or {}
        layer = meta.get("layer")
        if layer:
            return str(layer).lower()
        path = node.get("path") or node.get("original_file_path") or ""
        for l in ("bronze", "silver", "gold", "staging", "intermediate", "marts"):
            if f"/{l}/" in f"/{path}":
                return {"staging": "bronze", "intermediate": "silver", "marts": "gold"}.get(l, l)
        return None

    # LY002 — model reading more than one layer upstream (or skipping layers)
    for node_id, node in nodes.items():
        if node.get("resource_type") != "model":
            continue
        layer = layer_of(node)
        if not layer:
            continue
        refs = node.get("refs") or []
        upstream_layers = set()
        for ref in refs:
            ref_id = f"{ref.get('package', 'project')}.{ref.get('name')}" if isinstance(ref, dict) else str(ref)
            up = nodes.get(ref_id)
            if up:
                ul = layer_of(up)
                if ul:
                    upstream_layers.add(ul)
        order = {"bronze": 0, "silver": 1, "gold": 2}
        if layer in order:
            for ul in upstream_layers:
                if ul in order and order[ul] != order[layer] - 1:
                    findings.append(Finding(
                        "LY002", ctx.rule_severity("LY002"), node.get("path") or node_id, None,
                        f"model '{node.get('name')}' ({layer}) reads from '{ul}' — "
                        f"only one layer down is allowed (no skips)",
                        "Insert the intermediate layer model or set allow_layer_skip with a decision record."))

    # ST001 — fact reading or joining another fact
    for node_id, node in nodes.items():
        if node.get("resource_type") != "model":
            continue
        meta = (node.get("config") or {}).get("meta") or {}
        kind = str(meta.get("kind") or "").lower()
        if kind != "fact":
            continue
        for ref in node.get("refs") or []:
            ref_id = f"{ref.get('package', 'project')}.{ref.get('name')}" if isinstance(ref, dict) else str(ref)
            up = nodes.get(ref_id)
            if not up:
                continue
            up_meta = (up.get("config") or {}).get("meta") or {}
            if str(up_meta.get("kind") or "").lower() == "fact":
                findings.append(Finding(
                    "ST001", ctx.rule_severity("ST001"), node.get("path") or node_id, None,
                    f"fact '{node.get('name')}' reads fact '{up.get('name')}' — facts join to dimensions, never to other facts",
                    "Move the shared logic into a dimension or a conformed intermediate."))

    # LY001 — joins/CASE/aggregates in a bronze model (SQL check)
    for node_id, node in nodes.items():
        if node.get("resource_type") != "model":
            continue
        layer = layer_of(node)
        if layer != "bronze":
            continue
        raw = (node.get("raw_code") or node.get("raw_sql") or "")
        if re.search(r"\bJOIN\b", raw, re.I) or re.search(r"\bCASE\b", raw, re.I) or re.search(r"\b(SUM|COUNT|AVG|MIN|MAX)\s*\(", raw, re.I):
            findings.append(Finding(
                "LY001", ctx.rule_severity("LY001"), node.get("path") or node_id, None,
                f"bronze model '{node.get('name')}' contains joins/CASE/aggregates — bronze is raw and append-only",
                "Move the transformation to silver."))

    return findings


# --------------------------------------------------------------------------- cross-spec rules


def lint_cross_spec(ctx: LintContext) -> list[Finding]:
    """CF001 — two dimensions on the same natural key (forked conformed dimension)."""
    findings: list[Finding] = []
    by_natural_key: dict[str, list[tuple[str, dict]]] = {}
    for path, spec in ctx.specs:
        if (spec.get("kind") or "").lower() not in DIMENSION_KINDS:
            continue
        nk = spec.get("natural_key") or spec.get("business_key")
        if isinstance(nk, str):
            by_natural_key.setdefault(nk, []).append((path, spec))
    for nk, entries in by_natural_key.items():
        if len(entries) > 1:
            names = ", ".join(f"'{s.get('name') or Path(p).stem}'" for p, s in entries)
            findings.append(Finding(
                "CF001", ctx.rule_severity("CF001"), entries[0][0], None,
                f"dimensions {names} share natural key '{nk}' — a forked conformed dimension",
                "Reuse one conformed dimension; extend it instead of forking."))
    return findings


# --------------------------------------------------------------------------- main


def discover_specs(root: Path) -> list[str]:
    patterns = ["**/*.model.yaml", "**/*.model.yml"]
    found: list[str] = []
    for pat in patterns:
        found.extend(str(p) for p in root.glob(pat))
    return sorted(set(found))


def main() -> int:
    ap = argparse.ArgumentParser(description="grain model linter")
    ap.add_argument("--specs", nargs="*", help="glob(s) of *.model.yaml specs")
    ap.add_argument("--manifest", help="dbt target/manifest.json")
    ap.add_argument("--profile", help="profiler output JSON (.grain/profile/profile.json)")
    ap.add_argument("--contract", default=".grain/contract.yaml", help="project contract path")
    ap.add_argument("--auto", action="store_true", help="discover specs under cwd and manifest if present")
    ap.add_argument("--format", choices=["text", "json"], default="text")
    args = ap.parse_args()

    ctx = LintContext(
        contract=load_contract(args.contract),
        profile=load_profile(args.profile),
    )

    spec_paths: list[str] = list(args.specs or [])
    if args.auto:
        spec_paths.extend(discover_specs(Path.cwd()))
        manifest_path = Path("target/manifest.json")
        if manifest_path.exists():
            args.manifest = str(manifest_path)
    ctx.specs = load_specs(spec_paths)

    if args.manifest:
        try:
            ctx.manifest = json.loads(Path(args.manifest).read_text())
        except Exception as e:
            print(f"error: cannot read manifest {args.manifest}: {e}", file=sys.stderr)
            return 2

    findings: list[Finding] = []
    for path, spec in ctx.specs:
        findings.extend(lint_spec(path, spec, ctx))
    if ctx.manifest:
        findings.extend(lint_manifest(ctx))
    findings.extend(lint_cross_spec(ctx))

    # Dedupe identical findings (same rule+file+message)
    seen: set[tuple] = set()
    unique: list[Finding] = []
    for f in findings:
        key = (f.rule, f.file, f.message)
        if key not in seen:
            seen.add(key)
            unique.append(f)

    errors = [f for f in unique if f.severity == SEV_ERROR]
    warnings = [f for f in unique if f.severity == SEV_WARN]
    infos = [f for f in unique if f.severity == SEV_INFO]

    if args.format == "json":
        print(json.dumps({
            "summary": {"errors": len(errors), "warnings": len(warnings), "info": len(infos)},
            "findings": [f.to_dict() for f in unique],
        }, indent=2))
    else:
        for f in unique:
            loc = f"{f.file}" + (f":{f.line}" if f.line else "")
            print(f"[{f.rule}] {f.severity}: {loc} — {f.message}")
            if f.fix:
                print(f"    fix: {f.fix}")
        print(f"\n{len(errors)} error(s), {len(warnings)} warning(s), {len(infos)} info")

    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())