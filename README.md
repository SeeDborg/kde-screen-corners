# kde-screen-corners

**Rounded screen corners for KDE Plasma on Wayland.**

[Français](README.fr.md)

![Before / after](screenshots/before-after.png)

GNOME has had the *Rounded Corners* extension for years. KDE Plasma had no maintained equivalent for Wayland: `kde-screen-corners` fills that gap. It draws a small black quarter-circle mask in each corner of each screen, so your display looks like it has rounded edges, like a phone or a recent laptop.

## Features

- Rounds the 4 corners of **every screen**, or only the ones you choose
- Follows monitors being **plugged in or unplugged** during the session
- **Click-through**: corners never get in the way of the mouse
- A **settings window**: radius, color, screens, autostart, with a preview drawn on a miniature of **your own wallpaper**
- Changes apply **instantly**, no restart needed
- Works alongside the [KDE Rounded Corners](https://github.com/matinlotfali/KDE-Rounded-Corners) window effect, with **automatic exclusion** (see below)
- Light: one small Python program, no KWin plugin to recompile after Plasma updates

## Requirements

- KDE Plasma 6 in a **Wayland** session (uses the `wlr-layer-shell` protocol supported by KWin)
- Python 3, PyGObject, pycairo, GTK 3, gtk-layer-shell
- PyQt6, for the settings window (optional: the corners work without it)

## Installation

### NixOS (flake)

```nix
# flake.nix
inputs.kde-screen-corners.url = "github:SeeDborg/kde-screen-corners";

# in your NixOS modules
imports = [ inputs.kde-screen-corners.nixosModules.default ];

programs.kde-screen-corners = {
  enable = true;
  radius = 10;               # pixels
  # color = "black";
  # monitors = [ "Dell" ];   # empty = all screens
  # users = [ "alice" ];     # empty = every user
};
```

Rebuild, then log out and back in. The module options are **system-wide defaults** (written to `/etc/xdg/kde-screen-corners.conf`): each user can still adjust them in the settings window.

### NixOS (without flakes)

Clone the repository, then import the module directly:

```nix
imports = [ /path/to/kde-screen-corners/nix/module.nix ];
programs.kde-screen-corners.enable = true;
```

### Debian, Ubuntu, KDE neon, Kubuntu, PikaOS (.deb)

Download `kde-screen-corners_<version>_all.deb` from the [latest release](https://github.com/SeeDborg/kde-screen-corners/releases/latest), then:

```bash
sudo apt install ./kde-screen-corners_*_all.deb
```

apt installs the dependencies. Log out and back in (or run `kde-screen-corners &`).

### Fedora, openSUSE (.rpm)

Download `kde-screen-corners-<version>-1.noarch.rpm` from the [latest release](https://github.com/SeeDborg/kde-screen-corners/releases/latest), then:

```bash
sudo dnf install ./kde-screen-corners-*.noarch.rpm      # Fedora
sudo zypper install ./kde-screen-corners-*.noarch.rpm   # openSUSE
```

### Arch Linux, CachyOS, Manjaro (AUR)

```bash
yay -S kde-screen-corners   # or paru
```

### Other distributions (per-user install)

```bash
git clone https://github.com/SeeDborg/kde-screen-corners
cd kde-screen-corners
./install.sh
```

The script checks dependencies, installs the program to `~/.local/bin`, adds it to your session autostart and starts it. To remove it: `./install.sh uninstall`.

## Settings window

Open **KDE Screen Corners** from the application menu (or run `kde-screen-corners-settings`):

- **Radius** slider and **color** picker, with a preview on a miniature of your Plasma wallpaper; the real corners follow as you move the slider
- One checkbox per **screen**
- **Start automatically** when you log in
- **Start / Stop** button and current status

Every change is saved immediately to `~/.config/kde-screen-corners.conf`.

## Configuration file

Settings are read from these files, later ones overriding earlier ones:

1. `/etc/xdg/kde-screen-corners.conf`: system-wide defaults (written by the NixOS module, for instance)
2. `~/.config/kde-screen-corners.conf`: your settings (written by the settings window)

```ini
[General]
radius = 10
color = black
monitors =
auto_exclude = true
```

The running program **reloads the file as soon as it changes**, so you can also edit it by hand. An annotated example is in [`kde-screen-corners.conf.example`](kde-screen-corners.conf.example).

### Command line

Command line options override the files:

```
kde-screen-corners [-r RADIUS] [-c COLOR] [-m MONITORS] [--no-auto-exclude]
kde-screen-corners --list-monitors [--json]
kde-screen-corners --status      # "running" / "stopped"
kde-screen-corners --quit        # stop the running instance
```

**Tip:** to find a good radius, try it in red first: `kde-screen-corners -r 30 -c red`.

### Only some screens

`monitors` is a comma-separated list matched (case-insensitive) against each screen's manufacturer and model. Run `kde-screen-corners --list-monitors` to see them:

```
0: Dell Inc. DELL U2720Q  (3840x2160 at 0,0, scale 2)
1: XGIMI Horizon  (1920x1080 at 3840,0, scale 1)
```

`monitors = Dell` rounds only the first screen.

## Using it with KDE Rounded Corners

The [KDE Rounded Corners](https://github.com/matinlotfali/KDE-Rounded-Corners) KWin effect rounds *windows*, and it also rounds the tiny corner masks of this program, which leaves a small uncovered spot in each screen corner.

When that effect is installed, `kde-screen-corners` adds itself to the effect's exclusion list automatically at startup (it shows up there as `python3.x`). Set `auto_exclude = false` to manage this yourself in *System Settings → Desktop Effects → Rounded Corners → Inclusions & Exclusions*.

## Known limitations

- Corners are also drawn over **fullscreen games and videos**. That is the point (it is a screen effect), but you can turn it off while gaming with the settings window or `kde-screen-corners --quit`.
- **GNOME is not supported**: its compositor does not implement layer-shell. Use the [Rounded Corners](https://extensions.gnome.org/extension/1514/rounded-corners/) GNOME extension instead.
- **X11 sessions are not supported.**

## How it works

For each corner of each selected screen, the program creates a tiny transparent surface on the `overlay` layer of `wlr-layer-shell`, anchored to that corner, with an empty input region (so clicks pass through). It paints *square minus disc* in the chosen color. A `Gtk.Application` keeps it single-instance.

## Building packages

```bash
packaging/build-deb.sh   # -> dist/kde-screen-corners_<version>_all.deb
packaging/build-rpm.sh   # -> dist/kde-screen-corners-<version>-1.noarch.rpm (needs rpmbuild)
```

A GitHub Action builds both and attaches them to every published release.

## License

[GPL-3.0-or-later](LICENSE) © SeeDborg
