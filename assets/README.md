# Aurelorn assets

Omarchy reads the [palette](../colors.toml) and [wallpapers](../backgrounds/) from their standard locations. Run all commands from the repository root.

## The High Gate

| Use | Artwork |
| --- | --- |
| Lock screen plugin | [Antique Gold symbol](brand/aurelorn-symbol-gold.svg) |
| README | [Forest & Antique Gold banner](brand/aurelorn-preview.png) and [lake journal divider](brand/divider.svg) |
| Wordmarks | [Logo for dark backgrounds](brand/aurelorn-horizontal-primary.svg) and [logo for light backgrounds](brand/aurelorn-horizontal-forest.svg) |
| Icons | [Small symbol for 16–32 px](brand/aurelorn-symbol-small-gold.svg) and [app icon](brand/aurelorn-app.svg) |
| Profile and social media | [1024 px avatar](brand/aurelorn-avatar-1024.png) and [1280 × 640 social preview](brand/aurelorn-preview.png) |

The [desktop gallery](../README.md#desktop-showcase) and the Omarchy theme picker share the [workspace screenshot](../preview.png).

## Color palette

The [wide palette](previews/palette.svg) and [mobile palette](previews/palette-mobile.svg) show the same 15 colors from [colors.toml](../colors.toml). Sample the flat center of each gem to avoid its shaded edges. Both SVGs use outlined lettering, so they display without installed fonts.

## Desktop previews

The gallery loads [832 × 468 thumbnails](previews/thumbs/). Each one links to the full-size PNG or lossless WebP. The lock screen measures 1366 × 768 and the other seven screenshots measure 1920 × 1080.

| View | Full-size screenshots |
| --- | --- |
| Workspaces | [Fastfetch, btop and Neovim](../preview.png) · [VS Code, Foot and Lazygit](previews/development.webp) |
| Applications | [Obsidian and Zen](previews/manuscript.webp) · [Spotify and Discord](previews/entertainment.webp) |
| Shell | [Omarchy menu](previews/desktop.webp) · [Apps launcher](previews/apps.webp) |
| High Gate | [Screensaver](previews/screensaver.webp) · [Lock screen](previews/lock.webp) |

The screenshots use sample data. When updating the gallery, replace personal details and remove metadata before generating thumbnails from the public images.

## Cursors

The [wide showcase](previews/cursors.svg) and [mobile showcase](previews/cursors-mobile.svg) group the cursors by task. The hourglass rests for 2.08 seconds, then turns 180° in 0.52 seconds. Both previews keep it still when the viewer requests reduced motion.

Compare all 28 shapes on the [cursor sheet](cursors/Aurelorn-Cursors.svg). The [cursor builder](../extras/identity/cursors/build.py) reads 84 transparent PNGs in three sizes, [24 px](cursors/24/), [32 px](cursors/32/) and [48 px](cursors/48/). Each filename matches a canonical name in `SHAPES`. In [hotspots.json](cursors/hotspots.json), each `[x, y]` pair gives the click point in pixels from the top-left corner at that size.

With Pillow installed, run `python3 -B extras/identity/test_identity.py -v` to check XCursor and Hyprcursor output, aliases, hotspots and hourglass timing. See [Desktop identity](../extras/identity/README.md) for installation instructions.

## Wallpapers

All nine WebP images are 3840 × 2160. The numeric prefix sets the order. **The Dusk Gate** appears first in the wallpaper preview and when you apply Aurelorn without a personal wallpaper or saved selection.

The README loads [480 × 270 wallpaper thumbnails](previews/wallpapers/). Keep each thumbnail’s filename identical to its full-size wallpaper.

| Order | Title |
| --- | --- |
| 00 | [The Dusk Gate](../backgrounds/00-the-dusk-gate.webp) |
| 01 | [Twin Pines](../backgrounds/01-twin-pines.webp) |
| 02 | [Path of Roots](../backgrounds/02-path-of-roots.webp) |
| 03 | [The Mooring Ring](../backgrounds/03-the-mooring-ring.webp) |
| 04 | [The Broken Crossing](../backgrounds/04-the-broken-crossing.webp) |
| 05 | [Gold Leaf](../backgrounds/05-gold-leaf.webp) |
| 06 | [The Open Hall](../backgrounds/06-the-open-hall.webp) |
| 07 | [The Silent Isle](../backgrounds/07-the-silent-isle.webp) |
| 08 | [The Last Reflection](../backgrounds/08-the-last-reflection.webp) |

## The Dusk Gate intro

Omarchy pairs the first wallpaper with its [intro video](../backgrounds/intros/00-the-dusk-gate.mp4) by matching filenames without their extensions. If you turn off animations or wallpaper intros, Omarchy displays the still image.

You only need the [render script](intro/render) and [C++ source](intro/fog.cpp) to rebuild the video. Install a C++17 compiler, FFmpeg with libx264 and ffprobe. The following commands render a four-second clip at 3840 × 2160 and 24 fps in a temporary directory.

```sh
output=$(mktemp -d)
assets/intro/render "$output/00-the-dusk-gate.mp4"
```

[Optional integrations](../extras/README.md)
