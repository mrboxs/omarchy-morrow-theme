import QtQuick
import qs.Commons

Item {
  id: track
  property real level: 0
  property bool muted: false
  property bool ticks: false
  property bool animate: false
  readonly property real fraction: Math.max(0, Math.min(1, level))
  property real displayed: fraction
  Behavior on displayed {
    enabled: track.animate
    NumberAnimation { duration: Style.duration(140); easing.type: Easing.OutCubic }
  }
  height: 20
  Rectangle {
    width: parent.width
    height: track.ticks ? 7 : 4
    radius: 3
    anchors.verticalCenter: parent.verticalCenter
    color: "#554863"
    border.width: track.ticks ? 1 : 0
    border.color: "#110E1C"
  }
  Rectangle {
    anchors.verticalCenter: parent.verticalCenter
    width: parent.width * track.displayed
    height: 4
    radius: 2
    gradient: Gradient {
      orientation: Gradient.Horizontal
      GradientStop { position: 0; color: track.muted ? "#A66D97" : "#BF9BFF" }
      GradientStop { position: 1; color: track.muted ? "#FFB1BF" : "#FFE2A7" }
    }
  }
  Repeater {
    model: track.ticks ? 5 : 0
    Rectangle {
      required property int index
      x: track.width * index / 4 - 1
      anchors.verticalCenter: parent.verticalCenter
      width: 2; height: 2; rotation: 45
      color: "#EDE6F2"
    }
  }
  Text {
    x: track.width * track.displayed - width / 2
    anchors.verticalCenter: parent.verticalCenter
    textFormat: Text.PlainText
    text: "✦"
    font.pixelSize: track.ticks ? 18 : 16
    color: track.muted ? "#FFB1BF" : "#FFE2A7"
    style: Text.Outline
    styleColor: "#392B47"
  }
}
