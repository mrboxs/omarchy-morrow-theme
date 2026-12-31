import QtQuick

// Borrowed Light uses its own five stops, independent of the shell palette.
ShaderEffect {
  property var source
  property color shadow: "#261639"
  property color violet: "#7046DF"
  property color amethyst: "#AB77ED"
  property color highlight: "#FFDD82"
  property color ivory: "#FFF0A8"
  fragmentShader: Qt.resolvedUrl("icon-tint.frag.qsb")
}
