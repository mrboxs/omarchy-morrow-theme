pragma ComponentBehavior: Bound
import QtQuick
import Quickshell
import Quickshell.Services.Pipewire
import qs.Commons
import qs.Ui as Ui
import "Model.js" as Model

Watch {
  id: root
  moduleName: "morrow.audio"
  implicitWidth: 94
  readonly property var sink: Pipewire.defaultAudioSink
  readonly property var mic: Pipewire.defaultAudioSource
  readonly property bool muted: !sink?.audio || sink.audio.muted
  readonly property int percent: Math.round((sink?.audio?.volume || 0) * 100)
  readonly property var devices: Pipewire.nodes.values.filter(n => n?.isSink && !n.isStream)
  readonly property var streams: Pipewire.nodes.values.filter(n => Model.isPlaybackStream(n)
      && !String(n.name || "").startsWith("omarchy_speaker_tuning"))
  readonly property var stream: streams.find(n => n?.audio) ?? null
  PwObjectTracker { objects: root.opened ? root.devices.concat(root.streams, [root.mic]).filter(Boolean) : root.sink ? [root.sink] : [] }
  function toggle(node) {
    if (node && node === mic && UntypedInput.active) UntypedInput.setMuted(!UntypedInput.muted)
    else if (node?.audio) node.audio.muted = !node.audio.muted
  }
  function adjust(node, value) {
    if (node && node === mic && UntypedInput.active) {
      if (UntypedInput.muted) UntypedInput.setMuted(false)
      UntypedInput.setVolume(value)
      return
    }
    if (!node?.audio) return
    node.audio.muted = false
    node.audio.volume = Math.max(0, Math.min(1, value))
  }
  function step(node, direction) {
    if (node) adjust(node, (node.audio?.volume ?? UntypedInput.volume) + direction * 0.05)
  }
  function nextDevice() {
    const choices = devices.filter(n => n.audio)
    if (choices.length) Pipewire.preferredDefaultAudioSink = choices[(choices.indexOf(sink) + 1) % choices.length]
  }
  onScrolled: step => root.step(root.sink, step)
  onClicked: button => { if (button !== Qt.LeftButton) root.toggle(root.sink) }
  tip: "Audio " + (muted ? "muted · " : "") + percent + "%"
  glyph: muted ? "" : ""
  NightLabel {
    x: 8; height: parent.height; font.family: Style.font.family
    font.pixelSize: 15; text: root.glyph; color: root.muted ? root.rose : root.gold
  }
  Rectangle {
    x: 29; width: 24; height: 5; radius: 3; color: "#574A6A"
    anchors.verticalCenter: parent.verticalCenter
    Rectangle { width: Math.min(1, root.percent / 100) * parent.width; height: 5; radius: 3; color: root.muted ? root.rose : root.gold }
  }
  NightLabel {
    x: 55; width: 37; height: parent.height; horizontalAlignment: Text.AlignHCenter
    text: root.muted ? "Off" : root.percent + "%"; font.family: Style.font.family
    font.pixelSize: 13; color: root.muted ? root.rose : root.pearl
  }
  component Channel: Item {
    id: channel
    property var node
    property string title
    property string symbol
    x: 24; width: 270; height: 36
    readonly property bool virtualInput: !!node && node === root.mic && UntypedInput.active
    readonly property bool ready: !!node?.audio || (virtualInput && UntypedInput.known)
    readonly property bool muted: virtualInput ? UntypedInput.muted : !!node?.audio?.muted
    readonly property real level: virtualInput ? UntypedInput.volume : (node?.audio?.volume ?? 0)
    activeFocusOnTab: ready
    Keys.onLeftPressed: root.step(node, -1)
    Keys.onRightPressed: root.step(node, 1)
    Keys.onSpacePressed: root.toggle(node)
    Keys.onReturnPressed: root.toggle(node)
    Rectangle {
      anchors.fill: parent; anchors.leftMargin: -5; anchors.rightMargin: -5; radius: 4
      color: channel.activeFocus ? "#1B162C" : hit.containsMouse ? "#21BF9BFF" : "transparent"
      border.width: channel.activeFocus ? 2 : hit.containsMouse ? 1 : 0; border.color: "#BF9BFF"
    }
    NightLabel {
      width: 20; height: 21; text: channel.symbol; font.family: Style.font.family
      color: channel.muted ? root.rose : root.gold
    }
    NightLabel {
      x: 24; width: 185; height: 21
      text: channel.title; color: channel.muted ? root.rose : root.pearl
    }
    NightLabel {
      anchors.right: parent.right; height: 21
      text: !channel.ready ? "—" : Math.round(channel.level * 100) + "%"
      color: channel.muted ? root.rose : root.gold
    }
    LunaLevel { width: parent.width; y: 17; level: channel.level; muted: channel.muted; animate: !hit.pressed }
    MouseArea {
      id: muteButton
      width: parent.width; height: 18; hoverEnabled: true
      onClicked: root.toggle(channel.node)
    }
    Moonrise {
      target: muteButton; hovered: muteButton.containsMouse; hint: true; glyph: channel.symbol
      label: !channel.ready ? "Unavailable" : (channel.muted ? "Unmute " : "Mute ") + channel.title.toLowerCase()
    }
    MouseArea {
      id: hit
      y: 18; width: parent.width; height: 21; hoverEnabled: true
      onPressed: event => root.adjust(channel.node, event.x / width)
      onPositionChanged: event => { if (pressed) root.adjust(channel.node, event.x / width) }
      onWheel: event => root.step(channel.node, Math.sign(event.angleDelta.y))
    }
  }
  popup: Image {
    width: 318; height: 270
    source: "audio.png"
    focus: true
    Keys.onPressed: event => {
      if (event.key === Qt.Key_M) root.toggle(root.mic)
      else if (event.key === Qt.Key_Space) root.toggle(root.sink)
      else if (event.key === Qt.Key_Right) root.step(root.sink, 1)
      else if (event.key === Qt.Key_Left) root.step(root.sink, -1)
      else return
      event.accepted = true
    }
    NightLabel {
      y: 26; height: 32; anchors.horizontalCenter: parent.horizontalCenter
      text: "Audio"; font.family: "Liberation Serif"; font.italic: true; font.pixelSize: 24; color: "#FFF1D0"
    }
    NightLabel { x: 30; y: 30; height: 24; text: root.glyph; font.family: Style.font.family; color: root.muted ? root.rose : root.gold }
    Ui.ToggleSwitch {
      id: outputSwitch
      x: 247; y: 25; checked: !root.muted
      onToggled: root.toggle(root.sink)
      activeFocusOnTab: true
      Rectangle {
        anchors.fill: parent
        visible: outputSwitch.activeFocus
        color: "transparent"; border.color: "#BF9BFF"; border.width: 2; radius: 4
      }
      Keys.onSpacePressed: root.toggle(root.sink)
    }
    Channel { y: 75; node: root.sink; symbol: root.glyph; title: "Output" }
    Rectangle {
      x: 24; y: 114; width: 270; height: 28; radius: 4
      color: "#2F283F"; border.color: choose.containsMouse || activeFocus ? root.lavender : "#77688F"
      border.width: activeFocus ? 2 : 1
      activeFocusOnTab: true
      Keys.onReturnPressed: root.nextDevice()
      NightLabel { x: 10; width: 225; height: parent.height; text: root.sink?.description || "No output" }
      NightLabel { x: 244; height: parent.height; text: "⌄"; color: root.lavender }
      MouseArea { id: choose; anchors.fill: parent; hoverEnabled: true; onClicked: root.nextDevice() }
      Moonrise { target: choose; hovered: choose.containsMouse; hint: true; label: "Next output"; glyph: "" }
    }
    Channel { y: 154; node: root.mic; symbol: muted ? "󰍭" : ""; title: "Microphone" }
    Channel { y: 208; node: root.stream; symbol: "♫"; title: root.stream?.description || root.stream?.name || "Playback" }
  }
}
