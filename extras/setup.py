"""Install the complete Aurelorn desktop or restore the previous Omarchy theme."""
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
EXTRAS = ROOT / "extras"
HOME = Path.home()
CONFIG = HOME / ".config/omarchy"
THEME = CONFIG / "themes/aurelorn"
STATE = HOME / ".local/state/omarchy"
CURRENT = STATE / "current/theme.name"
RECEIPT = STATE / "aurelorn-install.json"
DATA = Path(os.getenv("XDG_DATA_HOME") or HOME / ".local/share")
APP_CONFIG = Path(os.getenv("XDG_CONFIG_HOME") or HOME / ".config")
CACHE = Path(os.getenv("XDG_CACHE_HOME") or HOME / ".cache") / "omarchy"
PROFILE = CONFIG / "aurelorn/fastfetch"
HOOKS = CONFIG / "hooks/theme-set.d"
LOCK = CONFIG / "plugins/aurelorn.lock"
SHELL = CONFIG / "shell.json"
PACKAGES = {
    "identity": CONFIG / "aurelorn/identity",
    "motion": CONFIG / "aurelorn/motion",
    "terminal": DATA / "aurelorn/terminal",
    "applications": CONFIG / "aurelorn/applications",
}
SHIBUMI = HOOKS / "50-aurelorn-shibumi"
FASTFETCH = HOOKS / "55-aurelorn-fastfetch"
FILES = {
    PROFILE / "about.txt": ROOT / "about.txt",
    PROFILE / "colors.toml": ROOT / "colors.toml",
    PROFILE / "config.jsonc": EXTRAS / "fastfetch/config.jsonc",
    PROFILE / "render.py": EXTRAS / "fastfetch/render.py",
    SHIBUMI: EXTRAS / SHIBUMI.name,
    FASTFETCH: EXTRAS / FASTFETCH.name,
}
# Only prune empty shared directories created by this installation.
DIRECTORIES = (
    PROFILE, PROFILE.parent, DATA / "aurelorn", DATA / "icons/default", DATA / "icons",
    HOME / ".config/fastfetch", HOME / ".local/bin", CONFIG / "plugins",
    HOOKS, CONFIG / "hooks/post-boot.d", CONFIG / "hooks",
    APP_CONFIG / "nvim/lua/plugins", APP_CONFIG / "nvim/lua", APP_CONFIG / "nvim",
    APP_CONFIG / "fish/conf.d", APP_CONFIG / "fish",
)


def run(*args):
    subprocess.run(args, check=True)


def output(*args):
    return subprocess.check_output(args, text=True).strip()


def current():
    return CURRENT.read_text().strip() if CURRENT.is_file() else ""


def select(name):
    # Re-selecting the same theme cycles its wallpaper. Refresh preserves it.
    if current() == name:
        run("omarchy", "theme", "refresh")
    else:
        run("omarchy", "theme", "set", name)
    if current() != name:
        raise RuntimeError(f"Omarchy did not activate {name}")


def previous(receipt):
    def available(name):
        if not name or name == "aurelorn" or not re.fullmatch(r"[a-z0-9_][a-z0-9._+-]*", name):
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


def fingerprint(folder):
    digest = hashlib.sha256()
    for path in sorted(folder.rglob("*")):
        digest.update(os.fsencode(path.relative_to(folder)) + b"\0")
        if path.is_symlink():
            digest.update(b"link:" + os.fsencode(path.readlink()))
        elif path.is_file():
            with path.open("rb") as stream:
                digest.update(hashlib.file_digest(stream, "sha256").digest())
    return digest.hexdigest()


def require_unlocked():
    state = json.loads(output("omarchy-shell", "lock", "status"))
    if not state.get("passwordPam") or any(state.get(key) is not False for key in
            ("locked", "sessionLocked", "requested", "pending", "authenticating")):
        raise RuntimeError("Use an unlocked Omarchy session with password authentication available.")


def enabled(plugin):
    return any(p["id"] == plugin and p.get("enabled") for p in
               json.loads(output("omarchy", "plugin", "list", "--json")))


def check_lock(receipt, removing):
    require_unlocked()
    if not (enabled("omarchy.lock") or enabled("aurelorn.lock")):
        raise RuntimeError("Preserving the existing lock provider. Enable Omarchy Lock first.")
    if LOCK.is_symlink():
        raise RuntimeError(f"Preserving redirected plugin {LOCK}")
    if removing and not LOCK.exists():
        return
    if removing and receipt.get("lock") == fingerprint(LOCK):
        return
    with tempfile.TemporaryDirectory() as tmp:
        candidate = Path(tmp) / "aurelorn.lock"
        run(EXTRAS / "lock/install", "--build", candidate)
        if LOCK.exists() and fingerprint(candidate) != fingerprint(LOCK):
            raise RuntimeError(f"Preserving a different lock plugin in {LOCK}")


def remove_lock():
    if enabled("aurelorn.lock"):
        require_unlocked()
        run("omarchy", "plugin", "disable", "aurelorn.lock")
    for _ in range(30):
        if enabled("omarchy.lock") and not enabled("aurelorn.lock"):
            require_unlocked()
            break
        time.sleep(.2)
    else:
        raise RuntimeError("Could not verify the original lock service. Keeping the lock plugin.")
    if LOCK.exists():
        shutil.rmtree(LOCK)
        run("omarchy-shell", "shell", "rescanPlugins")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_files(receipt):
    for path, source in FILES.items():
        if not os.path.lexists(path):
            continue
        if path.is_file() and not path.is_symlink():
            if digest(path) in (digest(source), receipt.get("files", {}).get(path.name)):
                continue
            # Hooks from the earlier manual instructions had no removal flag.
            if path.parent == HOOKS and path.read_bytes() == source.read_bytes().replace(
                    b"$1 == --remove || ", b""):
                continue
        raise RuntimeError(f"Preserving a different file at {path}")
    profile = HOME / ".config/fastfetch/config.jsonc"
    saved = profile.with_name(".pre-aurelorn.jsonc")
    managed = profile.is_symlink() and profile.readlink() == PROFILE / profile.name
    if os.path.lexists(saved) and not managed:
        raise RuntimeError(f"Preserving the current Fastfetch profile and its earlier backup at {saved}")


def install_files():
    for path, source in FILES.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
            new = Path(tmp) / path.name
            shutil.copy2(source, new)
            new.chmod(0o755 if path.parent == HOOKS else 0o644)
            new.replace(path)
    for hook in (SHIBUMI, FASTFETCH):
        run("bash", hook, "aurelorn")


def remove_files(paths):
    # A hook may have been removed first or skipped by an earlier theme switch.
    for hook in (FASTFETCH, SHIBUMI):
        if hook in paths:
            run("bash", FILES[hook], "--remove")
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
    for path in (RECEIPT, PROFILE, CONFIG / "aurelorn", DATA / "aurelorn"):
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
    return dict(target=str(SHELL.resolve()), bar="bar" in config, layout="layout" in bar,
                sections=list(bar.get("layout", {})), plugins="plugins" in config)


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
    if config != json.loads(raw):
        save(config, path, raw)


def preserve_theme():
    backups = STATE / "backups"
    backups.mkdir(parents=True, exist_ok=True)
    dest = Path(tempfile.mkdtemp(dir=backups, prefix="aurelorn-local.")) / "theme"
    shutil.move(THEME, dest)
    print(f"Preserved the local checkout at {dest}")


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


def prepare_theme(receipt):
    if THEME.resolve() == ROOT:
        return
    # A developer running ./install from another checkout keeps that checkout.
    # Only the distribution files are copied. Never include design/ or Git data.
    legacy = THEME.exists() and receipt.get("copy") != fingerprint(THEME)
    THEME.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=THEME.parent, prefix=".aurelorn-") as tmp:
        new = Path(tmp) / "theme"
        new.mkdir()
        for part in ("assets", "backgrounds", "notifications", "extras"):
            shutil.copytree(ROOT / part, new / part, ignore=shutil.ignore_patterns("__pycache__"))
        for pattern in ("*.toml", "*.theme", "*.txt", "*.md", "vscode-theme.json", "preview.png", "install", "uninstall"):
            for path in ROOT.glob(pattern):
                shutil.copy2(path, new)
        receipt["copy"] = fingerprint(new)
        if legacy:
            preserve_theme()
        elif THEME.exists():
            THEME.rename(Path(tmp) / "old")
        try:
            new.rename(THEME)
        except OSError:
            if (Path(tmp) / "old").exists():
                (Path(tmp) / "old").rename(THEME)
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
    for path in (CACHE / "theme-selector/previews").glob("aurelorn.*"):
        if path.is_symlink() and path.readlink().is_relative_to(THEME):
            path.unlink()
    (STATE / "theme-backgrounds/aurelorn").unlink(missing_ok=True)


def install(receipt):
    before = current()
    receipt.setdefault("shell", shell_layout())
    receipt.setdefault("directories", [str(p) for p in DIRECTORIES if not os.path.lexists(p)])
    if before and before != "aurelorn" and not receipt.get("previous"):
        receipt["previous"] = before
    prepare_theme(receipt)
    created = [p for p in FILES if not p.exists()]
    added = []
    had_lock = LOCK.exists()
    save(receipt)
    try:
        select("aurelorn")
        for name, location in PACKAGES.items():
            if not location.exists():
                added.append(name)
            package(name)
        install_files()
        run(EXTRAS / "lock/install")
        receipt.update(lock=fingerprint(LOCK), files={p.name: digest(p) for p in FILES})
        save(receipt)
    except BaseException:
        print("Setup failed. Restoring the previous theme and removing new integrations.", file=sys.stderr)
        if current() == "aurelorn" and before != "aurelorn":
            select(previous({"previous": before}))
        if not had_lock and LOCK.exists():
            remove_lock()
        remove_files(created)
        for name in reversed(added):
            package(name, "--remove")
        restore_layout(receipt["shell"])
        raise
    print("Aurelorn installed. Reopen terminals and applications to load their settings.")


def uninstall(receipt):
    if current() == "aurelorn":
        select(previous(receipt))
    if current() == "aurelorn" or not current():
        raise RuntimeError("Switch to another theme before removing Aurelorn.")
    remove_lock()
    remove_files(FILES)
    for name in reversed(PACKAGES):
        package(name, "--remove")
    restore_layout(receipt.get("shell"))
    remove_theme(receipt)
    for part in ("identity", "shibumi", "fastfetch", "terminal"):
        path = STATE / f".aurelorn-{part}.lock"
        if path.is_file() and not path.is_symlink() and path.stat().st_size == 0:
            path.unlink()
    for path in DIRECTORIES:
        if (str(path) in receipt.get("directories", []) and not path.is_symlink()
                and path.is_dir() and not any(path.iterdir())):
            path.rmdir()
    RECEIPT.unlink(missing_ok=True)
    print("Aurelorn removed. Reopen terminals and applications to load your restored settings.")


@contextmanager
def setup_lock():
    # Lock the directory inode so uninstall leaves no lock file behind.
    fd = os.open(STATE, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield
    finally:
        os.close(fd)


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
                print("Aurelorn is already removed.")
                return
            raise RuntimeError("No complete installation found. Run uninstall from the installed theme.")
        check_theme(receipt, removing)
        check_files(receipt)
        check_lock(receipt, removing)
        for name in PACKAGES:
            package(name, "--check", *(["--remove"] if removing else []))
        backups = STATE / "backups"
        if not removing:
            receipt.setdefault("created_backups", not os.path.lexists(backups))
        backups.mkdir(parents=True, exist_ok=True)
        backup = Path(tempfile.mkdtemp(dir=backups, prefix="aurelorn-setup."))
        os.environ["AURELORN_BACKUP_DIR"] = str(backup)
        try:
            (uninstall if removing else install)(receipt)
        except BaseException:
            print(f"Check the recovery files in {backup} before retrying.", file=sys.stderr)
            raise
        else:
            shutil.rmtree(backup)
            if removing and receipt.get("created_backups") and not backups.is_symlink() and not any(backups.iterdir()):
                backups.rmdir()


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Aurelorn: {exc}")
