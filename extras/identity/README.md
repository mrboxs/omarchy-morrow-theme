# Morrow · Desktop identity

[Integrations](../README.md) · [28 cursor designs](../../assets/cursors/Morrow-Cursors.svg) · [Cursor hotspots](../../assets/cursors/hotspots.json) · [Palette](../../colors.toml)

## Try it on your desktop

| Component | What to check |
| --- | --- |
| Apps | Press **Super + Alt + Space**. Type `ter`, move through the results with the arrow keys, then press **Esc** to clear the search and **Esc** again to close Apps. **Super + Space** still opens the main menu. |
| Luna Wing | Run `~/.local/bin/omarchy-launch-screensaver force`. The wings beat three times and two waves of light travel outward every 12 seconds. Press a key, click, scroll or move the pointer to exit. |
| Cursors | Hover over a link for Pointer. Drag an object to see the cuff on Grab and Grabbing. Busy (`wait`) pulses across the moth’s wings. Progress (`progress`) shows a small hourglass next to the arrow. |
| Zoom | When an app requests `zoom-in` or `zoom-out`, the gold magnifying glass shows a **+** or **−**. The hotspot sits at the center of the sign. The aliases `zoom_in` and `zoom_out` use the same designs. |
| Papercraft | Open Apps and compare Files with an app outside the icon set. Files uses the Borrowed Light violet-to-gold gradient. The other icon keeps its shape, shading and transparency under a matching tint. |
| Night Watch | The 35 px Shibumi V1 bar displays I through V. The active workspace has a gold line. Three rose dots indicate urgency. A long track title stays within the player. |
| Moonlit Arch | Open the left menu with the crest. The launcher shows 15 apps per page. Use **Page Up**, **Page Down**, arrow keys, **Enter** and **Esc**. |
| Luna Lace | Click the clock for the calendar. Use the arrow keys to move a day or week, **Page Up** and **Page Down** to change months and **Home** to return to today. Press **Esc** or click outside to close a panel. |
| Audio | Click the speaker for output, microphone and playback. Use **Tab** to focus a control. On a channel use **Left** or **Right** to change the level and **Space** to mute. The device row cycles outputs. Middle-click the speaker to toggle mute. |
| Battery | Click the battery for remaining time, draw, health and cycles. A dash indicates missing sensor data. |
| Moonrise | Hover over a Night Watch control for 350 ms or a panel button for 400 ms. Hints stay within the screen. |

## Install

Install the base theme as `morrow` with [colors.toml](../../colors.toml) and [screensaver.txt](../../screensaver.txt) from this version. Select Papercraft in Omarchy to use the icon palette. The THPM Branding integration can also read the ASCII artwork from `screensaver.txt`.

Run the installer from the root of the full repository in an active Omarchy session. The reference setup uses Omarchy 4.6.3-1, Hyprland, Quickshell, Python 3.11 or later, Pillow (`python-pillow`), GSettings, and jq. For Roman numerals, enable the numeric workspace widget in Shibumi V1. The installer skips the widget if Shibumi is absent.

```sh
python3 -B extras/identity/install.py
```

If Morrow is active, the changes take effect immediately. Otherwise, choose Morrow from the theme menu. The `60-morrow-identity` hook runs on theme changes and at the start of each session. The installer leaves your wallpaper, idle settings, and **Stay Awake** status unchanged.

- **Shell views** live in `~/.config/omarchy/plugins/`. The builder adapts the installed menu, dock, notifications and OSD in a staging directory. It keeps native app launching, notification actions and delivery rules. Disabled providers and existing clones keep their settings. The bundled artwork needs no external study directory.
- **Night Watch** uses Shibumi’s top bar in V1 with numeric workspaces. It keeps the suite’s telemetry and workspace services. A protected layout or a custom layout without the centered clock keeps its group order. Missing devices leave the corresponding readings blank. The dock keeps its existing pins and visibility.
- **XCursor and Hyprcursor** install to `$XDG_DATA_HOME/icons/Morrow` or `~/.local/share/icons/Morrow`. All 28 designs use 24, 32, and 48 px images and matching hotspots from the [cursor assets](../../assets/cursors/). With a custom data directory, a compatibility link under `~/.local/share/icons` lets Hyprcursor find the same files. The transparent `blank` cursor is separate. The installer keeps the current cursor size. Reopen apps that cache cursors if you still see the previous theme.
- **Screensaver** uses `~/.local/bin/omarchy-launch-screensaver`. Check that `bash -lc 'command -v omarchy-launch-screensaver'` finds this file first. The separate `omarchy launch screensaver` command uses Omarchy’s built-in effect. Omarchy still controls screen locking. In the reference session, the screensaver starts after 150 seconds of inactivity and the screen locks after 300 seconds. **Stay Awake** suspends both timers.
- **Reduced motion** follows GSettings and Hyprland. The screensaver checks both at launch and holds frame 14 if either disables animations. Very small panels display a static wordmark. The installer checks the same preferences when building the cursors. Run `python3 -B extras/identity/install.py --static` to keep Busy still.
- **Refresh** just the [Luna Wing scene](screensaver/LunaWing.qml) with `python3 -B extras/identity/install.py --screensaver-only`. Omarchy controls idle timing. The scene exits when another theme takes over.

## App icon tint

With Papercraft selected, Apps and the dock tint icons that Omarchy leaves in their original colors. Newly installed apps follow the same rule as soon as they appear. The effect also follows icons as you drag them. It leaves files on disk, icons inside applications and other shell surfaces unchanged.

[Borrowed Light](../../colors.toml) supplies the nine Papercraft colors. The [tint](apps/IconTint.qml) maps other icons to five shades of violet and gold. The installer compiles the [shader](apps/icon-tint.frag) with Qt’s `qsb` when available and ships a precompiled copy for systems without Qt developer tools. The Qt Quick software backend displays original images. Selecting another icon set or switching away from Morrow disables the effect.

## Cursor mappings

Both formats share the [28 designs and 136 aliases](../../assets/cursors/cursor-map.json). Some apps use Qt names. Others request cursor shapes directly through Wayland.

| Action | Recognized names | Design |
| --- | --- | --- |
| Wait | `wait`, `watch`, `clock` | Busy, 16 frames at 100 ms each. Its historical hotspot slot is `Hourglass`. |
| Work in the background | `progress`, `busy`, `left_ptr_watch` | Progress, with a fixed hourglass badge |
| Resize diagonally ↗↙ | `nesw-resize`, `size_bdiag`, `fd_double_arrow` | Resize NE |
| Resize diagonally ↖↘ | `nwse-resize`, `size_fdiag`, `bd_double_arrow` | Resize NW |
| Resize horizontally or vertically | `h_double_arrow`, `v_double_arrow` | Resize H or Resize V |
| Split columns or rows | `col-resize` and `split_h`, `row-resize` and `split_v` | Col Split or Row Split |
| Point up | `up_arrow`, `n-resize`, `top_side` | Up Arrow with the hotspot at the tip |
| Drag and drop | `dnd-copy`, `dnd-link`, `dnd-ask`, `dnd-none` | Copy, Alias, DND Ask, or No Drop |

On Wayland, Qt 6.12 maps `UpArrowCursor` to `n-resize`. You’ll also see a single arrow at the top edge of windows that request this shape. The `ns-resize` cursor keeps its double-headed arrow.

## Update or remove

If you add Shibumi V1 after installing Desktop Identity, rerun the installer while Morrow is active. It enables Roman numerals on a supported numeric workspace widget and keeps the original dock and cursor settings for restoration.

On a fresh profile without `~/.config/omarchy/shell.json`, the installer starts from Omarchy’s packaged defaults. When you switch away, it removes the generated file only if the restored settings still match those defaults. Your subsequent edits stay in place.

Run the installer again after updating Omarchy, Shibumi, or the design assets. If the shell still shows the previous QML version, run `omarchy restart shell` while the screen is unlocked. The installer stops if it encounters an unfamiliar plugin structure, personal files at the install location, or local edits to installed files.

When you switch away from Morrow, the hook restores the provider, dock, widget and cursor settings saved in `~/.local/state/omarchy/morrow-identity.json`. The hook restores the previous screensaver link if the launcher still belongs to Morrow. To remove the local plugins, hook, launcher, and generated cursors, run this command from the repository root.

```sh
python3 -B extras/identity/install.py --remove
```

The base theme, Papercraft palette, and ASCII artwork remain available. Select another theme to change the active palette.

## Run checks without changing your session

```sh
python3 -B extras/identity/test_identity.py -v
python3 -B extras/identity/test_desktop.py -v
python3 -B extras/fastfetch/test_render.py -v
QT_QUICK_BACKEND=software /usr/lib/qt6/bin/qmltestrunner -platform offscreen -input extras/identity/test_luna_wing.qml
python3 -B -m unittest discover -s extras/identity/workspaces -v
```
