"""Run the real formatter and theme hook on a private tmux socket."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


@unittest.skipUnless(shutil.which("tmux"), "tmux is not installed")
class TmuxTest(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.env = dict(os.environ, HOME=str(root), TMUX_TMPDIR=str(root))
        self.env.pop("TMUX", None)
        self.env.pop("TMUX_PANE", None)
        self.script = root / "tmux.sh"
        shutil.copy2(Path(__file__).with_name("tmux.sh"), self.script)
        self.active = root / "active"
        self.config = root / "tmux.conf"
        self.config.write_text(
            "set -g prefix C-Space\nset -g prefix2 C-b\n"
            "set -g base-index 1\nset -g renumber-windows on\n"
            "bind -n M-8 select-window -t 8\n"
            "set -g status-left '#[fg=blue] #S '\n"
            "set -g status-right '#{?pane_in_mode,copy,normal}'\n"
            f"run-shell '{self.script}'\n"
        )
        self.addCleanup(subprocess.run, ["tmux", "-N", "kill-server"], env=self.env,
                        stderr=subprocess.DEVNULL, timeout=5)

    def tmux(self, *args):
        return subprocess.check_output(["tmux", *args], text=True, env=self.env, timeout=5).rstrip("\n")

    def display(self, fmt):
        return self.tmux("display-message", "-p", fmt)

    def start(self):
        self.tmux("-f", self.config, "new-session", "-d", "-s", "morrow", "-n",
                  "directory", "-x", "120", "-y", "24", "sleep 60")

    def sync(self):
        subprocess.run([self.script], env=self.env, timeout=5, check=True)

    def test_startup_and_formats(self):
        self.active.touch()
        self.sync()  # No server yet.
        self.start()
        for i in (8, 10, 11):
            self.tmux("new-window", "-d", "-t", f":{i}", "-n", "src", "sleep 60")
        self.tmux("select-window", "-t", ":8")
        status = self.display("#{T:status-format[0]}")
        # Check the expanded style. An uppercase #D in a style becomes a pane ID.
        for part in ("#bf9bff", "list=focus fg=#ffe2a7,bg=#483562,bold", " I directory ",
                     " VIII src ", " X src ", " 11 src "):
            self.assertIn(part, status)
        self.assertEqual(self.display("#{E:mode-style}"), "bg=#483562,fg=#ffe2a7")
        self.assertEqual(self.display("#{prefix} #{prefix2} #{window_index}"), "C-Space C-b 8")
        self.assertIn("select-window -t 8", self.tmux("list-keys", "-T", "root", "M-8"))

        self.tmux("split-window", "-d", "sleep 60")
        self.tmux("resize-pane", "-Z")
        self.tmux("copy-mode")
        for width in (60, 80, 89, 90, 120):
            self.tmux("resize-window", "-x", str(width))
            right = self.display("#{T:status-right}")
            self.assertIn("COPY ZOOM ", right)
            self.assertEqual(right.endswith(self.display("#{=16:host_short}") + " "), width >= 90)

    def test_restore_only_owned_globals(self):
        self.start()
        self.tmux("set-option", "status-left", "local")
        self.tmux("set-option", "window-status-style", "fg=red")
        self.tmux("set-option", "-g", "status-right", "#[bold] user's #S ")
        before = self.tmux("show-options", "-g", ";", "show-options", "-gw")
        self.active.touch()
        self.sync()
        self.sync()
        self.assertEqual(self.tmux("show-options", "-v", "status-left"), "local")
        self.assertEqual(self.tmux("show-options", "-v", "window-status-style"), "fg=red")
        self.active.unlink()
        self.sync()
        self.assertEqual(self.tmux("show-options", "-g", ";", "show-options", "-gw"), before)

        self.active.touch()
        self.sync()
        self.tmux("set-option", "-g", "status-left", "new config")
        self.sync()
        self.tmux("set-option", "-g", "status-right", "manual edit")
        self.active.unlink()
        self.sync()
        self.assertEqual(self.tmux("show-options", "-gv", "status-left"), "new config")
        self.assertEqual(self.tmux("show-options", "-gv", "status-right"), "manual edit")


if __name__ == "__main__":
    unittest.main()
