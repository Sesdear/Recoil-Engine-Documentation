-- HUD на Lua OpenGL для LuaUI (unsynced).
-- Совместим с legacy widgets.lua (DrawScreen без аргументов) и LuaHandler
-- (DrawScreen получает vsx, vsy; мы всё равно берём размеры через API).
-- Статус: статическая проверка luac -p; в движке не запускался.

function widget:GetInfo()
    return {
        name    = "Example GL HUD",
        desc    = "Минимальный HUD: ресурсы, время, выделение",
        author  = "Recoil Engine Documentation",
        date    = "2026-12-19",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

local font
local cached = {
    metal = 0, metalMax = 0,
    energy = 0, energyMax = 0,
    time = 0,
    selected = 0,
}

local function RefreshData()
    local teamID = Spring.GetMyTeamID()
    if teamID then
        local metal, mStore = Spring.GetTeamResources(teamID, "metal")
        local energy, eStore = Spring.GetTeamResources(teamID, "energy")
        cached.metal = math.floor(metal or 0)
        cached.metalMax = math.floor(mStore or 0)
        cached.energy = math.floor(energy or 0)
        cached.energyMax = math.floor(eStore or 0)
    end
    cached.time = math.floor(Spring.GetGameSeconds() or 0)
    cached.selected = #Spring.GetSelectedUnits()
end

function widget:Initialize()
    font = gl.LoadFont("fonts/FreeSansBold.otf", 14, 2, 15.0)
end

function widget:Shutdown()
    if font then
        gl.DeleteFont(font)
        font = nil
    end
end

function widget:Update()
    RefreshData()
end

function widget:DrawScreen()
    if Spring.IsGUIHidden() then
        return
    end
    local vsx, vsy = Spring.GetViewGeometry()

    gl.Color(0.05, 0.07, 0.11, 0.82)
    gl.Rect(0, vsy - 44, vsx, vsy)
    gl.Color(0.25, 0.65, 1.0, 1.0)
    gl.Rect(0, vsy - 46, vsx, vsy - 44)

    if not font then
        font = gl.LoadFont("fonts/FreeSansBold.otf", 14, 2, 15.0)
    end

    font:Begin()
    font:SetTextColor({ 0.95, 0.97, 1.0, 1.0 })
    local line = string.format(
        "Metal %d/%d   Energy %d/%d   Time %ds   Selected %d",
        cached.metal, cached.metalMax,
        cached.energy, cached.energyMax,
        cached.time, cached.selected
    )
    font:Print(line, 14, vsy - 23, 14, "v")
    font:End()
end
