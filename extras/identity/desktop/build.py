"""Generate private, version-checked views over the installed Shell's models."""
import json
import os
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
SHELL = Path(os.environ.get("OMARCHY_PATH", "/usr/share/omarchy")) / "shell"


class View:
    def __init__(self, path):
        self.path = path
        self.text = path.read_text()

    def change(self, old, new):
        if self.text.count(old) != 1:
            raise SystemExit(f"Unsupported {self.path.name} layout near {old[:52]!r}")
        self.text = self.text.replace(old, new)

    def section(self, start, end, new):
        i = self.text.index(start)
        self.change(self.text[i:self.text.index(end, i + len(start))], new)

    def prop(self, key, value):
        line, = [line for line in self.text.splitlines() if line.startswith("  ") and
                 "property " in line and f" {key}: " in line]
        self.change(line, line.split(": ", 1)[0] + ": " + value)

    def save(self):
        self.path.write_text(self.text)


def assets(target, *names):
    for name in names:
        shutil.copy2(HERE / ("art" if name.endswith(".png") else "") / name, target)


def library(target):
    for name in ("AppSearch.js", "AppLibrary.qml"):
        shutil.copy2(SHELL / "services" / name, target)
    search = View(target / "AppSearch.js")
    search.change("if (haystack.indexOf(term) >= 0) return true",
                  'if (wordText(haystack).split(/\\s+/).some(word => word.startsWith(term))) return true')
    search.save()


def apps(target):
    assets(target, "apps.png", "ArchLayout.qml", "MoonlitArch.qml", "Pages.qml")
    library(target)
    grid = View(target / "AppGrid.qml")
    # Reserve two measured lines for every name. The icons take the space
    # left in each cell so the last row stays reachable at larger text sizes.
    grid.change("  readonly property int maxColumns:", """  ArchLayout { id: arch; screenHeight: panel.height }
  readonly property int footerHeight: Math.round(40 * arch.artScale)
  readonly property bool compactCells: cellHeight < labelHeight + Style.space(70)
  readonly property int labelGap: compactCells ? Style.space(2) : Style.spacing.md
  readonly property int maxColumns:""")
    for key, value in dict(maxColumns="5", visibleRows="3", columns="maxColumns",
                           cellWidth="Math.max(1, Math.min(Style.space(117), Math.floor((cardWidth - inset * 2) / columns)))",
                           cellHeight="Math.max(1, Math.floor((cardHeight - arch.crown - footerHeight - headerHeight - headerSpacing) / visibleRows))",
                           iconSize="Math.max(1, Math.min(Style.space(54), cellHeight - labelHeight - cellPadding - labelGap))",
                           cellPadding="Math.round((compactCells ? 5 : 10) * arch.artScale)",
                           contentMargin="Style.space(28)", borderWidth="0",
                           headerHeight="arch.searchHeight", headerSpacing="Math.round(13 * arch.artScale)",
                           screenMargin="Style.space(16)",
                           cardHeight="Math.min(panel.height - arch.top - arch.bottom, Style.space(570))",
                           cardWidth="Math.min(panel.width - screenMargin * 2, Style.space(646))").items():
        grid.prop(key, value)
    grid.change("    grid.positionViewAtIndex(root.selectedIndex, GridView.Contain)", """  }

  readonly property int perPage: columns * visibleRows
  readonly property int page: Math.floor(selectedIndex / perPage)
  readonly property int first: page * perPage
  function turn(delta) {
    select(delta * perPage)""")
    grid.change("          } else if (event.key === Qt.Key_Up) {", """          } else if (event.key === Qt.Key_PageUp || event.key === Qt.Key_PageDown) {
            root.turn(event.key === Qt.Key_PageUp ? -1 : 1)
          } else if (event.key === Qt.Key_Up) {""")
    grid.section("      anchors.centerIn: parent\n      radius: Style.cornerRadius",
                 "      opacity: root.dragging", """      x: Math.max(8, Math.round(parent.width * 0.286 - width / 2))
      y: arch.position(height)
      color: "transparent"
      topPadding: arch.crown
      bottomPadding: root.footerHeight
      MoonlitArch { scale: arch.artScale; apps: true; title: "Applications" }
      Pages {
        scale: arch.artScale
        current: root.page
        count: Math.ceil(root.apps.length / root.perPage)
        onStep: delta => root.turn(delta)
      }
""")
    grid.change("      color: Commons.Color.menu.scrim", '      color: "transparent"')
    grid.change("            model: root.apps", """            model: root.apps.slice(root.first, root.first + root.perPage)
            interactive: false
            Text {
              anchors.centerIn: parent
              textFormat: Text.PlainText
              text: "No matches"
              visible: root.apps.length === 0
              color: Commons.Color.menu.text
              font.pixelSize: Style.fontPx(18 / 12)
            }""")
    grid.section("            // Mouse wheels", "            delegate: Item {", """            WheelHandler {
              acceptedDevices: PointerDevice.Mouse | PointerDevice.TouchPad
              target: null
              onWheel: event => {
                if (!turnDelay.running && event.angleDelta.y) {
                  root.turn(event.angleDelta.y < 0 ? 1 : -1)
                  turnDelay.start()
                }
              }
            }
            Timer { id: turnDelay; interval: 180 }

""")
    grid.change("readonly property bool selected: index === root.selectedIndex",
                "readonly property int absoluteIndex: root.first + index\n              readonly property bool selected: absoluteIndex === root.selectedIndex")
    grid.text = grid.text.replace("cell.index", "cell.absoluteIndex")
    grid.section("              // The selection marks", "              Text {\n                id: label", """              Rectangle {
                anchors.centerIn: parent
                z: -1
                width: parent.width - Style.space(12)
                height: parent.height - Style.space(6)
                radius: Style.space(8)
                visible: cell.selected
                color: Commons.Color.menu.selectedBackground
                border.color: "#B69572"
                Repeater {
                  model: [0, 1]
                  Rectangle {
                    required property real modelData
                    x: parent.width * modelData - 2.5
                    anchors.verticalCenter: parent.verticalCenter
                    width: 5; height: 5; rotation: 45; color: "#FFE2A7"
                  }
                }
              }

""")
    grid.section("              // The focused app reveals", "              HoverHandler {", "")
    grid.change("anchors.top: icon.bottom\n                anchors.topMargin: Style.spacing.md",
                "anchors.top: icon.bottom\n                anchors.topMargin: root.labelGap")
    grid.change("(root.cellGutter + Style.spacing.md) * 2", "Style.space(root.compactCells ? 12 : 20)")
    grid.change("                maximumLineCount: 2", """                maximumLineCount: 2
                font.bold: cell.selected""")
    grid.change("    id: labelMetrics\n    font.family: Style.font.menuFamily\n    font.pixelSize: Style.font.body",
                "    id: labelMetrics\n    font.family: Style.font.menuFamily\n    font.pixelSize: Style.font.title")
    grid.change("                font.pixelSize: Style.font.body\n                horizontalAlignment: Text.AlignHCenter",
                "                font.pixelSize: labelMetrics.font.pixelSize\n                horizontalAlignment: Text.AlignHCenter")
    grid.save()


def menu(target):
    assets(target, "menu.png", "ArchLayout.qml", "MoonlitArch.qml")
    shutil.copy2(HERE.parent / "apps/MorrowSearch.qml", target)
    library(target)
    # Keep Omarchy's IME forwarding and dmenu behaviour. In regular search,
    # let Qt select and replace text without Delete targeting an application.
    shutil.copy2(SHELL / "Ui/FilterInput.qml", target / "SearchInput.qml")
    field = View(target / "SearchInput.qml")
    field.change("  focus: true", """  property bool appendOnly: true
  selectByMouse: !appendOnly
  focus: true""")
    field.change("if (cursorPosition !== length)", "if (appendOnly && cursorPosition !== length)")
    field.change("if (selectedText) deselect()", "if (appendOnly && selectedText) deselect()")
    field.save()
    view = View(target / "Menu.qml")
    view.change("          FilterInput {\n            id: filterInput", """          SearchInput {
            id: filterInput
            appendOnly: root.dmenuActive
            selectionColor: Style.selectionFillFor(root.foreground, Commons.Color.accent)
            selectedTextColor: root.foreground""")
    view.change("          if (event.key === Qt.Key_Delete) {", """          if (filterInput.selectedText && (event.key === Qt.Key_Delete || event.key === Qt.Key_Backspace)) {
            filterInput.remove(filterInput.selectionStart, filterInput.selectionEnd)
            event.accepted = true
          } else if (event.key === Qt.Key_Delete) {""")
    view.prop("appLibrary", "AppLibrary { shell: root.shell }")
    view.prop("fontFamily", '"Liberation Sans"')
    view.change("  property int contentMargin:", """  ArchLayout { id: arch; screenHeight: panel.height }
  readonly property int footerHeight: Math.round(31 * arch.artScale)
  property int contentMargin:""")
    for key, value in dict(contentMargin="Math.round(25 * arch.artScale)", headerHeight="arch.searchHeight",
                           contentSpacing="Style.space(10)", baseRowHeight="Style.space(37)",
                           rowSpacing="Style.space(4)", cornerRadius="Style.space(5)").items():
        view.prop(key, value)
    view.change("Style.space(520) : Style.space(300)",
                "Style.space(520) : Math.round(382 * arch.artScale)")
    view.change(": Math.min(contentMargin * 2 + headerHeight + contentSpacing + visibleRowsHeight,",
                ": Math.min(arch.crown + footerHeight + headerHeight + contentSpacing + visibleRowsHeight,")
    view.change("    var available = panel.height - top - Style.gapsOut - root.contentMargin * 2 - root.headerHeight - root.contentSpacing",
                """    var available = panel.height - root.headerHeight - root.contentSpacing
    if (root.dmenuActive) available -= top + Style.gapsOut + root.contentMargin * 2
    else available -= Math.max(arch.top, top) + arch.bottom + arch.crown + root.footerHeight""")
    view.change("    readonly property int centeredTop: Math.max(Style.gapsOut, Math.round((height - root.cardHeight) / 2))",
                """    readonly property int centeredTop: root.dmenuActive
        ? Math.max(Style.gapsOut, Math.round((height - root.cardHeight) / 2))
        : arch.position(root.cardHeight)
    Connections {
      target: Style
      function onFontScaleChanged() { panel.cardTop = -1; panel.maxRowsHeight = -1 }
    }""")
    view.change("      color: root.scrim", '      color: "transparent"')
    view.section("      anchors.horizontalCenter: parent.horizontalCenter\n      y: panel.effectiveCardTop",
                 "      MouseArea {", """      x: Math.max(8, Math.round(parent.width * 0.286 - width / 2))
      y: panel.effectiveCardTop
      color: root.dmenuActive ? root.background : "transparent"
      borderSpec: root.dmenuActive ? root.borderSpec : Border.none()
      padding: root.contentMargin
      topPadding: root.dmenuActive ? padding : arch.crown
      bottomPadding: root.dmenuActive ? padding : root.footerHeight
      MoonlitArch {
        scale: arch.artScale
        visible: !root.dmenuActive
        title: root.activeMenu === "root" ? "Omarchy" : (root.item(root.activeMenu)?.label || "Omarchy")
      }

""")
    view.change("          PanelActionButton {\n            id: backButton", """          MorrowSearch {
            visible: !root.dmenuActive
            anchors.fill: parent
            query: ""
            placeholder: ""
            back: backButton.visible
          }
          PanelActionButton {
            id: backButton""")
    view.change("anchors.leftMargin: backButton.visible ? Style.spacing.sm : 0",
                "anchors.leftMargin: backButton.visible ? Style.spacing.sm : root.dmenuActive ? 0 : Style.space(39)\n            anchors.rightMargin: root.dmenuActive ? 0 : Style.space(54)")
    view.change(' : ((root.item(root.activeMenu) ? (root.item(root.activeMenu).title || root.item(root.activeMenu).label) : "Go") + "…")',
                ' : "Search menu…"')
    view.change("              borderSpec: row.hasCursor ? root.selectedBorderSpec : Border.none()", """              border.color: "#B69572"
              border.width: row.hasCursor ? 1 : 0
              Repeater {
                model: row.hasCursor ? [0, 1] : []
                Rectangle {
                  required property real modelData
                  x: parent.width * modelData - 2.5
                  anchors.verticalCenter: parent.verticalCenter
                  width: 5; height: 5; rotation: 45; color: "#FFE2A7"
                }
              }""")
    view.save()


def osd(target):
    assets(target, "LunaOsd.qml", "LunaLevel.qml", "volume.png", "mute.png", "micOn.png",
           "micOff.png", "headphones.png", "brightness.png", "keyboard.png")
    view = View(target / "Osd.qml")
    view.change("  property bool opened: false", """  property bool opened: false
  property int lastVolume: 0
  readonly property bool luna: /^(mic|microphone)(-off|-muted)?$/.test(iconKey) ||
    (hasProgress && /^(volume(-.*)?|mute|muted|display|brightness|keyboard)$/.test(iconKey))""")
    view.change("    iconKey = next.iconKey", """    if (/^(volume(-.*)?|mute|muted)$/.test(next.iconKey)) {
      if (next.hasProgress) lastVolume = next.value
      else if (/mute(d)?$/.test(next.iconKey) && !rawMessage) {
        next.value = lastVolume
        next.hasProgress = true
        next.message = Commons.I18n.formatNumber(lastVolume) + "%"
      }
    }
    iconKey = next.iconKey""")
    view.change("    BorderSurface {\n      id: card", """    LunaOsd {
      visible: root.luna && root.opened
      osd: root
      anchors.horizontalCenter: parent.horizontalCenter
      anchors.bottom: parent.bottom
      anchors.bottomMargin: Style.space(67)
    }

    BorderSurface {
      id: card
      visible: !root.luna""")
    view.save()


def notifications(target):
    assets(target, "toast.png", "medal.png")
    service = View(target / "Service.qml")
    service.change("defaultBarSize), Style.gapsOut)", "defaultBarSize), Math.max(5, Style.gapsOut))")
    service.change("deckGap: Style.space(11)", "deckGap: gap")
    service.change("              baseWidth: service.notificationWidth",
                   """              // Keep a stack to the right of the couple on A Single Shadow.
              baseWidth: sole ? service.notificationWidth
                  : Math.min(service.notificationWidth, Math.round(surface.screen.width * 0.24))""")
    # A new font changes the width and the wrapped height together. Reporting
    # each partial size synchronously can re-enter the deck's layout binding.
    report = "if (surface.showingNotifications) service.noteSize(model.key, targetWidth, targetHeight)"
    service.change("onTargetWidthChanged: " + report + "\n              onTargetHeightChanged: " + report,
                   """Timer {
                id: measureTimer
                interval: 0
                onTriggered: if (surface.showingNotifications)
                    service.noteSize(toastCard.model.key, toastCard.targetWidth, toastCard.targetHeight)
              }
              onTargetWidthChanged: measureTimer.restart()
              onTargetHeightChanged: measureTimer.restart()""")
    service.save()
    toast = View(target / "Toast.qml")
    toast.change("readonly property bool dynamicWidth: !hasBody && allDeeds.length === 0",
                 "readonly property bool dynamicWidth: false")
    toast.change("hasBody ? Style.space(10) : Style.space(7)", """Style.space(17)
  // Narrow stacks reserve room for the text before enlarging the frame.
  readonly property real frameScale: Math.min(Style.fontScale, baseWidth / 328)""")
    toast.section("    radius: Style.cornerRadius\n    color: Commons.Color.notifications.background",
                  "\n  }", """    color: "transparent"
    leftPadding: Math.round(10 * card.frameScale)
    rightPadding: leftPadding
    topPadding: Style.space(4)
    BorderImage {
      anchors.centerIn: parent
      scale: card.frameScale
      width: parent.width / scale
      height: parent.height / scale
      source: "toast.png"
      border { left: 36; right: 36; top: 23; bottom: 26 }
    }""")
    toast.change("plate.borderTop + plate.borderBottom", "plate.contentTopInset + plate.contentBottomInset")
    toast.change("readonly property real slot: Style.space(40)",
                 "readonly property real slot: Math.round(40 * card.frameScale)")
    toast.change("        Rectangle {\n          anchors.fill: parent\n          visible: thumb.lettered", """        Image {
          anchors.centerIn: parent
          width: Math.round(56 * card.frameScale); height: width
          source: "medal.png"
          visible: !thumb.compact && thumb.width > 0
        }
        Rectangle {
          anchors.centerIn: parent
          width: Math.round(26 * card.frameScale); height: width
          color: "transparent"
          visible: thumb.lettered""")
    toast.change("          radius: Style.cornerRadius\n          color: Style.normalFillFor(Commons.Color.notifications.text, card.accentColor, Commons.Color.urgent)", "")
    toast.change("        Image {\n          id: picture\n          anchors.fill: parent", """        Image {
          id: picture
          anchors.centerIn: parent
          width: Math.round(26 * card.frameScale); height: width""")
    toast.change("            color: Commons.Color.notifications.text\n            font.family: \"Liberation Sans\"\n            font.pixelSize: Style.font.title\n            font.bold: true", """            color: card.critical ? "#FFB1BF" : "#FFF0CF"
            font.family: "Liberation Serif"
            font.italic: true
            font.pixelSize: Style.fontPx(22 / 12)""")
    toast.change("          color: card.bodyColor", "          color: Commons.Color.notifications.text")
    toast.change("readonly property real segmentHeight: Style.spacing.controlHeight + Style.space(6)",
                 "readonly property real segmentHeight: Style.space(31)")
    toast.change("                bottomMargin: plate.borderBottom }", "                bottomMargin: plate.borderBottom + Style.space(6) }")
    toast.change("leftMargin: plate.borderLeft; rightMargin: plate.borderRight\n                bottomMargin:",
                 "leftMargin: Math.round(24 * card.frameScale); rightMargin: Math.round(24 * card.frameScale)\n                bottomMargin:")
    toast.save()


def clone(name, tmp):
    source = SHELL / "plugins" / name
    target = tmp / ("morrow." + name)
    shutil.copytree(source, target)
    manifest = json.loads((source / "manifest.json").read_text())
    if manifest["id"] != "omarchy." + name:
        sys.exit(f"Unexpected source for {target.name}")
    manifest.setdefault("omarchy", {})["clonedFrom"] = manifest["id"]
    manifest.update(id=target.name, name="Morrow " + name.title())
    (target / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return target


if __name__ == "__main__":
    path = Path(sys.argv[2])
    if sys.argv[1] == "apps":
        apps(path)
    else:
        menu(clone("menu", path))
        osd(clone("osd", path))
        notifications(clone("notifications", path))
