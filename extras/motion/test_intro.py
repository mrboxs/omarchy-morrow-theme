"""Check the source, decoded light cues and the final frame handoff without a desktop."""
import json
import shutil
import statistics
import subprocess
import unittest

from PIL import Image, ImageChops, ImageStat

import intro


def decode(*options):
    return subprocess.check_output(
        ["ffmpeg", "-v", "error", "-xerror", "-i", intro.VIDEO, *options, "-"], timeout=90)


class OneShadow(unittest.TestCase):
    def test_uncompressed_hold(self):
        scene = intro.Scene()
        with Image.open(intro.STILL) as image:
            original = image.convert("RGB")
        for frame in range(90, 96):
            self.assertEqual(scene.frame(frame), original, frame)


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
class ProductionClip(unittest.TestCase):
    def test_stream(self):
        info = subprocess.check_output([
            "ffprobe", "-v", "error", "-show_streams", "-of", "json", intro.VIDEO], timeout=15)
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
        frames = (0, 18, 28, 32, 51, 60, 68, 75, 90)
        select = "+".join(rf"eq(n\,{n})" for n in frames)
        raw = decode("-vf", f"select={select},scale=800:450", "-fps_mode", "passthrough",
                     "-pix_fmt", "gray", "-f", "rawvideo")
        size = 800 * 450
        self.assertEqual(len(raw), size * len(frames))
        images = {n: Image.frombytes("L", (800, 450), raw[i*size:(i+1)*size]) for i, n in enumerate(frames)}

        def light(n, x, y):
            x, y = x // 2, y // 2
            return ImageStat.Stat(images[n].crop((x-6, y-6, x+6, y+6))).mean[0]

        self.assertGreater(light(0, 1070, 723), light(0, 534, 137) + 100)
        for n, x, y in ((18, 826, 690), (28, 353, 760), (32, 160, 776)):
            self.assertGreater(light(n, x, y), light(0, x, y) + 35)
        for n, x, y in ((51, 1340, 191), (60, 1227, 274), (68, 1055, 296), (75, 975, 262)):
            self.assertGreater(light(n, x, y), light(90, x, y) + 15)

    def test_decoded_hold(self):
        # Compare every decoded YUV frame before any RGB rounding. Also catch
        # missing or corrupt frames anywhere in the stream.
        hashes = decode("-f", "framemd5").splitlines()
        frames = [line.rsplit(b",", 1)[1] for line in hashes if not line.startswith(b"#")]
        self.assertEqual(len(frames), 96)
        self.assertNotEqual(frames[89], frames[90])
        self.assertEqual(len(set(frames[90:])), 1)

        raw = decode("-vf", "select=eq(n\\,90),scale=in_color_matrix=bt709:flags=accurate_rnd+full_chroma_int+bicubic",
                     "-frames:v", "1", "-pix_fmt", "rgb24", "-f", "rawvideo")
        decoded = Image.frombytes("RGB", intro.SIZE, raw)
        with Image.open(intro.STILL) as image:
            original = image.convert("RGB")
        # Full frame, moon, dancers, linked hands and the start of the shadow.
        # 4:2:0 subsampling mainly affects the fine lines in bright regions.
        for box in (None, (1110, 170, 1450, 490), (2200, 375, 3470, 1375),
                    (2360, 538, 2750, 795), (2250, 1510, 2950, 1810)):
            target, actual = original.crop(box), decoded.crop(box)
            error = ImageStat.Stat(ImageChops.difference(target, actual))
            self.assertLess(statistics.mean(error.mean), 2 if box else 1.2, box)
            for a, b in zip(ImageStat.Stat(target).mean, ImageStat.Stat(actual).mean):
                self.assertLess(abs(a - b), .35, box)


if __name__ == "__main__":
    unittest.main()
