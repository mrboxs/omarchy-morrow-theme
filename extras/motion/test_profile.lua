-- Exercise the profile without changing the running session or GSettings.
local source = arg[0]:gsub("test_profile%.lua$", "motion.lua")
local function profile(theme, toggle, reduced, enabled)
  local animation, rules, curves, callbacks = {}, {}, {}, {}
  local function file(value)
    if value then return { read = function() return value end, close = function() end } end
  end
  local function open(path)
    if path == "/home/.local/state/omarchy/current/theme.name" then return file(theme) end
    if path == "/state/omarchy/toggles/hypr/" .. toggle .. ".lua" then return file("") end
  end
  local env = {
    os = { getenv = function(k) return ({ HOME = "/home", XDG_STATE_HOME = "/state" })[k] end },
    io = { open = open, popen = function() return file(tostring(not reduced)) end },
    hl = {
      window_rule = function(rule) table.insert(rules, rule) end,
      curve = function(name, curve) curves[name] = curve end,
      animation = function(a)
        assert(a.enabled and curves[a.bezier] and not animation[a.leaf])
        animation[a.leaf] = a
      end,
      get_config = function(key) assert(key == "animations.enabled"); return enabled end,
      config = function(config) enabled = config.animations.enabled end,
      on = function(name, cb) callbacks[name] = cb end,
    },
  }
  assert(loadfile(source, "t", env))()
  return animation, rules, callbacks, enabled, curves
end

local a, rules, callbacks, _, curves = profile("morrow", "", false, true)
-- Luna Lace study B. Hyprland speeds are in tenths of a second.
local control = {
  morrowOpen = { 0.22, 0.75, 0.20, 1 }, morrowClose = { 0.4, 0, 0.6, 1 },
  morrowLight = { 0.2, 0, 0.6, 1 }, morrowSlide = { 0.35, 0, 0.2, 1 },
}
for name, values in pairs(control) do
  local curve = curves[name]
  assert(curve.type == "bezier" and #curve.points == 2, name)
  for i, point in ipairs(curve.points) do
    assert(point[1] == values[i*2-1] and point[2] == values[i*2], name)
  end
end
local expected = {
  windowsIn = { 2.4, "morrowOpen", "popin 96%" }, windowsOut = { 1.6, "morrowClose", "popin 97%" },
  fadeIn = { 1.4, "morrowLight" }, fadeOut = { 1.6, "morrowClose" },
  windowsMove = { 1.8, "morrowOpen" }, border = { 1.2, "morrowLight" },
  workspaces = { 2.2, "morrowSlide", "slidefade 6%" },
}
for leaf, spec in pairs(expected) do
  assert(a[leaf].speed == spec[1] and a[leaf].bezier == spec[2] and a[leaf].style == spec[3], leaf)
  a[leaf] = nil
end
assert(not next(a) and callbacks["config.reloaded"] and callbacks["hyprland.start"])
local byMatch, fullscreen = {}, {}
local auth, btop
for _, rule in ipairs(rules) do
  local group = rule.match.fullscreen and fullscreen or byMatch
  group[rule.match.class or rule.match.tag or "all"] = rule
  if rule.force_rgbx then
    if rule.match.fullscreen then
      assert(rule.match.tag == "terminal", "Maximized and fullscreen app popups need their alpha channel")
    elseif rule.match.tag == "terminal" then
      assert(rule.match.class == "org\\.omarchy\\.btop")
      btop = rule
    else
      assert(rule.match.class and rule.match.class:find("pinentry") and rule.match.class:find("polkit"))
      auth = rule
    end
  end
end
local solid = "1 override 1 override 1 override"
assert(btop and auth and auth.opacity == solid)
assert(byMatch.terminal.opacity == solid and not byMatch.terminal.force_rgbx)
assert(byMatch["(folio|omawrite)"].opacity == "0.85 override 0.90 override 1 override")
assert(fullscreen.all.opacity == solid and not fullscreen.all.force_rgbx)
assert(fullscreen.terminal.force_rgbx)

for _, mode in ipairs({ "window-opaque", "window-glassy" }) do
  local active, windows = profile("morrow", mode, false, true)
  assert(active.workspaces and #windows == 0)
end
local off, other, hooks = profile("another-theme", "", false, true)
assert(not next(off) and #other == 0 and not next(hooks))
local reduced, _, _, enabled = profile("morrow", "", true, true)
assert(not enabled and not next(reduced))
local disabled = profile("morrow", "", false, false)
local toggle = profile("morrow", "no-animations", false, true)
assert(not next(disabled) and not next(toggle))
print("Motion channels, rules, theme and preference checks passed")
