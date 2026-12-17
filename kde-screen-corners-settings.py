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

from PyQt6.QtCore import QLibraryInfo, QLocale, QRectF, Qt, QTimer, QTranslator
from PyQt6.QtGui import QColor, QIcon, QPainter, QPainterPath
from PyQt6.QtWidgets import (
    QApplication, QCheckBox, QColorDialog, QDialogButtonBox, QFormLayout, QGroupBox,
    QHBoxLayout, QLabel, QPushButton, QSlider, QSpinBox, QVBoxLayout, QWidget,
)

APP = "kde-screen-corners"
VERSION = "1.1.0"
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
        "status": "Status:",
        "running": "● Running",
        "stopped": "○ Stopped",
        "start": "Start",
        "stop": "Stop",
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
        "status": "État :",
        "running": "● En marche",
        "stopped": "○ Arrêté",
        "start": "Démarrer",
        "stop": "Arrêter",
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

class CornerPreview(QWidget):
    """A small screen drawing showing the corners at their real size."""

    def __init__(self):
        super().__init__()
        self.radius = 10
        self.color = QColor("black")
        self.setMinimumWidth(220)
        self.setFixedHeight(130)

    def set_look(self, radius, color):
        self.radius, self.color = radius, color
        self.update()

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        pal = self.palette()
        screen = QRectF(self.rect()).adjusted(2, 2, -2, -2)
        # a light "desktop" with a window, so black corners stand out
        p.fillRect(screen, QColor("#e8eef5"))
        p.fillRect(QRectF(screen.x(), screen.bottom() - 18, screen.width(), 18), QColor("#cdd6e0"))
        win = screen.adjusted(screen.width() * 0.18, 16, -screen.width() * 0.18, -34)
        p.fillRect(win, QColor("white"))
        p.fillRect(QRectF(win.x(), win.y(), win.width(), 14), pal.highlight().color())
        # corner masks, true size (radius in device-independent pixels)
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

        # ---- appearance
        look = QGroupBox(tr("look"))
        form = QFormLayout(look)
        self.preview = CornerPreview()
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
        res = run_main(self.main, "--list-monitors", "--json")
        try:
            monitors = json.loads(res.stdout) if res and res.returncode == 0 else None
        except ValueError:
            monitors = None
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
        row = QHBoxLayout()
        row.addWidget(QLabel(tr("status")))
        self.status = QLabel()
        row.addWidget(self.status)
        row.addStretch(1)
        self.toggle = QPushButton()
        self.toggle.clicked.connect(self.start_stop)
        row.addWidget(self.toggle)
        st.addLayout(row)
        layout.addWidget(startup)

        layout.addStretch(1)
        hint = QLabel(tr("hint"))
        hint.setEnabled(False)
        layout.addWidget(hint)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.close)
        layout.addWidget(buttons)

        self.running = False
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

    def refresh_status(self):
        res = run_main(self.main, "--status", timeout=3)
        self.running = bool(res and res.returncode == 0)
        self.status.setText(tr("running") if self.running else tr("stopped"))
        self.toggle.setText(tr("stop") if self.running else tr("start"))

    def start_stop(self):
        if self.running:
            run_main(self.main, "--quit", timeout=3)
        else:
            subprocess.Popen([self.main], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             start_new_session=True)
        QTimer.singleShot(600, self.refresh_status)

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
