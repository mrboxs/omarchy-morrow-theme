"""Run with python3 extras/fastfetch/test_render.py. No live profile is needed."""
import json
import tomllib
import unittest
from unittest.mock import patch

import render


DATA = [
    ("I", "HARDWARE", [("CPU", "Sample CPU"), ("", "4 cores"), ("GPU 1", "A"), ("GPU 2", "B")]),
    ("II", "SOFTWARE", [("OS", "Omarchy"), ("Packages", "123"), ("WM", "Hyprland"),
                        ("Theme", "Aurelorn"), ("Terminal", "foot 1.28.0"), ("Font", "JetBrainsMono Nerd Font")]),
    ("III", "AGE / UPTIME / UPDATE", [("Uptime", "4h 23m")]),
]


class Fastfetch(unittest.TestCase):
    def test_terminal_uses_native_detection_inside_the_command_module(self):
        with (
            patch.object(render, "time_modules", return_value=[]),
            patch.object(render, "output", return_value="Terminal\tghostty 1.4\nFont\tMono") as output,
        ):
            software = render.chapters()[1][2]
        options = output.call_args.kwargs
        self.assertIn({"type": "terminal", "key": "Terminal"}, json.loads(options["data"])["modules"])
        self.assertEqual(options["env"]["FFTS_IGNORE_PARENT"], "1")
        self.assertEqual(software, [("Terminal", "ghostty 1.4"), ("Font", "Mono")])

    def test_group_colors_and_alignment(self):
        palette = tomllib.loads((render.ASSETS / "colors.toml").read_text())
        output = render.render(DATA, 80, 32)
        for role, labels in (("green", ("CPU", "GPU 1", "GPU 2")), ("yellow", ("OS", "Packages", "Uptime")),
                             ("cyan", ("WM", "Theme", "Terminal", "Font"))):
            rgb = ";".join(map(str, bytes.fromhex(palette[role][1:])))
            for label in labels:
                self.assertRegex(output, rf"\x1b\[38;2;{rgb}m\S  {label} *\x1b\[0m")
        plain = render.ANSI.sub("", output)
        self.assertNotIn("│", plain)
        self.assertIn("─", plain)
        lines = plain.splitlines()
        self.assertEqual(len({line.index(" · ") for line in lines if " · " in line}), 1)
        self.assertEqual(next(s for s in lines if "4 cores" in s).index("4 cores"),
                         next(s for s in lines if "Sample CPU" in s).index("Sample CPU"))

    def test_narrow_wide_and_ascii(self):
        for columns in (24, 29, 54, 55, 56, 57, 80, 109, 110, 120):
            for ascii_only in (True, False):
                with self.subTest(columns=columns, ascii=ascii_only):
                    text = render.render(DATA, columns, 32, color=False, ascii_only=ascii_only)
                    self.assertNotIn("\033", text)
                    self.assertIn("Terminal", text)
                    self.assertIn("foot 1.28.0", text)
                    self.assertLessEqual(max(map(render.cells, text.splitlines())), columns)
                    self.assertEqual("/##\\" in text, columns >= 110)
                    if ascii_only:
                        self.assertTrue(text.isascii())
                        if columns < 110:
                            self.assertNotIn("|", text)


if __name__ == "__main__":
    unittest.main()
