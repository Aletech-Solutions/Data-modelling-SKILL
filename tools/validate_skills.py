# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6.0"]
# ///
"""Validate skill folders: frontmatter present, name matches folder, description length sane.

Usage:
    uv run tools/validate_skills.py            # validate all skills under skills/
    uv run tools/validate_skills.py --strict   # also enforce max description length 1024
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    print("error: pyyaml required (run with: uv run validate_skills.py)", file=sys.stderr)
    raise SystemExit(2)

REPO = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO / "skills"
MAX_DESC = 1024  # Agent Skills spec guidance; --strict enforces it as an error


def parse_frontmatter(text: str) -> dict | None:
    m = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not m:
        return None
    try:
        return yaml.safe_load(m.group(1)) or {}
    except Exception:
        return None


def main() -> int:
    ap = argparse.ArgumentParser(description="validate skill folders")
    ap.add_argument("--strict", action="store_true", help="treat long descriptions as errors")
    args = ap.parse_args()

    errors: list[str] = []
    warnings: list[str] = []

    if not SKILLS_DIR.is_dir():
        print("error: skills/ directory not found", file=sys.stderr)
        return 2

    for skill_dir in sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir()):
        skill_md = skill_dir / "SKILL.md"
        name = skill_dir.name

        if not skill_md.exists():
            errors.append(f"{name}: missing SKILL.md")
            continue

        fm = parse_frontmatter(skill_md.read_text())
        if fm is None:
            errors.append(f"{name}: SKILL.md has no YAML frontmatter (--- ... ---)")
            continue

        fm_name = fm.get("name")
        if fm_name != name:
            errors.append(f"{name}: frontmatter name '{fm_name}' != folder name '{name}'")

        desc = fm.get("description") or ""
        if not desc:
            errors.append(f"{name}: missing description")
        elif len(desc) > MAX_DESC:
            msg = f"{name}: description is {len(desc)} chars (max {MAX_DESC})"
            (errors if args.strict else warnings).append(msg)

        # Cross-trigger guard: dimensional-modeling must not claim the Snowflake platform,
        # physical-design must not claim snowflake schema.
        if name == "dimensional-modeling" and re.search(r"\bsnowflake\b(?! schema)", desc, re.I):
            warnings.append(f"{name}: description mentions 'snowflake' without 'schema' — may cross-trigger with physical-design")
        if name == "physical-design" and re.search(r"(?<!not )snowflake schema", desc, re.I):
            errors.append(f"{name}: description mentions 'snowflake schema' — belongs to dimensional-modeling")

    for w in warnings:
        print(f"warning: {w}")
    for e in errors:
        print(f"error: {e}")

    if errors:
        print(f"\n{len(errors)} error(s), {len(warnings)} warning(s)")
        return 1
    print(f"ok — {len(list(SKILLS_DIR.iterdir()))} skills validated, {len(warnings)} warning(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())