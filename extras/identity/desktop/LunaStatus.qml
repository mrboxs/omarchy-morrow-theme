import QtQuick
import Quickshell.Io
import qs.Commons

Item {
  id: card
  required property var osd
  readonly property string mediaAction: {
    const match = /^(?:media|player)(?:-(play|pause|next|previous|source))?$/.exec(osd.iconKey)
    return match ? match[1] || "playPause" : ""
  }
  readonly property string device: osd.iconKey === "touchpad" ? "Touchpad"
    : /^(touch|touchscreen)$/.test(osd.iconKey) ? "Touchscreen" : ""
  readonly property bool supported: mediaAction !== "" || device !== ""
  readonly property string message: supported ? osd.message.replace(/\s+/g, " ").trim() : ""
  readonly property string label: mediaAction ? I18n.t("media." + mediaAction) : message || device
  readonly property bool hasDetail: mediaAction !== "" && message !== "" && message !== label

  // The toggle sends a translated CLI message and the same icon for both states.
  FileView {
    id: cli
    path: I18n.omarchyPath + "/default/i18n/" + I18n.language + "/cli.json"
    preload: false
    blockAllReads: true
    printErrors: false
  }
  readonly property bool deviceOff: {
    if (!device) return false
    const disabled = I18n.parseCatalog(cli.text())["input." + device.toLowerCase() + "Disabled"]
    return osd.message === disabled || /^(off|disabled)$/i.test(message)
  }

  width: Math.min(512, Math.max(hasDetail ? 420 : 228, Math.ceil(heading.implicitWidth) + 104))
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
      text: card.supported ? card.osd.icon : ""
      transform: Scale {
        origin.x: glyph.width / 2
        xScale: I18n.rightToLeft && (card.mediaAction === "next" || card.mediaAction === "previous") ? -1 : 1
      }
      font.family: Style.font.family
      font.pixelSize: 24
      color: card.deviceOff ? "#FFB1BF" : "#FFE2A7"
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
      elide: Text.ElideMiddle
      font.family: "Liberation Serif"
      font.pixelSize: 22
      font.italic: true
      color: card.deviceOff ? "#FFB1BF" : "#FFF0D3"
    }
    Text {
      visible: card.hasDetail
      width: parent.width
      textFormat: Text.PlainText
      text: card.message
      horizontalAlignment: Text.AlignLeft
      elide: Text.ElideMiddle
      font.family: "Liberation Sans"
      font.pixelSize: 16
      color: "#FFE2A7"
    }
  }
}
