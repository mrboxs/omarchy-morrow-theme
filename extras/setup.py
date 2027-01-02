"""Install the complete Morrow desktop or restore the previous Omarchy theme."""
import fcntl
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from contextlib import ExitStack, contextmanager
from pathlib import Path

from identity import legacy_bar
from identity.desktop.settings import CLONES
from lock import provider
from lock.build import fingerprint, runtime_name
from motion import foot

ROOT = Path(__file__).resolve().parents[1]
EXTRAS = ROOT / "extras"
HOME = Path.home()
CONFIG = HOME / ".config/omarchy"
THEME = CONFIG / "themes/morrow"
STATE = HOME / ".local/state/omarchy"
CURRENT = STATE / "current/theme.name"
RECEIPT = STATE / "morrow-install.json"
DATA = Path(os.getenv("XDG_DATA_HOME") or HOME / ".local/share")
APP_CONFIG = Path(os.getenv("XDG_CONFIG_HOME") or HOME / ".config")
CACHE = Path(os.getenv("XDG_CACHE_HOME") or HOME / ".cache") / "omarchy"
PROFILE = CONFIG / "morrow/fastfetch"
HOOKS = CONFIG / "hooks/theme-set.d"
LOCK = provider.TARGET
LOCK_SCRIPT = CONFIG / "morrow/lock.py"
# Exact hook shipped with the flat lock clone. An interrupted first install
# may have published both before it could write a receipt.
FLAT_LOCK_SCRIPT = "ad642d8972f55f9058b560b1d8811148bb1ab812f81bab2243335cb004b7cf50"
# The same interrupted installations can have the old theme exit hook.
PREVIOUS_LEAVE = "3236e4db650f9ee5d003f4a6bc89c0d8201151e43ee424e323a6983c0dc8d5ac"
SHELL = CONFIG / "shell.json"
PACKAGES = {
    "identity": CONFIG / "morrow/identity",
    "motion": CONFIG / "morrow/motion",
    "terminal": DATA / "morrow/terminal",
    "applications": CONFIG / "morrow/applications",
}
FASTFETCH = HOOKS / "55-morrow-fastfetch"
FILES = {
    PROFILE / "about.txt": ROOT / "about.txt",
    PROFILE / "colors.toml": ROOT / "colors.toml",
    PROFILE / "artwork.json": EXTRAS / "fastfetch/artwork.json",
    PROFILE / "config.jsonc": EXTRAS / "fastfetch/config.jsonc",
    PROFILE / "render.py": EXTRAS / "fastfetch/render.py",
    FASTFETCH: EXTRAS / FASTFETCH.name,
    LOCK_SCRIPT: EXTRAS / "lock/provider.py",
    **{directory / script.name: script
       for directory in (HOOKS, CONFIG / "hooks/post-boot.d")
       for script in (EXTRAS / "49-morrow-leave", EXTRAS / "lock/99-morrow-lock")},
}
# Only prune empty shared directories created by this installation.
DIRECTORIES = (
    PROFILE, PROFILE.parent, DATA / "morrow", DATA / "icons/default", DATA / "icons",
    APP_CONFIG / "fastfetch", HOME / ".local/bin", CONFIG / "plugins",
    HOOKS, CONFIG / "hooks/post-boot.d", CONFIG / "hooks", THEME.parent,
    APP_CONFIG / "nvim/lua/plugins", APP_CONFIG / "nvim/lua", APP_CONFIG / "nvim",
    APP_CONFIG / "fish/conf.d", APP_CONFIG / "fish",
)
if DATA != HOME / ".local/share":
    DIRECTORIES += (HOME / ".local/share/icons",)


def run(*args):
    subprocess.run(args, check=True)


def output(*args):
    return subprocess.check_output(args, text=True).strip()


def current():
    return CURRENT.read_text().strip() if CURRENT.is_file() else ""


def select(name):
    # Refresh preserves the selection, but would leave a dangling link if an
    # update retired the selected still. Let Omarchy choose again only then.
    refresh = current() == name
    background = STATE / "current/background"
    if refresh and name == "morrow" and background.is_symlink():
        selected = background.readlink()
        if selected.parent == STATE / "current/theme/backgrounds":
            refresh = (THEME / "backgrounds" / selected.name).is_file()
    action = ["refresh"] if refresh else ["set", name]
    # The installer verifies and activates the lock last. Reinstalling from
    # another theme must not also activate it through an existing hook.
    env = dict(os.environ, MORROW_INSTALLING="1") if name == "morrow" else None
    subprocess.run(["omarchy", "theme", *action], env=env, check=True)
    if current() != name:
        raise RuntimeError(f"Omarchy did not activate {name}")


def previous(receipt):
    def available(name):
        if not name or name == "morrow" or not re.fullmatch(r"[a-z0-9_][a-z0-9._+-]*", name):
            return False
        return any((base / name).is_dir() for base in (CONFIG / "themes", Path(os.environ["OMARCHY_PATH"]) / "themes"))

    if available(receipt.get("previous")):
        return receipt["previous"]
    for name in (output("omarchy", "theme", "default"), "tokyo-night"):
        if available(name):
            return name
    raise RuntimeError("No fallback theme found. Select another theme before uninstalling.")


def package(name, *options):
    run(sys.executable, "-B", EXTRAS / name / "install.py", *options)


def owned_lock(receipt):
    return LOCK.is_dir() and receipt.get("lock") == fingerprint(LOCK)


@contextmanager
def update_lock(receipt):
    # Only replace a previously recorded, unedited clone. Temporarily use
    # Omarchy's provider so no service files change underneath an active lock.
    if not owned_lock(receipt):
        yield
        return
    with tempfile.TemporaryDirectory(dir=LOCK.parent, prefix=".morrow-") as tmp:
        old, candidate = Path(tmp) / "previous", Path(tmp) / LOCK.name
        run(EXTRAS / "lock/install", "--build", candidate)
        if fingerprint(candidate) == receipt["lock"]:
            yield
            return
        active = provider.current() == provider.PLUGIN
        try:
            if active:
                provider.enable(provider.NATIVE)
            provider.require_unlocked()
            if not owned_lock(receipt) or provider.current() == provider.PLUGIN:
                raise RuntimeError("Lock provider changed during upgrade.")
            LOCK.rename(old)
            candidate.rename(LOCK)
            run("omarchy-shell", "shell", "rescanPlugins")
            if active:
                provider.enable(provider.PLUGIN)
            yield
        except BaseException:
            if old.exists():
                if provider.current() == provider.PLUGIN:
                    provider.enable(provider.NATIVE)
                provider.require_unlocked()
                if LOCK.exists():
                    LOCK.rename(candidate)
                old.rename(LOCK)
                run("omarchy-shell", "shell", "rescanPlugins")
            if active and provider.current() == provider.NATIVE:
                provider.enable(provider.PLUGIN)
            raise


def lock_service(folder):
    entry = json.loads((folder / "manifest.json").read_bytes())["entryPoints"]["service"]
    return (folder / entry).with_name("Service.qml").read_bytes()


def check_lock(receipt, removing):
    provider.require_unlocked()
    provider.current()
    if LOCK.is_symlink():
        raise RuntimeError(f"Preserving redirected plugin {LOCK}")
    if removing and not LOCK.exists():
        return
    if removing and receipt.get("lock") == fingerprint(LOCK):
        return
    with tempfile.TemporaryDirectory() as tmp:
        candidate = Path(tmp) / "morrow.lock"
        run(EXTRAS / "lock/install", "--build", candidate)
        if not receipt and not removing and LOCK.is_dir() and provider.SAVED.is_file():
            # The directory name covers every file in the original flat build.
            # Only this exact, unmodified predecessor can be taken over.
            old = fingerprint(LOCK)
            if (candidate / runtime_name(old)).is_dir():
                receipt["lock"] = old
        if owned_lock(receipt) and lock_service(candidate) == lock_service(LOCK):
            return
        if LOCK.exists() and fingerprint(candidate) != fingerprint(LOCK):
            raise RuntimeError(f"Preserving a different lock plugin in {LOCK}")


def remove_lock():
    provider.sync(remove=True)
    if provider.current() == provider.PLUGIN:
        raise RuntimeError("Keeping the active Morrow lock plugin.")
    provider.require_unlocked()
    if LOCK.exists():
        shutil.rmtree(LOCK)
        run("omarchy-shell", "shell", "rescanPlugins")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_files(receipt, removing):
    legacy_bar.check(receipt)
    for state, owner in (
        (provider.SAVED, LOCK),
        (STATE / "morrow-identity.json", PACKAGES["identity"]),
        (STATE / "morrow-applications.json", PACKAGES["applications"]),
        (STATE / "morrow-terminal-herdr.json", PACKAGES["terminal"]),
    ):
        if state.is_symlink() or (state.exists() and (not state.is_file() or (not receipt and not owner.exists()))):
            raise RuntimeError(f"Preserving unrecognized state at {state}")
    for path, source in FILES.items():
        if not os.path.lexists(path):
            continue
        if path.is_file() and not path.is_symlink():
            if digest(path) in (digest(source), receipt.get("files", {}).get(path.name)):
                continue
            if not receipt and not removing:
                if path.name == "49-morrow-leave" and digest(path) == PREVIOUS_LEAVE:
                    continue
                if (path == LOCK_SCRIPT and provider.SAVED.is_file() and LOCK.is_dir()
                        and digest(path) == FLAT_LOCK_SCRIPT):
                    continue
            # Hooks from the earlier manual instructions had no removal flag.
            if path.parent == HOOKS and path.read_bytes() == source.read_bytes().replace(
                    b"$1 == --remove || ", b""):
                continue
        raise RuntimeError(f"Preserving a different file at {path}")
    profile = APP_CONFIG / "fastfetch/config.jsonc"
    saved = profile.with_name(".pre-morrow.jsonc")
    managed = profile.is_symlink() and profile.readlink() == PROFILE / profile.name
    if os.path.lexists(saved) and not managed:
        if removing and receipt:
            print(f"Keeping your replacement Fastfetch profile and the previous one at {saved}")
            return
        raise RuntimeError(f"Preserving the current Fastfetch profile and its earlier backup at {saved}")


def install_files():
    for path, source in FILES.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
            new = Path(tmp) / path.name
            shutil.copy2(source, new)
            new.chmod(0o755 if path.parent.parent == CONFIG / "hooks" else 0o644)
            new.replace(path)
    run("bash", FASTFETCH, "morrow")


def restore_plugin_order(before):
    # Re-enabling the old panels appends them after the lock provider.
    # Repair order only when every entry and its settings still match.
    if not before or not SHELL.is_file():
        return
    path = SHELL.resolve()
    raw = path.read_bytes()
    config = json.loads(raw)
    for key in ("plugins", "disabledPlugins", "cloneSourceRestores"):
        old, current = before.get(key), config.get(key)
        if old and current and old != current and sorted(old, key=str) == sorted(current, key=str):
            config[key] = old
    if config != json.loads(raw):
        save(config, path, raw)


@contextmanager
def update_integrations():
    # A failed upgrade must not leave a new renderer without its artwork or
    # mix generations of the saver, dock and cursors. Stage next to each target
    # so restoration is a rename even with XDG data on a different filesystem.
    plugins = [CONFIG / "plugins" / ("morrow." + name) for name in ("dock", *CLONES)]
    private = PACKAGES["identity"]
    was_active = (STATE / "morrow-identity.json").is_file()
    previous_shell = json.loads(SHELL.read_bytes()) if was_active and SHELL.is_file() else {}
    apps = ("terminal", "applications")
    active = current() == "morrow"
    motion = PACKAGES["motion"]
    generated = (private, motion, *plugins, *legacy_bar.old_widgets(),
                 *(PACKAGES[name] for name in apps), DATA / "icons/Morrow")
    alias = HOME / ".local/share/icons/Morrow"
    new_alias = not os.path.lexists(alias) and alias != generated[-1]
    with ExitStack() as stack:
        saved = {}
        for path in (*generated, *FILES):
            if not path.exists() or (path in FILES and digest(path) == digest(FILES[path])):
                continue
            tmp = stack.enter_context(tempfile.TemporaryDirectory(dir=path.parent, prefix=".morrow-"))
            saved[path] = Path(tmp) / "previous"
            if path in FILES:
                shutil.copy2(path, saved[path])
            else:
                shutil.copytree(path, saved[path], symlinks=True)
        try:
            yield
        except BaseException:
            # Release the new overlays with their own journal format before
            # restoring the previous hooks. Leave personal profiles in place.
            changed = [name for name in apps if PACKAGES[name] in saved
                       and fingerprint(PACKAGES[name]) != fingerprint(saved[PACKAGES[name]])]
            motion_changed = motion in saved and fingerprint(motion) != fingerprint(saved[motion])
            if motion_changed:
                package("motion", "--check")
            for name in changed:
                package(name, "--check", "--remove")
                run(sys.executable, "-B", EXTRAS / name / "activate.py", "--remove")
            if saved:
                package("identity", "--check", "--remove")
            # Deactivating and re-adding unchanged panels reorders the user's
            # plugins on an otherwise unrelated Motion upgrade failure.
            reset_identity = private in saved and (not was_active or any(
                path.exists() != (path in saved) or
                (path in saved and fingerprint(path) != fingerprint(saved[path]))
                for path in (private, *plugins)))
            if reset_identity:
                run(sys.executable, "-B", private / "activate.py", "--remove")
                for path in plugins:
                    if path not in saved and (path / ".morrow-generated").is_file():
                        shutil.rmtree(path)
            for path, old in saved.items():
                if path in FILES:
                    if path.is_file() and not path.is_symlink() and digest(path) == digest(FILES[path]):
                        old.replace(path)
                elif not path.exists() or fingerprint(path) != fingerprint(old):
                    if path.exists():
                        path.rename(old.with_name("failed"))
                    old.rename(path)
            if active:
                if motion_changed:
                    foot.restore()
                    if os.getenv("HYPRLAND_INSTANCE_SIGNATURE"):
                        run("hyprctl", "reload")
                for name in changed:
                    run(sys.executable, "-B", PACKAGES[name] / "activate.py")
            if reset_identity:
                run("omarchy-shell", "shell", "rescanPlugins")
                if was_active:
                    run(sys.executable, "-B", private / "activate.py")
                    restore_plugin_order(previous_shell)
            if new_alias and alias.is_symlink() and alias.readlink() == generated[-1]:
                alias.unlink()
            raise


def remove_files(paths):
    # A hook may have been removed first or skipped by an earlier theme switch.
    if FASTFETCH in paths:
        run("bash", FILES[FASTFETCH], "--remove")
    for path in paths:
        path.unlink(missing_ok=True)


def check_environment(removing):
    if sys.version_info < (3, 11):
        raise RuntimeError("Use Python 3.11 or later.")
    tools = ["omarchy", "omarchy-shell", "jq", "gsettings", "hyprctl", "Hyprland", "git"]
    if not removing:
        tools.append("foot")
        from importlib.util import find_spec
        if not find_spec("PIL"):
            raise RuntimeError("The cursor builder needs python-pillow.")
    missing = [tool for tool in tools if not shutil.which(tool)]
    if missing:
        raise RuntimeError("Missing commands: " + ", ".join(missing))
    if not os.getenv("HYPRLAND_INSTANCE_SIGNATURE") or os.getenv("OMARCHY_THEME_HEADLESS") == "1" or os.getenv("OMARCHY_THEME_OFFLINE") == "1":
        raise RuntimeError("Run this command in the Omarchy desktop session.")
    for path in (RECEIPT, PROFILE, CONFIG / "morrow", DATA / "morrow", *STATE.glob(".morrow-*.lock")):
        if path.is_symlink():
            raise RuntimeError(f"Preserving redirected path {path}")


def save(data, path=RECEIPT, expected=None):
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        new = Path(tmp) / path.name
        new.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        new.chmod(0o600)
        if expected is not None:
            shutil.copymode(path, new)
            if path.read_bytes() != expected:
                raise RuntimeError(f"{path} changed during cleanup. Retry uninstall.")
        new.replace(path)


def shell_layout():
    # Omarchy's plugin registry adds empty sections even for a lock plugin.
    # Remember only which keys existed, never a snapshot of personal widgets.
    source = SHELL if SHELL.exists() else Path(os.environ["OMARCHY_PATH"]) / "config/omarchy/shell.json"
    config = json.loads(source.read_bytes())
    bar = config.get("bar", {})
    return {
        "target": str(SHELL.resolve()), "default": source != SHELL,
        "bar": "bar" in config, "layout": "layout" in bar,
        "sections": list(bar.get("layout", {})), "plugins": "plugins" in config,
    }


def restore_layout(original):
    if not original or not SHELL.is_file() or str(SHELL.resolve()) != original["target"]:
        return
    path = SHELL.resolve()
    raw = path.read_bytes()
    config = json.loads(raw)
    bar = config.get("bar", {})
    layout = bar.get("layout", {})
    for section in ("left", "centerBegin", "center", "centerEnd", "right", "tray"):
        if section not in original["sections"] and layout.get(section) == []:
            del layout[section]
    if not original["layout"] and bar.get("layout") == {}:
        del bar["layout"]
    if not original["bar"] and config.get("bar") == {}:
        del config["bar"]
    if not original["plugins"] and config.get("plugins") == []:
        del config["plugins"]
    if original.get("default") and not SHELL.is_symlink():
        defaults = Path(os.environ["OMARCHY_PATH"]) / "config/omarchy/shell.json"
        if config == json.loads(defaults.read_bytes()) and path.read_bytes() == raw:
            path.unlink()
            return
    if config != json.loads(raw):
        save(config, path, raw)


def preserve_theme(path=THEME):
    backups = STATE / "backups"
    backups.mkdir(parents=True, exist_ok=True)
    dest = Path(tempfile.mkdtemp(dir=backups, prefix="morrow-local.")) / "theme"
    shutil.move(path, dest)
    print(f"Preserved the local checkout at {dest}")
    return dest


def check_theme(receipt, removing):
    if THEME.resolve() == ROOT or not os.path.lexists(THEME):
        return
    if THEME.is_symlink() or not THEME.is_dir():
        raise RuntimeError(f"Preserving unrelated path {THEME}")
    if os.path.lexists(THEME / ".git"):
        action = "uninstall" if removing else "install"
        raise RuntimeError(f"Run {THEME}/{action} from the installed checkout.")
    if not all((THEME / name).is_file() and digest(THEME / name) == digest(ROOT / name)
               for name in ("about.txt", "colors.toml")) and receipt.get("copy") != fingerprint(THEME):
        raise RuntimeError(f"Preserving an unrecognized theme at {THEME}. Move it aside before retrying.")


@contextmanager
def prepare_theme(receipt):
    if THEME.resolve() == ROOT:
        yield
        return
    # A developer running ./install from another checkout keeps that checkout.
    # Only the distribution files are copied. Never include design/ or Git data.
    legacy = THEME.exists() and receipt.get("copy") != fingerprint(THEME)
    THEME.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=THEME.parent, prefix=".morrow-") as tmp:
        new = Path(tmp) / "theme"
        new.mkdir()
        for part in ("assets", "backgrounds", "notifications", "extras"):
            shutil.copytree(ROOT / part, new / part, ignore=shutil.ignore_patterns("__pycache__"))
        for pattern in ("*.toml", "*.theme", "*.txt", "*.md", "LICENSE", "vscode-theme.json",
                        "preview.png", "install", "uninstall"):
            for path in ROOT.glob(pattern):
                shutil.copy2(path, new)
        receipt["copy"] = fingerprint(new)
        old = preserve_theme() if legacy else Path(tmp) / "old"
        if not legacy and THEME.exists():
            THEME.rename(old)
        try:
            new.rename(THEME)
            yield
        except BaseException:
            if THEME.exists():
                if fingerprint(THEME) == receipt["copy"]:
                    THEME.rename(new)
                else:
                    preserve_theme()
            if old.exists():
                shutil.move(old, THEME)
                if legacy:
                    old.parent.rmdir()
            raise


def remove_theme(receipt):
    check_theme(receipt, removing=True)
    if THEME.is_symlink():
        THEME.unlink()
    elif THEME.is_dir():
        if (THEME / ".git").is_dir():
            def git(*args):
                return output("git", "-C", THEME, *args)
            clean = (not git("status", "--porcelain", "--ignored")
                     and not git("rev-list", "-1", "--branches", "HEAD", "--not", "--remotes")
                     and not git("stash", "list") and len(git("worktree", "list").splitlines()) == 1)
        else:
            clean = receipt.get("copy") == fingerprint(THEME)
        if clean:
            shutil.rmtree(THEME)
        else:
            preserve_theme()
    for path in (CACHE / "theme-selector/previews").glob("morrow.*"):
        if path.is_symlink() and path.readlink().is_relative_to(THEME):
            path.unlink()
    (STATE / "theme-backgrounds/morrow").unlink(missing_ok=True)


def install(receipt, backup):
    before = current()
    fresh = not RECEIPT.exists()
    layout = shell_layout()
    receipt.setdefault("shell", layout)
    receipt.setdefault("directories", [str(p) for p in DIRECTORIES if not os.path.lexists(p)])
    if before and before != "morrow" and not receipt.get("previous"):
        receipt["previous"] = before
    created = [p for p in FILES if not p.exists()]
    added = []
    had_lock = LOCK.exists()
    try:
        with prepare_theme(receipt), update_lock(receipt), update_integrations():
            with legacy_bar.pause_hooks():
                select("morrow")
            install_files()
            for name, location in PACKAGES.items():
                if not location.exists():
                    added.append(name)
                package(name)
            provider.install(defer_restore=before != "morrow")
            if current() != "morrow" or provider.current() != provider.PLUGIN:
                raise RuntimeError("Morrow activation was interrupted.")
            provider.require_unlocked()
            legacy_bar.remove(receipt, save)
            receipt.update(lock=fingerprint(LOCK), files={p.name: digest(p) for p in FILES})
            save(receipt)
    except BaseException:
        print("Setup failed. Restoring the previous theme and removing new integrations.", file=sys.stderr)
        if current() == "morrow" and before != "morrow":
            select(previous({"previous": before}))
        if not had_lock and LOCK.exists():
            remove_lock()
        elif provider.SAVED.exists() and current() != "morrow":
            provider.sync(remove=True)
        remove_files(created)
        for name in reversed(added):
            package(name, "--remove")
        restore_layout(layout)
        if fresh:
            cleanup(receipt)
        if fresh or not any(backup.iterdir()):
            discard_backup(backup, receipt)
        raise
    print("Morrow installed. Reopen terminals and applications to load their settings.")


def uninstall(receipt):
    legacy_bar.remove(receipt, save)
    if current() == "morrow":
        select(previous(receipt))
    if current() == "morrow" or not current():
        raise RuntimeError("Switch to another theme before removing Morrow.")
    remove_lock()
    remove_files(FILES)
    for name in reversed(PACKAGES):
        package(name, "--remove")
    restore_layout(receipt.get("shell"))
    remove_theme(receipt)
    cleanup(receipt)
    RECEIPT.unlink(missing_ok=True)
    print("Morrow removed. Reopen terminals and applications to load your restored settings.")


def cleanup(receipt):
    for part in ("identity", "fastfetch", "terminal", "provider"):
        path = STATE / f".morrow-{part}.lock"
        if path.is_file() and not path.is_symlink() and path.stat().st_size == 0:
            path.unlink()
    for path in DIRECTORIES:
        if (str(path) in receipt.get("directories", []) and not path.is_symlink()
                and path.is_dir() and not any(path.iterdir())):
            path.rmdir()


@contextmanager
def setup_lock():
    path = STATE / ".morrow-setup.lock"
    fd = os.open(path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "r+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            yield
        finally:
            if not os.fstat(fd).st_size:
                path.unlink(missing_ok=True)


def discard_backup(backup, receipt):
    backups = backup.parent
    shutil.rmtree(backup)
    if receipt.get("created_backups") and not backups.is_symlink() and not any(backups.iterdir()):
        backups.rmdir()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("install", "uninstall"):
        sys.exit("Run ./install or ./uninstall without options.")
    removing = sys.argv[1] == "uninstall"
    os.environ.setdefault("OMARCHY_PATH", "/usr/share/omarchy")
    os.environ["OMARCHY_THEME_WAIT"] = "1"
    os.chdir(HOME)
    check_environment(removing)
    STATE.mkdir(parents=True, exist_ok=True)
    with setup_lock():
        receipt = json.loads(RECEIPT.read_text()) if RECEIPT.exists() else {}
        if removing and not receipt and ROOT != THEME.resolve():
            if not os.path.lexists(THEME):
                print("Morrow is already removed.")
                return
            raise RuntimeError("No complete installation found. Run uninstall from the installed theme.")
        check_theme(receipt, removing)
        check_files(receipt, removing)
        check_lock(receipt, removing)
        for name in PACKAGES:
            package(name, "--check", *(["--remove"] if removing else []))
        backups = STATE / "backups"
        if not removing:
            receipt.setdefault("created_backups", not os.path.lexists(backups))
        backups.mkdir(parents=True, exist_ok=True)
        backup = Path(tempfile.mkdtemp(dir=backups, prefix="morrow-setup."))
        os.environ["MORROW_BACKUP_DIR"] = str(backup)
        try:
            if removing:
                uninstall(receipt)
            else:
                install(receipt, backup)
        except BaseException:
            if backup.exists() and not any(backup.iterdir()):
                discard_backup(backup, receipt)
            elif backup.exists():
                print(f"Check the recovery files in {backup} before retrying.", file=sys.stderr)
            raise
        else:
            discard_backup(backup, receipt)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Morrow: {exc}")
