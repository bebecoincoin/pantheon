#!/usr/bin/env bash
# Publie Pantheon sur GitHub + release v1.0.0
set -euo pipefail
cd "$(dirname "$0")/.."

echo "==> Push vers GitHub..."
GIT_SSH_COMMAND="ssh -F /dev/null -i ~/.ssh/id_ed25519 -o IdentitiesOnly=yes" \
  git push -u origin main

echo "==> Tag v1.0.0 (si pas déjà fait)..."
git tag -f v1.0.0 2>/dev/null || git tag v1.0.0
GIT_SSH_COMMAND="ssh -F /dev/null -i ~/.ssh/id_ed25519 -o IdentitiesOnly=yes" \
  git push origin v1.0.0 --force

if command -v gh &>/dev/null; then
  echo "==> Release GitHub..."
  gh release create v1.0.0 \
    release/Pantheon-1.0.0.AppImage \
    --title "Pantheon v1.0.0" \
    --notes "Première release Electron — Image Lab, 50+ outils cyber, Linux AppImage." \
    2>/dev/null || gh release upload v1.0.0 release/Pantheon-1.0.0.AppImage --clobber
else
  echo "Installez gh CLI ou uploadez manuellement release/Pantheon-1.0.0.AppImage sur GitHub Releases."
fi

echo "==> Site web: https://pantheon-d58.pages.dev/"
echo "    Deploy: ./scripts/deploy-pages.sh  (ou push main → Cloudflare auto)"
echo "    Repo: https://github.com/bebecoincoin/pantheon"
