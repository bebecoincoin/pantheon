#!/usr/bin/env bash
# Exporte le site vitrine Pantheon (Cloudflare Pages / GitHub Pages)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="${1:-$HOME/Pantheon-site}"

rm -rf "$DEST"
mkdir -p "$DEST"
rsync -a "$ROOT/website/" "$DEST/"

echo ""
echo "✓ Site exporté vers: $DEST"
echo ""
echo "Prévisualiser en local:"
echo "  cd $DEST && python3 -m http.server 8080"
echo "  → http://localhost:8080"
echo ""
echo "Cloudflare Pages:"
echo "  1. Crée un repo GitHub (ex: Pantheon-site)"
echo "  2. cd $DEST && git init -b main && git add . && git commit -m 'Pantheon site'"
echo "  3. git remote add origin git@github.com:bebecoincoin/Pantheon-site.git"
echo "  4. git push -u origin main"
echo "  5. Cloudflare Pages → Connect repo → Root: / (pas de build)"
echo ""
