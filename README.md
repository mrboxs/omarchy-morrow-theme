# Morrow

*The day we left unwritten.*

<p align="center">
  <img src="assets/brand/morrow-storybook.png" width="100%" alt="Morrow · The Third Turn framed by Luna Lace">
</p>

<p align="center">
  <a href="#install"><strong>Install</strong></a>
  &nbsp;&nbsp; <a href="#update">Update</a>
  &nbsp;&nbsp; <a href="#remove">Remove</a>
  &nbsp;&nbsp; <a href="#desktop-showcase">Screenshots</a>
  &nbsp;&nbsp; <a href="#color-palette">Palette</a>
  &nbsp;&nbsp; <a href="#custom-cursors">Cursors</a>
  &nbsp;&nbsp; <a href="#wallpapers">Wallpapers</a>
  &nbsp;&nbsp; <a href="#setup-guides">Guides</a>
</p>

Morrow is a dark theme for [Omarchy](https://omarchy.org/). Nine 4K wallpapers tell the story of the Knight and the Fairy, beginning with their dance in *A Single Shadow*.

## Desktop showcase

Select any image to see Morrow at 1920 × 1080. The Omarchy theme picker uses the first screenshot. *After Hours* uses sample names and artwork to keep account details private.

<table>
  <tr>
    <td width="50%" align="center" valign="top">
      <a href="preview.png"><img src="assets/previews/thumbs/preview.webp" width="100%" alt="Fastfetch sits above Neovim on the left. The knight and fairy dance above btop on the right."></a><br>
      <strong>Morrow Workspace</strong><br><sub>Fastfetch · Neovim · btop</sub>
    </td>
    <td width="50%" align="center" valign="top">
      <a href="assets/previews/development.webp"><img src="assets/previews/thumbs/development.webp" width="100%" alt="VS Code shows the TypeScript behind Morrow Atlas. Foot displays nine chapter palettes above the commit history and diff in Lazygit."></a><br>
      <strong>Development</strong><br><sub>VS Code · Foot · Lazygit</sub>
    </td>
  </tr>
  <tr>
    <td align="center" valign="top">
      <a href="assets/previews/manuscript.webp"><img src="assets/previews/thumbs/manuscript.webp" width="100%" alt="Obsidian shows the winter journal from The Northern Watch. Zen shows the same chapter with a map of the bridge to the Southern Valley."></a><br>
      <strong>The Library</strong><br><sub>Obsidian · Zen Browser</sub>
    </td>
    <td align="center" valign="top">
      <a href="assets/previews/entertainment.webp"><img src="assets/previews/thumbs/entertainment.webp" width="100%" alt="Spotify’s queue and gold playback controls beside Discord’s Friends tab with three sample contacts online."></a><br>
      <strong>After Hours</strong><br><sub>Spotify · Discord via Vesktop</sub>
    </td>
  </tr>
  <tr>
    <td align="center" valign="top">
      <a href="assets/previews/desktop.webp"><img src="assets/previews/thumbs/desktop.webp" width="100%" alt="The Moonlit Arch menu frames the Apps selection in gold beside the dancing knight and fairy in A Single Shadow."></a><br>
      <strong>Moonlit Arch</strong><br><sub>Omarchy menu</sub>
    </td>
    <td align="center" valign="top">
      <a href="assets/previews/apps.webp"><img src="assets/previews/thumbs/apps.webp" width="100%" alt="Aether is selected in the Applications launcher, with four rows of violet and gold icons beneath the search field."></a><br>
      <strong>Borrowed Light</strong><br><sub>App launcher · Papercraft icons</sub>
    </td>
  </tr>
  <tr>
    <td align="center" valign="top">
      <a href="assets/previews/screensaver.webp"><img src="assets/previews/thumbs/screensaver.webp" width="100%" alt="Lavender and gold ASCII characters form a butterfly above the word Morrow, surrounded by stars."></a><br>
      <strong>Luna Wing</strong><br><sub>Animated screensaver</sub>
    </td>
    <td align="center" valign="top">
      <a href="assets/previews/lock.webp"><img src="assets/previews/thumbs/lock.webp" width="100%" alt="The moon separates the hours and minutes above the dancing couple. A gold password field sits below them."></a><br>
      <strong>Moon Dial</strong><br><sub>Lock screen</sub>
    </td>
  </tr>
</table>

<p align="center"><img src="assets/brand/luna-lace-divider.svg" width="224" alt=""></p>

## Color palette

<picture>
  <source media="(max-width: 760px)" srcset="assets/previews/palette-mobile.svg">
  <img src="assets/previews/palette.svg" width="100%" alt="Morrow’s 15 colors, with hex values for Wing Gold, Ink Purple, Pearl and six pairs of standard and bright terminal colors.">
</picture>

[Morrow’s palette](colors.toml) pairs pearl text with ink purple. The active window has an amethyst border using Omarchy’s default 2 px width. The inactive border returns to translucent gray. A gold cursor and gold menu text mark the current choice.

Foot and Ghostty use `bright_foreground` for both the cursor and ANSI 15, so bright white renders gold. Ordinary text and ANSI 7 stay pearl. Terminal selections use dark text on lavender. Neovim uses `#2F1C57` for Visual mode and `#3D3352` for completion. VS Code uses `#33264B` for selected code.

[Neovim](extras/terminal/README.md) and [VS Code](extras/README.md#vs-code) use One Dark’s token groups and font styles with Morrow’s palette. Functions are bold blue, keywords are bold amethyst and comments are italic.

## Custom cursors

<picture>
  <source media="(max-width: 760px)" srcset="assets/previews/cursors-mobile.svg">
  <img src="assets/cursors/Morrow-Cursors.svg" width="100%" alt="Morrow’s 28 cursors for pointing, selection, navigation, drag and drop, moving and resizing.">
</picture>

The [full install](#2-full-install) adds 28 designs at 24, 32 and 48 px for XCursor and Hyprcursor. A gold pulse crosses the wings of **Busy** while you wait. **Progress** keeps a small hourglass beside the arrow when you can still interact with the app. See the [cursor mappings](extras/identity/README.md#cursor-mappings).

## Wallpapers

[The Full Story](assets/README.md#wallpapers) follows the *Seven Years Earlier* sequence. A fresh profile opens with [A Single Shadow](backgrounds/00-a-single-shadow.webp). The next scene takes you back seven years to [The Black Ribbon](backgrounds/01-the-black-ribbon.webp). After [The Second Day](backgrounds/08-the-second-day.webp), the dance begins again.

The first two wallpapers open with silent four-second films. In [One Shadow](backgrounds/intros/00-a-single-shadow.mp4), light runs along the dancers’ shadow, catches the fairy’s wings and reaches the knight’s shoulder through their joined hands. In [The Black Ribbon](backgrounds/intros/01-the-black-ribbon.mp4), a gust carries an ember past the knight’s glove. The ribbon lifts, catches the light at the knot and settles against his sleeve.

Both films hold the original wallpaper for the last six frames. Use `omarchy theme bg intro disable` to go straight to the still, or `omarchy theme bg intro enable` to restore playback. See [playback and reduced motion](extras/motion/README.md#wallpaper-intros).

Run `omarchy theme bg next` to advance. Use `omarchy theme refresh` to reload without changing your wallpaper. Selecting the active theme again also advances the sequence. Omarchy remembers your choice when you switch away and return.

<p align="center"><img src="assets/brand/luna-lace-divider.svg" width="224" alt=""></p>

## Install

Choose one method. Both install Morrow in `~/.config/omarchy/themes/morrow`. Use the same method to [update](#update) or [remove](#remove) it.

| What you get | [1. Omarchy](#1-omarchy-install) | [2. Full](#2-full-install) |
| --- | :---: | :---: |
| Shell and terminal colors, VS Code, btop and Chromium palettes | ✓ | ✓ |
| Nine 4K wallpapers, two intros and static ASCII artwork | ✓ | ✓ |
| Moonlit Arch menu and launcher, custom dock, notifications and [Luna Lace on-screen displays](extras/identity/README.md#try-it-on-your-desktop) | — | ✓ |
| Moon Dial lock screen, Luna Wing animation and 28 cursors | — | ✓ |
| Fastfetch, window motion, terminal tools and [app integrations](#setup-guides) | — | ✓ |

### 1. Omarchy install

Omarchy replaces the existing Morrow directory. Back up local edits first. If you already use Full, follow [Full update](#2-full-update).

```sh
omarchy theme install https://github.com/mrboxs/omarchy-morrow-theme.git
```

### 2. Full install

Run the [installer](install) from an unlocked Omarchy desktop with Hyprland Lua and Omarchy Shell running. You’ll need Git, Python 3.11+, Pillow (`python-pillow`), jq, GSettings and Foot.

```sh
git clone https://github.com/mrboxs/omarchy-morrow-theme.git ~/.config/omarchy/themes/morrow &&
  ~/.config/omarchy/themes/morrow/install
```

**Already installed with Omarchy?** Switch to the theme you want Full to restore on removal, then run `~/.config/omarchy/themes/morrow/install` from the existing clone. Full records that choice when it activates Morrow.

If you keep a separate source checkout, run `./install` there instead of cloning again. See [how Full manages the installed copy](extras/README.md#installed-files). Reopen terminals and apps after setup.

## Update

### 1. Omarchy update

Omarchy updates **all user-installed Git themes**.

```sh
omarchy theme update
```

If Morrow is active, run `omarchy theme refresh` to apply the changes without advancing the wallpaper.

### 2. Full update

Run this in an unlocked session. Setup activates Morrow, updates its integrations and picks up new app profiles.

```sh
git -C ~/.config/omarchy/themes/morrow pull --ff-only &&
  ~/.config/omarchy/themes/morrow/install
```

For a separate source checkout, run `git pull --ff-only && ./install` there. Full remembers which theme to restore on removal. If Morrow is active, setup keeps the selected wallpaper unless the update removed that file.

Full update restores the built-in Omarchy menu button in its current position and keeps Moonlit Arch as the menu panel. A removed button stays off the bar. Upgrading from the old Morrow bar also restores your previous bar settings and removes the obsolete widgets and accent hook.

## Switch back

Run `omarchy theme list` to see your themes. Use `omarchy theme set "Tokyo Night"` to switch away and `omarchy theme set morrow` to return. Full releases its active settings on the way out and reapplies them on return. Both methods keep Morrow installed.

<a name="uninstall"></a>

## Remove

**If you ran the Full installer, use [Full removal](#2-full-removal).** Omarchy’s built-in command deletes the checkout, including the uninstaller, and leaves Full’s hooks and plugins behind.

### 1. Omarchy removal

Use this command only for the base theme. Back up local edits and remove any [components](extras/README.md#component-guides) you added manually.

```sh
omarchy theme remove morrow
```

Omarchy 4.6.3-1 switches to Tokyo Night if Morrow is active. Otherwise, your current theme stays selected.

### 2. Full removal

Keep the installed directory and [installation records](extras/README.md#installed-files) in place. Run the [uninstaller](uninstall) while the desktop is unlocked.

```sh
~/.config/omarchy/themes/morrow/uninstall
```

If Morrow is active, Full restores the recorded theme or falls back to the Omarchy default. If another theme is active, it stays selected. Full checks the lock provider, removes its integrations and saves a modified checkout under `~/.local/state/omarchy/backups/morrow-local.*/theme`. Reopen terminals and apps to load the restored settings.

## Integrations

The full installer configures compatible apps and profiles it finds on your system. Your existing bar keeps its widgets, layout and workspace labels.

- **Menu and Apps.** Press <kbd>Super</kbd> + <kbd>Space</kbd> for the menu or <kbd>Super</kbd> + <kbd>Alt</kbd> + <kbd>Space</kbd> for Apps. Select [Papercraft](extras/identity/README.md#app-icon-tint) for icon tinting.
- **Terminal.** Run [`fastfetch`](extras/README.md#fastfetch) at 110 columns or wider for the full **Winged Oath** illustration. Open Omarchy’s **About** window to see **The Third Turn**.
- **Music and chat.** Spotify needs Spicetify with the Omarchy theme. Discord styling needs Vesktop with QuickCSS and `vencord.theme.css` enabled. Check the [application requirements](extras/applications/README.md#application-requirements-and-limitations) for these clients, Zen and Obsidian.

### Setup guides

| Guide | What it adds |
| --- | --- |
| [Shell](extras/README.md) | Fastfetch, Moon Dial and The Third Turn |
| [Desktop identity](extras/identity/README.md) | Moonlit Arch, Luna Lace notifications and OSD, controls, dock, cursors and screensaver |
| [Terminal and editor](extras/terminal/README.md) | Luna Lace for Starship, Neovim, VS Code, btop, Lazygit, tmux, FZF and Herdr |
| [Motion](extras/motion/README.md) | Window transitions, terminal opacity and reduced motion |
| [Applications](extras/applications/README.md) | Spotify, Vesktop, Zen, Chromium, Obsidian, GTK and Qt |

## Compatibility

The [compatibility report](COMPATIBILITY.md) covers installation, upgrades and removal on Omarchy 4.6.3-1 with Hyprland 0.57.2, including coexistence with Aurelorn. See the [application test results](COMPATIBILITY.md#applications) for limits on Spotify and Discord. If setup reports a conflict, save your edits and follow the [recovery steps](COMPATIBILITY.md#switching-and-recovery) before retrying.

## Credits and license

[mrboxs](https://github.com/mrboxs) designed and developed Morrow for [Omarchy](https://omarchy.org/). Morrow builds on [Aurelorn](https://github.com/mrboxs/omarchy-aurelorn-theme) and adapts the One Dark highlighting rules from [Boxsmarchy](https://github.com/mrboxs/omarchy-boxsmarchy-theme) for Neovim and VS Code.

Thanks to David Heinemeier Hansson and the Omarchy contributors, Neil Jagdish Patel for [Omapager](https://github.com/omacom/omapager), and the [Quickshell](https://quickshell.org/) contributors.

| What you’re using | License |
| --- | --- |
| Morrow code, scripts, configuration and documentation | [MIT](LICENSE) |
| Original wallpapers, animations, cursors and illustrations | [CC BY 4.0](assets/CC-BY-4.0.txt) · [Artwork guide and example credit](assets/README.md#artwork-license) |
| Morrow logo, wordmark and brand identity | [All rights reserved](assets/README.md#brand-identity) |

Copyright © 2026–2027 mrboxs. See the [third-party notices](THIRD_PARTY_NOTICES.md) for Omarchy, Omapager and Boxsmarchy.

<p align="center">
  <a href="#desktop-showcase">Desktop</a> &nbsp; · &nbsp; <a href="#install">Install</a> &nbsp; · &nbsp; <a href="#setup-guides">Guides</a>
</p>
