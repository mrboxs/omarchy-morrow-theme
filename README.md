# Morrow

*The day we left unwritten.*

> **Development checkout.** Morrow includes the [installer](#install), [palette](#color-palette), [wallpapers](#wallpapers), [desktop identity](extras/identity/README.md) and Luna Lace for [desktop motion](extras/motion/README.md), [development tools](extras/terminal/README.md) and [applications](extras/applications/README.md).

<p align="center">
  <img src="assets/brand/morrow-storybook.png" width="100%" alt="Morrow · The Third Turn framed by Luna Lace">
</p>

<p align="center">
  <a href="#install"><strong>Install</strong></a>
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

The [full install](#install) adds 28 designs at 24, 32 and 48 px for XCursor and Hyprcursor. A gold pulse crosses the wings of **Busy** while you wait. **Progress** keeps a small hourglass beside the arrow when you can still interact with the app. See the [cursor mappings](extras/identity/README.md#cursor-mappings).

## Wallpapers

[The Full Story](assets/README.md#wallpapers) follows the *Seven Years Earlier* sequence. A fresh profile opens with [A Single Shadow](backgrounds/00-a-single-shadow.webp). The next scene takes you back seven years to [The Black Ribbon](backgrounds/01-the-black-ribbon.webp). After [The Second Day](backgrounds/08-the-second-day.webp), the dance begins again.

Only *A Single Shadow* has a [four-second opening film](backgrounds/intros/00-a-single-shadow.mp4). Light runs along a single shadow, catches the fairy’s wings and reaches the knight’s shoulder through their joined hands. The last six frames hold the wallpaper. Use `omarchy theme bg intro disable` to go straight to the still, or `omarchy theme bg intro enable` to restore the film. See [playback and reduced motion](extras/motion/README.md#one-shadow).

Run `omarchy theme bg next` to advance. Use `omarchy theme refresh` to reload without changing your wallpaper. Selecting the active theme again also advances the sequence. Omarchy remembers your choice when you switch away and return.

<p align="center"><img src="assets/brand/luna-lace-divider.svg" width="224" alt=""></p>

## Install

Use the local checkout containing the Morrow installer. The original import at `e6e4044` still targets Aurelorn. To test the lifecycle in a temporary home without connecting to an active desktop, run `python3 -B extras/test_setup.py -v`.

The full [installer](install) requires an unlocked Omarchy session, Hyprland Lua, Omarchy Shell, Python 3.11+, Pillow, Git, jq, GSettings and Foot. From this checkout, `./install` installs to `~/.config/omarchy/themes/morrow`. Keep `~/.local/state/omarchy/morrow-install.json` and the integration journals for removal.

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

## Update

Run `./install` again from the updated checkout. Reinstalling while Morrow is active keeps your current wallpaper and preserves the original theme choice for removal. If the update removed the selected wallpaper from the collection, Omarchy picks the first available image.

Upgrading from a version with Morrow bar widgets restores the previous bar settings and removes the old Morrow widgets and accent hook. Keep the installation journals in place until the upgrade finishes.

## Switch back

Run `omarchy theme list` to find your previous theme. For example, `omarchy theme set "Tokyo Night"` switches to Tokyo Night.

Switching keeps the integrations installed for your next visit. To remove everything, use [Uninstall](#uninstall).

## Uninstall

Use `./uninstall` from this checkout or `~/.config/omarchy/themes/morrow/uninstall` from the installed copy in an unlocked session. Leave the installed directory in place until cleanup finishes.

If Morrow is active, the [uninstaller](uninstall) restores the previous theme or falls back to the Omarchy default. If another theme is active, it stays selected. The uninstaller checks the active lock provider before removing Morrow's plugin. It preserves a modified checkout under `~/.local/state/omarchy/backups/morrow-local.*/theme`.

## Compatibility

The [compatibility report](COMPATIBILITY.md) covers installation, upgrades and removal on Omarchy 4.6.3-1 with Hyprland 0.57.2, including coexistence with Aurelorn. See the [application test results](COMPATIBILITY.md#applications) for limits on Spotify and Discord. If setup reports a conflict, save your edits and follow the [recovery steps](COMPATIBILITY.md#switching-and-recovery) before retrying.

## Credits and license

Morrow is a theme by [mrboxs](https://github.com/mrboxs) for [Omarchy](https://omarchy.org/). See the [asset guide](assets/README.md) for the wallpaper collection and inherited artwork.

This repository does not specify a license for the code or artwork.

<p align="center">
  <a href="#desktop-showcase">Desktop</a> &nbsp; · &nbsp; <a href="#install">Install</a> &nbsp; · &nbsp; <a href="#setup-guides">Guides</a>
</p>
