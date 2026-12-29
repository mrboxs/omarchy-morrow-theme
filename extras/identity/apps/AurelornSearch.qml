import QtQuick
import qs.Commons
import qs.Commons as Commons

// The parent AppGrid keeps the keyboard, filtering, and drag handling.
Item {
  id: search

  required property string query
  required property int gap
  readonly property color gold: Commons.Color.accent
  readonly property int markSize: Math.max(6, Style.space(8))

  Item {
    id: lens
    width: Style.space(16)
    height: width
    anchors.left: parent.left
    anchors.verticalCenter: parent.verticalCenter
    Rectangle {
      width: Math.round(parent.width * 0.75)
      height: width
      radius: width / 2
      border.width: 1
      border.color: search.gold
      color: "transparent"
    }
    Rectangle {
      width: parent.width * 0.42
      height: 1
      x: parent.width * 0.62
      y: x
      transformOrigin: Item.Left
      rotation: 45
      color: search.gold
    }
  }

  Text {
    anchors.left: lens.right
    anchors.right: escapeHint.left
    anchors.margins: Style.spacing.md
    anchors.verticalCenter: parent.verticalCenter
    textFormat: Text.PlainText
    text: search.query || Commons.I18n.t("dock.searchApps")
    color: Commons.Color.menu.text
    opacity: search.query ? 1 : 0.75
    font.family: Style.font.menuFamily
    font.pixelSize: Style.font.heading
    elide: Text.ElideRight
  }

  Text {
    id: escapeHint
    anchors.right: parent.right
    anchors.verticalCenter: parent.verticalCenter
    textFormat: Text.PlainText
    text: "Esc"
    font.family: Style.font.family
    font.pixelSize: Style.font.body
    color: Commons.Color.muted
  }

  // Use the existing gap so no rows or hit targets move.
  Item {
    y: parent.height + Math.floor(search.gap / 3)
    width: parent.width
    height: 1
    Rectangle {
      anchors.left: parent.left
      anchors.right: diamond.left
      anchors.rightMargin: search.markSize
      height: 1
      color: search.gold
    }
    Rectangle {
      id: diamond
      anchors.centerIn: parent
      width: search.markSize
      height: width
      rotation: 45
      color: "transparent"
      border.width: 1
      border.color: search.gold
    }
    Rectangle {
      anchors.left: diamond.right
      anchors.leftMargin: search.markSize
      anchors.right: parent.right
      height: 1
      color: search.gold
    }
  }
}
