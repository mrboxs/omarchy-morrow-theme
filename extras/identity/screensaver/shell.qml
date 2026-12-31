pragma ComponentBehavior: Bound
import QtQuick
import Quickshell
import Quickshell.Wayland
import Quickshell.Io

ShellRoot {
  // A theme switch can arrive over IPC without any pointer or key event.
  FileView {
    path: Quickshell.env("HOME") + "/.local/state/omarchy/current/theme.name"
    watchChanges: true
    onFileChanged: reload()
    onLoaded: if (text().trim() !== "morrow") Qt.quit()
    onLoadFailed: Qt.quit()
  }

  Variants {
    model: Quickshell.screens
    PanelWindow {
      required property var modelData
      screen: modelData
      anchors { top: true; bottom: true; left: true; right: true }
      exclusionMode: ExclusionMode.Ignore
      WlrLayershell.namespace: "org.omarchy.screensaver"
      WlrLayershell.layer: WlrLayer.Overlay
      WlrLayershell.keyboardFocus: WlrKeyboardFocus.Exclusive
      color: "#141121"

      LunaWing {
        anchors.fill: parent
        reducedMotion: Quickshell.env("MORROW_REDUCED_MOTION") === "1"
      }

      MouseArea {
        anchors.fill: parent
        focus: true
        hoverEnabled: true
        cursorShape: Qt.BlankCursor
        acceptedButtons: Qt.AllButtons
        Keys.onPressed: Qt.quit()
        onPressed: Qt.quit()
        onWheel: Qt.quit()

        // Mapping the layer sends an initial pointer position even when idle.
        property point initial: Qt.point(-1, -1)
        onPositionChanged: mouse => {
          if (initial.x < 0) initial = Qt.point(mouse.x, mouse.y)
          else if (mouse.x !== initial.x || mouse.y !== initial.y) Qt.quit()
        }
      }
    }
  }
}
