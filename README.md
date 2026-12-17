# kde-screen-corners

**Rounded screen corners for KDE Plasma.**

[Français](README.fr.md)

![Before / after](screenshots/before-after.png)

GNOME has had the *Rounded Corners* extension for years. KDE Plasma had no maintained equivalent: `kde-screen-corners` fills that gap. It draws a small black quarter-circle mask in each corner of each screen, so your display looks like it has rounded edges, like a phone or a recent laptop.

It is a **KWin script**: it runs inside Plasma's window manager and is managed from System Settings, like any other KWin script.

## Features

- Rounds the 4 corners of **every screen**, or only the ones you choose
- Follows screens being **plugged in or unplugged**
- **Click-through**: corners never get in the way of the mouse
- Drawn **above everything**, fullscreen videos and games included
- Adjustable **radius** and **color**, applied as soon as you click OK
- Enabled or disabled **per user**
- **Nothing to install besides the script**: no Python, no extra libraries, nothing to compile, so Plasma updates don't break it
- Settings dialog in English and French

## Requirements

KDE Plasma 6.

## Installation

### From System Settings

1. Download `kde-screen-corners-<version>.kwinscript` from the [latest release](https://github.com/SeeDborg/kde-screen-corners/releases/latest).
2. Open *System Settings > Window Management > KWin Scripts*, click **Install from File…** and pick the file.
3. Tick **Rounded screen corners** and click **Apply**.

### From the command line

```bash
git clone https://github.com/SeeDborg/kde-screen-corners
cd kde-screen-corners
./install.sh            # install and enable
./install.sh remove     # disable and uninstall
```

### NixOS (flake)

```nix
# flake.nix
inputs.kde-screen-corners.url = "github:SeeDborg/kde-screen-corners";

# in your NixOS modules
imports = [ inputs.kde-screen-corners.nixosModules.default ];

programs.kde-screen-corners = {
  enable = true;
  radius = 10;                 # pixels
  # color = "black";
  # monitors = [ "DP-1" ];     # empty = all screens
  # enabledByDefault = true;   # turned on for every user
};
```

The options are **defaults for every user** (written to `/etc/xdg/kwinrc`): each user can still change them, or turn the script off, in System Settings.

### NixOS (without flakes)

```nix
let
  kde-screen-corners = builtins.fetchTarball {
    url = "https://github.com/SeeDborg/kde-screen-corners/archive/refs/tags/v2.0.0.tar.gz";
    sha256 = "…";  # nix-prefetch-url --unpack <url>
  };
in
{
  imports = [ "${kde-screen-corners}/nix/module.nix" ];
  programs.kde-screen-corners.enable = true;
}
```

### Arch Linux, CachyOS, Manjaro (AUR)

```bash
yay -S kde-screen-corners   # or paru
```

Then tick it in *System Settings > Window Management > KWin Scripts*.

## Settings

*System Settings > Window Management > KWin Scripts*, then the settings button next to **Rounded screen corners**:

- **Radius**, in pixels (1 to 60, default 10)
- **Color**: any color name or code (`black`, `#202020`…)
- **Screens**: comma-separated list of connector names (`DP-1`, `HDMI-A-1`…), manufacturers or models. Empty means all screens.

Changes are applied as soon as you click **OK** or **Apply**.

## How it works

For each screen, the script creates four tiny transparent windows, one per corner, and draws *a square minus a quarter disc* in each. KWin places windows created by scripts on its topmost layer and, because they are marked as transparent for input, clicks go through them.

KWin does not tell scripts when their settings change. So, only while System Settings is open, the script asks KWin to re-read its configuration every two seconds (and once more when System Settings closes). The rest of the time it does nothing.

## Upgrading from 1.x

Version 1.x was a separate Python program. Remove it before installing 2.0:

- `.deb` / `.rpm`: `sudo apt remove kde-screen-corners` or `sudo dnf remove kde-screen-corners`
- `install.sh` from 1.x: delete `~/.local/bin/kde-screen-corners*`, `~/.config/autostart/kde-screen-corners.desktop` and `~/.local/share/applications/kde-screen-corners-settings.desktop`
- NixOS: the module keeps its name, but the `users` and `autoExclude` options are gone

The Python version is kept on the [`python` branch](https://github.com/SeeDborg/kde-screen-corners/tree/python). It uses the wlr-layer-shell protocol, so it may also work on other Wayland desktops; it is no longer maintained.

## Building the .kwinscript

```bash
tools/build-kwinscript.sh   # -> dist/kde-screen-corners-<version>.kwinscript
```

A GitHub Action builds it and attaches it to every published release.

## License

[GPL-3.0-or-later](LICENSE) © SeeDborg
