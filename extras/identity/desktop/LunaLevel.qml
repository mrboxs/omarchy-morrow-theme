import QtQuick
import QtQuick.Shapes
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
    anchors.alignWhenCentered: false
    color: "#554863"
    border.width: track.ticks ? 1 : 0
    border.color: "#110E1C"
  }
  Rectangle {
    id: fill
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
  // Center the star on the animated fill endpoint, independent of font metrics.
  Shape {
    x: fill.width - width / 2
    anchors.verticalCenter: fill.verticalCenter
    width: 16; height: 16
    preferredRendererType: Shape.CurveRenderer
    ShapePath {
      fillColor: track.muted ? "#FFB1BF" : "#FFE2A7"
      strokeColor: "#392B47"
      strokeWidth: 1
      joinStyle: ShapePath.RoundJoin
      PathSvg { path: "M8 1 Q9.5 6.5 15 8 Q9.5 9.5 8 15 Q6.5 9.5 1 8 Q6.5 6.5 8 1 Z" }
    }
  }
}
