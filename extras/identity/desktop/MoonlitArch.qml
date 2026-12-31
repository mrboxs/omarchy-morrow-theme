pragma ComponentBehavior: Bound
import QtQuick

Item {
  id: arch
  property bool apps: false
  property string title: ""
  // BorderImage slice sizes are in source pixels. Keep the title and the
  // artwork in the same coordinates, including on short launcher panels.
  // Both frames have four transparent rows above the tip of the arch.
  readonly property int topInset: 4
  x: (parent.width - width) / 2
  y: (parent.height - height - topInset * scale) / 2
  width: parent.width / scale
  height: parent.height / scale + topInset

  // Stretch the two sides independently. A single nine-slice would
  // flatten the moon when a short screen needs a wider grid of labels.
  Repeater {
    model: 2
    Item {
      id: half
      required property int index
      readonly property int middle: arch.apps ? 323 : 191
      // On the wider app grid, stretch only the plain section between
      // the corner flourish and the gold star on each side of the moon.
      readonly property int outer: arch.apps ? 84 : 48
      readonly property int inner: middle + (arch.apps ? 181 : 84)
      x: index * width
      width: arch.width / 2
      height: arch.height
      clip: true
      BorderImage {
        source: arch.apps ? "apps.png" : "menu.png"
        x: half.index ? -half.middle : 0
        width: half.width + half.middle
        height: half.height
        border {
          top: 143; bottom: 54
          left: half.index ? half.inner : half.outer
          right: half.index ? half.outer : half.inner
        }
      }
    }
  }
  Text {
    y: 76; height: 42
    anchors.horizontalCenter: parent.horizontalCenter
    width: parent.width - 48
    textFormat: Text.PlainText
    text: arch.title
    horizontalAlignment: Text.AlignHCenter
    verticalAlignment: Text.AlignVCenter
    elide: Text.ElideRight
    color: "#FFF2D3"
    font.family: "Liberation Serif"
    font.italic: true
    font.letterSpacing: 0.45
    font.pixelSize: 30
  }
}
