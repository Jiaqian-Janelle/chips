#!/usr/bin/env bash
# Directions on a Mac, one command: collect -> analyse with Claude -> build -> check -> publish,
# then save the collected data to the directions-data branch so the weekly GitHub run can reuse it.
#
#   bash ~/chips/tools/directions/mac_run.sh                 full run (about 45 minutes)
#   bash ~/chips/tools/directions/mac_run.sh --skip-collect  analyse what is already collected
#   bash ~/chips/tools/directions/mac_run.sh --no-publish    stop before publishing
set -euo pipefail
TOOL="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$TOOL/../.." && pwd)"
SKIP_COLLECT=0; PUBLISH=1
for a in "$@"; do
  case "$a" in
    --skip-collect) SKIP_COLLECT=1 ;;
    --no-publish) PUBLISH=0 ;;
    *) echo "Unknown option: $a"; exit 1 ;;
  esac
done
G="git -C $REPO -c user.name=Jiaqian-Janelle -c user.email=Jiaqian-Janelle@users.noreply.github.com"

command -v python3 >/dev/null || { echo "python3 not found. Install it with: xcode-select --install"; exit 1; }
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' || { echo "Python 3.9 or newer is needed."; exit 1; }

# Claude credentials: an API key if one is set or saved, otherwise sign in with the Claude Console (no key needed).
if [ -z "${ANTHROPIC_API_KEY:-}" ] && ! grep -qs ANTHROPIC_API_KEY "$HOME/.chips-directions.env"; then
  if ! command -v ant >/dev/null; then
    if command -v brew >/dev/null; then
      echo "== Installing the Claude command-line tool (ant) =="
      brew install anthropics/tap/ant
    else
      echo "Homebrew is not installed, so the no-key sign-in is not available."
      printf "Paste a Claude API key instead (input hidden), or press Enter to stop: "; read -rs KEY; echo
      [ -n "$KEY" ] || { echo "Stopped. Install Homebrew from https://brew.sh and run this again to sign in without a key."; exit 1; }
      export ANTHROPIC_API_KEY="$KEY"
    fi
  fi
  if [ -z "${ANTHROPIC_API_KEY:-}" ]; then
    if ! ant auth print-credentials --access-token >/dev/null 2>&1; then
      echo "== Sign in to Claude in the browser window that opens (choose your organization and workspace) =="
      ant auth login
    fi
    ant auth print-credentials --access-token >/dev/null 2>&1 || { echo "Sign-in did not complete. Run this again."; exit 1; }
    echo "Signed in to Claude. No API key needed."
  fi
fi

echo "== Updating the code =="
$G checkout -q main
$G pull -q --ff-only origin main

cd "$TOOL"
mkdir -p data
if [ ! -s data/corpus.jsonl ] && git -C "$REPO" ls-remote --exit-code --heads origin directions-data >/dev/null 2>&1; then
  echo "== Restoring data saved by earlier runs =="
  git -C "$REPO" fetch -q origin directions-data
  git -C "$REPO" archive origin/directions-data data | tar -x -C "$TOOL"
fi

START=$(date +%s)
if [ "$SKIP_COLLECT" = "0" ]; then
  echo; echo "== 1/4 Collect (about 25-35 minutes, arXiv asks for a pause between requests) =="
  python3 -m directions.collect
fi
echo; echo "== 2/4 Analyse with Claude =="
DIRECTIONS_CONCURRENCY=8 python3 -m directions.analyze --yes --no-private
echo; echo "== 3/4 Build =="
python3 -m directions.build
echo; echo "== 4/4 Check =="
python3 -m directions.check

echo; echo "== Saving collected data to the directions-data branch =="
TMP=$(mktemp -d)
cp -R data "$TMP/data"
du -sh "$TMP/data" | sed 's/^/   size: /'
( cd "$TMP" && git init -q && git checkout -q -b directions-data \
  && git -c user.name=Jiaqian-Janelle -c user.email=Jiaqian-Janelle@users.noreply.github.com add data \
  && git -c user.name=Jiaqian-Janelle -c user.email=Jiaqian-Janelle@users.noreply.github.com commit -q -m "Directions data $(date +%Y-%m-%d)" \
  && git push -q -f "$(git -C "$REPO" remote get-url origin)" directions-data ) || echo "   Could not save the data branch. The page can still be published."
rm -rf "$TMP"

if [ "$PUBLISH" = "1" ]; then
  echo; echo "== Publishing =="
  mkdir -p "$REPO/directions"
  cp site/directions/index.html "$REPO/directions/index.html"
  $G add directions/index.html
  if $G diff --cached --quiet; then
    echo "Nothing changed."
  else
    $G commit -q -m "Directions update $(date +%Y-%m-%d)"
    $G pull -q --rebase origin main
    $G push -q origin main
    echo "Published. Live in 1-2 minutes: https://jiaqian-janelle.github.io/chips/directions/"
  fi
fi
echo "Done in about $(( ($(date +%s) - START) / 60 )) minutes."
open "site/directions/index.html" 2>/dev/null || true
