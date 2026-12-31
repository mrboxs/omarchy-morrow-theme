"""Check private views and theme boundaries in temporary profiles."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import tomllib
import unittest

from activate import shell_settings
from desktop import build, settings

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
