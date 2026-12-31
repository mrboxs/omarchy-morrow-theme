import QtQuick
import qs.Commons

Item {
  id: card
  required property var osd
  readonly property string kind: osd.iconKey
  readonly property bool mic: /^(mic|microphone)(-off|-muted)?$/.test(kind)
  readonly property bool muted: /(-off|mute|muted)$/.test(kind) && (mic || osd.value > 0)
  readonly property string art: mic ? (muted ? "micOff" : "micOn")
    : kind === "keyboard" ? "keyboard" : /^(brightness|display)$/.test(kind) ? "brightness"
    : muted ? "mute" : osd.icon === "󰋋" ? "headphones" : "volume"
  readonly property string title: ({ micOn: "Mic on", micOff: "Mic muted", keyboard: "Keyboard",
    brightness: "Brightness", mute: "Muted", headphones: "Headphones", volume: "Volume" })[art]
  width: mic ? 228 : 362
  height: mic ? 70 : 78
  // The label, level and star all share the coordinates of the artwork.
  transformOrigin: Item.Bottom
  scale: Math.min(Style.fontScale, Math.max(1, parent.width - 16) / width)
  Image { anchors.fill: parent; source: card.art + ".png" }
  Text {
    x: 78; y: card.mic ? 24 : 18
    textFormat: Text.PlainText
    text: card.title
    font.family: "Liberation Serif"
    font.pixelSize: 22
    font.italic: true
    color: card.muted ? "#FFB1BF" : "#FFF0D3"
  }
  Text {
    visible: !card.mic
    anchors.right: parent.right
    anchors.rightMargin: 30
    y: 22
    textFormat: Text.PlainText
    text: card.osd.message
    width: 114
    horizontalAlignment: Text.AlignRight
    elide: Text.ElideRight
    font.family: "monospace"
    font.pixelSize: 15
    font.bold: true
    color: card.muted ? "#FFB1BF" : "#FFE2A7"
  }
  LunaLevel {
    visible: !card.mic
    x: 79; y: 44.5; width: 252
    ticks: true
    muted: card.muted
    level: card.osd.value / Math.max(1, card.osd.maxValue)
    animate: card.osd.opened
  }
}
