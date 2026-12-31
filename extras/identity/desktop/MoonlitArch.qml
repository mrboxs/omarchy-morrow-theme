import QtQuick

BorderImage {
  id: arch
  property bool apps: false
  property string title: ""
  anchors.fill: parent
  source: apps ? "apps.png" : "menu.png"
  border { top: 143; bottom: 54; left: 48; right: 48 }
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
