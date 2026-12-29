import Quickshell.Io

FileView {
  property var dock: null
  watchChanges: true
  onFileChanged: reload()
  onLoaded: {
    try {
      dock = JSON.parse(text()).dock || null
    } catch (error) {
      console.warn("Keeping the last valid dock settings", error)
    }
  }
}
