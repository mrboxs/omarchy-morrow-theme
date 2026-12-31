#!/usr/bin/env python3
"""Apply the identity only for Morrow. Never restore an entire old shell.json."""
import ast
import fcntl
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from workspaces import settings
from desktop import settings as desktop

HOME = Path.home()
CONFIG = HOME / ".config/omarchy"
STATE = HOME / ".local/state/omarchy"
SAVED = STATE / "morrow-identity.json"
SHELL = CONFIG / "shell.json"
SHELL_DEFAULTS = Path(os.environ.get("OMARCHY_PATH") or "/usr/share/omarchy") / "config/omarchy/shell.json"
ICONS = Path(os.environ.get("XDG_DATA_HOME") or HOME / ".local/share") / "icons"
DEFAULT = ICONS / "default/index.theme"
INHERIT = Path(__file__).resolve().with_name("default.theme")
LAUNCHER = HOME / ".local/bin/omarchy-launch-screensaver"
SAVER = CONFIG / "morrow/identity/screensaver" / LAUNCHER.name
AURELORN_SAVER = CONFIG / "aurelorn/identity/screensaver" / LAUNCHER.name
SCHEMA = "org.gnome.desktop.interface"
DOCK = "morrow.dock"
NATIVE = "omarchy.dock"


def write_json(path, data):
    path = path.resolve()
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as out:
        json.dump(data, out, ensure_ascii=False, indent=2)
        out.write("\n")
        if path.is_file():
            os.fchmod(out.fileno(), path.stat().st_mode & 0o777)
    os.replace(out.name, path)


def shell_source():
    # A fresh Omarchy profile can run entirely from the packaged defaults.
    return SHELL if os.path.lexists(SHELL) else SHELL_DEFAULTS


def shell_settings(config, saved, active):
    """Match the Shell's clone restore convention and keep all existing pins."""
    if active:
        if (not {NATIVE, DOCK}.intersection(config.get("disabledPlugins", [])) and
                not any(p.get("id") == DOCK for p in config.get("plugins", []))):
            saved["dock"] = True
            # Omarchy drops empty clone bookkeeping arrays. A failed lock
            # switch may have removed their last other entry before the dock
            # releases its own. Keep deliberately empty arrays from the user.
            saved["prune"] = [key for key in ("disabledPlugins", "cloneSourceRestores")
                              if config.get(key) != []]
            if "plugins" not in config:
                saved["prune"].append("plugins")
            config.setdefault("plugins", []).append({"id": DOCK})
            config.setdefault("disabledPlugins", []).append(NATIVE)
            if DOCK not in config.setdefault("cloneSourceRestores", []):
                config["cloneSourceRestores"].append(DOCK)
    else:
        if saved.get("dock") and DOCK in config.get("cloneSourceRestores", []):
            config["plugins"] = [p for p in config.get("plugins", []) if p.get("id") != DOCK]
            config["cloneSourceRestores"].remove(DOCK)
            if NATIVE in config.get("disabledPlugins", []):
                config["disabledPlugins"].remove(NATIVE)
        desktop.deactivate(config, saved)
        settings.deactivate(config, saved.get("workspaces"))
        for key in saved.get("prune", []):
            if config.get(key) == []:
                del config[key]


def output(*cmd):
    return subprocess.check_output(cmd, text=True, timeout=10).strip()


def cursor_theme():
    return ast.literal_eval(output("gsettings", "get", SCHEMA, "cursor-theme"))


def screensaver(saved, active):
    # Idle always calls the same command. Borrow only the known Aurelorn link,
    # and only while Morrow is current. Never follow or replace a personal file.
    if "launcher" not in saved:
        return
    previous = saved["launcher"]
    expected = previous if active else str(SAVER)
    target = str(SAVER) if active else previous
    if not os.path.lexists(LAUNCHER):
        if active and previous is None:
            LAUNCHER.parent.mkdir(parents=True, exist_ok=True)
            LAUNCHER.symlink_to(SAVER)
        return
    if not LAUNCHER.is_symlink() or str(LAUNCHER.readlink()) != expected:
        return
    if target is None:
        LAUNCHER.unlink()
    else:
        with tempfile.TemporaryDirectory(dir=LAUNCHER.parent) as tmp:
            link = Path(tmp) / LAUNCHER.name
            link.symlink_to(target)
            link.replace(LAUNCHER)


def cursors(saved, active):
    # Hyprland, GTK, and clients which ask libXcursor for "default".
    if active:
        if not DEFAULT.is_symlink() and not DEFAULT.exists() and not DEFAULT.parent.is_symlink():
            DEFAULT.parent.mkdir(parents=True, exist_ok=True)
            DEFAULT.symlink_to(INHERIT)
    elif DEFAULT.is_symlink() and DEFAULT.readlink() == INHERIT:
        DEFAULT.unlink()

    target = "Morrow" if active else saved["gtk"]
    if cursor_theme() == ("Morrow" if not active else saved["gtk"]):
        output("gsettings", "set", SCHEMA, "cursor-theme", target)
    if os.environ.get("HYPRLAND_INSTANCE_SIGNATURE"):
        theme = "Morrow" if active else saved["hypr"]
        size = saved["size"]
        reply = output("hyprctl", "setcursor", theme, str(size))
        if reply.lower() != "ok":
            raise RuntimeError(f"hyprctl setcursor: {reply}")


def sync(request=None, remove=False):
    name = "" if remove else (STATE / "current/theme.name").read_text().strip()
    if request and name != request:
        return  # A later theme selection overtook this hook.
    active = name == "morrow" and not remove
    saved = json.loads(SAVED.read_text()) if SAVED.exists() else {}
    if not active and not saved:
        return
    # Shibumi can be installed after the first activation. Apply its new
    # widget without capturing the Morrow dock and cursors as defaults.
    resuming = active and bool(saved)
    add_widget = (active and saved.get("workspaces") is None
                  and (CONFIG / "plugins/morrow.workspaces/manifest.json").is_file())
    add_panels = active and "panels" not in saved and (CONFIG / "plugins/morrow.menu/manifest.json").is_file()
    add_watch = (active and "watch" not in saved and saved.get("workspaces")
                 and (CONFIG / "plugins/morrow.clock/manifest.json").is_file())
    if resuming and not add_widget and not add_panels and not add_watch:
        cursors(saved, True)
        return

    source = shell_source()
    raw = source.read_bytes()
    config = json.loads(raw)
    if active and not resuming:
        previous = cursor_theme()
        size = os.environ.get("HYPRCURSOR_SIZE") or output("gsettings", "get", SCHEMA, "cursor-size")
        saved = dict(gtk=previous, size=int(size),
                     hypr=os.environ.get("HYPRCURSOR_THEME") or os.environ.get("XCURSOR_THEME") or previous)
        if not os.path.lexists(LAUNCHER):
            saved["launcher"] = None
        elif LAUNCHER.is_symlink() and LAUNCHER.resolve() == AURELORN_SAVER:
            saved["launcher"] = str(LAUNCHER.readlink())
        if source == SHELL_DEFAULTS:
            saved["createdShell"] = True
    if not resuming:
        shell_settings(config, saved, active)
    if add_widget:
        saved["workspaces"] = settings.activate(config)
    if add_panels or add_watch or (add_widget and saved.get("workspaces")):
        desktop.activate(config, CONFIG / "plugins", saved)
    if shell_source() != source or source.read_bytes() != raw:
        raise RuntimeError("Shell settings changed during setup. Run setup again.")
    if active:
        write_json(SAVED, saved)
    if config != json.loads(raw) and (active or source == SHELL):
        if (not active and saved.get("createdShell") and not SHELL.is_symlink()
                and SHELL_DEFAULTS.is_file() and config == json.loads(SHELL_DEFAULTS.read_bytes())):
            SHELL.unlink()
        else:
            write_json(SHELL, config)
    screensaver(saved, active)
    cursors(saved, active)
    if not active:
        SAVED.unlink()


if __name__ == "__main__":
    # Omarchy releases its theme switch lock before running either hook.
    with (STATE / ".morrow-identity.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if sys.argv[1:] == ["--remove"]:
            sync(remove=True)
        else:
            sync(*sys.argv[1:2])
