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
AUTOSTART_DIR="$CONFIG_DIR/autostart"

if [[ "${1:-}" == "uninstall" ]]; then
  pkill -f "$BIN_DIR/$APP" 2>/dev/null || true
  rm -f "$BIN_DIR/$APP" "$AUTOSTART_DIR/$APP.desktop"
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
  Arch / CachyOS / Manjaro : sudo pacman -S python-gobject python-cairo gtk3 gtk-layer-shell
  Fedora                   : sudo dnf install python3-gobject python3-cairo gtk3 gtk-layer-shell
  Debian / Ubuntu / Neon   : sudo apt install python3-gi python3-gi-cairo gir1.2-gtk-3.0 gir1.2-gtklayershell-0.1
  openSUSE                 : sudo zypper in python3-gobject python3-gobject-cairo typelib-1_0-GtkLayerShell-0_1
EOF
  exit 1
fi

install -Dm755 "$SRC_DIR/$APP.py" "$BIN_DIR/$APP"
mkdir -p "$AUTOSTART_DIR"
sed "s|^Exec=.*|Exec=$BIN_DIR/$APP|" "$SRC_DIR/$APP.desktop" > "$AUTOSTART_DIR/$APP.desktop"
if [[ ! -f "$CONFIG_DIR/$APP.conf" ]]; then
  install -Dm644 "$SRC_DIR/$APP.conf.example" "$CONFIG_DIR/$APP.conf"
fi

pkill -f "$BIN_DIR/$APP" 2>/dev/null || true
nohup "$BIN_DIR/$APP" >/dev/null 2>&1 &
echo "Installed and started. It will start automatically at each login."
echo "Settings: $CONFIG_DIR/$APP.conf"
