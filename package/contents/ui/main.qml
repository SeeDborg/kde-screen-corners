// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (C) 2026 SeeDborg
//
// KWin desktop effect: rounded screen corners.
//
// This effect never "runs" in KWin's sense (it never takes over the screen,
// the keyboard or the mouse). It only holds, for each screen, four tiny
// click-through windows, one per corner. KWin puts windows created from QML
// on its top layer (OverlayLayer), above everything, fullscreen windows
// included. Turning the effect off in System Settings destroys them.
import QtQml
import QtQuick
import QtQuick.Window
import org.kde.kwin as KWinComponents

KWinComponents.SceneEffect {
    id: effect

    // Settings (Desktop Effects > Rounded screen corners > settings button).
    // KWin updates `configuration` as soon as they are applied.
    readonly property int radius: {
        const r = parseInt(effect.configuration.Radius);
        return isNaN(r) ? 10 : Math.max(1, Math.min(60, r));
    }
    // Same order as the "Color" list of the settings dialog.
    readonly property var colors: ["#000000", "#151515", "#2a2a2a", "#ffffff"]
    readonly property color maskColor: {
        const i = parseInt(effect.configuration.Color);
        return effect.colors[isNaN(i) || i < 0 || i >= effect.colors.length ? 0 : i];
    }

    // "Screen 1" ... "Screen 4" checkboxes; screens beyond the fourth are always rounded.
    function screenEnabled(index) {
        if (index >= 4) {
            return true;
        }
        const value = effect.configuration["Screen" + (index + 1)];
        return value === undefined ? true : (value === true || value === "true");
    }

    // One entry per screen, primary screen first (the order of Display
    // Configuration); follows screens being plugged in, unplugged or reordered.
    Instantiator {
        model: KWinComponents.Workspace.screenOrder

        delegate: QtObject {
            id: screenEntry

            required property var modelData
            required property int index
            readonly property var geo: modelData.geometry
            readonly property bool rounded: effect.screenEnabled(index)

            // Four corner windows for this screen. KWin does not reliably move
            // or resize these windows once they are shown, so they are never
            // changed in place: every value they depend on is part of the
            // model, and a change replaces the four windows with new ones.
            property Instantiator corners: Instantiator {
                model: screenEntry.rounded
                    ? [0, 90, 180, 270].map(a => ({
                        angle: a,
                        r: effect.radius,
                        x: screenEntry.geo.x,
                        y: screenEntry.geo.y,
                        w: screenEntry.geo.width,
                        h: screenEntry.geo.height
                    }))
                    : []

                delegate: Window {
                    id: win

                    required property var modelData
                    readonly property int angle: modelData.angle
                    readonly property bool _q_showWithoutActivating: true

                    flags: Qt.BypassWindowManagerHint | Qt.FramelessWindowHint
                           | Qt.WindowTransparentForInput | Qt.WindowDoesNotAcceptFocus
                    color: "transparent"
                    width: modelData.r
                    height: modelData.r
                    x: (angle === 0 || angle === 270) ? modelData.x : modelData.x + modelData.w - modelData.r
                    y: (angle === 0 || angle === 90) ? modelData.y : modelData.y + modelData.h - modelData.r
                    // shown only once its size and position are set
                    Component.onCompleted: visible = true

                    Corner {
                        anchors.fill: parent
                        radius: win.modelData.r
                        color: effect.maskColor
                        angle: win.angle
                    }
                }
            }
        }
    }
}
