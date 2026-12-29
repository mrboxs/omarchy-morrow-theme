"""Keep native Foot alpha in sync with Omarchy's generated, per-theme colours."""
import fcntl
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

HOME = Path.home()
CURRENT = HOME / ".local/state/omarchy/current"
TOGGLES = Path(os.getenv("XDG_STATE_HOME") or HOME / ".local/state") / "omarchy/toggles/hypr"
LOCK = Path(os.getenv("XDG_RUNTIME_DIR") or "/tmp") / "omarchy-theme-set.lock"
PROFILE = HOME / ".config/omarchy/aurelorn/motion/motion.lua"
INI = CURRENT / "theme/foot.ini"
BLURRED_ALPHA = "0.80"
FALLBACK_ALPHA = "0.94"
BLOCK = "# aurelorn-motion begin\nalpha={}\nalpha-mode=matching\n# aurelorn-motion end\n"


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
    # Recognize the previous 0.90 block on upgrade. Preserve user alpha settings.
    for alpha in (BLURRED_ALPHA, FALLBACK_ALPHA, "0.90"):
        text = text.replace(BLOCK.format(alpha), "")
    if "# aurelorn-motion " in text:
        raise ValueError("Preserving a locally edited Aurelorn block in foot.ini")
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
        if (CURRENT / "theme.name").read_text().strip() != "aurelorn":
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


if __name__ == "__main__":
    sync()
