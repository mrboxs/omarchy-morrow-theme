pragma ComponentBehavior: Bound
import QtQuick
import Quickshell
import Quickshell.Wayland
import qs.Commons
import "dial"

// Inherit the installed Service verbatim. Its "unlocked" event comes *after*
// release of the protocol lock. A player failure can never hold the session.
Service {
  id: service
  property bool revealing: false
  property bool prepared: false
  readonly property bool reduced: Style.reduceMotion
  onLastEventChanged: {
    if (lastEvent === "secure=true") prepared = true
    if (lastEvent === "unlocked" && !lockRequested) {
      revealing = true
      prepared = false
      finish.restart()
    }
  }
  onLockRequestedChanged: if (lockRequested) {
    finish.stop()
    prepared = false
    revealing = false
  }
  Timer {
    id: finish
    interval: service.reduced ? 150 : 1700
    onTriggered: service.revealing = false
  }
  Variants {
    model: Quickshell.screens
    PanelWindow {
      id: curtain
      required property var modelData
      screen: modelData
      visible: service.prepared || service.revealing
      color: "transparent"
      anchors { left: true; right: true; top: true; bottom: true }
      exclusionMode: ExclusionMode.Ignore
      WlrLayershell.namespace: "morrow-third-turn"
      WlrLayershell.layer: WlrLayer.Overlay
      WlrLayershell.keyboardFocus: WlrKeyboardFocus.None
      mask: Region {}

      // Load under the secure surface, without ever mapping a second lock.
      Loader {
        id: scene
        anchors.fill: parent
        active: curtain.visible
        sourceComponent: Item {
          id: stage
          property real elapsed: 0
          readonly property bool playing: service.revealing
          onPlayingChanged: if (playing) {
            progress.restart()
            if (movie.item) movie.item.play()
          }
          NumberAnimation {
            id: progress
            target: stage; property: "elapsed"
            from: 0; to: 1
            duration: service.reduced ? 150 : 1700
          }
          opacity: service.reduced ? 1 - elapsed : Math.min(1, (1 - elapsed) / 0.135)
          // Fade the composite once. Fading both the hall and the video
          // separately would expose the original couple again at the end.
          layer.enabled: playing
          MoonDial { anchors.fill: parent; clockOpacity: 0 }
          Loader {
            id: movie
            anchors.fill: parent
            active: !service.reduced
            source: "dial/ThirdTurn.qml"
            onLoaded: if (stage.playing) item.play()
          }
          MoonDial {
            anchors.fill: parent
            opacity: service.reduced ? 1 : Math.max(0, 1 - stage.elapsed / 0.148)
          }
        }
      }
    }
  }
}
