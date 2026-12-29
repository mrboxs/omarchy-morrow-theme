import QtQuick
import qs.Commons as Commons

ShaderEffect {
  property var source
  property color forest: Commons.Color.background
  property color sage: Commons.Color.muted
  property color gold: Commons.Color.accent
  property color highlight: Commons.Color.warning
  property color ivory: Commons.Color.foreground
  fragmentShader: Qt.resolvedUrl("icon-tint.frag.qsb")
}
