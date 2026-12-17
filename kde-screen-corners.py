#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 SeeDborg
"""
kde-screen-corners: rounded screen corners for KDE Plasma on Wayland.

Draws a small quarter-circle mask in each corner of each screen, on the
"overlay" layer of the wlr-layer-shell protocol. Masks are click-through,
follow monitors being plugged in or unplugged, and follow changes to the
configuration file live.

Configuration (later files override earlier ones):
  /etc/xdg/kde-screen-corners.conf      system-wide defaults
  ~/.config/kde-screen-corners.conf     user settings (written by the settings window)
Command line options override both.
"""
import argparse
import configparser
import json
import math
import os
import shutil
import subprocess
import sys

import cairo
import gi

gi.require_version("Gdk", "3.0")
gi.require_version("Gtk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gdk, Gio, GLib, Gtk, GtkLayerShell  # noqa: E402

APP = "kde-screen-corners"
APP_ID = "io.github.seedborg.KdeScreenCorners"
APP_PATH = "/io/github/seedborg/KdeScreenCorners"
VERSION = "1.1.2"
USER_CONFIG = os.path.join(GLib.get_user_config_dir(), APP + ".conf")
SYSTEM_CONFIGS = [os.path.join(d, APP + ".conf") for d in GLib.get_system_config_dirs()]
DEFAULTS = {
    "radius": "10",
    "color": "black",
    "monitors": "",
    "auto_exclude": "true",
}

# KWin effect "KDE Rounded Corners" (https://github.com/matinlotfali/KDE-Rounded-Corners)
ROUNDED_CORNERS_EFFECT = "kwin4_effect_shapecorners"
ROUNDED_CORNERS_GROUP = "Round-Corners"

E = GtkLayerShell.Edge
CORNERS = {
    "tl": (E.TOP, E.LEFT),
    "tr": (E.TOP, E.RIGHT),
    "bl": (E.BOTTOM, E.LEFT),
    "br": (E.BOTTOM, E.RIGHT),
}

# Keep GTK themes (Breeze, Adwaita...) from painting a background or rounded borders
CSS = (
    b"window, window.background, decoration {"
    b" background: transparent; border: none; box-shadow: none; border-radius: 0; }"
)


def log(msg):
    print(f"{APP}: {msg}", file=sys.stderr)


# --------------------------------------------------------------------------- config

def parse_args(argv):
    p = argparse.ArgumentParser(
        prog=APP,
        description="Rounded screen corners for KDE Plasma (Wayland).",
        epilog=f"Settings are read from {' and '.join(SYSTEM_CONFIGS[:1] + [USER_CONFIG])}; "
               "command line options override them. Use kde-screen-corners-settings for a "
               "settings window.",
    )
    p.add_argument("-r", "--radius", type=int, help="corner radius in pixels (default: 10)")
    p.add_argument("-c", "--color", help="mask color, e.g. black, red, #202020 (default: black)")
    p.add_argument(
        "-m", "--monitors",
        help="comma-separated list of monitors to round, matched against their "
             "manufacturer/model (see --list-monitors). Empty = all monitors.",
    )
    p.add_argument("--no-auto-exclude", action="store_true",
                   help="do not add an exclusion to the KDE Rounded Corners effect")
    p.add_argument("--list-monitors", action="store_true", help="print connected monitors and exit")
    p.add_argument("--json", action="store_true", help="with --list-monitors: print JSON")
    p.add_argument("--status", action="store_true",
                   help="tell whether the corners are running (exit code 0) or not (1)")
    p.add_argument("--quit", action="store_true", help="stop the running instance")
    p.add_argument("--version", action="version", version=f"{APP} {VERSION}")
    return p.parse_args(argv)


class Settings:
    """Effective settings: defaults < system config < user config < command line."""

    def __init__(self, args):
        cp = configparser.ConfigParser()
        cp.read_dict({"General": DEFAULTS})
        for path in list(reversed(SYSTEM_CONFIGS)) + [USER_CONFIG]:
            try:
                cp.read(path)
            except configparser.Error as exc:
                log(f"ignoring invalid config file {path}: {exc}")
        g = cp["General"]

        try:
            self.radius = args.radius if args.radius is not None else g.getint("radius")
        except ValueError:
            raise ValueError("'radius' must be a whole number of pixels") from None
        if self.radius < 1:
            raise ValueError("radius must be at least 1")

        color = args.color or g.get("color")
        self.color = Gdk.RGBA()
        if not self.color.parse(color):
            raise ValueError(f"invalid color '{color}'")

        monitors = args.monitors if args.monitors is not None else g.get("monitors")
        self.monitors = [m.strip().lower() for m in monitors.split(",") if m.strip()]

        try:
            auto = g.getboolean("auto_exclude")
        except ValueError:
            auto = True
        self.auto_exclude = auto and not args.no_auto_exclude

    def same_look(self, other):
        return (self.radius == other.radius and self.color.equal(other.color)
                and self.monitors == other.monitors)


# --------------------------------------------------------------------------- running instance

def session_bus():
    try:
        return Gio.bus_get_sync(Gio.BusType.SESSION, None)
    except GLib.Error:
        return None


def instance_running():
    bus = session_bus()
    if bus is None:
        return False
    try:
        res = bus.call_sync(
            "org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus",
            "NameHasOwner", GLib.Variant("(s)", (APP_ID,)), GLib.VariantType("(b)"),
            Gio.DBusCallFlags.NONE, 2000, None)
        return res.unpack()[0]
    except GLib.Error:
        return False


def quit_instance():
    if not instance_running():
        return False
    try:
        session_bus().call_sync(
            APP_ID, APP_PATH, "org.gtk.Actions", "Activate",
            GLib.Variant("(sava{sv})", ("quit", [], {})), None,
            Gio.DBusCallFlags.NONE, 2000, None)
        return True
    except GLib.Error as exc:
        log(f"could not stop the running instance: {exc.message}")
        return False


# --------------------------------------------------------------------------- monitors

def monitor_label(monitor):
    parts = [monitor.get_manufacturer() or "", monitor.get_model() or ""]
    label = " ".join(p for p in parts if p).strip()
    return label or "unknown"


def monitor_selected(monitor, wanted):
    if not wanted:
        return True
    label = monitor_label(monitor).lower()
    return any(w in label for w in wanted)


def list_monitors(as_json):
    display = Gdk.Display.get_default()
    monitors = []
    for i in range(display.get_n_monitors()):
        m = display.get_monitor(i)
        g = m.get_geometry()
        monitors.append({
            "index": i, "label": monitor_label(m),
            "width": g.width, "height": g.height, "x": g.x, "y": g.y,
            "scale": m.get_scale_factor(),
        })
    if as_json:
        print(json.dumps(monitors))
    else:
        for m in monitors:
            print(f"{m['index']}: {m['label']}  ({m['width']}x{m['height']} at "
                  f"{m['x']},{m['y']}, scale {m['scale']})")


# --------------------------------------------------------------------------- KDE Rounded Corners

def kwin_effect_available(name):
    """True if KWin knows the given effect (installed, enabled or not)."""
    bus = session_bus()
    if bus is None:
        return False
    try:
        res = bus.call_sync(
            "org.kde.KWin", "/Effects", "org.freedesktop.DBus.Properties", "Get",
            GLib.Variant("(ss)", ("org.kde.kwin.Effects", "listOfEffects")),
            GLib.VariantType("(v)"), Gio.DBusCallFlags.NONE, 2000, None,
        )
        return name in res.unpack()[0]
    except GLib.Error:
        return False


def kwin_reconfigure_effect(name):
    bus = session_bus()
    if bus is None:
        return
    try:
        bus.call_sync(
            "org.kde.KWin", "/Effects", "org.kde.kwin.Effects", "reconfigureEffect",
            GLib.Variant("(s)", (name,)), None, Gio.DBusCallFlags.NONE, 2000, None,
        )
    except GLib.Error as exc:
        log(f"could not reload the Rounded Corners effect: {exc.message}")


def own_window_class():
    """KWin names layer-shell surfaces after the executable, e.g. 'python3.14'."""
    try:
        return os.path.basename(os.path.realpath("/proc/self/exe"))
    except OSError:
        return os.path.basename(sys.executable)


def ensure_rounded_corners_exclusion():
    """
    The KDE Rounded Corners effect also rounds our corner masks, which leaves
    a small uncovered spot in each screen corner. If that effect is installed,
    add our window class to its exclusion list (once).
    """
    if not kwin_effect_available(ROUNDED_CORNERS_EFFECT):
        return
    read = shutil.which("kreadconfig6") or shutil.which("kreadconfig5")
    write = shutil.which("kwriteconfig6") or shutil.which("kwriteconfig5")
    if not (read and write):
        log("KDE Rounded Corners detected but kreadconfig6/kwriteconfig6 not found: "
            f"add '{own_window_class()}' to its exclusions manually")
        return

    base = ["--file", "kwinrc", "--group", ROUNDED_CORNERS_GROUP, "--key", "Exclusions"]
    try:
        current = subprocess.run([read, *base], capture_output=True, text=True,
                                 timeout=5, check=True).stdout.strip()
    except (subprocess.SubprocessError, OSError) as exc:
        log(f"could not read the Rounded Corners exclusions: {exc}")
        return

    exclusions = [e for e in current.split(",") if e.strip()]
    name = own_window_class()
    # the effect matches exclusions as case-insensitive substrings of the class
    if any(e.strip().lower() in name.lower() for e in exclusions):
        return

    exclusions.append(name)
    try:
        subprocess.run([write, *base, ",".join(exclusions)], timeout=5, check=True)
    except (subprocess.SubprocessError, OSError) as exc:
        log(f"could not update the Rounded Corners exclusions: {exc}")
        return
    log(f"added '{name}' to the KDE Rounded Corners exclusions")
    kwin_reconfigure_effect(ROUNDED_CORNERS_EFFECT)


# --------------------------------------------------------------------------- drawing

def draw_corner(widget, cr, name, corners):
    color = corners.settings.color
    w = widget.get_allocated_width()
    h = widget.get_allocated_height()
    r = min(w, h)
    cr.set_operator(cairo.OPERATOR_SOURCE)
    cr.set_source_rgba(0, 0, 0, 0)
    cr.paint()
    left = name in ("tl", "bl")
    top = name in ("tl", "tr")
    ox = 0 if left else w - r
    oy = 0 if top else h - r
    # circle centred on the inner corner of the square
    cx = ox + r if left else ox
    cy = oy + r if top else oy
    # square minus disc = the masked piece of the corner
    cr.set_source_rgba(color.red, color.green, color.blue, color.alpha)
    cr.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    cr.rectangle(ox, oy, r, r)
    cr.new_sub_path()
    cr.arc(cx, cy, r, 0, 2 * math.pi)
    cr.fill()
    return True


class ScreenCorners:
    def __init__(self, settings, args):
        self.settings = settings
        self.args = args
        self.windows = []
        self.rebuild_pending = False
        self.reload_pending = False

        display = Gdk.Display.get_default()
        display.connect("monitor-added", self.schedule_rebuild)
        display.connect("monitor-removed", self.schedule_rebuild)

        # follow changes to the configuration files (settings window, text editor...)
        self.file_monitors = []
        for path in SYSTEM_CONFIGS + [USER_CONFIG]:
            try:
                mon = Gio.File.new_for_path(path).monitor_file(Gio.FileMonitorFlags.NONE, None)
            except GLib.Error:
                continue
            mon.connect("changed", self.on_config_changed)
            self.file_monitors.append(mon)

        self.rebuild()

    # ---- configuration

    def on_config_changed(self, _mon, _file, _other, event):
        if event == Gio.FileMonitorEvent.ATTRIBUTE_CHANGED:
            return
        if not self.reload_pending:
            self.reload_pending = True
            GLib.timeout_add(150, self.reload)

    def reload(self):
        self.reload_pending = False
        try:
            new = Settings(self.args)
        except ValueError as exc:
            log(f"keeping previous settings: {exc}")
            return False
        if not new.same_look(self.settings):
            self.settings = new
            self.rebuild()
        return False

    # ---- windows

    def schedule_rebuild(self, *_):
        # monitors often come and go in bursts: wait for things to settle
        if not self.rebuild_pending:
            self.rebuild_pending = True
            GLib.timeout_add(500, self.rebuild)

    def rebuild(self):
        self.rebuild_pending = False
        for win in self.windows:
            win.destroy()
        self.windows = []
        display = Gdk.Display.get_default()
        for i in range(display.get_n_monitors()):
            monitor = display.get_monitor(i)
            if not monitor_selected(monitor, self.settings.monitors):
                continue
            for name, edges in CORNERS.items():
                self.windows.append(self.make_corner(monitor, name, edges))
        return False

    def make_corner(self, monitor, name, edges):
        r = self.settings.radius
        win = Gtk.Window()
        win.set_app_paintable(True)
        win.set_decorated(False)
        visual = win.get_screen().get_rgba_visual()
        if visual is not None:
            win.set_visual(visual)
        win.set_default_size(r, r)

        area = Gtk.DrawingArea()
        area.set_size_request(r, r)
        area.connect("draw", draw_corner, name, self)
        win.add(area)

        GtkLayerShell.init_for_window(win)
        GtkLayerShell.set_namespace(win, APP)
        GtkLayerShell.set_monitor(win, monitor)
        GtkLayerShell.set_layer(win, GtkLayerShell.Layer.OVERLAY)
        GtkLayerShell.set_keyboard_mode(win, GtkLayerShell.KeyboardMode.NONE)
        # -1: ignore panels' exclusive zones, stick to the real screen edge
        GtkLayerShell.set_exclusive_zone(win, -1)
        for edge in edges:
            GtkLayerShell.set_anchor(win, edge, True)

        win.show_all()
        # empty input region: clicks go through the corner
        win.input_shape_combine_region(cairo.Region())
        return win


# --------------------------------------------------------------------------- main

def main(argv=None):
    args = parse_args(sys.argv[1:] if argv is None else argv)

    if args.status:
        running = instance_running()
        print("running" if running else "stopped")
        return 0 if running else 1
    if args.quit:
        return 0 if quit_instance() else 1

    try:
        settings = Settings(args)
    except ValueError as exc:
        sys.exit(f"{APP}: {exc}")

    if not Gtk.init_check(None)[0]:
        sys.exit(f"{APP}: cannot open the display")
    if not GtkLayerShell.is_supported():
        sys.exit(f"{APP}: the compositor does not support layer-shell "
                 "(a Wayland session of KDE Plasma is required)")

    if args.list_monitors:
        list_monitors(args.json)
        return 0

    app = Gtk.Application(application_id=APP_ID)
    state = {}

    quit_action = Gio.SimpleAction.new("quit", None)
    quit_action.connect("activate", lambda *_: app.quit())
    app.add_action(quit_action)

    def on_activate(application):
        if "corners" in state:  # already running: second launch is a no-op
            return
        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_USER + 100)
        if settings.auto_exclude:
            ensure_rounded_corners_exclusion()
        state["corners"] = ScreenCorners(settings, args)
        application.hold()

    app.connect("activate", on_activate)
    for sig in (2, 15):  # SIGINT, SIGTERM
        GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, sig, lambda *_: app.quit() or False)
    return app.run([sys.argv[0]])


if __name__ == "__main__":
    sys.exit(main())
