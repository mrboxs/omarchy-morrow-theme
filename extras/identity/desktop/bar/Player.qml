pragma ComponentBehavior: Bound
import QtQuick
import qs.Commons
import "../hancore.shibumi.state/runtime" as Suite

Watch {
  id: root
  moduleName: "morrow.player"
  readonly property var media: Suite.Runtime.firstPartyServiceFor("omarchy.media")
  readonly property var player: media?.activePlayer
  readonly property string title: player?.trackTitle || ""
  readonly property string artist: player?.trackArtist || ""
  readonly property bool playing: !!player?.isPlaying
  implicitWidth: wide ? 344 : 183
  tip: [title, artist].filter(Boolean).join(" · ") || "No media"
  glyph: "♫"
  Repeater {
    model: ["previous", "playPause", "next"]
    NightLabel {
      required property string modelData
      required property int index
      x: 4 + index * 22; width: 22; height: parent.height
      text: index === 0 ? "" : index === 2 ? "" : root.playing ? "" : ""
      font.family: Style.font.family
      font.pixelSize: 12
      horizontalAlignment: Text.AlignHCenter
      color: index === 1 || hit.containsMouse ? root.gold : root.lavender
      MouseArea {
        id: hit
        anchors.fill: parent
        hoverEnabled: true
        onClicked: root.media?.runAction(parent.modelData, false)
      }
    }
  }
  Rectangle { x: 75; anchors.verticalCenter: parent.verticalCenter; width: 1; height: 13; color: "#594966" }
  NightLabel {
    x: 86; width: parent.width - x - 34; height: parent.height
    text: root.wide ? root.tip : (root.title || root.artist || "No media")
    color: root.player ? root.pearl : "#C0B4D1"
    font.family: Style.font.family
    font.pixelSize: 13
  }
  Row {
    x: parent.width - 27; height: parent.height; spacing: 2
    Repeater {
      model: [5,10,7,13,6]
      Rectangle {
        required property int index
        required property int modelData
        width: 2; height: root.playing ? modelData : 2; radius: 1
        anchors.verticalCenter: parent.verticalCenter
        color: index % 2 ? root.gold : root.pearl
      }
    }
  }
}
