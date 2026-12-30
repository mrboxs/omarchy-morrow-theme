#!/usr/bin/env python3
"""Build Moonwatch profiles without editing the user's Starship configuration."""
import copy
import json
import os
import sys
import tempfile
import tomllib
from pathlib import Path

GOLD = "#C5A167"
GREEN = "#97B47E"
BRIGHT_GREEN = "#BAD49C"
RED = "#F19887"
SAGE = "#96ADA0"
YELLOW = "#DDBD70"
IVORY = "#E0DBCB"
TEAL = "#527773"
CYAN = "#72B4A8"
RUNTIMES = {
    "bun": (" ", "#BECBBC"),
    "golang": (" ", CYAN),
    "java": (" ", SAGE),
    "lua": (" ", "#80A6C0"),
    "nodejs": (" ", GREEN),
    "python": (" ", YELLOW),
    "ruby": (" ", RED),
    "rust": ("󱘗 ", "#E7A064"),
}
PROFILES = ("starship.toml", "starship-compact.toml", "starship-ascii.toml")


def profile(source, compact=False, ascii_only=False):
    """Retain enabled modules, private custom commands, palettes and font symbols."""
    config = copy.deepcopy(source)
    # $all keeps personal modules on the left. Starship sizes the rule to
    # the remaining space on the first line, including in narrow panes.
    moon = "" if ascii_only else f"[ ]({YELLOW})"
    diamond = "* " if ascii_only else ("◆ " if compact else " ◆ ")
    config["format"] = (
        moon + "$directory$git_branch$git_commit$git_state$git_status$all"
        f"$fill[{diamond}]({GOLD})$cmd_duration$time$status$character"
    )
    config.setdefault("add_newline", True)
    config.setdefault("command_timeout", 500)
    config.setdefault("fill", {}).update(disabled=False, symbol="-" if ascii_only else "─", style=TEAL)
    config.setdefault("time", {}).update(disabled=False, format="[$time]($style) ",
                                         style=YELLOW, time_format="%H:%M")
    directory = config.setdefault("directory", {})
    directory.setdefault("read_only", " 󰌾")
    directory.update(
        format="[$path]($style)[$read_only]($read_only_style) ",
        style="bold " + IVORY, read_only_style=RED,
        truncation_length=1 if compact else 2, truncate_to_repo=False,
        truncation_symbol="" if compact else "…/",
    )
    branch = config.setdefault("git_branch", {})
    branch.setdefault("symbol", " ")
    # Budget for a personal label such as "branch " in place of the two-cell icon.
    extra = max(0, len(branch["symbol"]) - 2)
    branch.update(
        format="[$symbol$branch(:$remote_branch)]($style) ", style=CYAN,
        truncation_length=max(5, (6 if compact else 16) - extra),
        truncation_symbol="." if ascii_only else "…",
    )
    commit = "$hash" if ascii_only else " $hash"
    config.setdefault("git_commit", {}).setdefault("format", f"[{commit}]({SAGE}) ")
    config.setdefault("git_state", {}).setdefault("format", f"[$state( $progress_current/$progress_total)]({RED}) ")
    git = config.setdefault("git_status", {})
    git.update(
        format="([$staged$modified$untracked$deleted$conflicted$stashed"
               "$renamed$typechanged$ahead_behind]($style))",
        style=YELLOW, staged=f"[+$count]({BRIGHT_GREEN}) ", modified=f"[~$count]({YELLOW}) ",
        untracked=f"[?$count]({SAGE}) ", deleted=f"[−$count]({RED}) ",
        conflicted=f"[!$count](bold {RED}) ", stashed=f"[≡$count]({SAGE}) ",
        renamed=f"[»$count]({CYAN}) ", typechanged="t$count ",
        ahead="↑$count ", behind="↓$count ", diverged="↑$ahead_count ↓$behind_count ",
    )
    # Leave custom formats intact. Trim the stock "via"/"is" prefixes so there
    # is room for the result even in a repo with several active runtimes.
    for module, (symbol, color) in RUNTIMES.items():
        options = config.setdefault(module, {})
        options.setdefault("symbol", symbol)
        options.setdefault("style", color)
        suffix = "($virtualenv )" if module == "python" else ""
        options.setdefault("format", "[$symbol($version )" + suffix + "]($style)")
        options.setdefault("version_format", "${major}" if compact else "${major}.${minor}")
    package = config.setdefault("package", {})
    package.setdefault("format", "[$symbol$version]($style) ")
    package.setdefault("symbol", "󰏗 ")
    package.setdefault("style", SAGE)
    package.setdefault("version_format", "${raw}")
    duration = config.setdefault("cmd_duration", {})
    duration.setdefault("min_time", 2000)
    duration.update(format="[$duration]($style) " + ("" if compact else f"[· ]({TEAL})"), style=SAGE)
    config.setdefault("status", {}).update(
        disabled=False, format="[$symbol$status]($style) ", style="bold " + RED,
        symbol="x " if ascii_only else "× ", success_symbol="",
    )
    # Put the break in character, so success is a green check, without a trailing 0.
    config.setdefault("line_break", {})["disabled"] = True
    prompt = ">" if ascii_only else "◈"
    check = "ok" if ascii_only else "✓"
    back = "<" if ascii_only else "❮"
    config.setdefault("character", {}).update(
        disabled=False, format="$symbol ",
        success_symbol=f"[{check}]({GREEN})\n[{prompt}]({YELLOW})",
        error_symbol=f"\n[{prompt}]({RED})",
        vimcmd_symbol=f"\n[{back}]({YELLOW})",
        vimcmd_visual_symbol=f"\n[{back} V]({CYAN})",
        vimcmd_replace_symbol=f"\n[{back} R](#D9ADCA)",
        vimcmd_replace_one_symbol=f"\n[{back} r](#D9ADCA)",
    )
    if ascii_only:
        directory["read_only"] = " ro"
        branch["symbol"] = ""
        git.update(deleted=f"[-$count]({RED}) ", stashed=f"[=$count]({SAGE}) ",
                   renamed=f"[r$count]({CYAN}) ", ahead="^$count ", behind="v$count ",
                   diverged="^$ahead_count v$behind_count ")
        for module in (*RUNTIMES, "package"):
            if not config[module]["symbol"].isascii():
                config[module]["symbol"] = module + " "
    return config


def literal(value):
    """Inline TOML preserves dotted names, nested palettes and arrays of tables."""
    if isinstance(value, dict):
        return "{ " + ", ".join(f"{literal(k)} = {literal(v)}" for k, v in value.items()) + " }"
    if isinstance(value, list):
        return "[" + ", ".join(map(literal, value)) + "]"
    if isinstance(value, (str, bool)):
        return json.dumps(value, ensure_ascii=False).replace("\x7f", "\\u007f")
    return str(value)


def generate(directory):
    directory = directory.resolve()
    default = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "starship.toml"
    inherited = os.environ.get("MORROW_BASE_STARSHIP", os.environ.get("STARSHIP_CONFIG"))
    source = Path(inherited or default).expanduser()
    # A switch launched from Aurelorn inherits its generated prompt until
    # the next precmd. Keep using the original Starship source in that case.
    data = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
    if source.parent == data / "aurelorn/terminal" and source.name in PROFILES:
        source = Path(os.environ.get("AURELORN_BASE_STARSHIP") or default).expanduser()
    # A theme switch may be triggered from a shell already using one of our profiles.
    if source.resolve() in (directory / name for name in PROFILES):
        source = default
    original = tomllib.loads(source.read_text()) if source.is_file() else {}
    for name in PROFILES:
        cfg = profile(original, compact=name != PROFILES[0], ascii_only=name == PROFILES[2])
        result = "".join(f"{literal(key)} = {literal(v)}\n" for key, v in cfg.items())
        tomllib.loads(result)
        with tempfile.NamedTemporaryFile(mode="w", dir=directory, delete=False) as tmp:
            tmp.write(result)
        os.replace(tmp.name, directory / name)


if __name__ == "__main__":
    generate(Path(sys.argv[1]))
