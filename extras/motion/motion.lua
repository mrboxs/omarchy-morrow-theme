-- Loaded from the user's looknfeel.lua. Re-read the slug on every reload.
local home = os.getenv("HOME")
local function read(path)
  local f = io.open(path, "r")
  if not f then return nil end
  local line = f:read("*l") or ""
  f:close()
  return line
end

if read(home .. "/.local/state/omarchy/current/theme.name") ~= "aurelorn" then return end

local state = os.getenv("XDG_STATE_HOME")
if not state or state == "" then state = home .. "/.local/state" end
local function toggle(name)
  return read(state .. "/omarchy/toggles/hypr/" .. name .. ".lua") ~= nil
end

-- Omarchy reloads Hyprland on both theme switches and opacity changes.
-- Run outside the compositor, after the remaining user toggles have loaded.
local function sync_foot()
  if read(home .. "/.config/omarchy/aurelorn/motion/foot.py") then
    hl.exec_cmd('python3 -B "$HOME/.config/omarchy/aurelorn/motion/foot.py"')
  end
end
hl.on("config.reloaded", sync_foot)
hl.on("hyprland.start", sync_foot)

-- Leave the user's explicit Opaque and Glassy profiles completely in charge.
if not toggle("window-opaque") and not toggle("window-glassy") then
  local solid = "1 override 1 override 1 override"
  -- Foot supplies its own background alpha, even for Omarchy's TUI app IDs.
  hl.window_rule({ match = { tag = "terminal" }, opacity = solid })
  hl.window_rule({ match = { class = "org\\.gnome\\.Nautilus" }, opacity = solid })
  hl.window_rule({
    match = { class = "(1[pP]assword|com\\.onepassword\\.OnePassword|[Kk]ee[Pp]ass[Xx][Cc]|org\\.keepassxc\\.KeePassXC|[Bb]itwarden|polkit-.*|pinentry.*)" },
    opacity = solid, force_rgbx = true,
  })
  hl.window_rule({
    match = { class = "(folio|omawrite)" },
    opacity = "0.85 override 0.90 override 1 override",
  })
  hl.window_rule({ match = { fullscreen = true }, opacity = solid, force_rgbx = true })
end

-- Never opt back into motion when the compositor or desktop has disabled it.
if toggle("no-animations") or hl.get_config("animations.enabled") == false then return end
local settings = io.popen("gsettings get org.gnome.desktop.interface enable-animations 2>/dev/null")
if settings then
  local reduced = settings:read("*l") == "false"
  settings:close()
  if reduced then
    hl.config({ animations = { enabled = false } })
    return
  end
end

hl.curve("aurelornOpen", { type = "bezier", points = { { 0.22, 0.75 }, { 0.20, 1 } } })
hl.curve("aurelornLight", { type = "bezier", points = { { 0.20, 0 }, { 0.60, 1 } } })
hl.curve("aurelornClose", { type = "bezier", points = { { 0.40, 0 }, { 0.60, 1 } } })
hl.curve("aurelornSlide", { type = "bezier", points = { { 0.35, 0 }, { 0.20, 1 } } })

local function animate(leaf, ms, curve, style)
  hl.animation({ leaf = leaf, enabled = true, speed = ms / 100, bezier = curve, style = style })
end
animate("windowsIn",   240, "aurelornOpen",  "popin 96%")
animate("fadeIn",      140, "aurelornLight")
animate("windowsOut",  160, "aurelornClose", "popin 97%")
animate("fadeOut",     160, "aurelornClose")
animate("windowsMove", 180, "aurelornOpen")
animate("border",      120, "aurelornLight")
animate("workspaces",  220, "aurelornSlide", "slidefade 6%")
