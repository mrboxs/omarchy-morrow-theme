-- nvim --headless -u NONE -i NONE -n -l extras/terminal/test_editor.lua
-- Uses the installed Aether, Snacks, LazyGit, Lua and TypeScript parsers.
local fn = vim.fn
local dir = vim.fs.dirname(fn.fnamemodify(arg[0], ":p"))
local lazy = fn.stdpath("data") .. "/lazy/"
vim.opt.rtp:prepend({ lazy .. "aether", lazy .. "snacks.nvim", lazy .. "lualine.nvim", lazy .. "bufferline.nvim" })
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
vim.o.number = true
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
-- One Dark roles rendered with Morrow's nine syntax colors.
local palette = {}
for _, key in ipairs({ "red", "green", "yellow", "blue", "magenta", "cyan", "orange", "muted", "fg" }) do
  palette[colors[key]] = true
end
local groups, semantic = 0, 0
for _, row in ipairs(fn.readfile(dir .. "/highlights.csv")) do
  local name, key, hex, bold, italic = row:match("^([^,]+),([^,]*),#(%x+),(%l+),(%l+)")
  if name then
    assert(palette["#" .. hex], name .. " uses a color outside Morrow")
    local actual = hl(name)
    assert(actual.fg == tonumber(hex, 16), name)
    assert((actual.bold or false) == (bold == "true"), name)
    assert((actual.italic or false) == (italic == "true"), name)
    groups = groups + 1
    if key ~= "" then
      check(name, key)
      semantic = semantic + 1
    end
  end
end
assert(groups == 91 and semantic == 26 and vim.tbl_count(tokens) == 26)
for lang, text in pairs({
  lua = "local function windowColor(win) return win.active and 'a' or 'b' end",
  tsx = "function windowColor(win: WindowState) { return win.active ? 'a' : <Halo><span title='b'/></Halo> }",
  typescript = "function windowColor(win: WindowState): string { return win.active ? 'a' : 'b' }",
}) do
  local tree = vim.treesitter.get_string_parser(text, lang):parse()[1]
  local captures = {}
  local query = vim.treesitter.query.get(lang, "highlights")
  for id, node in query:iter_captures(tree:root(), text) do
    captures[vim.treesitter.get_node_text(node, text)] = "@" .. query.captures[id]
  end
  if lang == "tsx" then
    for _, tag in ipairs({ "Halo", "span" }) do
      local actual = hl(captures[tag] .. ".tsx")
      assert(actual.bold and actual.fg == hl("Tag").fg, tag)
    end
    local attribute = hl(captures.title .. ".tsx")
    assert(attribute.fg == hl("Constant").fg and not attribute.bold and not attribute.italic)
    assert(hl(captures["<"] .. ".tsx").fg == hl("Delimiter").fg)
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
assert(hl("Normal").bg == nil and hl("Normal").fg == 0xEDE6F2)
assert(hl("NormalNC").fg == hl("Normal").fg)
assert(hl("Cursor").bg == 0xFFE2A7 and hl("Cursor").fg == 0x1F1A2F)
assert(hl("CursorLine").bg == 0x2C223E)
assert(hl("Visual").bg == 0x2F1C57 and not hl("Visual").fg)
assert(hl("VisualNOS").bg == 0x403454)
assert(hl("PmenuMatchSel").bg == 0x3D3352 and hl("PmenuMatchSel").fg == 0xFFE2A7)
assert(hl("BlinkCmpMenuSelection").bg == 0x3D3352 and hl("BlinkCmpLabelMatch").fg == 0xFFE2A7)
assert(hl("@tag.delimiter.tsx").fg == hl("Normal").fg)
assert(hl("@tag.builtin").fg == 0xEF8D9F and hl("@tag.builtin").bold)
assert(hl("@punctuation.bracket").fg == hl("Normal").fg)
assert(hl("@lsp.type.builtinType").fg == 0xF3A77D and hl("@lsp.type.builtinType").bold)
assert(hl("DiagnosticUnderlineError").underline and not hl("DiagnosticUnderlineError").fg)

assert(hl("TabLineSel").fg == 0xFFE2A7 and hl("FloatBorder").fg == 0xBF9BFF)
vim.api.nvim_buf_set_lines(0, 0, -1, false, { "one", "two", "three" })
local function gutter(n)
  return vim.api.nvim_eval_statusline(vim.wo.statuscolumn, { use_statuscol_lnum = n }).str
end
vim.api.nvim_win_set_cursor(0, { 2, 0 })
assert(gutter(2):find("◆") and gutter(1):find("╭") and gutter(3):find("╰"), vim.wo.statuscolumn)
vim.api.nvim_win_set_cursor(0, { 3, 0 })
assert(gutter(2):find("│") and gutter(3):find("◆"))
local line = { options = { theme = "auto" },
               sections = { lualine_a = { "mode" }, lualine_b = { "branch" }, lualine_y = {} } }
specs[3].opts(nil, line)
local transparent = { options = { theme = function() return { normal = { b = { bg = "None" } } } end } }
specs[3].opts(nil, transparent)
assert(transparent.options.theme().normal.b.bg == "None")
assert(line.options.theme().normal.a.fg == "#FFE2A7")
assert(line.sections.lualine_b[2].cond())
vim.bo.filetype = "typescript"
vim.o.columns = 48
assert(line.sections.lualine_y[1][1]() == "TS  ◇")
vim.o.columns = 62
assert(line.sections.lualine_y[1][1]() == "TypeScript  ◇")
require("lualine").setup(line)
require("bufferline").setup({ options = { always_show_bufferline = true } })
vim.cmd.colorscheme("aether")
assert(hl("BufferLineBufferSelected").fg == 0xFFE2A7)
require("lualine").refresh({ force = true })
local text = vim.api.nvim_eval_statusline(vim.o.statusline, {}).str
assert(text:find("◈") and text:find("─◇─"), text)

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
-- Reload the lazy spec itself before leaving, as Omarchy does on theme changes.
dofile(dir .. "/neovim.lua")[1].opts(nil, {})
fn.writefile({ "other" }, state .. "/theme.name")
vim.cmd.colorscheme("aether")
assert(vim.wo.statuscolumn == "" and line.options.theme() == "auto")
assert(not line.sections.lualine_b[2].cond())
assert(hl("@keyword").italic and launch() == personal .. "," .. generated)
vim.wo.statuscolumn = "%s%l personal"
fn.writefile({ "morrow" }, state .. "/theme.name")
vim.cmd.colorscheme("aether")
assert(vim.wo.statuscolumn == "%s%l personal")
check("@keyword", "keyword")
assert(launch() == expected)
if fn.executable("clangd") == 1 then
  local file = tmp .. "/sample.c"
  fn.writefile({ "int morrow(int x) { return x + 1; }" }, file)
  vim.cmd.edit({ args = { file }, bang = true })
  vim.bo.filetype = "c"
  local id = assert(vim.lsp.start({ name = "clangd", cmd = { "clangd", "--background-index=false" }, root_dir = tmp }))
  local client = vim.lsp.get_client_by_id(id)
  assert(vim.wait(10000, function() return client.initialized end))
  vim.lsp.semantic_tokens.enable(true, { bufnr = 0 })
  assert(vim.wait(10000, function()
    local result = vim.lsp.semantic_tokens.get_at_pos(0, 0, 5)
    return result and result[1] and result[1].type == "function"
  end))
  check("@lsp.type.function.c", "function")
  client:stop()
  print("clangd semantic token verified")
end
fn.delete(tmp, "rf")
print("Morrow editor tests passed")
