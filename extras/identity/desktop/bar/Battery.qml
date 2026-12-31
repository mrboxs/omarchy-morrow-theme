pragma ComponentBehavior: Bound
import QtQuick
import Quickshell
import qs.Commons
import "../hancore.shibumi.state/runtime" as Suite

Watch {
  id: root
  moduleName: "morrow.battery"
  readonly property var power: Suite.Runtime.serviceFor("hancore.shibumi.power-state")
  readonly property bool battery: !!power?.hasBattery
  readonly property int percent: battery ? power.percent : 0
  readonly property bool low: battery && power.discharging && percent <= 15
  readonly property color ink: low ? rose : gold
  readonly property string level: battery ? percent + "%" : "AC"
  readonly property string status: battery ? power.batteryStatus : "On AC power"
  implicitWidth: 80
  glyph: battery ? "" : ""
  tip: battery ? [status, level, power.timeText].filter(Boolean).join(" · ") : status
  NightLabel {
    x: 9; height: parent.height; font.family: Style.font.family; font.pixelSize: 15
    text: root.battery ? root.power.charging ? "" : ["","","","",""][Math.round(root.percent / 25)] : ""
    color: root.ink
  }
  NightLabel {
    x: 31; width: 41; height: parent.height; horizontalAlignment: Text.AlignHCenter
    text: root.level; font.family: Style.font.family; font.pixelSize: 13
    color: root.low ? root.rose : root.pearl
  }
  popup: Image {
    id: panel
    width: 330; height: 248
    source: "battery.png"
    focus: true
    readonly property var service: root.power
    property var lease: null
    Component.onCompleted: if (service && root.battery && service.acquireBatteryDetails() !== false) lease = service
    Component.onDestruction: if (lease) lease.releaseBatteryDetails()
    function openMonitor() {
      Quickshell.execDetached(["omarchy-launch-tui", "btop"])
      root.close()
    }
    Keys.onReturnPressed: openMonitor()
    NightLabel {
      y: 26; height: 32; anchors.horizontalCenter: parent.horizontalCenter
      text: "Battery"; font.family: "Liberation Serif"; font.italic: true; font.pixelSize: 24; color: "#FFF1D0"
    }
    NightLabel { x: 28; y: 30; height: 24; text: root.glyph; font.family: Style.font.family; color: root.ink }
    NightLabel { anchors.right: parent.right; anchors.rightMargin: 24; y: 30; height: 24; text: root.level; color: root.ink }
    Canvas {
      id: ring
      x: 28; y: 86; width: 76; height: 76
      property int percent: root.percent
      property color ink: root.ink
      onPercentChanged: requestPaint()
      onInkChanged: requestPaint()
      onPaint: {
        const c = getContext("2d")
        c.reset()
        c.lineWidth = 4
        for (const fill of [false,true]) {
          c.beginPath()
          c.strokeStyle = fill ? ink : "#564664"
          c.arc(38,38,33,-Math.PI/2,Math.PI * (fill ? percent / 50 - .5 : 1.5))
          c.stroke()
        }
      }
      NightLabel { anchors.centerIn: parent; text: root.level; font.bold: true; font.pixelSize: 16 }
    }
    NightLabel { x: 6; width: 120; y: 164; text: root.status; font.pixelSize: 12; horizontalAlignment: Text.AlignHCenter }
    Repeater {
      model: [["Time left", root.power?.timeText], ["Power draw", root.power?.changeRate > 0 ? root.power.changeRate.toFixed(1) + " W" : ""],
              ["Health", root.power?.batteryHealthText || (root.power?.healthSupported ? root.power.healthPercent + "%" : "")],
              ["Cycles", root.power?.batteryInfo?.["cycle-count"] || root.power?.batteryInfo?.cycles]]
      Item {
        required property int index
        required property var modelData
        x: 125; y: 83 + index * 22; width: 179; height: 20
        NightLabel { text: parent.modelData[0]; color: "#C0B4D1"; font.pixelSize: 13 }
        NightLabel {
          anchors.right: parent.right
          text: String(parent.modelData[1] || "—")
          color: parent.index === 0 ? root.gold : root.pearl
          font.pixelSize: 13
        }
      }
    }
    Rectangle {
      id: button
      x: 24; y: 192; width: 282; height: 30; radius: 4
      color: click.containsMouse ? "#3A2D50" : "#30273F"
      border.color: click.containsMouse ? root.lavender : "#B69572"
      NightLabel { anchors.centerIn: parent; text: "Open btop"; font.bold: true; color: root.gold }
      MouseArea { id: click; anchors.fill: parent; hoverEnabled: true; onClicked: panel.openMonitor() }
      Moonrise { target: button; hovered: click.containsMouse; hint: true; label: "Open btop"; glyph: "" }
    }
  }
}
