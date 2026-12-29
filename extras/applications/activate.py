#!/usr/bin/env python3
"""Apply Aurelorn only to existing, compatible application profiles."""
import configparser
import fcntl
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from changes import Changes, dump, read
from native import qt

HOME = Path.home()
CONFIG = Path(os.environ.get("XDG_CONFIG_HOME") or HOME / ".config")
OMARCHY = HOME / ".config/omarchy"
DATA = OMARCHY / "aurelorn/applications"
STATE = HOME / ".local/state/omarchy"
CURRENT = STATE / "current"
SAVED = STATE / "aurelorn-applications.json"
QT = CURRENT / "theme/qtengine.colors"
SPOTIFY = CONFIG / "spicetify/Themes/omarchy/user.css"
SNIPPET = "aurelorn-manuscript"
PREF = "toolkit.legacyUserProfileCustomizations.stylesheets"


def lock():
    directory = Path(os.environ.get("XDG_RUNTIME_DIR") or "/tmp")
    handle = (directory / "omarchy-theme-set.lock").open("a")
    fcntl.flock(handle, fcntl.LOCK_EX)
    return handle


def setting(schema, key):
    if not shutil.which("gsettings"):
        return ""
    return subprocess.run(["gsettings", "get", schema, key], timeout=4,
                          text=True, capture_output=True).stdout.strip()


def high_contrast():
    return (setting("org.gnome.desktop.a11y.interface", "high-contrast") == "true"
            or "highcontrast" in setting("org.gnome.desktop.interface", "gtk-theme").lower())


def native(changes):
    for version in ("3", "4"):
        path = CONFIG / f"gtk-{version}.0/gtk.css"
        if path.parent.is_dir():
            css = DATA / f"native/gtk-{version}.css"
            changes.block(path, f'@import url("{css.as_uri()}");')
    config = CONFIG / "qtengine/config.json"
    if not config.is_file() or not QT.is_file():
        return
    scheme = json.loads(config.read_text()).get("theme", {}).get("colorScheme")
    if scheme and Path(scheme).expanduser() != QT:
        return  # A private scheme owns those colours.
    before = read(QT)
    previous = changes.saved.get(str(QT), {}).get("qt")
    # A switch back may have generated a completely new base palette.
    base = qt.restore(before, previous) if previous else before
    after = qt.render(base)
    if base != after:
        changes.next[str(QT)] = dict(qt=base)
        changes.plan(QT, before, after)


def spicetify_active():
    path = CONFIG / "spicetify/config-xpui.ini"
    if not path.is_file() or not shutil.which("spicetify"):
        return False
    cfg = configparser.ConfigParser(interpolation=None, strict=False)
    cfg.read(path)
    opts = cfg["Setting"] if cfg.has_section("Setting") else {}
    return opts.get("current_theme") == "omarchy" and opts.get("inject_css") == "1"


def players(changes):
    if SPOTIFY.parent.is_dir() and spicetify_active():
        changes.block(SPOTIFY, (DATA / "spotify/user.css").read_text())
    # Use the existing QuickCSS feature only. Never enable or install a mod.
    folder = CONFIG / "vesktop/settings"
    settings = folder / "settings.json"
    if settings.is_file():
        prefs = json.loads(settings.read_text())
        if prefs.get("useQuickCss") and "vencord.theme.css" in prefs.get("enabledThemes", []):
            changes.block(folder / "quickCss.css", (DATA / "discord/quickCss.css").read_text())


def zen_profile():
    """Firefox installs can have a legacy Default=1 alongside the real release profile."""
    for root in (CONFIG / "zen", HOME / ".zen"):
        ini = root / "profiles.ini"
        if not ini.is_file():
            continue
        cfg = configparser.ConfigParser(interpolation=None)
        cfg.read(ini)
        profiles = {}
        defaults = set()
        for s in cfg.sections():
            if not s.startswith("Profile") or not cfg[s].get("Path"):
                continue
            name = cfg[s]["Path"]
            path = Path(name) if cfg[s].get("IsRelative") == "0" else root / name
            if path.is_absolute() and path.is_dir() and (path / "prefs.js").is_file():
                profiles[name] = path
                if cfg[s].get("Default") == "1":
                    defaults.add(name)
        installed = {cfg[s].get("Default") for s in cfg if s.startswith("Install")}
        candidates = (installed & profiles.keys()) or defaults or set(profiles)
        if len(candidates) == 1:
            return profiles[candidates.pop()]
        if profiles:
            print("Zen has several possible default profiles. Skipping.", file=sys.stderr)
            return None
    return None


def zen(changes):
    profile = zen_profile()
    if profile is None:
        return
    chrome = profile / "chrome"
    user = profile / "user.js"
    css = chrome / "aurelorn-applications.css"
    if chrome.is_symlink():
        print("Preserving redirected Zen chrome directory.", file=sys.stderr)
        return
    # Keep all other userChrome rules, including @namespace and existing imports.
    changes.asset(css, (DATA / "zen/aurelorn.css").read_text())
    changes.block(chrome / "userChrome.css", f'@import url("{css.name}");', prepend=True)
    pattern = r'(?m)^\s*user_pref\(\s*"' + re.escape(PREF) + r'"\s*,\s*(true|false)\s*\)'
    prefs = re.findall(pattern, (profile / "prefs.js").read_text())
    overrides = re.findall(pattern, read(user) or "")
    if str(user) in changes.saved or (overrides or prefs or ["false"])[-1] != "true":
        changes.block(user, f'user_pref("{PREF}", true);')


def obsidian(changes):
    registry = CONFIG / "obsidian/obsidian.json"
    if not registry.is_file():
        return
    for entry in json.loads(registry.read_text()).get("vaults", {}).values():
        root = Path(entry.get("path", ""))
        folder = root / ".obsidian"
        if (not root.is_absolute() or not folder.is_dir() or folder.is_symlink()
                or (folder / "snippets").is_symlink()):
            continue
        css = folder / f"snippets/{SNIPPET}.css"
        appearance = folder / "appearance.json"
        old = read(appearance)
        data = json.loads(old or "{}")
        snippets = data.get("enabledCssSnippets", [])
        if not isinstance(snippets, list):
            continue
        if str(css) in changes.saved and SNIPPET not in snippets:
            # Respect a user disabling the snippet while Aurelorn is active.
            changes.next[str(css)] = changes.saved[str(css)]
            continue
        changes.asset(css, (DATA / "obsidian/aurelorn.css").read_text())
        if SNIPPET not in snippets:
            changes.next[str(appearance)] = {"snippet": True, "created": old is None,
                                              "new_key": "enabledCssSnippets" not in data}
            data["enabledCssSnippets"] = snippets + [SNIPPET]
            changes.plan(appearance, old, dump(data))
        elif str(appearance) in changes.saved:
            changes.next[str(appearance)] = changes.saved[str(appearance)]


def restore(changes, slug):
    for path, record in changes.remaining():
        if "block" in record:
            if path.exists():
                changes.block(path, None)
        elif "asset" in record:
            changes.asset(path, None)
        elif "qt" in record and slug == "aurelorn" and path == QT and QT.is_file():
            text = read(QT)
            changes.plan(QT, text, qt.restore(text, record["qt"]))
        elif record.get("snippet") and path.is_file():
            original = read(path)
            data = json.loads(original)
            snippets = data.get("enabledCssSnippets")
            if isinstance(snippets, list) and SNIPPET in snippets:
                snippets.remove(SNIPPET)
                if not snippets and record["new_key"]:
                    del data["enabledCssSnippets"]
                changes.plan(path, original, None if record["created"] and not data else dump(data))


def sync(request=None, *, remove=False, backup=None):
    slug = (CURRENT / "theme.name").read_text().strip() if (CURRENT / "theme.name").exists() else ""
    if request and request != slug:
        return
    changes = Changes(SAVED)
    # A named theme file takes precedence over Omarchy's generated template.
    # Do not write system policy or change the selected web browser.
    chrome = OMARCHY / "themes/aurelorn/chromium.theme"
    if not remove and chrome.parent.is_dir() and (not chrome.exists() or str(chrome) in changes.saved):
        changes.asset(chrome, (DATA / "chromium.theme").read_text())
    if slug == "aurelorn" and not remove:
        if not high_contrast():
            native(changes)
        players(changes)
        zen(changes)
        obsidian(changes)
    restore(changes, slug)
    refresh = None
    if SPOTIFY in changes.files and spicetify_active():
        def refresh():
            subprocess.run(["spicetify", "-n", "refresh"], timeout=45, check=True)
    changes.commit(backup, refresh)


if __name__ == "__main__":
    with lock():
        sync(*sys.argv[1:2])
