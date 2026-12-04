# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Vendor spec/ files into the skills that use them.

Every skill folder is self-contained: agents that copy single skill folders cannot
follow ../ paths into a sibling. Shared files (schemas, render templates) live once
in spec/ and are copied into the skills that need them. CI fails if a copy drifts
(--check mode).

Usage:
    uv run tools/sync_shared.py            # sync
    uv run tools/sync_shared.py --check    # verify only (exit 1 on drift)
"""

from __future__ import annotations

import argparse
import filecmp
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

# skill folder -> list of (source relative to repo, dest relative to skill)
SYNC_MAP: dict[str, list[tuple[str, str]]] = {
    "skills/data-modeling": [
        ("spec/contract.schema.json", "assets/contract.schema.json"),
        ("spec/model.schema.json", "assets/model.schema.json"),
    ],
    "skills/modeling-intake": [
        ("spec/contract.schema.json", "assets/contract.schema.json"),
    ],
    "skills/dimensional-modeling": [
        ("spec/model.schema.json", "assets/model.schema.json"),
    ],
    "skills/model-quality": [
        ("spec/model.schema.json", "assets/model.schema.json"),
    ],
    "skills/model-review": [
        ("spec/contract.schema.json", "assets/contract.schema.json"),
        ("spec/model.schema.json", "assets/model.schema.json"),
    ],
}


def main() -> int:
    ap = argparse.ArgumentParser(description="vendor spec/ files into skills")
    ap.add_argument("--check", action="store_true", help="verify only; exit 1 on drift")
    args = ap.parse_args()

    drifted: list[str] = []
    for skill, pairs in SYNC_MAP.items():
        skill_dir = REPO / skill
        for src_rel, dest_rel in pairs:
            src = REPO / src_rel
            dest = skill_dir / dest_rel
            if not src.exists():
                print(f"error: missing source {src_rel}", file=sys.stderr)
                return 2
            if args.check:
                if not dest.exists() or not filecmp.cmp(src, dest, shallow=False):
                    drifted.append(f"{skill}/{dest_rel}")
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dest)
                print(f"synced {src_rel} -> {skill}/{dest_rel}")

    if args.check:
        if drifted:
            print("drift detected (run tools/sync_shared.py):")
            for d in drifted:
                print(f"  - {d}")
            return 1
        print("no drift — all vendored copies match spec/")
    else:
        print("done")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())