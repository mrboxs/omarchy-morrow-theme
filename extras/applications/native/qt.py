"""Adapt the selection groups of Omarchy's generated qtengine.colors in place."""

# KColorScheme reads the inactive subgroup separately. Disabled controls keep
# the effects defined by the installed theme. DecorationFocus remains gold.
GROUPS = ("[Colors:Selection]", "[Colors:Selection][Inactive]")
VALUES = {
    "BackgroundNormal": "45,72,66",
    "BackgroundAlternate": "25,39,37",
    "ForegroundNormal": "244,235,214",
    "ForegroundInactive": "190,203,188",
    "ForegroundActive": "244,235,214",
    "ForegroundLink": "163,201,221",
    "ForegroundVisited": "217,173,202",
    "ForegroundNegative": "241,152,135",
    "ForegroundNeutral": "241,216,148",
    "ForegroundPositive": "186,212,156",
}


def _fields(text):
    """Index only the exact keys we own and preserve comments and layout."""
    group = None
    for index, line in enumerate(text.splitlines(keepends=True)):
        row = line.strip()
        if row.startswith("["):
            group = row
        if group not in GROUPS:
            continue
        name, sep, value = row.partition("=")
        if sep and name.strip() in VALUES:
            yield index, (group, name.strip()), value.strip()


def render(text: str) -> str:
    lines = text.splitlines(keepends=True)
    for index, (_, key), value in _fields(text):
        if value:
            lines[index] = lines[index].replace(value, VALUES[key], 1)
    return "".join(lines)


def restore(text: str, original: str) -> str:
    """Undo the overlay without rolling back later edits to the color scheme."""
    previous = {field: value for _, field, value in _fields(original)}
    lines = text.splitlines(keepends=True)
    for index, field, value in _fields(text):
        if value == VALUES[field[1]] and field in previous:
            lines[index] = lines[index].replace(value, previous[field], 1)
    return "".join(lines)
