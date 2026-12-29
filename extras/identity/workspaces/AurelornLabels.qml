pragma ComponentBehavior: Bound
import QtQuick
import Quickshell
import Quickshell.Hyprland
import qs.Commons as Commons

QtObject {
  id: labels
  required property var widget

  readonly property var numerals: ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]
  readonly property color gold: widget.paletteColor("color03", "#DDBD70")
  readonly property color alert: "#F19887"
  readonly property FontMetrics metrics: FontMetrics {
    font.family: labels.widget.bar ? labels.widget.bar.fontFamily : Commons.Style.font.family
    font.pixelSize: Math.max(Commons.Style.font.subtitle, labels.widget.tokens.labelSize)
    font.weight: Font.Bold
  }

  function caption(id, roman) {
    const slot = widget.workspaceLabel(id)
    return roman && Number.isInteger(slot) && slot > 0 && slot <= 10
      ? numerals[slot] : String(slot)
  }

  function cellWidth(id, roman) {
    return Math.max(Commons.Style.space(22), Math.ceil(metrics.advanceWidth(caption(id, roman))) + 8)
  }

  function rowWidth(roman) {
    const ids = widget.displayedWorkspaceIds
    return ids.reduce((width, id) => width + cellWidth(id, roman),
      2 * widget.workspacePadding + Math.max(0, ids.length - 1) * widget.workspaceGap)
  }

  // The probe is local to this output. Subtract this widget before comparing
  // the two widths, so the decimal fallback doesn't oscillate with its own size.
  readonly property var panel: widget.QsWindow.window
  readonly property var probe: panel && "responsiveProbe" in panel ? panel.responsiveProbe : null
  readonly property real romanWidth: rowWidth(true)
  readonly property real decimalWidth: rowWidth(false)
  property bool useRoman: true

  function fit() {
    if (!labels || !widget || widget.renderStyle !== "numbers") return
    if (!probe?.capacity || !probe.candidates?.length) {
      useRoman = !panel?.width || romanWidth <= panel.width
      return
    }
    // Preserve the stage Shibumi needs with decimal labels before using
    // extra room for Romans. Narrow stages reserve 24 px of headroom.
    for (let stage = 0; stage < probe.candidates.length - 1; ++stage) {
      const budget = probe.capacity - probe.candidates[stage] + widget.implicitWidth - (stage ? 24 : 0)
      if (decimalWidth > budget) continue
      useRoman = romanWidth <= budget
      return
    }
    useRoman = false
  }

  // Defer until the host has published its measurements for this layout.
  onProbeChanged: Qt.callLater(fit)
  onRomanWidthChanged: Qt.callLater(fit)
  onDecimalWidthChanged: Qt.callLater(fit)
  Component.onCompleted: Qt.callLater(fit)

  // Shibumi's V1 snapshot publishes occupancy but not urgency. Read only
  // that missing flag from Quickshell; never change the workspace model.
  readonly property var alerts: {
    const result = {}
    if (widget.workspaceService?.backendOverride != null) return result
    for (const workspace of Hyprland.workspaces.values)
      if (workspace?.urgent) result[workspace.id] = true
    return result
  }
}
