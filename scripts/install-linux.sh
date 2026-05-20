#!/usr/bin/env bash
# Pantheon — Installation Linux (menu Activités + icône)

set -euo pipefail

APP_NAME="Pantheon"
APP_ID="pantheon"
APPIMAGE_SRC="${1:-}"

if [ -z "$APPIMAGE_SRC" ]; then
  for candidate in \
    "$(dirname "$0")/../release/Pantheon-1.0.0.AppImage" \
    "./Pantheon-1.0.0.AppImage" \
    "$HOME/Téléchargements/Pantheon-1.0.0.AppImage" \
    "$HOME/Downloads/Pantheon-1.0.0.AppImage"; do
    if [ -f "$candidate" ]; then
      APPIMAGE_SRC="$candidate"
      break
    fi
  done
fi

if [ -z "$APPIMAGE_SRC" ] || [ ! -f "$APPIMAGE_SRC" ]; then
  echo "Erreur : AppImage introuvable."
  echo "Usage : $0 /chemin/vers/Pantheon-1.0.0.AppImage"
  exit 1
fi

BIN_DIR="$HOME/.local/bin"
APP_DIR="$HOME/.local/share/applications"
ICON_BASE="$HOME/.local/share/icons/hicolor"

mkdir -p "$BIN_DIR" "$APP_DIR"

DEST_APPIMAGE="$BIN_DIR/${APP_ID}.AppImage"
echo "==> Copie AppImage -> $DEST_APPIMAGE"
cp -f "$APPIMAGE_SRC" "$DEST_APPIMAGE"
chmod +x "$DEST_APPIMAGE"

TMP_EXTRACT=$(mktemp -d)
trap 'rm -rf "$TMP_EXTRACT"' EXIT
echo "==> Extraction de l'icone..."
(
  cd "$TMP_EXTRACT"
  "$DEST_APPIMAGE" --appimage-extract '*.png' >/dev/null 2>&1 || \
    "$DEST_APPIMAGE" --appimage-extract >/dev/null 2>&1
)

ICON_SRC=""
for size in 512 256 128 64 48 32; do
  found=$(find "$TMP_EXTRACT" -type f -name "${size}x${size}.png" 2>/dev/null | head -1)
  if [ -n "$found" ]; then
    target_dir="$ICON_BASE/${size}x${size}/apps"
    mkdir -p "$target_dir"
    cp -f "$found" "$target_dir/${APP_ID}.png"
    [ -z "$ICON_SRC" ] && ICON_SRC="$target_dir/${APP_ID}.png"
  fi
done

if [ -z "$ICON_SRC" ]; then
  ANY_ICON=$(find "$TMP_EXTRACT" -type f -name "icon.png" 2>/dev/null | head -1)
  if [ -n "$ANY_ICON" ]; then
    target_dir="$ICON_BASE/512x512/apps"
    mkdir -p "$target_dir"
    cp -f "$ANY_ICON" "$target_dir/${APP_ID}.png"
    ICON_SRC="$target_dir/${APP_ID}.png"
  fi
fi

DESKTOP_FILE="$APP_DIR/${APP_ID}.desktop"
cat > "$DESKTOP_FILE" <<EOF
[Desktop Entry]
Type=Application
Name=${APP_NAME}
Comment=Boite a outils cybersecurite — OSINT, reseau, forensics
Exec="${DEST_APPIMAGE}" %U
Icon=${APP_ID}
Terminal=false
Categories=Security;Development;Utility;
StartupWMClass=pantheon-app
StartupNotify=true
Keywords=cyber;security;osint;forensics;steganography;
EOF
chmod 644 "$DESKTOP_FILE"

if command -v update-desktop-database >/dev/null 2>&1; then
  update-desktop-database "$APP_DIR" 2>/dev/null || true
fi
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
  gtk-update-icon-cache -f -t "$ICON_BASE" 2>/dev/null || true
fi

echo ""
echo "Installation terminee — cherche 'Pantheon' dans le menu Activites."
echo "Ou lance : ${DEST_APPIMAGE}"
