"""Check the source, decoded light cues and the final frame handoff without a desktop."""
import json
import shutil
import statistics
import subprocess
import unittest

from PIL import Image, ImageChops, ImageStat

import intro
import ribbon


def decode(video, *options):
    return subprocess.check_output(
        ["ffmpeg", "-v", "error", "-xerror", "-i", video, *options, "-"], timeout=90)


def samples(video, frames):
    select = "+".join(rf"eq(n\,{n})" for n in frames)
    raw = decode(video, "-vf", f"select={select},scale=800:450", "-fps_mode", "passthrough",
                 "-pix_fmt", "gray", "-f", "rawvideo")
    size = 800 * 450
    if len(raw) != size * len(frames):
        raise ValueError("Missing sample frames")
    return {n: Image.frombytes("L", (800, 450), raw[i*size:(i+1)*size]) for i, n in enumerate(frames)}


def light(image, x, y):
    x, y = x // 2, y // 2
    return ImageStat.Stat(image.crop((x-6, y-6, x+6, y+6))).mean[0]


class OriginalFrames(unittest.TestCase):
    def test_uncompressed_hold(self):
        for film in (intro, ribbon):
            with self.subTest(film=film.STILL.name):
                scene = film.Scene()
                with Image.open(film.STILL) as image:
                    original = image.convert("RGB")
                for frame in range(90, 96):
                    self.assertEqual(scene.frame(frame), original, frame)


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
class ProductionClip(unittest.TestCase):
    def test_stream(self):
        for film in (intro, ribbon):
            with self.subTest(film=film.VIDEO.name):
                self.check_stream(film.VIDEO)

    def check_stream(self, video):
        info = subprocess.check_output([
            "ffprobe", "-v", "error", "-show_streams", "-of", "json", video], timeout=15)
        stream, = json.loads(info)["streams"]  # No audio, attachments or cover image.
        for key, expected in dict(codec_name="h264", codec_type="video", width=3840, height=2160,
                                  pix_fmt="yuv420p", avg_frame_rate="24/1", nb_frames="96",
                                  color_range="tv", color_space="bt709", color_primaries="bt709",
                                  color_transfer="bt709").items():
            self.assertEqual(stream[key], expected, key)
        self.assertEqual(float(stream["duration"]), 4)

    def test_light_cues(self):
        # Decode the actual movie. Sample small patches around the floor inlay,
        # wing rim, linked hands and shoulder using the 1600 x 900 study grid.
        images = samples(intro.VIDEO, (0, 18, 28, 32, 51, 60, 68, 75, 90))
        self.assertGreater(light(images[0], 1070, 723), light(images[0], 534, 137) + 100)
        for n, x, y in ((18, 826, 690), (28, 353, 760), (32, 160, 776)):
            self.assertGreater(light(images[n], x, y), light(images[0], x, y) + 35)
        for n, x, y in ((51, 1340, 191), (60, 1227, 274), (68, 1055, 296), (75, 975, 262)):
            self.assertGreater(light(images[n], x, y), light(images[90], x, y) + 15)

    def test_black_ribbon(self):
        images = samples(ribbon.VIDEO, (0, 16, 30, 41, 54, 59, 89, 90))
        self.assertGreater(light(images[0], 513, 92), light(images[0], 884, 269) + 100)
        # The gust stirs the flame, then the ember crosses the glove, braid and knot.
        for n, x, y in ((16, 154, 635), (30, 540, 519), (41, 790, 425), (54, 1072, 466), (59, 1125, 424)):
            self.assertGreater(light(images[n], x, y), light(images[90], x, y) + 25, n)
        # The moonlit hem swings out over the wall and settles before the hold.
        hem = (580, 255, 600, 274)
        self.assertGreater(images[59].crop(hem).getextrema()[1], images[90].crop(hem).getextrema()[1] + 35)
        change = ImageChops.difference(images[89], images[90])
        self.assertLess(ImageStat.Stat(change).mean[0], 1.5)
        self.assertLess(ImageStat.Stat(change.crop(hem)).mean[0], 2)

    def test_decoded_hold(self):
        # Moon, dancers, linked hands and the start of the shadow.
        self.check_decoded_hold(intro, ((1110, 170, 1450, 490), (2200, 375, 3470, 1375),
                                        (2360, 538, 2750, 795), (2250, 1510, 2950, 1810)))
        # Moon, flame, gold braid and both tails of the ribbon.
        self.check_decoded_hold(ribbon, ((1090, 90, 1390, 350), (0, 1200, 560, 2020),
                                         (1800, 740, 2400, 1100), (2450, 970, 2910, 1390)))

    def check_decoded_hold(self, film, boxes):
        # Compare every decoded YUV frame before any RGB rounding. Also catch
        # missing or corrupt frames anywhere in the stream.
        hashes = decode(film.VIDEO, "-f", "framemd5").splitlines()
        frames = [line.rsplit(b",", 1)[1] for line in hashes if not line.startswith(b"#")]
        self.assertEqual(len(frames), 96)
        self.assertNotEqual(frames[89], frames[90])
        self.assertEqual(len(set(frames[90:])), 1)

        raw = decode(film.VIDEO, "-vf", "select=eq(n\\,90),scale=in_color_matrix=bt709:flags=accurate_rnd+full_chroma_int+bicubic",
                     "-frames:v", "1", "-pix_fmt", "rgb24", "-f", "rawvideo")
        decoded = Image.frombytes("RGB", intro.SIZE, raw)
        with Image.open(film.STILL) as image:
            original = image.convert("RGB")
        # 4:2:0 subsampling mainly affects the fine lines in bright regions.
        for box in (None, *boxes):
            target, actual = original.crop(box), decoded.crop(box)
            error = ImageStat.Stat(ImageChops.difference(target, actual))
            self.assertLess(statistics.mean(error.mean), 2 if box else 1.2, box)
            for a, b in zip(ImageStat.Stat(target).mean, ImageStat.Stat(actual).mean):
                self.assertLess(abs(a - b), .35, box)


if __name__ == "__main__":
    unittest.main()
