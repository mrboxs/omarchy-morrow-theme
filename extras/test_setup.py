"""Exercise the complete install with real component scripts and a private shell fixture."""
import hashlib
import json
import subprocess
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "e6e40441e78faf0b9255c5c8f7e82209fc7ad241"  # Morrow's initial import
BASE_THEME = "ff4fab23c8b9c1a1c2fadaba2b5ada98e46f9465"
PREVIOUS_DESKTOP = "0fa13105b78cb3e59464b34b940e56ea26435691"
PREVIOUS_MENU = "40db0da7a2c09edb90513067850b6e3e4f55f243"

# Model the theme switch, including the hooks Omarchy calls before returning
# when OMARCHY_THEME_WAIT=1. Never contact a user's IPC socket or running apps.
DESKTOP = r'''
set -eu
state=$HOME/.local/state/omarchy/current
conf=$HOME/.config/omarchy
shell=$conf/shell.json
edit() {
  jq "$@" "$shell" > "$conf/next"
  cat "$conf/next" > "$shell"
  rm "$conf/next"
}
case "${0##*/} $*" in
  "omarchy theme default") echo tokyo-night ;;
  "omarchy theme set "*|"omarchy theme refresh")
    [[ $OMARCHY_THEME_WAIT == 1 ]]
    if [[ $2 == set ]]; then echo "$3" > "$state/theme.name"; fi
    rm -f "$state/theme/btop.theme"
    echo -e "[colors-dark]\nblur=yes" > "$state/theme/foot.ini"
    # Model config.reloaded, including a late callback after leaving Morrow.
    if [[ -f $conf/morrow/motion/foot.py ]]; then
      python3 -B "$conf/morrow/motion/foot.py"
    fi
    for f in "$conf"/hooks/theme-set.d/*; do
      [[ ! -f $f ]] || bash "$f" "$(cat "$state/theme.name")" || echo "$f" >> "$HOME/hook-errors"
    done ;;
  "omarchy plugin validate "*) test -f "$3/manifest.json" ;;
  "omarchy plugin list --json"|"omarchy-shell shell listPlugins")
    shopt -s nullglob
    [[ -f $shell ]] || shell=$OMARCHY_PATH/config/omarchy/shell.json
    jq -s '.[0] as $cfg | [ {id:"omarchy.lock", enabled:($cfg.disabledPlugins // [] |
      index("omarchy.lock") == null)}, (.[1:][] | .id as $id |
      {id:$id,clonedFrom:.omarchy.clonedFrom,enabled:any($cfg.plugins[]?; .id == $id)}) ]' \
      "$shell" "$conf"/plugins/*/manifest.json ;;
  "omarchy plugin enable "*|"omarchy plugin disable "*)
    [[ ${LOCKED:-false} == false ]]
    echo "$*" >> "$HOME/plugin-log"
    edit '.bar.layout.tray //= [] | .bar.layout.right //= []'
    if [[ $3 == omarchy.lock || $2 == disable ]]; then
      edit --arg id "$3" '
        def drop: if $id == "omarchy.lock" then endswith(".lock") else . == $id end;
        .plugins |= map(select(.id | drop | not)) |
        .disabledPlugins -= ["omarchy.lock"] | .cloneSourceRestores |= map(select(drop | not)) |
        del(.disabledPlugins | select(. == [])) | del(.cloneSourceRestores | select(. == []))'
    else
      [[ -f $conf/plugins/$3/manifest.json ]]
      if [[ $3 == morrow.lock && -e $HOME/refuse-lock ]]; then exit 1; fi
      # Enabling a clone only displaces the native provider, never another clone.
      edit --arg id "$3" '.plugins += [{id:$id}] | .disabledPlugins += ["omarchy.lock"] |
          .cloneSourceRestores += [$id]'
      if [[ $3 == morrow.lock && -e $HOME/timeout-lock ]]; then exit 1; fi
    fi ;;
  "omarchy-shell lock status")
    pam=true
    if [[ -e $HOME/fail-after-motion && $(cat "$state/theme/foot.ini") == *alpha-mode=default* ]]; then
      pam=false
    fi
    if [[ -e $HOME/missing-lock ]] && jq -e 'any(.plugins[]?; .id == "morrow.lock")' "$shell" >/dev/null; then
      echo "Target not found." >&2
      exit 1
    fi
    if [[ -e $HOME/broken-pam ]] && jq -e 'any(.plugins[]?; .id == "morrow.lock")' "$shell" >/dev/null; then pam=false; fi
    if [[ -e $HOME/broken-previous ]] && jq -e 'any(.plugins[]?; .id == "personal.lock")' "$shell" >/dev/null; then pam=false; fi
    echo "{\"passwordPam\":$pam,\"locked\":${LOCKED:-false},\"sessionLocked\":false,\"requested\":false,\"pending\":false,\"authenticating\":false}" ;;
  "omarchy-hyprland-session-locked ") exit "${COMPOSITOR_LOCK_STATUS:-1}" ;;
  "omarchy-shell shibumi-suite setBarAppearance accent "*)
    [[ ! -e $HOME/keep-bar ]] || { touch "$HOME/bar-changed"; exit 1; }
    edit --arg value "$4" '(.plugins[] | select(.id=="hancore.shibumi.state")).shibumi.presentation.accent = $value'
    echo ok ;;
  "omarchy bar background "*)
    [[ ! -e $HOME/keep-bar ]] || { touch "$HOME/bar-changed"; exit 1; }
    edit --arg value "$3" '.bar.background = $value' ;;
  "foot -C -c "*|"omarchy-restart-btop "|"herdr config check"|"omarchy-restart-herdr ") ;;
  "omarchy-shell shell rescanPlugins"|"hyprctl configerrors"|"omarchy-theme-set-foot ") ;;
  "hyprctl reload"|"hyprctl setcursor "*) echo ok ;;
  "hyprctl -j getoption "*) echo '{"bool":true,"float":0.75}' ;;
  "Hyprland --verify-config "*) echo 'config ok' ;;
  "tmux "*) exit 1 ;;
  "gsettings get "*"cursor-size") echo 24 ;;
  "gsettings get "*"cursor-theme") cat "$HOME/cursor" 2>/dev/null || echo "'Adwaita'" ;;
  "gsettings get "*"high-contrast") echo false ;;
  "gsettings get "*) echo true ;;
  "gsettings set "*"cursor-theme "*) echo "'$4'" > "$HOME/cursor" ;;
  *) echo "Unexpected command: $0 $*" >&2; exit 2 ;;
esac
'''


class Setup(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="morrow setup ")))
        self.omarchy = self.home / ".config/omarchy"
        self.theme = self.omarchy / "themes/morrow"
        self.state = self.home / ".local/state/omarchy"
        self.name = self.state / "current/theme.name"
        (self.state / "current/theme").mkdir(parents=True)
        self.name.write_text("gruvbox\n")
        self.env = {
            "HOME": str(self.home), "XDG_RUNTIME_DIR": str(self.home / "run"),
            "XDG_CONFIG_HOME": str(self.home / ".config"), "XDG_DATA_HOME": str(self.home / ".local/share"),
            "XDG_STATE_HOME": str(self.home / ".local/state"), "XDG_CACHE_HOME": str(self.home / ".cache"),
            "TMPDIR": str(self.home / "run"), "OMARCHY_THEME_WAIT": "1", "GIT_NO_LAZY_FETCH": "1",
            "OMARCHY_PATH": "/usr/share/omarchy", "HYPRLAND_INSTANCE_SIGNATURE": "fixture",
            "PATH": str(self.home / "bin"), "LANG": "C.UTF-8",
        }
        (self.home / "run").mkdir(mode=0o700)
        (self.home / "bin").mkdir()
        # No fallback to real desktop programs, even ones added by future installers.
        for name in ("bash", "cat", "cmp", "cp", "diff", "dirname", "flock", "git", "jq", "ln",
                     "mkdir", "mktemp", "mv", "python3", "readlink", "realpath", "rm", "sleep",
                     "touch", "unlink"):
            (self.home / "bin" / name).symlink_to("/usr/bin/" + name)
        for name in ("omarchy", "omarchy-shell", "omarchy-theme-set-foot", "gsettings",
                     "hyprctl", "Hyprland", "tmux", "foot", "omarchy-restart-btop",
                     "omarchy-restart-herdr", "herdr", "omarchy-hyprland-session-locked"):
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
        result = subprocess.run([script], env=self.env, cwd=self.home, encoding="utf8", check=False,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60)
        self.assertEqual(result.returncode == 0, success, result.stdout)
        if success:
            self.assert_no_hook_errors()
        return result.stdout

    def assert_no_hook_errors(self):
        log = self.home / "hook-errors"
        if log.exists():
            self.fail(log.read_text())

    def assert_provider(self, expected):
        plugins = json.loads(subprocess.check_output(["omarchy", "plugin", "list", "--json"], env=self.env))
        self.assertEqual([p["id"] for p in plugins if p["enabled"] and
                          (p["id"] == "omarchy.lock" or p.get("clonedFrom") == "omarchy.lock")], [expected])
        status = json.loads(subprocess.check_output(["omarchy-shell", "lock", "status"], env=self.env))
        self.assertIs(status["passwordPam"], True)

    def lock_runtime(self):
        plugin = self.omarchy / "plugins/morrow.lock"
        service = json.loads((plugin / "manifest.json").read_bytes())["entryPoints"]["service"]
        self.assertRegex(service, r"^qml-[a-f0-9]{64}/MorrowLock\.qml$")
        self.assertTrue((plugin / service).is_file())
        return (plugin / service).parent

    def snapshot(self):
        # Include dotfiles, hooks, receipts, plugin code, private data and symlink
        # targets. Omarchy regenerates current/theme on each selection.
        result = {}
        for path in self.home.rglob("*"):
            key = path.relative_to(self.home)
            if (key.parts[0] in ("bin", "run", "plugin-log", "source")
                    or path.is_relative_to(self.state / "current/theme")):
                continue
            if path.is_symlink():
                value = path.readlink()
            elif path == self.shell:
                value = json.loads(path.read_bytes())
            elif path.is_file():
                with path.open("rb") as stream:
                    value = hashlib.file_digest(stream, "sha256").hexdigest()
            else:
                value = None
            result[str(key)] = path.lstat().st_mode, value
        return result

    def assert_snapshot(self, before):
        after = self.snapshot()
        self.assertEqual(before.keys() ^ after.keys(), set())
        for path in before:
            self.assertEqual(before[path], after[path], path)

    def switch(self, name):
        subprocess.run(["omarchy", "theme", "set", name], env=self.env, cwd=self.home, check=True)
        self.assert_no_hook_errors()

    def extract_import(self, revision):
        # Exercise the real, unmodified predecessor from THIS repo. No sibling
        # checkout, network, personal profiles or desktop IPC are involved.
        if subprocess.run(["git", "cat-file", "-e", revision], cwd=ROOT, env=self.env, check=False,
                          stderr=subprocess.DEVNULL).returncode:
            self.skipTest(f"Needs Morrow commit {revision}")
        with tempfile.TemporaryFile() as archive:
            subprocess.run(["git", "archive", revision], cwd=ROOT, env=self.env, stdout=archive, check=True)
            archive.seek(0)
            with tarfile.open(fileobj=archive) as source:
                source.extractall(self.home / "source", filter="data")

    def test_upgrade_from_base_theme(self):
        self.extract_import(BASE_THEME)
        self.call_script(self.home / "source/install")
        lock = self.omarchy / "plugins/morrow.lock"
        original = (lock / "Service.qml").read_bytes()
        self.assertTrue((lock / "aurelorn-symbol-gold.svg").is_file())
        self.call_script("install")
        self.assertFalse((lock / "aurelorn-symbol-gold.svg").exists())
        self.assertEqual((lock / "morrow-symbol.svg").read_bytes(), (ROOT / "assets/brand/morrow-symbol.svg").read_bytes())
        self.assertEqual((self.lock_runtime() / "Service.qml").read_bytes(), original)
        self.assert_provider("morrow.lock")
        self.assertTrue((self.profile.resolve().parent / "artwork.json").is_file())
        self.call_script("uninstall")
        self.restored()

    def test_upgrade_from_desktop_keeps_profiles(self):
        self.extract_import("894ba47a51aa2ce75a75af5d0b5d113f1a8ffff0")
        self.put(".config/vesktop/settings/settings.json",
                 '{"enabledThemes":["vencord.theme.css"],"useQuickCss":true}')
        css = self.put(".config/vesktop/settings/quickCss.css", "/* my CSS */\n")
        herdr = self.put(".config/herdr/config.toml", '[ui]\naccent = "blue"\n')
        self.call_script(self.home / "source/install")
        service = self.lock_runtime()
        css.write_text(css.read_text() + "/* after install */\n")
        self.call_script("install")
        self.assertEqual(self.lock_runtime(), service)
        self.assertIn("--morrow-selected-text: #FFE2A7", css.read_text())
        self.assertIn('accent = "#FFE2A7"', herdr.read_text())
        self.assertEqual((self.theme / "chromium.theme").read_text().strip(), "31,26,47")
        self.assertIn("╰─", (self.home / ".local/share/morrow/terminal/starship.toml").read_text())
        self.switch("nord")
        personal = "/* my CSS */\n/* after install */\n"
        self.assertEqual(css.read_text(), personal)
        self.assertEqual(herdr.read_text(), '[ui]\naccent = "blue"\n')
        self.switch("morrow")
        self.assertEqual(css.read_text().count("morrow-applications begin"), 1)
        self.call_script("uninstall")
        self.assertEqual(css.read_text(), personal)
        self.assertEqual(herdr.read_text(), '[ui]\naccent = "blue"\n')
        self.restored()

    def test_motion_upgrade_keeps_bar_and_unlock(self):
        self.extract_import("4d0944909c97f189ec41bb6fb12dc057a4978ac4")
        self.put("keep-bar", "")
        self.call_script(self.home / "source/install")
        bar = json.loads(self.shell.read_bytes())["bar"]
        unlock = self.theme / "extras/lock/dial/third-turn.mp4"
        previous = unlock.read_bytes()
        ini = self.state / "current/theme/foot.ini"
        self.assertIn("alpha=0.80", ini.read_text())
        # Fail after publishing the new profile, while Morrow is still active.
        fault = self.put("fail-after-motion", "")
        original = ini.read_bytes()
        before = self.snapshot()
        self.assertIn("Luna Lace motion installed", self.call_script("install", success=False))
        self.assert_snapshot(before)
        self.assertEqual(ini.read_bytes(), original)
        fault.unlink()
        self.call_script("install")
        self.assertIn("alpha=0.86\nalpha-mode=default", ini.read_text())
        self.assertEqual(self.look.read_text().count("-- morrow-motion begin"), 1)
        self.assertEqual(json.loads(self.shell.read_bytes())["bar"], bar)
        self.assertFalse((self.home / "bar-changed").exists())
        self.assertEqual(unlock.read_bytes(), previous)
        for name in ("backgrounds/intros/00-a-single-shadow.mp4", "backgrounds/intros/01-the-black-ribbon.mp4",
                     "extras/motion/intro.py", "extras/motion/ribbon.py"):
            self.assertEqual((self.theme / name).read_bytes(), (ROOT / name).read_bytes())
        self.call_script("uninstall", installed=True)
        self.restored()

    def test_upgrade_from_identity_preserves_provider_and_service(self):
        self.extract_import("19fb32433144815e3ae20d67cc8a88d66f8ee344")
        original = self.bar_profile()
        self.call_script(self.home / "source/install")
        lock = self.omarchy / "plugins/morrow.lock"
        saved = self.state / "morrow-lock.json"
        previous = saved.read_bytes()
        service = (lock / "Service.qml").read_bytes()
        self.call_script("install")
        self.assert_bar_unchanged(original)
        self.assert_provider("morrow.lock")
        self.assertEqual(saved.read_bytes(), previous)
        runtime = self.lock_runtime()
        self.assertEqual((runtime / "Service.qml").read_bytes(), service)
        self.assertTrue((runtime / "dial/third-turn.mp4").is_file())
        ui = (runtime / "LockView.qml").read_text()
        self.assertIn("echoMode: TextInput.Password", ui)
        self.assertIn("passwordMaskDelay: 0", ui)
        for name in ("menu", "osd", "notifications"):
            self.assertTrue((self.omarchy / f"plugins/morrow.{name}/manifest.json").is_file())
        self.call_script("uninstall")
        self.restored()

    def test_failed_identity_upgrade_restores_base_theme(self):
        self.extract_import(BASE_THEME)
        self.bar_profile()
        self.call_script(self.home / "source/install")
        self.switch("nord")
        fault = self.put("refuse-lock", "")
        before = self.snapshot()
        self.assertIn("Restoring the previous theme", self.call_script("install", success=False))
        self.assert_snapshot(before)
        self.assert_provider("omarchy.lock")
        fault.unlink()
        self.call_script("uninstall", installed=True)
        self.restored()

    def test_retry_after_flat_lock_failed_to_load(self):
        self.extract_import("19fb32433144815e3ae20d67cc8a88d66f8ee344")
        for name in ("49-morrow-leave", "50-morrow-shibumi"):
            hook = (self.home / "source/extras" / name).read_text()
            self.put(".config/omarchy/hooks/theme-set.d/" + name, hook)
        old_script = (self.home / "source/extras/lock/provider.py").read_text()
        script = self.put(".config/omarchy/morrow/lock.py", old_script)
        self.put(".local/state/omarchy/morrow-lock.json", '{"previous":"omarchy.lock"}')
        lock = self.omarchy / "plugins/morrow.lock"
        lock.parent.mkdir()
        subprocess.run([ROOT / "extras/lock/install", "--build", lock], check=True, env=self.env)
        # Recreate the failed flat install before the user re-enabled Omarchy Lock.
        runtime = self.lock_runtime()
        for path in list(runtime.iterdir()):
            path.rename(lock / path.name)
        runtime.rmdir()
        manifest = lock / "manifest.json"
        manifest.write_text(manifest.read_text().replace(runtime.name + "/", ""))
        edited = lock / "LockView.qml"
        view = edited.read_bytes()
        edited.write_bytes(view + b"// personal\n")
        before = self.snapshot()
        self.assertIn("Preserving", self.call_script("install", success=False))
        self.assert_snapshot(before)
        edited.write_bytes(view)
        self.call_script("install")
        self.assertFalse((self.omarchy / "hooks/theme-set.d/50-morrow-shibumi").exists())
        self.assertEqual(self.lock_runtime(), runtime)
        self.assertEqual(script.read_bytes(), (ROOT / "extras/lock/provider.py").read_bytes())
        self.assert_provider("morrow.lock")
        self.call_script("uninstall")
        self.restored()

    def bar_profile(self):
        self.put(".config/omarchy/plugins/hancore.shibumi.bar/manifest.json",
                 '{"id":"hancore.shibumi.bar"}')
        plugin = ".config/omarchy/plugins/hancore.shibumi.workspaces/"
        self.put(plugin + "manifest.json", json.dumps({
            "id": "hancore.shibumi.workspaces", "schemaVersion": 1, "version": "1",
            "author": "test", "license": "MIT", "barWidget": {}}))
        self.put(plugin + "WorkspacePanel.qml", "")
        self.put(plugin + "BarWidget.qml", """moduleName: "hancore.shibumi.workspaces"
Qt.resolvedUrl("WorkspacePanel.qml")
monitor: perMonitorWorkspaces
monitorBlock: perMonitorWorkspaces
return perMonitorWorkspaces ? workspaceService.slotOf(id) : id
readonly property int numberWidth: Commons.Style.space(20)
geometryStyle === "numbers" ? Commons.Style.space(22)
Behavior on implicitWidth {
id: numberMarker
            Rectangle {}
          }
""")
        config = {
            "plugins": [{"id": "hancore.shibumi.state", "shibumi": {
                "presentation": {"shellStyle": "shibumi", "accent": "color05"},
                "workspace": {"style": "numbers", "mode": "active"},
                "order": {"left": ["G1", "G2", "G6"], "center": ["G8"],
                          "right": ["G9", "G10", "G11", "G14", "G12", "G13", "G15"]},
                "widgets": {"G12": {"enabledV1": False, "enabledV2": True}}}}],
            "bar": {"id": "hancore.shibumi.bar", "background": "glassy",
                    "layout": {"left": [{"id": "hancore.shibumi.workspaces"}],
                               "center": [], "right": [], "tray": []}},
            "dock": {"pinned": ["personal"]}}
        self.shell.write_text(json.dumps(config))
        return config

    def assert_bar_unchanged(self, original):
        current = json.loads(self.shell.read_bytes())
        self.assertEqual(current["bar"], original["bar"])
        self.assertEqual(current["plugins"][0], original["plugins"][0])
        self.assertEqual(current["dock"], original["dock"])
        self.assertFalse((self.home / "bar-changed").exists())
        self.assertFalse((self.omarchy / "hooks/theme-set.d/50-morrow-shibumi").exists())
        self.assertFalse(list(self.state.glob("*morrow-shibumi*")))
        self.assertFalse((self.omarchy / "morrow/identity/workspaces").exists())
        if (self.state / "morrow-install.json").exists():
            receipt = json.loads((self.state / "morrow-install.json").read_bytes())
            self.assertNotIn("50-morrow-shibumi", receipt["files"])
        if (self.state / "morrow-identity.json").exists():
            saved = json.loads((self.state / "morrow-identity.json").read_bytes())
            self.assertFalse({"watch", "workspaces"}.intersection(saved))

    def test_fresh_install_ignores_third_party_bar(self):
        original = self.bar_profile()
        self.put("keep-bar", "")
        self.put(".config/omarchy/plugins/hancore.shibumi.workspaces/BarWidget.qml", "different version")
        personal = self.put(".config/omarchy/plugins/morrow.player/notes", "mine")
        self.call_script("install")
        self.assertEqual({p.name for p in (self.omarchy / "plugins").glob("morrow.*")},
                         {"morrow.player", "morrow.dock", "morrow.menu", "morrow.notifications",
                          "morrow.osd", "morrow.lock"})
        self.assert_bar_unchanged(original)
        self.switch("nord")
        self.assert_bar_unchanged(original)
        self.switch("morrow")
        self.assert_bar_unchanged(original)
        self.call_script("uninstall")
        self.assert_bar_unchanged(original)
        self.assertEqual(personal.read_text(), "mine")

    def test_upgrade_restores_moved_menu_and_keeps_other_panels(self):
        self.extract_import(PREVIOUS_MENU)
        original = {"plugins": [{"id": "omarchy.menu", "language": "en"}],
                    "bar": {"layout": {"left": [{"id": "omarchy.menu"}], "right": []}}}
        self.shell.write_text(json.dumps(original))
        self.call_script(self.home / "source/install")
        menu = self.omarchy / "plugins/morrow.menu"
        current = json.loads(self.shell.read_bytes())
        layout = current["bar"]["layout"]
        button = layout["left"].pop()
        self.assertEqual(button["id"], "morrow.menu")
        layout["right"].append({**button, "option": "edited"})
        self.shell.write_text(json.dumps(current))

        personal = self.put(".config/omarchy/plugins/morrow.menu/notes", "keep")
        before = self.snapshot()
        self.assertIn("Preserving", self.call_script("install", success=False))
        self.assert_snapshot(before)
        personal.unlink()
        self.call_script("install")
        self.assertFalse(list(menu.rglob("BarWidget.qml")))
        self.assertEqual(json.loads((menu / "manifest.json").read_bytes())["kinds"], ["menu"])
        current = json.loads(self.shell.read_bytes())
        self.assertEqual(current["bar"]["layout"]["right"], [{"id": "omarchy.menu", "option": "edited"}])
        self.assertEqual(current["plugins"][0], original["plugins"][0])
        self.assertIn({"id": "morrow.menu", "language": "en"}, current["plugins"])
        self.assertNotIn("morrow.menu", current["cloneSourceRestores"])
        self.assertNotIn("omarchy.menu", current["disabledPlugins"])
        saved = json.loads((self.state / "morrow-identity.json").read_bytes())
        self.assertNotIn("menuButton", saved)
        self.assertEqual(saved["panels"], ["menu", "notifications", "osd"])
        self.switch("nord")
        self.switch("morrow")
        self.assertEqual(json.loads(self.shell.read_bytes()), current)
        self.call_script("uninstall", installed=True)
        original["bar"]["layout"] = {"left": [], "right": [{"id": "omarchy.menu", "option": "edited"}]}
        self.assertEqual(json.loads(self.shell.read_bytes()), original)
        self.restored()

    def test_upgrade_retires_active_bar(self):
        self.extract_import(PREVIOUS_DESKTOP)
        original = self.bar_profile()
        self.call_script(self.home / "source/install")
        before = json.loads(self.shell.read_bytes())
        self.assertEqual(before["plugins"][0]["shibumi"]["order"]["center"], ["G:morrow.clock"])
        self.assertEqual(before["bar"]["background"], "opaque")
        saved = self.state / "morrow-identity.json"
        previous = json.loads(saved.read_bytes())
        previous.pop("watch")
        previous.pop("workspaces")
        cursor = self.put("cursor", "'Personal'\n")
        self.put("keep-bar", "")
        self.call_script("install")
        self.assertEqual(json.loads(saved.read_bytes()), previous)
        self.assertEqual(cursor.read_text(), "'Personal'\n")
        self.assert_bar_unchanged(original)
        self.assertEqual({p.name for p in (self.omarchy / "plugins").glob("morrow.*")},
                         {"morrow.dock", "morrow.menu", "morrow.notifications", "morrow.osd", "morrow.lock"})
        self.assert_provider("morrow.lock")
        self.call_script("uninstall", installed=True)
        self.assert_bar_unchanged(original)
        self.restored()

    def test_upgrade_inactive_bar_does_not_reactivate_old_widgets(self):
        self.extract_import(PREVIOUS_DESKTOP)
        original = self.bar_profile()
        self.call_script(self.home / "source/install")
        self.switch("nord")
        self.put("keep-bar", "")
        fault = self.put("refuse-lock", "")
        before = self.snapshot()
        self.assertIn("Restoring the previous theme", self.call_script("install", success=False))
        self.assert_snapshot(before)
        fault.unlink()
        self.call_script("install")
        self.assert_bar_unchanged(original)
        self.call_script("uninstall")
        self.assert_bar_unchanged(original)
        self.restored()

    def test_uninstall_old_bar_preserves_edits(self):
        self.extract_import(PREVIOUS_DESKTOP)
        original = self.bar_profile()
        self.call_script(self.home / "source/install")
        hook = self.omarchy / "hooks/theme-set.d/50-morrow-shibumi"
        source = hook.read_bytes()
        hook.write_bytes(source + b"# personal\n")
        before = self.snapshot()
        self.assertIn("Preserving", self.call_script("install", success=False))
        self.assert_snapshot(before)
        hook.write_bytes(source)
        personal = self.put(".config/omarchy/plugins/morrow.audio/notes", "mine")
        before = self.snapshot()
        self.assertIn("Preserving", self.call_script("uninstall", success=False))
        self.assert_snapshot(before)
        personal.unlink()
        current = json.loads(self.shell.read_bytes())
        for config in (current, original):
            config["plugins"][0]["shibumi"]["presentation"]["accent"] = "color09"
            config["plugins"][0]["shibumi"]["workspace"]["mode"] = "8"
            config["bar"]["background"] = "none"
        self.shell.write_text(json.dumps(current))
        self.call_script("uninstall")
        self.assert_bar_unchanged(original)
        self.assertFalse(list((self.omarchy / "plugins").glob("morrow.*")))
        self.restored()

    def aurelorn(self):
        self.extract_import(BASE)
        self.bar_profile()
        self.put(".config/herdr/config.toml", '[ui]\naccent = "blue"\n')
        self.put(".config/zen/profiles.ini", "[Profile0]\nPath=Default\nDefault=1\n")
        self.put(".config/zen/Default/prefs.js", "")
        self.put(".config/obsidian/obsidian.json",
                 json.dumps({"vaults": {"notes": {"path": str(self.home / "notes")}}}))
        self.put("notes/.obsidian/appearance.json", '{"enabledCssSnippets":["personal"]}')
        self.call_script(self.home / "source/install")
        self.assert_active("aurelorn")
        return self.snapshot()

    def assert_active(self, slug):
        self.assertEqual(self.name.read_text().strip(), slug)
        self.assert_provider(slug + ".lock")
        foot = (self.state / "current/theme/foot.ini").read_text()
        self.assertEqual(foot.count("# morrow-motion begin"), int(slug == "morrow"))
        self.assertEqual(self.profile.resolve(), self.omarchy / slug / "fastfetch/config.jsonc")
        self.assertEqual((self.home / ".local/bin/omarchy-launch-screensaver").resolve(strict=True),
                         self.omarchy / slug / "identity/screensaver/omarchy-launch-screensaver")
        self.assertTrue((self.home / ".local/share" / slug / "terminal/active").exists())
        self.assertEqual((self.home / "cursor").read_text().strip(), repr(slug.title()))
        shell = json.loads(self.shell.read_bytes())
        self.assertIn({"id": slug + ".dock"}, shell["plugins"])
        state = shell["plugins"][0]["shibumi"]
        if slug == "aurelorn":
            self.assertEqual(state["presentation"]["accent"], "color03")
            self.assertEqual(state["order"]["left"], ["G1", "G:aurelorn.workspaces", "G6"])
        else:
            self.assertEqual(state["presentation"]["accent"], "color05")
            self.assertEqual(state["order"]["left"], ["G1", "G2", "G6"])
            self.assertEqual(shell["bar"]["background"], "glassy")
        self.assertIn(slug + "-applications", (self.home / ".config/gtk-3.0/gtk.css").read_text())
        self.assertEqual(json.loads((self.home / "notes/.obsidian/appearance.json").read_bytes())
                         ["enabledCssSnippets"], ["personal", slug + "-manuscript"])

    def test_alongside_aurelorn(self):
        before = self.aurelorn()
        fixed = tuple(".config/omarchy/" + name for name in
                      ("themes/aurelorn/", "hooks/", "plugins/aurelorn.", "aurelorn/", "plugins/hancore."))
        for installed in (False, True):
            self.call_script("install", installed=installed)
            self.assert_active("morrow")
            self.assertEqual(json.loads((self.state / "morrow-install.json").read_bytes())["previous"], "aurelorn")
            for name in (".zshrc", ".tmux.conf"):
                self.assertEqual((self.home / name).read_text().count(">>> Morrow terminal"), 1)
            for event, count in (("theme-set.d", 6), ("post-boot.d", 5)):
                self.assertEqual(len(list((self.omarchy / "hooks" / event).glob("*morrow*"))), count)
            self.assertFalse((self.home / ".local/share/aurelorn/terminal/active").exists())
            after = self.snapshot()
            for path, saved in before.items():
                if path.startswith(fixed) or path.endswith("aurelorn-install.json"):
                    self.assertEqual(after.get(path), saved, path)
            native = Path(self.env["OMARCHY_PATH"]) / "shell/plugins/lock/Service.qml"
            self.assertEqual((self.lock_runtime() / "Service.qml").read_bytes(), native.read_bytes())
        self.assertEqual((self.home / "plugin-log").read_text().count("enable morrow.lock"), 1)
        self.call_script("uninstall", installed=True)
        self.assert_active("aurelorn")
        self.assert_snapshot(before)

    def test_switching_and_inactive_removal(self):
        self.aurelorn()
        self.call_script("install")
        self.switch("aurelorn")
        self.assert_active("aurelorn")
        self.assertFalse((self.home / ".local/share/morrow/terminal/active").exists())
        self.switch("morrow")
        for hook in sorted((self.omarchy / "hooks/theme-set.d").glob("*morrow*")):
            subprocess.run(["bash", hook, "aurelorn"], env=self.env, check=True)
        for hook in sorted((self.omarchy / "hooks/post-boot.d").iterdir()):
            subprocess.run(["bash", hook], env=self.env, check=True)
        self.assert_active("morrow")
        self.switch("nord")
        self.assert_provider("aurelorn.lock")
        self.assertEqual(self.profile.readlink(), self.home / "my-profile")
        self.assertEqual((self.home / ".config/herdr/config.toml").read_text(), '[ui]\naccent = "blue"\n')
        self.assertEqual((self.home / ".config/gtk-3.0/gtk.css").read_text(), "/* keep */")
        shell = json.loads(self.shell.read_bytes())
        self.assertEqual(shell["bar"]["background"], "glassy")
        self.assertEqual(shell["plugins"][0]["shibumi"]["presentation"]["accent"], "color05")
        self.assertEqual(shell["plugins"][0]["shibumi"]["order"]["left"], ["G1", "G2", "G6"])
        self.call_script("uninstall")
        self.assertEqual(self.name.read_text().strip(), "nord")
        self.assert_provider("aurelorn.lock")
        self.assertFalse(list(self.home.rglob("*morrow*")))
        self.switch("aurelorn")
        self.assert_active("aurelorn")

    @unittest.skipUnless(Path("/usr/bin/zsh").exists(), "requires Zsh")
    def test_two_prompt_hooks_in_one_shell(self):
        self.aurelorn()
        self.call_script("install")
        # Keep the same shell and run precmd exactly in registration order.
        script = r"""
            source "$HOME/.zshrc"
            for name in morrow aurelorn morrow nord; do
                omarchy theme set "$name" >/dev/null || exit 1
                for hook in "${precmd_functions[@]}"; do "$hook"; done
                print -r -- "$STARSHIP_CONFIG|$LG_CONFIG_FILE|$FZF_DEFAULT_OPTS|$FZF_CTRL_T_OPTS"
            done
        """
        env = self.env | {"STARSHIP_CONFIG": "/personal.toml", "LG_CONFIG_FILE": "personal",
                          "FZF_DEFAULT_OPTS": "--cycle", "TERM": "xterm-256color"}
        result = subprocess.run(["/usr/bin/zsh", "-dfi", "-c", script], env=env, cwd=self.home,
                                capture_output=True, text=True, timeout=60, check=True)
        self.assert_no_hook_errors()
        lines = result.stdout.splitlines()
        self.assertEqual(len(lines), 4, result)
        for row, slug in zip(lines, ("morrow", "aurelorn", "morrow")):
            prompt, git, opts, preview = row.split("|")
            self.assertIn(f"/{slug}/terminal/starship", prompt)
            self.assertEqual(git, f"personal,{self.home}/.local/share/{slug}/terminal/lazygit.yml")
            self.assertEqual(opts.count("--color="), 1)
            self.assertIn(f"${slug.upper()}_TERMINAL_DIR", preview)
        self.assertEqual(lines[-1], "/personal.toml|personal|--cycle|")
        self.call_script("uninstall")

    def test_aurelorn_recovers_when_lock_activation_fails(self):
        self.aurelorn()
        for fault in ("refuse-lock", "broken-pam", "missing-lock"):
            with self.subTest(fault=fault):
                flag = self.put(fault, "")
                before = self.snapshot()
                log = self.call_script("install", success=False)
                self.assertIn("Application Ecosystem installed", log)
                self.assertIn("Restoring the previous theme", log)
                if fault == "missing-lock":
                    self.assertIn("Restored Omarchy Lock", log)
                    self.assertNotIn("Target not found", log)
                self.assert_active("aurelorn")
                self.assert_snapshot(before)
                flag.unlink()

    def test_timeout_and_personal_lock(self):
        # The CLI can time out after applying a switch. Never enable twice.
        self.put("timeout-lock", "")
        self.put(".config/omarchy/plugins/personal.lock/manifest.json",
                 '{"id":"personal.lock","omarchy":{"clonedFrom":"omarchy.lock"}}')
        shell = json.loads(self.shell.read_bytes())
        shell.update(plugins=[{"id": "personal.lock", "pref": 12}, {"id": "custom"}],
                     disabledPlugins=["omarchy.lock"], cloneSourceRestores=["personal.lock"])
        self.shell.write_text(json.dumps(shell))
        self.call_script("install")
        self.assert_provider("morrow.lock")
        self.assertEqual((self.home / "plugin-log").read_text().count("enable morrow.lock"), 1)
        self.call_script("uninstall")
        self.assert_provider("personal.lock")
        self.assertEqual(json.loads(self.shell.read_bytes()), shell)

    def test_missing_target_never_switches_on_locked_or_unknown_compositor(self):
        self.put("missing-lock", "")
        self.put(".config/omarchy/plugins/morrow.lock/manifest.json",
                 '{"id":"morrow.lock","omarchy":{"clonedFrom":"omarchy.lock"}}')
        initial = self.shell.read_bytes()
        for status in ("0", "2"):
            with self.subTest(status=status):
                self.shell.write_bytes(initial)
                log = self.put("plugin-log", "")
                cmd = ["python3", "-B", "-c",
                       "from lock import provider as p; p.time.sleep = lambda _: None; p.enable(p.PLUGIN)"]
                result = subprocess.run(cmd, cwd=ROOT / "extras", capture_output=True, text=True,
                                        env=self.env | {"COMPOSITOR_LOCK_STATUS": status})
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("no lock service", result.stderr)
                self.assertEqual(log.read_text(), "plugin enable morrow.lock\n")
                self.assertIn("no lock service", self.call_script("install", success=False))
                self.assertEqual(log.read_text(), "plugin enable morrow.lock\n")

    def test_unavailable_previous_lock_keeps_native_until_retry(self):
        self.put(".config/omarchy/plugins/personal.lock/manifest.json",
                 '{"id":"personal.lock","omarchy":{"clonedFrom":"omarchy.lock"}}')
        subprocess.run(["omarchy", "plugin", "enable", "personal.lock"], check=True, env=self.env)
        self.call_script("install")
        fault = self.put("broken-previous", "")
        self.assertIn("password authentication", self.call_script("uninstall", success=False))
        self.assert_provider("omarchy.lock")
        self.assertTrue((self.state / "morrow-install.json").exists())
        self.assertEqual(json.loads((self.state / "morrow-lock.json").read_bytes())["previous"], "personal.lock")
        self.assertTrue((self.lock_runtime() / "Service.qml").is_file())
        fault.unlink()
        (self.home / "hook-errors").unlink()
        self.call_script("uninstall")
        self.assert_provider("personal.lock")
        self.assertFalse(self.theme.exists())

    def test_fresh_profile_and_custom_xdg_paths(self):
        self.shell.unlink()
        self.env.update(XDG_DATA_HOME=str(self.home / "data"), XDG_CONFIG_HOME=str(self.home / "prefs"))
        personal = self.put("prefs/fastfetch/config.jsonc", "# keep")
        self.call_script("install")
        alias = self.home / ".local/share/icons/Morrow"
        self.assertEqual(alias.readlink(), self.home / "data/icons/Morrow")
        self.assertTrue((alias / "hyprcursors/wait.hlc").is_file())
        self.assertTrue((self.home / "data/morrow/terminal/active").is_file())
        self.assertTrue((self.home / "prefs/nvim/lua/plugins/morrow-terminal.lua").is_symlink())
        self.assertEqual(personal.readlink(), self.omarchy / "morrow/fastfetch/config.jsonc")
        self.assertEqual(self.profile.readlink(), self.home / "my-profile")
        self.call_script("uninstall")
        self.restored()
        self.assertFalse(self.shell.exists())
        self.assertFalse(alias.is_symlink())
        self.assertEqual(personal.read_text(), "# keep")

    def test_user_replacements_survive_uninstall(self):
        self.shell.symlink_to(self.shell.rename(self.home / "personal-shell.json"))
        self.call_script("install")
        self.profile.unlink()
        self.profile.write_text("my new profile")
        launcher = self.home / ".local/bin/omarchy-launch-screensaver"
        launcher.unlink()
        launcher.symlink_to(self.put("custom-saver", "# personal"))
        self.put("cursor", "'Personal'\n")
        # The user chose a different provider after setup.
        self.put(".config/omarchy/plugins/user.lock/manifest.json",
                 '{"id":"user.lock","omarchy":{"clonedFrom":"omarchy.lock"}}')
        for plugin in ("omarchy.lock", "user.lock"):
            subprocess.run(["omarchy", "plugin", "enable", plugin], check=True, env=self.env)
        self.assertIn(".pre-morrow.jsonc", self.call_script("uninstall"))
        self.assert_provider("user.lock")
        self.assertEqual(self.shell.readlink(), self.home / "personal-shell.json")
        self.assertEqual(launcher.readlink(), self.home / "custom-saver")
        self.assertEqual(self.profile.read_text(), "my new profile")
        self.assertEqual(self.profile.with_name(".pre-morrow.jsonc").readlink(), self.home / "my-profile")
        self.assertEqual((self.home / "cursor").read_text(), "'Personal'\n")

    def restored(self):
        self.assertEqual(self.profile.readlink(), self.home / "my-profile")
        self.assertEqual(self.look.read_text(), "-- keep\n")
        self.assertEqual((self.home / ".zshrc").read_text(), "# keep")
        self.assertEqual((self.home / ".tmux.conf").read_text(), "# keep")
        self.assertEqual((self.home / ".config/gtk-3.0/gtk.css").read_text(), "/* keep */")
        self.assert_provider("omarchy.lock")
        self.assertFalse((self.home / ".local/share/icons/Morrow").exists())
        self.assertFalse((self.home / ".local/bin/omarchy-launch-screensaver").is_symlink())
        self.assertFalse(list((self.omarchy / "hooks").rglob("*morrow*")))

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
        for name in ("LICENSE", "assets/CC-BY-4.0.txt", "THIRD_PARTY_NOTICES.md"):
            self.assertEqual((self.theme / name).read_bytes(), (ROOT / name).read_bytes())
        self.assertTrue((zen / "chrome/morrow-applications.css").is_file())
        self.assertTrue((self.home / "Notes/.obsidian/snippets/morrow-manuscript.css").is_file())
        personal = self.put("Drafts/.obsidian/snippets/own.css", "/* personal */")
        self.call_script("install", installed=True)
        self.assertEqual(self.name.read_text().strip(), "morrow")
        self.assertEqual((self.home / ".zshrc").read_text().count(">>> Morrow terminal"), 1)
        self.assertEqual(len(list((self.omarchy / "hooks/theme-set.d").glob("*morrow*"))), 6)
        self.assert_provider("morrow.lock")
        self.assertTrue((self.home / ".local/share/icons/Morrow/cursors/zoom-in").exists())
        plugins = self.omarchy / "plugins"
        for name in ("dock", "menu", "osd"):
            plugin = plugins / ("morrow." + name)
            entries = json.loads((plugin / "manifest.json").read_bytes())["entryPoints"]
            for entry in entries.values():
                self.assertRegex(entry, r"^qml-[a-f0-9]{64}/[^/]+\.qml$")
                self.assertTrue((plugin / entry).is_file())
        # The running keepLoaded daemon can still request these after an upgrade.
        for asset in ("Service.qml", "toast.png", "medal.png"):
            self.assertTrue((plugins / "morrow.notifications" / asset).is_file())
        dock, = (plugins / "morrow.dock").glob("qml-*")
        self.assertTrue((dock / "IconTint.qml").is_file())
        for view in ("AppGrid.qml", "DockWindow.qml"):
            self.assertEqual((dock / view).read_text().count("MorrowIcon {"), 2)
        self.assertEqual(self.profile.resolve(), self.omarchy / "morrow/fastfetch/config.jsonc")
        self.assertIn("morrow-applications", (self.home / ".config/gtk-3.0/gtk.css").read_text())
        self.assertIn("morrow-motion", self.look.read_text())
        self.call_script("uninstall", installed=True)
        self.assertEqual(self.name.read_text().strip(), "gruvbox")
        self.restored()
        self.assertEqual(json.loads(self.shell.read_text()), {"plugins": [], "bar": {"layout": {"right": []}}})
        self.assertFalse(self.theme.exists())
        self.assertFalse((zen / "chrome").exists())
        self.assertFalse((self.home / "Notes/.obsidian/snippets").exists())
        self.assertTrue(existing.is_dir())
        self.assertEqual(personal.read_text(), "/* personal */")
        self.assertFalse(list(self.home.rglob("*morrow*")))
        self.call_script("uninstall")

    def test_conflict_or_lock_stops_before_switch(self):
        before = self.snapshot()
        self.env["LOCKED"] = "true"
        self.assertIn("unlocked", self.call_script("install", success=False))
        self.assert_snapshot(before)
        self.env.pop("LOCKED")
        foreign = self.put(".local/state/omarchy/morrow-lock.json", "personal")
        self.assertIn("Preserving", self.call_script("install", success=False))
        self.assertEqual(foreign.read_text(), "personal")
        foreign.unlink()
        for dest in (self.theme, self.omarchy / "morrow", self.omarchy / "plugins/morrow.lock",
                     self.state / "morrow-install.json", self.state / ".morrow-fastfetch.lock"):
            dest.parent.mkdir(exist_ok=True, parents=True)
            dest.symlink_to(self.home / "my-profile")
            before = self.snapshot()
            self.assertIn("Preserving", self.call_script("install", success=False))
            self.assert_snapshot(before)
            dest.unlink()
        foreign = self.put(".config/omarchy/hooks/theme-set.d/55-morrow-fastfetch", "private")
        self.assertIn("Preserving", self.call_script("install", success=False))
        self.assertEqual(foreign.read_text(), "private")
        self.assertFalse(self.theme.exists())
        self.assertEqual(self.name.read_text().strip(), "gruvbox")

    def test_edited_overlays_stop_uninstall_before_switch(self):
        self.call_script("install")
        before = self.snapshot()
        self.env["LOCKED"] = "true"
        self.assertIn("unlocked", self.call_script("uninstall", success=False))
        self.assert_snapshot(before)
        self.env.pop("LOCKED")
        for path, extra in (
            (self.omarchy / "hooks/theme-set.d/55-morrow-fastfetch", "# personal\n"),
            (self.lock_runtime() / "LockView.qml", "// personal\n"),
            (self.home / ".config/gtk-3.0/gtk.css", "/* personal */\n"),
        ):
            with self.subTest(path=path):
                original = path.read_text()
                changed = original.replace("morrow-applications end", "morrow-applications edited") + extra
                path.write_text(changed)
                self.assertIn("Preserving", self.call_script("uninstall", success=False))
                self.assertEqual(path.read_text(), changed)
                self.assertEqual(self.name.read_text().strip(), "morrow")
                self.assert_provider("morrow.lock")
                path.write_text(original)
        self.call_script("uninstall")
        self.restored()

    def test_unrelated_checkout_is_preserved(self):
        self.call_script("install")
        moved = self.theme.rename(self.home / "original")
        other = self.put(".config/omarchy/themes/morrow/private", "keep")
        self.assertIn("unrecognized", self.call_script("uninstall", success=False))
        (self.theme / ".git").mkdir()
        self.assertIn("installed checkout", self.call_script("uninstall", success=False))
        self.assertEqual(other.read_text(), "keep")
        self.assertEqual(self.name.read_text().strip(), "morrow")
        self.theme.rename(self.home / "unrelated")
        moved.rename(self.theme)
        self.call_script("uninstall")
        self.restored()

    def test_existing_base_and_manual_hooks(self):
        self.name.write_text("morrow\n")
        old_hook = (ROOT / "extras/55-morrow-fastfetch").read_text().replace("$1 == --remove || ", "")
        self.put(".config/omarchy/hooks/theme-set.d/55-morrow-fastfetch", old_hook)
        # Manual Fastfetch setup has already installed the profile.
        dest = self.omarchy / "morrow/fastfetch/config.jsonc"
        dest.parent.mkdir(parents=True)
        dest.write_bytes((ROOT / "extras/fastfetch/config.jsonc").read_bytes())
        (dest.parent / "render.py").write_bytes((ROOT / "extras/fastfetch/render.py").read_bytes())
        self.profile.rename(self.profile.with_name(".pre-morrow.jsonc"))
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
        self.assertFalse(self.theme.exists())
        self.assertFalse((self.state / "morrow-install.json").exists())
        self.call_script("uninstall")
        self.assertFalse(self.theme.exists())

    def test_failed_reinstall_preserves_installed_copy_and_receipt(self):
        self.call_script("install")
        self.switch("nord")
        (self.theme / "personal").write_text("keep")
        fault = self.put("refuse-lock", "")
        before = self.snapshot()
        self.assertIn("Restoring the previous theme", self.call_script("install", success=False))
        self.assert_snapshot(before)
        self.assert_provider("omarchy.lock")
        fault.unlink()
        self.call_script("uninstall")
        self.restored()

    def test_other_theme_and_local_edits(self):
        for path in (self.look, self.home / ".zshrc", self.home / ".tmux.conf"):
            path.symlink_to(path.rename(self.home / (path.name + ".orig")))
        self.call_script("install")
        config = json.loads(self.shell.read_text())
        config["bar"]["layout"]["tray"].append({"id": "personal"})
        self.shell.write_text(json.dumps(config))
        self.switch("nord")
        self.assert_provider("omarchy.lock")
        (self.theme / "personal").write_text("keep")
        self.call_script("uninstall", installed=True)
        self.restored()
        for path in (self.look, self.home / ".zshrc", self.home / ".tmux.conf"):
            self.assertEqual(path.readlink(), self.home / (path.name + ".orig"))
        self.assertEqual(self.name.read_text().strip(), "nord")
        self.assertEqual(json.loads(self.shell.read_text())["bar"]["layout"]["tray"], [{"id": "personal"}])
        self.assertFalse(self.theme.exists())
        backup, = (self.state / "backups").glob("morrow-local.*/theme/personal")
        self.assertEqual(backup.read_text(), "keep")


if __name__ == "__main__":
    unittest.main()
