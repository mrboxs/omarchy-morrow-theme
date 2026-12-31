"""Exercise the installer and Foot in a temporary home without a live compositor."""
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import foot
import install


class Preflight(unittest.TestCase):
    @patch("install.time.sleep")
    @patch("install.subprocess.run")
    def test_retry_only_before_parsing_result(self, run, sleep):
        interrupted = subprocess.CompletedProcess([], -signal.SIGSEGV, stdout="Starting")
        success = subprocess.CompletedProcess([], 0, stdout="Config parsing result:\nconfig ok")
        run.side_effect = [interrupted, success]
        install.preflight(b"-- proposed profile")
        self.assertEqual(run.call_count, 2)
        self.assertEqual(run.call_args_list[0], run.call_args_list[1])
        sleep.assert_called_once()

        run.reset_mock()
        run.side_effect = [interrupted, interrupted]
        with self.assertRaisesRegex(RuntimeError, "left your files unchanged"):
            install.preflight(b"-- proposed profile")
        self.assertEqual(run.call_count, 2)

        run.reset_mock()
        run.side_effect = [subprocess.CompletedProcess(
            [], -signal.SIGSEGV, stdout="Config parsing result:\nInvalid option")]
        with self.assertRaisesRegex(RuntimeError, "Invalid option"):
            install.preflight(b"-- proposed profile")
        run.assert_called_once()

    @patch("install.subprocess.run")
    def test_incomplete_or_failed_check_keeps_diagnostics(self, run):
        for code, output, status in (
            (0, "Loading config", "exit code 0"),
            (1, "Invalid option", "exit code 1"),
            (-15, "Loading config", "signal 15"),
        ):
            with self.subTest(code=code):
                run.return_value = subprocess.CompletedProcess([], code, stdout=output)
                with self.assertRaises(RuntimeError) as error:
                    install.preflight(b"-- proposed profile")
                self.assertIn(status, str(error.exception))
                self.assertIn("left your files unchanged", str(error.exception))
                self.assertIn(output, str(error.exception))


class Motion(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = root = Path(tmp.name)
        self.dest = root / "motion"
        self.look = root / "looknfeel.lua"
        self.original = b"-- private comment\nhl.config({ cursor = { no_hardware_cursors = true } })"
        self.look.write_bytes(self.original)
        (root / "hyprland.lua").write_text('require("hypr.looknfeel")')
        self.ini = root / "theme/foot.ini"
        self.ini.parent.mkdir()
        self.base = b"[colors-dark]\nbackground=1F1A2F\nblur=yes\nforeground=EDE6F2"
        self.ini.write_bytes(self.base)
        (root / "theme.name").write_text("morrow\n")
        self.enterContext(patch.multiple(foot, PROFILE=self.dest / "motion.lua", INI=self.ini,
                                        CURRENT=root, TOGGLES=root, LOCK=root / "lock"))
        self.enterContext(patch.multiple(install, HYPR=root, LOOK=self.look, DEST=self.dest,
                                        IDENTITY=root / "identity", BACKUPS=root / "backups"))
        self.blur = self.enterContext(patch.object(foot, "dark_blur", return_value=True))
        self.enterContext(patch.object(install, "preflight"))
        self.check = self.enterContext(patch.object(install, "hypr_check"))
        self.run = self.enterContext(patch.object(subprocess, "run"))

    def test_round_trip(self):
        install.install()
        self.assertEqual(self.look.read_bytes(), self.original + install.BLOCK)
        self.assertEqual(self.ini.read_text().count("alpha=0.86"), 1)
        self.assertIn("alpha-mode=default", self.ini.read_text())
        self.assertEqual(self.run.call_count, 2)
        install.install()
        self.assertEqual(self.run.call_count, 2)
        self.assertEqual(len(list(install.BACKUPS.iterdir())), 1)
        self.look.write_bytes(self.look.read_bytes() + b"-- new personal setting\n")
        install.install(remove=True)
        install.install(remove=True)
        self.assertFalse(self.dest.exists())
        self.assertEqual(self.look.read_bytes(), self.original + b"-- new personal setting\n")
        self.assertEqual(self.ini.read_bytes(), self.base)

    def test_upgrade_previous_blurred_alpha(self):
        for old in ("0.80", "0.90", "0.94"):
            with self.subTest(alpha=old):
                legacy = f"# morrow-motion begin\nalpha={old}\nalpha-mode=matching\n# morrow-motion end\n"
                before = self.base.decode().replace("background=", legacy + "background=")
                self.ini.write_text(before)
                install.install()
                self.assertEqual(self.ini.read_text(), before.replace(legacy, foot.BLOCK.format("0.86")))
                foot.sync(remove=True)
                self.assertEqual(self.ini.read_bytes(), self.base)

    def test_respect_foot_blur_and_alpha_mode(self):
        disabled = self.base.replace(b"blur=yes", b"blur=no")
        self.ini.write_bytes(disabled)
        install.install()
        self.blur.assert_not_called()
        self.assertIn("alpha=0.94", self.ini.read_text())
        personal = self.base + b"\nalpha-mode=all"
        self.ini.write_bytes(personal)
        foot.sync()
        self.assertEqual(self.ini.read_bytes(), personal)

    def test_appearances_and_stale_reloads(self):
        install.install()
        self.blur.return_value = False
        foot.sync()
        self.assertIn("alpha=0.94", self.ini.read_text())
        for mode in ("opaque", "glassy"):
            toggle = self.root / f"window-{mode}.lua"
            toggle.touch()
            foot.sync()
            self.assertEqual(self.ini.read_bytes(), self.base)
            toggle.unlink()
            self.blur.return_value = True
            foot.sync()
            self.assertEqual(self.ini.read_text().count("alpha=0.86"), 1)
        self.ini.write_bytes(self.base + b"\nalpha=0.82")
        foot.sync()
        self.assertEqual(self.ini.read_bytes(), self.base + b"\nalpha=0.82")
        (self.root / "theme.name").write_text("other")
        self.ini.write_bytes(self.base)
        foot.sync()
        self.assertEqual(self.ini.read_bytes(), self.base)

    def test_rejects_personal_edits(self):
        install.install()
        self.look.write_bytes(self.look.read_bytes().replace(b"  local path", b"  local custom"))
        with self.assertRaises(SystemExit):
            install.install(remove=True)
        (self.dest / "motion.lua").write_text("local custom = true")
        with self.assertRaises(SystemExit):
            install.install()
        self.ini.write_text(self.ini.read_text().replace("0.86", "0.89"))
        with self.assertRaises(ValueError):
            foot.sync(remove=True)
        self.assertIn("alpha=0.89", self.ini.read_text())

    def test_config_error_rolls_back(self):
        self.check.side_effect = [None, RuntimeError("invalid config"), None]
        with self.assertRaisesRegex(RuntimeError, "invalid config"):
            install.install()
        self.assertEqual(self.look.read_bytes(), self.original)
        self.assertEqual(self.ini.read_bytes(), self.base)
        self.assertFalse(self.dest.exists())
        self.assertEqual(self.check.call_count, 3)

    def test_invalid_foot_rejected_before_publish(self):
        self.run.side_effect = subprocess.CalledProcessError(1, "foot")
        with self.assertRaises(subprocess.CalledProcessError):
            install.install()
        self.assertEqual(self.look.read_bytes(), self.original)
        self.assertEqual(self.ini.read_bytes(), self.base)
        self.assertFalse(self.dest.exists())

    def test_no_write_through_symlink(self):
        install.install()
        self.ini.unlink()
        self.ini.symlink_to(self.look)
        foot.sync()
        self.assertEqual(self.look.read_bytes(), self.original + install.BLOCK)


class SaverUpdate(unittest.TestCase):
    def test_upgrade_preserves_identity_and_rejects_local_edits(self):
        source = install.SOURCE.parent / "identity"
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            package = home / ".config/omarchy/morrow/identity"
            saver = package / "screensaver"
            saver.mkdir(parents=True)
            (package / "default.theme").write_text("my theme")
            (saver / "shell.qml").write_text("previous")
            link = home / ".local/bin/omarchy-launch-screensaver"
            link.parent.mkdir(parents=True)
            link.symlink_to(saver / link.name)
            env = dict(os.environ, HOME=tmp)
            python = [sys.executable, "-B"]
            command = python + ["install.py", "--screensaver-only"]
            subprocess.check_call(python + ["-c",
                "import install as i; (i.PRIVATE / i.MARKER).write_text(i.digest(i.PRIVATE))"],
                cwd=source, env=env)
            for _ in range(2):
                subprocess.check_call(command, cwd=source, env=env)
            self.assertTrue(os.access(link, os.X_OK))
            self.assertTrue((saver / "LunaWing.qml").exists())
            self.assertEqual((package / "default.theme").read_text(), "my theme")
            (saver / "shell.qml").write_text("custom")
            self.assertNotEqual(subprocess.run(command, cwd=source, env=env,
                                               capture_output=True).returncode, 0)
            self.assertEqual((saver / "shell.qml").read_text(), "custom")


if __name__ == "__main__":
    unittest.main()
