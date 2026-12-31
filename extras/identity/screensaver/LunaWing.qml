import QtQuick
import "LunaWing.js" as Art

Item {
    id: root
    property bool reducedMotion: false
    readonly property var art: Art.lunaWing()
    // The approved still is scene B, frame 14. Use elapsed time so a missed
    // paint or a compositor with a different refresh rate cannot slow the loop.
    readonly property int still: 14
    property int tick: 0
    readonly property int frame: (still + (animate ? tick : 0)) % art.frames
    readonly property real fit: Math.min(width, height * 16 / 9)
    readonly property bool compact: fit < 540
    readonly property bool animate: visible && !compact && !reducedMotion
    onFrameChanged: if (display.available) display.requestPaint()
    Timer {
        property double start
        interval: 50
        repeat: true
        running: root.animate
        onRunningChanged: if (running) {
            start = Date.now()
            root.tick = 0
        }
        onTriggered: root.tick = Math.floor((Date.now() - start) / interval) % root.art.frames
    }
    Rectangle { anchors.fill: parent; color: "#141121" }
    Canvas {
        id: display
        visible: !root.compact
        anchors.centerIn: parent
        width: Math.round(root.fit)
        height: Math.round(width * 9 / 16)
        onAvailableChanged: if (available) requestPaint()
        onVisibleChanged: if (visible) requestPaint()
        onCanvasSizeChanged: if (available) requestPaint()
        onPaint: {
            const context = getContext("2d")
            context.reset()
            root.art.paint(context, width, height, root.frame)
        }
    }
    Text {
        anchors.centerIn: parent
        visible: root.compact
        text: "-+-   M  O  R  R  O  W   -+-"
        color: "#FFE2A7"
        font.family: "JetBrainsMono Nerd Font"
        font.pixelSize: Math.max(1, Math.floor(Math.min(19, root.width / 19, root.height / 2)))
        font.bold: true
    }
}
