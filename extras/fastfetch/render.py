#!/usr/bin/env python3
"""The Winged Oath for Fastfetch and The Third Turn for Omarchy About."""

import base64
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tomllib
import unicodedata

HOME = Path.home()
CONFIG = Path(os.getenv("XDG_CONFIG_HOME") or HOME / ".config")
HERE = Path(__file__).resolve().parent
ASSETS = HERE if (HERE / "colors.toml").is_file() else HERE.parent.parent
ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
SWATCHES = ("magenta", "bright_magenta", "accent", "yellow", "red", "green", "cyan", "blue")
ICONS = {
    "PC": "", "CPU": "", "GPU": "", "Display": "󱄄", "Disk": "󰋊", "Memory": "",
    "OS": "", "Branch": "", "Channel": "", "Host": "󰟀", "Kernel": "", "Packages": "󰏖",
    "WM": "", "DE": "", "WM theme": "󰉼", "Theme": "󰸌", "Terminal": "", "Font": "",
    "OS Age": "󱦟", "Uptime": "󱫐", "Update": "󰚰",
}
PALETTE = tomllib.loads((ASSETS / "colors.toml").read_text())
PALETTE.update(line="#77648E", bronze="#B48C66", cream="#FFF0D0", feather="#A882E4")


def output(*argv, data=None, env=None):
    return subprocess.run(argv, input=data, env=env, text=True, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, timeout=8).stdout.strip()


def terminal_size():
    # Fastfetch captures the command's stdout and stderr in pipes.
    try:
        size = os.get_terminal_size(0)
        if size.columns:
            return size
    except OSError:
        pass
    return int(os.getenv("COLUMNS") or 110), int(os.getenv("LINES") or 32)


def time_modules():
    # Keep the user's install date and localized Omarchy commands private and live.
    # Standard Omarchy files are JSON with a .jsonc extension.
    commands = {}
    profile_dir = CONFIG / "fastfetch"
    original = profile_dir / ".pre-morrow.jsonc"
    if not original.exists():
        original = profile_dir / "config.jsonc"
    for path in (Path("/etc/fastfetch/config.jsonc"), original):
        try:
            profile = json.loads(path.read_text())
        except (OSError, ValueError):
            continue
        if not isinstance(profile, dict):
            continue
        for module in profile.get("modules") or []:
            if isinstance(module, dict) and module.get("type") == "command":
                for key in ("OS Age", "Uptime", "Update"):
                    if str(module.get("key", "")).endswith(key) and module.get("text"):
                        if key == "Update" and "omarchy-version-pkgs" in module["text"] and not os.access(
                                "/var/log/pacman.log", os.R_OK):
                            continue
                        commands[key] = module["text"]
    return [dict(type="command", key=k, text=commands[k])
            for k in ("OS Age", "Uptime", "Update") if k in commands]


def font_fallback():
    # The terminalfont module may be empty when nested under About.
    font = output("omarchy-font-current")
    terminal = output("omarchy-default-terminal")
    patterns = {
        "foot": ("foot/foot.ini", r"^font=.*?:size=([\d.]+)"),
        "ghostty": ("ghostty/config", r"^font-size\s*=\s*([\d.]+)"),
        "alacritty": ("alacritty/alacritty.toml", r"^size\s*=\s*([\d.]+)"),
        "kitty": ("kitty/kitty.conf", r"^font_size\s+([\d.]+)"),
    }
    if terminal in patterns:
        filename, regex = patterns[terminal]
        path = CONFIG / filename
        if path.is_file():
            match = re.search(regex, path.read_text(), re.MULTILINE)
            if match:
                font += f" ({match[1]}pt)"
    return font


def chapters():
    def command(key, text):
        return dict(type="command", key=key, text=text)

    modules = [
        dict(type="host", key="PC"),
        command("CPU", "omarchy-branding-about-cpu name"),
        command("Details", "omarchy-branding-about-cpu details"),
        dict(type="gpu", key="GPU {index}", detectionMethod="pci", format="{name}"),
        dict(type="display", key="Display", format="{width} x {height}{?refresh-rate} @ {refresh-rate} Hz{?}"),
        dict(type="disk", key="Disk", format="{size-used} / {size-total}"),
        dict(type="memory", key="Memory", format="{used} / {total}"),
        command("OS", "omarchy-version | sed 's/^/Omarchy /'"),
        command("Branch", "omarchy-version-branch"), command("Channel", "omarchy-version-channel"),
        dict(type="title", key="Host", format="{host-name}"), dict(type="kernel", key="Kernel"),
        dict(type="packages", key="Packages"),
        dict(type="wm", key="WM"), dict(type="de", key="DE"), dict(type="wmtheme", key="WM theme"),
        command("Theme", "omarchy-theme-current"),
        dict(type="terminal", key="Terminal"), dict(type="terminalfont", key="Font"),
        *time_modules(),
    ]
    # An explicit data-only config prevents the outer command module recursing.
    config = {"display": {"separator": "\t"}, "modules": modules}
    # Skip this Python process so terminal discovery sees past the outer Fastfetch.
    raw = output("fastfetch", "--config", "-", "--logo", "none", "--pipe", "true",
                 data=json.dumps(config), env={**os.environ, "FFTS_IGNORE_PARENT": "1"})
    hardware, software, times = [], [], []
    for row in ANSI.sub("", raw).splitlines():
        key, _, value = row.partition("\t")
        value = "".join(c for c in value if c.isprintable()).strip()
        if not value or not (key in ICONS or key == "Details" or re.fullmatch(r"GPU ?[0-9]*", key)):
            continue
        if key in ("OS Age", "Uptime", "Update"):
            times.append((key, value))
        elif key in ("PC", "CPU", "Details", "Display", "Memory", "Disk") or key.startswith("GPU"):
            hardware.append(("" if key == "Details" else key, value))
        else:
            software.append((key, value))
    if not any(k == "Font" for k, _ in software):
        font = font_fallback()
        if font:
            software.append(("Font", font))
    return [("I", "HARDWARE", hardware), ("II", "SOFTWARE", software),
            ("III", "TIME", times)]


def cells(text):
    return sum(0 if unicodedata.combining(c) else 2 if unicodedata.east_asian_width(c) in "FW" else 1
               for c in text)


def wrap(text, width):
    # Keep measurements such as "1.90 GHz" together.
    text = re.sub(r"(?<=\d) (?=(?:[KMGT]?i?B|[GM]?Hz|days?|hours?|minutes?)\b)", "\u00a0", text)
    line = ""
    for word in text.split(" "):
        if line and cells(line + " " + word) > width:
            yield line.replace("\u00a0", " ")
            line = ""
        for char in (" " if line else "") + word:
            if cells(line + char) > width:
                yield line.replace("\u00a0", " ")
                line = ""
            line += char
    if line:
        yield line.replace("\u00a0", " ")


def in_about():
    # About runs the user's Fastfetch profile inside a shell function. Detect
    # that specific caller, leaving the user's global branding files alone.
    pid = os.getppid()
    for _ in range(4):
        try:
            proc = Path("/proc") / str(pid)
            args = (proc / "cmdline").read_bytes().split(b"\0")
            if b"--render" in args and any(os.path.basename(arg) == b"omarchy-launch-about" for arg in args[:2]):
                return True
            if os.path.basename(args[0]) not in (b"sh", b"bash", b"fastfetch"):
                break
            pid = int((proc / "stat").read_text().rsplit(")", 1)[1].split()[1])
        except (OSError, ValueError, IndexError):
            break
    return False


def rgb(color):
    return ";".join(map(str, bytes.fromhex(PALETTE[color][1:])))


def illustration(width, about, ascii_only, paint):
    # The approved RGB plates store two square pixels per terminal cell.
    key = "turn" if about else "oath"
    plate = json.loads((HERE / "artwork.json").read_text())[key][str(width)]
    if ascii_only:
        for line in plate["ascii"]:
            row = ""
            for x, ch in enumerate(line.ljust(width)):
                gold = ch in "*+<>^" or (abs(x - width // 2) <= 1 if not about else
                                         ch in "|#" and abs(x - width // 2) <= width // 7)
                tone = "accent" if gold else "magenta" if ch == "#" else "bright_magenta"
                if not gold and ch in "='_.:-":
                    tone = "feather"
                row += paint(ch, tone) if ch != " " else ch
            yield row
        return

    raw = base64.b64decode(plate["rgb"])
    ink = bytes.fromhex(PALETTE["background"][1:])
    stride = width * 3
    for start in range(0, len(raw), 2 * stride):
        row = ""
        for i in range(start, start + stride, 3):
            top, bottom = raw[i:i + 3], raw[i + stride:i + stride + 3]
            if top == bottom == ink:
                row += " "
            else:
                fg, bg = ";".join(map(str, top)), ";".join(map(str, bottom))
                row += f"\033[38;2;{fg};48;2;{bg}m▀\033[0m"
        yield row


def meter(value):
    # Fastfetch formats the two values independently (e.g. 900 MiB / 2 GiB).
    match = re.fullmatch(r"(\d+(?:\.\d+)?)(?: ([KMGTPE]?)i?B)? / (\d+(?:\.\d+)?) ([KMGTPE]?)i?B", value)
    if not match:
        return None
    used, a, total, b = match.groups()
    if a is None:
        a = b
    if not float(total):
        return None
    scale = " KMGTPE"
    ratio = float(used) / float(total) * 1024 ** (scale.index(a or " ") - scale.index(b or " "))
    return min(10, int(ratio * 10 + .5))


def render(data, columns, height, color=True, ascii_only=False, about=False):
    def paint(text, role):
        return f"\033[38;2;{rgb(role)}m{text}\033[0m" if color and text else text

    big = columns >= 110
    art_width = 43 if big else 23 if columns >= 72 else 0
    left, gap = (3, 6) if big else (2, 3) if art_width else (1, 0)
    width = max(1, min(56, columns - left - art_width - gap - 2))
    line, diamond, star = ("-", "*", "+") if ascii_only else ("─", "◇", "◆")
    sep, fill = (": ", 9) if ascii_only else ("◇  ", 12)
    stacked = width < 27
    indent = min(2, width - 1) if stacked else 1 + fill + len(sep)
    room = width - indent

    def wordmark(size):
        name = "M  O  R  R  O  W" if big else "M O R R O W"
        a, b = ("--<>--", "--<>--") if ascii_only else ("╶──◇──", "──◇──╴") if big else ("─◇─", "─◇─")
        if len(name) + len(a + b) + 4 > size:
            return paint(name[:size].center(size), "cream")
        margin = size - len(name) - len(a + b) - 4
        return (" " * (margin // 2) + paint(a, "bronze") + paint("  " + name + "  ", "cream")
                + paint(b, "bronze") + " " * ((margin + 1) // 2))

    def rule(roman, title):
        title = f"{roman}   {title}"
        rest = width - len(title) - 10
        if rest < 0:
            return paint(title[:width].center(width), "cream")
        edge = paint(diamond, "bronze")
        return (edge + paint(line * (rest // 2), "line") + paint(f" {star}  ", "accent")
                + paint(title, "cream") + paint(f"  {star} ", "accent")
                + paint(line * ((rest + 1) // 2), "line") + edge)

    rows = []
    for numeral, title, values in data:
        values = [(k, v.strip()) for k, v in values if v and v.strip()]
        if not values:
            continue
        if rows:
            rows.append("")
        rows.append(rule(numeral, title))
        tone = {"I": "bright_magenta", "II": "magenta", "III": "bright_yellow"}[numeral]
        for label, value in values:
            icon = ICONS.get("GPU" if label.startswith("GPU") else label, " ")
            symbol = "" if ascii_only else icon + "  "
            prefix = " " * indent
            if label:
                caption = paint(symbol, "accent") + paint(label, tone)
                if stacked:
                    rows.append(caption)
                else:
                    pad = " " * (fill - cells(symbol + label))
                    prefix = " " + caption + pad + paint(sep, "bronze")
            if label in ("Disk", "Memory"):
                value = re.sub(r" ([KMGTPE]?i?B) / ([\d.]+) \1$", r" / \2 \1", value)
            if ascii_only:
                value = value.replace("×", "x").encode("ascii", "replace").decode()
            elif label == "Display":
                value = value.replace(" x ", " × ")
            for i, chunk in enumerate(wrap(value, room)):
                row = (prefix if not i else " " * indent) + paint(chunk, "accent" if label == "Theme" else "foreground")
                spare = room - cells(chunk)
                if label == "Theme" and i == 0 and spare >= 11:
                    rows.append(row + "   " + "".join(paint("*" if ascii_only else star, k) for k in SWATCHES))
                    continue
                if label in ("Disk", "Memory") and spare >= 13 and chunk == value:
                    count = meter(value)
                    if count is not None:
                        row += " " * (spare - 10)
                        row += paint(("#" if ascii_only else "━") * count, "accent" if label == "Disk" else tone)
                        row += paint(("." if ascii_only else line) * (10 - count), "line")
                rows.append(row)

    if not rows:
        rows.append(paint("No system data"[:width], "foreground"))
    tagline = "The day we left unwritten."
    if len(rows) + (1 if art_width else 3) > height:
        rows = [row for row in rows if row]
    if not art_width:
        header = [wordmark(width)]
        if about and width >= len(tagline):
            header.append(paint(tagline.center(width), "muted"))
        return "\n".join((" " * left + row).rstrip() for row in [*header, "", *rows])

    art = list(illustration(art_width, about, ascii_only or not color, paint))
    if big and len(art) + 3 < height:
        art.append(" " * art_width)
    art.append(wordmark(art_width))
    if big:
        art.append(paint(tagline.rjust((art_width + len(tagline)) // 2).ljust(art_width), "muted"))
    elif about:
        art.extend(paint(part.center(art_width), "muted") for part in ("The day we left", "unwritten."))
    count = max(len(rows), len(art))
    start = (count - len(art)) // 2
    output = []
    for i in range(count):
        logo = art[i - start] if start <= i < start + len(art) else " " * art_width
        row = rows[i] if i < len(rows) else ""
        output.append((" " * left + logo + " " * gap + row).rstrip())
    return "\n".join(output)


if __name__ == "__main__":
    plain = os.getenv("TERM") == "dumb"
    ascii_only = plain or os.getenv("MORROW_ASCII") == "1" or not sys.stdout.encoding.lower().startswith("utf")
    print(render(chapters(), *terminal_size(), color=not plain and "NO_COLOR" not in os.environ,
                 ascii_only=ascii_only, about=in_about()))
