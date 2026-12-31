# Morrow integrations

The [full installer](../README.md#install) coordinates theme changes and rollback. Use the [full uninstaller](../README.md#uninstall) for cleanup. The component commands below are for maintenance.

## Inherited components

| Decision | Scope |
| --- | --- |
| Keep | The component builders, native lock service, reversible overlays and regression tests. Neovim and VS Code share One Dark’s token roles and font styles with Morrow’s colors. |
| Adapt | Morrow owns its theme directory, hooks, journals, backup names, terminal data, cursor theme and plugin IDs. The identity hook borrows a recognized Aurelorn screensaver link only while Morrow is active. |
| Replace later | The inherited gallery and release documentation remain reference material. |
| Retire | The Aurelorn wallpaper set and intro, shared installer targets, shared plugin IDs and the assumption that only the native lock can be restored. |

The [early hook](49-morrow-leave) releases Morrow's settings before Aurelorn's hooks run. The [late hook](lock/99-morrow-lock) selects the lock after the dock and shell views settle. The lock transition goes through the native service so only one provider owns authentication at a time. The previous plugin and its settings are recorded in `~/.local/state/omarchy/morrow-lock.json` during activation.

Run `python3 -B extras/test_theme.py -v` to check the base theme. The tests use the packaged Omarchy renderer, wallpaper commands and Hyprland configuration checker. The shell IPC and icon refresh commands are stubbed. The installer refreshes a valid selection and lets Omarchy choose again if a bundled wallpaper has been removed.

Run `python3 -B extras/test_setup.py -v` from the repository root. The coexistence tests extract Morrow's initial import from local Git history (`e6e4044`) and use temporary profiles, packaged Omarchy templates and simulated desktop commands. Upgrade tests start from the base theme (`ff4fab2`), desktop identity (`19fb324`), desktop (`0fa1310`, `894ba47`) and applications (`4d09449`). They check the saved provider, native lock service and removal of the previous bar integration. These cases skip when the required commit is missing.

| Guide | What you can set up and restore |
| --- | --- |
| [Desktop identity](identity/README.md) | Cursors, screensaver, menu, app launcher, dock, notifications and OSD |
| [Terminal and developer experience](terminal/README.md) | Starship, Neovim, [VS Code](#vs-code), Lazygit, btop, tmux, FZF and Herdr |
| [Luna Lace motion](motion/README.md) | Window animations, Foot transparency, reduced motion and the *One Shadow* intro |
| [Application ecosystem](applications/README.md) | Spotify, Discord, Zen, Chromium, Obsidian, GTK and Qt |
| [Assets](../assets/README.md) | The Full Story wallpapers and inherited artwork |

## Fastfetch

**The Winged Oath** pairs the North Star with luna moth wings. Gold icons mark the live Hardware, Software and Time rows. A full illustration fits at 110 columns, a smaller one at 72–109 columns and the wordmark alone below 72. The renderer wraps long values, numbers multiple GPUs and skips empty fields.

Omarchy’s **About** window uses **The Third Turn** and *The day we left unwritten.* through the same profile. The renderer recognizes the `omarchy-launch-about --render` caller on Linux without changing your personal branding files.

Install Fastfetch and Python 3.11 or later. Use a Nerd Font for the icons. The commands below set up the [profile](fastfetch/config.jsonc), [data reader](fastfetch/render.py) and [theme hook](55-morrow-fastfetch).

```bash
profile="$HOME/.config/omarchy/morrow/fastfetch"
install -d "$profile"
install -m644 colors.toml about.txt extras/fastfetch/artwork.json extras/fastfetch/config.jsonc extras/fastfetch/render.py "$profile/"
omarchy hook install theme-set extras/55-morrow-fastfetch
bash "$HOME/.config/omarchy/hooks/theme-set.d/55-morrow-fastfetch" morrow
fastfetch
```

Use `MORROW_ASCII=1 fastfetch` for plain glyphs or `NO_COLOR=1 fastfetch` to turn off colors. The hook saves your previous profile at `~/.config/fastfetch/.pre-morrow.jsonc`. To uninstall, switch to another theme so the hook can restore that profile. Then remove only the `55-morrow-fastfetch` hook you installed above.

## Lock screen

The [builder](lock/install) creates `morrow.lock` from the installed Omarchy lock. Moon Dial draws the live time around the moon. Omarchy still owns the masked input, error handling, PAM, fingerprint support and session lock. The build compares the two copies of `Service.qml` byte for byte.

[The Third Turn](lock/MorrowLock.qml) waits for Omarchy’s `unlocked` event before playing the bundled silent scene. The overlay ignores pointer and keyboard input and fades into the live desktop. The scene lasts 1.70 seconds with Qt Multimedia and H.264 playback. The Shell’s reduced motion mode uses a 150 ms fade. A separate timer removes the overlay even when playback fails.

An upgrade replaces an unchanged managed clone through the native provider while the session is unlocked. Leave personal changes in place until you have reviewed any installer conflict. To check a candidate without enabling it, use `extras/lock/install --build "$(mktemp -d)/morrow.lock"`. The full installer manages switching and restoration. Keep the previous lock plugin installed until you leave Morrow.

Qt can retain the previous plugin's file list after removal. The builder puts each revision's service, view and imports in a directory named for their contents. This lets a running Shell load Moon Dial even if it loaded an earlier Morrow release in the same session.

If a newly selected clone never registers its lock service, the installer checks that Hyprland still reports an unlocked session before restoring Omarchy Lock. It then verifies password authentication. A locked or unknown session stops recovery. An interrupted installation can be retried from this checkout once the native service is working. Keep the backup directory and the lock journal intact.

## VS Code

Omarchy loads the [standard Luna Lace theme](../vscode-theme.json). Its 19 TextMate rules cover 46 selectors. Those rules and the 26 semantic tokens follow [Boxsmarchy’s One Dark scopes and font styles](https://github.com/mrboxs/omarchy-boxsmarchy-theme/blob/dbaf4aa6c7e477d72260ec153eeaee8175a69533/vscode-theme.json). All nine syntax colors come from [Morrow’s palette](../colors.toml).

If your VS Code settings include `One Dark italic` and `One Dark italic reset`, they can turn bold keywords into italics and remove bold from operators. The [compatibility script](vscode-one-dark.py) adds 34 more specific selectors while keeping the same colors and font styles. It leaves your settings and extensions in place.

```sh
output=$(mktemp -d)
python3 -B extras/vscode-one-dark.py > "$output/vscode-theme.json"
```

To try the variant, replace `vscode-theme.json` in a separate local copy of the theme and reselect Morrow. To switch back, restore the original file and reselect the theme.

## Notification icons

Notification senders can use the `--image` option to display a [check mark](../notifications/success.svg), a [warning](../notifications/warning.svg) or a [disconnected icon](../notifications/disconnected.svg).

```sh
icons="$HOME/.local/state/omarchy/current/theme/notifications"
omarchy notification send -u normal --image "$icons/success.svg" "Download complete" "A Single Shadow is in your Downloads folder."
```
