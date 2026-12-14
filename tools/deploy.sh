#!/usr/bin/env bash
# Publish the reviewed site to https://jiaqian-janelle.github.io/chips/
# Usage: bash deploy.sh [path-to-local-chips-repo]   (default: ~/chips)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO_URL="https://github.com/Jiaqian-Janelle/chips.git"
REPO_DIR="${1:-$HOME/chips}"
MSG="$(head -n 1 "$HERE/CHANGES.md" 2>/dev/null | sed 's/^# *//')"
MSG="${MSG:-Silicon Atlas data update}"
if [ -d "$REPO_DIR/.git" ]; then
  git -C "$REPO_DIR" checkout main
  git -C "$REPO_DIR" pull --ff-only origin main
else
  git clone "$REPO_URL" "$REPO_DIR"
fi
cp -R "$HERE/site/." "$REPO_DIR/"
cd "$REPO_DIR"
git add -A
if git diff --cached --quiet; then echo "Nothing changed. The live site is already up to date."; exit 0; fi
git status --short
git commit -q -m "$MSG

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01We9nynWeqgmbCjwv2PV2JR"
git push origin main
echo; echo "Pushed. GitHub Pages updates in 1-2 minutes: https://jiaqian-janelle.github.io/chips/"
