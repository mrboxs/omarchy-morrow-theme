import QtQuick
import Quickshell
import qs.Commons

Watch {
  id: root
  moduleName: "morrow.clock"
  implicitWidth: 200
  SystemClock { id: clock; precision: SystemClock.Minutes }
  tip: clock.date.toLocaleDateString(Qt.locale("en_GB"), "dddd, d MMMM yyyy")
  glyph: ""
  popup: CalendarCard { today: clock.date }
  NightLabel { x: 10; height: parent.height; text: "☾"; color: root.gold; font.pixelSize: 19 }
  NightLabel {
    x: 36; height: parent.height; text: Qt.formatTime(clock.date, "HH:mm")
    font.family: Style.font.family; font.pixelSize: 14; font.bold: true; color: root.gold
  }
  Rectangle { x: 92; anchors.verticalCenter: parent.verticalCenter; width: 4; height: 4; rotation: 45; color: root.lavender }
  NightLabel {
    x: 107; height: parent.height
    text: clock.date.toLocaleDateString(Qt.locale("en_GB"), "ddd dd MMM")
    font.family: Style.font.family; font.pixelSize: 13
  }
}
