"""Exercise the V1 layout swap without reading or changing the user's shell."""

import unittest
from copy import deepcopy

import settings


class WorkspaceSettings(unittest.TestCase):
    def setUp(self):
        self.state = {
            "presentation": {"shellStyle": "shibumi"},
            "workspace": {"style": "numbers", "mode": "active"},
            "order": {"left": ["G1", "G2", "G3"], "center": ["G8"], "right": []},
            "v2Layout": {"left": ["G1", "G2", ""]},
            "v3Layout": {"left": ["G1", "G2"]},
        }
        self.config = {
            "bar": {"id": "hancore.shibumi.bar", "layout": {
                "left": [{"id": "hancore.shibumi.workspaces"}]}},
            "plugins": [{"id": "hancore.shibumi.state", "shibumi": self.state}],
        }

    def test_roundtrip(self):
        initial = deepcopy(self.config)
        saved = settings.activate(self.config)
        self.assertIsNotNone(saved)
        self.assertIsNone(settings.activate(self.config))
        self.assertEqual(self.state["order"]["left"], ["G1", settings.GROUP, "G3"])
        self.assertEqual(self.state["order"]["parked"], ["G2"])
        self.assertFalse(self.state["widgets"]["G2"]["enabledV1"])
        self.assertFalse(self.state["widgets"][settings.GROUP]["enabledV2"])
        # Shibumi can assign an empty slot when switching bar variants.
        self.state["v2Layout"]["left"][-1] = settings.GROUP
        self.state["v3Layout"]["left"].append(settings.GROUP)
        settings.deactivate(self.config, saved)
        self.assertEqual(self.config, initial)

    def test_reordering_survives(self):
        self.state["widgets"] = {"G2": {"enabledV1": True, "enabledV2": False}}
        saved = settings.activate(self.config)
        self.state["order"]["left"] = ["G3", "G1", settings.GROUP]
        self.state["widgets"]["G2"]["color"] = "color04"
        settings.deactivate(self.config, saved)
        self.assertEqual(self.state["order"]["left"], ["G3", "G1", "G2"])
        self.assertEqual(self.state["widgets"]["G2"],
                         {"enabledV1": True, "enabledV2": False, "color": "color04"})

    def test_skip_disabled_or_unsupported_layouts(self):
        for override in ({"widgets": {"G2": {"enabledV1": False}}},
                         {"workspace": {"style": "rings"}},
                         {"presentation": {"shellStyle": "light"}}):
            config = deepcopy(self.config)
            config["plugins"][0]["shibumi"].update(override)
            original = deepcopy(config)
            self.assertIsNone(settings.activate(config))
            self.assertEqual(config, original)
