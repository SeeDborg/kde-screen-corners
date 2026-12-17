#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Per-user install of kde-screen-corners (no root needed).
#   ./install.sh            install and start
#   ./install.sh uninstall  stop and remove
set -euo pipefail

APP=kde-screen-corners
SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN_DIR="${XDG_BIN_HOME:-$HOME/.local/bin}"
CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}"
DATA_DIR="${XDG_DATA_HOME:-$HOME/.local/share}"
AUTOSTART_DIR="$CONFIG_DIR/autostart"

if [[ "${1:-}" == "uninstall" ]]; then
  [[ -x "$BIN_DIR/$APP" ]] && "$BIN_DIR/$APP" --quit 2>/dev/null || true
  rm -f "$BIN_DIR/$APP" "$BIN_DIR/$APP-settings" \
        "$AUTOSTART_DIR/$APP.desktop" "$DATA_DIR/applications/$APP-settings.desktop"
  echo "Removed. Your settings in $CONFIG_DIR/$APP.conf were kept."
  exit 0
fi

# Check runtime dependencies
if ! python3 - <<'EOF' 2>/dev/null
import cairo, gi
gi.require_version("Gtk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gtk, GtkLayerShell
EOF
then
  cat >&2 <<'EOF'
Missing dependencies. Install them first:
  Arch / CachyOS / Manjaro : sudo pacman -S python-gobject python-cairo gtk3 gtk-layer-shell python-pyqt6
  Fedora                   : sudo dnf install python3-gobject python3-cairo gtk3 gtk-layer-shell python3-pyqt6
  Debian / Ubuntu / Neon   : sudo apt install python3-gi python3-gi-cairo gir1.2-gtk-3.0 gir1.2-gtklayershell-0.1 python3-pyqt6
  openSUSE                 : sudo zypper in python3-gobject python3-gobject-cairo typelib-1_0-GtkLayerShell-0_1 python3-PyQt6
EOF
  exit 1
fi
if ! python3 -c "import PyQt6.QtWidgets" 2>/dev/null; then
  echo "Note: PyQt6 is not installed, so the settings window will not open" >&2
  echo "      (the corners work without it; see the list of packages above)." >&2
fi

install -Dm755 "$SRC_DIR/$APP.py" "$BIN_DIR/$APP"
install -Dm755 "$SRC_DIR/$APP-settings.py" "$BIN_DIR/$APP-settings"
mkdir -p "$AUTOSTART_DIR" "$DATA_DIR/applications"
sed "s|^Exec=.*|Exec=$BIN_DIR/$APP|" "$SRC_DIR/$APP.desktop" > "$AUTOSTART_DIR/$APP.desktop"
sed "s|^Exec=.*|Exec=$BIN_DIR/$APP-settings|" "$SRC_DIR/$APP-settings.desktop" \
  > "$DATA_DIR/applications/$APP-settings.desktop"

"$BIN_DIR/$APP" --quit 2>/dev/null || true
sleep 0.5
nohup "$BIN_DIR/$APP" >/dev/null 2>&1 &
echo "Installed and started. It will start automatically at each login."
echo "Settings: open \"KDE Screen Corners\" from the application menu, or run $APP-settings."
