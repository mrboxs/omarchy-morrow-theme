#!/usr/bin/env python3
"""Build the paired Morrow cursor themes from the approved, pixel-fitted PNGs."""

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
CURSOR_MAP = json.loads((ASSETS / "cursor-map.json").read_text())
BUSY_FRAMES = 16
BUSY_DELAY = 100


def artwork():
    hotspots = json.loads((ASSETS / "hotspots.json").read_text())
    if {entry["slot"] for entry in CURSOR_MAP.values()} != hotspots.keys():
        raise ValueError("Cursor shapes and hotspots disagree")
    return {
        entry["label"]: {"hot": hotspots[entry["slot"]], "primary": primary, "aliases": entry["aliases"]}
        for primary, entry in CURSOR_MAP.items()
    }


def busy_frame(image, step):
    # Light travels out across the violet wings. Never resample the outline,
    # change coverage, or move the pointer's center. Frame zero is the master.
    if step == 0:
        return image
    frame = image.copy()
    for y in range(image.height):
        for x in range(image.width):
            r, g, b, a = image.getpixel((x, y))
            if b <= r or b < 100 or not a:
                continue
            distance = abs((2 * x + 1) / image.width - 1)
            wing = min(1, max(0, (distance - 0.21) / 0.39))
            phase = (step / BUSY_FRAMES - 0.4 * wing) / 0.6
            if 0 < phase < 1:
                glow = 0.85 * math.sin(math.pi * phase) ** 2
                rgb = (round(v + (end - v) * glow) for v, end in zip((r, g, b), (255, 226, 167)))
                frame.putpixel((x, y), (*rgb, a))
    return frame


def frames(shape, data, static):
    for size in SIZES:
        with Image.open(ASSETS / str(size) / (data["primary"] + ".png"), formats=("PNG",)) as image:
            if image.size != (size, size) or image.mode != "RGBA":
                raise ValueError(f"Invalid {size}px raster for {shape}")
            image.load()
            if static or data["primary"] != "wait":
                yield image, 0
            else:
                for step in range(BUSY_FRAMES):
                    yield busy_frame(image, step), BUSY_DELAY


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
    (directory / "index.theme").write_text("[Icon Theme]\nName=Morrow\nInherits=Adwaita\n")
    (directory / "manifest.hl").write_text(
        "name = Morrow\ndescription = The Third Turn and Luna Wing\nversion = 1.0\ncursors_directory = hyprcursors\n"
    )
    for shape, data in artwork().items():
        primary, aliases = data["primary"], data["aliases"]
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
    parser.add_argument("destination", type=Path, help="Parent directory for the new Morrow theme")
    parser.add_argument("--static", action="store_true", help="Keep Luna Wing still")
    args = parser.parse_args()
    args.destination.mkdir(parents=True, exist_ok=True)
    target = args.destination / "Morrow"
    if target.exists() or target.is_symlink():
        parser.error(f"Destination already exists: {target}")
    with TemporaryDirectory(dir=args.destination) as tmp:
        output = Path(tmp) / "Morrow"
        output.mkdir()
        build(output, args.static)
        output.rename(target)
