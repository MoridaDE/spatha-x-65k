#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VERSION="${VERSION:-1.3.0}"
OUT="${OUT:-$ROOT/dist}"
TOP="$ROOT/packaging/rpm/rpmbuild"

if ! command -v rpmbuild >/dev/null 2>&1; then
  echo "rpmbuild is missing. Install rpm-tools, then run this script again." >&2
  exit 1
fi

rm -rf "$TOP"
mkdir -p "$OUT" "$TOP"/{BUILD,RPMS,SOURCES,SPECS,SRPMS}
mkdir -p "$TOP/SOURCES/spatha-x-65k-$VERSION"
tar -C "$ROOT" --exclude='./dist' --exclude='./.git' \
  --exclude='./packaging/rpm/rpmbuild' \
  -cf - . | tar -C "$TOP/SOURCES/spatha-x-65k-$VERSION" -xf -
cp "$ROOT/packaging/rpm/spatha-x-65k.spec" "$TOP/SPECS/"
rpmbuild --define "_topdir $TOP" -bb "$TOP/SPECS/spatha-x-65k.spec"
find "$TOP/RPMS" -name '*.rpm' -exec cp -a {} "$OUT/" \;
ls -1 "$OUT"/*.rpm
