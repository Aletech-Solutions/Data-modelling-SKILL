#!/usr/bin/env bash
# Package the skills/ folder as a zip for Claude app upload (Agent Skills bundle).
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="$REPO/dist"
VERSION="$(python3 -c "import json;print(json.load(open('$REPO/.claude-plugin/plugin.json'))['version'])")"

mkdir -p "$OUT"
ZIP="$OUT/grain-skills-$VERSION.zip"

rm -f "$ZIP"

if command -v zip &> /dev/null; then
    cd "$REPO"
    zip -rq "$ZIP" skills/ \
      -x "*/assets/*.schema.json" \
      -x "*/__pycache__/*" \
      -x "*/.DS_Store"
else
    # Fallback: use Python's zipfile module
    python3 -c "
import zipfile, os
from pathlib import Path

repo = Path('$REPO')
zip_path = '$ZIP'
exclude_patterns = ['*.schema.json', '__pycache__', '.DS_Store']

def should_exclude(path):
    p = str(path)
    return any(pat in p for pat in exclude_patterns)

with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
    skills_dir = repo / 'skills'
    for root, dirs, files in os.walk(skills_dir):
        dirs[:] = [d for d in dirs if d not in ('__pycache__',)]
        for file in files:
            fp = Path(root) / file
            if should_exclude(fp):
                continue
            arcname = fp.relative_to(repo)
            zf.write(fp, arcname)
"
fi

echo "wrote $ZIP"
python3 -c "import zipfile; z=zipfile.ZipFile('$ZIP'); print(f'{len(z.namelist())} files in archive')"