-- Loaded last so local looknfeel.lua does not erase the comic gutters.
-- Reapply only visual theme values, then respect Omarchy's no-animation mode.
local config = os.getenv("XDG_CONFIG_HOME") or (os.getenv("HOME") .. "/.config")
local state = os.getenv("XDG_STATE_HOME") or (os.getenv("HOME") .. "/.local/state")
local f = io.open(state .. "/omarchy/current/theme.name", "r")
local name = f and f:read("*l") or ""
if f then f:close() end
if name == "severance-the-other-side" then
  dofile(config .. "/omarchy/themes/severance-the-other-side/hyprland.lua")
  local disabled = io.open(state .. "/omarchy/toggles/hypr/no-animations.lua", "r")
  if disabled then disabled:close(); dofile(state .. "/omarchy/toggles/hypr/no-animations.lua") end
end
local command = string.format("%q", (os.getenv("HOME") .. "/.local/bin/severance-memory"))
o.bind("SUPER + CTRL + ALT + S", "Severance: The Other Side", command)
