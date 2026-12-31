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
            changed = merged.replace('accent = "#FFE2A7"', 'accent = "green"')
            result, edits = herdr.restore(changed, state)
            self.assertEqual(edits, {("ui", "accent")})
            self.assertEqual(tomllib.loads(result)["ui"]["accent"], "green")

    def test_btop_palette(self):
        palette = tomllib.loads((HERE.parents[1] / "colors.toml").read_text())
        text = (HERE.parents[1] / "btop.theme").read_text()
        colors = dict(re.findall(r'theme\[(\w+)\]="(#[0-9A-F]{6})"', text))
        self.assertEqual(len(colors), 56)
        self.assertEqual(colors["selected_fg"], palette["accent"])
        self.assertEqual(colors["selected_bg"], "#483562")
        self.assertEqual(colors["followed_bg"], palette["magenta"])
        self.assertEqual(colors["followed_fg"], palette["background"])
        self.assertEqual(colors["proc_follow_bg"], colors["followed_bg"])
        self.assertEqual(colors["temp_end"], palette["red"])
        self.assertEqual([colors["cpu_" + part] for part in ("start", "mid", "end")],
                         ["#795EA7", palette["magenta"], palette["accent"]])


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
        self.name = self.put(".local/state/omarchy/current/theme.name", "morrow\n")
        self.put(".config/omarchy/themes/morrow/colors.toml", "")
        self.put(".config/lazygit/config.yml", "")
        self.profile = self.put(".config/herdr/config.toml", PERSONAL)
        self.zsh = self.put("dotfiles/zshrc", "# Personal\n")
        (self.home / ".zshrc").symlink_to(self.zsh)
        self.tmux = self.put(".config/tmux/tmux.conf", "set -g prefix C-Space")
        self.assets = self.home / ".local/share/morrow/terminal"
        self.hook = self.home / ".config/omarchy/hooks/theme-set.d/65-morrow-terminal"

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
            self.assertEqual(path.read_text().count("# >>> Morrow terminal"), 1)
        self.assertTrue((self.home / ".zshrc").is_symlink())
        merged = tomllib.loads(self.profile.read_text())
        self.assertEqual(merged["ui"]["accent"], "#FFE2A7")
        self.assertFalse(merged["ui"]["pane_gaps"])
        self.assertEqual(merged["keys"]["prefix"], "ctrl+space")
        self.name.write_text("other\n")
        self.command("bash", self.hook, "morrow")  # stale notification
        self.assertTrue((self.assets / "active").exists())
        self.command("bash", self.hook, "other")
        self.assertFalse((self.assets / "active").exists())
        self.assertEqual(self.profile.read_text(), PERSONAL)
        self.name.write_text("morrow\n")
        self.command("bash", self.hook)
        self.profile.write_text(self.profile.read_text().replace('accent = "#FFE2A7"', 'accent = "red"'))
        self.zsh.write_text(self.zsh.read_text() + "# edited\n")
        self.install("--remove")
        self.assertEqual(self.profile.read_text(), PERSONAL.replace('"blue"', '"red"'))
        self.assertEqual(self.zsh.read_text(), "# Personal\n# edited\n")
        self.assertEqual(self.tmux.read_text(), "set -g prefix C-Space")
        self.assertFalse(self.hook.is_symlink())
        self.assertFalse(self.assets.exists())

    def test_refuse_collisions(self):
        self.put(".config/nvim/lua/plugins/morrow-terminal.lua", "return {}")
        self.assertNotEqual(self.install(check=False).returncode, 0)
        self.assertEqual(self.profile.read_text(), PERSONAL)
        self.assertEqual(self.zsh.read_text(), "# Personal\n")

    @unittest.skipUnless(shutil.which("zsh"), "requires Zsh")
    def test_zsh(self):
        self.install()
        self.env.update(FZF_DEFAULT_OPTS="--cycle", FZF_CTRL_T_OPTS="--preview=custom",
                        STARSHIP_CONFIG="/tmp/personal.toml", LG_CONFIG_FILE="one,two")
        result = self.command("zsh", "-i", "-c", """
            COLUMNS=75; _morrow_environment
            print -r -- "${STARSHIP_CONFIG:t} $FZF_CTRL_T_OPTS"
            COLUMNS=76; _morrow_environment
            print -r -- "${STARSHIP_CONFIG:t} $FZF_DEFAULT_OPTS"
            print -r -- "$LG_CONFIG_FILE"
            MORROW_ASCII=1; _morrow_environment
            print -r -- "${STARSHIP_CONFIG:t}"
            unset MORROW_ASCII; _morrow_environment
            print -r -- "${STARSHIP_CONFIG:t}"
            rm "$MORROW_TERMINAL_DIR/active"
            _morrow_environment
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
            source ~/.config/fish/conf.d/zz-morrow.fish
            __morrow_fzf
            echo $FZF_DEFAULT_OPTS
            rm "$MORROW_TERMINAL_DIR/active"
            __morrow_fzf
            echo $FZF_DEFAULT_OPTS
        """)
        self.assertEqual(result.stdout.count("--color="), 1)
        self.assertEqual(result.stdout.splitlines()[-1], "--cycle")

    @unittest.skipUnless(shutil.which("zsh") and shutil.which("starship"), "requires Zsh and Starship")
    def test_long_components_and_user_modules(self):
        source = self.put(".config/starship.toml", """
[python]
symbol = "Py "
[env_var.LACE_TEST]
format = "[$env_value ](blue)"
[custom.badge]
when = true
command = "echo BADGE"
format = "[$output ](red)"
""")
        before = source.read_bytes()
        self.put("projects/" + "long" * 18 + "-wings/main.py", "")
        self.env.update(STARSHIP_SHELL="sh", LACE_TEST="ENV")
        self.install()
        result = self.command("zsh", "-ic", """
          cd projects/long*
          for width in 48 60 75 76 80 48; do
            COLUMNS=$width
            _morrow_environment
            starship prompt --terminal-width "$width" -s 2
            MORROW_ASCII=1
            _morrow_environment
            starship prompt --terminal-width "$width" -s 0
            unset MORROW_ASCII
          done
          cd ~
          _morrow_environment
          [[ -z $MORROW_SHORT_PATH && ${STARSHIP_CONFIG:t} == starship-compact.toml ]]
        """)
        self.assertNotIn("WARN", result.stderr)
        lines = re.sub(r"\x1b\[[0-9;]*m", "", result.stdout).strip().splitlines()
        self.assertEqual(len(lines), 24)
        for i, width in enumerate((48, 60, 75, 76, 80, 48)):
            first, prompt, plain, ascii_prompt = lines[4 * i:4 * i + 4]
            for status in (first, plain):
                self.assertEqual(len(status), width, status)
                for word in ("wings", "Py ", "BADGE", "ENV"):
                    self.assertEqual(status.count(word), 1)
            self.assertEqual("" in first, width >= 76)
            self.assertTrue(first.endswith("× 2"))
            self.assertEqual(prompt.strip(), "╰─◈")
            self.assertTrue(plain.isascii() and plain.endswith("ok"))
            self.assertEqual(ascii_prompt.strip(), "+->")
        self.assertEqual(source.read_bytes(), before)

    @unittest.skipUnless(all(shutil.which(app) for app in ("git", "zsh", "starship")), "requires Git, Zsh and Starship")
    def test_long_directory_in_dirty_repo(self):
        self.put(".config/starship.toml", '[python]\nsymbol = " "\n')
        self.command("git", "init", "-q", "-b", "feat/luna-lace", "repo")
        self.put("repo/note", "original")
        self.command("git", "-C", "repo", "add", "note")
        self.command("git", "-C", "repo", "-c", "user.name=Sample", "-c", "user.email=test@example.invalid",
                     "commit", "-qm", "Initial")
        self.put("repo/note", "changed")
        self.put("repo/" + "long" * 12 + "-wings/main.py", "")
        self.env.update(STARSHIP_SHELL="sh")
        self.install()
        result = self.command("zsh", "-ic", """
            cd repo/long*
            for width in 48 60 75 76 80; do
              for mode in 0 1; do
                COLUMNS=$width MORROW_ASCII=$mode
                _morrow_environment
                starship prompt -w "$width" -s 127 -d 3000
              done
            done
        """)
        lines = re.sub(r"\x1b\[[0-9;]*m", "", result.stdout).strip().splitlines()
        self.assertEqual(len(lines), 20)
        for i, width in enumerate((48, 60, 75, 76, 80)):
            for top in lines[4*i:4*i+4:2]:
                self.assertEqual(len(top), width, top)
                self.assertIn("wings", top)
                self.assertIn("~1 ?1", top)
                self.assertIn("3s", top)
                self.assertTrue(top.endswith("127"))


if __name__ == "__main__":
    unittest.main()
