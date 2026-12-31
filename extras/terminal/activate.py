#!/usr/bin/env python3
"""Follow Omarchy theme switches without replacing the user's dotfiles."""
import fcntl
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import herdr
import starship

HOME = Path.home()
CONFIG = Path(os.getenv("XDG_CONFIG_HOME") or HOME / ".config")
DATA = Path(os.getenv("XDG_DATA_HOME") or HOME / ".local/share") / "morrow/terminal"
OMARCHY = HOME / ".config/omarchy"
STATE = HOME / ".local/state/omarchy"
CURRENT = STATE / "current"
HERDR = CONFIG / "herdr/config.toml"
SAVED = STATE / "morrow-terminal-herdr.json"


def write(path, text):
    """Publish atomically on the same filesystem and preserve existing permissions."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, mode="w", delete=False) as tmp:
        tmp.write(text)
    if path.exists():
        shutil.copymode(path, tmp.name)
    os.replace(tmp.name, path)


def sync(request=None, remove=False):
    name = "" if remove else (CURRENT / "theme.name").read_text().strip()
    if request and name != request:
        return  # A later switch already superseded this request.
    active = name == "morrow"
    marker = DATA / "active"
    if not active and not marker.exists() and not SAVED.exists() and not remove:
        return
    if active:
        starship.generate(DATA)
        marker.touch()
    else:
        marker.unlink(missing_ok=True)
    if shutil.which("tmux") and (DATA / "tmux.sh").is_file():
        subprocess.run([DATA / "tmux.sh"], timeout=15, check=True)
    # A typo in a separately edited Herdr file must not leave the prompt or
    # multiplexer on the previous palette.
    style = (DATA / "herdr.toml").read_text() if active else None
    herdr.sync(HERDR, SAVED, style, write)


def lock():
    STATE.mkdir(exist_ok=True, parents=True)
    handle = (STATE / ".morrow-terminal.lock").open("a")
    fcntl.flock(handle, fcntl.LOCK_EX)
    return handle


if __name__ == "__main__":
    with lock():
        if sys.argv[1:] == ["--remove"]:
            sync(remove=True)
        else:
            sync(*sys.argv[1:2])
