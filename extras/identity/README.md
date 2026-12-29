# Aurelorn · Desktop identity

[Integrations](../README.md) · [28 cursor designs](../../assets/cursors/Aurelorn-Cursors.svg) · [Cursor hotspots](../../assets/cursors/hotspots.json) · [Palette](../../colors.toml)

## Try it on your desktop

| Component | What to check |
| --- | --- |
| Apps | Press **Super + Alt + Space**. Type `ter`, move through the results with the arrow keys, then press **Esc** to clear the search and **Esc** again to close Apps. **Super + Space** still opens the main menu. |
| High Gate screensaver | Run `~/.local/bin/omarchy-launch-screensaver force`. A glint travels from the lower left to the upper right over 3 seconds, then pauses for 9 seconds. Move the mouse to exit. |
| Cursors | Hover over a link to see Pointer. Drag an object that uses Grabbing to see a closed fist. For `progress`, a small hourglass appears beside the arrow. For `wait`, a large hourglass holds still for 2,080 ms, then turns 180° over 520 ms. |
| Zoom | When an app requests `zoom-in` or `zoom-out`, the gold magnifying glass shows a **+** or **−**. The hotspot sits at the center of the sign. The aliases `zoom_in` and `zoom_out` use the same designs. |
| Papercraft | Open Apps and compare Files with an app outside the icon set. Files keeps its Papercraft colors. Aurelorn tints the other app’s own icon in forest and gold, keeping its shape, shading and transparency. |
| Shibumi V1 | In numeric mode, **Super + 8** selects VIII and **Super + 0** selects X. A gold line marks the active workspace. Three red dots flag a workspace that needs attention. Workspaces above 10 keep their decimal labels. If the bar runs out of room, all labels switch back to decimal numbers. |

## Install

Install the base theme as `aurelorn` with [colors.toml](../../colors.toml) and [screensaver.txt](../../screensaver.txt) from this version. Select Papercraft in Omarchy to use the icon palette. The THPM Branding integration can also read the ASCII artwork from `screensaver.txt`.

Run the installer from the root of the full repository in an active Omarchy session. The reference setup uses Omarchy 4.6.3-1, Hyprland, Quickshell, Python 3.11 or later, Pillow (`python-pillow`), GSettings, and jq. For Roman numerals, enable the numeric workspace widget in Shibumi V1. The installer skips the widget if Shibumi is absent.

```sh
python3 -B extras/identity/install.py
```

If Aurelorn is active, the changes take effect immediately. Otherwise, choose Aurelorn from the theme menu. The `60-aurelorn-identity` hook runs on theme changes and at the start of each session. The installer leaves your wallpaper, idle settings, and **Stay Awake** status unchanged.

- **Apps and bar** use the local `aurelorn.dock` and `aurelorn.workspaces` plugins in `~/.config/omarchy/plugins/`. The installer builds them from the installed versions of Omarchy and Shibumi. Apps uses Omarchy’s application list and search. Dock pins and visibility follow `shell.json`. The original workspace service handles clicks, scrolling, and per-monitor numbering.
- **XCursor and Hyprcursor** install to `$XDG_DATA_HOME/icons/Aurelorn` or `~/.local/share/icons/Aurelorn`. All 28 designs use 24, 32, and 48 px images and matching hotspots from the [cursor assets](../../assets/cursors/). The transparent `blank` cursor is separate. The installer keeps the current cursor size. Reopen apps that cache cursors if you still see the previous theme.
- **Screensaver** uses `~/.local/bin/omarchy-launch-screensaver`. Check that `bash -lc 'command -v omarchy-launch-screensaver'` finds this file first. The separate `omarchy launch screensaver` command uses Omarchy’s built-in effect. Omarchy still controls screen locking. In the reference session, the screensaver starts after 150 seconds of inactivity and the screen locks after 300 seconds. **Stay Awake** suspends both timers.
- **Reduced motion** follows GSettings and Hyprland. The screensaver checks these preferences at launch. The installer checks them when building the cursors. Run `python3 -B extras/identity/install.py --static` to keep the hourglass still.
- **Fireflies** are available through [Cinematic motion](../motion/README.md). Its installer updates the existing screensaver without rebuilding the cursors or plugins. To refresh only the screensaver, run `python3 -B extras/identity/install.py --screensaver-only`.

## App icon tint

With Papercraft selected, Apps and the dock tint icons that Omarchy leaves in their original colors. Newly installed apps follow the same rule as soon as they appear. The effect also follows icons as you drag them. It leaves files on disk, icons inside applications and other shell surfaces unchanged.

The installer uses Qt’s shader compiler (`qt6-shadertools`) when available to map the original colors to the Aurelorn palette. Without it, Qt Quick applies a simpler gold tint. The Qt Quick software backend displays the original images. Selecting a different icon set or switching away from Aurelorn disables the effect.

## Cursor mappings

Both formats share the [same cursor names](cursors/build.py). Some apps use Qt names. Others request cursor shapes directly through Wayland.

| Action | Recognized names | Design |
| --- | --- | --- |
| Resize diagonally ↗↙ | `nesw-resize`, `size_bdiag`, `fd_double_arrow` | Resize NE |
| Resize diagonally ↖↘ | `nwse-resize`, `size_fdiag`, `bd_double_arrow` | Resize NW |
| Resize horizontally or vertically | `h_double_arrow`, `v_double_arrow` | Resize H or Resize V |
| Split columns or rows | `col-resize` and `split_h`, `row-resize` and `split_v` | Col Split or Row Split |
| Point up | `up_arrow`, `n-resize`, `top_side` | Up Arrow with the hotspot at the tip |
| Drag and drop | `dnd-copy`, `dnd-link`, `dnd-ask`, `dnd-none` | Copy, Alias, DND Ask, or No Drop |

On Wayland, Qt 6.12 maps `UpArrowCursor` to `n-resize`. You’ll also see a single arrow at the top edge of windows that request this shape. The `ns-resize` cursor keeps its double-headed arrow.

## Update or remove

If you add Shibumi V1 after installing Desktop Identity, rerun the installer while Aurelorn is active. It enables Roman numerals on a supported numeric workspace widget and keeps the original dock and cursor settings for restoration.

On a fresh profile without `~/.config/omarchy/shell.json`, the installer starts from Omarchy’s packaged defaults. When you switch away, it removes the generated file only if the restored settings still match those defaults. Your subsequent edits stay in place.

Run the installer again after updating Omarchy, Shibumi, or the design assets. If the shell still shows the previous QML version, run `omarchy restart shell` while the screen is unlocked. The installer stops if it encounters an unfamiliar plugin structure, personal files at the install location, or local edits to installed files.

When you switch away from Aurelorn, the hook restores the dock, widget, and cursor settings saved in `~/.local/state/omarchy/aurelorn-identity.json`. The screensaver launcher passes requests to Omarchy while another theme is active. To remove the local plugins, hook, launcher, and generated cursors, run this command from the repository root.

```sh
python3 -B extras/identity/install.py --remove
```

The base theme, Papercraft palette, and ASCII artwork remain available. Select another theme to change the active palette.

## Run checks without changing your session

```sh
python3 -B extras/identity/test_identity.py -v
python3 -B -m unittest discover -s extras/identity/workspaces -v
```
