import QtQuick
import qs.Commons

Watch {
  id: root
  moduleName: "morrow.brightness"
  nativeSource: Qt.resolvedUrl("../hancore.shibumi.brightness/BarWidget.qml")
  implicitWidth: 72
  readonly property bool available: !!nativeWidget?.brightnessAvailable
  glyph: available ? "" : "󰍹"
  tip: nativeWidget?.tooltipText ?? "Display"
  onClicked: nativeWidget?.toggle()
  onScrolled: step => { if (available) nativeWidget.adjustBrightness(5 * step) }
  NightLabel {
    x: 8; height: parent.height
    text: root.glyph; font.family: Style.font.family; color: root.gold; font.pixelSize: 16
  }
  NightLabel {
    x: 27; width: 41; height: parent.height; horizontalAlignment: Text.AlignHCenter
    font.family: Style.font.family; font.pixelSize: 13
    text: root.available ? root.nativeWidget.percent + "%" : "—"
  }
}
