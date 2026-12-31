pragma ComponentBehavior: Bound
import QtQuick
import Quickshell
import qs.Commons

// Hall and all clock coordinates share the same 1920 x 1080 stage.
// Cropping only the sides keeps the moon on its axis at 16:10 as well.
Item {
  id: dial
  property real clockOpacity: 1
  readonly property real unit: height / 1080
  LayoutMirroring.enabled: false
  LayoutMirroring.childrenInherit: true
  clip: true

  SystemClock { id: clock; precision: SystemClock.Minutes }
  Image {
    anchors.fill: parent
    source: "hall.png"
    fillMode: Image.PreserveAspectCrop
    horizontalAlignment: Image.AlignHCenter
  }
  Item {
    anchors.centerIn: parent
    width: 1920
    height: 1080
    scale: dial.unit
    opacity: dial.clockOpacity
    Item {
      x: 970
      y: 296
      // Scale about the moon, leaving the painted hall and couple in place.
      transformOrigin: Item.TopLeft
      scale: Style.fontScale
      Repeater {
        model: 2
        Text {
          required property int index
          x: index === 0 ? -width - 37 : 37
          y: -height / 2 - 5
          textFormat: Text.PlainText
          text: Qt.formatTime(clock.date, index === 0 ? "HH" : "mm")
          color: "#FFF7E9"
          font.family: "Liberation Serif"
          font.pixelSize: 158
          font.letterSpacing: -4
          style: Text.Raised
          styleColor: "#8B151026"
        }
      }
      Image {
        x: -20; y: -64; width: 40; height: 128
        source: "point.svg"
        sourceSize: Qt.size(80, 256)
      }
      Text {
        x: -width / 2 + 2
        y: 101 - height / 2
        textFormat: Text.PlainText
        text: clock.date.toLocaleDateString(Qt.locale("en_GB"), "dddd, d MMMM").toUpperCase()
        color: "#FFF7E9"
        font.family: "Liberation Sans"
        font.pixelSize: 19
        font.weight: Font.DemiBold
        font.letterSpacing: 4.3
        style: Text.Raised
        styleColor: "#9F171224"
      }
    }
  }
}
