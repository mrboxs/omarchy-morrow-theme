import QtQuick
import qs.Commons

Item {
  id: card
  required property var osd
  readonly property string action: {
    const match = /^(?:media|player)(?:-(play|pause|next|previous|source))?$/.exec(osd.iconKey)
    return match ? match[1] || "playPause" : ""
  }
  readonly property string label: action ? I18n.t("media." + action) : ""
  // Omarchy sends track details, the player name or just the action.
  readonly property string detail: action ? osd.message.replace(/\s+/g, " ").trim() : ""
  readonly property bool hasDetail: detail !== "" && detail !== label

  width: Math.max(hasDetail ? 420 : 228, Math.ceil(heading.implicitWidth) + 104)
  height: hasDetail ? 82 : 70
  transformOrigin: Item.Bottom
  scale: Math.min(Style.fontScale, Math.max(1, parent.width - 16) / width)

  BorderImage {
    anchors.fill: parent
    source: "toast.png"
    border { left: 36; right: 36; top: 23; bottom: 26 }
  }
  Image {
    anchors.left: parent.left
    anchors.leftMargin: 14
    anchors.verticalCenter: parent.verticalCenter
    anchors.verticalCenterOffset: 5
    source: "medal.png"
    Text {
      id: glyph
      anchors.centerIn: parent
      textFormat: Text.PlainText
      text: card.action ? card.osd.icon : ""
      transform: Scale {
        origin.x: glyph.width / 2
        xScale: I18n.rightToLeft && (card.action === "next" || card.action === "previous") ? -1 : 1
      }
      font.family: Style.font.family
      font.pixelSize: 24
      color: "#FFE2A7"
    }
  }
  Column {
    anchors.left: parent.left
    anchors.leftMargin: 78
    anchors.right: parent.right
    anchors.rightMargin: 26
    anchors.verticalCenter: parent.verticalCenter
    anchors.verticalCenterOffset: 5
    Text {
      id: heading
      width: parent.width
      textFormat: Text.PlainText
      text: card.label
      horizontalAlignment: Text.AlignLeft
      font.family: "Liberation Serif"
      font.pixelSize: 22
      font.italic: true
      color: "#FFF0D3"
    }
    Text {
      visible: card.hasDetail
      width: parent.width
      textFormat: Text.PlainText
      text: card.detail
      horizontalAlignment: Text.AlignLeft
      elide: Text.ElideMiddle
      font.family: "Liberation Sans"
      font.pixelSize: 16
      color: "#FFE2A7"
    }
  }
}
