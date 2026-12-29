"""Exercise the installer and actual hook with an isolated HOME and socket dir."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest

import herdr

HERE = Path(__file__).resolve().parent
STYLE = (HERE / "herdr.toml").read_text()
PERSONAL = """# Keep comments and mappings
[theme]
name = "terminal"

[theme.custom]
panel_bg = "reset"
surface_dim = "black" # personal
[keys]
prefix = "ctrl+space"
[ui]
accent = "blue"
pane_gaps = false
tab_bar_right = [{type="zoom"}, {type="hostname"}]
[ui.sidebar.agents]
rows = [
    ["state_icon", "agent"]
]"""


class Profiles(unittest.TestCase):
    def test_herdr_restore(self):
        for text in ("", "[keys]\nfoo=1\n", PERSONAL, PERSONAL + "\n"):
            merged, state = herdr.apply(text, STYLE)
            self.assertEqual(herdr.restore(merged, state)[0], text)
            changed = merged.replace('accent = "#C5A167"', 'accent = "green"')
            result, edits = herdr.restore(changed, state)
            self.assertEqual(edits, {("ui", "accent")})
            self.assertEqual(tomllib.loads(result)["ui"]["accent"], "green")

    def test_btop_palette(self):
        palette = tomllib.loads((HERE.parents[1] / "colors.toml").read_text())
        text = (HERE.parents[1] / "btop.theme").read_text()
        colors = dict(re.findall(r'theme\[(\w+)\]="(#[0-9A-F]{6})"', text))
        self.assertTrue(set(colors.values()) <= set(palette.values()))
        self.assertEqual(colors["selected_fg"], palette["bright_foreground"])
        for key in ("cpu", "process"):
            self.assertEqual([colors[key + "_" + part] for part in ("start", "mid", "end")],
                             [palette["hyprland_inactive_border"], palette["dark_foreground"], palette["accent"]])


class Installer(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.env = {
            "HOME": str(self.home), "XDG_RUNTIME_DIR": str(self.home),
            "TMUX_TMPDIR": str(self.home), "PATH": f'{self.home}/bin:' + os.environ["PATH"],
            "TERM": "xterm-256color", "LANG": "C.UTF-8",
        }
        # A config refresh must never reach the running desktop during tests.
        for cmd in ("omarchy-restart-herdr", "omarchy-restart-btop"):
            self.put("bin/" + cmd, "#!/bin/sh\nexit 0\n").chmod(0o700)
        self.name = self.put(".local/state/omarchy/current/theme.name", "aurelorn\n")
        self.put(".config/omarchy/themes/aurelorn/colors.toml", "")
        self.put(".config/lazygit/config.yml", "")
        self.profile = self.put(".config/herdr/config.toml", PERSONAL)
        self.zsh = self.put("dotfiles/zshrc", "# Personal\n")
        (self.home / ".zshrc").symlink_to(self.zsh)
        self.tmux = self.put(".config/tmux/tmux.conf", "set -g prefix C-Space")
        self.assets = self.home / ".local/share/aurelorn/terminal"
        self.hook = self.home / ".config/omarchy/hooks/theme-set.d/65-aurelorn-terminal"

    def put(self, name, text):
        path = self.home / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def command(self, *argv, check=True):
        return subprocess.run(argv, env=self.env, check=check, text=True, capture_output=True,
                              cwd=self.home, stdin=subprocess.DEVNULL, timeout=20)

    def install(self, *argv, check=True):
        return self.command(sys.executable, "-B", HERE / "install.py", *argv, check=check)

    def test_switch_update_remove(self):
        self.install()
        self.install()
        for path in (self.tmux, self.zsh):
            self.assertEqual(path.read_text().count("# >>> Aurelorn terminal"), 1)
        self.assertTrue((self.home / ".zshrc").is_symlink())
        merged = tomllib.loads(self.profile.read_text())
        self.assertEqual(merged["ui"]["accent"], "#C5A167")
        self.assertFalse(merged["ui"]["pane_gaps"])
        self.assertEqual(merged["keys"]["prefix"], "ctrl+space")
        self.name.write_text("other\n")
        self.command("bash", self.hook, "aurelorn")  # stale notification
        self.assertTrue((self.assets / "active").exists())
        self.command("bash", self.hook, "other")
        self.assertFalse((self.assets / "active").exists())
        self.assertEqual(self.profile.read_text(), PERSONAL)
        self.name.write_text("aurelorn\n")
        self.command("bash", self.hook)
        self.profile.write_text(self.profile.read_text().replace('accent = "#C5A167"', 'accent = "red"'))
        self.zsh.write_text(self.zsh.read_text() + "# edited\n")
        self.install("--remove")
        self.assertEqual(self.profile.read_text(), PERSONAL.replace('"blue"', '"red"'))
        self.assertEqual(self.zsh.read_text(), "# Personal\n# edited\n")
        self.assertEqual(self.tmux.read_text(), "set -g prefix C-Space")
        self.assertFalse(self.hook.is_symlink())
        self.assertFalse(self.assets.exists())

    def test_refuse_collisions(self):
        self.put(".config/nvim/lua/plugins/aurelorn-terminal.lua", "return {}")
        self.assertNotEqual(self.install(check=False).returncode, 0)
        self.assertEqual(self.profile.read_text(), PERSONAL)
        self.assertEqual(self.zsh.read_text(), "# Personal\n")

    @unittest.skipUnless(shutil.which("zsh"), "requires Zsh")
    def test_zsh(self):
        self.install()
        self.env.update(FZF_DEFAULT_OPTS="--cycle", FZF_CTRL_T_OPTS="--preview=custom",
                        STARSHIP_CONFIG="/tmp/personal.toml", LG_CONFIG_FILE="one,two")
        result = self.command("zsh", "-i", "-c", """
            COLUMNS=75; _aurelorn_environment
            print -r -- "${STARSHIP_CONFIG:t} $FZF_CTRL_T_OPTS"
            COLUMNS=76; _aurelorn_environment
            print -r -- "${STARSHIP_CONFIG:t} $FZF_DEFAULT_OPTS"
            print -r -- "$LG_CONFIG_FILE"
            AURELORN_ASCII=1; _aurelorn_environment
            print -r -- "${STARSHIP_CONFIG:t}"
            unset AURELORN_ASCII; _aurelorn_environment
            print -r -- "${STARSHIP_CONFIG:t}"
            rm "$AURELORN_TERMINAL_DIR/active"
            _aurelorn_environment
            print -r -- "$STARSHIP_CONFIG $FZF_DEFAULT_OPTS $FZF_CTRL_T_OPTS $LG_CONFIG_FILE"
        """)
        lines = result.stdout.splitlines()
        self.assertEqual(lines[0], "starship-compact.toml --preview=custom")
        self.assertTrue(lines[1].startswith("starship.toml "))
        self.assertEqual(lines[1].count("--color="), 1)
        self.assertEqual(lines[2], f"one,two,{self.assets}/lazygit.yml")
        self.assertEqual(lines[3:5], ["starship-ascii.toml", "starship.toml"])
        self.assertEqual(lines[5], "/tmp/personal.toml --cycle --preview=custom one,two")

    @unittest.skipUnless(shutil.which("fish"), "requires Fish")
    def test_fish(self):
        self.install()
        self.env["FZF_DEFAULT_OPTS"] = "--cycle"
        result = self.command("fish", "--no-config", "-i", "-c", """
            source ~/.config/fish/conf.d/zz-aurelorn.fish
            __aurelorn_fzf
            echo $FZF_DEFAULT_OPTS
            rm "$AURELORN_TERMINAL_DIR/active"
            __aurelorn_fzf
            echo $FZF_DEFAULT_OPTS
        """)
        self.assertEqual(result.stdout.count("--color="), 1)
        self.assertEqual(result.stdout.splitlines()[-1], "--cycle")


if __name__ == "__main__":
    unittest.main()
