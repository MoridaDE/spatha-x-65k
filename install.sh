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
install -m 0644 "$ROOT/src/browser.py" "$SHARE/browser.py"
install -m 0644 "$ROOT/src/i18n.py" "$SHARE/i18n.py"
install -m 0644 "$ROOT/src/paths.py" "$SHARE/paths.py"
rm -rf "$SHARE/web"
mkdir -p "$SHARE/web"
cp -a "$ROOT/web/." "$SHARE/web/"
install -m 0644 "$ROOT/src/osd.qml" "$OSD_SHARE/osd.qml"
install -m 0644 "$ROOT/web/icon.png" "$ICON_DIR/spatha-app.png"

install -m 0755 "$ROOT/src/spatha-ctl" "$BIN/spatha-ctl"
install -m 0755 "$ROOT/src/spatha-hotkeys" "$BIN/spatha-hotkeys"
install -m 0755 "$ROOT/src/spatha-dpi-osd" "$BIN/spatha-dpi-osd"
install -m 0755 "$ROOT/src/spatha-open" "$BIN/spatha-open"

cat > "$BIN/spatha-app" <<EOF
#!/bin/sh
exec /usr/bin/python3 "$SHARE/server.py" "\$@"
EOF
cat > "$BIN/spatha-battery-tray" <<EOF
#!/bin/sh
exec /usr/bin/python3 "$SHARE/tray.py" "\$@"
EOF
chmod 0755 "$BIN/spatha-app" "$BIN/spatha-battery-tray"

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
echo "The first launch asks which browser to use. Change it later with: spatha-open --choose-browser"
echo "Install the udev rule from packaging/72-spatha-x-65k.rules if the mouse is not readable."
