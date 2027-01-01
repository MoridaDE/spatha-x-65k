#!/usr/bin/env bash
# Install into DESTDIR+PREFIX for Arch, Debian, and RPM packages.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DESTDIR="${DESTDIR:-}"
PREFIX="${PREFIX:-/usr}"
SHARE="$DESTDIR$PREFIX/share/spatha-app"
BIN="$DESTDIR$PREFIX/bin"
UNIT="$DESTDIR$PREFIX/lib/systemd/user"
APP="$DESTDIR$PREFIX/share/applications"
ICON="$DESTDIR$PREFIX/share/icons/hicolor/512x512/apps"
UDEV="$DESTDIR$PREFIX/lib/udev/rules.d"
DOC="$DESTDIR$PREFIX/share/doc/spatha-x-65k"
LIC_ARCH="$DESTDIR$PREFIX/share/licenses/spatha-x-65k"

mkdir -p "$SHARE/web" "$BIN" "$UNIT" "$APP" "$ICON" "$UDEV" "$DOC" "$LIC_ARCH"

install -m 0755 "$ROOT/src/backend.py" "$SHARE/backend.py"
install -m 0755 "$ROOT/src/server.py" "$SHARE/server.py"
install -m 0755 "$ROOT/src/tray.py" "$SHARE/tray.py"
install -m 0644 "$ROOT/src/browser.py" "$SHARE/browser.py"
install -m 0644 "$ROOT/src/i18n.py" "$SHARE/i18n.py"
install -m 0644 "$ROOT/src/paths.py" "$SHARE/paths.py"
install -m 0644 "$ROOT/src/osd.qml" "$SHARE/osd.qml"
install -m 0755 "$ROOT/src/spatha-ctl" "$SHARE/spatha-ctl"
rm -rf "$SHARE/web"
mkdir -p "$SHARE/web"
cp -a "$ROOT/web/." "$SHARE/web/"
install -m 0644 "$ROOT/web/icon.png" "$ICON/spatha-app.png"

install -m 0755 "$ROOT/src/spatha-ctl" "$BIN/spatha-ctl"
install -m 0755 "$ROOT/src/spatha-hotkeys" "$BIN/spatha-hotkeys"
install -m 0755 "$ROOT/src/spatha-dpi-osd" "$BIN/spatha-dpi-osd"
install -m 0755 "$ROOT/src/spatha-open" "$BIN/spatha-open"

cat > "$BIN/spatha-app" <<EOF
#!/bin/sh
exec /usr/bin/python3 "$PREFIX/share/spatha-app/server.py" "\$@"
EOF
cat > "$BIN/spatha-battery-tray" <<EOF
#!/bin/sh
exec /usr/bin/python3 "$PREFIX/share/spatha-app/tray.py" "\$@"
EOF
chmod 0755 "$BIN/spatha-app" "$BIN/spatha-battery-tray"

install -m 0644 "$ROOT/packaging/system/spatha-app.service" "$UNIT/spatha-app.service"
install -m 0644 "$ROOT/packaging/system/spatha-battery-tray.service" "$UNIT/spatha-battery-tray.service"
install -m 0644 "$ROOT/packaging/system/spatha-hotkeys.service" "$UNIT/spatha-hotkeys.service"
install -m 0644 "$ROOT/packaging/system/spatha-dpi-osd.service" "$UNIT/spatha-dpi-osd.service"
install -m 0644 "$ROOT/packaging/spatha-app.desktop" "$APP/spatha-app.desktop"
install -m 0644 "$ROOT/packaging/spatha-battery-tray.desktop" "$APP/spatha-battery-tray.desktop"
install -m 0644 "$ROOT/packaging/72-spatha-x-65k.rules" "$UDEV/72-spatha-x-65k.rules"
install -m 0644 "$ROOT/LICENSE" "$DOC/LICENSE"
install -m 0644 "$ROOT/LICENSE" "$DOC/copyright"
install -m 0644 "$ROOT/README.md" "$DOC/README.md"
install -m 0644 "$ROOT/LICENSE" "$LIC_ARCH/LICENSE"
