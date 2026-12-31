import QtQuick
import Quickshell
import Quickshell.Wayland
import qs.Ui
import qs.Commons

BarWidget {
  id: watch
  property string tip: ""
  property string glyph: ""
  property Component popup
  property bool opened: false
  property url nativeSource
  readonly property var nativeWidget: nativeLoader.item
  // Reuse Shibumi's own panel, command handlers and service leases. Only
  // the compact face and its tooltip belong to Night Watch.
  Loader {
    id: nativeLoader
    source: watch.nativeSource ? String(watch.nativeSource).replace(/^qs:/, "file:") : ""
    onLoaded: item.bar = Qt.binding(() => watch.bar)
    anchors.fill: parent
    opacity: 0
    enabled: false
  }
  readonly property var output: QsWindow.window?.screen ?? null
  readonly property bool wide: (output?.width ?? 0) >= 1600
  readonly property color gold: "#FFE2A7"
  readonly property color pearl: "#EDE6F2"
  readonly property color rose: "#FF9FAD"
  readonly property color lavender: "#DBC1FF"
  signal clicked(int button)
  signal scrolled(int step)
  implicitHeight: 25
  function close() { opened = false }
  onClicked: button => {
    if (button === Qt.LeftButton && popup) opened = !opened
  }
  Rectangle {
    anchors.centerIn: parent
    width: parent.width
    height: 25
    radius: 6
    border.color: hover.hovered || watch.opened ? "#BF9BFF" : "#473B5B"
    color: hover.hovered ? "#30273F" : "#211C32"
  }
  HoverHandler { id: hover; cursorShape: Qt.PointingHandCursor }
  // Shibumi queues a manifest title for third-party widgets on the next
  // event loop. Cancel only our own fallback, before it covers Moonrise.
  Timer {
    interval: 30
    running: hover.hovered
    onTriggered: {
      const fallback = watch.bar?.pendingTooltipTarget
      if (fallback?.moduleName === watch.moduleName) watch.bar.hideTooltip(fallback)
    }
  }
  TapHandler {
    acceptedButtons: Qt.LeftButton | Qt.MiddleButton | Qt.RightButton
    onTapped: (point, button) => watch.clicked(button)
  }
  WheelHandler {
    target: null
    onWheel: event => watch.scrolled(Math.sign(event.angleDelta.y))
  }
  Moonrise {
    target: watch
    hovered: hover.hovered && !watch.opened && !watch.nativeWidget?.opened
    label: watch.tip
    glyph: watch.glyph
  }
  Loader {
    active: watch.opened && !!watch.popup && !!watch.output
    sourceComponent: PanelWindow {
      id: overlay
      screen: watch.output
      color: "transparent"
      exclusionMode: ExclusionMode.Ignore
      anchors { top: true; bottom: true; left: true; right: true }
      WlrLayershell.namespace: watch.moduleName
      WlrLayershell.layer: WlrLayer.Overlay
      WlrLayershell.keyboardFocus: WlrKeyboardFocus.Exclusive
      MouseArea { anchors.fill: parent; onClicked: watch.close() }
      Item {
        id: card
        width: content.width; height: content.height
        x: {
          const cx = watch.mapToItem(null, watch.width / 2, 0).x
          return Math.max(6, Math.min(overlay.width - width - 6, Math.round(cx - width / 2)))
        }
        y: 41
        focus: true
        Keys.onEscapePressed: watch.close()
        MouseArea { anchors.fill: parent }
        Loader {
          id: content
          focus: true
          sourceComponent: watch.popup
        }
      }
    }
  }
}
