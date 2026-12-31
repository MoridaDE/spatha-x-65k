#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
SHARE="${XDG_DATA_HOME:-$HOME/.local/share}/spatha-app"
OSD_SHARE="${XDG_DATA_HOME:-$HOME/.local/share}/spatha-dpi-osd"
BIN="${XDG_BIN_HOME:-$HOME/.local/bin}"
UNIT_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"
APP_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
ICON_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/icons/hicolor/512x512/apps"

mkdir -p "$SHARE/web" "$OSD_SHARE" "$BIN" "$UNIT_DIR" "$APP_DIR" "$ICON_DIR" \
  "$HOME/.config/spatha-app" "$HOME/.cache"

install -m 0755 "$ROOT/src/backend.py" "$SHARE/backend.py"
install -m 0755 "$ROOT/src/server.py" "$SHARE/server.py"
install -m 0755 "$ROOT/src/tray.py" "$SHARE/tray.py"
rm -rf "$SHARE/web"
mkdir -p "$SHARE/web"
cp -a "$ROOT/web/." "$SHARE/web/"
install -m 0644 "$ROOT/src/osd.qml" "$OSD_SHARE/osd.qml"
install -m 0644 "$ROOT/web/icon.png" "$ICON_DIR/spatha-app.png"

install -m 0755 "$ROOT/src/spatha-ctl" "$BIN/spatha-ctl"
install -m 0755 "$ROOT/src/spatha-hotkeys" "$BIN/spatha-hotkeys"
install -m 0755 "$ROOT/src/spatha-dpi-osd" "$BIN/spatha-dpi-osd"

cat > "$BIN/spatha-app" <<EOF
#!/bin/sh
exec /usr/bin/python3 "$SHARE/server.py" "\$@"
EOF
cat > "$BIN/spatha-battery-tray" <<EOF
#!/bin/sh
exec /usr/bin/python3 "$SHARE/tray.py" "\$@"
EOF
cat > "$BIN/spatha-open" <<'EOF'
#!/bin/sh
systemctl --user start spatha-app.service >/dev/null 2>&1 || true
i=0
while [ "$i" -lt 20 ]; do
  if curl -sf "http://127.0.0.1:8765/api/status?light=1" >/dev/null; then
    break
  fi
  i=$((i + 1))
  sleep 0.1
done
PWA_ID=""
if [ -f "$HOME/.config/spatha-app/pwa-id" ]; then
  PWA_ID=$(cat "$HOME/.config/spatha-app/pwa-id")
fi
if [ -n "$PWA_ID" ] && command -v firefoxpwa >/dev/null 2>&1; then
  exec firefoxpwa site launch "$PWA_ID"
fi
if command -v firefox >/dev/null 2>&1; then
  exec firefox --new-window "http://127.0.0.1:8765/"
fi
exec xdg-open "http://127.0.0.1:8765/"
EOF
chmod 0755 "$BIN/spatha-app" "$BIN/spatha-battery-tray" "$BIN/spatha-open"

install -m 0644 "$ROOT/packaging/spatha-app.service" "$UNIT_DIR/spatha-app.service"
install -m 0644 "$ROOT/packaging/spatha-battery-tray.service" "$UNIT_DIR/spatha-battery-tray.service"
install -m 0644 "$ROOT/packaging/spatha-hotkeys.service" "$UNIT_DIR/spatha-hotkeys.service"
install -m 0644 "$ROOT/packaging/spatha-dpi-osd.service" "$UNIT_DIR/spatha-dpi-osd.service"
install -m 0644 "$ROOT/packaging/spatha-app.desktop" "$APP_DIR/spatha-app.desktop"
install -m 0644 "$ROOT/packaging/spatha-battery-tray.desktop" "$APP_DIR/spatha-battery-tray.desktop"

systemctl --user daemon-reload
systemctl --user enable --now spatha-app.service spatha-battery-tray.service \
  spatha-hotkeys.service spatha-dpi-osd.service

echo "Installed. Open the settings with: spatha-open"
echo "Install the udev rule from packaging/72-spatha-x-65k.rules if the mouse is not readable."
