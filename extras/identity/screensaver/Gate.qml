import QtQuick

Canvas {
  id: gate
  required property string artwork
  required property bool reducedMotion
  readonly property var lines: artwork.split("\n")
  readonly property int columns: Math.max(...lines.map(line => line.length))
  readonly property int size: Math.floor(Math.min(48, 0.75 * parent.height / (lines.length * 1.14),
                                                 0.9 * parent.width / (columns * 0.61)))
  readonly property bool compact: size < 8
  readonly property int px: compact ? Math.max(1, Math.min(18, Math.floor(parent.width / 26))) : size
  readonly property int pitch: Math.round(px * 1.14)
  // Limit the backing texture to the art, even on a 4K output.
  width: Math.min(parent.width, Math.ceil(columns * px * 0.66))
  height: Math.min(parent.height, (compact ? 2 : lines.length + 1) * pitch)
  property int frame: 0

  // Integer frames cap paint calls at 25 per second. No redraws during the hold.
  SequentialAnimation on frame {
    running: !gate.reducedMotion && !gate.compact && gate.visible
    loops: Animation.Infinite
    NumberAnimation { from: 0; to: 75; duration: 3000 }
    PauseAnimation { duration: 9000 }
  }
  onFrameChanged: requestPaint()
  onPaint: {
    const ctx = getContext("2d")
    ctx.reset()
    ctx.font = "bold " + px + "px 'JetBrainsMono Nerd Font', monospace"
    ctx.textBaseline = "middle"
    if (compact) {
      ctx.fillStyle = "#E0DBCB"
      ctx.textAlign = "center"
      ctx.fillText(lines[lines.length - 1].trim(), width / 2, height / 2)
      return
    }
    const span = ctx.measureText("M".repeat(columns)).width
    const left = Math.round((width - span) / 2)
    const top = Math.round((height - (lines.length - 1) * pitch) / 2)
    const bottom = top + (lines.length - 2) * pitch
    const start = frame / 75 * 1.30 - 0.27
    const end = start + 0.24
    const glint = ctx.createLinearGradient(left + span * start, bottom + (top - bottom) * start,
                                           left + span * end, bottom + (top - bottom) * end)
    glint.addColorStop(0, "#C5A167")
    glint.addColorStop(0.31, "#DDBD70")
    glint.addColorStop(0.5, "#F4EBD6")
    glint.addColorStop(0.69, "#DDBD70")
    glint.addColorStop(1, "#C5A167")
    ctx.fillStyle = glint
    for (let i = 0; i < lines.length - 1; i++)
      ctx.fillText(lines[i], left, top + i * pitch)
    ctx.fillStyle = "#E0DBCB"
    ctx.fillText(lines[lines.length - 1], left, top + (lines.length - 1) * pitch)
  }
}
