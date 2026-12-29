"""Exercise a full lifecycle using only synthetic profiles and fake app commands."""
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
import unittest

from native import qt


SOURCE = Path(__file__).resolve().parent
HOOK = "95-aurelorn-applications"
CANARY = "/* personal */"
PALETTE = """[Colors:Window]
BackgroundNormal=16,25,24
[Colors:Selection]
BackgroundNormal=197,161,103
ForegroundNormal=16,25,24
DecorationFocus=197,161,103
[Colors:Selection][Inactive]
BackgroundNormal=197,161,103
ForegroundNormal=16,25,24
"""
PREF = "toolkit.legacyUserProfileCustomizations.stylesheets"


class Integrations(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = h = Path(tmp.name)
        self.config = c = h / ".config"
        self.current = j = h / ".local/state/omarchy/current"
        self.name = j / "theme.name"
        self.theme = c / "omarchy/themes/aurelorn"
        self.data = c / "omarchy/aurelorn/applications"
        self.zen = c / "zen/Main Profile"
        self.vault = h / "Sample/.obsidian"
        self.spot = c / "spicetify/Themes/omarchy/user.css"
        self.chat = c / "vesktop/settings/quickCss.css"
        self.q = j / "theme/qtengine.colors"
        self.look = self.vault / "appearance.json"
        self.hook = c / "omarchy/hooks/theme-set.d" / HOOK
        self.journal = j.parent / "aurelorn-applications.json"
        self.env = dict(HOME=str(h), XDG_RUNTIME_DIR=str(h), PATH=f"{h}/bin:/usr/bin", LANG="C.UTF-8")
        files = {
            self.theme / "colors.toml": 'mode = "dark"',
            self.name: "aurelorn\n",
            self.q: PALETTE,
            c / "qtengine/config.json": "{}",
            c / "gtk-3.0/gtk.css": CANARY,
            c / "gtk-4.0/gtk.css": CANARY + "\n",
            c / "vesktop/settings/settings.json":
            '{"useQuickCss":true,"enabledThemes":["vencord.theme.css"]}',
            self.chat: CANARY,
            self.spot: CANARY,
            c / "spicetify/config-xpui.ini": "[Setting]\ncurrent_theme=omarchy\ninject_css=1\n",
            c / "zen/profiles.ini": "[Profile0]\nPath=Main Profile\n[Install123]\nDefault=Main Profile\n"
                                    "[Profile1]\nPath=Old\nDefault=1\n",
            c / "zen/Old/prefs.js": "",
            self.zen / "prefs.js": "",
            self.zen / "chrome/userChrome.css": '@charset "UTF-8";\n@namespace url(example);',
            c / "obsidian/obsidian.json": json.dumps({"vaults": {"key": {"path": str(self.vault.parent)}}}),
            self.look: '{"cssTheme":"Original","enabledCssSnippets":["previous"]}',
            h / "bin/gsettings": '#!/bin/sh\necho "${CONTRAST:-false}"\n',
            h / "bin/spicetify": '#!/bin/sh\nprintf "%s\\n" "$*" >> "$HOME/log"\nexit "${FAIL:-0}"\n',
        }
        for path, content in files.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
            if path.parent == h / "bin":
                path.chmod(0o755)
        self.original = files

    def command(self, *args, success=True, **env):
        result = subprocess.run(args, env=self.env | env, capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)

    def install(self, *args, **env):
        self.command(sys.executable, "-B", SOURCE / "install.py", *args, **env)

    def switch(self, name, **env):
        self.name.write_text(name)
        self.q.write_text(PALETTE if name == "aurelorn" else "another theme")
        self.command("bash", self.hook, name, **env)

    def test_lifecycle(self):
        self.install()
        self.install()
        self.command("bash", self.hook, "obsolete")
        self.command("bash", self.config / "omarchy/hooks/post-boot.d" / HOOK)
        for path in (self.spot, self.chat, self.config / "gtk-4.0/gtk.css", self.zen / "user.js"):
            self.assertEqual(path.read_text().count("aurelorn-applications begin"), 1)
        self.assertIn(PREF, (self.zen / "user.js").read_text())
        self.assertFalse((self.config / "zen/Old/user.js").exists())
        self.assertEqual((self.zen / "chrome/userChrome.css").read_text().split(";")[0],
                         '@charset "UTF-8"')
        self.assertEqual(self.q.read_text(), qt.render(PALETTE))
        self.assertEqual(json.loads(self.look.read_text())["enabledCssSnippets"],
                         ["previous", "aurelorn-manuscript"])
        self.assertEqual((self.home / "log").read_text(), "-n refresh\n")
        self.switch("pine")
        self.assertEqual(self.q.read_text(), "another theme")
        # Only the theme-local Chromium seed remains in its own theme directory.
        self.assertEqual(list(json.loads(self.journal.read_text())), [str(self.theme / "chromium.theme")])
        self.assertFalse((self.zen / "user.js").exists())
        self.assertFalse((self.vault / "snippets/aurelorn-manuscript.css").exists())
        for path in (self.spot, self.chat, self.zen / "chrome/userChrome.css",
                     self.config / "gtk-4.0/gtk.css", self.config / "gtk-3.0/gtk.css"):
            self.assertEqual(path.read_text(), self.original[path])
        self.switch("aurelorn")
        self.install("--remove")
        self.install("--remove")
        self.assertFalse(self.hook.is_symlink() or self.data.exists() or self.journal.exists())
        self.assertEqual(self.q.read_text(), PALETTE)
        self.assertEqual(json.loads(self.look.read_text()), json.loads(self.original[self.look]))

    def test_unrelated_edits_survive(self):
        self.install()
        self.spot.write_text(self.spot.read_text() + "\n/* later */")
        self.q.write_text(self.q.read_text().replace("45,72,66", "7,8,9", 1))
        self.look.write_text(json.dumps(json.loads(self.look.read_text()) | {"fontSize": 16}))
        self.install("--remove")
        self.assertEqual(self.spot.read_text(), CANARY + "\n/* later */")
        self.assertIn("7,8,9", self.q.read_text())
        self.assertEqual(json.loads(self.look.read_text())["fontSize"], 16)

    def test_existing_preferences(self):
        (self.zen / "prefs.js").write_text(f'user_pref("{PREF}", true);')
        (self.config / "vesktop/settings/settings.json").write_text('{"useQuickCss":false}')
        (self.config / "spicetify/config-xpui.ini").write_text("[Setting]\ncurrent_theme=other")
        self.install(CONTRAST="true")
        self.assertFalse((self.zen / "user.js").exists())
        self.assertEqual(self.chat.read_text(), CANARY)
        self.assertEqual(self.spot.read_text(), CANARY)
        self.assertEqual(self.q.read_text(), PALETTE)
        self.assertEqual((self.config / "gtk-3.0/gtk.css").read_text(), CANARY)

    def test_preserve_conflicts(self):
        self.hook.parent.mkdir(parents=True)
        self.hook.write_text("private")
        self.install(success=False)
        self.assertEqual(self.hook.read_text(), "private")
        self.hook.unlink()
        self.install()
        (self.data / "zen/aurelorn.css").write_text(CANARY)
        self.install("--remove", success=False)
        self.assertEqual((self.data / "zen/aurelorn.css").read_text(), CANARY)

    def test_rollback(self):
        self.install(FAIL="1", success=False)
        self.assertFalse(self.data.exists() or self.hook.is_symlink() or self.journal.exists())
        for path, text in self.original.items():
            self.assertEqual(path.read_text(), text, path)

    def test_no_registered_vault(self):
        (self.config / "obsidian/obsidian.json").unlink()
        self.install()
        self.assertEqual(self.look.read_text(), self.original[self.look])
        self.assertTrue((self.data / "obsidian/aurelorn.css").is_file())


if __name__ == "__main__":
    unittest.main()
