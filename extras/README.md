# Morrow integrations

| Method | Install | Update | Remove |
| --- | --- | --- | --- |
| 1. Omarchy | [Base theme](../README.md#1-omarchy-install) | [Update Git themes](../README.md#1-omarchy-update) | [Remove the base theme](../README.md#1-omarchy-removal) |
| 2. Full | [Theme and integrations](../README.md#2-full-install) | [Update and rerun setup](../README.md#2-full-update) | [Restore settings and remove Morrow](../README.md#2-full-removal) |

The Omarchy command activates the standard theme files. Full also installs the integrations in this guide. Use the individual component commands only for maintenance. After running Full, use its uninstaller even if you have switched themes.

## Installed files

Both methods use `~/.config/omarchy/themes/morrow`. Run Full setup and removal in an unlocked Omarchy session. Keep the previous lock provider installed and leave the following files in place until cleanup finishes.

| Location | Purpose |
| --- | --- |
| `~/.local/state/omarchy/morrow-install.json` | Full records which theme to restore, hashes of managed files and which Shell layout sections existed before setup. |
| `~/.local/state/omarchy/morrow-*.json` | The integrations use their own records to restore the lock provider, desktop and application settings. |
| `~/.config/omarchy/morrow/` and `~/.local/share/morrow/terminal/` | Private configuration, renderers and terminal profiles. The terminal directory follows `XDG_DATA_HOME` when set. |
| `~/.config/omarchy/hooks/` and `~/.config/omarchy/plugins/` | Full installs Morrow’s theme and boot hooks alongside its Shell plugins. |

**Installed Git clone.** Run the installer and uninstaller from that clone. If you used Omarchy to install the base theme, select the theme you want back on removal, then run the existing `install` script to add Full.

**Separate source checkout.** When the theme directory is absent, `./install` copies the distribution files there and keeps Git history in your source checkout. Update the source checkout and rerun `./install` from it. Use `./uninstall` there or run the installed uninstaller. Removing the installed copy leaves the source checkout intact. If the destination already contains a Git clone, setup directs you to that clone.

## Switching and recovery

When you [switch away](../README.md#switch-back), the [early hook](49-morrow-leave) releases Morrow’s settings before the next theme’s hooks run. On return, the [late hook](lock/99-morrow-lock) selects Moon Dial after the dock and Shell views settle. The lock transition goes through Omarchy’s native service. The previous provider and its settings live in `~/.local/state/omarchy/morrow-lock.json`.

When switching from Aurelorn, Morrow recognizes Aurelorn’s screensaver link and saves its target. If the shell still points to Aurelorn’s generated prompt, Morrow reads the original Starship configuration. The [coexistence tests](test_setup.py) check that Aurelorn regains its own settings, cursor, Fastfetch profile and lock provider.

If setup stops at a conflict, copy your edits outside the managed path. Review the reported files and keep any recovery directory that setup prints. Once the conflict is resolved, retry the same operation. Full saves a changed theme checkout under `~/.local/state/omarchy/backups/morrow-local.*/theme` during removal. See the [recovery notes](../COMPATIBILITY.md#switching-and-recovery) and [lock checks](#lock-screen).

## Component guides

| Guide | What you can set up and restore |
| --- | --- |
| [Desktop identity](identity/README.md) | Cursors, screensaver, menu, app launcher, dock, notifications and OSD |
| [Terminal and developer experience](terminal/README.md) | Starship, Neovim, [VS Code](#vs-code), Lazygit, btop, tmux, FZF and Herdr |
| [Luna Lace motion](motion/README.md) | Window animations, Foot transparency, reduced motion and the first two wallpaper intros |
| [Application ecosystem](applications/README.md) | Spotify, Discord, Zen, Chromium, Obsidian, GTK and Qt |
| [Assets](../assets/README.md) | The Full Story wallpapers, Moon Dial artwork, Luna Wing and cursors |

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

Use `MORROW_ASCII=1 fastfetch` for plain glyphs or `NO_COLOR=1 fastfetch` to turn off colors. The hook saves your previous profile at `~/.config/fastfetch/.pre-morrow.jsonc`. [Full removal](../README.md#2-full-removal) handles the hook and profile. If you installed just Fastfetch manually, switch to another theme so the hook can restore your profile. Then remove only the `55-morrow-fastfetch` hook you installed above.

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

## Verification

Run the [theme and installer checks](../COMPATIBILITY.md#run-the-checks) from the repository root. The theme suite uses Omarchy’s packaged renderer and wallpaper commands. The installer suite runs real component scripts in temporary homes with simulated desktop services.

The coexistence tests use the initial Aurelorn import (`e6e4044`) from local Git history. Upgrade cases use `ff4fab2`, `19fb324`, `0fa1310`, `894ba47` and `4d09449`. The suite skips cases whose commits are missing. The [desktop report](../COMPATIBILITY.md#installation-and-removal) covers the separate clean installation and two upgrade runs with live desktop services.
