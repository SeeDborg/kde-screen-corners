#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 SeeDborg
"""
kde-screen-corners-settings: settings window for kde-screen-corners.

Writes ~/.config/kde-screen-corners.conf; the running kde-screen-corners
instance picks up every change immediately, so the corners update live.
"""
import configparser
import json
import os
import shutil
import subprocess
import sys
import tempfile

from PyQt6.QtCore import QLibraryInfo, QLocale, QRectF, QSize, Qt, QTimer, QTranslator
from PyQt6.QtGui import QColor, QIcon, QImage, QPainter, QPainterPath
from PyQt6.QtWidgets import (
    QAbstractButton, QApplication, QCheckBox, QColorDialog, QDialogButtonBox, QFormLayout, QGroupBox,
    QHBoxLayout, QLabel, QPushButton, QSlider, QSpinBox, QVBoxLayout, QWidget,
)

APP = "kde-screen-corners"
VERSION = "1.1.2"
DEFAULTS = {"radius": "10", "color": "black", "monitors": "", "auto_exclude": "true"}
RADIUS_MAX = 60


def config_home():
    return os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")


def config_dirs():
    return [d for d in (os.environ.get("XDG_CONFIG_DIRS") or "/etc/xdg").split(":") if d]


USER_CONFIG = os.path.join(config_home(), APP + ".conf")
SYSTEM_CONFIGS = [os.path.join(d, APP + ".conf") for d in config_dirs()]
USER_AUTOSTART = os.path.join(config_home(), "autostart", APP + ".desktop")
SYSTEM_AUTOSTARTS = [os.path.join(d, "autostart", APP + ".desktop") for d in config_dirs()]

# --------------------------------------------------------------------------- texts

TEXTS = {
    "en": {
        "title": "KDE Screen Corners",
        "look": "Appearance",
        "radius": "Radius:",
        "color": "Color:",
        "choose": "Choose…",
        "black": "Black",
        "screens": "Screens",
        "screens_error": "Could not list the screens (is this a Wayland session?).",
        "startup": "Startup",
        "autostart": "Start automatically when I log in",
        "main_switch": "Rounded screen corners",
        "main_on": "Shown on screen",
        "main_off": "Not shown",
        "hint": "Changes are applied immediately.",
        "pick_color": "Corner color",
        "missing": "The kde-screen-corners program was not found.",
    },
    "fr": {
        "title": "KDE Screen Corners",
        "look": "Apparence",
        "radius": "Rayon :",
        "color": "Couleur :",
        "choose": "Choisir…",
        "black": "Noir",
        "screens": "Écrans",
        "screens_error": "Impossible de lister les écrans (session Wayland requise).",
        "startup": "Démarrage",
        "autostart": "Lancer automatiquement à l'ouverture de session",
        "main_switch": "Coins d'écran arrondis",
        "main_on": "Affichés à l'écran",
        "main_off": "Non affichés",
        "hint": "Les changements s'appliquent immédiatement.",
        "pick_color": "Couleur des coins",
        "missing": "Le programme kde-screen-corners est introuvable.",
    },
}
LANG = "fr" if QLocale.system().name().lower().startswith("fr") else "en"


def tr(key):
    return TEXTS[LANG][key]


# --------------------------------------------------------------------------- helpers

def find_main_program():
    """kde-screen-corners next to this file (installed or source tree), else in PATH."""
    here = os.path.dirname(os.path.realpath(sys.argv[0]))
    for name in (APP, APP + ".py"):
        path = os.path.join(here, name)
        if os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    return shutil.which(APP)


def run_main(main, *args, timeout=5):
    try:
        return subprocess.run([main, *args], capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return None


def read_config():
    cp = configparser.ConfigParser()
    cp.read_dict({"General": DEFAULTS})
    for path in list(reversed(SYSTEM_CONFIGS)) + [USER_CONFIG]:
        try:
            cp.read(path)
        except configparser.Error:
            pass
    return cp


def write_user_config(values):
    """Update the user config file atomically, keeping keys we do not manage."""
    cp = configparser.ConfigParser()
    try:
        cp.read(USER_CONFIG)
    except configparser.Error:
        cp = configparser.ConfigParser()
    if not cp.has_section("General"):
        cp.add_section("General")
    for key, value in values.items():
        cp.set("General", key, value)
    os.makedirs(os.path.dirname(USER_CONFIG), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(USER_CONFIG), prefix="." + APP)
    with os.fdopen(fd, "w") as f:
        f.write("# Written by kde-screen-corners-settings\n")
        cp.write(f)
    os.replace(tmp, USER_CONFIG)


def desktop_hidden(path):
    cp = configparser.ConfigParser(interpolation=None)
    try:
        cp.read(path)
        return cp.getboolean("Desktop Entry", "Hidden", fallback=False)
    except (configparser.Error, ValueError):
        return False


def system_autostart():
    return next((p for p in SYSTEM_AUTOSTARTS if os.path.isfile(p)), None)


def autostart_enabled():
    if os.path.isfile(USER_AUTOSTART):
        return not desktop_hidden(USER_AUTOSTART)
    return system_autostart() is not None


def set_autostart(enabled, main):
    os.makedirs(os.path.dirname(USER_AUTOSTART), exist_ok=True)
    if system_autostart():
        # a system-wide entry exists: a user entry with Hidden=true switches it off
        if enabled:
            if os.path.isfile(USER_AUTOSTART) and desktop_hidden(USER_AUTOSTART):
                os.remove(USER_AUTOSTART)
        else:
            with open(USER_AUTOSTART, "w") as f:
                f.write("[Desktop Entry]\nType=Application\nName=KDE Screen Corners\nHidden=true\n")
    elif enabled:
        with open(USER_AUTOSTART, "w") as f:
            f.write("[Desktop Entry]\nType=Application\nName=KDE Screen Corners\n"
                    f"Comment=Rounded screen corners\nExec={main}\n"
                    "Icon=preferences-desktop-display\nNoDisplay=true\nOnlyShowIn=KDE;\n")
    elif os.path.isfile(USER_AUTOSTART):
        os.remove(USER_AUTOSTART)


# --------------------------------------------------------------------------- widgets

# --------------------------------------------------------------------------- wallpaper

IMAGE_EXT = (".png", ".jpg", ".jpeg", ".webp", ".avif", ".jxl", ".bmp")


def data_dirs():
    home = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    rest = (os.environ.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share").split(":")
    return [home] + [d for d in rest if d]


def read_kde_config(name):
    """KDE config files are INI-like; group names look like [A][B][C]."""
    cp = configparser.ConfigParser(interpolation=None, strict=False)
    cp.optionxform = str
    try:
        cp.read(os.path.join(config_home(), name))
    except configparser.Error:
        pass
    return cp


def images_in(folder, prefer_dark=False):
    """Images of a wallpaper package (contents/images) or of a plain folder."""
    subdirs = ["contents/images_dark", "contents/images"] if prefer_dark else ["contents/images"]
    for sub in subdirs + [""]:
        d = os.path.join(folder, sub)
        if os.path.isdir(d):
            files = sorted(os.path.join(d, f) for f in os.listdir(d) if f.lower().endswith(IMAGE_EXT))
            if files:
                return files
    return []


def pick_image(files, width, height):
    """Prefer the image whose WxH name best matches the screen (wallpaper packages)."""
    def score(path):
        name = os.path.splitext(os.path.basename(path))[0]
        try:
            w, h = (int(v) for v in name.lower().split("x"))
        except ValueError:
            return (1, 0)
        return (0, abs(w / h - width / height) * 10 + abs(w - width) / max(width, 1))
    return min(files, key=score) if files else None


def resolve_image(value, width, height, prefer_dark):
    if not value:
        return None
    path = value[7:] if value.startswith("file://") else value
    path = os.path.expanduser(path)
    if os.path.isfile(path):
        return path
    if os.path.isdir(path):
        return pick_image(images_in(path, prefer_dark), width, height)
    return None


def default_wallpaper(width, height, prefer_dark):
    """Plasma's default wallpaper package, wherever the distribution put it."""
    for d in data_dirs():
        for name in ("Next", "Flow"):
            folder = os.path.join(d, "wallpapers", name)
            if os.path.isdir(folder):
                return pick_image(images_in(folder, prefer_dark), width, height)
    return None


def plasma_wallpaper(width, height, prefer_dark):
    """
    Find the wallpaper of the main screen in Plasma's config.
    Returns ("image", path), ("color", QColor) or None.
    """
    cfg = read_kde_config("plasma-org.kde.plasma.desktop-appletsrc")
    activity = read_kde_config("kactivitymanagerdrc").get("main", "currentActivity", fallback=None)

    desktops = []
    for section in cfg.sections():
        parts = section.split("][")
        if len(parts) == 2 and parts[0] == "Containments" and cfg.has_option(section, "wallpaperplugin"):
            sec = cfg[section]
            try:
                screen = int(sec.get("lastScreen", "99"))
            except ValueError:
                screen = 99
            rank = (screen != 0, activity is not None and sec.get("activityId") != activity, screen)
            desktops.append((rank, parts[1], sec.get("wallpaperplugin")))
    if not desktops:
        path = default_wallpaper(width, height, prefer_dark)
        return ("image", path) if path else None

    _, cid, plugin = min(desktops)
    general = f"Containments][{cid}][Wallpaper][{plugin}][General"
    get = (lambda key: cfg.get(general, key, fallback="")) if cfg.has_section(general) else (lambda key: "")

    if plugin == "org.kde.color":
        rgb = [v.strip() for v in get("Color").split(",")]
        if len(rgb) >= 3 and all(v.isdigit() for v in rgb[:3]):
            return ("color", QColor(*map(int, rgb[:3])))
        return ("color", QColor(get("Color") or "#1d99f3"))
    if plugin == "org.kde.slideshow":
        for folder in [f for f in get("SlidePaths").split(",") if f]:
            files = images_in(os.path.expanduser(folder.replace("file://", "")), prefer_dark)
            if files:
                return ("image", files[0])
    path = resolve_image(get("Image"), width, height, prefer_dark)
    if path is None and plugin in ("org.kde.image", "org.kde.slideshow"):
        path = default_wallpaper(width, height, prefer_dark)
    return ("image", path) if path else None


# --------------------------------------------------------------------------- widgets

class Switch(QAbstractButton):
    """An on/off switch drawn like KDE's (Breeze) switches."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(QSize(40, 22))

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        pal = self.palette()
        track = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        r = track.height() / 2
        on = self.isChecked()
        p.setPen(Qt.PenStyle.NoPen if on else pal.mid().color())
        p.setBrush(pal.highlight().color() if on else pal.button().color())
        p.drawRoundedRect(track, r, r)
        d = track.height() - 6
        x = track.right() - 3 - d if on else track.left() + 3
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(pal.highlightedText().color() if on else pal.mid().color())
        p.drawEllipse(QRectF(x, track.top() + 3, d, d))
        if self.hasFocus():
            p.setPen(pal.highlight().color())
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRoundedRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), r + 1, r + 1)
        p.end()


class CornerPreview(QWidget):
    """A miniature of the user's own screen (wallpaper) with the corners drawn on it."""

    HEIGHT = 140

    def __init__(self, screen_size, prefer_dark):
        super().__init__()
        self.radius = 10
        self.color = QColor("black")
        w, h = screen_size
        self.ratio = w / h if w > 0 and h > 0 else 16 / 9
        self.setFixedHeight(self.HEIGHT)
        self.setMinimumWidth(int(self.HEIGHT * self.ratio) + 4)
        self.background = None
        self.fill = None
        try:
            found = plasma_wallpaper(w or 1920, h or 1080, prefer_dark)
        except Exception:  # never let a strange config break the window
            found = None
        if found and found[0] == "image":
            img = QImage(found[1])
            if not img.isNull():
                self.background = img
        elif found and found[0] == "color":
            self.fill = found[1]

    def set_look(self, radius, color):
        self.radius, self.color = radius, color
        self.update()

    def screen_rect(self):
        h = self.HEIGHT - 4
        w = h * self.ratio
        return QRectF((self.width() - w) / 2, 2, w, h)

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        screen = self.screen_rect()

        if self.background is not None:
            # "cover": fill the miniature, cropping what overflows, like Plasma does
            img = self.background
            scale = max(screen.width() / img.width(), screen.height() / img.height())
            sw, sh = screen.width() / scale, screen.height() / scale
            src = QRectF((img.width() - sw) / 2, (img.height() - sh) / 2, sw, sh)
            p.drawImage(screen, img, src)
        elif self.fill is not None:
            p.fillRect(screen, self.fill)
        else:
            p.fillRect(screen, self.palette().mid().color())

        # corner masks at their real size, so the miniature shows what they look like
        r = min(self.radius, screen.height() / 2, screen.width() / 2)
        mask = QPainterPath()
        mask.addRect(screen)
        inner = QPainterPath()
        inner.addRoundedRect(screen, r, r)
        p.fillPath(mask.subtracted(inner), self.color)
        p.end()


class SettingsWindow(QWidget):
    def __init__(self, main):
        super().__init__()
        self.main = main
        cfg = read_config()["General"]
        self.setWindowTitle(tr("title"))
        self.setWindowIcon(QIcon.fromTheme("preferences-desktop-display"))

        self.save_timer = QTimer(self, singleShot=True, interval=120)
        self.save_timer.timeout.connect(self.save)

        layout = QVBoxLayout(self)

        # ---- main switch: are the corners on screen right now?
        header = QHBoxLayout()
        titles = QVBoxLayout()
        titles.setSpacing(0)
        title = QLabel(tr("main_switch"))
        font = title.font()
        font.setPointSizeF(font.pointSizeF() * 1.25)
        font.setBold(True)
        title.setFont(font)
        self.state = QLabel()
        self.state.setEnabled(False)
        titles.addWidget(title)
        titles.addWidget(self.state)
        header.addLayout(titles, 1)
        self.switch = Switch()
        self.switch.setAccessibleName(tr("main_switch"))
        self.switch.clicked.connect(self.start_stop)
        header.addWidget(self.switch, 0, Qt.AlignmentFlag.AlignVCenter)
        layout.addLayout(header)
        layout.addSpacing(4)

        # ---- appearance
        look = QGroupBox(tr("look"))
        form = QFormLayout(look)
        res = run_main(self.main, "--list-monitors", "--json")
        try:
            monitors = json.loads(res.stdout) if res and res.returncode == 0 else None
        except ValueError:
            monitors = None
        if monitors:
            size = (monitors[0]["width"], monitors[0]["height"])
        else:
            geo = QApplication.primaryScreen().geometry() if QApplication.primaryScreen() else None
            size = (geo.width(), geo.height()) if geo else (1920, 1080)
        dark = self.palette().window().color().lightness() < 128
        self.preview = CornerPreview(size, dark)
        form.addRow(self.preview)

        try:
            radius = max(1, min(RADIUS_MAX, int(cfg.get("radius"))))
        except ValueError:
            radius = 10
        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setRange(1, RADIUS_MAX)
        self.slider.setValue(radius)
        self.spin = QSpinBox()
        self.spin.setRange(1, RADIUS_MAX)
        self.spin.setSuffix(" px")
        self.spin.setValue(radius)
        self.slider.valueChanged.connect(self.spin.setValue)
        self.spin.valueChanged.connect(self.slider.setValue)
        self.spin.valueChanged.connect(self.changed)
        row = QHBoxLayout()
        row.addWidget(self.slider, 1)
        row.addWidget(self.spin)
        form.addRow(tr("radius"), row)

        self.color = QColor(cfg.get("color"))
        if not self.color.isValid():
            self.color = QColor("black")
        self.swatch = QLabel()
        self.swatch.setFixedSize(28, 20)
        choose = QPushButton(tr("choose"))
        choose.clicked.connect(self.pick_color)
        black = QPushButton(tr("black"))
        black.clicked.connect(lambda: self.set_color(QColor("black")))
        row = QHBoxLayout()
        row.addWidget(self.swatch)
        row.addWidget(choose)
        row.addWidget(black)
        row.addStretch(1)
        form.addRow(tr("color"), row)
        layout.addWidget(look)

        # ---- screens
        screens = QGroupBox(tr("screens"))
        sl = QVBoxLayout(screens)
        self.screen_boxes = []
        wanted = [m.strip().lower() for m in cfg.get("monitors").split(",") if m.strip()]
        if monitors:
            for m in monitors:
                label = m["label"].replace(",", " ")
                box = QCheckBox(f"{label}  ({m['width']}×{m['height']})")
                box.setProperty("label", label)
                box.setChecked(not wanted or any(w in label.lower() for w in wanted))
                box.toggled.connect(self.screen_toggled)
                sl.addWidget(box)
                self.screen_boxes.append(box)
        else:
            sl.addWidget(QLabel(tr("screens_error")))
        layout.addWidget(screens)

        # ---- startup
        startup = QGroupBox(tr("startup"))
        st = QVBoxLayout(startup)
        self.autostart = QCheckBox(tr("autostart"))
        self.autostart.setChecked(autostart_enabled())
        self.autostart.toggled.connect(lambda on: set_autostart(on, self.main))
        st.addWidget(self.autostart)
        layout.addWidget(startup)

        layout.addStretch(1)
        hint = QLabel(tr("hint"))
        hint.setEnabled(False)
        layout.addWidget(hint)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.close)
        layout.addWidget(buttons)

        self.running = False
        self.pending = False
        self.status_timer = QTimer(self, interval=1500)
        self.status_timer.timeout.connect(self.refresh_status)
        self.status_timer.start()
        self.refresh_status()
        self.refresh_look()

    # ---- appearance

    def pick_color(self):
        color = QColorDialog.getColor(self.color, self, tr("pick_color"))
        if color.isValid():
            self.set_color(color)

    def set_color(self, color):
        self.color = color
        self.changed()

    def refresh_look(self):
        self.swatch.setStyleSheet(
            f"background: {self.color.name()}; border: 1px solid palette(mid); border-radius: 3px;")
        self.preview.set_look(self.spin.value(), self.color)

    # ---- screens

    def screen_toggled(self, checked):
        if not checked and not any(b.isChecked() for b in self.screen_boxes):
            self.sender().setChecked(True)  # keep at least one screen
            return
        self.changed()

    def monitors_value(self):
        if not self.screen_boxes or all(b.isChecked() for b in self.screen_boxes):
            return ""
        return ", ".join(b.property("label") for b in self.screen_boxes if b.isChecked())

    # ---- saving (debounced: the slider sends many values per second)

    def changed(self, *_):
        self.refresh_look()
        self.save_timer.start()

    def save(self):
        write_user_config({
            "radius": str(self.spin.value()),
            "color": self.color.name(),
            "monitors": self.monitors_value(),
        })

    # ---- running instance

    def show_state(self, running):
        self.switch.setChecked(running)
        self.state.setText(tr("main_on") if running else tr("main_off"))

    def refresh_status(self):
        if self.pending:  # a start or stop is under way: don't flip the switch back
            return
        res = run_main(self.main, "--status", timeout=3)
        self.running = bool(res and res.returncode == 0)
        self.show_state(self.running)

    def start_stop(self, wanted):
        if wanted == self.running:
            return
        if wanted:
            subprocess.Popen([self.main], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             start_new_session=True)
        else:
            run_main(self.main, "--quit", timeout=3)
        self.show_state(wanted)
        self.pending = True

        def settle():
            self.pending = False
            self.refresh_status()
        QTimer.singleShot(1200, settle)

    def closeEvent(self, event):
        if self.save_timer.isActive():
            self.save_timer.stop()
            self.save()
        super().closeEvent(event)


def main():
    app = QApplication(sys.argv)
    # translate Qt's own buttons (Close, color dialog...)
    qt_tr = QTranslator(app)
    if qt_tr.load(QLocale.system(), "qtbase", "_",
                  QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)):
        app.installTranslator(qt_tr)
    app.setApplicationName(APP + "-settings")
    app.setApplicationVersion(VERSION)
    app.setDesktopFileName(APP + "-settings")
    main_program = find_main_program()
    if not main_program:
        print(tr("missing"), file=sys.stderr)
        return 1
    win = SettingsWindow(main_program)
    win.resize(440, win.sizeHint().height())
    win.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
