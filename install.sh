#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Install kde-screen-corners (a KWin desktop effect) for the current user.
#   ./install.sh            install (or update) and enable it
#   ./install.sh remove     disable and uninstall it
set -euo pipefail

ID=kdescreencorners
PKG="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/package"

effects() {  # effects <method>: call KWin's effect manager
  dbus-send --session --type=method_call --dest=org.kde.KWin /Effects \
    "org.kde.kwin.Effects.$1" "string:$ID" >/dev/null 2>&1 || true
}

remove_old_script() {
  # 2.0.0 was a KWin *script* with the same id: remove it and its settings
  if [[ -d "$HOME/.local/share/kwin/scripts/$ID" ]]; then
    kwriteconfig6 --file kwinrc --group Plugins --key "${ID}Enabled" --delete
    for k in Radius Color Monitors; do
      kwriteconfig6 --file kwinrc --group "Script-$ID" --key "$k" --delete
    done
    kpackagetool6 --type KWin/Script --remove "$ID" >/dev/null 2>&1 || true
    dbus-send --session --type=method_call --dest=org.kde.KWin /KWin org.kde.KWin.reconfigure || true
  fi
}

case "${1:-install}" in
  install)
    remove_old_script
    effects unloadEffect
    kpackagetool6 --type KWin/Effect --install "$PKG" 2>/dev/null \
      || kpackagetool6 --type KWin/Effect --upgrade "$PKG"
    kwriteconfig6 --file kwinrc --group Plugins --key "${ID}Enabled" true
    effects loadEffect
    echo "Installed and enabled."
    echo "Settings: System Settings > Window Management > Desktop Effects > Rounded screen corners."
    ;;
  remove|uninstall)
    kwriteconfig6 --file kwinrc --group Plugins --key "${ID}Enabled" false
    effects unloadEffect
    kpackagetool6 --type KWin/Effect --remove "$ID"
    echo "Removed."
    ;;
  *)
    echo "usage: $0 [install|remove]" >&2
    exit 1
    ;;
esac
