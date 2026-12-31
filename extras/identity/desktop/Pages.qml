pragma ComponentBehavior: Bound
import QtQuick

Row {
  id: pages
  required property int current
  required property int count
  signal step(int direction)
  spacing: 5
  anchors.horizontalCenter: parent.horizontalCenter
  anchors.bottom: parent.bottom
  transformOrigin: Item.Bottom
  anchors.bottomMargin: 12 * scale
  component Arrow: Text {
    required property int direction
    textFormat: Text.PlainText
    text: direction < 0 ? "‹" : "›"
    font.pixelSize: 20
    width: 32; height: 32
    horizontalAlignment: Text.AlignHCenter
    verticalAlignment: Text.AlignVCenter
    color: hit.containsMouse ? "#FFE2A7" : "#DBC1FF"
    MouseArea {
      id: hit
      anchors.fill: parent
      hoverEnabled: true
      onClicked: pages.step(parent.direction)
    }
  }
  Arrow { direction: -1; visible: pages.count > 1 }
  Repeater {
    model: Math.min(11, pages.count)
    Item {
      required property int index
      readonly property int page: index + Math.max(0, Math.min(pages.current - 5, pages.count - 11))
      width: 12; height: 32
      Rectangle {
        anchors.centerIn: parent
        width: parent.page === pages.current ? 7 : 5
        height: width
        rotation: 45
        radius: parent.page === pages.current ? 0 : 3
        color: parent.page === pages.current ? "#FFE2A7" : "#77688F"
      }
      MouseArea { anchors.fill: parent; onClicked: pages.step(parent.page - pages.current) }
    }
  }
  Arrow { direction: 1; visible: pages.count > 1 }
}
