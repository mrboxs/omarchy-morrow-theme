import QtQuick
import Quickshell
import qs.Commons

// The anchor window owns the hint. No global pointer, no input region.
PopupWindow {
  id: tip
  required property Item target
  required property bool hovered
  property string label: ""
  property string glyph: ""
  property bool hint: false
  property bool timed: false
  onHoveredChanged: {
    timed = false
    if (hovered) delay.restart()
    else delay.stop()
  }
  Timer {
    id: delay
    interval: tip.hint ? 400 : 350
    onTriggered: tip.timed = tip.hovered
  }
  visible: timed && hovered && label !== "" && !!anchor.window
  color: "transparent"
  mask: Region {}
  implicitWidth: Math.min(380, Math.ceil(caption.implicitWidth) + 58)
  implicitHeight: 35
  anchor {
    window: tip.target.QsWindow.window
    adjustment: PopupAdjustment.Slide
    edges: Edges.Top | Edges.Left
    gravity: Edges.Bottom | Edges.Right
    rect.width: 1; rect.height: 1
    onAnchoring: {
      const window = tip.anchor.window
      if (!window) return
      const pos = window.contentItem.mapFromItem(tip.target, tip.target.width / 2, tip.target.height)
      const w = window.screen.width
      tip.anchor.rect.x = Math.max(6, Math.min(Math.round(pos.x - tip.implicitWidth / 2), w - tip.implicitWidth - 6))
      tip.anchor.rect.y = Math.round(pos.y + (tip.hint ? 5 : 12))
    }
  }
  Rectangle {
    anchors.fill: parent
    color: "#211B32"
    radius: 11
    border.color: "#9581B0"
    Rectangle {
      x: 6; y: 6
      width: 23; height: 23; radius: 9
      color: "#403355"
      Text {
        anchors.centerIn: parent
        textFormat: Text.PlainText
        text: tip.glyph
        font.family: Style.font.family
        font.pixelSize: 14
        color: "#DBC1FF"
      }
    }
    Text {
      id: caption
      x: 39
      width: parent.width - 50
      anchors.verticalCenter: parent.verticalCenter
      textFormat: Text.PlainText
      text: tip.label
      color: "#EDE6F2"
      font.family: "Liberation Sans"
      font.pixelSize: 14
      elide: Text.ElideRight
    }
  }
}
