#!/usr/bin/env bash
# Build the review package: /tmp/out/silicon-atlas-<date>.zip
# Usage: bash tools/pack.sh   (run from the repo root, after CHANGES.md is written)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
D="$(date +%Y-%m-%d)"
OUT="/tmp/out/silicon-atlas-$D"
rm -rf "$OUT" && mkdir -p "$OUT/site/economics" "$OUT/site/companies" "$OUT/site/tracker"
cp "$ROOT/index.html" "$ROOT/README.md" "$OUT/site/"
touch "$OUT/site/.nojekyll"
cp "$ROOT/economics/index.html" "$OUT/site/economics/"
cp "$ROOT/companies/index.html" "$OUT/site/companies/"
cp "$ROOT/tracker/index.html" "$OUT/site/tracker/"
cp "$ROOT/tools/preview.sh" "$ROOT/tools/deploy.sh" "$OUT/"
cp "$ROOT/CHANGES.md" "$OUT/CHANGES.md"
chmod +x "$OUT/preview.sh" "$OUT/deploy.sh"
cat > "$OUT/README.md" <<TXT
# Silicon Atlas weekly update ($D)

Review CHANGES.md, then in Terminal:

    bash preview.sh      # local preview at http://localhost:8000
    bash deploy.sh       # publish to GitHub Pages (uses ~/chips, clones it if missing)
TXT
(cd /tmp/out && rm -f "silicon-atlas-$D.zip" && zip -qr "silicon-atlas-$D.zip" "silicon-atlas-$D")
echo "/tmp/out/silicon-atlas-$D.zip"
