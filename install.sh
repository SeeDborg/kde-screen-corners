#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Install kde-screen-corners (a KWin script) for the current user.
#   ./install.sh            install (or update) and enable it
#   ./install.sh remove     disable and uninstall it
set -euo pipefail

ID=kdescreencorners
PKG="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/package"

reconfigure() {
  dbus-send --session --type=method_call --dest=org.kde.KWin /KWin org.kde.KWin.reconfigure || true
}

case "${1:-install}" in
  install)
    kpackagetool6 --type KWin/Script --install "$PKG" 2>/dev/null \
      || kpackagetool6 --type KWin/Script --upgrade "$PKG"
    kwriteconfig6 --file kwinrc --group Plugins --key "${ID}Enabled" true
    reconfigure
    echo "Installed and enabled."
    echo "Settings: System Settings > Window Management > KWin Scripts > Rounded screen corners."
    ;;
  remove|uninstall)
    kwriteconfig6 --file kwinrc --group Plugins --key "${ID}Enabled" false
    reconfigure
    kpackagetool6 --type KWin/Script --remove "$ID"
    echo "Removed."
    ;;
  *)
    echo "usage: $0 [install|remove]" >&2
    exit 1
    ;;
esac
