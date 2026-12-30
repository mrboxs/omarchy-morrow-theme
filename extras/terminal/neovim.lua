-- LazyVim merges these optional specs with Omarchy's generated theme and Snacks.
local data = (vim.env.XDG_DATA_HOME or vim.fn.expand("~/.local/share")) .. "/morrow/terminal"
local state = (vim.env.XDG_STATE_HOME or vim.fn.expand("~/.local/state")) .. "/omarchy/current/theme.name"
local overlay = data .. "/lazygit.yml"

local function active()
  -- Omarchy updates theme.name before the theme-set hooks finish.
  if vim.fn.filereadable(state) == 1 then
    return vim.fn.readfile(state, "", 1)[1] == "morrow"
  end
  return vim.fn.filereadable(data .. "/active") == 1
end

-- Keep AURELORN token colors independent of Omarchy's terminal palette.
local function syntax(hl)
  local c = {
    blue = "#80A6C0", cyan = "#72B4A8", yellow = "#DDBD70", magenta = "#BA8CAA",
    red = "#D4776D", orange = "#E7A064", green = "#97B47E", muted = "#7D9489", fg = "#E0DBCB",
  }
  -- One definition per family keeps Tree-sitter and semantic tokens in sync.
  local function group(name, style, links)
    hl[name] = style
    for link in links:gmatch("%S+") do
      hl[link] = name
    end
  end

  group("Function", { fg = c.blue, bold = true }, [[
    @function @function.call @function.method @function.method.call
    @lsp.type.function @lsp.type.method
  ]])
  group("@function.builtin", { fg = c.cyan, bold = true }, "@lsp.typemod.function.defaultLibrary")
  group("Type", { fg = c.yellow, bold = true }, [[
    Structure Typedef @type @type.builtin @type.definition @constructor @constructor.tsx @module
    @lsp.type.type @lsp.type.class @lsp.type.interface @lsp.type.enum
    @lsp.type.typeParameter @lsp.type.struct @lsp.type.namespace
  ]])
  group("Keyword", { fg = c.magenta, bold = true }, [[
    Statement Conditional Repeat Operator Exception PreProc Include Define Macro PreCondit StorageClass
    @keyword @keyword.function @keyword.operator @operator @function.macro
    @lsp.type.macro @lsp.type.keyword @lsp.type.operator
  ]])
  group("Identifier", { fg = c.red }, [[
    @variable @variable.member @variable.parameter @variable.parameter.builtin @property
    @lsp.type.variable @lsp.type.parameter @lsp.type.property
  ]])
  group("Constant", { fg = c.orange }, [[
    Number Float Boolean @number @number.float @boolean @constant @constant.builtin
    @lsp.type.number @lsp.type.boolean @lsp.type.decorator @lsp.type.enumMember
    @lsp.typemod.variable.readonly @lsp.typemod.property.readonly
  ]])
  group("@variable.builtin", { fg = c.yellow }, "@lsp.typemod.variable.defaultLibrary")
  group("String", { fg = c.green }, "Character @string @string.documentation @lsp.type.string")
  group("SpecialChar", { fg = c.cyan }, "@string.regexp @string.escape @lsp.type.regexp @tag.builtin")
  group("Comment", { fg = c.muted, italic = true }, "@comment @lsp.type.comment")
  group("Delimiter", { fg = c.fg }, "@punctuation.bracket @punctuation.delimiter @tag.delimiter")
  group("Tag", { fg = c.red, bold = true }, "@tag @tag.tsx @tag.javascript")
  -- Aether otherwise blends these delimiters from the current blue and background.
  hl["@tag.delimiter.tsx"] = { fg = "#5E7C8E" }
end

local function aether(_, opts)
  local previous = opts.on_highlights
  opts.on_highlights = function(hl, colors)
    if previous then
      previous(hl, colors)
    end
    if active() then
      syntax(hl)
      hl.Cursor = { bg = colors.cursor, fg = colors.bg }
      hl.lCursor = "Cursor"
      hl.CursorIM = "Cursor"
      hl.CursorLine = { bg = colors.lighter_bg }
      hl.Visual = { bg = colors.selection, fg = colors.fg }
      hl.VisualNOS = "Visual"
      hl.PmenuSel = { bg = colors.selection, fg = colors.fg }
      hl.PmenuMatchSel = { bg = colors.selection, fg = colors.accent }
      hl.BlinkCmpMenuSelection = "PmenuSel"
      hl.BlinkCmpLabelMatch = { fg = colors.accent }
      hl.DiagnosticUnderlineError = { sp = colors.bright_red, underline = true }
    end
  end
end

local function snacks(_, opts)
  opts.lazygit = opts.lazygit or {}
  local previous = opts.lazygit.config
  -- Snacks reads this callback on every launch, including after a theme switch.
  opts.lazygit.config = function(lg, defaults)
    lg.config = vim.tbl_deep_extend("force", {}, defaults.config, type(previous) == "table" and previous or {})
    if type(previous) == "function" then
      previous(lg, defaults)
    end
    local env = lg.env or {}
    local inherited = env.LG_CONFIG_FILE or vim.env.LG_CONFIG_FILE or ""
    local enabled = active() and vim.fn.filereadable(overlay) == 1
    if not enabled and not inherited:find(overlay, 1, true) then
      return
    end

    -- Keep the user's config and Snacks' generated nvim-remote preset first.
    -- Only the child terminal needs the theme override, always as the last file.
    local files = {}
    for path in inherited:gmatch("[^,]+") do
      if path ~= overlay and path ~= lg.theme_path then
        table.insert(files, path)
      end
    end
    if #files == 0 then
      local dir = vim.fn.systemlist({ "lazygit", "-cd" })[1]
      if vim.v.shell_error == 0 and dir and vim.fn.filereadable(dir .. "/config.yml") == 1 then
        table.insert(files, dir .. "/config.yml")
      end
    end
    if lg.configure then
      table.insert(files, lg.theme_path)
    end
    if enabled then
      table.insert(files, overlay)
    end
    env.LG_CONFIG_FILE = table.concat(files, ",")
    lg.env = env
  end
end

return {
  { "omacom/aether.nvim", name = "aether", optional = true, opts = aether },
  { "folke/snacks.nvim", optional = true, opts = snacks },
}
