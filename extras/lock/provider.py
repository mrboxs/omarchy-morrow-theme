"""Switch lock clones through the native service, never enable two clones together."""
import fcntl
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

CONFIG = Path.home() / ".config/omarchy"
SHELL = CONFIG / "shell.json"
STATE = Path.home() / ".local/state/omarchy"
SAVED = STATE / "morrow-lock.json"
NATIVE = "omarchy.lock"
PLUGIN = "morrow.lock"
TARGET = CONFIG / "plugins" / PLUGIN
os.environ.setdefault("OMARCHY_SHELL_IPC_TIMEOUT", "10s")


def providers():
    plugins = json.loads(subprocess.check_output(["omarchy", "plugin", "list", "--json"]))
    return {p["id"]: p.get("enabled", False) for p in plugins
            if p["id"] == NATIVE or p.get("clonedFrom") == NATIVE}


def current():
    active = [key for key, enabled in providers().items() if enabled]
    if len(active) != 1:
        raise RuntimeError("Expected exactly one active Omarchy lock provider.")
    return active[0]


class MissingLock(RuntimeError):
    """Shell is reachable but no lock service registered its IPC target."""


def require_unlocked(*, recovery=False):
    status = subprocess.run(["omarchy-shell", "lock", "status"], capture_output=True, text=True)
    if status.returncode == 1 and status.stderr.strip() == "Target not found.":
        raise MissingLock("Omarchy Shell has no lock service.")
    status.check_returncode()
    state = json.loads(status.stdout)
    if any(state.get(key) is not False for key in
           ("locked", "sessionLocked", "requested", "pending", "authenticating")):
        raise RuntimeError("Use an unlocked Omarchy session.")
    if not recovery and state.get("passwordPam") is not True:
        raise RuntimeError("Omarchy password authentication is unavailable.")


def enable(plugin, *, recovery=False):
    require_unlocked(recovery=recovery)
    if plugin != NATIVE and current() != NATIVE:
        raise RuntimeError("Activate Omarchy Lock before switching to another clone.")
    try:
        select_and_verify(plugin)
    except MissingLock:
        # Only undo the switch we just made. A missing IPC endpoint alone
        # says nothing about the compositor. Omarchy reports 0 for locked,
        # 1 for unlocked and 2 for undetermined. Never switch on uncertainty.
        if (plugin == NATIVE or current() != plugin
                or subprocess.run(["omarchy-hyprland-session-locked"]).returncode != 1):
            raise
        select_and_verify(NATIVE)
        raise RuntimeError(f"{plugin} did not load. Restored Omarchy Lock.") from None


def select_and_verify(plugin):
    # Enabling the built-in source removes its active clone in the same
    # shell.json mutation. Enabling another clone directly would keep both.
    result = subprocess.run(["omarchy", "plugin", "enable", plugin], check=False)
    deadline = time.monotonic() + 3
    for remaining in range(29, -1, -1):
        try:
            # IPC can time out even after the new service has taken over.
            if current() == plugin:
                require_unlocked()
                return
            result.check_returncode()
        except MissingLock:
            if not remaining or time.monotonic() >= deadline:
                raise
        except (RuntimeError, ValueError, subprocess.CalledProcessError):
            if result.returncode:
                raise
        time.sleep(.1)
    raise RuntimeError(f"Could not verify password authentication with {plugin}.")


def write(path, data, original=None):
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        new = Path(tmp) / path.name
        new.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        new.chmod(0o600)
        if original is not None:
            shutil.copymode(path, new)
            if path.read_bytes() != original:
                raise RuntimeError(f"{path} changed during lock restoration.")
        new.replace(path)


def remember(previous):
    saved = {"previous": previous}
    if previous != NATIVE and SHELL.is_file():
        plugins = json.loads(SHELL.read_bytes()).get("plugins", [])
        for i, entry in enumerate(plugins):
            if entry.get("id") == previous:
                saved["entry"] = entry
                if i + 1 < len(plugins):
                    saved["next"] = plugins[i + 1].get("id")
                break
    write(SAVED, saved)


def restore_entry(saved):
    # The CLI recreates a clone with just its id. Restore that one entry,
    # preserving new options, widget positions and unrelated shell settings.
    if "entry" not in saved or not SHELL.is_file():
        return
    path = SHELL.resolve()
    raw = path.read_bytes()
    config = json.loads(raw)
    plugins = config.get("plugins", [])
    for i, entry in enumerate(plugins):
        if entry.get("id") == saved["previous"]:
            plugins.pop(i)
            index = next((j for j, p in enumerate(plugins) if p.get("id") == saved.get("next")), i)
            plugins.insert(index, saved["entry"] | entry)
            if config != json.loads(raw):
                write(path, config, raw)
            return


def restore(*, recovery=False, release_only=False):
    saved = json.loads(SAVED.read_bytes()) if SAVED.exists() else {}
    active = current()
    if active == PLUGIN or recovery:
        require_unlocked(recovery=recovery)
        saved["restoring"] = True
        write(SAVED, saved)
        if active == PLUGIN:
            enable(NATIVE, recovery=recovery)
            active = NATIVE
    if release_only:
        return
    # A user's later choice takes precedence over our saved provider.
    previous = saved.get("previous", NATIVE)
    if active == NATIVE and previous != NATIVE and saved.get("restoring"):
        if previous in providers():
            try:
                enable(previous)
            except BaseException:
                # A broken clone can report enabled without a working PAM
                # service. Keep the journal for a retry and a usable lock.
                if current() == previous:
                    enable(NATIVE, recovery=True)
                raise
            active = previous
        else:
            print(f"{previous} is no longer installed. Keeping Omarchy Lock.", file=sys.stderr)
    if active == previous:
        restore_entry(saved)
    require_unlocked()
    SAVED.unlink(missing_ok=True)


def sync(request=None, *, remove=False, release_only=False, defer_restore=False):
    if SAVED.is_symlink():
        raise RuntimeError(f"Preserving redirected lock state {SAVED}")
    fd = os.open(STATE / ".morrow-provider.lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "r+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        name = (STATE / "current/theme.name").read_text().strip() if not remove else ""
        if request and request != name:
            return
        if name != "morrow":
            if not SAVED.exists() and not remove:
                return
            restore(release_only=release_only)
            return
        if not TARGET.is_dir():
            return
        previous = current()
        require_unlocked()
        if previous == PLUGIN:
            return
        if PLUGIN not in providers():
            raise RuntimeError("Morrow Lock was not discovered.")
        # A newer switch can overtake the gap between the two lock hooks.
        pending = json.loads(SAVED.read_bytes()) if SAVED.exists() else {}
        if previous == NATIVE and pending.pop("restoring", False):
            write(SAVED, pending)
        else:
            remember(previous)
        try:
            if previous != NATIVE:
                enable(NATIVE)
            enable(PLUGIN)
        except BaseException:
            restore(recovery=True, release_only=defer_restore)
            raise


def install(*, defer_restore=False):
    require_unlocked()
    current()
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    if TARGET.is_symlink():
        raise RuntimeError(f"Preserving redirected lock plugin {TARGET}")
    created = not TARGET.exists()
    with tempfile.TemporaryDirectory(dir=TARGET.parent, prefix=".morrow-") as tmp:
        candidate = Path(tmp) / PLUGIN
        subprocess.run([Path(__file__).with_name("install"), "--build", candidate], check=True)
        if created:
            candidate.rename(TARGET)
        elif subprocess.run(["diff", "-qr", "--no-dereference", candidate, TARGET], check=False).returncode:
            raise RuntimeError(f"Preserving a different lock plugin in {TARGET}")
    try:
        subprocess.run(["omarchy-shell", "shell", "rescanPlugins"], check=True)
        for _ in range(40):
            if PLUGIN in providers():
                break
            time.sleep(.1)
        else:
            raise RuntimeError("Omarchy could not discover Morrow Lock.")
        sync(defer_restore=defer_restore)
    except BaseException:
        if created and current() != PLUGIN:
            require_unlocked()
            shutil.rmtree(TARGET)
            subprocess.run(["omarchy-shell", "shell", "rescanPlugins"], check=True)
        raise


if __name__ == "__main__":
    if sys.argv[1:] == ["--install"]:
        install()
    elif sys.argv[1:2] == ["--release"]:
        sync(sys.argv[2], release_only=True)
    else:
        sync(*sys.argv[1:2])
