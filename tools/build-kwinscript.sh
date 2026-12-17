#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Build dist/kde-screen-corners-<version>.kwinscript, the archive that
# System Settings > KWin Scripts > "Install from File..." and the KDE Store use.
# Also recompiles the translations if msgfmt is available.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VERSION="$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['KPlugin']['Version'])" "$ROOT/package/metadata.json")"

if command -v msgfmt >/dev/null; then
  for po in "$ROOT"/po/*.po; do
    lang="$(basename "$po" .po)"
    mkdir -p "$ROOT/package/contents/locale/$lang/LC_MESSAGES"
    msgfmt -o "$ROOT/package/contents/locale/$lang/LC_MESSAGES/kdescreencorners.mo" "$po"
  done
fi

mkdir -p "$ROOT/dist"
OUT="$ROOT/dist/kde-screen-corners-$VERSION.kwinscript"
rm -f "$OUT"
(cd "$ROOT/package" && zip -qr "$OUT" metadata.json contents)
echo "$OUT"
