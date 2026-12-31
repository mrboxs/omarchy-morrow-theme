import QtQuick
import qs.Commons

// Both Moonlit Arch surfaces sit between the top bar and the dock. Keep
// space for the list on short screens before growing the decoration.
QtObject {
  required property real screenHeight
  readonly property int top: Style.bar.sizeHorizontal + 4
  readonly property int bottom: Style.space(58)
  // At 1080p the entire frame fits at 20px. On shorter screens give
  // the text priority and grow the frame more slowly above the 12px base.
  readonly property real growth: Math.max(0.25, Math.min(1, (screenHeight - 640) / (1080 - 640)))
  readonly property real artScale: Style.fontScale <= 1 ? Style.fontScale : 1 + (Style.fontScale - 1) * growth
  readonly property int crown: Math.round(148 * artScale)
  readonly property int searchHeight: Math.max(Math.round(39 * artScale),
                                               Style.font.heading + Style.space(11))

  function position(cardHeight) {
    const centered = Math.round((screenHeight - cardHeight) / 2) + (screenHeight <= 800 ? 28 : 4)
    return Math.max(top, Math.min(screenHeight - bottom - cardHeight, centered))
  }
}
