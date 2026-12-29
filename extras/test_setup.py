"""Exercise the complete install with real component scripts and a private shell fixture."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]

# Model the theme switch, including the hooks Omarchy calls before returning
# when OMARCHY_THEME_WAIT=1. Never contact a user's IPC socket or running apps.
DESKTOP = r'''
set -eu
state=$HOME/.local/state/omarchy/current
conf=$HOME/.config/omarchy
case "${0##*/} $*" in
  "omarchy theme default") echo tokyo-night ;;
  "omarchy theme set "*|"omarchy theme refresh")
    [[ $OMARCHY_THEME_WAIT == 1 ]]
    if [[ $2 == set ]]; then echo "$3" > "$state/theme.name"; fi
    echo -e "[colors-dark]\nblur=yes" > "$state/theme/foot.ini"
    for f in "$conf"/hooks/theme-set.d/*; do
      [[ ! -f $f ]] || bash "$f" "$(cat "$state/theme.name")"
    done ;;
  "omarchy plugin validate "*) test -f "$3/manifest.json" ;;
  "omarchy plugin list --json"|"omarchy-shell shell listPlugins")
    native=true; custom=false
    if [[ -e "$HOME/lock-enabled" ]]; then native=false; custom=true; fi
    echo "[{\"id\":\"omarchy.lock\",\"enabled\":$native},{\"id\":\"aurelorn.lock\",\"clonedFrom\":\"omarchy.lock\",\"enabled\":$custom},{\"id\":\"aurelorn.dock\"}]" ;;
  "omarchy plugin enable aurelorn.lock")
    jq '.bar.layout.tray //= [] | .bar.layout.right //= []' "$conf/shell.json" > "$conf/next"
    mv "$conf/next" "$conf/shell.json"
    [[ ! -e $HOME/refuse-lock ]] || exit 1
    touch "$HOME/lock-enabled" ;;
  "omarchy plugin disable aurelorn.lock") rm -f "$HOME/lock-enabled" ;;
  "omarchy-shell lock status")
    echo "{\"passwordPam\":true,\"locked\":${LOCKED:-false},\"sessionLocked\":false,\"requested\":false,\"pending\":false,\"authenticating\":false}" ;;
  "omarchy-shell shell rescanPlugins"|"hyprctl configerrors"|"omarchy-theme-set-foot ") ;;
  "hyprctl reload"|"hyprctl setcursor "*) echo ok ;;
  "hyprctl -j getoption "*) echo '{"bool":true,"float":0.75}' ;;
  "Hyprland --verify-config "*) echo 'config ok' ;;
  "tmux "*) exit 1 ;;
  "gsettings get "*"cursor-size") echo 24 ;;
  "gsettings get "*"cursor-theme") echo "'Adwaita'" ;;
  "gsettings get "*"high-contrast") echo false ;;
  "gsettings get "*) echo true ;;
  "gsettings set "*) ;;
  *) echo "Unexpected command: $0 $*" >&2; exit 2 ;;
esac
'''


class Setup(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="aurelorn setup ")))
        self.omarchy = self.home / ".config/omarchy"
        self.theme = self.omarchy / "themes/aurelorn"
        self.state = self.home / ".local/state/omarchy"
        self.name = self.state / "current/theme.name"
        (self.state / "current/theme").mkdir(parents=True)
        self.name.write_text("gruvbox\n")
        self.env = dict(HOME=str(self.home), XDG_RUNTIME_DIR=str(self.home),
                        OMARCHY_PATH="/usr/share/omarchy", HYPRLAND_INSTANCE_SIGNATURE="fixture",
                        PATH=f"{self.home}/bin:/usr/bin", LANG="C.UTF-8")
        for name in ("omarchy", "omarchy-shell", "omarchy-theme-set-foot", "gsettings",
                     "hyprctl", "Hyprland", "tmux"):
            self.put("bin/" + name, "#!/bin/bash\n" + DESKTOP).chmod(0o700)
        self.put(".config/hypr/hyprland.lua", 'require("hypr.looknfeel")')
        self.look = self.put(".config/hypr/looknfeel.lua", "-- keep\n")
        self.shell = self.put(".config/omarchy/shell.json", '{"plugins":[],"bar":{"layout":{"right":[]}}}')
        self.put(".config/gtk-3.0/gtk.css", "/* keep */")
        self.put(".zshrc", "# keep")
        self.put(".tmux.conf", "# keep")
        self.profile = self.home / ".config/fastfetch/config.jsonc"
        self.profile.parent.mkdir()
        self.profile.symlink_to(self.put("my-profile", "{}"))

    def put(self, name, text):
        path = self.home / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def call_script(self, action, *, installed=False, success=True):
        script = (self.theme if installed else ROOT) / action
        result = subprocess.run([script], env=self.env, cwd=self.home, encoding="utf8",
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60)
        self.assertEqual(result.returncode == 0, success, result.stdout)
        return result.stdout

    def restored(self):
        self.assertEqual(self.profile.readlink(), self.home / "my-profile")
        self.assertEqual(self.look.read_text(), "-- keep\n")
        self.assertEqual((self.home / ".zshrc").read_text(), "# keep")
        self.assertEqual((self.home / ".tmux.conf").read_text(), "# keep")
        self.assertEqual((self.home / ".config/gtk-3.0/gtk.css").read_text(), "/* keep */")
        self.assertFalse((self.home / "lock-enabled").exists())
        self.assertFalse((self.home / ".local/share/icons/Aurelorn").exists())
        self.assertFalse((self.home / ".local/bin/omarchy-launch-screensaver").is_symlink())
        self.assertFalse(list((self.omarchy / "hooks").rglob("*aurelorn*")))

    def test_complete_round_trip(self):
        self.put(".config/zen/profiles.ini", "[Profile0]\nPath=Default\nDefault=1\n")
        zen = self.put(".config/zen/Default/prefs.js", "").parent
        self.put(".config/obsidian/obsidian.json", json.dumps({
            "vaults": {name: {"path": str(self.home / name)} for name in ("Notes", "Work", "Drafts")}
        }))
        for name in ("Notes", "Work", "Drafts"):
            (self.home / name / ".obsidian").mkdir(parents=True)
        existing = self.home / "Work/.obsidian/snippets"
        existing.mkdir()
        self.call_script("install")
        self.assertTrue((zen / "chrome/aurelorn-applications.css").is_file())
        self.assertTrue((self.home / "Notes/.obsidian/snippets/aurelorn-manuscript.css").is_file())
        personal = self.put("Drafts/.obsidian/snippets/own.css", "/* personal */")
        self.call_script("install", installed=True)
        self.assertEqual(self.name.read_text().strip(), "aurelorn")
        self.assertEqual((self.home / ".zshrc").read_text().count(">>> Aurelorn terminal"), 1)
        self.assertEqual(len(list((self.omarchy / "hooks/theme-set.d").glob("*aurelorn*"))), 5)
        self.assertTrue((self.home / "lock-enabled").exists())
        self.assertTrue((self.home / ".local/share/icons/Aurelorn/cursors/zoom-in").exists())
        dock = self.omarchy / "plugins/aurelorn.dock"
        self.assertTrue((dock / "IconTint.qml").is_file())
        for view in ("AppGrid.qml", "DockWindow.qml"):
            self.assertEqual((dock / view).read_text().count("AurelornIcon {"), 2)
        self.assertEqual(self.profile.resolve(), self.omarchy / "aurelorn/fastfetch/config.jsonc")
        self.assertIn("aurelorn-applications", (self.home / ".config/gtk-3.0/gtk.css").read_text())
        self.assertIn("aurelorn-motion", self.look.read_text())
        self.call_script("uninstall", installed=True)
        self.assertEqual(self.name.read_text().strip(), "gruvbox")
        self.restored()
        self.assertEqual(json.loads(self.shell.read_text()), {"plugins": [], "bar": {"layout": {"right": []}}})
        self.assertFalse(self.theme.exists())
        self.assertFalse((zen / "chrome").exists())
        self.assertFalse((self.home / "Notes/.obsidian/snippets").exists())
        self.assertTrue(existing.is_dir())
        self.assertEqual(personal.read_text(), "/* personal */")
        self.assertFalse(list(self.home.rglob("*aurelorn*")))
        self.call_script("uninstall")

    def test_conflict_or_lock_stops_before_switch(self):
        self.env["LOCKED"] = "true"
        self.assertIn("unlocked", self.call_script("install", success=False))
        self.env.pop("LOCKED")
        foreign = self.put(".config/omarchy/hooks/theme-set.d/55-aurelorn-fastfetch", "private")
        self.assertIn("Preserving", self.call_script("install", success=False))
        self.assertEqual(foreign.read_text(), "private")
        self.assertFalse(self.theme.exists())
        self.assertEqual(self.name.read_text().strip(), "gruvbox")

    def test_edited_overlays_stop_uninstall_before_switch(self):
        self.call_script("install")
        for path, extra in (
            (self.omarchy / "hooks/theme-set.d/55-aurelorn-fastfetch", "# personal\n"),
            (self.omarchy / "plugins/aurelorn.lock/LockView.qml", "// personal\n"),
            (self.home / ".config/gtk-3.0/gtk.css", "/* personal */\n"),
        ):
            with self.subTest(path=path):
                original = path.read_text()
                changed = original.replace("aurelorn-applications end", "aurelorn-applications edited") + extra
                path.write_text(changed)
                self.assertIn("Preserving", self.call_script("uninstall", success=False))
                self.assertEqual(path.read_text(), changed)
                self.assertEqual(self.name.read_text().strip(), "aurelorn")
                self.assertTrue((self.home / "lock-enabled").exists())
                path.write_text(original)
        self.call_script("uninstall")
        self.restored()

    def test_unrelated_checkout_is_preserved(self):
        self.call_script("install")
        moved = self.theme.rename(self.home / "original")
        other = self.put(".config/omarchy/themes/aurelorn/private", "keep")
        self.assertIn("unrecognized", self.call_script("uninstall", success=False))
        (self.theme / ".git").mkdir()
        self.assertIn("installed checkout", self.call_script("uninstall", success=False))
        self.assertEqual(other.read_text(), "keep")
        self.assertEqual(self.name.read_text().strip(), "aurelorn")
        self.theme.rename(self.home / "unrelated")
        moved.rename(self.theme)
        self.call_script("uninstall")
        self.restored()

    def test_existing_base_and_manual_hooks(self):
        self.name.write_text("aurelorn\n")
        for name in ("50-aurelorn-shibumi", "55-aurelorn-fastfetch"):
            old_hook = (ROOT / "extras" / name).read_text().replace("$1 == --remove || ", "")
            self.put(".config/omarchy/hooks/theme-set.d/" + name, old_hook)
        # Manual Fastfetch setup has already installed the profile.
        dest = self.omarchy / "aurelorn/fastfetch/config.jsonc"
        dest.parent.mkdir(parents=True)
        dest.write_bytes((ROOT / "extras/fastfetch/config.jsonc").read_bytes())
        (dest.parent / "render.py").write_bytes((ROOT / "extras/fastfetch/render.py").read_bytes())
        self.profile.rename(self.profile.with_name(".pre-aurelorn.jsonc"))
        self.profile.symlink_to(dest)
        self.call_script("install")
        self.call_script("uninstall", installed=True)
        self.restored()
        self.assertEqual(self.name.read_text().strip(), "tokyo-night")

    def test_partial_failure_restores_user_files(self):
        self.put("refuse-lock", "")
        result = self.call_script("install", success=False)
        self.assertIn("Application Ecosystem installed", result)
        self.assertIn("Restoring the previous theme", result)
        self.restored()
        self.assertEqual(self.name.read_text().strip(), "gruvbox")
        self.call_script("uninstall")
        self.assertFalse(self.theme.exists())

    def test_other_theme_and_local_edits(self):
        self.call_script("install")
        config = json.loads(self.shell.read_text())
        config["bar"]["layout"]["tray"].append({"id": "personal"})
        self.shell.write_text(json.dumps(config))
        self.env["OMARCHY_THEME_WAIT"] = "1"
        subprocess.run(["omarchy", "theme", "set", "nord"], env=self.env, check=True)
        (self.theme / "personal").write_text("keep")
        self.call_script("uninstall", installed=True)
        self.restored()
        self.assertEqual(self.name.read_text().strip(), "nord")
        self.assertEqual(json.loads(self.shell.read_text())["bar"]["layout"]["tray"], [{"id": "personal"}])
        self.assertFalse(self.theme.exists())
        backup, = (self.state / "backups").glob("aurelorn-local.*/theme/personal")
        self.assertEqual(backup.read_text(), "keep")


if __name__ == "__main__":
    unittest.main()
