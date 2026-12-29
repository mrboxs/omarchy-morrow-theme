// Render The Dusk Gate at 3840 x 2160 with two depths of advected mist.
// Read one RGB24 image from stdin, write the 96 frames as raw RGB24 to stdout.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <random>
#include <vector>

constexpr int width = 3840, height = 2160;
constexpr int left = 735, right = 2397, top = 984, bottom = 1650;
constexpr int cols = right - left, rows = bottom - top, pad = 36, stride = cols + 2 * pad;
constexpr int count = width * height * 3;
static_assert(pad > width * 0.008f + 1, "Allow for the near layer drift and interpolation");
using Layer = std::vector<float>;
std::array<float, 256 * 256> values;
float lerp(float a, float b, float f) { return a + (b - a) * f; }
float ease(float a) {
  float t = std::clamp(a, 0.f, 1.f);
  return t * t * (3 - 2 * t);
}
float noise(float x, float y) {
  int ix = std::floor(x), iy = std::floor(y);
  float tx = ease(x - ix), ty = ease(y - iy);
  auto n = [](int u, int v) { return values[((v & 255) << 8) + (u & 255)]; };
  return lerp(lerp(n(ix, iy), n(ix + 1, iy), tx), lerp(n(ix, iy + 1), n(ix + 1, iy + 1), tx), ty);
}
float cloud(float x, float y) {
  float result = 0, gain = 0.58f;
  for (int octave = 0; octave < 6; octave++) {
    result += gain * noise(x, y);
    float nx = 1.69f * x + 1.14f * y;
    y = 1.69f * y - 1.14f * x;
    x = nx;
    gain *= .52f;
  }
  return result;
}
float bell(float x) { return expf(-x * x); }
// Integrate slices through a shallow bank. Farther eddies drift more slowly.
Layer bank(bool near) {
  // The masks below are specified in a 1280 x 720 reference frame.
  Layer opacity(stride * rows);
  for (int j = 0; j < rows; j++)
    for (int i = 0; i < stride; i++) {
      float x = (i + left - pad) / 3.f, y = (j + top) / 3.f;
      if ((near && y < 476) || (!near && y > 522))
        continue;
      float u = near ? x / 100.f : x / 128.f + 36;
      float v = near ? (y - 522) / 16.f : (y - 450) / 44.f;
      float trail = cloud(u * .78f, v * .6f + 34);
      float warped = v + .51f * trail + .17f * noise(u * 2.5f - 8, v * 1.7f);
      float coverage = 0;
      for (int depth = 0; depth < 5; depth++) {
        float z = depth * .25f;
        float q = cloud(u * (1 + z * .19f) + depth * 11, warped + depth * 23);
        float wisps = ease(.48f + .92f * q);
        if (near) {
          float level = warped + .67f * z - .29f;
          coverage += wisps * (bell(level * 2.2f) + .46f * bell((level + .42f) * 1.58f));
        } else {
          coverage += wisps * (bell((warped - .12f + z * .8f) * 1.14f));
        }
      }
      opacity[j * stride + i] = coverage * .2f;
    }
  return opacity;
}
int main() {
  std::vector<unsigned char> base(count), frame;
  if (fread(base.data(), 1, base.size(), stdin) != base.size())
    return 1;
  std::mt19937 seed(5018);
  for (auto &v : values)
    v = (seed() >> 8) * (2.f / 16777216) - 1;
  const auto near = bank(true), far = bank(false);
  Layer water(cols * rows), trees(cols * rows);
  for (int j = 0; j < rows; j++)
    for (int i = 0; i < cols; i++) {
      float x = (i + left) / 3.f, y = (j + top) / 3.f;
      float light = base[((j + top) * width + i + left) * 3 + 1];
      // The ridge gives way to open water. Keep the shore silhouettes in front.
      float shore = ease((x - 255) / 130) * ease((782 - x) / 105);
      water[j * cols + i] = shore * ease((y - 480) / 28) * ease((546 - y) / 19) *
                            lerp(.58f, 1, ease((light - 30) / 37)) * .39f;
      trees[j * cols + i] = ease((x - 320) / 128) * ease((790 - x) / 116) * ease((y - 348) / 48) *
                            ease((522 - y) / 38) * ease((light - 39) / 34) * .185f;
    }
  frame = base;
  for (int f = 0; f < 96; f++) {
    // Hold through 0.5s, then coast to rest. Last 6 frames are the exact source.
    float t = std::max((f - 12) / 60.f, 0.f);
    float progress = t < .12f ? t * t / .24f : t - .06f;
    float extra = std::clamp(t - 1, 0.f, .25f);
    float distance = (std::min(progress, .94f) + extra - 2 * extra * extra) / 1.065f;
    float fade = 1 - ease((f - 72) / 18.f);
    float dx = width * .008f * distance;
    for (int j = 0; j < rows; j++)
      for (int i = 0; i < cols; i++) {
        int idx = j * cols + i, k = ((j + top) * width + left + i) * 3;
        auto sample = [&](const Layer &layer, float shift) {
          float pos = i + pad - shift;
          int offset = j * stride + (int)pos;
          return lerp(layer[offset], layer[offset + 1], pos - (int)pos);
        };
        float a = water[idx] * sample(near, dx), b = trees[idx] * sample(far, dx / 3);
        float trans = fade * (a + b - a * b);
        constexpr float scatter[] = {155, 178, 166};
        for (int ch = 0; ch < 3; ch++)
          frame[k + ch] = (unsigned char)(lerp(base[k + ch], scatter[ch], trans) + .5f);
      }
    if (fwrite(frame.data(), 1, count, stdout) != count)
      return 2;
  }
}
