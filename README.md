# kde-screen-corners

**Rounded screen corners for KDE Plasma.**

[Français](README.fr.md)

![Before / after](screenshots/before-after.png)

GNOME has had the *Rounded Corners* extension for years. KDE Plasma had no maintained equivalent: `kde-screen-corners` fills that gap. It draws a small black quarter-circle mask in each corner of each screen, so your display looks like it has rounded edges, like a phone or a recent laptop.

It is a **KWin desktop effect**: it runs inside Plasma's window manager and is turned on, off and configured in *System Settings > Window Management > Desktop Effects*, like any other effect.

## Features

- Rounds the 4 corners of **every screen**, or only the ones you choose
- Follows screens being **plugged in or unplugged**
- **Click-through**: corners never get in the way of the mouse
- Drawn **above everything**, fullscreen videos and games included
- Adjustable **radius** and **color**, applied as soon as you click OK, nothing to type
- Enabled or disabled **per user**
- **Nothing to install besides the effect**: no Python, no extra libraries, nothing to compile, so Plasma updates don't break it
- Settings dialog in English and French

## Requirements

KDE Plasma 6.

## Installation

### From a release

1. Download `kde-screen-corners-<version>.tar.gz` from the [latest release](https://github.com/SeeDborg/kde-screen-corners/releases/latest).
2. Install it:

   ```bash
   kpackagetool6 --type KWin/Effect --install kde-screen-corners-*.tar.gz
   ```

3. Open *System Settings > Window Management > Desktop Effects*, tick **Rounded screen corners** (in the *Appearance* section) and click **Apply**.

### From the source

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
  # color = "black";          # "very-dark-gray", "dark-gray", "white"
  # screens = [ 1 ];           # 1 = primary screen; empty = all screens
  # enabledByDefault = true;   # turned on for every user
};
```

The options are **defaults for every user** (written to `/etc/xdg/kwinrc`): each user can still change them, or turn the effect off, in System Settings.

### NixOS (without flakes)

```nix
let
  kde-screen-corners = builtins.fetchTarball {
    url = "https://github.com/SeeDborg/kde-screen-corners/archive/refs/tags/v2.0.1.tar.gz";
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

Then tick it in *System Settings > Window Management > Desktop Effects*.

## Settings

*System Settings > Window Management > Desktop Effects*, then the settings button next to **Rounded screen corners**:

- **Radius**, in pixels (1 to 60, default 10), with a slider
- **Color**: black, very dark gray, dark gray or white
- **Screens**: one checkbox per screen. Screen 1 is your primary screen, the others follow the order set in *Display Configuration* (screens beyond the fourth are always rounded).

Changes are applied as soon as you click **OK** or **Apply**.

## How it works

The effect never takes over the screen like the Overview or the Cube do: for each screen, it creates four tiny transparent windows, one per corner, and draws *a square minus a quarter disc* in each. KWin places these windows on its topmost layer and, because they are marked as transparent for input, clicks go through them. Turning the effect off removes them.

## Upgrading

From **2.0.0**, which was a KWin *script*: `./install.sh` removes it automatically. Otherwise untick it in *KWin Scripts*, remove it there, then install 2.0.1.

From **1.x**

(a separate Python program), remove it first:

- `.deb` / `.rpm`: `sudo apt remove kde-screen-corners` or `sudo dnf remove kde-screen-corners`
- `install.sh` from 1.x: delete `~/.local/bin/kde-screen-corners*`, `~/.config/autostart/kde-screen-corners.desktop` and `~/.local/share/applications/kde-screen-corners-settings.desktop`
- NixOS: the module keeps its name, but the `users` and `autoExclude` options are gone

The Python version is kept on the [`python` branch](https://github.com/SeeDborg/kde-screen-corners/tree/python). It uses the wlr-layer-shell protocol, so it may also work on other Wayland desktops; it is no longer maintained.

## Building the package

```bash
tools/build-package.sh   # -> dist/kde-screen-corners-<version>.tar.gz
```

A GitHub Action builds it and attaches it to every published release.

## License

[GPL-3.0-or-later](LICENSE) © SeeDborg
