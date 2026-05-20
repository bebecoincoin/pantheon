#!/usr/bin/env bash
# Prévisualiser le site Pantheon en local
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PORT="${1:-8080}"
echo "Site Pantheon → http://localhost:$PORT"
echo "Ctrl+C pour arrêter"
cd "$ROOT/website"
python3 -m http.server "$PORT"
