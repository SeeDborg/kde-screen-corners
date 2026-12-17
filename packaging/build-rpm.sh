#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Build a noarch .rpm package (Fedora, openSUSE...). Needs rpmbuild.
#   packaging/build-rpm.sh [version]   -> dist/kde-screen-corners-<version>-1.noarch.rpm
set -euo pipefail

APP=kde-screen-corners
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VERSION="${1:-$(sed -n 's/^VERSION = "\(.*\)"/\1/p' "$ROOT/$APP.py")}"
VERSION="${VERSION#v}"
OUT="$ROOT/dist"
TOP="$(mktemp -d)"
trap 'rm -rf "$TOP"' EXIT

mkdir -p "$TOP"/{SOURCES,SPECS,BUILD,RPMS,SRPMS} "$TOP/src/$APP-$VERSION"
cp "$ROOT"/{"$APP.py","$APP-settings.py","$APP-settings.desktop","$APP.desktop","$APP.conf.example",LICENSE,README.md,README.fr.md} \
   "$TOP/src/$APP-$VERSION/"
tar -C "$TOP/src" -czf "$TOP/SOURCES/$APP-$VERSION.tar.gz" "$APP-$VERSION"

rpmbuild -bb \
  --define "_topdir $TOP" \
  --define "pkg_version $VERSION" \
  --define "dist %{nil}" \
  "$ROOT/packaging/$APP.spec"

mkdir -p "$OUT"
cp "$TOP"/RPMS/noarch/*.rpm "$OUT/"
ls "$OUT"/*.rpm
