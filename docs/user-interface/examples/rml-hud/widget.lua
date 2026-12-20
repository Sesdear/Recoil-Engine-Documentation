-- HUD на RmlUi (только LuaUI).
-- Файлы hud.rml и hud.rcss должны лежать рядом в VFS:
--   LuaUI/Widgets/rml_hud_example.lua
--   LuaUI/Widgets/rml_hud.rml
--   LuaUI/Widgets/rml_hud.rcss
-- Статус: статическая проверка luac -p; в движке не запускался.

if not RmlUi then
    return false
end

local widget = widget

function widget:GetInfo()
    return {
        name    = "Example Rml HUD",
        desc    = "RmlUi HUD: ресурсы, время, выделение, сворачиваемая панель",
        author  = "Recoil Engine Documentation",
        date    = "2026-12-19",
        license = "GPL-3.0-or-later",
        layer   = -1000000,
        enabled = true,
    }
end

local MODEL_NAME = "example_hud_model"

local function GetContext()
    return RmlUi.GetContext("shared") or RmlUi.CreateContext("shared")
end

local function ApplyState()
    local dm = widget.dm
    if not dm then
        return
    end
    local teamID = Spring.GetMyTeamID()
    local metal, metalMax, energy, energyMax = 0, 0, 0, 0
    if teamID then
        metal, metalMax = Spring.GetTeamResources(teamID, "metal")
        energy, energyMax = Spring.GetTeamResources(teamID, "energy")
    end
    local m = math.floor(metal or 0)
    local mm = math.floor(metalMax or 0)
    local e = math.floor(energy or 0)
    local em = math.floor(energyMax or 0)
    local t = math.floor(Spring.GetGameSeconds() or 0)
    local sel = #Spring.GetSelectedUnits()

    if dm.metal ~= m then dm.metal = m end
    if dm.metalMax ~= mm then dm.metalMax = mm end
    if dm.energy ~= e then dm.energy = e end
    if dm.energyMax ~= em then dm.energyMax = em end
    if dm.time ~= t then dm.time = t end
    if dm.selected ~= sel then dm.selected = sel end
end

function widget:Initialize()
    widget.ctx = GetContext()
    if not widget.ctx then
        Spring.Echo("[rml_hud] RmlUi context unavailable")
        return
    end

    widget.model = {
        title = "Example Rml HUD",
        metal = 0,
        metalMax = 0,
        energy = 0,
        energyMax = 0,
        time = 0,
        selected = 0,
        expanded = true,
        labels = {
            metal = "Metal",
            energy = "Energy",
            time = "Time",
            selected = "Selected",
        },
    }

    widget.dm = widget.ctx:OpenDataModel(MODEL_NAME, widget.model)
    if not widget.dm then
        Spring.Echo("[rml_hud] Failed to open data model")
        return
    end

    widget.doc = widget.ctx:LoadDocument("luaui/widgets/rml_hud.rml", widget)
    if not widget.doc then
        Spring.Echo("[rml_hud] Failed to load luaui/widgets/rml_hud.rml")
        widget.ctx:RemoveDataModel(MODEL_NAME)
        widget.dm = nil
        return
    end
    widget.doc:Show()
    ApplyState()
end

function widget:Update()
    if widget.dm then
        ApplyState()
    end
end

function widget:TogglePanel()
    if widget.dm then
        widget.dm.expanded = not widget.dm.expanded
    end
end

function widget:Shutdown()
    if widget.ctx then
        widget.ctx:RemoveDataModel(MODEL_NAME)
    end
    if widget.doc then
        widget.doc:Close()
    end
    widget.doc = nil
    widget.dm = nil
    widget.ctx = nil
end
