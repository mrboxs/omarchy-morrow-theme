# Morrow assets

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

[colors.toml](../colors.toml) defines the Morrow palette. The two palette illustrations under `previews/` still show Aurelorn.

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

*The Full Story* contains nine 3840 × 2160 WebP stills exported from PhotoCraft. The filename prefixes follow the *Seven Years Earlier* playback order. Scene numbers follow the story.

| Position | Scene | Wallpaper |
| --- | --- | --- |
| 1 | 05 | [A Single Shadow](../backgrounds/00-a-single-shadow.webp) |
| 2 | 01 | [The Black Ribbon](../backgrounds/01-the-black-ribbon.webp) |
| 3 | 02 | [The Northern Watch](../backgrounds/02-the-northern-watch.webp) |
| 4 | 03 | [Give Her Wings](../backgrounds/03-give-her-wings.webp) |
| 5 | 04 | [The First Light](../backgrounds/04-the-first-light.webp) |
| 6 | 06 | [Barefoot](../backgrounds/05-barefoot.webp) |
| 7 | 07 | [The Beautiful Illusion](../backgrounds/06-the-beautiful-illusion.webp) |
| 8 | 08 | [The Third Turn](../backgrounds/07-the-third-turn.webp) |
| 9 | 09 | [The Second Day](../backgrounds/08-the-second-day.webp) |

Keep the original WebP files intact. Run `python3 -B extras/test_theme.py -v` to check their names, dimensions and production SHA-256 digests. On Omarchy the same suite checks the first scene, wraparound and saved selections in a temporary profile.

[Optional integrations](../extras/README.md)
