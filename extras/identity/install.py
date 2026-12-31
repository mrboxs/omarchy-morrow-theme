#!/usr/bin/env python3
"""Build and install the optional, user-local Morrow Desktop Identity integrations."""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from desktop.settings import CLONES
from legacy_bar import old_widgets
from activate import AURELORN_SAVER, LAUNCHER, SAVED, SAVER, SCHEMA, output

SOURCE = Path(__file__).resolve().parent
HOME = Path.home()
CONFIG = HOME / ".config/omarchy"
PRIVATE = CONFIG / "morrow/identity"
PLUGINS = CONFIG / "plugins"
ICONS = Path(os.environ.get("XDG_DATA_HOME") or HOME / ".local/share") / "icons"
DOCK = PLUGINS / "morrow.dock"
PANELS = [PLUGINS / ("morrow." + name) for name in CLONES]
CURSOR = ICONS / "Morrow"
HOOK = "60-morrow-identity"
LINKS = {
    CONFIG / "hooks/theme-set.d" / HOOK: PRIVATE / HOOK,
    CONFIG / "hooks/post-boot.d" / HOOK: PRIVATE / HOOK,
}
# libhyprcursor searches ~/.local/share/icons even with a custom XDG_DATA_HOME.
LOCAL_ICONS = HOME / ".local/share/icons"
if ICONS.resolve() != LOCAL_ICONS.resolve():
    LINKS[LOCAL_ICONS / CURSOR.name] = CURSOR
MARKER = ".morrow-generated"


def run(*args):
    subprocess.run(args, check=True)


def digest(path):
    result = hashlib.sha256()
    for file in sorted(path.rglob("*")):
        if file == path / MARKER or (not file.is_symlink() and file.is_dir()):
            continue
        result.update(os.fsencode(file.relative_to(path)))
        result.update(os.fsencode(file.readlink()) if file.is_symlink() else file.read_bytes())
    return result.hexdigest()


def check_paths(screensaver_only=False, removing=False):
    for path in ((PRIVATE,) if screensaver_only else (DOCK, *PANELS, CURSOR, PRIVATE, *old_widgets())):
        if path.is_symlink() or (path.exists() and
                ((path / MARKER).is_symlink() or not (path / MARKER).is_file()
                 or (path / MARKER).read_text() != digest(path))):
            sys.exit(f"Preserving existing or locally modified directory: {path}")
    if (not removing and not SAVED.exists() and os.path.lexists(LAUNCHER)
            and not (LAUNCHER.is_symlink() and LAUNCHER.resolve() in (AURELORN_SAVER, SAVER))):
        sys.exit(f"Preserving existing launcher: {LAUNCHER}")
    if screensaver_only:
        return
    for path, target in LINKS.items():
        if path.is_symlink() and path.readlink() == target:
            continue
        if os.path.lexists(path):
            sys.exit(f"Preserving existing path: {path}")


def package_view(folder):
    # Qt caches imported types by URL, even after a plugin rescan. Give a
    # changed build fresh URLs for the entry points and their local imports.
    manifest = folder / "manifest.json"
    data = json.loads(manifest.read_bytes())
    # Omarchy keeps the notification daemon alive across reloads. Its
    # existing Toast instances still resolve artwork next to Service.qml.
    if data.get("keepLoaded") and "service" in data["entryPoints"]:
        return
    runtime = folder / ("qml-" + digest(folder))
    runtime.mkdir()
    for path in list(folder.iterdir()):
        if path not in (manifest, runtime):
            path.rename(runtime / path.name)
    for kind, entry in data["entryPoints"].items():
        data["entryPoints"][kind] = f"{runtime.name}/{entry}"
    manifest.write_text(json.dumps(data, indent=2) + "\n")


def stage(tmp, static):
    # Build and validate the whole set before touching the running desktop.
    dirs = [PRIVATE, CURSOR, DOCK, *PANELS]
    common = tmp / PRIVATE.name
    common.mkdir()
    for name in (HOOK, "activate.py", "default.theme"):
        shutil.copy2(SOURCE / name, common)
    shutil.copytree(SOURCE / "screensaver", common / "screensaver")
    (common / "desktop").mkdir()
    shutil.copy2(SOURCE / "desktop/settings.py", common / "desktop")
    run(sys.executable, SOURCE / "desktop/build.py", "plugins", tmp)
    run(sys.executable, SOURCE / "apps/build.py", tmp / DOCK.name)
    for path in (DOCK, *PANELS):
        package_view(tmp / path.name)
        run("omarchy", "plugin", "validate", tmp / path.name)
    run(sys.executable, SOURCE / "cursors/build.py", tmp, *(["--static"] if static else []))
    for path in dirs:
        source = tmp / path.name
        (source / MARKER).write_text(digest(source))
    return dirs


def publish(src, dest):
    if dest.exists() and (src / MARKER).read_bytes() == (dest / MARKER).read_bytes():
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    # Rename locally, including when XDG_DATA_HOME is a different filesystem.
    with tempfile.TemporaryDirectory(dir=dest.parent, prefix=".morrow-") as scratch:
        new = Path(scratch) / "new"
        old = Path(scratch) / "previous"
        shutil.copytree(src, new, symlinks=True)
        if dest.exists():
            dest.rename(old)
        try:
            new.rename(dest)
        except OSError:
            if old.exists():
                old.rename(dest)
            raise


def refresh_screensaver():
    """Update just the managed saver, keeping the existing cursor theme and plugins."""
    if not (PRIVATE / "screensaver").is_dir():
        sys.exit("Install Morrow Desktop Identity before refreshing the screensaver.")
    with tempfile.TemporaryDirectory() as scratch:
        new = Path(scratch) / PRIVATE.name
        shutil.copytree(PRIVATE, new, symlinks=True, ignore=shutil.ignore_patterns("screensaver"))
        shutil.copytree(SOURCE / "screensaver", new / "screensaver")
        (new / MARKER).write_text(digest(new))
        publish(new, PRIVATE)


def install(static):
    # A cursor theme has no runtime motion preference API. Choose its animation
    # when building the assets, matching the screensaver's motion checks.
    if not static:
        static = output("gsettings", "get", SCHEMA, "enable-animations") == "false"
        if not static and os.environ.get("HYPRLAND_INSTANCE_SIGNATURE"):
            option = output("hyprctl", "-j", "getoption", "animations:enabled")
            static = json.loads(option).get("bool") is False
    print("Building Morrow with a", "static" if static else "pulsing", "Luna Wing cursor.")
    with tempfile.TemporaryDirectory() as scratch:
        tmp = Path(scratch)
        dirs = stage(tmp, static)
        check_paths()
        notices = PLUGINS / "morrow.notifications" / MARKER
        update_notices = (notices.is_file() and SAVED.is_file()
                          and "notifications" in json.loads(SAVED.read_bytes()).get("panels", [])
                          and notices.read_bytes() != (tmp / "morrow.notifications" / MARKER).read_bytes())
        # Use the verified predecessor's layout code before replacing it.
        if (PRIVATE / "workspaces/settings.py").is_file() and SAVED.exists():
            run(sys.executable, "-B", SOURCE / "legacy_bar.py", "--release-layout")
        for path in old_widgets():
            shutil.rmtree(path)
        for dest in dirs:
            publish(tmp / dest.name, dest)
    for path, target in LINKS.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.is_symlink():
            path.symlink_to(target)
    run("omarchy-shell", "shell", "rescanPlugins")
    expected = {d.name for d in dirs if d.parent == PLUGINS}
    for _ in range(40):
        plugins = json.loads(subprocess.check_output(["omarchy-shell", "shell", "listPlugins"]))
        if expected <= {plugin["id"] for plugin in plugins}:
            break
        time.sleep(.1)
    else:
        sys.exit("Omarchy could not discover the new plugins.")
    run(sys.executable, "-B", PRIVATE / "activate.py")
    print("Desktop Identity installed. It follows the active Omarchy theme.")
    if update_notices:
        print("To load the updated notifications, run 'omarchy restart shell' once while unlocked.")


def remove():
    if (PRIVATE / "activate.py").is_file():
        run(sys.executable, "-B", PRIVATE / "activate.py", "--remove")
    for path in LINKS:
        if path.is_symlink():
            path.unlink()
    for path in (*old_widgets(), DOCK, *PANELS, CURSOR, PRIVATE):
        if path.exists():
            shutil.rmtree(path)
    run("omarchy-shell", "shell", "rescanPlugins")
    print("Desktop Identity removed. The base theme is unchanged.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check for conflicts without installing")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--remove", action="store_true", help="Restore the previous desktop integrations")
    group.add_argument("--static", action="store_true", help="Keep the Busy cursor still")
    group.add_argument("--screensaver-only", action="store_true", help="Refresh the installed saver in place")
    args = parser.parse_args()
    check_paths(args.screensaver_only, args.remove)
    if args.check:
        sys.exit(0)
    if args.screensaver_only:
        refresh_screensaver()
    elif args.remove:
        remove()
    else:
        install(args.static)
