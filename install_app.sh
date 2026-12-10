#!/usr/bin/env bash
# Installs "LRCVID Studio" as a normal desktop app (app menu + icon, no terminal).
# Run once from the lrcvid folder:   ./install_app.sh
# Remove it again with:              ./install_app.sh --uninstall
set -e

BIN="$HOME/.local/bin"
APPS="$HOME/.local/share/applications"
ICONS="$HOME/.local/share/icons/hicolor/scalable/apps"

refresh() {
  update-desktop-database "$APPS" 2>/dev/null || true
  gtk-update-icon-cache -f -t "$HOME/.local/share/icons/hicolor" 2>/dev/null || true
  (command -v kbuildsycoca6 >/dev/null && kbuildsycoca6 >/dev/null 2>&1) || true
}

if [ "$1" = "--uninstall" ]; then
  rm -f "$BIN/lrcvid-studio" "$APPS/lrcvid-studio.desktop" "$ICONS/lrcvid-studio.svg"
  refresh
  echo "LRCVID Studio removed from your app menu."
  exit 0
fi

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="$APP_DIR/.venv/bin/python"
[ -x "$PY" ] || PY="$APP_DIR/venv/bin/python"
[ -x "$PY" ] || { echo "No virtualenv (.venv or venv) found in $APP_DIR"; exit 1; }
[ -f "$APP_DIR/gui.py" ] || { echo "gui.py not found in $APP_DIR"; exit 1; }
[ -f "$APP_DIR/requirements-gui.txt" ] || { echo "requirements-gui.txt not found in $APP_DIR"; exit 1; }

echo "Installing/updating GUI dependencies in $PY..."
"$PY" -m pip install -r "$APP_DIR/requirements-gui.txt"

mkdir -p "$BIN" "$APPS" "$ICONS" "$HOME/.cache/lrcvid"

# ---- icon ----
cat > "$ICONS/lrcvid-studio.svg" <<'SVG'
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#0b1026"/><stop offset="1" stop-color="#2a1250"/>
    </linearGradient>
    <linearGradient id="ring" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#00e5ff"/><stop offset="1" stop-color="#ff2fa8"/>
    </linearGradient>
  </defs>
  <rect width="256" height="256" rx="56" fill="url(#bg)"/>
  <circle cx="128" cy="128" r="66" fill="none" stroke="url(#ring)" stroke-width="18"/>
  <path d="M112 100 L112 156 L160 128 Z" fill="#ffd166"/>
</svg>
SVG

# ---- launcher (logs go to ~/.cache/lrcvid/gui.log so errors aren't lost) ----
cat > "$BIN/lrcvid-studio" <<EOF
#!/usr/bin/env bash
cd "$APP_DIR"
export PATH="$APP_DIR/.venv/bin:$APP_DIR/venv/bin:\$PATH"
exec "$PY" gui.py "\$@" >> "\$HOME/.cache/lrcvid/gui.log" 2>&1
EOF
chmod +x "$BIN/lrcvid-studio"

# ---- app-menu entry ----
cat > "$APPS/lrcvid-studio.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=LRCVID Studio
Comment=Lyric motion-graphics video maker
Exec=$BIN/lrcvid-studio
Icon=lrcvid-studio
Terminal=false
Categories=AudioVideo;Video;
StartupNotify=true
EOF
chmod +x "$APPS/lrcvid-studio.desktop"

refresh
echo "Installed. Search for 'LRCVID Studio' in your app menu."
echo "If it ever fails to open, look at: $HOME/.cache/lrcvid/gui.log"
