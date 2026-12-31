#!/usr/bin/env python3
"""Install or remove Morrow Luna Lace motion for this Omarchy user."""
import argparse
import filecmp
import hashlib
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import time

import foot

SOURCE = Path(__file__).resolve().parent
HOME = Path.home()
HYPR = HOME / ".config/hypr"
LOOK = HYPR / "looknfeel.lua"
DEST = foot.PROFILE.parent
IDENTITY = DEST.parent / "identity"
BACKUPS = Path(os.environ.get("MORROW_BACKUP_DIR") or HOME / ".local/state/omarchy/backups")
MARKER = ".morrow-generated"
ASSETS = ("motion.lua", "foot.py")
BLOCK = """
-- morrow-motion begin
do
  local path = os.getenv("HOME") .. "/.config/omarchy/morrow/motion/motion.lua"
  local file = io.open(path, "r")
  if file then
    file:close()
    dofile(path)
  end
end
-- morrow-motion end
""".encode()


def updated(before, remove):
    clean = before.replace(BLOCK, b"")
    if b"-- morrow-motion " in clean:
        sys.exit(f"Preserving a locally edited motion block in {LOOK}")
    if remove:
        return clean
    return before if before.count(BLOCK) == 1 else clean + BLOCK


def digest(directory):
    result = hashlib.sha256()
    for name in ASSETS:
        result.update((directory / name).read_bytes())
    return result.hexdigest()


def check_paths():
    if DEST.is_symlink() or (DEST.exists() and (
        not DEST.is_dir() or {p.name for p in DEST.iterdir()} != {*ASSETS, MARKER}
        or any(p.is_symlink() or not p.is_file() for p in DEST.iterdir())
        or (DEST / MARKER).read_text() != digest(DEST)
    )):
        sys.exit(f"Preserving unmanaged or modified files in {DEST}")
    if not LOOK.is_file() or not (HYPR / "hyprland.lua").is_file():
        sys.exit("Expected an Omarchy Lua configuration in ~/.config/hypr")


def hypr_check(reload=False):
    if not os.getenv("HYPRLAND_INSTANCE_SIGNATURE"):
        return
    if reload:
        subprocess.run(["hyprctl", "reload"], check=True)
        time.sleep(0.25)
    errors = subprocess.check_output(["hyprctl", "configerrors"], text=True).strip()
    if errors:
        raise RuntimeError(errors)


def preflight(look):
    # Substitute the proposed looknfeel at the normal point in the load order.
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        shutil.copy2(SOURCE / "motion.lua", path)
        (path / "looknfeel.lua").write_bytes(look.replace(
            b'os.getenv("HOME") .. "/.config/omarchy/morrow/motion/motion.lua"',
            b'os.getenv("MORROW_CHECK") .. "/motion.lua"'))
        entry = path / "hyprland.lua"
        entry.write_text("""
package.preload["hypr.looknfeel"] = function()
  dofile(os.getenv("MORROW_CHECK") .. "/looknfeel.lua")
end
dofile(os.getenv("HOME") .. "/.config/hypr/hyprland.lua")
""")
        # Hyprland 0.57.2 can exit on SIGSEGV before reporting a parsing
        # result in a nested session. Never retry a reported config error.
        for attempt in range(2):
            result = subprocess.run(["Hyprland", "--verify-config", "-c", entry],
                                    env=dict(os.environ, MORROW_CHECK=tmp),
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            if (attempt or result.returncode != -signal.SIGSEGV
                    or "Config parsing result" in result.stdout):
                break
            print("Hyprland --verify-config stopped on SIGSEGV. Retrying once.", file=sys.stderr)
            time.sleep(0.25)
        if result.returncode or "config ok" not in result.stdout:
            status = (f"signal {-result.returncode}" if result.returncode < 0
                      else f"exit code {result.returncode}")
            raise RuntimeError(
                f"Hyprland --verify-config did not confirm the proposed configuration ({status}). "
                "Luna Lace motion left your files unchanged.\n" + result.stdout)


def write_look(data):
    target = LOOK.resolve(strict=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        new = Path(tmp) / target.name
        new.write_bytes(data)
        shutil.copymode(target, new)
        new.replace(target)


def install(remove=False):
    check_paths()
    before = LOOK.read_bytes()
    after = updated(before, remove)
    if remove and not DEST.exists() and before == after:
        return
    hypr_check()
    preflight(after)
    assets = SOURCE.parent / "identity/screensaver"
    saver = not remove and IDENTITY.is_dir() and any(
        not (IDENTITY / "screensaver" / p.name).is_file()
        or not filecmp.cmp(p, IDENTITY / "screensaver" / p.name, shallow=False)
        for p in assets.iterdir())
    if not remove and not IDENTITY.is_dir():
        print("Desktop Identity is absent. Install it to enable the Luna Wing screensaver.")

    changed = remove or saver or not DEST.exists() or digest(SOURCE) != digest(DEST) or before != after
    if not changed:
        foot.sync()
        return
    # Full upgrades stage the existing profile in update_integrations().
    staged = os.getenv("MORROW_BACKUP_DIR") and DEST.exists() and not remove
    if not staged or before != after or saver:
        BACKUPS.mkdir(parents=True, exist_ok=True)
        backup = Path(tempfile.mkdtemp(dir=BACKUPS, prefix="morrow-motion."))
        if not os.getenv("MORROW_BACKUP_DIR"):
            print(f"Backup: {backup}", flush=True)
        shutil.copy2(LOOK, backup)
        if DEST.exists():
            shutil.copytree(DEST, backup / "motion")
        if foot.INI.is_file():
            shutil.copy2(foot.INI, backup)
        if saver:
            shutil.copytree(IDENTITY, backup / "identity", symlinks=True)

    DEST.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=DEST.parent) as tmp:
        new, old = Path(tmp) / "new", Path(tmp) / "previous"
        if not remove:
            new.mkdir()
            for name in ASSETS:
                shutil.copy2(SOURCE / name, new)
            (new / MARKER).write_text(digest(new))
        if DEST.exists():
            DEST.rename(old)
        try:
            if not remove:
                new.rename(DEST)
            if before != after:
                write_look(after)
            hypr_check(reload=True)
            foot.sync(remove=remove)
            if saver:
                # Identity validates its own manifest and publishes atomically.
                subprocess.run([sys.executable, "-B", SOURCE.parent / "identity/install.py",
                                "--screensaver-only"], check=True)
        except BaseException:
            if DEST.exists():
                DEST.rename(new)
            if old.exists():
                old.rename(DEST)
            if LOOK.read_bytes() == after and before != after:
                write_look(before)
            foot.restore()
            hypr_check(reload=True)
            raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check paths and the motion block without writing")
    parser.add_argument("--remove", action="store_true", help="Remove only Luna Lace motion")
    args = parser.parse_args()
    if args.check:
        check_paths()
        updated(LOOK.read_bytes(), args.remove)
        sys.exit(0)
    install(args.remove)
    print("Luna Lace motion removed." if args.remove else "Luna Lace motion installed.")
