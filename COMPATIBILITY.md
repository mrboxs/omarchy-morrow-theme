# Morrow compatibility

[Install](README.md#install) · [Update](README.md#update) · [Remove](README.md#remove) · [Switching and recovery](#switching-and-recovery) · [Run the checks](#run-the-checks)

**Tested 31 December 2026 and 1 January 2027.** Removing Morrow [`3f9a899`](https://github.com/mrboxs/omarchy-morrow-theme/commit/3f9a89908c389ff74e9cbbeebae422b179b11c0b) restored the previous desktop in all three profiles. The Nord profile retained a copy of Morrow’s VS Code palette after removal. [Signed-in application checks](#checks-still-open) remain open for Spotify and Discord.

## Installation and removal

These three runs used the [Full installer](README.md#2-full-install) and [Full uninstaller](README.md#2-full-removal). The [Omarchy method](README.md#1-omarchy-install) loads the base theme without installing Morrow’s hooks or Shell plugins.

All three profiles ran **Omarchy 4.6.3-1** with **Hyprland 0.57.2-12.1** (Lua), Omarchy Shell on Quickshell 0.3.2.r7.g2b4501a-15, Qt 6.12.1 and OWE 0.2.20-2. Each used a virtual 1366 × 768 output at 1× inside Sway. Bubblewrap isolated the home directory, XDG paths, processes, D-Bus, Wayland sockets and network. The installer used live desktop IPC.

On Nord, a clean clone supplied both `./install` and `./uninstall`. The two upgrade runs started with [`4d09449`](https://github.com/mrboxs/omarchy-morrow-theme/commit/4d0944909c97f189ec41bb6fb12dc057a4978ac4), ran `./install` twice from `3f9a899`, switched to the original theme and back, then ran `./uninstall` with Morrow active. All three runs used read-only copies without access to the design folder. Every install and removal command exited with status 0.

| Starting profile | Wallpaper in Morrow | Registered plugins before → during → after | Restored after removal and Hyprland reload |
| --- | --- | --- | --- |
| Nord, clean install | *A Single Shadow* | 44 → 49 → 44 | *City View*, Nord settings and `omarchy.lock` |
| Ethereal, upgrade | *The Third Turn* from the theme | 44 → 49 → 44 | *Meadow*, Ethereal settings and `omarchy.lock` |
| Aurelorn, upgrade | A personal copy of *Give Her Wings* | 46 → 51 → 46 | *Gold Leaf*, Aurelorn settings and `aurelorn.lock` |

**Desktop state.** All 257 distributed files matched `3f9a899` by SHA-256. Morrow enabled its dock, menu, notifications, on-screen display and lock providers. The enabled plugin count stayed at 38. Removal cleared Morrow’s six theme-switch hooks and five post-boot hooks. The plugin registry, hooks and Shell settings matched each starting profile.

**Wallpaper selection.** The two upgrade profiles used different images named `07-the-third-turn.webp`. In the Aurelorn profile, a second personal image sorted ahead of the selected one. The saved path, file hash and pixels below the bar confirmed the correct choice after upgrade, reinstall and switching back. Both personal images survived removal. In the Ethereal profile, the Shell displayed the correct still even when OWE reported `media_ready=false`.

**Personal changes.** Each upgrade profile received ten edits in stages before the upgrade, reinstall, switch and removal. All ten survived across eight files covering Zsh, tmux, GTK 3 and 4, Hyprland, Vesktop, an Obsidian snippet and a Markdown note. Permissions, the Zsh symlink and the 13 px window gap survived removal and reload.

**Aurelorn coexistence.** Morrow’s initial import `e6e4044` matched the Git tree of [Aurelorn `3f63094`](https://github.com/mrboxs/omarchy-aurelorn-theme/commit/3f63094a7c5cb60f40bfe555c4a732e4c97a85f4). All 230 Aurelorn distribution files matched at all 11 checkpoints. Its cursor, Fastfetch profile, dock and lock returned both on switching to Aurelorn and on removing Morrow.

**What remained.** VS Code’s selected theme returned to Nord, but Omarchy’s shared `local.omarchy-theme` extension remained registered with the Morrow Luna Lace palette. The offline session could not fetch Nord from the Marketplace. Ethereal and Aurelorn recovered their original local palettes. Omarchy also retained wallpaper history and updated session data.

## Desktop and displays

Earlier component checks used isolated Wayland sessions. The desktop checks for [`894ba47`](https://github.com/mrboxs/omarchy-morrow-theme/commit/894ba47a51aa2ce75a75af5d0b5d113f1a8ffff0) and [motion checks](extras/motion/README.md#desktop-checks) for `3f9a899` covered 1366 × 768 and 1920 × 1080 at 1×. The identity checks for [`19fb324`](https://github.com/mrboxs/omarchy-morrow-theme/commit/19fb32433144815e3ae20d67cc8a88d66f8ee344) used 1440 × 900.

| Area | Observed behavior |
| --- | --- |
| [Palette](colors.toml) and [wallpapers](assets/README.md#wallpapers) | Hyprland showed a 2 px amethyst active border at the default width. Foot 1.28.0 and Ghostty 1.4.0 used gold for both the cursor and ANSI 15. All nine WebPs cycled in order and returned to *A Single Shadow*. |
| [Desktop identity](extras/identity/README.md) | Virtual clicks verified cursor hotspots. The Luna Wing screensaver started on idle and closed on keyboard or pointer input. XCursor and Hyprcursor loaded 28 designs and 136 aliases at 24, 32 and 48 px. Fastfetch 2.72.0 ran at 48, 80 and 110 columns. Qt Quick’s software backend left the original app icons untinted. |
| [Menu and launcher](extras/identity/README.md#try-it-on-your-desktop) | Moonlit Arch stayed centered across seven tested text sizes. The grid ranged from 7 × 4 at 9 px to 5 × 3 at 20 px. Search, keyboard navigation, notification actions and the muted volume indicator worked. The existing bar layout and optional Shibumi widgets survived theme changes. |
| [Moon Dial](extras/README.md#lock-screen) | An earlier desktop test with a disposable account used real PAM. It rejected a wrong password and accepted the correct one. The 1.70 s unlock scene started after Omarchy reported `unlocked`. The three installation runs above checked the native `Service.qml` and `passwordPam=true` while unlocked. They did not enter a password. |
| [Luna Lace motion](extras/motion/README.md#transparency) | In Transparent mode with dark blur, the Foot background changed from 80% to 86% opacity on upgrade. Without dark blur, the fallback was 94%. btop stayed solid. Opaque and Glassy removed the Morrow alpha settings. Tiling, fullscreen and reduced motion were also tested. |
| [One Shadow](extras/motion/README.md#reference-measurements) | Samples at 1366 × 768 and 1920 × 1080 showed no black flash or shift during the transition to the still. Disabled intros, reduced motion and a damaged test clip all led to the still image. |
| [The Black Ribbon](extras/motion/README.md#the-black-ribbon) | On 2 January 2027, advancing from the first wallpaper in isolated Omarchy sessions at 1366 × 768 and 1920 × 1080 played the second intro. OWE reported success and returned to the Shell. The sampled final frames and the still aligned at both resolutions. |

All nine wallpapers and both intros were checked as **3840 × 2160 files**. Each silent H.264 intro contains 96 frames at 24 fps. The final six decoded frames of each clip matched one another. Physical boot, 4K display output, fractional scaling, multiple monitors, fingerprint hardware and performance benchmarks remain outside these results.

## Applications

**9 of 12 checks verified for `4d09449`.** The Morrow → Ethereal → Morrow test used temporary profiles, Omarchy’s headless theme command and real application hooks. Graphical clients were reopened on a 1366 × 768 Wayland desktop at 1×. Already-open windows may need a restart.

| Application | Result and limits |
| --- | --- |
| [Terminal tools](extras/terminal/README.md) | Starship 1.27.0 switched prompt layouts at 76 columns. Lazygit 0.67.0, FZF 0.75.0 and Herdr 0.9.5 ran at 80 and 112 columns. tmux 3.8 kept session overrides. btop 1.4.8 kept the panel layout and refresh interval. The high-temperature test used a simulated sensor. |
| [Neovim](extras/terminal/README.md#restore-settings-and-run-checks) and [VS Code](extras/README.md#vs-code) | The original checks covered 91 Neovim highlight groups, 26 semantic tokens and VS Code settings during theme changes. The separate palette check below covers the updated syntax colors. |
| [Obsidian and Zen](extras/applications/README.md#application-requirements-and-limitations) | Obsidian 1.15.1 toggled the Morrow snippet without changing the 12 sample notes or personal CSS. Zen 1.28b kept Compact Mode and user CSS. Zen can retain the custom stylesheet preference after removal. |
| [Chromium](chromium.theme) | Chromium 159 showed the `#1F1A2F` frame using a temporary policy directory. Maximized and fullscreen popup checks covered Chromium, with additional menu checks in Zen and T3 Code. In the three installer runs, `pkexec` blocked the browser policy writer even on the starting theme. Those runs could not verify browser colors. |
| [GTK and Qt](extras/applications/README.md#verification) | Native GTK 3 and 4 widgets loaded the CSS after THPM. Qt 6.12.1 with qtengine and Fusion showed lavender selections with dark text. The hooks respected high contrast and private Qt schemes. |

**Editor palette update, 1 January 2027.** After the installation runs above, Luna Lace adopted Morrow’s syntax colors with One Dark’s token roles and font styles. Neovim 0.12.6 with Aether passed the 91 group checks and matched all 26 VS Code semantic tokens. In VS Code 1.151.1, the [compatibility variant](extras/README.md#vs-code) with two personal italic rules matched the standard theme without overrides pixel for pixel in the sampled TypeScript and TSX code areas.

### Checks still open

The 1 January [After Hours screenshot](assets/previews/entertainment.webp) shows both clients signed in at 1920 × 1080. The review covered one layout. The gallery copy uses sample account and playlist details for privacy.

| Check | Evidence so far | Still needed |
| --- | --- | --- |
| Spotify | Spicetify 2.46.7 applied CSS to a clean copy of Spotify 1.3.12.2781. The screenshot shows a gold Play button, progress bar and current track title in Queue. | Check the playing state and confirm that Library and Queue retain their widths after switching themes. |
| Discord via Vesktop | The hook added and removed QuickCSS in a sample profile. The screenshot shows the title bar, Friends tab and direct message list. [Offline tests](extras/applications/test_styles.py) covered mentions, replies and role colors. | Check an open conversation, mentions, replies, role colors and long server names in the signed-in client. |
| Full application switch | The other application checks used reopened clients or isolated tools. | Repeat Morrow → another theme → Morrow with both clients signed in. |

## README commands

On 1 January 2027, all six [install](README.md#install), [update](README.md#update) and [remove](README.md#remove) blocks ran in temporary home directories. A local Git mirror supplied `7bcd475` and `de66d60` for the update. These checks covered the commands and local files. The [desktop runs](#installation-and-removal) above covered live Shell behavior.

| Method | What the checks confirmed |
| --- | --- |
| Omarchy | The packaged CLI ran headless. Installation staged nine wallpapers without Morrow hooks or plugins. Running `omarchy theme refresh` after the update preserved a personal wallpaper. Removing active Morrow selected Tokyo Night. Updating and removing inactive Morrow left Nord selected. |
| Full | The installer ran against [simulated desktop services](extras/test_setup.py). Updating kept Gruvbox as the return theme. Removal restored Gruvbox and the native lock. |
| Omarchy to Full | The existing clone accepted Full after a switch to Nord. Removing Full while Tokyo Night was active left it selected and backed up the edited checkout. |

## Switching and recovery

- **Switch or remove.** [Switch themes](README.md#switch-back) to keep Morrow installed. Use [Omarchy removal](README.md#1-omarchy-removal) only for the base theme. For Full, run the [uninstaller](README.md#2-full-removal) while unlocked. If another theme is active, it stays selected. Keep the installed directory, `~/.local/state/omarchy/morrow-install.json` and the integration journals until cleanup finishes.
- **Local edits.** If setup reports a conflict, save your changes outside the managed file or block. Review the reported path and restore the original managed content before retrying. Keep any recovery directory the installer prints. The uninstaller moves a modified checkout to `~/.local/state/omarchy/backups/morrow-local.*/theme`.
- **Lock provider.** If a provider fails to load, follow the [lock recovery notes](extras/README.md#lock-screen). Automatic recovery requires Hyprland to confirm that the session is unlocked. Keep the previous provider installed until the switch succeeds.
- **Configuration checks.** `Hyprland --verify-config` exited with SIGSEGV once during the clean install, once during the older Morrow install on Ethereal and once during Aurelorn setup. Each automatic retry succeeded. The running compositor reported no configuration errors at any of the 25 checkpoints.

## Run the checks

Run these from the repository root on Omarchy with local Git history available. The [theme tests](extras/test_theme.py) use packaged Omarchy commands with desktop IPC stubs. The [installer tests](extras/test_setup.py) run the component scripts in temporary homes with simulated desktop commands and PAM. Upgrade cases can skip when historical commits are missing.

```sh
python3 -B extras/test_theme.py -v
python3 -B -m unittest discover -s extras/motion -vb
lua extras/motion/test_profile.lua
python3 -B extras/test_setup.py -v
```

At `3f9a899`, 11 theme tests, 15 motion tests, 27 installer tests and the Lua profile checks passed. The installer suite includes failed upgrades, rollback, inactive removal and coexistence with Aurelorn. For a running desktop, see the [isolated session checks](extras/motion/README.md#desktop-checks).

