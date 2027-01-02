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
  readonly property var session: {
    if (/^(reboot|restart)$/.test(osd.iconKey))
      return { key: "system.rebooting", fallback: "Rebooting", color: "#FFE2A7" }
    if (/^(shutdown|power|poweroff)$/.test(osd.iconKey))
      return { key: "system.shuttingDown", fallback: "Shutting down", color: "#FFB1BF" }
    if (/^(logout|sign-out|leave)$/.test(osd.iconKey))
      return { key: "system.loggingOut", fallback: "Logging out", color: "#DBC1FF" }
    return null
  }
  // Omarchy supplies a speaker when the icon is omitted and echoes unknown
  // icon names verbatim. Only put a single glyph inside the medal.
  readonly property string symbol: osd.iconKey ? osd.icon.replace(/\s+/g, " ").trim() : ""
  readonly property bool hasGlyph: /^.[\uFE0E\uFE0F]?$/u.test(symbol)
  readonly property string message: osd.message.replace(/\s+/g, " ").trim()
  readonly property string label: {
    if (mediaAction) return I18n.t("media." + mediaAction)
    // The reboot icon also carries the more specific reboot-to-firmware message.
    if (session && !message) return I18n.parseCatalog(cli.text())[session.key] || session.fallback
    return message || device || (hasGlyph ? "" : symbol)
  }
  readonly property bool hasDetail: mediaAction !== "" && message !== "" && message !== label
  readonly property bool progress: osd.hasProgress && !mediaAction && !device && !session
  readonly property bool iconOnly: !label && !progress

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
  readonly property color accent: session ? session.color : deviceOff ? "#FFB1BF" : "#FFE2A7"

  readonly property int minimumWidth: hasDetail ? 420 : progress ? 362 : 228
  width: iconOnly ? 144 : Math.min(512, Math.max(minimumWidth, Math.ceil(heading.implicitWidth) + 104))
  height: hasDetail ? 82 : progress ? 78 : 70
  transformOrigin: Item.Bottom
  scale: Math.min(Style.fontScale, Math.max(1, parent.width - 16) / width)

  BorderImage {
    anchors.fill: parent
    source: "toast.png"
    border { left: 36; right: 36; top: 23; bottom: 26 }
  }
  Image {
    anchors.left: parent.left
    anchors.leftMargin: card.iconOnly ? (card.width - width) / 2 : 14
    anchors.verticalCenter: parent.verticalCenter
    anchors.verticalCenterOffset: 5
    source: "medal.png"
    Text {
      id: glyph
      anchors.centerIn: parent
      textFormat: Text.PlainText
      text: card.hasGlyph ? card.symbol : "✦"
      transform: Scale {
        origin.x: glyph.width / 2
        xScale: I18n.rightToLeft && (card.mediaAction === "next" || card.mediaAction === "previous") ? -1 : 1
      }
      font.family: Style.font.family
      font.pixelSize: 24
      color: card.accent
    }
  }
  Column {
    visible: !card.iconOnly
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
      horizontalAlignment: card.progress ? Text.AlignHCenter : Text.AlignLeft
      elide: Text.ElideMiddle
      font.family: card.progress ? "monospace" : "Liberation Serif"
      font.pixelSize: card.progress ? 15 : 22
      font.bold: card.progress
      font.italic: !card.progress
      color: card.session || card.deviceOff || card.progress ? card.accent : "#FFF0D3"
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
    LunaLevel {
      visible: card.progress
      width: parent.width
      ticks: true
      level: card.osd.value / Math.max(1, card.osd.maxValue)
      animate: visible && card.osd.opened
      rotation: I18n.rightToLeft ? 180 : 0
    }
  }
}
