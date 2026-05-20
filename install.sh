#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 -m pip install -r requirements.txt --user
echo ""
echo "Lance l'application : python3 pantheon.py"
