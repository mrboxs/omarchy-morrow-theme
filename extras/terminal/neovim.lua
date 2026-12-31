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

-- Keep the existing signs, folds, click targets and relative line numbers.
-- Only wrap the stock column. A personal statuscolumn takes precedence.
local stock = "%!v:lua.LazyVim.statuscolumn()"
local decorated = "%!v:lua.MorrowStatusColumn()"
-- LazyReload can re-evaluate this spec while the decorated column is live.
local function enabled()
  return vim.g.morrow_lace_active == true
end

local function replace_column(from, to)
  -- The global value seeds new windows. Existing splits have local copies.
  if vim.go.statuscolumn == from then vim.go.statuscolumn = to end
  for _, win in ipairs(vim.api.nvim_list_wins()) do
    if vim.wo[win].statuscolumn == from then vim.wo[win].statuscolumn = to end
  end
end

local function refresh()
  vim.g.morrow_lace_active = vim.g.colors_name == "aether" and active() or nil
  local column = vim.go.statuscolumn
  if enabled() and (column == stock or column == "") then
    vim.g.morrow_previous_column = column
    _G.MorrowStatusColumn = function()
      local base = column == stock and LazyVim.statuscolumn() or "%s%l"
      if vim.bo.buftype ~= "" or not (vim.wo.number or vim.wo.relativenumber) then
        return column == stock and base or "%s"
      end
      local n = vim.v.lnum
      if vim.v.virtnum == 0 and n == vim.fn.line(".") then
        return base .. "%#CursorLineNr#◆%* "
      end
      local edge = n == 1 and "╭" or n == vim.fn.line("$") and "╰" or "│"
      return base .. "%#MorrowRail#" .. edge .. "%* "
    end
    replace_column(column, decorated)
  elseif not enabled() and vim.g.morrow_previous_column then
    replace_column(decorated, vim.g.morrow_previous_column)
    vim.g.morrow_previous_column = nil
    _G.MorrowStatusColumn = nil
  end
end

local function aether(_, opts)
  vim.api.nvim_create_autocmd("ColorScheme", {
    group = vim.api.nvim_create_augroup("MorrowLace", { clear = true }),
    callback = refresh,
  })
  local previous = opts.on_highlights
  opts.on_highlights = function(hl, colors)
    if previous then
      previous(hl, colors)
    end
    if active() then
      syntax(hl)
      for _, name in ipairs({ "Normal", "NormalNC" }) do
        if type(hl[name]) == "table" then
          hl[name].fg = hl.Delimiter.fg -- preserve Aether's transparency and dimming
        end
      end
      hl.Cursor = { bg = colors.cursor, fg = colors.bg }
      hl.lCursor = "Cursor"
      hl.CursorIM = "Cursor"
      -- Keep syntax foregrounds visible under both cursor and Visual mode.
      hl.CursorLine = { bg = "#2C223E" }
      hl.Visual = { bg = "#2F1C57" }
      hl.VisualNOS = { bg = "#403454" }
      hl.LineNr = { fg = "#978DAB", bg = "#1B162A" }
      hl.SignColumn = "LineNr"
      hl.CursorLineNr = { fg = colors.accent, bg = "#3B2F51", bold = true }
      hl.MorrowRail = { fg = "#85729E", bg = "#1B162A" }
      hl.MorrowThread = { fg = "#786597" }
      hl.MorrowGem = { fg = "#FFE2A7" }
      hl.TabLine = { fg = "#BAAECC", bg = "#171423" }
      hl.TabLineFill = "TabLine"
      hl.TabLineSel = { fg = colors.accent, bg = colors.bg, bold = true }
      hl.BufferLineBufferSelected = "TabLineSel"
      hl.BufferLineIndicatorSelected = "TabLineSel"
      hl.StatusLine = "TabLine"
      hl.StatusLineNC = "TabLine"
      hl.NormalFloat = { fg = colors.fg, bg = "#241D35" }
      hl.FloatBorder = { fg = colors.magenta, bg = "#241D35" }
      hl.FloatTitle = { fg = colors.accent, bg = "#241D35", bold = true }
      hl.PmenuSel = { bg = colors.selection, fg = colors.fg }
      hl.PmenuMatchSel = { bg = colors.selection, fg = colors.accent }
      hl.BlinkCmpMenuSelection = "PmenuSel"
      hl.BlinkCmpLabelMatch = { fg = colors.accent }
      hl.DiagnosticUnderlineError = { sp = colors.bright_red, underline = true }
    end
  end
end

local function lualine(_, opts)
  opts.options = opts.options or {}
  local theme = opts.options.theme
  opts.options.theme = function()
    local base = type(theme) == "function" and theme() or theme
    if vim.g.colors_name ~= "aether" or not active() then
      return base or "auto"
    end
    local function background(section)
      local bg = type(base) == "table" and vim.tbl_get(base, "normal", section, "bg")
      return type(bg) == "string" and bg:lower() == "none" and bg or "#171423"
    end
    local gold = { fg = "#FFE2A7", bg = "#171423", gui = "bold" }
    return {
      normal = { a = gold, b = { fg = "#DBC1FF", bg = background("b") },
                 c = { fg = "#EDE6F2", bg = background("c") } },
      visual = { a = { fg = "#A3E6EE", bg = "#171423", gui = "bold" } },
    }
  end
  -- Add to the user's sections so diagnostics, Git and position stay live.
  local sections = opts.sections or {}
  if sections.lualine_a and sections.lualine_a[1] == "mode" then
    table.insert(sections.lualine_a, 1, {
      function() return "◈" end, cond = enabled, padding = { left = 1, right = 0 }, separator = "",
    })
  end
  if sections.lualine_b then
    table.insert(sections.lualine_b, {
      function() return "%#MorrowThread#─%#MorrowGem#◇%#MorrowThread#─%*" end,
      cond = enabled, padding = 0,
    })
  end
  if sections.lualine_y then
    table.insert(sections.lualine_y, 1, {
      function()
        local ft = vim.bo.filetype
        local names = { typescript = vim.o.columns < 55 and "TS" or "TypeScript",
                        typescriptreact = "TSX", lua = "Lua" }
        return (names[ft] or ft) .. "  ◇"
      end,
      cond = enabled,
    })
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
  { "nvim-lualine/lualine.nvim", optional = true, opts = lualine },
}
