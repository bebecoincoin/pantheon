#!/usr/bin/env bash
# Déploie website/ sur Cloudflare Pages (projet pantheon-d58)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/website"

PROJECT="${CF_PAGES_PROJECT:-pantheon-d58}"

if command -v wrangler &>/dev/null; then
  echo "==> Deploy Cloudflare Pages ($PROJECT)..."
  wrangler pages deploy . --project-name="$PROJECT"
  echo "✓ https://${PROJECT}.pages.dev/"
elif npx wrangler --version &>/dev/null 2>&1; then
  echo "==> Deploy via npx wrangler..."
  npx wrangler pages deploy . --project-name="$PROJECT"
  echo "✓ https://${PROJECT}.pages.dev/"
else
  echo "Wrangler non disponible. Déploiement manuel :"
  echo ""
  echo "  1. Push sur GitHub (main) — Cloudflare Pages redéploie auto si connecté"
  echo "  2. Root directory du projet CF : website/"
  echo "  3. Build command : (aucun)"
  echo ""
  echo "  Ou installe wrangler : npm i -g wrangler && wrangler login"
  echo "  Puis relance : ./scripts/deploy-pages.sh"
fi
