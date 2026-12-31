# Morrow · Terminal and developer experience

[Integrations](../README.md) · [Palette](../../colors.toml) · [Syntax reference](../../vscode-theme.json)

## Try it in your terminal

After the first install, open a new Zsh window and restart Neovim. From then on, Zsh picks up theme changes at the next prompt. Press **Enter** on an empty line to refresh it. Reopen any running Lazygit and FZF sessions to load the new palette.

| App | What to check |
| --- | --- |
| Starship · Luna Lace | The path and Git branch sit to the left of a gold diamond. The clock and exit status sit on the right. Run `sleep 3` to see the duration, then `false` to turn the gold `◈` red and show `× 1`. Run `true` to restore the green check. |
| Neovim | Open a TypeScript or Lua file. Look for bold blue function names, bold amethyst keywords, red properties and italic comments. Run `:Inspect` on a token to see which rules highlight it. |
| btop | Select a process. The selected row has gold text on purple. The CPU graph runs from violet through lavender to gold. Temperature has its own green, amber and red scale. |
| Lazygit | Compare `lazygit` in the terminal with `<leader>gg` and `<leader>gG` in LazyVim. The focused panel has a lavender border that turns gold during search. Git symbols distinguish staged changes from unstaged changes. |
| tmux | **Alt + 8** selects VIII if window 8 exists. Roman numerals I through X change only the labels. Higher indices stay decimal. Below 90 columns, the hostname disappears to make room for COPY, PREFIX, and ZOOM. |
| FZF | Use your existing FZF file search shortcut. If Zsh has no FZF file widget and the key sequence is free, press **Ctrl + X**, then **Ctrl + T**. **Tab** marks files, **Enter** inserts paths, and **Esc** cancels. The preview pane appears at 90 columns or wider. |
| Herdr TUI | Compare the active tab, workspace, and agent rows. Herdr keeps its own status symbols and labels. In the Omarchy profile, split a pane and press **Ctrl + Space**, then **Z** to see ZOOM. |

### Luna Lace in Zsh

The second line starts with `╰─◈`. The first line shows the local time when Zsh draws the prompt, with elapsed time for commands that take at least two seconds by default. Below 76 columns, the prompt shortens the path, branch and runtime versions. The compact profile keeps the clock and exit status visible.

Use a Nerd Font for the crescent and branch icons. Run `export MORROW_ASCII=1` for a plain divider and a `+->` prompt. Custom modules still control their own output. Run `unset MORROW_ASCII` to bring back the symbols.

## Install

The [Full install](../../README.md#2-full-install) includes the terminal integrations. To add them separately, install the [base theme](../../README.md#1-omarchy-install) as `morrow`. Run the command below from the repository root with Python 3.11 or later. It uses the Omarchy 4.6.3-1 configuration layout. Keep your existing Starship initialization in Zsh and your Aether v3 and Snacks setup in LazyVim.

```sh
python3 -B extras/terminal/install.py
```

Run the installer again after updating the integration or changing your Starship configuration. If another theme is active, choose Morrow from the theme menu. If Morrow is already active, the installer applies the changes without switching themes.

- **Local files.** The installer copies assets to `$XDG_DATA_HOME/morrow/terminal` or `~/.local/share/morrow/terminal` and preserves local edits. The `65-morrow-terminal` hook runs on `theme-set` and `post-boot`. The installer adds startup blocks to existing Zsh and tmux profiles. Neovim and Fish use separate symlinks.
- **Prompt and search.** The installer builds wide, compact and ASCII profiles from your configuration, keeping language symbols and custom modules. Each profile has a short-path version. Zsh clips long folder names at the left edge. Wide glyphs or long module output can still wrap. FZF adds color options in Zsh and Fish. File previews use `bat` when available and a plain text reader otherwise. Your own preview commands take priority. Shell history search never invokes the file previewer.
- **Neovim.** Luna Lace adds the gutter, tabs, popup and status line to Aether. Custom status columns take priority. The [highlight groups](highlights.csv) follow [Boxsmarchy’s One Dark styles](https://github.com/mrboxs/omarchy-boxsmarchy-theme/blob/dbaf4aa6c7e477d72260ec153eeaee8175a69533/neovim.lua) and use the [Morrow colors](../../colors.toml) that Omarchy passes to Aether. Tests check 91 groups and compare all 26 semantic tokens with [VS Code](../README.md#vs-code).
- **Git.** Zsh and Snacks load `lazygit.yml` last. Branches with prefixes such as `feat/` and `fix/` appear in green. An asterisk (`*`) marks the current branch. Git and your pager still control diff content and some commit colors.
- **Sessions.** tmux saves global settings before applying the theme and preserves overrides for each session. If Herdr TUI 0.9.5 and its profile are present, the installer merges [visual settings](herdr.toml) into `~/.config/herdr/config.toml`. It validates the result with `herdr config check` before writing the file and reloads the [Herdr configuration](https://herdr.dev/tui/docs/configuration/#theme) if the server is running. Your keybindings and layout stay intact.
- **btop.** The base theme includes [btop.theme](../../btop.theme). Use `color_theme = "current"` with Omarchy’s default theme symlink. The installer syncs the local and active copies without changing your wallpaper.

## Restore settings and run checks

When you switch away from Morrow, the hook restores tmux and Herdr settings that still match the values Morrow applied. While the theme is active, Herdr’s restore data lives in `~/.local/state/omarchy/morrow-terminal-herdr.json`.

Use [Full removal](../../README.md#2-full-removal) to remove Morrow and its integrations together. To remove only the terminal integrations, run the command below, then open a new terminal and restart Neovim. The base theme and btop colors remain available.

```sh
python3 -B extras/terminal/install.py --remove
```

The automated tests use temporary directories and a separate tmux socket. The editor test requires Aether, Snacks, lualine, bufferline, Lazygit and Tree-sitter parsers for Lua, TypeScript and TSX. It checks live semantic tokens when clangd is available. The Python suite skips tests for unavailable apps.

```sh
python3 -B -m unittest discover -s extras/terminal -v
nvim --headless -u NONE -i NONE -n -l extras/terminal/test_editor.lua
```
