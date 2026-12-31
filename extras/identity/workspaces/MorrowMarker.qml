pragma ComponentBehavior: Bound
import QtQuick
import "../hancore.shibumi.state/lib/presentation" as Presentation

Item {
  id: marker
  required property var cellItem
  required property MorrowLabels labels
  readonly property bool selected: cellItem.focused
  readonly property color ivory: "#EDE6F2"
  readonly property color lavender: "#C0B4D1"
  readonly property bool attention: !selected
    && (cellItem.workspaceInfo.urgent === true || !!labels.alerts[cellItem.modelData])
  readonly property color ink: selected ? labels.gold : attention ? labels.alert
    : cellItem.tintColor(cellItem.occupied ? ivory : lavender)

  Rectangle {
    anchors.fill: parent
    visible: marker.selected
    color: marker.labels.gold
    opacity: 0.15
    radius: 4
  }

  Presentation.IconText {
    barText: true
    wholeInk: true
    anchors.centerIn: parent
    textFormat: Text.PlainText
    text: marker.labels.caption(marker.cellItem.modelData, marker.labels.useRoman)
    font.family: marker.labels.metrics.font.family
    font.pixelSize: marker.labels.metrics.font.pixelSize
    font.weight: marker.selected ? Font.Bold : Font.Normal
    color: marker.ink
    renderType: Text.NativeRendering
  }

  Rectangle {
    visible: marker.selected
    anchors.bottom: parent.bottom
    anchors.horizontalCenter: parent.horizontalCenter
    width: parent.width - 8
    height: 2
    color: marker.labels.gold
  }

  Row {
    visible: marker.attention
    anchors.bottom: parent.bottom
    anchors.horizontalCenter: parent.horizontalCenter
    spacing: 2
    Repeater {
      model: 3
      Rectangle { width: 2; height: 2; radius: 1; color: marker.labels.alert }
    }
  }
}
