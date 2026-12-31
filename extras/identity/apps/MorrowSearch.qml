import QtQuick
import qs.Commons

Rectangle {
  id: search
  required property string query
  property string placeholder: "Search apps…"
  property bool back: false
  color: "#141121"
  border.color: "#584C6D"
  radius: Style.space(5)
  Rectangle {
    visible: !search.back
    x: Style.space(12)
    y: Math.round((parent.height - 15 * scale) / 2)
    transformOrigin: Item.TopLeft
    scale: Style.fontScale
    width: 12; height: 12
    radius: 6
    color: "transparent"
    border.color: "#DBC1FF"
    border.width: 1.5
    Rectangle {
      x: 10; y: 9
      width: 7; height: 1.5
      transformOrigin: Item.Left
      rotation: 45
      color: "#DBC1FF"
    }
  }
  Text {
    anchors { left: parent.left; leftMargin: Style.space(39); right: hint.left; rightMargin: Style.space(6); verticalCenter: parent.verticalCenter }
    textFormat: Text.PlainText
    text: search.query || search.placeholder
    color: search.query ? "#EDE6F2" : "#C0B4D1"
    font.family: "Liberation Sans"
    font.pixelSize: Style.fontPx(15 / 12)
    elide: Text.ElideLeft
  }
  Rectangle {
    id: hint
    width: Style.space(37); height: Style.space(21)
    anchors { right: parent.right; rightMargin: Style.space(10); verticalCenter: parent.verticalCenter }
    radius: Style.space(4)
    color: "#2C253D"
    border.color: "#594E6E"
    Text {
      anchors.centerIn: parent
      textFormat: Text.PlainText
      text: "Esc"
      font.family: "monospace"
      font.pixelSize: Style.font.body
      color: "#C0B4D1"
    }
  }
}
