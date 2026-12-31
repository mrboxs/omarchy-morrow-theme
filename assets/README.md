# Morrow assets

Omarchy reads the [palette](../colors.toml) and [wallpapers](../backgrounds/) from their standard locations. Run all commands from the repository root.

## The Third Turn

The longer arc follows the knight. The shorter one ends before the fairy completes the turn. Their shared point of light is the North Star.

| Use | Artwork |
| --- | --- |
| Lock screen and About | [The Third Turn](brand/morrow-symbol.svg) and [ASCII logo](../about.txt) |
| Lettering | [Wordmark](brand/morrow-wordmark.svg), [horizontal logo on dark](brand/morrow-horizontal.svg) and [ink on light](brand/morrow-horizontal-ink.svg) |
| Icons | [Small symbol for 16–32 px](brand/morrow-small.svg) and [app icon](brand/morrow-app-icon.svg) |
| Luna Lace | [Storybook cover](brand/morrow-storybook.png), [divider](brand/luna-lace-divider.svg) and [corner](brand/luna-lace-corner.svg) |
| Terminal | [The Third Turn and The Winged Oath](../extras/fastfetch/artwork.json) in 23 and 43 columns |
| Screensaver | [Luna Wing still](../screensaver.txt) and [animation](../extras/identity/screensaver/LunaWing.js) |

## Color palette

The [desktop](previews/palette.svg) and [mobile](previews/palette-mobile.svg) previews show Morrow’s three base colors and six pairs of standard and bright colors from [colors.toml](../colors.toml).

## Desktop previews

The [desktop showcase](../README.md#desktop-showcase) pairs eight 1920 × 1080 screenshots with [832 × 468 thumbnails](previews/thumbs/). The first opens the same PNG that Omarchy uses in the theme picker. The other seven open lossless WebP files.

| View | Full-size screenshots |
| --- | --- |
| Workspaces | [Morrow Workspace](../preview.png) · [Development](previews/development.webp) |
| Applications | [The Library](previews/manuscript.webp) · [After Hours](previews/entertainment.webp) |
| Menu and launcher | [Moonlit Arch](previews/desktop.webp) · [Borrowed Light](previews/apps.webp) |
| Screensaver and lock screen | [Luna Wing](previews/screensaver.webp) · [Moon Dial](previews/lock.webp) |

*Development* shows Morrow Atlas, a TypeScript project that prints a palette for each chapter. *The Library* pairs an Obsidian journal entry with an illustrated map of *The Northern Watch* in Zen. *After Hours* shows Spotify and Discord via Vesktop. Fictional contacts, playlist names and illustrations replace private account details. See the [application checks](../COMPATIBILITY.md#checks-still-open) for what remains to test.

The *Moon Dial* capture comes from a locked Omarchy Shell session on a virtual Sway display. The clock and password field belong to the [Morrow lock plugin](../extras/lock/).

When replacing a screenshot, remove personal details and metadata from the full-size image first. Generate the thumbnail from that copy and update the caption and alt text in the showcase.

## Cursors

Compare all 28 shapes on the [cursor sheet](cursors/Morrow-Cursors.svg). The [cursor builder](../extras/identity/cursors/build.py) reads 84 transparent PNGs in three sizes, [24 px](cursors/24/), [32 px](cursors/32/) and [48 px](cursors/48/). The [cursor map](cursors/cursor-map.json) connects each PNG to its aliases and its slot in [hotspots.json](cursors/hotspots.json). Each pair measures the click point from the top left in pixels.

The Busy animation starts on the supplied still. The pulse changes only the color of the wings. The silhouette and hotspot stay fixed.

With Pillow installed, run `python3 -B extras/identity/test_identity.py -v` to check XCursor and Hyprcursor output, aliases, hotspots and Busy timing. See [Desktop identity](../extras/identity/README.md) for installation instructions.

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

[One Shadow](../backgrounds/intros/00-a-single-shadow.mp4) opens the first wallpaper. The [renderer and verification steps](../extras/motion/README.md#rebuild-and-check-the-intro) use only the bundled WebP. The unlock animation [The Third Turn](../extras/lock/dial/third-turn.mp4) is a separate asset.

Keep the original WebP files intact. Run `python3 -B extras/test_theme.py -v` to check their names, dimensions and production SHA-256 digests. On Omarchy the same suite checks the first scene, wraparound and saved selections in a temporary profile.

[Optional integrations](../extras/README.md)
