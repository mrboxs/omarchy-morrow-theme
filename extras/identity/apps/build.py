"""Derive the private dock from the locally installed Omarchy version."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
QSB = Path("/usr/lib/qt6/bin/qsb")


def tint_icons(qml, dock, ids):
    # Match only the app images, including the drag preview and both sides of
    # the dock crossfade. Leave unrelated artwork in future versions alone.
    def replace(match):
        indent = match["indent"]
        return (f"{indent}AurelornIcon {{\n"
                f"{indent}  papercraft: {dock} ? {dock}.papercraft : null\n")

    for anchor in ids:
        pattern = rf"^(?P<indent> +)Image {{\n(?= +{re.escape(anchor)}$)"
        qml, count = re.subn(pattern, replace, qml, flags=re.MULTILINE)
        if count != 1:
            raise SystemExit("Unsupported app icon layout. The original dock was left intact.")
    return qml


def build_tint(target):
    for name in ("AurelornIcon.qml", "Papercraft.qml"):
        shutil.copyfile(HERE / name, target / name)
    if QSB.is_file():
        subprocess.run([QSB, "--qt6", HERE / "icon-tint.frag", "-o", target / "icon-tint.frag.qsb"],
                       check=True)
        shutil.copyfile(HERE / "IconTint.qml", target / "IconTint.qml")
    else:
        # Qt Quick Effects ships with Omarchy even without the shader tools.
        (target / "IconTint.qml").write_text("""import QtQuick.Effects
import qs.Commons as Commons

MultiEffect {
  colorization: 1
  colorizationColor: Commons.Color.warning
  brightness: 0.06
}
""")


def build(target):
    source = Path(os.environ.get("OMARCHY_PATH", "/usr/share/omarchy")) / "shell/plugins/dock"
    manifest = json.loads((source / "manifest.json").read_text())
    grid = (source / "AppGrid.qml").read_text()
    dock = (source / "Dock.qml").read_text()
    # The local service API exposes neither shell.appLibrary nor shellConfig.
    # Use the installed shell's own application scanner and read its dock keys.
    begin = "  readonly property var appLibrary:"
    finish = "  readonly property string position:"
    before, first, body = dock.partition(begin)
    properties, last, after = body.partition(finish)
    if not first or not last or "defaultDockConfig:" not in properties or len(properties) > 600:
        raise SystemExit("Unsupported dock settings. The original dock was left intact.")
    # Replace the decorative search field. Refuse unknown grid layouts.
    start = "        Rectangle {\n          x: root.cellGutter\n"
    end = "\n        Item {\n          width: parent.width\n          height: parent.height - root.headerHeight"
    head, found, rest = grid.partition(start)
    header, stop, tail = rest.partition(end)
    if (manifest["id"] != "omarchy.dock" or not found or not stop
            or 'Commons.I18n.t("dock.searchApps")' not in header or len(header) > 1500):
        raise SystemExit("Unsupported Omarchy dock layout. The original dock was left intact.")
    tail = tint_icons(tail, "root.dock", ("id: icon", "visible: root.dragging && !!root.dragEntry"))
    window = tint_icons((source / "DockWindow.qml").read_text(), "window.dock",
                        ("id: previous", "id: current"))
    manifest.update(id="aurelorn.dock", name="Aurelorn Apps")
    manifest.setdefault("omarchy", {})["clonedFrom"] = "omarchy.dock"
    shutil.copytree(source, target)
    build_tint(target)
    (target / "DockWindow.qml").write_text(window)
    for filename in ("AppLibrary.qml", "AppSearch.js"):
        shutil.copyfile(source.parents[1] / "services" / filename, target / filename)
    shutil.copyfile(HERE / "DockSettings.qml", target / "DockSettings.qml")
    (target / "Dock.qml").write_text(before + """  readonly property AppLibrary appLibrary: AppLibrary { shell: root.shell }
  readonly property Papercraft papercraft: Papercraft { library: root.appLibrary }
  DockSettings {
    id: preferences
    path: Quickshell.env("HOME") + "/.config/omarchy/shell.json"
  }
  DockSettings {
    id: defaults
    path: Quickshell.env("OMARCHY_PATH") + "/config/omarchy/shell.json"
  }
  readonly property var dockConfig: preferences.dock || defaults.dock || ({})
  readonly property var defaultDockConfig: defaults.dock || ({})
""" + finish + after)
    shutil.copyfile(HERE / "AurelornSearch.qml", target / "AurelornSearch.qml")
    (target / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    (target / "AppGrid.qml").write_text(head + """        AurelornSearch {
          x: root.cellGutter
          width: parent.width - root.cellGutter * 2
          height: root.headerHeight
          query: root.filterText
          gap: root.headerSpacing
        }
""" + end + tail)


if __name__ == "__main__":
    build(Path(sys.argv[1]))
