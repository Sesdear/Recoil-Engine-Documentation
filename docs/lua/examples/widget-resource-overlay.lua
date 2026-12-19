-- widget-resource-overlay.lua
-- Пример виджета LuaUI: небольшой оверлей с металлом/энергией локальной команды.
-- Разместить в LuaUI/Widgets/ (raw-виджет) или в архиве игры.
-- Проверено статически (Lua 5.1 / LuaJIT); в движке не запускалось.

function widget:GetInfo()
  return {
    name    = "Example Resource Overlay",
    desc    = "Draws a small metal/energy overlay for the local team",
    author  = "Recoil docs example",
    date    = "2026",
    license = "GPL v2 or later",
    layer   = 0,
    enabled = true,
  }
end

local teamID

function widget:Initialize()
  teamID = Spring.GetLocalTeamID()
end

function widget:DrawScreen()
  if not teamID then
    teamID = Spring.GetLocalTeamID()
    if not teamID then return end
  end

  local metal = Spring.GetTeamResources(teamID, "metal") or 0
  local energy = Spring.GetTeamResources(teamID, "energy") or 0
  local vsx, vsy = gl.GetViewSizes()

  local x, y = 10, vsy - 58
  gl.Color(0, 0, 0, 0.55)
  gl.Rect(x, y, x + 190, y + 48)
  gl.Color(1, 1, 1, 1)
  gl.Text(string.format("Metal:  %d", math.floor(metal)), x + 8, y + 30, 16, "o")
  gl.Text(string.format("Energy: %d", math.floor(energy)), x + 8, y + 8, 16, "o")
end

function widget:Shutdown()
  teamID = nil
end
