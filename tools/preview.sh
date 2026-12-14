#!/usr/bin/env bash
# Preview the site on this Mac at http://localhost:8000 (Ctrl+C to stop).
set -euo pipefail
cd "$(dirname "$0")/site"
PORT="${1:-8000}"
command -v python3 >/dev/null || { echo "python3 not found. Install Xcode command line tools: xcode-select --install"; exit 1; }
( sleep 1; open "http://localhost:${PORT}/" ) &
echo "Serving $(pwd) at http://localhost:${PORT}/  (Ctrl+C to stop)"
python3 -m http.server "${PORT}"
