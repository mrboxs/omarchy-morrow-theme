# Morrow · Cinematic motion

[Integrations](../README.md) · [Hyprland profile](motion.lua) · [Foot background](foot.py) · [Luna Wing](../identity/screensaver/LunaWing.qml)

## Try it on your desktop

| Action | What to expect in Transparent mode |
| --- | --- |
| Open and close Foot | The window grows from 96% to full size over 240 ms. Text fades in over 140 ms. On close, the window shrinks to 97% and fades out over 160 ms. |
| Tile two windows and switch focus | Windows move into place over 180 ms. Borders shift between teal and gold over 120 ms. |
| Switch workspaces 1 → 2 → 1 | Windows slide 6% over 220 ms. The bar and wallpaper stay still. The special workspace console still enters from above and exits below. |
| Open Neovim or Herdr in a new Foot window | With the blur settings below, the Deep Forest background is 80% opaque. Text, selections and the cursor stay sharp. Toggle fullscreen to see the background turn fully opaque, then switch back. |
| Tile Zen and Chromium, then maximize Chromium | Type in the address bar and right-click a link. The text stays visible and both popups keep their shadows without black rectangles. Check the link menu in fullscreen and again after returning to the tiled layout. |
| Move focus away from Folio or OmaWrite | The whole window is 85% opaque when focused and 90% when unfocused. Fullscreen windows are 100% opaque. |
| Run `~/.local/bin/omarchy-launch-screensaver force` | Luna Wing flaps three times in a 12-second loop. Press a key, click, scroll or move the mouse to exit. |

## Install and remove

Use the `morrow` base theme and run the commands from the root of a full repository checkout. The reference setup uses Omarchy 4.6.3-1, Hyprland 0.57.2 with Lua configuration, Foot 1.28, Python 3.11+, GSettings and Quickshell.

The window profile works on its own. For the screensaver, install [Desktop Identity](../identity/README.md). If you already have it, the motion installer refreshes only the screensaver files that Desktop Identity manages.

```sh
python3 -B extras/motion/install.py
```

The installer validates the proposed configuration with `Hyprland --verify-config` and backs up your files under `~/.local/state/omarchy/backups/morrow-motion.*` before changing them. In a running Hyprland session, it reloads the configuration and checks `hyprctl configerrors`. If the reload fails, it restores the previous profile. Run the same command again to update.

If the checker exits on SIGSEGV before it reports a parsing result, the installer retries once. A configuration error or a second failure stops setup before it changes your files. The error message includes the checker’s output and exit status.

**Open a new Foot window once** to load the background color matching mode. Omarchy updates colors and alpha in existing terminals.

To remove Cinematic Motion, run the command below. It removes the Morrow block from `~/.config/hypr/looknfeel.lua` and the alpha settings that Morrow manages. Desktop Identity stays installed. Luna Wing runs independently of window animations.

```sh
python3 -B extras/motion/install.py --remove
```

## How the profile respects your settings

- **Theme.** When Hyprland loads its configuration, the profile in `~/.config/omarchy/morrow/motion/` reads the active theme name. Other themes keep their own rules and color files. When you switch back to Morrow or change window modes, Hyprland syncs Foot automatically after reloading. No extra daemon or shortcut is needed.
- **Transparency.** Choose **Transparent** for Morrow’s effects. Omarchy controls **Opaque** and **Glassy**. In Transparent mode, Foot sets its own background alpha. The sync script validates the proposed configuration with `foot -C` before updating a single marked block in `~/.local/state/omarchy/current/theme/foot.ini`. Your own alpha settings in that file take precedence. As in the default Omarchy setup, your main Foot configuration must include the active theme’s color file.
- **Blur.** The profile uses your existing system blur settings. The reference setup uses the Glassy dock with a blur radius of 4, two passes and brightness set to 0.75. For readability, Foot increases background opacity to 94% if system blur is off, if Foot does not request blur, or if blur brightness exceeds 0.75. The profile leaves blur off if you disabled it.
- **Maximized and fullscreen windows.** Hyprland applies 100% window opacity while preserving the transparency that apps use for menus and address suggestions. Morrow forces opaque buffers only for terminals in these two modes and for recognized password and authentication windows in any mode.
- **Reduced motion.** The profile follows Omarchy’s **Animations** setting. If you change `org.gnome.desktop.interface enable-animations` directly through GSettings, run `hyprctl reload` so Hyprland reads the new value. The screensaver checks it on every launch. Reduced motion shows a still Luna Wing. Compact mode shows a static wordmark.
- **Desktop.** Your wallpaper, intro, wallpaper transitions, idle timeout, Stay Awake setting, menu, dock and gestures stay as configured.

## Verification

```sh
python3 -B -m unittest discover -s extras/motion -vb
python3 -B -m unittest discover -s extras/identity -v
lua extras/motion/test_profile.lua
QT_QUICK_BACKEND=software /usr/lib/qt6/bin/qmltestrunner -platform offscreen -input extras/identity/test_luna_wing.qml
hyprctl configerrors
foot -C
```

Rendering tests ran in a separate Hyprland session on headless Sway at 1366 × 768 and scale 1. Each wallpaper was center-cropped to fill the display behind an empty Foot window with its cursor hidden. The tests compared Aurelorn’s text colors against every background pixel in the inner 1340 × 742 area of the compositor capture.

At 80% background opacity with blur, *Path of Roots* had the lowest contrast of the nine wallpapers. Warm Ivory measured 10.01∶1, Antique Gold 5.72∶1, comments 4.27∶1 and Burnt Copper 3.88∶1. Comments can be harder to read over bright areas. Against a white backdrop, comments measured 3.59∶1. See the [terminal contrast results](../../COMPATIBILITY.md#terminal-contrast) for the 4K measurements and the fallback without blur.

See the Hyprland 0.57 documentation for [animations](https://wiki.hypr.land/0.57.0/configuring/core/animations/), [window rules](https://wiki.hypr.land/0.57.0/configuring/core/rules/window-rules/) and [blur settings](https://wiki.hypr.land/0.57.0/configuring/core/config-options/).
