// SPDX-License-Identifier: GPL-3.0-or-later
// One corner mask: a square minus a quarter disc, drawn for the top-left
// corner and rotated for the three others.
import QtQuick
import QtQuick.Shapes

Item {
    id: corner

    property int radius: 10
    property color color: "black"
    // 0 = top-left, 90 = top-right, 180 = bottom-right, 270 = bottom-left
    property int angle: 0

    width: radius
    height: radius

    Shape {
        anchors.fill: parent
        rotation: corner.angle
        // multisampling gives a smooth (antialiased) curve
        layer.enabled: true
        layer.samples: 4

        ShapePath {
            fillColor: corner.color
            strokeWidth: -1
            startX: 0
            startY: 0
            PathLine { x: corner.radius; y: 0 }
            PathArc {
                x: 0
                y: corner.radius
                radiusX: corner.radius
                radiusY: corner.radius
                direction: PathArc.Counterclockwise
            }
            PathLine { x: 0; y: 0 }
        }
    }
}
