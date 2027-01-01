"""Check Morrow's production backgrounds and packaged Omarchy templates off the desktop."""
import configparser
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OMARCHY = Path("/usr/share/omarchy")
INTROS = {
    "00-a-single-shadow.webp": Path("intros/00-a-single-shadow.mp4"),
    "01-the-black-ribbon.webp": Path("intros/01-the-black-ribbon.mp4"),
}
# Seven Years Earlier, in playback order. No design directory is needed to run the tests.
STILLS = {
    "00-a-single-shadow.webp": "f3c51baba3e60f2c02d1332acdbbd641d39d4e907c3e4cd301633a600f44aa88",
    "01-the-black-ribbon.webp": "3efe0948ba7adf6d145218e64980b27eaf0a5910634504b96d65f9d6bd31f92f",
    "02-the-northern-watch.webp": "f860e6e1b569096d3e28ea5f2ffcb0398dfba90072e6fba686cd262df16600e1",
    "03-give-her-wings.webp": "ca04ef7d20af18fe4e7809bee1a61bed1c043ed35123a9854ea92d98614634c2",
    "04-the-first-light.webp": "476bc3466a78bb575491da5469d099225b0d8dde2cbe05a909be88c318a8b56e",
    "05-barefoot.webp": "eb40eabd48043a2fbe69ab009fd90c4fdfbb824c7b0dfdfe8dc4f7f51b27e3d3",
    "06-the-beautiful-illusion.webp": "b81a64ab51b313113e12dc6cf06fbac77bdf25db1c664cd25700744cd5d59286",
    "07-the-third-turn.webp": "50a5670f72e9005545731b4a1cfc929e8263f912a1bf7f007a1928038525bba2",
    "08-the-second-day.webp": "6b93890b0998f5e82d645ac5fd00aff85fa2eda257e9ff189a3c69988aac3bc1",
}
ANSI = (
    "1F1A2F", "EF8D9F", "97C69F", "E5B263", "91B1EF", "BF9BFF", "82C5D0", "EDE6F2",
    "B2A8C0", "FFB1BF", "B7E5BD", "FFCB79", "B8D0FF", "DBC1FF", "A3E6EE", "FFE2A7",
)


def contrast(first, second):
    def luminance(color):
        channels = (v / 255 for v in bytes.fromhex(color.removeprefix("#")))
        linear = (v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in channels)
        return sum(weight * v for weight, v in zip((0.2126, 0.7152, 0.0722), linear))

    lo, hi = sorted((luminance(first), luminance(second)))
    return (hi + 0.05) / (lo + 0.05)


class BaseTheme(unittest.TestCase):
    def test_luna_lace_syntax(self):
        standard = json.loads((ROOT / "vscode-theme.json").read_text())
        variant = json.loads(subprocess.check_output(
            [sys.executable, "-B", ROOT / "extras/vscode-one-dark.py"]))
        rules, semantic = standard["tokenColors"], standard["semanticTokenColors"]
        self.assertEqual((len(rules), len(semantic)), (19, 26))
        self.assertTrue(standard["semanticHighlighting"])
        self.assertEqual(sum(len(r["scope"]) for r in rules), 46)
        self.assertEqual(sum(r["settings"].get("fontStyle") == "bold" for r in rules), 6)
        self.assertEqual({k for k, v in semantic.items() if isinstance(v, dict) and v.get("bold")}, {
            "function", "function.defaultLibrary", "method", "class", "interface", "enum", "type",
            "typeParameter", "struct", "namespace", "macro", "operator", "keyword",
        })

        # Boxsmarchy's One Dark rules (dbaf4aa), with each RGB replaced by its
        # palette role. Freeze scopes, order, roles and styles independently of HEX.
        palette = tomllib.loads((ROOT / "colors.toml").read_text())
        roles = ("red", "green", "yellow", "blue", "magenta", "cyan", "orange", "muted", "foreground")
        normalized = json.dumps([rules, semantic], sort_keys=True)
        for role in roles:
            self.assertIn(palette[role], normalized, role)
            normalized = normalized.replace(palette[role], role)
        self.assertNotIn("#", normalized)
        self.assertEqual(hashlib.sha256(normalized.encode()).hexdigest(),
                         "f7b057ba926679a0dc134731f0d9c5c44419e52aee9ea5e0986f8953adc9cfc6")
        ui = standard["colors"]
        self.assertEqual(ui["editor.foreground"], palette["foreground"])
        self.assertEqual(ui["editor.selectionForeground"], palette["light_foreground"])
        for level, role in enumerate(("yellow", "magenta", "cyan"), 1):
            self.assertEqual(ui[f"editorBracketHighlight.foreground{level}"], palette[role])
        self.assertEqual(ui["editorBracketHighlight.unexpectedBracket.foreground"], palette["red"])
        for surface in ("editor.background", "editor.lineHighlightBackground", "editor.selectionBackground"):
            for role in roles:
                self.assertGreaterEqual(contrast(palette[role], ui[surface]), 4.5, (surface, role))

        self.assertEqual(variant["name"], "Morrow Luna Lace · One Dark")
        self.assertEqual(variant["semanticTokenColors"], semantic)
        self.assertEqual(variant["colors"], standard["colors"])
        self.assertEqual(ui["tab.activeForeground"], palette["accent"])
        extra = []
        for old, new in zip(rules, variant["tokenColors"], strict=True):
            self.assertEqual(old["settings"], new["settings"])
            count = len(old["scope"])
            self.assertEqual(old["scope"], new["scope"][:count])
            extra.extend(new["scope"][count:])
        self.assertEqual(len(set(extra)), 34)
        self.assertIn("source keyword", extra)
        self.assertIn("text storage.type", extra)

    def test_production_stills(self):
        directory = ROOT / "backgrounds"
        self.assertEqual(sorted(p.name for p in directory.iterdir()), [*STILLS, "intros"])
        self.assertFalse((directory / "intros").is_symlink())
        self.assertCountEqual((directory / "intros").iterdir(), [directory / clip for clip in INTROS.values()])
        for clip in INTROS.values():
            self.assertFalse((directory / clip).is_symlink())
            self.assertTrue((directory / clip).is_file())
        for name, digest in STILLS.items():
            with self.subTest(name=name):
                path = directory / name
                self.assertFalse(path.is_symlink())
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), digest)
                with Image.open(path) as image:
                    self.assertEqual((image.format, image.size, image.n_frames), ("WEBP", (3840, 2160), 1))
                    image.load()

    def test_readability(self):
        colors = tomllib.loads((ROOT / "colors.toml").read_text())
        self.assertEqual(colors["mode"], "dark")
        self.assertEqual(colors["accent"], "#FFE2A7")
        self.assertEqual(colors["selection"], "#3D3352")
        hues = ("red", "green", "yellow", "blue", "magenta", "cyan")
        roles = ("background", *hues, "foreground", "muted", *("bright_" + h for h in hues), "bright_foreground")
        self.assertEqual(tuple(colors[key] for key in roles), tuple("#" + color for color in ANSI))
        for color in (colors[key] for key in roles if key not in ("background", "muted")):
            self.assertGreaterEqual(contrast(color, colors["background"]), 7)
            self.assertGreaterEqual(contrast(color, colors["selection"]), 4.5)
        self.assertGreaterEqual(contrast(colors["muted"], colors["lighter_background"]), 4.5)
        self.assertGreaterEqual(contrast(colors["selection_foreground"], colors["selection_background"]), 10)


@unittest.skipUnless((OMARCHY / "bin/omarchy-theme-set").is_file(), "requires Omarchy")
class OmarchyTheme(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="morrow profile ")))
        run = self.home / "run"
        run.mkdir(mode=0o700)
        commands = self.home / "bin"
        commands.mkdir()
        # Whitelist the real filesystem and template commands. Empty shell replies
        # exercise Omarchy's symlink fallback, without access to any desktop IPC.
        for name in ("awk base64 basename bash cat cp dirname find flock grep jq ln mkdir mktemp mv "
                     "readlink realpath rm sed sort tr").split():
            (commands / name).symlink_to("/usr/bin/" + name)
        for name in ("omarchy omarchy-theme-set omarchy-theme-refresh omarchy-theme-color "
                     "omarchy-theme-set-templates omarchy-theme-set-glass omarchy-theme-bg-next "
                     "omarchy-theme-bg-set omarchy-theme-bg-boot-intro").split():
            (commands / name).symlink_to(OMARCHY / "bin" / name)
        for name in ("omarchy-shell", "omarchy-theme-set-icons", "hyprctl"):
            (commands / name).symlink_to("/usr/bin/true")
        self.env = {
            "HOME": self.home, "PATH": str(commands), "LANG": "C.UTF-8", "TMPDIR": run,
            "XDG_CONFIG_HOME": self.home / ".config", "XDG_CACHE_HOME": self.home / ".cache",
            "XDG_STATE_HOME": self.home / ".local/state", "XDG_DATA_HOME": self.home / ".local/share",
            "XDG_RUNTIME_DIR": run, "OMARCHY_PATH": OMARCHY, "OMARCHY_THEME_HEADLESS": "1",
        }
        self.config = self.home / ".config/omarchy"
        staged = self.config / "themes/morrow"
        shutil.copytree(ROOT, staged, symlinks=True, ignore=shutil.ignore_patterns(".git", "design", "__pycache__"))
        (staged / ".git").mkdir()  # exercise Omarchy's restrictions on cloned themes
        current = self.home / ".local/state/omarchy/current"
        self.theme = current / "theme"
        self.link = current / "background"
        self.command("omarchy", "theme", "set", "morrow")

    def command(self, *args):
        return subprocess.check_output(args, env=self.env, cwd=ROOT / "extras", text=True, timeout=30).strip()

    def test_terminals(self):
        foot = configparser.ConfigParser()
        foot.read(self.theme / "foot.ini")
        section = foot["colors-dark"]
        self.assertEqual(section["background"], "1F1A2F")
        self.assertEqual(section["foreground"], "EDE6F2")
        self.assertEqual(section["cursor"], "1F1A2F FFE2A7")
        self.assertEqual(section["selection-background"], "DBC1FF")
        self.assertEqual(section["selection-foreground"], "1F1A2F")
        self.assertEqual(tuple(section[f"{kind}{i}"] for kind in ("regular", "bright") for i in range(8)), ANSI)
        ghostty = (self.theme / "ghostty.conf").read_text().splitlines()
        for key, value in (("cursor-color", "FFE2A7"), ("selection-background", "DBC1FF"),
                           ("selection-foreground", "1F1A2F"), ("background", "1F1A2F"), ("foreground", "EDE6F2")):
            self.assertIn(f"{key} = #{value}", ghostty)
        for index, color in enumerate(ANSI):
            self.assertIn(f"palette = {index}=#{color}", ghostty)
        self.command("/usr/bin/foot", "-C", "-c", self.theme / "foot.ini")
        if Path("/usr/bin/ghostty").is_file():
            self.command("/usr/bin/ghostty", "+validate-config", f"--config-file={self.theme / 'ghostty.conf'}")

    def test_menu_and_code(self):
        shell = tomllib.loads((self.theme / "shell.toml").read_text())
        menu = shell["menu"]
        self.assertEqual(menu["selected-text"], "#FFE2A7")
        self.assertEqual(menu["selected-background"], "#2F2A3F")
        self.assertEqual(menu["selected-background-alpha"], 1)
        self.assertGreaterEqual(contrast(menu["selected-text"], menu["selected-background"]), 10)
        self.assertEqual(shell["hyprland"]["active-border"], "#BF9BFF")
        nvim = (self.theme / "neovim.lua").read_text()
        self.assertIn('selection = "#3D3352"', nvim)
        self.assertIn('cursor = "#FFE2A7"', nvim)
        code = json.loads((self.theme / "vscode-theme.json").read_text())["colors"]
        self.assertEqual(code["editor.selectionBackground"], "#33264B")
        self.assertEqual(code["terminal.selectionBackground"], "#DBC1FF")
        self.assertEqual(code["terminal.selectionForeground"], "#1F1A2F")

    def test_editor_and_browser_switch(self):
        # Exercise Omarchy's local extension writer without starting an editor
        # or asking for privileged changes to the machine's browser policies.
        commands = self.home / "bin"
        for name in ("cksum", "cut"):
            (commands / name).symlink_to("/usr/bin/" + name)
        for name in ("omarchy-toggle-enabled", "omarchy-cmd-present", "omarchy-theme-set-vscode"):
            (commands / name).symlink_to(OMARCHY / "bin" / name)
        (commands / "code").symlink_to("/usr/bin/false")
        settings = self.home / ".config/Code/User/settings.json"
        settings.parent.mkdir(parents=True)
        user = '''{
  // Keep my personal settings and the trailing comma.
  "workbench.colorTheme": "Omarchy",
  "editor.fontSize": 16,
  "editor.tokenColorCustomizations": {"textMateRules": [
    {"scope":["keyword"], "settings":{"fontStyle":"italic"}}
  ]},
}
'''
        settings.write_text(user)
        extension = self.home / ".vscode/extensions/omarchy-theme/themes/omarchy-color-theme.json"
        for slug in ("morrow", "ethereal", "morrow"):
            self.command("omarchy", "theme", "set", slug)
            self.command("omarchy-theme-set-vscode")
            self.assertEqual(settings.read_text(), user)
            self.assertEqual(extension.read_bytes(), (self.theme / "vscode-theme.json").read_bytes())
            self.assertEqual(extension.read_bytes() == (ROOT / "vscode-theme.json").read_bytes(), slug == "morrow")
            rgb = (self.theme / "chromium.theme").read_text().strip()
            self.assertEqual(rgb == "31,26,47", slug == "morrow")
            hex_color = self.command("bash", "-c",
                                     'source "$OMARCHY_PATH/install/helpers/browser-policy.sh"; '
                                     'browser_policy_theme_hex "$1"', "_", rgb)
            self.assertEqual(hex_color == "#1f1a2f", slug == "morrow")
            if slug == "ethereal":
                user = user.replace("16,", "17,")
                settings.write_text(user)

    def test_window_borders(self):
        config = self.home / "check.lua"
        config.write_text("""
dofile(os.getenv("OMARCHY_PATH") .. "/default/hypr/looknfeel.lua")
dofile(os.getenv("HOME") .. "/.local/state/omarchy/current/theme/hyprland.lua")
assert(hl.get_config("general.border_size") == 2)
for _, key in ipairs({"general.col.active_border", "group.col.border_active"}) do
  assert(hl.get_config(key).colors[1] == "0xFFBF9BFF", key)
end
for _, key in ipairs({"general.col.inactive_border", "group.col.border_inactive"}) do
  assert(hl.get_config(key).colors[1] == "0xAA595959", key)
end
""")
        self.assertIn("config ok", self.command("/usr/bin/Hyprland", "--verify-config", "-c", config))

    def test_seven_years_earlier(self):
        for position, name in enumerate([*STILLS, next(iter(STILLS))]):
            if position:
                self.command("omarchy", "theme", "bg", "next")
            self.assertEqual(self.link.resolve(strict=True), self.theme / "backgrounds" / name)
            expected = str(self.theme / "backgrounds" / INTROS[name]) if name in INTROS else ""
            self.assertEqual(self.command("omarchy-theme-bg-boot-intro", "--resolve-only"), expected)
            self.assertEqual(self.command("omarchy-theme-bg-boot-intro", "--resolve-enabled"), expected)

    def test_intro_preferences(self):
        self.check_intro_preferences("00-a-single-shadow.webp")

    def test_ribbon_preferences(self):
        self.command("omarchy", "theme", "bg", "next")
        self.check_intro_preferences("01-the-black-ribbon.webp")

    def check_intro_preferences(self, name):
        selected = self.theme / "backgrounds" / name
        clip = self.theme / "backgrounds" / INTROS[name]
        self.assertEqual(clip.read_bytes(), (ROOT / "backgrounds" / INTROS[name]).read_bytes())
        flag = self.link.parent.parent / "toggles/background-intros-off"
        flag.parent.mkdir(exist_ok=True)
        flag.touch()
        self.assertEqual(self.command("omarchy-theme-bg-boot-intro", "--resolve-startup"), "")
        self.assertEqual(self.command("omarchy-theme-bg-boot-intro", "--resolve-only"), str(clip))
        self.assertEqual(self.link.resolve(strict=True), selected)
        flag.unlink()
        self.assertEqual(self.command("omarchy-theme-bg-boot-intro", "--resolve-startup"), str(clip))

        hyprctl = self.home / "bin/hyprctl"
        hyprctl.unlink()  # Replace the fixture symlink, never its target.
        hyprctl.write_text("""#!/bin/bash
[[ $* == '-j getoption animations:enabled' ]] && echo '{"bool":false}'
""")
        hyprctl.chmod(0o700)
        for option in ("--resolve-enabled", "--resolve-startup"):
            self.assertEqual(self.command("omarchy-theme-bg-boot-intro", option), "")
        self.assertEqual(self.command("omarchy-theme-bg-boot-intro", "--resolve-only"), str(clip))

        # A matching basename in the user's collection has its own lookup directory.
        personal = self.config / "backgrounds/morrow" / selected.name
        personal.parent.mkdir(parents=True)
        shutil.copyfile(selected, personal)
        self.command("omarchy", "theme", "bg", "set", personal)
        self.assertEqual(self.command("omarchy-theme-bg-boot-intro", "--resolve-only"), "")
        self.assertEqual(self.link.resolve(strict=True), personal)

    def test_remember_selection(self):
        personal = self.config / "backgrounds/morrow/my wallpaper.webp"
        personal.parent.mkdir(parents=True)
        bundled = self.theme / "backgrounds/07-the-third-turn.webp"
        shutil.copyfile(bundled, personal)
        for choice in (bundled, personal):
            with self.subTest(choice=choice):
                self.command("omarchy", "theme", "bg", "set", choice)
                self.command("omarchy", "theme", "refresh")
                self.assertEqual(self.link.resolve(strict=True), choice)
                self.command(sys.executable, "-B", "-c", "from setup import select; select('morrow')")
                self.assertEqual(self.link.resolve(strict=True), choice)
                self.command("omarchy", "theme", "set", "nord")
                self.command("omarchy", "theme", "set", "morrow")
                self.assertEqual(self.link.resolve(strict=True), choice)

    def test_retired_wallpaper_on_upgrade(self):
        retired = self.theme / "backgrounds/retired.webp"
        shutil.copyfile(self.link, retired)
        self.command("omarchy", "theme", "bg", "set", retired)
        self.command(sys.executable, "-B", "-c", "from setup import select; select('morrow')")
        self.assertEqual(self.link.resolve(strict=True), self.theme / "backgrounds/00-a-single-shadow.webp")


if __name__ == "__main__":
    unittest.main()
