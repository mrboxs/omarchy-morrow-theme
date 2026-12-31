# Morrow · Luna Lace for applications

[Integrations](../README.md) · [Palette](../../colors.toml) · [Luna Lace motion](../motion/README.md)

## What to look for

| Application | How to check the theme |
| --- | --- |
| [Spotify](spotify/user.css) | Open the Queue. Play, pause and the progress bar use gold. The current track has a purple background, gold title and lavender edge. Your Library and Queue keep their chosen widths. |
| [Discord via Vesktop](discord/quickCss.css) | Check the navigation and window controls in the 32 px title bar. Panels have 12 px gaps. Active channels and direct messages have a gold label and lavender edge. Mentions and replies that notify you have a 2 px gold line on the left. Your own replies have no background or line. Hover over a reply to see a gold background and a lavender line. Role colors stay with Discord. |
| [Zen Browser](zen/morrow.css) | Restart Zen and check the regular sidebar. Enable Compact Mode with hidden tabs, then hover over the window edge. A single violet panel should appear with no extra layer outside its corners. Move the pointer back onto the page to dismiss it. Active tabs and selected suggestions use a purple background. Morrow keeps your Compact Mode preferences. |
| [Chromium](../../chromium.theme) | The frame uses `31,26,47` (`#1F1A2F`). The active tab blends into the toolbar. Chromium derives the toolbar, address field and focus colors from the frame. Incognito mode, security icons, permissions and the new tab page keep their defaults. |
| [Obsidian](obsidian/morrow.css) | In a registered vault, check **Settings → Appearance → CSS snippets → morrow-manuscript**. Turn on dark mode. Compare the gold serif headings, italic quotes, links, search results and diamond dividers in Reading view and Live Preview. |
| [GTK 3](native/gtk-3.css), [GTK 4](native/gtk-4.css) and [Qt](native/qt.py) | In GTK, check for dark text on gold and red buttons. GTK rows use gold text on purple with a lavender marker. GTK text selections and Qt rows use dark text on lavender. Use **Tab** and **Shift + Tab** to check keyboard focus. |

## Install or update

The [Full install](../../README.md#2-full-install) includes these integrations. To add them separately, install the [base theme](../../README.md#1-omarchy-install) as `morrow` and run the following command from the repository root. The installer requires Python 3.11 or later and uses the directory layout of Omarchy 4.6.3-1.

```sh
python3 -B extras/applications/install.py
```

The installer applies changes only to compatible profiles. It leaves your accounts untouched and does not install applications, stop playback or close windows. Run the same command again to update the assets.

Restart Zen to load `userChrome.css`. Morrow runs `spicetify -n refresh` without restarting Spotify. If a Spotify update interrupts a refresh during a theme switch, the other apps still switch. Once Spicetify works again, run the hook below to retry. If Vesktop already uses QuickCSS, press **Ctrl + R** if the changes do not appear. For other applications that still show the old theme, save your work and reopen them.

### Activation and manual refresh

The installer copies the assets to `~/.config/omarchy/morrow/applications/`. The `95-morrow-applications` hook runs after THPM on both `theme-set` and `post-boot`. It checks the active theme while holding Omarchy’s theme switch lock and ignores requests for a previous theme.

To refresh manually, for example after creating your first vault or enabling high contrast, run the hook directly.

```sh
bash ~/.config/omarchy/hooks/post-boot.d/95-morrow-applications
```

## Application requirements and limitations

- **Spotify.** Spicetify must use the `omarchy` theme with `inject_css = 1`. Morrow appends its block after your custom CSS and adjusts the local Boxsmarchy variables. THPM continues to manage `color.ini`. See the [Spicetify theme guide](https://spicetify.app/docs/customization/themes).
- **Vesktop.** The hook requires both QuickCSS and `vencord.theme.css` to be enabled. It uses Discord’s mention marker to highlight incoming replies. A reply may look like a regular message if the sender turns off the ping. Your plugin settings and Midnight theme stay intact. The installer does not install client mods or enable QuickCSS. The [Vencord FAQ](https://vencord.dev/support/) covers risks under Discord’s terms of service. Updates to Spotify or Discord may change the structure of the interface and require new CSS selectors.
- **Zen.** The installer looks for a single release profile in `profiles.ini` under Zen’s configuration directory or `~/.zen`. It skips Zen if several profiles match or if the profile explicitly disables custom stylesheets. The import comes before your custom rules. When needed, a block in `user.js` enables `toolkit.legacyUserProfileCustomizations.stylesheets` as described in the [Zen guide](https://docs.zen-browser.app/guides/live-editing). The installer leaves the profile’s `prefs.js` untouched. Zen may retain the value `true` after the block is removed. If you use no other custom CSS and want the default back, reset the preference in `about:config` and restart Zen.
- **Chromium.** Omarchy applies `chromium.theme` through [BrowserThemeColor](https://chromeenterprise.google/policies/browser-theme-color/). Morrow supplies the RGB file. Omarchy handles policy updates and keeps your default browser.
- **Obsidian.** Morrow adds a dark mode [CSS snippet](https://obsidian.md/help/snippets) to the existing list in registered vaults with a standard `.obsidian` directory. Your theme, plugins and Markdown files stay intact. The installer skips unregistered vaults and those with custom configuration paths. If you have no vaults yet, the assets remain available for the next refresh.
- **GTK and Qt.** GTK imports the extra CSS after THPM. The hook skips GTK and Qt when it detects system high contrast. The [qtengine palette](native/qtengine.colors) sets active and inactive colors in Omarchy’s generated scheme. The hook skips private schemes and leaves the qtengine profile alone. In Qt 6.12 with Fusion, `QPalette::Accent` follows the lavender selection. Apps that read Omarchy’s palette directly can use a different accent.

## Removal and recovery

When you switch themes, the hook removes Morrow’s blocks and added snippets. Omarchy generates a new Qt palette. The local Chromium theme file stays in the Morrow theme directory.

Use [Full removal](../../README.md#2-full-removal) to remove Morrow and its integrations together. To remove only the application integrations, run the installer with `--remove`.

```sh
python3 -B extras/applications/install.py --remove
```

The installer saves backups in `~/.local/state/omarchy/backups/morrow-applications.*`. **Keep the recovery journal at `~/.local/state/omarchy/morrow-applications.json` until you remove the integrations.**

If the installer detects your own files at an asset path or edits inside a marked block, it stops so you can review them. Keep custom CSS outside the markers. Save a copy of any personal changes before restoring the original block.

## Verification

```sh
python3 -B -m unittest discover -s extras/applications -v
python3 -B extras/applications/native/check-gtk.py
```

The installer tests use temporary directories, sample profiles and a stand-in for the Spicetify command. When Playwright and a local Chromium build are available, the selector tests run offline. They check colors and positions in sample layouts, including the height of Discord’s title bar. They do not verify the current signed-in interfaces.

The GTK check requires PyGObject, GTK 3 and 4, libadwaita and `xvfb-run`. Separate session tests use temporary Zen and Chromium profiles. You can run the checks without displaying Spotify or Discord accounts or opening personal notes.
