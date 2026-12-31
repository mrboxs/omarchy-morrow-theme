import QtQuick
import Quickshell

Watch {
  id: root
  moduleName: "morrow.crest"
  nativeSource: Qt.resolvedUrl("../hancore.shibumi.control-center/BarWidget.qml")
  implicitWidth: 32
  tip: "Omarchy Menu"
  glyph: "✦"
  onClicked: button => {
    if (button === Qt.RightButton) nativeWidget?.toggle()
    else if (button === Qt.MiddleButton) Quickshell.execDetached(["omarchy-shell", "omarchy.dock", "apps"])
    else Quickshell.execDetached(["omarchy-menu"])
  }
  Image {
    anchors.centerIn: parent
    width: 21; height: 21; source: "morrow-symbol.svg"
    sourceSize: Qt.size(42,42)
  }
}
