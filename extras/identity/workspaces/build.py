#!/usr/bin/env python3
"""Generate a presentation-only copy against installed Shibumi. Keep its service and panel."""

import argparse
import json
import shutil
from pathlib import Path


def build(source, output):
    manifest = json.loads((source / "manifest.json").read_text())
    plugin_id = "hancore.shibumi.workspaces"
    if manifest["id"] != plugin_id or not (source / "WorkspacePanel.qml").is_file():
        raise SystemExit("Expected an installed Shibumi workspace plugin")
    widget = (source / "BarWidget.qml").read_text()

    def replace(original, replacement):
        nonlocal widget
        if widget.count(original) != 1:
            raise SystemExit(f"Unsupported Shibumi workspace widget near {original[:48]!r}")
        widget = widget.replace(original, replacement)

    replace(f'moduleName: "{plugin_id}"', 'moduleName: "aurelorn.workspaces"\n'
            '  AurelornLabels { id: aurelorn; widget: root }')
    replace('Qt.resolvedUrl("WorkspacePanel.qml")',
            f'Qt.resolvedUrl("../{plugin_id}/WorkspacePanel.qml")')
    # During a Shell reload the provider can disappear one binding update
    # before perMonitorWorkspaces and its old delegates are invalidated.
    for key in ("monitor", "monitorBlock"):
        replace(f"{key}: perMonitorWorkspaces", f"{key}: workspaceService && perMonitorWorkspaces")
    replace("return perMonitorWorkspaces ? workspaceService.slotOf(id) : id",
            "return workspaceService && perMonitorWorkspaces ? workspaceService.slotOf(id) : id")
    replace('readonly property int numberWidth: Commons.Style.space(20)',
            'readonly property int numberWidth: aurelorn.cellWidth(modelData, aurelorn.useRoman)')
    replace('geometryStyle === "numbers" ? Commons.Style.space(22)',
            'geometryStyle === "numbers" ? numberWidth')
    replace('Behavior on implicitWidth {',
            'Behavior on implicitWidth {\n            enabled: cell.geometryStyle !== "numbers"')
    start = widget.index('            Rectangle {', widget.index('id: numberMarker'))
    end = widget.index('\n          }\n', start)
    replace(widget[start:end], """            AurelornMarker {
              anchors.fill: parent
              cellItem: cell
              labels: aurelorn
            }""")

    # No second service or IPC endpoint. The original G2 provider stays live.
    result = {key: manifest[key] for key in ("schemaVersion", "version", "author", "license")}
    result.update(id="aurelorn.workspaces", name="Aurelorn Workspaces", kinds=["bar-widget"],
                  entryPoints={"barWidget": "BarWidget.qml"},
                  barWidget={**manifest["barWidget"], "displayName": "Aurelorn Workspaces"})
    output.mkdir(parents=True, exist_ok=True)
    (output / "BarWidget.qml").write_text(widget)
    for name in ("AurelornLabels.qml", "AurelornMarker.qml"):
        shutil.copyfile(Path(__file__).with_name(name), output / name)
    (output / "manifest.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--source", type=Path,
                        default=Path.home() / ".config/omarchy/plugins/hancore.shibumi.workspaces")
    args = parser.parse_args()
    build(args.source, args.output)
