"""Reversible color and sidebar overrides for Herdr's commented config.toml."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import tomllib


def fields(text):
    """Index ordinary [section] and key assignments, keeping their exact source."""
    lines = text.splitlines(keepends=True)
    sections, entries = {}, {}
    section = ""
    i = 0
    while i < len(lines):
        start = i
        line = lines[i]
        i += 1
        header = re.match(r"^\s*\[([\w.\-]+)\]\s*(?:#.*)?$", line)
        if header:
            section = header[1]
            sections[section] = i
        elif line.lstrip().startswith("["):
            section = None
        elif match := re.match(r"^\s*([\w-]+)\s*=", line):
            # Sidebar rows and custom key lists can span several lines.
            while i < len(lines):
                try:
                    tomllib.loads("".join(lines[start:i]))
                    break
                except tomllib.TOMLDecodeError:
                    i += 1
            entries[section, match[1]] = (start, i)
    return lines, sections, entries


def lookup(data, section):
    for part in section.split("."):
        data = data.setdefault(part, {})
    return data


def apply(text, style, skip=()):
    expected = tomllib.loads(text)
    values = tomllib.loads(style)
    template, _, keys = fields(style)
    lines, sections, entries = fields(text)
    undo = {"changes": [], "sections": [], "newline": text.endswith("\n")}
    if lines and not undo["newline"]:
        lines[-1] += "\n"

    inserts = {}
    for (table, name), (start, end) in keys.items():
        group = lookup(expected, table)
        val = lookup(values, table)[name]
        if (table, name) in skip or group.get(name) == val:
            continue
        group[name] = val
        new = "".join(template[start:end])
        original = None
        if (table, name) in entries:
            a, b = entries[table, name]
            original = "".join(lines[a:b])
            lines[a:b] = [new] + [""] * (b - a - 1)
        else:
            inserts.setdefault(table, []).append(new)
        undo["changes"].append([table, name, original, new])

    for table, additions in inserts.items():
        if table in sections:
            lines[sections[table] - 1] += "".join(additions)
        else:
            lines.extend([f"[{table}]\n", *additions])
            undo["sections"].append(table)
    result = "".join(lines) if undo["changes"] else text
    if tomllib.loads(result) != expected:
        raise ValueError("Unable to safely merge Herdr settings")
    return result, undo


def restore(text, undo):
    """Leave keys edited by the user since activation untouched."""
    lines, sections, entries = fields(text)
    changed = set()
    for table, key, old, ours in undo["changes"]:
        a, b = entries.get((table, key), (0, 0))
        if "".join(lines[a:b]) != ours:
            changed.add((table, key))
            continue
        lines[a:b] = [old or ""] + [""] * (b - a - 1)
    for table in reversed(undo["sections"]):
        if table not in sections:
            continue
        i = sections[table]
        end = min((x - 1 for x in sections.values() if x > i), default=len(lines))
        if lines[i - 1] == f"[{table}]\n" and not any(lines[i:end]):
            lines[i - 1] = ""
    result = "".join(lines)
    if undo["changes"] and not undo["newline"]:
        result = result.removesuffix("\n")
    tomllib.loads(result)
    return result, changed


def check(text):
    with tempfile.TemporaryDirectory(prefix="aurelorn-herdr-") as temp:
        candidate = Path(temp) / "config.toml"
        candidate.write_text(text)
        subprocess.run(["herdr", "config", "check"], check=True, timeout=10,
                       env=dict(os.environ, HERDR_CONFIG_PATH=str(candidate)),
                       stdout=subprocess.DEVNULL)


def sync(config, saved, style, write):
    if not saved.exists() and (not style or not config.is_file() or not shutil.which("herdr")):
        return
    if not config.is_file():
        raise FileNotFoundError(config)
    config = config.resolve()
    raw = config.read_text()
    state = json.loads(saved.read_text()) if saved.exists() else {}
    if state and state["path"] != str(config):
        raise ValueError("Herdr config path changed during activation")
    if state and style == state["style"]:
        return
    base, edits = restore(raw, state) if state else (raw, set())
    result = base
    if style:
        result, undo = apply(base, style, edits)
        undo.update(path=str(config), style=style)
    if result != raw:
        if shutil.which("herdr"):
            check(result)
        if config.read_text() != raw:
            raise RuntimeError("Herdr config changed during activation")
    if style:
        write(saved, json.dumps(undo))
    if result != raw:
        try:
            write(config, result)
        except OSError:
            if state:
                write(saved, json.dumps(state))
            else:
                saved.unlink(missing_ok=True)
            raise
    if not style:
        saved.unlink(missing_ok=True)
    if result != raw and shutil.which("herdr") and shutil.which("omarchy-restart-herdr"):
        subprocess.run(["omarchy-restart-herdr"], check=True, timeout=15)
