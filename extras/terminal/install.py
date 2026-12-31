#!/usr/bin/env python3
"""Install Morrow's optional terminal integrations in the current user's home."""
import argparse
import hashlib
import json
import os
import shlex
import shutil
import subprocess
import tempfile
from pathlib import Path

import herdr
import starship
from activate import (
    CONFIG,
    CURRENT,
    DATA,
    HERDR,
    HOME,
    OMARCHY,
    SAVED,
    lock,
    sync,
    write,
)

SOURCE = Path(__file__).resolve().parent
THEME = OMARCHY / "themes/morrow"
HOOK = "65-morrow-terminal"
ASSETS = (
    HOOK, "activate.py", "herdr.py", "herdr.toml", "starship.py", "luna-lace.toml", "terminal.zsh",
    "fzf.opts", "fzf-file.opts", "fzf-preview", "terminal.fish",
    "tmux.sh", "neovim.lua", "lazygit.yml",
)
LINKS = {
    OMARCHY / "hooks/theme-set.d" / HOOK: DATA / HOOK,
    OMARCHY / "hooks/post-boot.d" / HOOK: DATA / HOOK,
    CONFIG / "nvim/lua/plugins/morrow-terminal.lua": DATA / "neovim.lua",
    CONFIG / "fish/conf.d/zz-morrow.fish": DATA / "terminal.fish",
}
MANIFEST = DATA / "manifest.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_paths():
    if DATA.is_symlink() or (DATA.exists() and not MANIFEST.is_file() and any(DATA.iterdir())):
        raise SystemExit(f"Preserving existing directory: {DATA}")
    old = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    for name in (*ASSETS, *starship.PROFILES, "active", MANIFEST.name):
        path = DATA / name
        if path.is_symlink():
            raise SystemExit(f"Unexpected symlink: {path}")
        if name in ASSETS and path.exists() and old.get(name) != digest(path):
            raise SystemExit(f"Preserving locally modified file: {path}")
    for path, target in LINKS.items():
        if os.path.lexists(path) and not (path.is_symlink() and path.readlink() == target):
            raise SystemExit(f"Preserving existing file: {path}")


def startup(remove):
    """Plan exact reversible additions. Follow dotfile links, never replace them."""
    zsh = Path(os.getenv("ZDOTDIR") or HOME) / ".zshrc"
    tmux = HOME / ".tmux.conf"
    if not tmux.is_file():
        tmux = CONFIG / "tmux/tmux.conf"
    script = shlex.quote(str(DATA / "terminal.zsh"))
    cmd = shlex.quote(str(DATA / "tmux.sh"))
    # tmux expands command strings as formats, then sends them to a shell.
    run = cmd.replace("#", "##").replace("'", "'\\''")
    additions = {
        zsh: f"[[ ! -r {script} ]] || source {script}",
        tmux: f"run-shell 'test ! -x {run} || {run}'",
    }
    changes = {}
    for path, command in additions.items():
        if not path.is_file():
            continue
        original = path.read_text()
        start = "# >>> Morrow terminal >>>"
        end = "# <<< Morrow terminal <<<"
        block = f"\n{start}\n{command}\n{end}\n"
        if start in original or end in original:
            if original.count(start) != 1 or original.count(end) != 1 or block not in original:
                raise SystemExit(f"Preserving locally modified startup block: {path}")
            if remove:
                changes[path.resolve()] = original.replace(block, "")
        elif not remove:
            changes[path.resolve()] = original + block
    return changes


def btop():
    # Like colors.toml, btop.theme belongs to the base theme. A full Omarchy
    # re-selection would also cycle the wallpaper and retint unrelated apps.
    source = SOURCE.parents[1] / "btop.theme"
    target = THEME / source.name
    content = source.read_text()
    if target.is_symlink() or (target.exists() and target.read_text() != content):
        raise SystemExit(f"Preserving existing theme override: {target}")
    if not target.exists():
        write(target, content)
    if (CURRENT / "theme.name").read_text().strip() == "morrow":
        cache = CURRENT / "theme" / target.name
        if cache.is_symlink():
            raise SystemExit(f"Preserving symlink: {cache}")
        if not cache.exists() or cache.read_text() != content:
            write(cache, content)
            if shutil.which("omarchy-restart-btop"):
                subprocess.run(["omarchy-restart-btop"], check=True)


def install(remove):
    check_paths()
    edits = startup(remove)
    if remove:
        sync(remove=True)
        for path, text in edits.items():
            write(path, text)
        for link in LINKS:
            link.unlink(missing_ok=True)
        if MANIFEST.is_file():
            for name in (*ASSETS, *starship.PROFILES, MANIFEST.name):
                (DATA / name).unlink(missing_ok=True)
            if not any(DATA.iterdir()):
                DATA.rmdir()
        return

    if not (THEME / "colors.toml").is_file():
        raise SystemExit("Install the base theme as morrow first.")
    # Validate the merged profiles before touching shell startup files.
    with tempfile.TemporaryDirectory() as tmp:
        starship.generate(Path(tmp))
    if HERDR.is_file() and shutil.which("herdr") and not SAVED.exists():
        merged, _ = herdr.apply(HERDR.read_text(), (SOURCE / "herdr.toml").read_text())
        herdr.check(merged)
    manifest = {name: digest(SOURCE / name) for name in ASSETS}
    btop()
    DATA.mkdir(mode=0o700, parents=True, exist_ok=True)
    for name in ASSETS:
        if not (DATA / name).exists() or digest(DATA / name) != manifest[name]:
            write(DATA / name, (SOURCE / name).read_text())
            shutil.copymode(SOURCE / name, DATA / name)
    write(MANIFEST, json.dumps(manifest))
    sync()
    for link, target in LINKS.items():
        if not link.is_symlink():
            link.parent.mkdir(parents=True, exist_ok=True)
            link.symlink_to(target)
    for path, text in edits.items():
        write(path, text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check paths and startup blocks without writing")
    parser.add_argument("--remove", action="store_true")
    args = parser.parse_args()
    if args.check:
        check_paths()
        startup(args.remove)
        raise SystemExit(0)
    with lock():
        install(args.remove)
    print("Morrow terminal extras removed." if args.remove else "Morrow terminal extras installed.")
