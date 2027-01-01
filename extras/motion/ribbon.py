"""Render The Black Ribbon from the bundled wallpaper."""
import math
from pathlib import Path
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

if __package__:
    from .intro import FPS, GOLD, HOLD, LILAC, PEARL, SIZE, encode, pool, pulse, smooth
else:
    from intro import FPS, GOLD, HOLD, LILAC, PEARL, SIZE, encode, pool, pulse, smooth

STILL = Path(__file__).resolve().parents[2] / "backgrounds/01-the-black-ribbon.webp"
VIDEO = STILL.parent / "intros" / STILL.with_suffix(".mp4").name


def transport(image, bounds, sample, step=12):
    """Sample a moving layer on a small grid, leaving the rest transparent."""
    left, top, right, bottom = bounds
    mesh = []
    for y in range(top, bottom, step):
        for x in range(left, right, step):
            quad = (*sample(x, y), *sample(x, y+step),
                    *sample(x+step, y+step), *sample(x+step, y))
            mesh.append(((x, y, x+step, y+step), quad))
    return image.transform(image.size, Image.Transform.MESH, mesh, Image.Resampling.BICUBIC)


class Ribbon:
    # Native pixels relative to the upper arm. Follow both hems, including
    # the torn threads. The band and the knot stay attached to the uniform.
    BOX = (2260, 820, 2920, 1400)
    SHORT = [(365, 244), (399, 244), (399, 318), (394, 397), (381, 391),
             (378, 395), (375, 388), (356, 379), (350, 381), (348, 375),
             (335, 367), (338, 327), (344, 295), (354, 265)]
    LONG = [(417, 247), (450, 247), (472, 282), (488, 328), (502, 377),
            (514, 437), (524, 517), (529, 534), (524, 534), (521, 528),
            (518, 535), (515, 534), (516, 521), (496, 505), (496, 514),
            (491, 514), (488, 500), (478, 493), (477, 497), (472, 496),
            (468, 486), (451, 474), (446, 485), (439, 486), (433, 467),
            (427, 415), (421, 340)]

    def __init__(self, plate):
        self.arm = plate.crop(self.BOX)
        self.tails = []
        self.sleeve = self.arm.copy()
        # Continue the sleeve texture behind the two tails. The narrow strip
        # below the long hem supplies the moonlit contour against the masonry.
        cloth = self.arm.crop((255, 244, 330, 430))
        self.sleeve.paste(cloth, (331, 244))
        self.sleeve.paste(self.arm.crop((251, 245, 330, 476)).resize((98, 270)), (404, 245))
        self.sleeve.paste(self.arm.crop((533, 356, 586, 548)), (487, 356))
        edge = self.arm.transform(self.arm.size, Image.Transform.AFFINE,
                                  (1, -.11, 59, 0, .06, 510), Image.Resampling.BICUBIC)
        rim = Image.new("L", self.arm.size)
        ImageDraw.Draw(rim).polygon([(459, 240), (479, 240), (512, 550), (492, 550)], fill=255)
        self.sleeve.paste(edge, mask=rim.filter(ImageFilter.GaussianBlur(3)))

        cut = Image.new("L", self.arm.size)
        for path in (self.SHORT, self.LONG):
            mask = Image.new("L", self.arm.size)
            ImageDraw.Draw(mask).polygon(path, fill=255)
            strip = self.arm.copy()
            strip.putalpha(mask.filter(ImageFilter.GaussianBlur(.85)))
            self.tails.append(strip)
            cut = ImageChops.lighter(cut, mask)
        cut = cut.filter(ImageFilter.GaussianBlur(6)).point(lambda i: 255*smooth(1, 107, i))
        self.sleeve = Image.composite(self.sleeve, self.arm, cut)

    def draw(self, frame, t):
        if t <= 1.77 or t >= 3.65:
            return
        arm = self.sleeve.copy()
        for tail, x0, length, angle, bounds in (
            (self.tails[0], 386, 150, .18, (305, 240, 455, 420)),
            (self.tails[1], 435, 282, .312, (400, 240, 647, 555)),
        ):
            # A gust reaches the frayed tips later than the knot. Rotate each
            # section about the tie, keeping its distance from the pin fixed.
            def sample(x, y):
                dx, dy = x-x0, y-244
                r = math.hypot(dx, dy)
                u = t - .0011*r
                wind = pulse(1.77, 2.12, 2.85, u) + .30*pulse(2.66, 2.91, 3.30, u)
                theta = angle * smooth(0, length*.85, r) * wind
                c, s = math.cos(theta), math.sin(theta)
                return x0 + c*dx - s*dy, 244 + s*dx + c*dy

            moving = transport(tail, bounds, sample)
            shadow = moving.getchannel("A").filter(ImageFilter.GaussianBlur(6))
            arm.paste((16, 10, 34), (-5, 7, arm.width-5, arm.height+7), shadow.point(lambda i: i*.43))
            arm.paste(moving, (0, 0), moving)
        mix = smooth(1.77, 2.01, t) * (1 - smooth(3.42, 3.65, t))
        frame.paste(Image.blend(self.arm, arm, mix), self.BOX)


class Hearth:
    BOX = (0, 1080, 540, 1824)

    def __init__(self, plate):
        self.fire = plate.crop(self.BOX)
        # Separate the bright flame and flecks from the stone wall. The logs
        # start just below this crop. Only move the light above them.
        mask = self.fire.getchannel("R").point(lambda i: 255*smooth(169, 224, i))
        mask = mask.filter(ImageFilter.GaussianBlur(4)).point(lambda i: 255*smooth(1, 55, i))
        self.heat = self.fire.copy()
        self.heat.putalpha(mask)
        ambient = ImageChops.darker(self.fire.filter(ImageFilter.GaussianBlur(30)),
                                    Image.new("RGB", self.fire.size, (177, 95, 76)))
        # Carry the stone grain and the ledge across the gaps between flames.
        stone = self.fire.crop((0, 0, 108, self.fire.height))
        grain = ImageChops.subtract(stone, stone.filter(ImageFilter.GaussianBlur(14)), offset=128)
        texture = Image.new("RGB", self.fire.size)
        for x in range(0, self.fire.width, grain.width):
            texture.paste(grain, (x, 0))
            grain = grain.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        self.wall = Image.composite(ImageChops.add(ambient, texture, offset=-128), self.fire, mask)

    def draw(self, frame, t):
        def sample(x, y):
            lift = smooth(742, 360, y) * smooth(65, 210, y) * smooth(275, 78, abs(x-268))
            lift *= 1 - smooth(2.50, 3.68, t)
            wave = 10*t + y/49
            dx = 29*math.sin(wave) + 10*math.sin(2*wave+x/41) + 41*pulse(.19, .75, 1.50, t)
            dy = 25*math.cos(13*t+y/57) + 8*math.sin(18*t+x/33)
            return x - dx*lift, y + dy*lift

        heat = transport(self.heat, (0, 0, *self.heat.size), sample, step=18)
        fire = Image.composite(heat.convert("RGB"), self.wall, heat.getchannel("A"))
        frame.paste(Image.blend(fire, self.fire, smooth(3.39, 3.72, t)), self.BOX)


# The light travels from the campfire over the cloak, glove and braid, then
# up past the knot. Interpolate the position and tangent on the 1600 × 900 grid.
PATH = [(113, 727), (123, 642), (193, 587), (303, 583), (415, 567), (520, 531),
        (616, 463), (732, 422), (850, 438), (962, 472), (1059, 470), (1112, 436),
        (1163, 377), (1198, 306), (1250, 252)]


def ember_position(t):
    # The first and last points only set the Catmull–Rom endpoint tangents.
    position = max(1, min((t-.21)/.20, len(PATH)-2))
    i = min(int(position), len(PATH)-3)
    u = position - i
    a, b, c, d = PATH[i-1:i+3]
    return tuple(q + .5*u*((r-p) + u*((2*p-5*q+4*r-s) + u*(3*(q-r)+s-p)))
                 for p, q, r, s in zip(a, b, c, d))


def ember(light, x, y, strength, radius, angle):
    pool(light, x, y, 5*radius, 4*radius, .23*strength, (255, 119, 47), angle)
    pool(light, x, y, 1.8*radius, .82*radius, strength, GOLD, angle)
    pool(light, x, y, radius, .46*radius, strength, PEARL, angle)


class Scene:
    def __init__(self):
        with Image.open(STILL) as image:
            if image.size != SIZE:
                raise ValueError("The sleeve and hearth require the 4K Black Ribbon master")
            self.plate = image.convert("RGB")
        self.night = Image.new("RGB", SIZE, (13, 11, 30))
        self.hearth = Hearth(self.plate)
        self.ribbon = Ribbon(self.plate)
        rng = random.Random(321)
        self.sparks = [(rng.uniform(-.85, 1.9), rng.uniform(.4, 1.66), rng.uniform(56, 161),
                        rng.uniform(38, 355), rng.uniform(98, 311), rng.uniform(1.1, 4.6))
                       for _ in range(86)]

    def frame(self, index):
        if index >= HOLD:
            return self.plate
        t = index / FPS
        scene = self.plate.copy()
        self.hearth.draw(scene, t)
        self.ribbon.draw(scene, t)
        light = Image.new("RGB", SIZE)
        reveal = Image.new("L", (800, 450))
        bounce = Image.new("L", reveal.size)

        # Open on the same moon as One Shadow, with firelight on the glove.
        flare = pulse(.06, .78, 2.59, t)
        flicker = (.75 + .15*math.sin(14*t) + .10*math.sin(23*t)) * (1-smooth(2.39, 3.65, t))
        pool(reveal, 513, 92, 451, 312, .99)
        pool(reveal, 744, 158, 329, 371, .58, angle=.45)
        pool(reveal, 108, 744, 491+243*flare, 441, .99)
        pool(reveal, 179, 461, 161, 139, .63)
        pool(reveal, 1270, 182, 177, 241, .6)
        pool(light, 513, 92, 221, 177, .15*pulse(.05, 1.05, 2.69, t), LILAC)
        pool(light, 114, 718, 406, 405, .32*flare*flicker, (255, 117, 45))
        pool(light, 175, 465, 93, 68, .29*flicker, GOLD)
        pool(bounce, 320, 718, 501, 306, .66*flicker*flare, angle=-.48)
        pool(bounce, 671, 838, 185, 243, .42*flicker*flare)

        # Rising cinders drift right with the gust. Their speed, weight and
        # lifetime vary, with the largest ones falling out of the updraft.
        for birth, life, x0, drift, lift, r in self.sparks:
            age = (t-birth)/life
            if not 0 < age < 1:
                continue
            x = x0 + drift*age**1.65 + 10*math.sin(9*age+x0)
            y = 718 - lift*age + 3.4*r*r*age**2
            strength = pulse(0, .32, 1, age) * (.83+.17*math.cos(22*t+x0))
            ember(light, x, y, strength, r, math.atan2(-lift+6.8*r*r*age, drift*age*1.65))

        if .41 <= t < 2.81:
            x, y = ember_position(t)
            nx, ny = ember_position(t+.001)
            power = smooth(.41, .83, t) * (1-smooth(2.38, 2.81, t))
            pool(reveal, x, y, 433, 322, .88*power)
            pool(bounce, x, y, 228, 161, .87*power)
            pool(light, x, y, 127, 112, .24*power, (255, 149, 68))
            for step in range(1, 9):
                then = t - .017*step
                if then >= .41:
                    tx, ty = ember_position(then)
                    pool(light, tx, ty, 10, 7, .29*power*(1-step/9), (255, 147, 54))
            ember(light, x, y, power, 10+1.5*math.sin(t*18), math.atan2(ny-y, nx-x))

        # Steel catches the moon briefly as the warm reflection passes the
        # braid. Let the rim of the moving ribbon catch light, keeping it black.
        steel = pulse(1.03, 1.63, 2.32, t)
        pool(bounce, 624+143*smooth(1.08, 1.96, t), 346, 107, 177, .69*steel, angle=.42)
        pool(light, 704, 326, 177, 128, .15*steel, LILAC)
        knot = pulse(1.98, 2.44, 3.38, t)
        pool(bounce, 1115, 456, 127, 146, .96*knot)
        pool(light, 1147, 452, 107, 181, .13*knot, GOLD, -.49)
        pool(bounce, 1056, 598, 133, 52, .61*pulse(2.40, 2.91, 3.67, t), angle=-.53)

        visible = reveal.point(lambda i: 255 - (255-i)*.74*(1-smooth(.38, 2.85, t)))
        if t < 2.85:
            scene = Image.composite(scene, self.night, visible.resize(SIZE))
        reflection = ImageChops.multiply(scene.convert("L").point(lambda i: 255*smooth(30, 191, i)),
                                         bounce.resize(SIZE))
        light.paste((255, 200, 127), (0, 0, *SIZE), reflection)
        return ImageChops.screen(scene, light)


def render():
    encode(Scene(), VIDEO)


if __name__ == "__main__":
    render()
