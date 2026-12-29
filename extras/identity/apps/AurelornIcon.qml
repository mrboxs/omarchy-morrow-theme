import QtQuick

// Keep Omarchy's Image geometry, loading, cache, and dock crossfade.
Image {
  required property var papercraft
  layer.enabled: status === Image.Ready && GraphicsInfo.api !== GraphicsInfo.Software
                 && !!papercraft && papercraft.shouldTint(source)
  layer.smooth: true
  layer.effect: IconTint {}
}
