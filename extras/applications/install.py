#!/usr/bin/env python3
"""Install or remove the optional Morrow application integrations."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import tempfile

from activate import DATA, OMARCHY, SAVED, STATE, lock, restore, sync
from changes import Changes, read

SOURCE = Path(__file__).resolve().parent
SLUG = "morrow"
THEME = OMARCHY / "themes" / SLUG
HOOK = "95-morrow-applications"
LINKS = [OMARCHY / "hooks" / event / HOOK for event in ("theme-set.d", "post-boot.d")]
FILES = ("activate.py", "changes.py", HOOK, "spotify/user.css", "discord/quickCss.css",
         "zen/morrow.css", "obsidian/morrow.css", "native/gtk-3.css", "native/gtk-4.css",
         "native/qt.py", "native/qtengine.colors")
MARKER = ".morrow-generated"


def digest(folder):
    h = hashlib.sha256()
    for path in sorted(folder.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"Preserving symlink: {path}")
        if path.is_file() and path != folder / MARKER:
            h.update(os.fsencode(path.relative_to(folder)))
            h.update(path.read_bytes())
    return h.hexdigest()


def check():
    if DATA.is_symlink() or (DATA.exists() and read(DATA / MARKER) != digest(DATA)):
        raise SystemExit(f"Preserving locally modified directory: {DATA}")
    for link in LINKS:
        if os.path.lexists(link) and not (link.is_symlink() and link.readlink() == DATA / HOOK):
            raise SystemExit(f"Preserving existing hook: {link}")


def install(remove=False):
    check()
    if not remove and not (THEME / "colors.toml").is_file():
        raise SystemExit("Install the base theme as morrow first.")
    if remove and not DATA.exists():
        if SAVED.exists():
            sync(remove=True)
        for link in LINKS:
            link.unlink(missing_ok=True)
        return
    DATA.parent.mkdir(exist_ok=True, parents=True)
    backups = Path(os.environ.get("MORROW_BACKUP_DIR") or STATE / "backups")
    backups.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=DATA.parent) as tmp:
        new, old = Path(tmp) / "new", Path(tmp) / "old"
        if not remove:
            for asset in FILES:
                target = new / asset
                target.parent.mkdir(exist_ok=True, parents=True)
                shutil.copy2(SOURCE / asset, target)
            shutil.copy2(SOURCE.parents[1] / "chromium.theme", new)
            (new / MARKER).write_text(digest(new))
        changed = remove or not DATA.exists() or digest(new) != digest(DATA)
        backup = Path(tempfile.mkdtemp(prefix="morrow-applications.", dir=backups))
        created = []
        try:
            if changed and DATA.exists():
                # Full upgrades already stage this directory for rollback.
                if remove or not os.environ.get("MORROW_BACKUP_DIR"):
                    shutil.copytree(DATA, backup / "applications")
                DATA.rename(old)
            if not remove:
                if changed:
                    new.rename(DATA)
                for link in LINKS:
                    if not link.is_symlink():
                        link.parent.mkdir(parents=True, exist_ok=True)
                        link.symlink_to(DATA / HOOK)
                        created.append(link)
            sync(remove=remove, backup=backup)
        except BaseException:
            for link in created:
                link.unlink()
            if changed and not new.exists() and DATA.exists() and not remove:
                DATA.rename(new)
            if old.exists():
                old.rename(DATA)
            raise
        finally:
            if not any(backup.iterdir()):
                backup.rmdir()
            elif not os.getenv("MORROW_BACKUP_DIR"):
                print(f"Backup: {backup}")
        if remove:
            for link in LINKS:
                link.unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check for conflicts without installing")
    parser.add_argument("--remove", action="store_true", help="Remove Morrow application overlays")
    opts = parser.parse_args()
    if opts.check:
        check()
        if SAVED.exists():
            # Plan restoration first so an edited block stops the entire setup
            # before switching themes or removing any other integration.
            restore(Changes(SAVED), "morrow")
        raise SystemExit(0)
    with lock():
        install(opts.remove)
    print("Application Ecosystem removed." if opts.remove else "Application Ecosystem installed.")
