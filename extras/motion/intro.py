"""Render One Shadow with Borrowed Light from the shipped PhotoCraft plate."""
import math
from pathlib import Path
import random
import subprocess
import tempfile

from PIL import Image, ImageChops

STILL = Path(__file__).resolve().parents[2] / "backgrounds/00-a-single-shadow.webp"
VIDEO = STILL.parent / "intros" / STILL.with_suffix(".mp4").name
SIZE = (3840, 2160)
FPS, FRAMES = 24, 96
HOLD = FRAMES - 6  # First frame of the quarter-second hold, counting from zero.

# Lighting coordinates in a 1600 x 900 view of Composition B. The painting itself
# is never scaled. Follow the gold rim, two veins and the long curling hindwing.
RIM = [(1409, 192), (1398, 186), (1380, 184), (1363, 185), (1343, 190), (1324, 196),
       (1300, 205), (1275, 219), (1252, 235), (1230, 254), (1210, 276), (1194, 299)]
VEIN = [(1397, 200), (1377, 200), (1355, 203), (1332, 210), (1300, 224),
        (1279, 236), (1250, 255), (1225, 276), (1196, 305)]
LOWER = [(1335, 251), (1312, 254), (1290, 258), (1269, 265), (1242, 278), (1199, 310)]
TAIL = [(1387, 548), (1378, 547), (1372, 540), (1373, 531), (1381, 523), (1392, 520),
        (1409, 517), (1420, 510), (1425, 500), (1425, 489), (1421, 478), (1414, 469),
        (1401, 461), (1383, 455), (1355, 452), (1338, 448), (1324, 440), (1317, 429),
        (1316, 416), (1320, 404), (1328, 394), (1339, 386), (1354, 380), (1378, 375),
        (1393, 368), (1402, 357), (1404, 347), (1399, 337), (1388, 326), (1376, 316),
        (1360, 308), (1340, 303), (1320, 302), (1299, 305), (1273, 310), (1247, 313), (1201, 318)]

GOLD, PEARL, LILAC = (255, 189, 116), (255, 241, 214), (191, 153, 255)


def smooth(a, b, t):
    x = max(0, min(1, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def pulse(a, peak, b, t):
    return smooth(a, peak, t) * (1 - smooth(peak, b, t))


# A compact radial falloff. Rotate and clip the light, never the illustration.
SPOT = Image.radial_gradient("L").point(lambda i: 255 * (1 - smooth(0, 182, i)) ** 2)


def pool(layer, x, y, rx, ry, power, color=255, angle=0):
    if power < 0.002:
        return
    scale = layer.width / 1600
    x, y, rx, ry = (n * scale for n in (x, y, rx, ry))
    c, s = math.cos(angle), math.sin(angle)
    w, h = math.hypot(rx*c, ry*s), math.hypot(rx*s, ry*c)
    left, top = max(0, int(x-w)), max(0, int(y-h))
    right, bottom = min(layer.width, math.ceil(x+w)), min(layer.height, math.ceil(y+h))
    if left >= right or top >= bottom:
        return
    a, b, d, e = 128*c/rx, 128*s/rx, -128*s/ry, 128*c/ry
    matrix = (a, b, 128+a*(left-x)+b*(top-y), d, e, 128+d*(left-x)+e*(top-y))
    mask = SPOT.transform((right-left, bottom-top), Image.Transform.AFFINE, matrix, Image.Resampling.BILINEAR)
    mask = mask.point(lambda i: i * power)
    if layer.mode == "L":
        layer.paste(255, (left, top, right, bottom), mask)
    else:
        # Build up reflected light by screening overlapping, tinted pools.
        patch = Image.new("RGB", mask.size)
        patch.paste(color, (0, 0, *mask.size), mask)
        box = (left, top, right, bottom)
        layer.paste(ImageChops.screen(layer.crop(box), patch), box)


def sparkle(light, x, y, power, r):
    pool(light, x, y, 4*r, 4*r, .45*power, GOLD)
    pool(light, x, y, r, r, .72*power, PEARL)
    pool(light, x, y, 2.7*r, 1.4, power, PEARL, -.14)
    pool(light, x, y, 1.1, 1.9*r, power, PEARL, -.14)


def trace(light, bounce, points, progress, strength, radius, tint):
    for step in range(16):
        u = progress - step * .013
        if not 0 < u < 1:
            continue
        i, f = divmod(u * (len(points)-1), 1)
        x, y = (a + (b-a)*f for a, b in zip(points[int(i)], points[int(i)+1]))
        power = strength * (1-step/16) * smooth(0, .12, u) * (1-smooth(.82, 1, u))
        pool(light, x, y, 2*radius, 2*radius, .12*power, tint)
        pool(light, x, y, .55*radius, .55*radius, .32*power, PEARL)
        if step == 0:
            pool(bounce, x, y, 92, 74, .65*power)
            sparkle(light, x, y, power, radius)


class Scene:
    def __init__(self):
        with Image.open(STILL) as image:
            if image.size != SIZE:
                raise ValueError("The light paths require the 4K Composition B master")
            self.plate = image.convert("RGB")
        self.night = Image.new("RGB", SIZE, (10, 9, 26))
        self.black = Image.new("RGB", SIZE)
        # Let the floor inlay and gold tracery catch the light. Keep the single
        # cast shadow, ink strokes and spaces between veins dark.
        luma = self.plate.convert("L")
        reflectance = luma.point(lambda i: 255 * smooth(25, 224, i))
        warm = ImageChops.subtract(self.plate.getchannel("R"), self.plate.getchannel("B"), offset=30)
        tint = Image.composite(Image.new("RGB", SIZE, (255, 219, 149)),
                               Image.new("RGB", SIZE, (211, 184, 255)), warm.point(lambda i: i * 5))
        self.highlights = Image.composite(tint, self.black, reflectance)
        rng = random.Random(10137)
        self.dust = [(rng.uniform(0, 1080), rng.uniform(-105, 105), rng.uniform(1, 3.6),
                      rng.uniform(12, 34)) for _ in range(128)]

    def frame(self, index):
        if index >= HOLD:
            return self.plate
        t = index / FPS
        reveal = Image.new("L", (960, 540))
        bounce = Image.new("L", reveal.size)
        light = Image.new("RGB", SIZE)

        # The shadow leaves the left boot at (980, 723) and exits at (0, 855).
        u = smooth(.12, 1.90, t)
        x = 1045 - 1170*u
        y = 723 + (980-x)*.135
        floor = pulse(0, 1.26, 2.40, t)
        lift = smooth(1.42, 3.75, t)
        pool(reveal, 1080, 721, 333+190*u, 121+118*u, .99)
        pool(reveal, (1060+x)/2, (715+y)/2, 162+965*u, 110+140*u, .99, angle=-.134)
        pool(reveal, 1130, 666-361*lift, 432+124*lift, 282+240*lift, smooth(1.04, 2.8, t))
        pool(reveal, 534, 137, 229, 161, .46*smooth(1.55, 2.58, t))
        pool(bounce, 1040, 722, 400, 84, .86*pulse(0, .60, 1.88, t), angle=-.13)
        pool(bounce, x, y, 466, 184, floor, angle=-.134)
        pool(light, x, y-61, 316, 77, .30*floor, (156, 163, 250), -.134)
        pool(light, x, y+65, 340, 64, .29*floor, GOLD, -.134)
        sparkle(light, 1043, 706, .33*pulse(.05, .54, 1.24, t), 8)
        for dx, dy, radius, speed in self.dust:
            py = 723+(980-dx)*.135 + dy-speed*t
            power = floor * smooth(370, 0, abs(dx-x)) * smooth(117, 15, abs(dy))
            pool(light, dx+9*t, py, radius, radius*1.6, .6*power, PEARL)

        wing = pulse(1.78, 2.33, 2.96, t)
        root = pulse(2.14, 2.56, 3.08, t)
        pool(reveal, 1292, 312, 326, 218, .89*wing, angle=-.42)
        pool(light, 534, 137, 233, 178, .16*pulse(1.48, 2.36, 3.33, t), LILAC)
        pool(light, 1295, 279, 256, 152, .25*wing, LILAC, -.49)
        pool(light, 1204, 316, 109, 90, .22*root, GOLD)
        pool(bounce, 1340-85*smooth(1.9, 2.6, t), 275, 202, 99, .46*wing, angle=-.45)
        pool(bounce, 1204, 314, 118, 130, .36*root)
        trace(light, bounce, TAIL, (t-1.78)/.86, .57, 10, LILAC)
        trace(light, bounce, RIM, (t-1.88)/.75, .72, 12, GOLD)
        trace(light, bounce, VEIN, (t-1.99)/.65, .43, 7, GOLD)
        trace(light, bounce, LOWER, (t-2.12)/.52, .34, 6, GOLD)

        hands = pulse(2.50, 2.82, 3.39, t)
        steel = pulse(2.75, 3.12, 3.75, t)
        pool(light, 1135, 307, 104, 51, .15*pulse(2.32, 2.64, 3, t), GOLD)
        for px, py, strength, r in [(1055, 296, hands, 13), (975, 262, steel, 18)]:
            pool(reveal, px, py, 170, 155, .72*strength)
            pool(bounce, px, py, 95, 98, .55*strength)
            pool(light, px, py, 132, 108, .24*strength, GOLD)
            sparkle(light, px, py, .74*strength, r)
        pool(light, 1094, 728, 275, 61, .12*hands, LILAC)

        visible = reveal.point(lambda i: 255 - (255-i)*.895*(1-lift))
        scene = Image.composite(self.plate, self.night, visible.resize(SIZE))
        reflections = Image.composite(self.highlights, self.black, bounce.resize(SIZE))
        return ImageChops.screen(scene, ImageChops.screen(light, reflections))


def encode(scene, video):
    """Encode a wallpaper intro and hold its original 4K plate for the handoff."""
    video.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=video.parent) as tmp:
        candidate = Path(tmp) / video.name
        # Start the hold on a clean keyframe. The five identical references
        # need no further detail or chroma corrections.
        zones = f"{HOLD},{HOLD},q=10/{HOLD+1},{FRAMES-1},q=32"
        # Tag the filtered frames explicitly. Raw RGB has no primaries or
        # transfer metadata for the encoder to inherit.
        filters = ("scale=out_color_matrix=bt709:out_range=tv:"
                   "flags=accurate_rnd+full_chroma_int+full_chroma_inp+bicubic,"
                   "format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709")
        command = [
            "ffmpeg", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-video_size", f"{SIZE[0]}x{SIZE[1]}", "-framerate", str(FPS), "-i", "-", "-an",
            "-vf", filters, "-c:v", "libx264", "-threads", "4", "-crf", "15",
            "-force_key_frames", str(HOLD / FPS), "-x264-params", f"bframes=0:ref=1:zones={zones}",
            "-movflags", "+faststart", str(candidate),
        ]
        with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
            with encoder.stdin:
                for index in range(FRAMES):
                    frame = scene.frame(index)
                    if index >= HOLD and frame != scene.plate:
                        raise ValueError(f"Frame {index} differs from the original plate")
                    encoder.stdin.write(frame.tobytes())
        if encoder.returncode:
            raise subprocess.CalledProcessError(encoder.returncode, command)
        candidate.replace(video)


def render():
    encode(Scene(), VIDEO)


if __name__ == "__main__":
    render()
