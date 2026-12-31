#!/usr/bin/env python3
"""Build Luna Lace profiles without editing the user's Starship configuration."""
import copy
import json
import os
import sys
import tempfile
import tomllib
from pathlib import Path

LACE = tomllib.loads(Path(__file__).with_name("luna-lace.toml").read_text())
RUNTIMES = {
    "bun": "bun", "golang": "go", "java": "java", "lua": "lua", "nodejs": "node",
    "python": "py", "ruby": "rb", "rust": "rs", "package": "pkg",
}
LAYOUTS = ("starship.toml", "starship-compact.toml", "starship-ascii.toml")
PROFILES = LAYOUTS + tuple(name.replace(".toml", "-short.toml") for name in LAYOUTS)


def profile(source, compact=False, ascii_only=False):
    """Retain enabled modules, private custom commands, palettes and font symbols."""
    config = copy.deepcopy(source)
    # Keep $all in the left half for the user's other tools and custom modules.
    # Starship excludes modules already named in format and right_format.
    start = "[+- ](#786597)" if ascii_only else "[╭─ ](#786597)"
    if not compact:
        start += "[  ](#FFE2A7)"
    divider = "[* ](#FFE2A7)" if ascii_only else "[◇ ](#FFE2A7)"
    if not compact:
        divider = "[─](#786597)[◇](#FFE2A7)[─ ](#786597)"
    config["format"] = (
        start + "$directory$git_branch$git_commit$git_state$git_status$all"
        + "$fill" + divider + "$cmd_duration$time$status$character"
    )
    for key in ("command_timeout", "add_newline"):
        config.setdefault(key, LACE[key])
    for name in ("fill", "directory", "git_branch", "git_commit", "git_state", "git_status",
                 "time", "cmd_duration", "status", "line_break", "character"):
        options = config.setdefault(name, {})
        for key, value in LACE[name].items():
            if (name, key) in {("git_branch", "symbol"), ("directory", "read_only"),
                               ("cmd_duration", "min_time")}:
                options.setdefault(key, value)
            else:
                options[key] = value
    if compact:
        config["directory"].update(truncation_length=1, truncation_symbol="")
        branch = config["git_branch"]
        if "symbol" not in source.get("git_branch", {}):
            branch["symbol"] = " "
        branch["truncation_length"] = max(5, 9 - max(0, len(branch["symbol"]) - 2))
        config["cmd_duration"]["format"] = "[$duration]($style) "

    for name, label in RUNTIMES.items():
        options = config.setdefault(name, {})
        defaults = LACE.get(name, {})
        suffix = "($virtualenv )" if name == "python" else ""
        options.setdefault("format", "[$symbol($version )" + suffix + "]($style)")
        options.setdefault("version_format", "${major}" if compact else "${major}.${minor}")
        options.setdefault("symbol", defaults.get("symbol", label + " "))
        options.setdefault("style", defaults.get("style", "#DBC1FF"))
    config["character"].update(vimcmd_replace_symbol="\n[R](#A3E6EE)",
                               vimcmd_replace_one_symbol="\n[r](#A3E6EE)")
    if ascii_only:
        config["fill"]["symbol"] = "-"
        config["directory"]["read_only"] = " ro"
        config["git_branch"].update(symbol="", truncation_symbol=".")
        config["git_status"].update(stashed="[=$count ](#B2A8C0)", ahead="^$count ",
                                    behind="v$count ", diverged="^$ahead_count v$behind_count ")
        config["status"]["symbol"] = "x "
        config["character"].update(
            success_symbol="[ok](#B7E5BD)\n[+-](#786597)[>](#FFE2A7)",
            error_symbol="\n[+-](#786597)[>](#EF8D9F)", vimcmd_symbol="\n[<](#A3E6EE)",
        )
        for name, options in config.items():
            if not isinstance(options, dict) or name in ("custom", "palettes", "env_var"):
                continue
            for key, value in options.items():
                if key.endswith("symbol") and isinstance(value, str) and not value.isascii():
                    options[key] = RUNTIMES.get(name, name) + " "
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
        layout = name.replace("-short.toml", ".toml")
        cfg = profile(original, compact=layout != LAYOUTS[0], ascii_only=layout == LAYOUTS[2])
        if layout != name:
            # Starship truncates by component count. Zsh can also cap the
            # last component by width, without running a command per prompt.
            cfg["directory"]["disabled"] = True
            if layout != LAYOUTS[0]:
                cfg["git_branch"]["truncation_length"] = 5
            cfg["format"] = cfg["format"].replace("$directory", "${env_var.MORROW_SHORT_PATH}")
            cfg.setdefault("env_var", {})["MORROW_SHORT_PATH"] = {
                "format": "[$env_value]($style) ", "style": LACE["directory"]["style"],
            }
        result = "".join(f"{literal(key)} = {literal(v)}\n" for key, v in cfg.items())
        tomllib.loads(result)
        with tempfile.NamedTemporaryFile(mode="w", dir=directory, delete=False) as tmp:
            tmp.write(result)
        os.replace(tmp.name, directory / name)


if __name__ == "__main__":
    generate(Path(sys.argv[1]))
