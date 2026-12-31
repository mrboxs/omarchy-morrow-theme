pragma ComponentBehavior: Bound
import QtQuick

BorderImage {
  id: calendar
  required property date today
  property date selected: today
  readonly property int year: selected.getFullYear()
  readonly property int month: selected.getMonth()
  readonly property int offset: (new Date(year, month, 1).getDay() + 6) % 7
  readonly property int days: new Date(year, month + 1, 0).getDate()
  function move(delta) {
    selected = new Date(year, month + delta, Math.min(selected.getDate(), new Date(year, month + delta + 1, 0).getDate()))
  }
  function shift(days) { selected = new Date(year, month, selected.getDate() + days) }
  width: 318
  height: offset + days > 35 ? 307 : 276
  source: "calendar.png"
  border { top: 70; bottom: 34; left: 24; right: 24 }
  focus: true
  Keys.onLeftPressed: shift(-1)
  Keys.onRightPressed: shift(1)
  Keys.onUpPressed: shift(-7)
  Keys.onDownPressed: shift(7)
  Keys.onPressed: event => {
    if (event.key === Qt.Key_PageUp) move(-1)
    else if (event.key === Qt.Key_PageDown) move(1)
    else if (event.key === Qt.Key_Home) selected = today
    else return
    event.accepted = true
  }
  NightLabel {
    anchors.horizontalCenter: parent.horizontalCenter
    y: 26; height: 32
    text: calendar.selected.toLocaleDateString(Qt.locale("en_GB"), "MMMM yyyy")
    font.family: "Liberation Serif"; font.pixelSize: 24; font.italic: true; color: "#FFF1D0"
  }
  Repeater {
    model: [-1, 1]
    Rectangle {
      id: arrow
      required property int modelData
      x: modelData < 0 ? 24 : 270; y: 30
      width: 24; height: 24; radius: 12
      color: button.containsMouse ? "#403354" : "transparent"
      border.color: button.containsMouse ? "#BF9BFF" : "#77688F"
      NightLabel { anchors.centerIn: parent; text: arrow.modelData < 0 ? "‹" : "›"; font.pixelSize: 20; color: "#FFE2A7" }
      MouseArea {
        id: button
        anchors.fill: parent
        hoverEnabled: true
        onClicked: calendar.move(arrow.modelData)
      }
      Moonrise {
        target: arrow; hovered: button.containsMouse; hint: true
        glyph: arrow.modelData < 0 ? "‹" : "›"
        label: arrow.modelData < 0 ? "Previous month" : "Next month"
      }
    }
  }
  Repeater {
    model: ["MO","TU","WE","TH","FR","SA","SU"]
    NightLabel {
      required property int index
      required property string modelData
      x: 24 + index * 38.5; y: 73; width: 39; height: 20
      text: modelData; horizontalAlignment: Text.AlignHCenter
      font.bold: true; font.pixelSize: 11; color: index >= 5 ? "#FFE2A7" : "#C0B4D1"
    }
  }
  Repeater {
    model: calendar.days
    Rectangle {
      id: day
      required property int index
      readonly property int slot: index + calendar.offset
      readonly property bool chosen: index + 1 === calendar.selected.getDate()
      x: 30 + slot % 7 * 38.5; y: 98 + Math.floor(slot / 7) * 31
      width: 27; height: 27; radius: 14
      color: chosen ? "#FFE2A7" : hover.containsMouse ? "#453459" : "transparent"
      border.color: "#BF9BFF"
      border.width: chosen ? 2 : hover.containsMouse ? 1 : 0
      NightLabel {
        anchors.centerIn: parent; text: String(day.index + 1)
        font.bold: day.chosen; color: day.chosen ? "#1F1A2F" : day.slot % 7 >= 5 ? "#FFE2A7" : "#EDE6F2"
      }
      MouseArea {
        id: hover
        anchors.fill: parent
        hoverEnabled: true
        onClicked: calendar.selected = new Date(calendar.year, calendar.month, day.index + 1)
      }
    }
  }
}
