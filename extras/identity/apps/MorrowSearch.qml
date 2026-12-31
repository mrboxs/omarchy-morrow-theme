import QtQuick

Rectangle {
  id: search
  required property string query
  property string placeholder: "Search apps…"
  property bool back: false
  color: "#141121"
  border.color: "#584C6D"
  radius: 5
  Rectangle {
    visible: !search.back
    x: 12; y: 12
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
    anchors { left: parent.left; leftMargin: 39; right: hint.left; rightMargin: 6; verticalCenter: parent.verticalCenter }
    textFormat: Text.PlainText
    text: search.query || search.placeholder
    color: search.query ? "#EDE6F2" : "#C0B4D1"
    font.family: "Liberation Sans"
    font.pixelSize: 15
    elide: Text.ElideLeft
  }
  Rectangle {
    id: hint
    width: 37; height: 21
    anchors { right: parent.right; rightMargin: 10; verticalCenter: parent.verticalCenter }
    radius: 4
    color: "#2C253D"
    border.color: "#594E6E"
    Text {
      anchors.centerIn: parent
      textFormat: Text.PlainText
      text: "Esc"
      font.family: "monospace"
      font.pixelSize: 12
      color: "#C0B4D1"
    }
  }
}
