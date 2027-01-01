"""Check the desktop hooks and the cursor build without touching a live session."""
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
from struct import unpack_from
import subprocess
import tempfile
import tomllib
import unittest
from unittest.mock import patch
from xml.etree import ElementTree
from zipfile import ZipFile

from PIL import Image

import activate
from apps import build as apps
from cursors import build as cursors

ROOT = Path(__file__).resolve().parents[2]
OMARCHY = activate.SHELL_DEFAULTS.parents[2]


class AppIcons(unittest.TestCase):
    @unittest.skipUnless((OMARCHY / "icons/papercraft").is_dir(), "Needs Omarchy Papercraft")
    def test_borrowed_light_templates(self):
        palette = tomllib.loads((ROOT / "colors.toml").read_text())
        roles = ("main", "main_end", "mark", "paper", "body", "edge", "ink", "shadow", "contrast")
        self.assertEqual([palette["icon_" + k] for k in roles],
                         ["#8D58FF", "#FFE2A7", "#FFE2A7", "#3C2659", "#382853",
                          "#997CC4", "#EDE6F2", "#120E22", "#F6EBFE"])
        home = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="morrow papercraft ")))
        templates, icons = OMARCHY / "icons/papercraft", home / "icons"
        icons.mkdir()
        subprocess.run([OMARCHY / "bin/omarchy-theme-set-templates", "--icons", ROOT, icons, templates],
                       check=True, env={"HOME": home, "OMARCHY_PATH": OMARCHY, "PATH": f"{OMARCHY}/bin:/usr/bin"})
        self.assertEqual({p.name for p in icons.glob("*.svg")}, {p.stem for p in templates.glob("*.svg.tpl")})
        for path in icons.glob("*.svg"):
            self.assertNotIn("{{", path.read_text(), path.name)
        svg = ElementTree.parse(icons / "omarchy-terminal.svg")
        gradient = svg.findall(".//{*}linearGradient[@id='main']/{*}stop")
        self.assertEqual([s.get("stop-color").upper() for s in gradient], ["#8D58FF", "#FFE2A7"])

    def test_tint_without_developer_tools(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        with patch.object(apps, "QSB", root / "missing"):
            apps.build_tint(root)
        shader = "icon-tint.frag.qsb"
        self.assertEqual((root / shader).read_bytes(), (apps.HERE / shader).read_bytes())
        qml = (root / "IconTint.qml").read_text()
        for stop in ("#261639", "#7046DF", "#AB77ED", "#FFDD82", "#FFF0A8"):
            self.assertIn(stop, qml)

    def test_only_known_images_are_tinted(self):
        source = "  Image {\n    id: icon\n    mipmap: true\n  }\n"
        extra = "  Image {\n    id: banner\n  }\n"
        result = apps.tint_icons(source + extra, "root.dock", ("id: icon",))
        self.assertIn("MorrowIcon {", result)
        self.assertIn("mipmap: true", result)
        self.assertTrue(result.endswith(extra))
        for unknown in (extra, source * 2):
            with self.assertRaises(SystemExit):
                apps.tint_icons(unknown, "root.dock", ("id: icon",))

    @unittest.skipUnless(shutil.which("quickshell") and activate.SHELL_DEFAULTS.is_file(),
                         "Needs Omarchy and Quickshell")
    def test_papercraft_selection_and_user_icons(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="morrow icons ")))
        current = root / ".local/state/omarchy/current"
        links = root / "icons/hicolor/scalable/apps"
        links.mkdir(parents=True)
        (current / "icons").mkdir(parents=True)
        (links / "theme.svg").symlink_to(current / "icons/theme.svg")
        (links / "custom.svg").touch()
        shell = activate.SHELL_DEFAULTS.parents[2] / "shell"
        (root / "Commons").symlink_to(shell / "Commons")
        shutil.copyfile(apps.HERE / "Papercraft.qml", root / "Papercraft.qml")
        (root / "AppLibrary.qml").write_text("""import QtQuick
import Quickshell
QtObject {
  property string home: Quickshell.env("HOME")
  property string userIconsPath: home + "/icons/"
  property int themeRevision: 0
}
""")
        (root / "shell.qml").write_text("""import QtQuick
import Quickshell
import qs.Commons
ShellRoot {
  AppLibrary { id: lib }
  Papercraft { id: policy; library: lib }
  Timer {
    interval: 30
    running: true
    repeat: true
    onTriggered: {
      if (!policy.managed && !Quickshell.env("BYPASS")) return
      const url = Util.fileUrl(lib.userIconsPath + "hicolor/scalable/apps/")
      console.log("Tint:", policy.shouldTint(url + "theme.svg?theme=2"),
                  policy.shouldTint(url + "custom.svg?theme=2"),
                  policy.shouldTint("file:///usr/share/pixmaps/new.png"))
      Qt.quit()
    }
  }
}
""")
        for name in ("", "original", "arcade", "papercraft"):
            if name:
                (current / "icons.name").write_text(name + "\n")
            bypass = name in ("original", "arcade")
            env = dict(HOME=str(root), XDG_RUNTIME_DIR=str(root), PATH=os.environ["PATH"],
                       QT_QPA_PLATFORM="offscreen", BYPASS="1" if bypass else "")
            result = subprocess.run(["quickshell", "-p", root, "--no-color"], env=env,
                                    capture_output=True, text=True, timeout=8)
            expected = "false false false" if bypass else "false true true"
            self.assertIn("Tint: " + expected, result.stdout + result.stderr, name)


class Hooks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.theme = root / "current/theme.name"
        self.theme.parent.mkdir()
        self.theme.write_text("morrow")
        self.shell = root / "shell.json"
        self.shell.write_text('{"version": 1, "idle": {"screensaver": 150, "lock": 300}}')
        self.default = root / "icons/default/index.theme"
        self.enterContext(patch.multiple(
            activate, STATE=root, CONFIG=root, SHELL=self.shell, SAVED=root / "saved.json",
            DEFAULT=self.default, LAUNCHER=root / "bin/omarchy-launch-screensaver"))
        self.enterContext(patch.dict(os.environ, HYPRLAND_INSTANCE_SIGNATURE="test",
                                    HYPRCURSOR_THEME="previous", HYPRCURSOR_SIZE="32"))
        self.gtk = "previous"
        self.calls = []

        def mock_output(command, *args):
            if command == "hyprctl":
                self.calls.append(args)
                return "ok"
            self.assertEqual(command, "gsettings")
            if args[0] == "set":
                self.gtk = args[-1]
            return repr(self.gtk)

        self.enterContext(patch.object(activate, "output", mock_output))

    def test_theme_change(self):
        before = json.loads(self.shell.read_text())
        activate.sync()
        activate.sync("morrow")
        activate.sync("obsolete")
        self.assertTrue(self.default.is_symlink())
        self.assertEqual(self.gtk, "Morrow")
        self.assertEqual(self.calls, [("setcursor", "Morrow", "32")] * 2)
        current = json.loads(self.shell.read_text())
        self.assertEqual(current["plugins"], [{"id": "morrow.dock"}])
        current["dock"] = before["dock"] = {"pinned": ["custom"]}
        self.shell.write_text(json.dumps(current))
        self.theme.write_text("forest")
        activate.sync("forest")
        self.assertEqual(json.loads(self.shell.read_text()), before)
        self.assertFalse(self.default.is_symlink())
        self.assertEqual(self.gtk, "previous")
        self.assertEqual(self.calls[-1], ("setcursor", "previous", "32"))

    def test_respect_existing_preferences(self):
        self.default.parent.mkdir(parents=True)
        self.default.write_text("[Icon Theme]\nInherits=user\n")
        self.shell.write_text('{"disabledPlugins":["omarchy.dock"]}')
        before = self.shell.read_bytes()
        activate.sync()
        self.assertEqual(self.shell.read_bytes(), before)
        self.gtk = "custom"
        self.theme.unlink()
        activate.sync(remove=True)
        self.assertEqual(self.gtk, "custom")
        self.assertEqual(self.default.read_text(), "[Icon Theme]\nInherits=user\n")

    def test_upgrade_adds_menu_to_existing_panels_without_touching_the_bar(self):
        original = {"bar": {"layout": {"left": [{"id": "omarchy.menu"}, {"id": "omarchy.workspaces"}]}},
                    "plugins": []}
        self.shell.write_text(json.dumps(original))
        activate.sync()
        for name in ("notifications", "osd"):
            plugin = activate.CONFIG / f"plugins/morrow.{name}"
            plugin.mkdir(parents=True)
            (plugin / "manifest.json").write_text("{}")
        activate.sync()
        activate.sync()
        current = json.loads(self.shell.read_text())
        self.assertEqual(current["bar"], original["bar"])
        self.assertEqual([p["id"] for p in current["plugins"]],
                         ["morrow.dock", "morrow.notifications", "morrow.osd"])
        self.assertNotIn("omarchy.menu", current["disabledPlugins"])
        menu = activate.CONFIG / "plugins/morrow.menu"
        menu.mkdir()
        (menu / "manifest.json").write_text("{}")
        activate.sync()
        activate.sync()
        current["plugins"].append({"id": "morrow.menu"})
        self.assertEqual(json.loads(self.shell.read_text()), current)
        activate.sync(remove=True)
        self.assertEqual(json.loads(self.shell.read_text()), original)

    def test_bar_added_after_activation_stays_untouched(self):
        activate.sync()
        config = json.loads(self.shell.read_text())
        config["bar"] = {"id": "hancore.shibumi.bar", "layout": {
            "left": [{"id": "hancore.shibumi.workspaces"}]}}
        shibumi = {"presentation": {"shellStyle": "shibumi"},
                   "workspace": {"style": "dots"}, "order": {"left": ["G2"]}}
        config["plugins"].append({"id": "hancore.shibumi.state", "shibumi": shibumi})
        self.shell.write_text(json.dumps(config))
        plugin = activate.CONFIG / "plugins/morrow.workspaces"
        plugin.mkdir(parents=True)
        (plugin / "manifest.json").write_text("{}")

        # Stale widgets must never be activated, even with numeric labels.
        activate.sync()
        self.assertEqual(json.loads(self.shell.read_text()), config)
        shibumi["workspace"]["style"] = "numbers"
        self.shell.write_text(json.dumps(config))
        activate.sync()
        activate.sync("morrow")
        self.assertEqual(json.loads(self.shell.read_text()), config)
        activate.sync(remove=True)
        restored = json.loads(self.shell.read_text())
        self.assertEqual(restored["plugins"], config["plugins"][1:])
        self.assertEqual(restored["bar"], config["bar"])
        self.assertNotIn("disabledPlugins", restored)
        self.assertEqual(self.gtk, "previous")

    def test_default_only_shell(self):
        defaults = self.shell.with_name("packaged.json")
        self.shell.rename(defaults)
        before = defaults.read_bytes()
        with patch.object(activate, "SHELL_DEFAULTS", defaults):
            activate.sync()
            self.assertEqual(json.loads(self.shell.read_text())["plugins"], [{"id": "morrow.dock"}])
            activate.sync(remove=True)
            self.assertFalse(self.shell.exists())

            activate.sync()
            config = json.loads(self.shell.read_text())
            config["dock"] = {"pinned": ["custom"]}
            self.shell.write_text(json.dumps(config))
            activate.sync(remove=True)
            restored = json.loads(before)
            restored["dock"] = config["dock"]
            self.assertEqual(json.loads(self.shell.read_text()), restored)
        self.assertEqual(defaults.read_bytes(), before)


class CursorFormats(unittest.TestCase):
    def test_final_pixel_masters(self):
        # Covers the transparent Default orbit and the right-cuff revision of
        # Pointer, Grab and Grabbing at all sizes, before premultiplication.
        files = sorted(cursors.ASSETS.glob("*/*.png"))
        self.assertEqual(len(files), 84)
        digest = hashlib.sha256(b"".join(path.read_bytes() for path in files)).hexdigest()
        self.assertEqual(digest, "ab7ca0a7575e7d3defe8f44ef7ebefe7df5c48cc3fe499c1e47b69f7e41e553a")

    def test_artwork_and_hotspots(self):
        artwork = cursors.artwork()
        self.assertEqual(len(artwork), 28)
        badges = {"Context Menu", "Progress", "Help", "Copy", "Alias", "No Drop", "DND Ask"}
        for index, size in enumerate(cursors.SIZES):
            seen = set()
            tip = {24: (1, 1), 32: (1, 1), 48: (2, 2)}[size]
            images = {name: list(cursors.frames(name, data, static=True))[index][0]
                      for name, data in artwork.items()}
            upper = (0, 0, size, size // 3)
            reference = images["Default"].crop(upper).tobytes()
            for name, image in images.items():
                with self.subTest(size=size, name=name):
                    alpha = image.getchannel("A")
                    left, top, right, bottom = alpha.getbbox()
                    self.assertGreaterEqual(min(left, top, size - right, size - bottom), 1)
                    hotspot = tuple(artwork[name]["hot"][str(size)])
                    self.assertGreaterEqual(alpha.getpixel(hotspot), 207)
                    if name == "Default" or name in badges:
                        self.assertEqual(hotspot, tip)
                        # The badges must never shift or redraw the upper part of the arrow.
                        self.assertEqual(image.crop(upper).tobytes(), reference)
                    elif name == "Up Arrow":
                        self.assertEqual(hotspot, (size // 2, tip[1]))
                    elif name == "Pointer":
                        self.assertEqual(hotspot, (size * 3 // 8, tip[1]))
                    elif name in ("Busy", "Grab", "Grabbing"):
                        self.assertEqual(hotspot, (size // 2, size // 2))
                    seen.add(image.tobytes())
            self.assertEqual(len(seen), 28)

    def test_cursor_names_and_aliases(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            cursors.build(root, static=True)
            xdir, hdir = root / "cursors", root / "hyprcursors"
            xnames = {p.name: p.resolve(strict=True).name for p in xdir.iterdir()}
            hnames = {}
            for path in hdir.glob("*.hlc"):
                with ZipFile(path) as archive:
                    meta = archive.read("meta.hl").decode().splitlines()
                aliases = [line.split(" = ")[1] for line in meta if line.startswith("define_override")]
                for name in [path.stem, *aliases]:
                    self.assertNotIn(name, hnames)
                    hnames[name] = path.stem
            self.assertEqual(xnames, hnames)
            self.assertEqual(len(xnames), 28 + 136 + 1)  # plus the hidden cursor

            # Independent expectations for all Wayland v2 shapes and Qt aliases.
            roles = {
                "left_ptr": "default left_arrow",
                "move": "all-resize dnd-move",
                "nesw-resize": "ne-resize sw-resize size_bdiag fd_double_arrow",
                "nwse-resize": "nw-resize se-resize size_fdiag bd_double_arrow",
                "ew-resize": "e-resize w-resize h_double_arrow size_hor",
                "up_arrow": "n-resize top_side center_ptr",
                "ns-resize": "s-resize v_double_arrow size_ver",
                "col-resize": "split_h",
                "row-resize": "split_v",
                "progress": "half-busy left_ptr_watch",
                "wait": "watch",
                "alias": "dnd-link link",
                "copy": "dnd-copy",
                "no-drop": "dnd-none",
                "grab": "openhand 9d800788f1b08800ae810202380a0822",
                "grabbing": "closedhand",
                "pointer": "pointing_hand",
            }
            others = ("context-menu help cell crosshair text vertical-text "
                      "not-allowed all-scroll zoom-in zoom-out dnd-ask").split()
            self.assertEqual(set(xnames.values()), set(roles) | set(others) | {"blank"})
            for primary in set(roles) | set(others):
                for name in [primary, *roles.get(primary, "").split()]:
                    self.assertEqual(xnames[name], primary)
                    self.assertEqual(xnames[name.replace("-", "_")], primary)

    def test_blank_cursor_is_transparent(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            cursors.build(root, static=True)
            binary = (root / "cursors/blank").read_bytes()
            with ZipFile(root / "hyprcursors/blank.hlc") as archive:
                for i, size in enumerate(cursors.SIZES):
                    offset, = unpack_from("<I", binary, 24 + 12 * i)
                    self.assertEqual(unpack_from("<5I", binary, offset + 16), (size, size, 0, 0, 0))
                    self.assertEqual(binary[offset + 36:offset + 36 + size * size * 4], bytes(size * size * 4))
                    png = Image.open(io.BytesIO(archive.read(f"{i:03d}.png")))
                    self.assertEqual(png.size, (size, size))
                    self.assertIsNone(png.getchannel("A").getbbox())

    def test_zoom_cursors_are_distinct_from_crosshair(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            cursors.build(root, static=True)
            xdir, hdir = root / "cursors", root / "hyprcursors"
            names = ("crosshair", "zoom-in", "zoom-out")
            self.assertEqual(len({(xdir / name).read_bytes() for name in names}), 3)
            for name in names:
                with ZipFile(hdir / (name + ".hlc")) as archive:
                    meta = archive.read("meta.hl").decode().splitlines()
                    if name == "crosshair":
                        self.assertFalse(any(row.startswith("define_override = zoom") for row in meta))
                        continue
                    alias = name.replace("-", "_")
                    self.assertEqual((xdir / alias).resolve(), xdir / name)
                    self.assertIn("define_override = " + alias, meta)
                    binary = (xdir / name).read_bytes()
                    for i, size in enumerate(cursors.SIZES):
                        image = Image.open(io.BytesIO(archive.read(f"{i:03d}.png")))
                        center = size * 3 // 8
                        chunk, = unpack_from("<I", binary, 24 + 12 * i)
                        self.assertEqual(unpack_from("<2I", binary, chunk + 24), (center, center))
                        offset = size // 12
                        # Both lenses have the horizontal bar. Only Zoom In has a vertical bar.
                        self.assertGreater(image.getpixel((center + offset, center))[0], 180)
                        self.assertEqual(image.getpixel((center, center - offset))[0] > 180,
                                         name == "zoom-in")

    def test_match_pixels_hotspots_and_delays(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            cursors.build(root, static=False)
            for shape, data in cursors.artwork().items():
                primary = data["primary"]
                binary = (root / "cursors" / primary).read_bytes()
                count = 16 if shape == "Busy" else 1
                self.assertEqual(unpack_from("<4s8xI", binary), (b"Xcur", 3 * count))
                with ZipFile(root / "hyprcursors" / (primary + ".hlc")) as archive:
                    entries = archive.read("meta.hl").decode().splitlines()
                    meta = dict(row.split(" = ", 1) for row in entries)
                    sizes = [row.split(" = ")[1] for row in entries if row.startswith("define_size")]
                    for i, size in enumerate(cursors.SIZES):
                        hot = data["hot"][str(size)]
                        self.assertEqual([round(float(meta["hotspot_" + a]) * size)
                                          for a in ("x", "y")], hot)
                        master = Image.open(cursors.ASSETS / str(size) / (primary + ".png"))
                        variants = set()
                        for frame in range(count):
                            index = i * count + frame
                            delay = 100 if count > 1 else 0
                            name = f"{index:03d}.png"
                            self.assertEqual(sizes[index], f"{size},{name}" + (f",{delay}" if delay else ""))
                            offset, = unpack_from("<I", binary, 24 + 12 * index)
                            header = unpack_from("<5I", binary, offset + 16)
                            self.assertEqual(header, (size, size, *hot, delay))
                            png = Image.open(io.BytesIO(archive.read(name)))
                            if frame == 0:
                                self.assertEqual(png.tobytes(), master.tobytes())
                            self.assertEqual(png.getchannel("A").tobytes(), master.getchannel("A").tobytes())
                            variants.add(png.tobytes())
                            pixels = png.convert("RGBa").tobytes("raw", "BGRa")
                            self.assertEqual(binary[offset + 36:offset + 36 + len(pixels)], pixels)
                        self.assertEqual(len(variants), count)


if __name__ == "__main__":
    unittest.main()
