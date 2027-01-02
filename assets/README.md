# Morrow assets

The [Omarchy install](../README.md#1-omarchy-install) supplies the [palette](../colors.toml), wallpapers, opening films, Shell colors and static artwork. The [Full install](../README.md#2-full-install) also builds the cursors and activates Moon Dial, the animated Luna Wing screensaver and the Fastfetch profile. Run the checks below from the repository root.

## Artwork license

[mrboxs](https://github.com/mrboxs) licenses Morrow’s original artwork under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/) ([full text](CC-BY-4.0.txt)). This covers the following work, subject to the [brand exclusions](#brand-identity).

- The nine [wallpapers](#wallpapers), both opening films and the [unlock animation](../extras/lock/dial/third-turn.mp4).
- [Cursor artwork](cursors/), [notification icons](../notifications/), [desktop illustrations](../extras/identity/desktop/art/), [Moon Dial artwork](../extras/lock/dial/) and Luna Lace ornaments.
- The [Luna Wing illustration](../screensaver.txt), its animation and *The Winged Oath* (the `oath` entry in [Fastfetch artwork](../extras/fastfetch/artwork.json)).
- Morrow’s original artwork in the [desktop previews](#desktop-previews) and palette illustrations. Third-party interfaces, logos and icons belong to their respective owners.

You can share and adapt the artwork, including commercially. When sharing it, credit mrboxs, link to the source and license, retain the supplied notices and indicate any changes. For example, if you crop the first wallpaper, you can use this credit.

> [A Single Shadow](https://github.com/mrboxs/omarchy-morrow-theme/blob/main/backgrounds/00-a-single-shadow.webp) © 2026–2027 [mrboxs](https://github.com/mrboxs) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · Cropped from the original.

The code that renders the artwork, along with configuration files such as the cursor maps, uses the [MIT License](../LICENSE).

## Brand identity

mrboxs reserves all rights to the Morrow name, logo, wordmark and brand identity. Both licenses exclude the `morrow-*` files in [brand](brand/), the [ASCII logo](../about.txt) and the `turn` entry in [Fastfetch artwork](../extras/fastfetch/artwork.json). The wallpaper and unlock animation titled *The Third Turn* remain under CC BY 4.0.

## Updating and keeping personal artwork

Keep personal backgrounds in `~/.config/omarchy/backgrounds/morrow/` so they survive updates and removal. Both methods share the theme directory. [Update](../README.md#update) the same way you installed Morrow. Omarchy can replace the entire directory on a fresh install.

Use `omarchy theme refresh` to reload the active theme without advancing the wallpaper. When you [switch away and back](../README.md#switch-back), Omarchy remembers the chosen file. Full also restores your previous cursor and screensaver settings when you leave Morrow. Use [Full removal](../README.md#2-full-removal) to clean up generated assets and hooks.

## The Third Turn

The longer arc follows the knight. The shorter one ends before the fairy completes the turn. Their shared point of light is the North Star.

| Use | Artwork |
| --- | --- |
| Symbol and About | [The Third Turn](brand/morrow-symbol.svg) and [ASCII logo](../about.txt) |
| Lock screen | [Moon Dial hall](../extras/lock/dial/hall.png), [clock](../extras/lock/dial/MoonDial.qml) and [The Third Turn unlock animation](../extras/lock/dial/third-turn.mp4) |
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

[One Shadow](../backgrounds/intros/00-a-single-shadow.mp4) opens the first wallpaper and [The Black Ribbon](../backgrounds/intros/01-the-black-ribbon.mp4) opens the second. Each [renderer](../extras/motion/README.md#rebuild-and-check-the-intros) uses its wallpaper as the only artwork. [The Third Turn](../extras/README.md#lock-screen) plays after a successful unlock with Full.

Keep the original WebP files intact. Run `python3 -B extras/test_theme.py -v` to check their names, dimensions and production SHA-256 digests. On Omarchy the same suite checks the first scene, wraparound and saved selections in a temporary profile.

[Optional integrations](../extras/README.md)
