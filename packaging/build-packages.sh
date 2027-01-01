#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${OUT:-$ROOT/dist}"
mkdir -p "$OUT"

chmod 0755 "$ROOT/packaging/install-prefix.sh" "$ROOT/packaging/build-deb.sh" \
  "$ROOT/packaging/build-rpm.sh" "$ROOT/packaging/build-packages.sh"

echo "Building Arch / CachyOS package"
(
  cd "$ROOT/packaging/arch"
  makepkg -f --noconfirm
  cp -a ./*.pkg.tar.zst "$OUT/"
  rm -rf pkg src ./*.pkg.tar.zst
)

echo "Building Debian package"
"$ROOT/packaging/build-deb.sh"

if command -v rpmbuild >/dev/null 2>&1; then
  echo "Building RPM package"
  "$ROOT/packaging/build-rpm.sh"
else
  echo "Skipping RPM: rpmbuild is not installed"
fi

cp -a "$ROOT/packaging/aur/PKGBUILD" "$OUT/PKGBUILD"
cp -a "$ROOT/packaging/aur/spatha-x-65k.install" "$OUT/spatha-x-65k.install"
ls -l "$OUT"
