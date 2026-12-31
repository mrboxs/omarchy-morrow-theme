"""Apply the Luna Lace palette only to matching fields in Omarchy's scheme."""
from pathlib import Path


def fields(text):
    section = ""
    for index, line in enumerate(text.splitlines(keepends=True)):
        row = line.strip()
        if row.startswith("["):
            section = row
        name, sep, value = row.partition("=")
        if sep and (section.startswith("[Colors:") or (section, name) == ("[General]", "Name")):
            yield index, (section, name.strip()), value.strip()


def values(text):
    return {key: value for _, key, value in fields(text)}


LACE = values(Path(__file__).with_name("qtengine.colors").read_text())


def replace(text, palette, expected=None):
    lines = text.splitlines(keepends=True)
    for index, key, value in fields(text):
        if value and key in palette and (expected is None or expected.get(key) == value):
            name, sep, current = lines[index].partition("=")
            lines[index] = name + sep + current.replace(value, palette[key], 1)
    return "".join(lines)


def render(text):
    return replace(text, LACE)


def restore(text, original, applied=None):
    # Pre-Luna Lace journals only stored the base, with two green selection groups.
    if applied is None:
        old = dict(zip(("BackgroundNormal", "BackgroundAlternate", "ForegroundNormal",
                        "ForegroundInactive", "ForegroundActive", "ForegroundLink",
                        "ForegroundVisited", "ForegroundNegative", "ForegroundNeutral",
                        "ForegroundPositive"),
                       ("45,72,66", "25,39,37", "244,235,214", "190,203,188", "244,235,214",
                        "163,201,221", "217,173,202", "241,152,135", "241,216,148", "186,212,156")))
        expected = {(group, name): rgb for group in ("[Colors:Selection]", "[Colors:Selection][Inactive]")
                    for name, rgb in old.items()}
    else:
        expected = values(applied)
    return replace(text, values(original), expected)
