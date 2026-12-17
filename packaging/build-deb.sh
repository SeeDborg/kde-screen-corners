#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Build a .deb package (Debian, Ubuntu, KDE neon, Kubuntu, PikaOS...).
#   packaging/build-deb.sh [version]   -> dist/kde-screen-corners_<version>_all.deb
set -euo pipefail

APP=kde-screen-corners
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VERSION="${1:-$(sed -n 's/^VERSION = "\(.*\)"/\1/p' "$ROOT/$APP.py")}"
VERSION="${VERSION#v}"
OUT="$ROOT/dist"
PKG="$(mktemp -d)"
chmod 755 "$PKG"
trap 'rm -rf "$PKG"' EXIT

install -Dm755 "$ROOT/$APP.py"           "$PKG/usr/bin/$APP"
# distributions want the system interpreter, not /usr/bin/env
sed -i '1s|^#!.*|#!/usr/bin/python3|' "$PKG/usr/bin/$APP"
install -Dm755 "$ROOT/$APP-settings.py"  "$PKG/usr/bin/$APP-settings"
sed -i '1s|^#!.*|#!/usr/bin/python3|' "$PKG/usr/bin/$APP-settings"
install -Dm644 "$ROOT/$APP.desktop"      "$PKG/etc/xdg/autostart/$APP.desktop"
install -Dm644 "$ROOT/$APP-settings.desktop" "$PKG/usr/share/applications/$APP-settings.desktop"
install -Dm644 "$ROOT/$APP.conf.example" "$PKG/usr/share/doc/$APP/$APP.conf.example"
install -Dm644 "$ROOT/README.md"         "$PKG/usr/share/doc/$APP/README.md"
install -Dm644 "$ROOT/README.fr.md"      "$PKG/usr/share/doc/$APP/README.fr.md"

cat > "$PKG/usr/share/doc/$APP/copyright" <<EOF
Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/
Upstream-Name: $APP
Source: https://github.com/SeeDborg/$APP

Files: *
Copyright: 2026 SeeDborg
License: GPL-3.0-or-later
 On Debian systems, the full text of the GNU General Public License
 version 3 can be found in /usr/share/common-licenses/GPL-3.
EOF

mkdir -p "$PKG/DEBIAN"
cat > "$PKG/DEBIAN/control" <<EOF
Package: $APP
Version: $VERSION
Architecture: all
Maintainer: SeeDborg <SeeDborg@users.noreply.github.com>
Homepage: https://github.com/SeeDborg/$APP
Section: x11
Priority: optional
Depends: python3 (>= 3.8), python3-gi, python3-gi-cairo, python3-cairo, gir1.2-gtk-3.0, gir1.2-gtklayershell-0.1, python3-pyqt6
Installed-Size: $(du -sk --exclude=DEBIAN "$PKG" | cut -f1)
Description: Rounded screen corners for KDE Plasma on Wayland
 Draws a small quarter-circle mask in each corner of each screen, on the
 overlay layer of wlr-layer-shell, so the display looks like it has rounded
 edges. Masks are click-through, follow monitor hotplug, and can be limited
 to some screens. Starts automatically with the Plasma session.
 Includes a settings window (kde-screen-corners-settings) with live preview.
EOF
echo "/etc/xdg/autostart/$APP.desktop" > "$PKG/DEBIAN/conffiles"

mkdir -p "$OUT"
dpkg-deb --root-owner-group --build "$PKG" "$OUT/${APP}_${VERSION}_all.deb"
