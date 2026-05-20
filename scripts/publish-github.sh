#!/usr/bin/env bash
# Publie Pantheon sur GitHub + release v1.0.0
set -euo pipefail
cd "$(dirname "$0")/.."

SSH="ssh -F /dev/null -i ~/.ssh/id_ed25519 -o IdentitiesOnly=yes"
export GIT_SSH_COMMAND="$SSH"
REPO="bebecoincoin/pantheon"

echo "==> Synchronisation avec GitHub..."
git fetch origin

if git rev-parse --verify origin/main >/dev/null 2>&1; then
  BEHIND=$(git rev-list --count main..origin/main 2>/dev/null || echo 0)
  AHEAD=$(git rev-list --count origin/main..main 2>/dev/null || echo 0)
  if [ "$BEHIND" -gt 0 ]; then
    echo "    $BEHIND commit(s) sur GitHub — rebase local..."
    git pull --rebase origin main
  fi
  if [ "$AHEAD" -eq 0 ] && [ "$BEHIND" -eq 0 ]; then
    echo "    Déjà à jour avec origin/main."
  fi
fi

echo "==> Push vers GitHub..."
git push -u origin main

echo "==> Tag v1.0.0..."
git tag -f v1.0.0
git push origin v1.0.0 --force

APPIMAGE="release/Pantheon-1.0.0.AppImage"
if [ ! -f "$APPIMAGE" ]; then
  echo "⚠ AppImage introuvable: $APPIMAGE"
  echo "  Lance d'abord: npm run package:linux"
else
  if command -v gh &>/dev/null && gh auth status &>/dev/null; then
    echo "==> Release GitHub ($REPO)..."
    gh release create v1.0.0 "$APPIMAGE" \
      --repo "$REPO" \
      --title "Pantheon v1.0.0" \
      --notes "Première release Electron — Image Lab, 50+ outils cyber, Linux AppImage." \
      2>/dev/null || gh release upload v1.0.0 "$APPIMAGE" --repo "$REPO" --clobber
    echo "✓ https://github.com/$REPO/releases/tag/v1.0.0"
  else
    echo "⚠ gh non connecté — upload manuel requis:"
    echo "  1. gh auth login"
    echo "  2. gh release upload v1.0.0 $APPIMAGE --repo $REPO --clobber"
    echo "  Ou: https://github.com/$REPO/releases/new?tag=v1.0.0"
  fi
fi

echo ""
echo "==> Site web: https://pantheon-d58.pages.dev/"
echo "    Cloudflare Pages redéploie après le push (root: website/)"
