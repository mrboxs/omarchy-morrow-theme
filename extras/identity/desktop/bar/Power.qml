import QtQuick
import Quickshell
import qs.Commons

Watch {
  id: root
  moduleName: "morrow.power"
  implicitWidth: 43
  glyph: "⏻"
  tip: "System"
  onClicked: Quickshell.execDetached(["omarchy-menu", "toggle", "system"])
  NightLabel {
    anchors.centerIn: parent
    font.family: Style.font.family
    text: root.glyph
    font.pixelSize: 17
    color: root.gold
  }
}
