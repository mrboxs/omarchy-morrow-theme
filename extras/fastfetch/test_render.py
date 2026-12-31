"""Run with python3 extras/fastfetch/test_render.py. No live profile is needed."""
import json
import tomllib
import unittest
from unittest.mock import patch

import render


DATA = [
    ("I", "HARDWARE", [("CPU", "Sample CPU"), ("", "4 cores"), ("GPU 1", "A"), ("GPU 2", "B")]),
    ("II", "SOFTWARE", [("OS", "Omarchy"), ("Packages", "123"), ("WM", "Hyprland"),
                        ("Theme", "Morrow"), ("Terminal", "foot 1.28.0"), ("Font", "JetBrainsMono Nerd Font")]),
    ("III", "TIME", [("Uptime", "4h 23m")]),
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
        gold = render.rgb("accent")
        for role, labels in (("bright_magenta", ("CPU", "GPU 1", "GPU 2")),
                             ("magenta", ("OS", "Packages", "Theme", "Terminal", "Font")),
                             ("bright_yellow", ("Uptime",))):
            rgb = ";".join(map(str, bytes.fromhex(palette[role][1:])))
            for label in labels:
                self.assertRegex(output, rf"\x1b\[38;2;{gold}m\S  \x1b\[0m\x1b\[38;2;{rgb}m{label}\x1b\[0m")
        plain = render.ANSI.sub("", output)
        for heading in ("I   HARDWARE", "II   SOFTWARE", "III   TIME"):
            self.assertIn("◆  " + heading + "  ◆", plain)
        lines = plain.splitlines()
        self.assertEqual({line.index("◇  ") for line in lines if "◇  " in line}, {41})
        self.assertEqual(next(s for s in lines if "4 cores" in s).index("4 cores"),
                         next(s for s in lines if "Sample CPU" in s).index("Sample CPU"))

    def test_illustrations_and_about(self):
        for about in (True, False):
            for columns, height in ((48, 0), (71, 0), (72, 11), (80, 11), (109, 11), (110, 21)):
                result = render.render(DATA, columns, 32, about=about)
                self.assertEqual("▀" in result, bool(height))
                if height:
                    art_width = 43 if columns >= 110 else 23
                    art = list(render.illustration(art_width, about, False, lambda text, tone: text))
                    self.assertEqual(len(art), height)
                    self.assertTrue(all(render.cells(render.ANSI.sub("", row)) == art_width for row in art))
                self.assertIn("M O R R O W" if columns < 110 else "M  O  R  R  O  W", render.ANSI.sub("", result))
                self.assertEqual("The day we left unwritten." in result, columns >= 110 or (about and columns < 72))
        self.assertIn("<#*#>", render.render(DATA, 110, 32, color=False))
        turn = render.render(DATA, 110, 32, color=False, about=True)
        self.assertIn("_..-------.._", turn)
        self.assertNotIn("<#*#>", turn)
        self.assertIn("The day we left unwritten.", (render.ASSETS / "about.txt").read_text())
        self.assertLess(len(render.render(DATA, 110, 24).splitlines()), 24)

    def test_empty_and_multiple_gpu_data(self):
        raw = "PC\t\nGPU 1\tCard A\nGPU 2\tCard B\nHost\t  \nFont\tMono\nUptime\t3 days"
        with patch.object(render, "output", return_value=raw), patch.object(render, "time_modules", return_value=[]):
            data = render.chapters()
        self.assertEqual(data[0][2], [("GPU 1", "Card A"), ("GPU 2", "Card B")])
        self.assertEqual(data[1][2], [("Font", "Mono")])
        self.assertEqual(data[2][2], [("Uptime", "3 days")])
        for columns in (32, 48, 80, 110):
            plain = render.render([("I", "HARDWARE", [("PC", ""), ("GPU", None)])], columns, 32, color=False)
            self.assertIn("No system data", plain)
            self.assertNotIn("HARDWARE", plain)

    def test_meters(self):
        self.assertEqual(render.meter("128.5 / 476.9 GiB"), 3)
        self.assertEqual(render.meter("768 MiB / 1 GiB"), 8)
        self.assertIsNone(render.meter("12 GiB / 0 GiB"))
        self.assertIsNone(render.meter("not available"))
        rows = [("I", "HARDWARE", [("Disk", "128.5 GiB / 476.9 GiB"), ("Memory", "6.4 GiB / 31.2 GiB")])]
        plain = render.render(rows, 110, 32, color=False)
        self.assertIn("128.5 / 476.9 GiB", plain)
        self.assertIn("━━━───────", plain)
        self.assertIn("━━────────", plain)

    def test_every_width_and_long_values(self):
        data = [("I", "HARDWARE", [("PC", "端末" * 23), ("GPU 10", "G" * 104)]),
                ("II", "SOFTWARE", [("Host", "e\u0301" * 51), ("Theme", "Very long name " * 9)])]
        for columns in range(24, 151):
            for ascii_only in (True, False):
                text = render.ANSI.sub("", render.render(data, columns, 32, ascii_only=ascii_only))
                self.assertLessEqual(max(map(render.cells, text.splitlines())), columns, columns)
                if ascii_only:
                    self.assertTrue(text.isascii())
                else:
                    self.assertEqual(text.count("端"), 23)
                self.assertEqual(text.count("G"), 105)

    def test_narrow_wide_and_ascii(self):
        for columns in (24, 29, 54, 55, 56, 57, 80, 109, 110, 120):
            for ascii_only in (True, False):
                with self.subTest(columns=columns, ascii=ascii_only):
                    text = render.render(DATA, columns, 32, color=False, ascii_only=ascii_only)
                    self.assertNotIn("\033", text)
                    self.assertIn("Terminal", text)
                    self.assertIn("foot 1.28.0", text)
                    self.assertLessEqual(max(map(render.cells, text.splitlines())), columns)
                    self.assertEqual("<#*#>" in text, columns >= 110)
                    self.assertEqual("<===<#>===>" in text, 72 <= columns < 110)
                    if ascii_only:
                        self.assertTrue(text.isascii())


if __name__ == "__main__":
    unittest.main()
