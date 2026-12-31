"""Check private views and theme boundaries in temporary profiles."""
from copy import deepcopy
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import tomllib
import unittest

from activate import shell_settings
from apps import build as apps
from desktop import build, settings
from install import package_view

ROOT = Path(__file__).resolve().parents[2]


class Desktop(unittest.TestCase):
    def setUp(self):
        self.plugins = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for module in settings.CLONES:
            folder = self.plugins / ("morrow." + module)
            folder.mkdir()
            (folder / "manifest.json").write_text("{}")
        self.state = {
            "order": {"left": ["G1", "G2", "G3", "G4", "G5", "G6", "G7", ""],
                      "center": ["G8"], "right": ["G9", "G10", "G11", "G14", "G12", "G13", "G15"]},
            "workspace": {"mode": "active", "style": "numbers"},
            "presentation": {"shellStyle": "shibumi"},
            "widgets": {"G12": {"enabledV1": False, "enabledV2": True}},
        }
        self.config = {
            "bar": {"id": "hancore.shibumi.bar", "layout": {
                "left": [{"id": "hancore.shibumi.workspaces"}], "center": [], "right": []}},
            "plugins": [{"id": "hancore.shibumi.state", "shibumi": self.state},
                        {"id": "omarchy.menu", "settings": {"language": "en"}}],
        }
        self.saved = {}

    def enter(self):
        shell_settings(self.config, self.saved, True)
        settings.activate(self.config, self.plugins, self.saved)

    def leave(self):
        shell_settings(self.config, self.saved, False)

    def test_shell_views_leave_bar_and_workspace_preferences_alone(self):
        before = deepcopy(self.config)
        self.enter()
        self.assertEqual(self.config["bar"], before["bar"])
        self.assertEqual(self.config["plugins"][0], before["plugins"][0])
        self.assertEqual(self.saved["panels"], list(settings.CLONES))
        self.assertIn({"id": "morrow.menu", "settings": {"language": "en"}}, self.config["plugins"])
        active = deepcopy(self.config)
        settings.activate(self.config, self.plugins, self.saved)
        self.assertEqual(self.config, active)
        self.leave()
        self.assertEqual(self.config, before)

    def test_custom_provider_and_user_changes_survive(self):
        self.config["disabledPlugins"] = ["omarchy.notifications"]
        self.config["plugins"].append({"id": "personal.notifications"})
        self.config["cloneSourceRestores"] = ["personal.notifications"]
        self.enter()
        self.assertNotIn("notifications", self.saved["panels"])
        self.state["workspace"]["mode"] = "8"
        self.state["order"]["left"][:2] = self.state["order"]["left"][:2][::-1]
        self.config["plugins"].append({"id": "personal.new"})
        self.leave()
        self.assertIn({"id": "personal.new"}, self.config["plugins"])
        self.assertEqual(self.state["workspace"]["mode"], "8")
        self.assertEqual(self.state["order"]["left"][:2], ["G2", "G1"])
        self.assertEqual(self.config["disabledPlugins"], ["omarchy.notifications"])
        self.assertEqual(self.config["cloneSourceRestores"], ["personal.notifications"])

    def test_late_panel_install(self):
        before = deepcopy(self.config)
        manifest = self.plugins / "morrow.notifications/manifest.json"
        manifest.unlink()
        self.enter()
        self.assertNotIn("notifications", self.saved["panels"])
        manifest.write_text("{}")
        settings.activate(self.config, self.plugins, self.saved)
        self.assertIn("notifications", self.saved["panels"])
        self.leave()
        self.assertEqual(self.config, before)

    def test_disabled_dock_does_not_leave_empty_settings(self):
        self.config = {"disabledPlugins": ["omarchy.dock"]}
        self.enter()
        self.assertIn("omarchy.osd", self.config["disabledPlugins"])
        self.leave()
        self.assertEqual(self.config, {"disabledPlugins": ["omarchy.dock"]})


class Views(unittest.TestCase):
    def test_updated_import_changes_the_entry_url(self):
        def entry(label_size):
            root = Path(self.enterContext(tempfile.TemporaryDirectory()))
            (root / "manifest.json").write_text('{"entryPoints": {"service": "Dock.qml"}}')
            (root / "Dock.qml").write_text("AppGrid {}")
            (root / "AppGrid.qml").write_text(f"Text {{ font.pixelSize: {label_size} }}")
            package_view(root)
            path = json.loads((root / "manifest.json").read_text())["entryPoints"]["service"]
            self.assertTrue((root / path).with_name("AppGrid.qml").is_file())
            return path

        self.assertEqual(entry("14"), entry("14"))
        self.assertNotEqual(entry("14"), entry("Style.font.title"))

    def test_borrowed_light(self):
        controls = tomllib.loads((ROOT / "shell.controls.toml").read_text())["controls"]
        self.assertEqual((controls["hover-cursor-border-width"], controls["focus-border-width"]), (1, 2))
        self.assertEqual((controls["hover-cursor-fill-alpha"], controls["selected-fill-alpha"]), (.13, .14))
        self.assertEqual(controls["selected-color"], "#FFE2A7")
        self.assertEqual(controls["selection-color"], "#5D4384")

    def test_unsupported_view_fails_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            file = Path(temp) / "Osd.qml"
            file.write_text("changed")
            with self.assertRaises(SystemExit):
                build.osd(Path(temp))
            self.assertEqual(file.read_text(), "changed")

    @unittest.skipUnless(build.SHELL.is_dir(), "Needs the packaged Omarchy Shell")
    def test_centered_popups_keep_the_shell_scrim(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        menu = build.clone("menu", root)
        build.menu(menu)
        apps.build(root / "Apps")
        # The overlay covers the desktop. Only the decorated card is transparent.
        for path, scrim in [(menu / "Menu.qml", "root.scrim"),
                            (root / "Apps/AppGrid.qml", "Commons.Color.menu.scrim")]:
            overlay = path.read_text().split("  OverlayWindow {", 1)[1]
            backdrop, card = overlay.split("    BorderSurface {\n      id: card", 1)
            self.assertIn(f"anchors.fill: parent\n      color: {scrim}", backdrop)
            if path.name == "Menu.qml":
                self.assertIn("anchors.horizontalCenter: parent.horizontalCenter\n      y: panel.effectiveCardTop", card)
                self.assertIn("Math.round((height - root.cardHeight) / 2)", backdrop)
            else:
                self.assertIn("anchors.centerIn: parent", card.split("MoonlitArch {", 1)[0])
                self.assertIn("opacity: root.dragging ? 0 : 1", backdrop)
        theme = tomllib.loads((ROOT / "shell.menu.toml").read_text())["menu"]
        self.assertEqual(theme["scrim-alpha"], 0.5)

    @unittest.skipUnless(shutil.which("quickshell") and build.SHELL.is_dir(), "Needs Omarchy and Quickshell")
    def test_live_text_size(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for module in ("Commons", "Ui"):
            (root / module).symlink_to(build.SHELL / module)
        apps.build(root / "Apps")
        build.osd(build.clone("osd", root))
        # Only the Wayland surface needs a stand-in. Exercise the generated
        # grid, Qt font metrics and Omarchy Style together without a session.
        grid = build.View(root / "Apps/AppGrid.qml")
        grid.section("  OverlayWindow {", "    Rectangle {", """  readonly property alias popup: card
  Item {
    id: panel
    anchors.fill: parent
""")
        grid.save()
        (root / "shell.qml").write_text("""import QtQuick
import QtQuick.Shapes
import Quickshell
import qs.Commons
import "Apps"
import "morrow.osd"
ShellRoot {
  AppGrid {
    id: grid
    filterText: "Scale test"
    LunaOsd {
      id: osd
      property int percent: 75
      osd: ({iconKey: "volume", message: percent + "%", value: percent, maxValue: 100, opened: false})
    }
  }
  function starAtEndpoint(percent) {
    osd.percent = percent
    const track = osd.children.find(child => child instanceof LunaLevel)
    const star = track.children.find(child => child instanceof Shape)
    const bounds = star.boundingRect
    const center = star.mapToItem(grid, bounds.x + bounds.width / 2, bounds.y + bounds.height / 2)
    const end = track.mapToItem(grid, track.width * percent / 100, track.height / 2)
    return bounds.width > 0 && Math.hypot(center.x - end.x, center.y - end.y) < 0.01
  }
  function querySize(item) {
    if (item.text === grid.filterText) return item.font.pixelSize
    for (const child of item.children) {
      const size = querySize(child)
      if (size) return size
    }
    return 0
  }
  Component.onCompleted: Qt.callLater(measure)
  function measure() {
    for (const [w, h] of [[1366, 768], [1920, 1080]]) {
      grid.width = w
      grid.height = h
      const samples = {}
      for (const size of [9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, "reset"]) {
        Style.applyShellValues(size === "reset" ? {} : {"font.base-size": size})
        samples[size] = {
          card: [grid.cardWidth, grid.cardHeight], grid: [grid.columns, grid.visibleRows],
          center: [grid.popup.x + grid.popup.width / 2, grid.popup.y + grid.popup.height / 2],
          aligned: [0, 25, 38, 50, 75, 100].every(starAtEndpoint),
          label: grid.labelHeight, icon: grid.iconSize, query: querySize(grid), osd: osd.scale,
          free: grid.cellHeight - grid.labelHeight - grid.iconSize - grid.cellPadding - grid.labelGap
        }
      }
      console.log("Layout", JSON.stringify({w, h, samples}))
    }
    Qt.quit()
  }
}
""")
        env = dict(HOME=str(root), XDG_RUNTIME_DIR=str(root), PATH=os.environ["PATH"],
                   QT_QPA_PLATFORM="offscreen")
        result = subprocess.run(["quickshell", "-n", "-p", root, "--no-color"], env=env,
                                capture_output=True, text=True, timeout=10)
        log = result.stdout + result.stderr
        screens = [json.loads(line.split("qml: Layout ")[1]) for line in log.splitlines() if "qml: Layout " in line]
        self.assertEqual(len(screens), 2, log)
        for screen in screens:
            samples = screen["samples"]
            self.assertEqual(samples["12"], samples["reset"])
            self.assertEqual(samples["12"]["card"], [646, 570])
            self.assertLess(samples["9"]["label"], samples["12"]["label"])
            self.assertLess(samples["12"]["label"], samples["20"]["label"])
            for size in range(9, 21):
                with self.subTest(size=size, height=screen["h"]):
                    sample = samples[str(size)]
                    self.assertEqual(sample["grid"], [5, 3])
                    self.assertEqual(sample["card"][0] % 2, 0)
                    self.assertEqual(sample["center"][0], screen["w"] / 2)
                    self.assertAlmostEqual(sample["center"][1], screen["h"] / 2, delta=0.5)
                    self.assertTrue(sample["aligned"])
                    self.assertLess(sample["card"][0], screen["w"])
                    self.assertLess(sample["card"][1], screen["h"])
                    self.assertGreaterEqual(sample["free"], 0)
                    self.assertGreater(sample["icon"], 0)
                    self.assertEqual(sample["query"], (15 * size + 6) // 12)
                    self.assertAlmostEqual(sample["osd"], size / 12)

    @unittest.skipUnless(build.SHELL.is_dir(), "Needs the packaged Omarchy Shell")
    def test_native_delivery_and_action_handling(self):
        with tempfile.TemporaryDirectory() as temp:
            target = build.clone("notifications", Path(temp))
            build.notifications(target)
            for name in ("Delivery.js", "Security.js", "Markup.js", "DeedButton.qml", "Layout.js"):
                self.assertEqual((target / name).read_bytes(),
                                 (build.SHELL / "plugins/notifications" / name).read_bytes())
            manifest = json.loads((target / "manifest.json").read_bytes())
            self.assertEqual(manifest["omarchy"]["clonedFrom"], "omarchy.notifications")


if __name__ == "__main__":
    unittest.main()
