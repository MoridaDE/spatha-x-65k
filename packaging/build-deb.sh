#!/usr/bin/env bash
# Build a Debian package without requiring a full Debian packaging chroot.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VERSION="${VERSION:-1.3.0}"
OUT="${OUT:-$ROOT/dist}"
STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT

mkdir -p "$OUT" "$STAGE/pkg/DEBIAN"
DESTDIR="$STAGE/pkg" PREFIX=/usr "$ROOT/packaging/install-prefix.sh"
# Debian packages keep the license under doc, not the Arch licenses directory.
rm -rf "$STAGE/pkg/usr/share/licenses"
install -m 0644 "$ROOT/packaging/debian/control" "$STAGE/pkg/DEBIAN/control"
install -m 0755 "$ROOT/packaging/debian/postinst" "$STAGE/pkg/DEBIAN/postinst"
install -m 0755 "$ROOT/packaging/debian/prerm" "$STAGE/pkg/DEBIAN/prerm"
# Installed-Size is in KiB.
SIZE="$(du -sk "$STAGE/pkg" | awk '{print $1}')"
if ! grep -q '^Installed-Size:' "$STAGE/pkg/DEBIAN/control"; then
  printf 'Installed-Size: %s\n' "$SIZE" >> "$STAGE/pkg/DEBIAN/control"
fi

DEB="$OUT/spatha-x-65k_${VERSION}_all.deb"
if command -v dpkg-deb >/dev/null 2>&1; then
  dpkg-deb --root-owner-group --build "$STAGE/pkg" "$DEB"
else
  BUILD="$STAGE/deb"
  mkdir -p "$BUILD"
  printf '2.0\n' > "$BUILD/debian-binary"
  tar -C "$STAGE/pkg/DEBIAN" --owner=0 --group=0 -czf "$BUILD/control.tar.gz" .
  tar -C "$STAGE/pkg" --owner=0 --group=0 --exclude=./DEBIAN -czf "$BUILD/data.tar.gz" .
  (
    cd "$BUILD"
    ar -cr "$DEB" debian-binary control.tar.gz data.tar.gz
  )
fi
echo "$DEB"
