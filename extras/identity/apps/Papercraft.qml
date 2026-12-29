import QtQuick
import Quickshell.Io
import qs.Commons

// Omarchy links its rendered SVGs into hicolor alongside regular user icons.
// Only the links to the current set already have the theme's colors.
Item {
  id: root
  required property AppLibrary library
  readonly property string current: library.home + "/.local/state/omarchy/current/"
  property var managed: null

  function shouldTint(source) {
    if (!managed || !source) return false
    const url = source.toString().split("?")[0]
    return url.length > 0 && !managed[url]
  }

  FileView {
    id: selection
    path: root.current + "icons.name"
    preload: false
    blockAllReads: true
    printErrors: false
  }

  function refresh() {
    if (links.running) return
    // The default is Papercraft even before the first explicit selection.
    selection.reload()
    const name = selection.text().trim()
    if (name && name !== "papercraft") {
      managed = null
      return
    }
    links.revision = library.themeRevision
    links.running = true
  }

  Process {
    id: links
    property int revision
    command: ["find", root.library.userIconsPath + "hicolor/scalable/apps",
              "-maxdepth", "1", "-lname", root.current + "icons/*", "-print"]
    stdout: StdioCollector { id: output }
    onExited: function(code) {
      if (revision !== root.library.themeRevision) {
        Qt.callLater(root.refresh)
        return
      }
      if (code !== 0) return
      const paths = Object.create(null)
      for (const path of output.text.split("\n")) {
        if (!path) continue
        paths[Util.fileUrl(path)] = true
        paths[Util.fileUrl(root.current + "icons/" + path.slice(path.lastIndexOf("/") + 1))] = true
      }
      root.managed = paths
    }
  }

  Component.onCompleted: refresh()
  Connections {
    target: root.library
    function onThemeRevisionChanged() { root.refresh() }
  }
}
