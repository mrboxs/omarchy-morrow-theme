# Aurelorn integrations

The [complete installation](../README.md#install) already runs these integrations. Use the [complete uninstall](../README.md#uninstall) to restore your settings and remove the theme. The component instructions below are for maintenance on Omarchy 4.6.3-1. Run them from the repository root in an unlocked session.

| Guide | What you can set up and restore |
| --- | --- |
| [Desktop identity](identity/README.md) | Cursors, screensaver, app launcher and Roman numeral workspace labels |
| [Terminal and developer experience](terminal/README.md) | Starship, Neovim, Lazygit, btop, tmux, FZF and Herdr |
| [Cinematic motion](motion/README.md) | Window animations, transparency, blur and fireflies on the screensaver |
| [Application ecosystem](applications/README.md) | Spotify, Discord, Zen, Chromium, Obsidian, GTK and Qt |
| [Assets](../assets/README.md) | Logos, cursors, wallpapers and instructions for rebuilding The Dusk Gate intro |

## Fastfetch

Fastfetch uses green icons and labels for hardware, gold for system details and time, and teal for the desktop, terminal and font. The Terminal row shows the name and version Fastfetch detects in the current session.

Install Fastfetch and Python 3.11 or later. Use a Nerd Font for the icons. The commands below set up the [profile](fastfetch/config.jsonc), [data reader](fastfetch/render.py) and [theme hook](55-aurelorn-fastfetch).

```bash
profile="$HOME/.config/omarchy/aurelorn/fastfetch"
install -d "$profile"
install -m644 colors.toml about.txt extras/fastfetch/config.jsonc extras/fastfetch/render.py "$profile/"
omarchy hook install theme-set extras/55-aurelorn-fastfetch
bash "$HOME/.config/omarchy/hooks/theme-set.d/55-aurelorn-fastfetch" aurelorn
fastfetch
```

If special glyphs do not display correctly, try `AURELORN_ASCII=1 fastfetch`. The hook saves your previous profile at `~/.config/fastfetch/.pre-aurelorn.jsonc`. To uninstall, switch to another theme so the hook can restore that profile. Then remove only the `55-aurelorn-fastfetch` hook you installed above.

## Lock screen

The built-in lock screen uses the [theme colors](../shell.lock.toml). To add the [gold symbol](../assets/brand/aurelorn-symbol-gold.svg), run these commands while the desktop is unlocked.

```sh
extras/lock/install
omarchy-shell lock status
```

The [installer](lock/install) builds a local plugin from your installed version of Omarchy and verifies that the authentication service stays identical. Confirm that `passwordPam` is `true`. To return to the built-in service, run `omarchy plugin disable aurelorn.lock` while the desktop is unlocked, then check the lock status again. After an Omarchy update, check compatibility with `extras/lock/install --build "$(mktemp -d)/aurelorn.lock"`.

## Shibumi V1

If you already use the Shibumi V1 bar, this [hook](50-aurelorn-shibumi) sets the accent to bright gold and changes a glassy background to opaque while Aurelorn is active.

```sh
omarchy hook install theme-set extras/50-aurelorn-shibumi
bash "$HOME/.config/omarchy/hooks/theme-set.d/50-aurelorn-shibumi" aurelorn
```

Switch to another theme to restore your previous settings before removing the `50-aurelorn-shibumi` hook.

## VS Code

Start with the [standard theme](../vscode-theme.json). If your own One Dark rules override bold tokens, the [compatibility script](vscode-one-dark.py) can generate a variant with more specific selectors. Keep the output separate from the source file.

```sh
output=$(mktemp -d)
python3 -B extras/vscode-one-dark.py > "$output/vscode-theme.json"
```

To try the variant, replace `vscode-theme.json` in a separate local copy of the theme and reselect Aurelorn. To switch back, restore the original file and reselect the theme.

## Notification icons

Notification senders can use the `--image` option to display a [check mark](../notifications/success.svg), a [warning](../notifications/warning.svg) or a [disconnected icon](../notifications/disconnected.svg).

```sh
icons="$HOME/.local/state/omarchy/current/theme/notifications"
omarchy notification send -u normal --image "$icons/success.svg" "Download complete" "The Dusk Gate is in your Downloads folder."
```
