# Morrow · Luna Lace

[Integrations](../README.md) · [Hyprland profile](motion.lua) · [Foot background](foot.py) · [Wallpaper intros](#wallpaper-intros)

## Window motion

| Action | Luna Lace |
| --- | --- |
| Open a window | Grow from 96% to full size over 240 ms. Fade in over the first 140 ms. |
| Close it | Shrink to 97% and fade out over 160 ms. |
| Tile a second window | Reflow the layout over 180 ms. |
| Switch focus | Change the border over 120 ms. Morrow uses amethyst `#BF9BFF` and inactive `rgba(595959aa)` at Omarchy’s default 2 px. |
| Switch workspaces | Slide horizontally by 6% with a 220 ms crossfade. The wallpaper and bar stay in place. |

The [full installer](../../README.md#2-full-install) includes this profile. For maintenance, run `python3 -B extras/motion/install.py` from a checkout with the Morrow base theme installed. Use `--remove` to remove just the window profile. Both install methods include the two opening films with the wallpapers.

The installer checks the proposed configuration with `Hyprland --verify-config`, saves a backup under `~/.local/state/omarchy/backups/morrow-motion.*` and adds a marked block to `~/.config/hypr/looknfeel.lua`. In a running session it reloads the configuration and checks for errors. A failed reload restores the previous profile. The checker retries once if Hyprland exits on SIGSEGV before reporting a parsing result.

The profile reads the active theme whenever Hyprland loads its configuration. Other themes keep their own rules. To turn off motion, use Omarchy’s **Animations** setting. The profile also checks Hyprland’s global animation setting and the GSettings key `org.gnome.desktop.interface enable-animations` on reload. It leaves the bar, gestures, wallpaper selection, intro preference and unlock animation alone.

## Transparency

Open a new Foot window after installing or upgrading. Omarchy can refresh a running terminal’s colors and alpha, but Foot reads its alpha mode and blur request at launch.

- **Transparent.** Foot draws its default background at 86% opacity with dark blur. Its window stays at 100% compositor opacity. Text, selections and explicitly painted backgrounds stay solid. Omarchy’s Neovim transparency lets the editor use the terminal background. A custom editor background stays opaque. For btop, use Omarchy’s `theme_background = true` and the `current` theme. The dedicated btop window also has solid padding.
- **Blur.** On the Glassy dock profile, Hyprland uses size 4, two passes and brightness 0.75. A black-to-white edge behind Foot at scale 1 measured about 8.5 px of Gaussian blur in the 8 px CSS study’s units. Sizes 3 and 5 measured about 6.4 and 10.5 px. Morrow keeps those settings under Omarchy’s control. Foot uses a denser 94% background when blur is off, unavailable, brighter than 0.75 or disabled in the generated Foot colors.
- **Opaque and Glassy.** Omarchy controls both modes. Morrow removes its Foot block and leaves the window opacity rules to Omarchy. A personal alpha or alpha mode in the generated theme file takes precedence. The default Foot profile includes that file.
- **Maximize and fullscreen.** In Transparent mode, compositor opacity returns to 100% while applications retain their own alpha channel for address suggestions and menus. Morrow limits the [Hyprland rule](https://wiki.hypr.land/0.57.0/configuring/core/rules/window-rules/) `force_rgbx` to terminal buffers in these states, the dedicated btop terminal and recognized authentication windows. On return to tiling, ordinary Foot windows recover their background alpha.

## Wallpaper intros

Omarchy looks for a matching filename stem in the wallpaper’s `intros/` subdirectory. Omarchy Shell and OWE play the clip once and return to the WebP. On a fresh profile, `omarchy theme bg next` moves from *A Single Shadow* to *The Black Ribbon*. The remaining seven wallpapers are stills. A saved selection survives a refresh or theme switch.

| Wallpaper | Silent 4K intro | Renderer |
| --- | --- | --- |
| [A Single Shadow](../../backgrounds/00-a-single-shadow.webp) | [One Shadow](../../backgrounds/intros/00-a-single-shadow.mp4) | [intro.py](intro.py) |
| [The Black Ribbon](../../backgrounds/01-the-black-ribbon.webp) | [The Black Ribbon](../../backgrounds/intros/01-the-black-ribbon.mp4) | [ribbon.py](ribbon.py) |

Use `omarchy theme bg intro disable` to show the still immediately, or `omarchy theme bg intro enable` to allow playback again. Omarchy also skips the intro when Hyprland animations are off. The separate [The Third Turn](../lock/dial/third-turn.mp4) scene belongs to Moon Dial.

### One Shadow

Light falls at the dancers’ feet, follows the shadow to the left and traces the luna wing as the hall brightens. The gold reflection reaches the linked hands and the knight’s shoulder before fading.

### The Black Ribbon

The moon and the campfire light the opening frame. A gust bends the flame and carries a single ember past the knight’s glove and gold braid. The two ends of the ribbon lift at different speeds while the knot stays fixed. The ember fades above the knot and the frayed hem falls back against the sleeve.

### Rebuild and check the intros

Both clips ship ready to play. Each renderer reads its own WebP and replaces only the matching MP4 after encoding succeeds. Run either renderer from the repository root with Python 3.11+, Pillow with WebP support and FFmpeg with libx264.

```sh
python3 -B extras/motion/intro.py
python3 -B extras/motion/ribbon.py
```

Run the checks from the same directory.

```sh
python3 -B -m unittest discover -s extras/motion -vb
lua extras/motion/test_profile.lua
python3 -B extras/test_theme.py -v
python3 -B extras/test_setup.py -v
```

Both films keep the camera fixed. Frames 90–95 at 24 fps use the original RGB pixels. A keyframe begins this final quarter second. The shared encoder uses H.264, limited-range BT.709 and 4:2:0 chroma.

[The clip tests](test_intro.py) use FFmpeg and FFprobe to check both streams, the moving highlights, the ribbon’s hem and the decoded holds. For each film they check all six frame hashes and compare the image and four local regions to the WebP. The encoded frame can differ slightly from the source, especially along fine gold lines. [Theme tests](../test_theme.py) run the packaged Omarchy commands with a temporary home and stubbed desktop IPC. They verify the nine original hashes, both intro pairings, intro preferences, saved choices and wraparound.

[Installer tests](../test_setup.py) use a simulated desktop. The upgrade from `4d09449` forces a failure after the new profile loads, checks the restored Foot settings and plugin order, then retries the upgrade and removes the package. The test compares the bar settings and Moon Dial unlock movie with the previous version.

### Desktop checks

Use a disposable session with separate home, XDG directories, D-Bus, Wayland, compositor IPC and test input. The reference run used Omarchy 4.6.3-1, Hyprland 0.57.2, Foot 1.28 and OWE 0.2.20 at 1366 × 768 and 1920 × 1080, scale 1.

1. Inspect `hyprctl -j animations` and `hyprctl configerrors`. Open two windows, change focus, switch workspaces and close each window. Check Foot, Neovim and btop in Transparent mode. Toggle Opaque, Glassy and reduced motion, then restore the original settings.
2. Maximize Chromium beside a tiled editor. Type in the address bar and open a link’s context menu. Inspect text and shadows. Repeat the context menu in fullscreen and both popups after returning to tiling. Check that Foot becomes solid in both enlarged states.
3. Start OWE and the shell with the first wallpaper selected. Check `owe status` for a successful intro and the return to the shell. Record the final hold through the switch to the still. Compare fixed landmarks and brightness away from the bar and dock. Advance to *The Black Ribbon* and repeat the playback check. Advance again to confirm *The Northern Watch* opens as a still.
4. Repeat with intros disabled, animations disabled and a damaged clip in the disposable copy. Check that the WebP remains usable and the next selection succeeds. Switch themes, return and remove Motion to verify the previous settings.

### Reference measurements

Each clip’s six decoded hold frames were identical to one another. The BT.709 conversion in the clip test gave the following results against each original WebP. Encoder versions and decoder rounding can affect these figures.

| Intro | Mean absolute RGB error (0–255) | PSNR |
| --- | ---: | ---: |
| One Shadow | 0.915 | 45.44 dB |
| The Black Ribbon | 0.954 | 44.52 dB |

The original *One Shadow* desktop test used Python 3.14.10, Pillow 13.0.0 and FFmpeg 9.1 for the production render.

| Nested output | Handoff samples | Largest mean RGB change between samples | Best alignment |
| --- | ---: | ---: | --- |
| 1366 × 768 | 303 | 0.540 / 255 | No shift |
| 1920 × 1080 | 252 | 0.389 / 255 | No shift |

The capture started when OWE selected the renderer. The comparison used samples from 4.25 seconds through the return to the shell. For brightness, sample every other pixel, crop to the middle 9–88% of the screen height, resize to 160 × 70 and average absolute RGB differences between successive captures. For alignment, compare the hold and still against the final capture at offsets of up to one sampled pixel in each direction, excluding the bar and dock. Capture intervals varied. These measurements cover the nested sessions only.
