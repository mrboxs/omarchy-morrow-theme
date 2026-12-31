import QtQuick
import QtMultimedia

// Optional visual layer. Nothing in the PAM or input path imports multimedia.
Video {
  source: Qt.resolvedUrl("third-turn.mp4").toString().replace(/^qs:/, "file:")
  fillMode: VideoOutput.PreserveAspectCrop
  muted: true
  endOfStreamPolicy: VideoOutput.KeepLastFrame
}
