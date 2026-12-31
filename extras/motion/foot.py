"""Keep native Foot alpha in sync with Omarchy's generated, per-theme colours."""
import fcntl
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

HOME = Path.home()
CURRENT = HOME / ".local/state/omarchy/current"
TOGGLES = Path(os.getenv("XDG_STATE_HOME") or HOME / ".local/state") / "omarchy/toggles/hypr"
LOCK = Path(os.getenv("XDG_RUNTIME_DIR") or "/tmp") / "omarchy-theme-set.lock"
PROFILE = HOME / ".config/omarchy/morrow/motion/motion.lua"
INI = CURRENT / "theme/foot.ini"
BLURRED_ALPHA = "0.86"
FALLBACK_ALPHA = "0.94"
# Only the terminal's default background should take alpha. btop explicitly
# paints #1F1A2F, while Omarchy's transparent Neovim leaves the background unset.
BLOCK = "# morrow-motion begin\nalpha={}\nalpha-mode=default\n# morrow-motion end\n"
LEGACY_BLOCK = BLOCK.replace("alpha-mode=default", "alpha-mode=matching")


def dark_blur():
    """Read final settings after the user's dock and animation toggles loaded."""
    def option(name):
        return json.loads(subprocess.check_output(
            ["hyprctl", "-j", "getoption", "decoration:blur:" + name],
            stderr=subprocess.DEVNULL, timeout=2))

    try:
        return option("enabled")["bool"] and option("brightness")["float"] <= 0.75
    except (OSError, subprocess.SubprocessError, ValueError, KeyError):
        return False


def render(text, enabled):
    # Only remove complete blocks published by this or earlier Morrow versions.
    for alpha in (BLURRED_ALPHA, FALLBACK_ALPHA):
        text = text.replace(BLOCK.format(alpha), "")
    for alpha in ("0.80", "0.90", "0.94"):
        text = text.replace(LEGACY_BLOCK.format(alpha), "")
    if "# morrow-motion " in text:
        raise ValueError("Preserving a locally edited Morrow block in foot.ini")
    if not enabled or re.search(r"(?m)^\s*alpha(?:-mode)?\s*=", text):
        return text
    header = re.search(r"(?m)^\[colors-dark\][ \t]*\n", text)
    if not header:
        raise ValueError("Missing [colors-dark] in the generated foot.ini")
    # White behind a terminal needs a denser background without darkening.
    blur = re.search(r"(?m)^[ \t]*blur\s*=\s*yes\s*$", text) and dark_blur()
    i = header.end()
    return text[:i] + BLOCK.format(BLURRED_ALPHA if blur else FALLBACK_ALPHA) + text[i:]


def sync(remove=False):
    # Share the lock used by theme switches and opacity toggles. A queued
    # reload may arrive after uninstall or after a newer theme was selected.
    with LOCK.open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if not INI.is_file() or INI.is_symlink() or INI.parent.is_symlink():
            return
        if (CURRENT / "theme.name").read_text().strip() != "morrow":
            return
        enabled = not remove and PROFILE.is_file() and not any(
            (TOGGLES / f"window-{mode}.lua").exists() for mode in ("opaque", "glassy"))
        before = INI.read_bytes()
        after = render(before.decode(), enabled).encode()
        if before == after:
            return
        with tempfile.TemporaryDirectory(dir=INI.parent) as tmp:
            candidate = Path(tmp) / "foot.ini"
            candidate.write_bytes(after)
            shutil.copymode(INI, candidate)
            subprocess.run(["foot", "-C", "-c", candidate], check=True)
            candidate.replace(INI)
        # Use the same OSC refresh as a theme switch. No terminal is restarted.
        subprocess.run(["omarchy-theme-set-foot"], check=True)


def restore():
    # Previous releases cannot parse the new alpha-mode block. Clear only
    # managed settings, then let the restored profile choose its own alpha.
    sync(remove=True)
    previous = PROFILE.with_name("foot.py")
    if previous.is_file():
        subprocess.run([sys.executable, "-B", previous], check=True)


if __name__ == "__main__":
    sync()
