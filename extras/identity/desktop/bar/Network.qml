import QtQuick
import qs.Commons

Watch {
  id: root
  moduleName: "morrow.network"
  nativeSource: Qt.resolvedUrl("../hancore.shibumi.network/BarWidget.qml")
  implicitWidth: 99
  readonly property string mode: nativeWidget?.mode ?? "none"
  glyph: mode === "ethernet" ? "󰈀" : mode === "wifi" ? "" : "󰖪"
  tip: nativeWidget?.tooltipText ?? "Network"
  onClicked: button => {
    if (button === Qt.RightButton) nativeWidget?.openAndScan()
    else nativeWidget?.toggle()
  }
  NightLabel {
    x: 7; height: parent.height
    text: root.glyph; font.family: Style.font.family
    color: root.mode === "none" ? root.rose : root.lavender
  }
  Rectangle { x: 30; anchors.verticalCenter: parent.verticalCenter; width: 1; height: 13; color: "#594966" }
  NightLabel {
    x: 36; width: 58; height: parent.height; horizontalAlignment: Text.AlignHCenter
    text: {
      if (root.mode === "none") return "Offline"
      const rate = (root.nativeWidget.downloadRate + root.nativeWidget.uploadRate) / 1024
      return "↑↓ " + (rate < 1024 ? Math.round(rate) + "K" : (rate / 1024).toFixed(1) + "M")
    }
    font.family: Style.font.family; font.pixelSize: 12
  }
}
