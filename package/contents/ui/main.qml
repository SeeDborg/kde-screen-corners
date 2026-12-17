// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (C) 2026 SeeDborg
//
// KWin script: rounded screen corners.
//
// For each screen, creates four tiny click-through windows, one per corner.
// KWin puts windows created by scripts on its top layer (OverlayLayer), above
// everything, fullscreen windows included.
import QtQml
import QtQuick
import QtQuick.Window
import org.kde.kwin as KWinComponents

Item {
    id: root

    property int radius: 10
    property color maskColor: "black"
    property string monitors: ""

    // ---- settings

    function readSettings() {
        const r = parseInt(KWin.readConfig("Radius", 10));
        const newRadius = isNaN(r) ? 10 : Math.max(1, Math.min(60, r));
        if (newRadius !== root.radius) {
            root.radius = newRadius;
        }
        const c = (KWin.readConfig("Color", "black") || "black").toString().trim();
        if (!Qt.colorEqual(c, root.maskColor)) {
            root.maskColor = c.length > 0 ? c : "black";
        }
        const m = (KWin.readConfig("Monitors", "") || "").toString();
        if (m !== root.monitors) {
            root.monitors = m;
        }
    }

    // KWin does not tell scripts when their settings change, and only re-reads
    // its configuration file when asked to. While System Settings is open, ask
    // it every two seconds (and once more when it closes), so that changes made
    // in the settings dialog show up right away. Costs nothing the rest of the time.
    readonly property var settingsApps: ["systemsettings", "kcmshell6", "kcmshell5"]
    property bool settingsOpen: false

    function checkSettingsWindow() {
        const open = KWinComponents.Workspace.stackingOrder.some(
            w => root.settingsApps.includes(String(w.resourceClass).toLowerCase()));
        if (root.settingsOpen && !open) {
            reloadConfig.call();
        }
        root.settingsOpen = open;
    }

    KWinComponents.DBusCall {
        id: reloadConfig
        service: "org.kde.KWin"
        path: "/Scripting"
        dbusInterface: "org.kde.kwin.Scripting"
        method: "start"
        onFinished: root.readSettings()
        onFailed: root.readSettings()
    }

    Timer {
        interval: 2000
        repeat: true
        running: root.settingsOpen
        onTriggered: reloadConfig.call()
    }

    Connections {
        target: KWinComponents.Workspace
        function onWindowAdded(window) {
            Qt.callLater(root.checkSettingsWindow);
        }
        function onWindowRemoved(window) {
            Qt.callLater(root.checkSettingsWindow);
        }
    }

    Component.onCompleted: {
        readSettings();
        checkSettingsWindow();
    }

    // ---- screens

    function selected(output, monitors) {
        const wanted = monitors.split(",").map(s => s.trim().toLowerCase()).filter(s => s.length > 0);
        if (wanted.length === 0) {
            return true;
        }
        const label = [output.name, output.manufacturer, output.model].join(" ").toLowerCase();
        return wanted.some(w => label.includes(w));
    }

    // One entry per screen; follows screens being plugged in or unplugged.
    Instantiator {
        model: KWinComponents.Workspace.screens

        delegate: QtObject {
            id: screenEntry

            required property var modelData
            readonly property var geo: modelData.geometry
            readonly property bool rounded: root.selected(modelData, root.monitors)

            // Four corner windows for this screen.
            property Instantiator corners: Instantiator {
                model: screenEntry.rounded ? [0, 90, 180, 270] : []

                delegate: Window {
                    id: win

                    required property int modelData
                    readonly property int angle: modelData
                    readonly property bool _q_showWithoutActivating: true

                    flags: Qt.BypassWindowManagerHint | Qt.FramelessWindowHint
                           | Qt.WindowTransparentForInput | Qt.WindowDoesNotAcceptFocus
                    color: "transparent"
                    visible: true
                    width: root.radius
                    height: root.radius
                    x: (angle === 0 || angle === 270) ? screenEntry.geo.x
                                                      : screenEntry.geo.x + screenEntry.geo.width - width
                    y: (angle === 0 || angle === 90) ? screenEntry.geo.y
                                                     : screenEntry.geo.y + screenEntry.geo.height - height

                    Corner {
                        anchors.fill: parent
                        radius: root.radius
                        color: root.maskColor
                        angle: win.angle
                    }
                }
            }
        }
    }
}
