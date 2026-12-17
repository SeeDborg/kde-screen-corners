#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Build dist/kde-screen-corners-<version>.tar.gz: the effect package, as
# accepted by `kpackagetool6 --type KWin/Effect --install` and by the KDE Store
# ("KWin Effects" category). Also recompiles the translations if msgfmt exists.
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
OUT="$ROOT/dist/kde-screen-corners-$VERSION.tar.gz"
tar -C "$ROOT/package" -czf "$OUT" metadata.json contents
echo "$OUT"
