#!/usr/bin/env python3
"""Build the paired Aurelorn cursor themes from the approved, pixel-fitted PNGs."""

import argparse
import json
import math
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

from PIL import Image


ASSETS = Path(__file__).resolve().parents[3] / "assets/cursors"
SIZES = (24, 32, 48)
# The first name is canonical. Qt uses bitmap IDs as a last resort after
# trying named cursors. Shared X11 names (hand1, fleur, sb_*) follow Adwaita.
SHAPES = {
    "Default": "left_ptr default arrow top_left_arrow right_ptr left_arrow",
    # Qt Wayland sends the north-only shape for UpArrowCursor.
    "Up Arrow": "up_arrow n-resize top_side center_ptr sb_up_arrow based_arrow_up",
    "Context Menu": "context-menu",
    "Pointer": "pointer hand hand2 pointing_hand e29285e634086352946a0e7090d73106",
    "Text": "text xterm ibeam",
    "Vertical Text": "vertical-text",
    "Crosshair": "crosshair cross cross_reverse tcross diamond_cross iron_cross target",
    "Cell": "cell plus",
    "Zoom In": "zoom-in",
    "Zoom Out": "zoom-out",
    "Move": "move fleur size_all all-resize dnd-move drag-move 4498f0e0c1937ffe01fd06f973665830",
    "All Scroll": "all-scroll",
    "Grab": ("grab openhand open_hand hand1 9141b49c8149039304290b508d208c40 "
             "5aca4d189052212118709018842178c0 9d800788f1b08800ae810202380a0822"),
    "Grabbing": "grabbing closedhand closed_hand 208530c400c041818281048008011002",
    "Resize V": ("ns-resize s-resize bottom_side sb_v_double_arrow "
                 "v_double_arrow size_ver 00008160000006810000408080010102"),
    "Resize H": ("ew-resize e-resize w-resize left_side right_side sb_h_double_arrow "
                 "h_double_arrow size_hor 028006030e0e7ebffc7f7070c0600140"),
    # Qt's BDiag is NE/SW, while X11 calls that same direction fd_double_arrow.
    "Resize NE": ("nesw-resize ne-resize sw-resize top_right_corner bottom_left_corner "
                  "ur_angle ll_angle fd_double_arrow size_bdiag "
                  "50585d75b494802d0151028115016902 fcf1c3c7cd4491d801f1e1c78f100000"),
    "Resize NW": ("nwse-resize nw-resize se-resize top_left_corner bottom_right_corner "
                  "ul_angle lr_angle bd_double_arrow size_fdiag "
                  "38c5dff7c7b8962045400281044508d2 c7088f0f3e6c8088236ef8e1e3e70000"),
    "Col Split": "col-resize split_h 043a9f68147c53184671403ffa811cc5 14fef782d02440884392942c11205230",
    "Row Split": "row-resize split_v 2870a09082c103050810ffdffffe0204 c07385c7190e701020ff7ffffd08103c",
    "Help": "help question_arrow whats_this 5c6cd98b3f3ebcb1f9c7f1c204630408 d9ce0ab605698f320427677b458ad60b",
    "DND Ask": "dnd-ask drag-ask",
    "Copy": "copy dnd-copy drag-copy 1081e37283d90000800003c07f3ef6bf",
    "Alias": "alias dnd-link drag-link link",
    "Hourglass": "wait watch clock 0426c94ea35c87780ff01dc239897213",
    "Progress": ("progress left_ptr_watch busy half-busy 3ecb610c1bf2410f44200f48c40d3599 "
                 "00000000000000020006000e7e9ffc3f 08e8e1c95fe2fc01f976f1e063a24ccd"),
    "Forbidden": "not-allowed forbidden crossed_circle circle X_cursor 03b6e0fcb3499374a867c041f52298f0",
    "No Drop": "no-drop dnd-none",
}


def artwork():
    hotspots = json.loads((ASSETS / "hotspots.json").read_text())
    if hotspots.keys() != SHAPES.keys():
        raise ValueError("Cursor shapes and hotspots disagree")
    return {
        name: {"hot": hotspots[name], "png": aliases.split()[0] + ".png"}
        for name, aliases in SHAPES.items()
    }


def rotate(image, angle):
    # The pivot is the centre of the hotspot pixel, half a pixel off canvas centre.
    # Reserve a transparent pixel around the rotating corners.
    size = image.width
    pivot = size / 2 + 0.5
    c, s = math.cos(angle), math.sin(angle)
    scale = 1 + 0.26 * math.sqrt(abs(s))
    c, s = c * scale, s * scale
    inset = pivot - 1
    inner = image.transform(
        (size - 2, size - 2), Image.Transform.AFFINE,
        (c, s, pivot - inset * (c + s), -s, c, pivot - inset * (c - s)),
        Image.Resampling.BICUBIC,
    )
    frame = Image.new("RGBA", image.size)
    frame.paste(inner, (1, 1))
    return frame


def frames(shape, data, static):
    for size in SIZES:
        image = Image.open(ASSETS / str(size) / data["png"], formats=("PNG",))
        if image.size != (size, size) or image.mode != "RGBA":
            raise ValueError(f"Invalid {size}px raster for {shape}")
        image.load()
        if static or shape != "Hourglass":
            yield image, 0
            continue
        # Each half-turn lasts 520 ms between 2080 ms holds.
        for half in (0, 1):
            yield rotate(image, math.pi) if half else image, 2080
            for i in range(26):
                t = (i + 0.5) / 26
                angle = math.pi * (half + t * t * (3 - 2 * t))
                yield rotate(image, angle), 20


def xcursor(target, images, hotspots):
    # Xcursor v1 stores little-endian offsets followed by premultiplied ARGB.
    table, chunks = bytearray(), bytearray()
    start = 16 + 12 * len(images)
    image_type = 0xFFFD0002
    for image, delay in images:
        n = image.width
        table += pack("<3I", image_type, n, start + len(chunks))
        chunks += pack("<9I", 36, image_type, n, 1, n, n, *hotspots[str(n)], delay)
        chunks += image.convert("RGBa").tobytes("raw", "BGRa")
    target.write_bytes(pack("<4s3I", b"Xcur", 16, 0x10000, len(images)) + table + chunks)


def fraction(hotspots, axis):
    # Hyprcursor rounds a single fraction per axis at all sizes. Intersect the
    # rounding intervals so every size selects its exact approved pixel.
    points = [(hotspots[str(n)][axis], n) for n in SIZES]
    lo = max((p - 0.5) / n for p, n in points)
    hi = min((p + 0.5) / n for p, n in points)
    if lo >= hi:
        raise ValueError(f"Incompatible hotspots: {hotspots}")
    return (lo + hi) / 2


def hyprcursor(target, images, hotspots, aliases):
    # An HLC is a zip archive of PNG frames and a Hyprlang metadata file.
    meta = ["resize_algorithm = bilinear", "nominal_size = 1",
            f"hotspot_x = {fraction(hotspots, 0)}", f"hotspot_y = {fraction(hotspots, 1)}"]
    meta.extend(f"define_override = {name}" for name in aliases)
    with ZipFile(target, "x") as archive:
        for i, (image, delay) in enumerate(images):
            name = f"{i:03d}.png"
            with archive.open(ZipInfo(name), "w") as frame:
                image.save(frame, format="PNG")
            meta.append(f"define_size = {image.width},{name}" + (f",{delay}" if delay else ""))
        archive.writestr(ZipInfo("meta.hl"), "\n".join(meta) + "\n")


def build(directory, static):
    xdir, hdir = directory / "cursors", directory / "hyprcursors"
    xdir.mkdir()
    hdir.mkdir()
    (directory / "index.theme").write_text("[Icon Theme]\nName=Aurelorn\nInherits=Adwaita\n")
    (directory / "manifest.hl").write_text(
        "name = Aurelorn\ndescription = Forest & Antique Gold\nversion = 1.0\ncursors_directory = hyprcursors\n"
    )
    for shape, data in artwork().items():
        primary, *aliases = SHAPES[shape].split()
        aliases += [name.replace("-", "_") for name in [primary, *aliases] if "-" in name]
        images = list(frames(shape, data, static))
        xcursor(xdir / primary, images, data["hot"])
        for alias in aliases:
            (xdir / alias).symlink_to(primary)
        hyprcursor(hdir / f"{primary}.hlc", images, data["hot"], aliases)

    # Qt BlankCursor intentionally has no visible pixels, including at HiDPI.
    blank = [(Image.new("RGBA", (n, n)), 0) for n in SIZES]
    origin = {str(n): (0, 0) for n in SIZES}
    xcursor(xdir / "blank", blank, origin)
    hyprcursor(hdir / "blank.hlc", blank, origin, [])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="Parent directory for the new Aurelorn theme")
    parser.add_argument("--static", action="store_true", help="Keep the hourglass upright")
    args = parser.parse_args()
    args.destination.mkdir(parents=True, exist_ok=True)
    target = args.destination / "Aurelorn"
    if target.exists() or target.is_symlink():
        parser.error(f"Destination already exists: {target}")
    with TemporaryDirectory(dir=args.destination) as tmp:
        output = Path(tmp) / "Aurelorn"
        output.mkdir()
        build(output, args.static)
        output.rename(target)
