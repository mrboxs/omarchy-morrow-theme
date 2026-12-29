pragma ComponentBehavior: Bound
import QtQuick

Item {
  id: field
  required property real gateWidth

  // Reference x, y at 1366 × 768, sway, rise, phase and core radius.
  readonly property var paths: [
    [106, 249, 14, 44, 0.14, 1.7], [194, 386, 16, 43, 0.34, 2.6],
    [262, 172, 15, 39, 0.62, 1.9], [124, 564, 25, 62, 0.80, 2.3],
    [337, 474, 19, 58, 0.47, 1.7], [297, 670, 17, 55, 0.23, 2.5],
    [365, 310, 14, 40, 0.88, 2.0],
    [984, 205, 14, 54, 0.20, 2.0], [1058, 439, 19, 48, 0.47, 2.7],
    [1147, 287, 17, 46, 0.72, 1.8], [1251, 169, 22, 53, 0.91, 2.6],
    [1222, 532, 19, 72, 0.56, 2.2], [1002, 627, 15, 49, 0.38, 1.8],
    [1264, 691, 24, 57, 0.05, 1.6]
  ]

  // Reserve a 24 px gutter and room for both extremes of the widest path.
  readonly property int space: Math.floor((width - gateWidth) / 2) - 24
  readonly property int perSide: Math.max(0, Math.min(7, Math.ceil((space - 80) / 45)))
  property int frame: 0

  // Like Gate, use the animation clock. 240 integer steps in 12 s = 20 Hz.
  NumberAnimation on frame {
    running: field.visible && field.perSide > 0
    loops: Animation.Infinite
    from: 0
    to: 240
    duration: 12000
  }

  Repeater {
    model: 2 * field.perSide
    Canvas {
      required property int index
      readonly property bool leftSide: index < field.perSide
      readonly property int pathIndex: leftSide ? index : index + 7 - field.perSide
      readonly property var path: field.paths[pathIndex]
      readonly property real halo: path[5] * 5.2
      readonly property real edge: leftSide ? path[0] : 1366 - path[0]
      readonly property real margin: path[2] + width / 2
      readonly property real inset: Math.max(margin, Math.min(edge * field.width / 1366, field.space - margin))
      readonly property real phase: (path[4] + field.frame / 240) % 1

      width: 2 * Math.ceil(halo)
      height: width
      x: (leftSide ? inset : field.width - inset) + path[2] * Math.sin(2 * Math.PI * phase) - width / 2
      y: Math.max(path[3], path[1] * field.height / 768 - height / 2) - path[3] * phase
      opacity: 0.9 * Math.sin(Math.PI * phase) ** 2

      // Paint the tiny texture once. Only position and opacity change per step.
      onPaint: {
        const ctx = getContext("2d")
        const c = width / 2
        ctx.reset()
        const glow = ctx.createRadialGradient(c, c, 0, c, c, halo)
        glow.addColorStop(0, "#5CDDBD70")
        glow.addColorStop(1, "#00C5A167")
        ctx.fillStyle = glow
        ctx.fillRect(0, 0, width, height)
        ctx.fillStyle = pathIndex % 2 ? "#DDBD70" : "#C5A167"
        ctx.beginPath()
        ctx.arc(c, c, path[5], 0, 2 * Math.PI)
        ctx.fill()
      }
    }
  }
}
