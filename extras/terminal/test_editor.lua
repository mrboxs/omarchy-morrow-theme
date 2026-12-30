-- nvim --headless -u NONE -i NONE -n -l extras/terminal/test_editor.lua
-- Uses the installed Aether, Snacks, LazyGit, Lua and TypeScript parsers.
local fn = vim.fn
local dir = vim.fs.dirname(fn.fnamemodify(arg[0], ":p"))
local lazy = fn.stdpath("data") .. "/lazy/"
vim.opt.rtp:prepend({ lazy .. "aether", lazy .. "snacks.nvim" })
local tmp = fn.tempname()
local data = tmp .. "/morrow/terminal"
local state = tmp .. "/omarchy/current"
local personal = tmp .. "/lazygit/config.yml"
local overlay = data .. "/lazygit.yml"
for _, path in ipairs({ data, state, tmp .. "/lazygit", tmp .. "/nvim" }) do
  fn.mkdir(path, "p")
end
vim.env.XDG_DATA_HOME, vim.env.XDG_STATE_HOME = tmp, tmp
vim.env.XDG_CACHE_HOME, vim.env.XDG_CONFIG_HOME = tmp, tmp
vim.env.CONFIG_DIR, vim.env.LG_CONFIG_FILE = nil, nil
fn.writefile({ "morrow" }, state .. "/theme.name")
fn.writefile({}, data .. "/active")
fn.writefile(fn.readfile(dir .. "/lazygit.yml"), overlay)
fn.writefile({ "gui:", "  showRandomTip: false" }, personal)

local function read(path)
  return table.concat(fn.readfile(dir .. "/../../" .. path), "\n")
end
local tokens = vim.json.decode(read("vscode-theme.json")).semanticTokenColors
local colors = {}
for k, v in read("colors.toml"):gmatch('([a-z_]+) = "(#%x+)"') do
  colors[k] = v
end
colors.fg, colors.bright_fg = colors.foreground, colors.bright_foreground
colors.bg, colors.lighter_bg = colors.background, colors.lighter_background
colors.cursor = colors.bright_foreground
local specs = dofile(dir .. "/neovim.lua")
local opts = { colors = colors, transparent = true }
specs[1].opts(nil, opts)
require("aether").setup(opts)
vim.cmd.colorscheme("aether")

local function hl(name)
  return vim.api.nvim_get_hl(0, { name = name, link = false })
end
local function check(group, key)
  local value = tokens[key]
  local expected = type(value) == "string" and { foreground = value } or value
  local actual = hl(group)
  assert(actual.fg == tonumber(expected.foreground:sub(2), 16), group)
  assert(actual.bold == expected.bold and actual.italic == expected.italic, group)
end
for lang, text in pairs({
  lua = "local function windowColor(win) return win.active and 'a' or 'b' end",
  typescript = "function windowColor(win: WindowState): string { return win.active ? 'a' : 'b' }",
}) do
  local tree = vim.treesitter.get_string_parser(text, lang):parse()[1]
  local captures = {}
  local query = vim.treesitter.query.get(lang, "highlights")
  for id, node in query:iter_captures(tree:root(), text) do
    captures[vim.treesitter.get_node_text(node, text)] = "@" .. query.captures[id]
  end
  check(captures.windowColor, "function")
  check(captures.active, "property")
  check(captures["return"], "keyword")
  check(captures["'a'"], "string")
  for key in pairs(tokens) do
    local base, mod = key:match("^([^.]+)%.(.+)$")
    local group = base and "@lsp.typemod." .. base .. "." .. mod or "@lsp.type." .. key
    check(group .. "." .. lang, key)
  end
end
assert(hl("Normal").bg == nil)
assert(hl("Cursor").bg == 0xFFE2A7 and hl("Cursor").fg == 0x1F1A2F)
assert(hl("CursorLine").bg == 0x302743)
assert(hl("Visual").bg == 0x3D3352 and hl("Visual").fg == 0xEDE6F2)
assert(hl("VisualNOS").bg == hl("Visual").bg)
assert(hl("PmenuMatchSel").bg == 0x3D3352 and hl("PmenuMatchSel").fg == 0xFFE2A7)
assert(hl("BlinkCmpMenuSelection").bg == 0x3D3352 and hl("BlinkCmpLabelMatch").fg == 0xFFE2A7)
assert(hl("@tag.delimiter.tsx").fg == 0x5E7C8E)
assert(hl("@tag.builtin").fg == 0x72B4A8 and not hl("@tag.builtin").bold)
assert(hl("@punctuation.bracket").fg == 0xE0DBCB)
assert(hl("DiagnosticUnderlineError").underline and not hl("DiagnosticUnderlineError").fg)

local snacks = require("snacks")
local options = {
  lazygit = {
    config = function(lg)
      lg.theme[241] = nil -- suppress Snacks' terminal palette escape sequence in tests
      lg.config.gui.showRandomTip = false
    end,
  },
}
specs[2].opts(nil, options)
snacks.config.lazygit = options.lazygit
local generated = tmp .. "/snacks.yml"
snacks.terminal = function(_, lg)
  assert(lg.config.os.editPreset == "nvim-remote")
  assert(lg.config.gui.showRandomTip == false)
  return lg.env and lg.env.LG_CONFIG_FILE or vim.env.LG_CONFIG_FILE
end
local function launch()
  return snacks.lazygit({ theme_path = generated })
end
local expected = table.concat({ personal, generated, overlay }, ",")
assert(launch() == expected)
assert(fn.filereadable(generated) == 1)
vim.env.LG_CONFIG_FILE = personal .. "," .. overlay
assert(launch() == expected)
vim.env.LG_CONFIG_FILE = personal .. "," .. overlay .. "," .. generated
assert(launch() == expected)
fn.writefile({ "other" }, state .. "/theme.name")
vim.cmd.colorscheme("aether")
assert(hl("@keyword").italic and launch() == personal .. "," .. generated)
fn.writefile({ "morrow" }, state .. "/theme.name")
vim.cmd.colorscheme("aether")
check("@keyword", "keyword")
assert(launch() == expected)
fn.delete(tmp, "rf")
print("Morrow editor tests passed")
