# Aurelorn · Application ecosystem

[Integrations](../README.md) · [Palette](../../colors.toml) · [Cinematic motion](../motion/README.md)

## What to look for

| Application | How to check the theme |
| --- | --- |
| [Spotify](spotify/user.css) | Open the Queue. Play, pause and the progress bar use gold. The current track has a green background, light text and an audio indicator where the row layout supports it. Your Library and Queue keep their chosen widths. |
| [Discord via Vesktop](discord/quickCss.css) | Check the navigation and window controls in the 32 px title bar. Active channels and direct messages have a plain green background. Mentions and replies that notify you have a green background with a 2 px gold line on the left. Your own replies have no background or line. Hover over a reply to see a gold background and a green line. |
| [Zen Browser](zen/aurelorn.css) | Restart Zen and check the regular sidebar. Enable Compact Mode with hidden tabs, then hover over the window edge. A single Deep Forest panel should appear with no green layer extending past its corners. Move the pointer back onto the page to dismiss it. Active tabs and selected address suggestions have a plain green background. |
| [Chromium](../../chromium.theme) | The base color is Deep Forest (`16,25,24`). The active tab blends into the toolbar. Chromium derives the other colors, including the teal address bar focus ring on the tested version. Incognito mode, security icons, permissions and the new tab page keep their defaults. |
| [Obsidian](obsidian/aurelorn.css) | In a registered vault, check **Settings → Appearance → CSS snippets → aurelorn-manuscript**. Turn on dark mode. Compare the gold serif headings, italic quotes, links, search results and diamond dividers in Reading view and Live Preview. |
| [GTK 3](native/gtk-3.css), [GTK 4](native/gtk-4.css) and [Qt](native/qt.py) | In GTK, check for dark text on gold and red buttons. Controls that follow the theme show selected files or rows in green with light ivory text. Use **Tab** and **Shift + Tab** to check keyboard focus. |

## Install or update

Install the base theme as `aurelorn` first. Run the following command from the root of a full checkout. The installer requires Python 3.11 or later and uses the directory layout of Omarchy 4.6.3-1.

```sh
python3 -B extras/applications/install.py
```

The installer applies changes only to compatible profiles. It leaves your accounts untouched and does not install applications, stop playback or close windows. Run the same command again to update the assets.

Restart Zen to load `userChrome.css`. Spotify refreshes with `spicetify -n refresh` without restarting the client. If Vesktop already uses QuickCSS, press **Ctrl + R** if the changes do not appear. For other applications that still show the old theme, save your work and reopen them.

### Activation and manual refresh

The installer copies the assets to `~/.config/omarchy/aurelorn/applications/`. The `95-aurelorn-applications` hook runs after THPM on both `theme-set` and `post-boot`. It checks the active theme while holding Omarchy’s theme switch lock and ignores requests for a previous theme.

To refresh manually, for example after creating your first vault or enabling high contrast, run the hook directly.

```sh
bash ~/.config/omarchy/hooks/post-boot.d/95-aurelorn-applications
```

## Application requirements and limitations

- **Spotify.** Spicetify must use the `omarchy` theme with `inject_css = 1`. Aurelorn appends its block after your custom CSS and adjusts the local Boxsmarchy variables. THPM continues to manage `color.ini`. See the [Spicetify theme guide](https://spicetify.app/docs/customization/themes).
- **Vesktop.** The hook requires both QuickCSS and `vencord.theme.css` to be enabled. It uses Discord’s mention marker to highlight incoming replies. A reply may look like a regular message if the sender turns off the ping. Your plugin settings and Midnight theme stay intact. The installer does not install client mods or enable QuickCSS. The [Vencord FAQ](https://vencord.dev/support/) covers risks under Discord’s terms of service. Updates to Spotify or Discord may change the structure of the interface and require new CSS selectors.
- **Zen.** The installer looks for a single release profile in `profiles.ini` under Zen’s configuration directory or `~/.zen`. It skips Zen if several profiles match. The import comes before your custom rules. When needed, a block in `user.js` enables `toolkit.legacyUserProfileCustomizations.stylesheets` as described in the [Zen guide](https://docs.zen-browser.app/guides/live-editing). The installer leaves the profile’s `prefs.js` untouched. Zen may retain the value `true` after the block is removed. If you use no other custom CSS and want the default back, reset the preference in `about:config` and restart Zen.
- **Chromium.** Omarchy applies `chromium.theme` through [BrowserThemeColor](https://chromeenterprise.google/policies/browser-theme-color/). On the test system, the policy already used `#101918` and `BrowserColorScheme` followed the device setting. The theme file preserves that color. The integration leaves system policies and your default browser unchanged.
- **Obsidian.** Aurelorn adds a dark mode [CSS snippet](https://obsidian.md/help/snippets) to the existing list in registered vaults with a standard `.obsidian` directory. Your theme, plugins and Markdown files stay intact. The installer skips unregistered vaults and those with custom configuration paths. If you have no vaults yet, the assets remain available for the next refresh.
- **GTK and Qt.** GTK imports the extra CSS after THPM. The hook skips GTK and Qt when it detects system high contrast. qtengine reads the active and inactive selection groups in `qtengine.colors`. With Qt 6.12 and Fusion, `QPalette::Accent` follows the green `Highlight` color while `DecorationFocus` stays gold. [Folio](https://github.com/omacom/folio/blob/main/src/theme.cpp#L234-L236) reads the Omarchy palette directly. Version 0.8.7 shows a gold tint even when Qt selections are green. Aurelorn leaves Folio’s transparency profile unchanged.

## Removal and recovery

When you switch themes, the hook removes Aurelorn’s blocks and added snippets. Omarchy generates a new Qt palette. The local Chromium theme file stays in the Aurelorn theme directory.

To remove the integrations, run the installer with `--remove`.

```sh
python3 -B extras/applications/install.py --remove
```

The installer saves backups in `~/.local/state/omarchy/backups/aurelorn-applications.*`. **Keep the recovery journal at `~/.local/state/omarchy/aurelorn-applications.json` until you remove the integrations.**

If the installer detects your own files at an asset path or edits inside a marked block, it stops so you can review them. Keep custom CSS outside the markers. Save a copy of any personal changes before restoring the original block.

## Verification

```sh
python3 -B -m unittest discover -s extras/applications -v
python3 -B extras/applications/native/check-gtk.py
```

The installer tests use temporary directories, sample profiles and a stand-in for the Spicetify command. When Playwright and a local Chromium build are available, the selector tests run offline. They check colors and positions in sample layouts, including the height of Discord’s title bar.

The GTK check requires PyGObject, GTK 3 and 4, libadwaita and `xvfb-run`. Separate session tests use temporary Zen and Chromium profiles. You can run the checks without displaying Spotify or Discord accounts or opening personal notes.
