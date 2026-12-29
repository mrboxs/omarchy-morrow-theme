pragma ComponentBehavior: Bound
import QtQuick
import Quickshell
import Quickshell.Wayland

ShellRoot {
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
      color: "#101918"

      Loader {
        anchors.fill: parent
        active: Quickshell.env("AURELORN_MOTION") === "1" && !gate.reducedMotion && !gate.compact
        sourceComponent: Fireflies { gateWidth: gate.width }
      }

      Gate {
        id: gate
        anchors.centerIn: parent
        artwork: Quickshell.env("AURELORN_GATE")
        reducedMotion: Quickshell.env("AURELORN_REDUCED_MOTION") === "1"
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
