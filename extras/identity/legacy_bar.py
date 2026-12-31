"""Installer-only cleanup for the bar extensions shipped through 0fa1310."""
import fcntl
import hashlib
import json
import os
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

CONFIG = Path.home() / ".config/omarchy"
STATE = Path.home() / ".local/state/omarchy"
HOOK = CONFIG / "hooks/theme-set.d/50-morrow-shibumi"
JOURNAL = STATE / "morrow-shibumi"
LOCK = STATE / ".morrow-shibumi.lock"
HOOK_DIGESTS = {
    "b079c7443653745c5d598701f972d3b43f61ff35ffa76ac795c2c6d3aa6b724a",
    "1a9614cdcc20ad865003aa9bb92e9bcf2763aec677593159409c086f9e23239d",  # manual install
}


def old_widgets():
    # The identity installer verifies the contents against this marker before
    # retiring anything. A plugin with the same name alone is not ours.
    for name in ("workspaces", "crest", "audio", "clock", "player", "brightness",
                 "network", "battery", "power"):
        path = CONFIG / "plugins" / ("morrow." + name)
        if not path.is_symlink() and (path / ".morrow-generated").is_file():
            yield path


def check(receipt):
    if os.path.lexists(HOOK) and (HOOK.is_symlink() or not HOOK.is_file()
            or hashlib.sha256(HOOK.read_bytes()).hexdigest() not in HOOK_DIGESTS):
        raise RuntimeError(f"Preserving a different file at {HOOK}")
    if os.path.lexists(JOURNAL) and (JOURNAL.is_symlink() or not JOURNAL.is_file()
            or (not HOOK.exists() and receipt.get("files", {}).get(HOOK.name) not in HOOK_DIGESTS)
            or len(JOURNAL.read_text().split()) != 2):
        raise RuntimeError(f"Preserving unrecognized state at {JOURNAL}")


@contextmanager
def pause_hooks():
    # Theme selection runs before the new identity package is published.
    # Don't let an inactive predecessor set up its old bar during that gap.
    identity = HOOK.with_name("60-morrow-identity")
    private = CONFIG / "morrow/identity"
    hooks = [HOOK] if HOOK.is_file() else []
    if (identity.is_symlink() and identity.readlink() == private / identity.name
            and (private / "workspaces/settings.py").is_file()):
        hooks.append(identity)
    if not hooks:
        yield
        return
    with tempfile.TemporaryDirectory(dir=HOOK.parent, prefix=".morrow-") as tmp:
        try:
            for hook in hooks:
                hook.rename(Path(tmp) / hook.name)
            yield
        finally:
            for hook in hooks:
                parked = Path(tmp) / hook.name
                if os.path.lexists(parked) and not os.path.lexists(hook):
                    parked.rename(hook)


def remove(receipt, save):
    check(receipt)
    if not HOOK.exists() and not JOURNAL.exists() and HOOK.name not in receipt.get("files", {}):
        return
    if JOURNAL.is_file():
        accent, background = JOURNAL.read_text().split()
        shell = (CONFIG / "shell.json").resolve()
        if shell.is_file():
            raw = shell.read_bytes()
            config = json.loads(raw)
            bar = config.get("bar", {})
            for plugin in config.get("plugins", []):
                if plugin.get("id") == "hancore.shibumi.state":
                    appearance = plugin.get("shibumi", {}).get("presentation", {})
                    if appearance.get("accent") == "color03":
                        appearance["accent"] = accent
            if (bar.get("id") == "hancore.shibumi.bar" and background == "glassy"
                    and bar.get("background") == "opaque"):
                bar["background"] = background
            if config != json.loads(raw):
                save(config, shell, raw)
        JOURNAL.unlink()
    HOOK.unlink(missing_ok=True)
    if not LOCK.is_symlink() and LOCK.is_file() and LOCK.stat().st_size == 0:
        LOCK.unlink()


if __name__ == "__main__" and sys.argv[1:] == ["--release-layout"]:
    # Import the checked, installed version in its own process. Its rollback
    # understands moved widget slots. Pass only bar entries so the dock,
    # cursor and screensaver keep their original restore points.
    sys.path[0] = str(CONFIG / "morrow/identity")
    from activate import SAVED, SHELL, shell_settings, write_json

    with (STATE / ".morrow-identity.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        saved = json.loads(SAVED.read_bytes())
        layout = {key: saved.pop(key) for key in ("watch", "workspaces") if key in saved}
        if any(layout.values()) and SHELL.is_file():
            raw = SHELL.read_bytes()
            config = json.loads(raw)
            shell_settings(config, layout, False)
            if SHELL.read_bytes() != raw:
                raise RuntimeError("Shell settings changed during upgrade. Run setup again.")
            if config != json.loads(raw):
                write_json(SHELL, config)
        if layout:
            write_json(SAVED, saved)
