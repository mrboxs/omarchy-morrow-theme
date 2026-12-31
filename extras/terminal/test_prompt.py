"""Run with python3 extras/terminal/test_prompt.py. No desktop config is modified."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest

HERE = Path(__file__).resolve().parent
ANSI = re.compile(r"\x1b\[[0-9;]*m")


class Prompt(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.profiles = self.root / "generated"
        self.profiles.mkdir()
        self.env = {
            "HOME": tmp.name, "PATH": os.environ["PATH"], "TERM": "xterm-256color",
            "STARSHIP_CACHE": tmp.name, "STARSHIP_SHELL": "sh", "LANG": "C.UTF-8",
            "MORROW_TERMINAL_DIR": str(HERE),
        }
        user = self.root / ".config/starship.toml"
        user.parent.mkdir()
        user.write_text(
            '[git_branch]\nsymbol = "branch "\n[python]\nsymbol = "py "\n'
            '[palettes."original.theme"]\nmyblue = "#001122"\n'
            '[battery]\ndisplay = [{threshold=50, style="bold red"}]\n'
        )
        self.source = user

    def command(self, *args, cwd=None, **kwargs):
        return subprocess.run(args, env=self.env, cwd=cwd or self.root, text=True,
                              check=True, capture_output=True, timeout=12, **kwargs)

    def generate(self):
        self.command(sys.executable, HERE / "starship.py", self.profiles)

    def test_source_and_regeneration(self):
        before = self.source.read_bytes()
        self.generate()
        self.assertEqual(before, self.source.read_bytes())
        full = self.profiles / "starship.toml"
        rendered = full.read_bytes()
        data = tomllib.loads(rendered.decode())
        self.assertEqual(data["python"]["symbol"], "py ")
        self.assertEqual(data["git_branch"]["symbol"], "branch ")
        for key in ("palettes", "battery"):
            self.assertEqual(data[key], tomllib.loads(before.decode())[key])
        full.write_text("damaged profile")
        self.env["STARSHIP_CONFIG"] = str(full)
        self.generate()
        self.assertEqual(full.read_bytes(), rendered)
        custom = self.root / "personal.toml"
        custom.write_text('[python]\nsymbol = "PY "\n')
        self.env["MORROW_BASE_STARSHIP"] = str(custom)
        self.generate()
        self.assertEqual(tomllib.loads(full.read_text())["python"]["symbol"], "PY ")

    @unittest.skipUnless(shutil.which("starship") and shutil.which("git"), "requires Starship and Git")
    def test_real_prompt(self):
        self.generate()
        repo = self.root / "dev/morrow"
        repo.mkdir(parents=True)
        self.command("git", "init", "-q", "-b", "feat/" + "long" * 12, cwd=repo)
        (repo / "active.py").touch()
        self.command("git", "add", "active.py", cwd=repo)
        (repo / "active.py").write_text("active = True\n")
        self.env["VIRTUAL_ENV"] = str(repo / ".venv")

        def prompt(cwd, width, status, keymap="viins", duration=3000):
            result = self.command("starship", "prompt", "-s", str(status), "-d", str(duration),
                                  "-w", str(width), "-k", keymap, cwd=cwd)
            self.assertNotIn("WARN", result.stderr)
            return ANSI.sub("", result.stdout).strip().splitlines()

        for width, suffix in [(60, "-compact"), (90, ""), (120, ""), (60, "-ascii")]:
            self.env["STARSHIP_CONFIG"] = str(self.profiles / f"starship{suffix}.toml")
            top, bottom = prompt(repo, width, 127)
            # The fill module should reach the edge without wrapping past it.
            self.assertEqual(len(top), width)
            for token in ("morrow", "feat/", "+1 ~1", "py ", ".venv", "3s", "127"):
                self.assertIn(token, top)
            if suffix == "-ascii":
                self.assertTrue(top.isascii())
                self.assertRegex(top, r"-+\* 3s \d\d:\d\d x 127$")
                self.assertEqual(bottom, "+->")
            else:
                self.assertTrue(top.startswith("╭─ " if suffix else "╭─   "))
                self.assertIn("branch feat/", top)
                rule = "─+◇ 3s " if suffix else "─+◇─ 3s · "
                self.assertRegex(top, rule + r"\d\d:\d\d × 127$")
                self.assertEqual(bottom, "╰─◈")
        self.env.pop("VIRTUAL_ENV")
        self.env["STARSHIP_CONFIG"] = str(self.profiles / "starship.toml")
        top, bottom = prompt(self.root, 76, 0, duration=1999)
        self.assertEqual(len(top), 76)
        self.assertRegex(top, r"^╭─   ~ ─+◇─ \d\d:\d\d ✓$")
        self.assertEqual(bottom, "╰─◈")
        top, _ = prompt(self.root, 76, 0, duration=2000)
        self.assertRegex(top, r"^╭─   ~ ─+◇─ 2s · \d\d:\d\d ✓$")
        self.env["STARSHIP_SHELL"] = "zsh"
        self.assertIn("❮", prompt(repo, 90, 0, "vicmd")[1])

    @unittest.skipUnless(shutil.which("fzf"), "requires fzf")
    def test_fzf_and_preview_scope(self):
        flags = (HERE / "fzf.opts").read_text()
        self.assertNotIn("--preview=", flags)
        self.env["FZF_DEFAULT_OPTS"] = flags + (HERE / "fzf-file.opts").read_text()
        result = self.command("fzf", "--filter=pal", input="palette.ts\nnotes.md\n")
        self.assertEqual(result.stdout, "palette.ts\n")
        self.assertEqual(self.command(HERE / "fzf-preview", self.root).stdout, "")
        filename = "-file with spaces.txt"
        (self.root / filename).write_text("gold\n")
        self.assertIn("gold", self.command(HERE / "fzf-preview", filename).stdout)


if __name__ == "__main__":
    unittest.main()
