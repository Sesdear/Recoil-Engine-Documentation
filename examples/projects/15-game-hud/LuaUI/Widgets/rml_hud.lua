-- RmlUi HUD-виджет проекта 15.
-- Использует документ luaui/widgets/rml_hud.rml и стили rml_hud.rcss,
-- обновляет DataModel через RmlUi.Context:OpenDataModel.
-- ВАЖНО: результат OpenDataModel обязательно сохраняется в переменной
-- (см. getting-started-with-rmlui.md), иначе движок может упасть при
-- обращении RML к модели.

function widget:GetInfo()
	return {
		name = "Rml HUD",
		desc = "Панель ресурсов, выбранных юнитов и команд на RmlUi.",
		author = "Recoil Engine Documentation",
		date = "2026-12-19",
		license = "GPL-3.0-or-later",
		layer = 0,
		enabled = true,
	}
end

local MODEL_NAME = "hud_model"
local UPDATE_INTERVAL = 0.1
local model = {
	metal = "0 / 0",
	metal_flow = "+0.0/s",
	energy = "0 / 0",
	energy_flow = "+0.0/s",
	game_time = "0:00",
	selected_count = 0,
	selected_name = "—",
	selected_health = "—",
	selected_status = "—",
	command_text = "Выберите юнита или постройте генератор.",
	help_visible = true,
	help_text = "ЛКМ — выбор; ПКМ — приказ; B — открыть меню строительства. HUD управляется RML/RCSS.",
}

local document
local dataHandle
local helpVisible = true
local accumulator = 0

local function FormatTime(seconds)
	seconds = math.floor(seconds or 0)
	local m = math.floor(seconds / 60)
	local s = seconds % 60
	return string.format("%d:%02d", m, s)
end

local function GetUnitDisplayName(defID)
	local ud = UnitDefs[defID]
	if not ud then
		return "Юнит #" .. tostring(defID)
	end
	return ud.humanName or ud.name or ("Юнит #" .. tostring(defID))
end

local function CollectCommandNames(unitID)
	local descs = Spring.GetUnitCmdDescs(unitID)
	if not descs then
		return nil
	end
	local names = {}
	for _, desc in ipairs(descs) do
		if desc.name and desc.name ~= "" and not desc.hidden then
			names[#names + 1] = desc.name
			if #names >= 5 then
				break
			end
		end
	end
	if #names == 0 then
		return nil
	end
	return table.concat(names, ", ")
end

function widget:Initialize()
	if not RmlUi then
		Spring.Echo("[rml-hud] RmlUi API unavailable; disabled")
		widgetHandler:RemoveWidget()
		return
	end

	VFS.Include("luaui/rml_setup.lua", nil, VFS.RAW_FIRST)

	widget.rmlContext = RmlUi.GetContext("shared")
	if not widget.rmlContext then
		widget.rmlContext = RmlUi.CreateContext("shared")
	end
	if not widget.rmlContext then
		Spring.Echo("[rml-hud] failed to get/create RmlUi context 'shared'")
		widgetHandler:RemoveWidget()
		return
	end

	dataHandle = widget.rmlContext:OpenDataModel(MODEL_NAME, model, widget)
	if not dataHandle then
		Spring.Echo("[rml-hud] OpenDataModel failed:", MODEL_NAME)
		widgetHandler:RemoveWidget()
		return
	end

	document = widget.rmlContext:LoadDocument("luaui/widgets/rml_hud.rml", widget)
	if not document then
		Spring.Echo("[rml-hud] failed to load luaui/widgets/rml_hud.rml")
		widget.rmlContext:RemoveDataModel(MODEL_NAME)
		widgetHandler:RemoveWidget()
		return
	end

	document:ReloadStyleSheet()
	document:Show()
	Spring.Echo("[rml-hud] RmlUi HUD initialized")
end

function widget:ToggleHelp()
	helpVisible = not helpVisible
	if dataHandle then
		dataHandle.help_visible = helpVisible
	end
end

function widget:Update(dt)
	accumulator = accumulator + (dt or 0)
	if accumulator < UPDATE_INTERVAL then
		return
	end
	accumulator = 0

	if not dataHandle then
		return
	end

	local teamID = Spring.GetMyTeamID()
	if not teamID then
		return
	end

	local metal, mStore, _, mIncome = Spring.GetTeamResources(teamID, "metal")
	local energy, eStore, _, eIncome = Spring.GetTeamResources(teamID, "energy")

	dataHandle.metal = string.format("%d / %d", math.floor(metal or 0), math.floor(mStore or 0))
	dataHandle.metal_flow = string.format("%+.1f/s", mIncome or 0)
	dataHandle.energy = string.format("%d / %d", math.floor(energy or 0), math.floor(eStore or 0))
	dataHandle.energy_flow = string.format("%+.1f/s", eIncome or 0)
	dataHandle.game_time = FormatTime(Spring.GetGameSeconds())

	local selected = Spring.GetSelectedUnits()
	local count = selected and #selected or 0
	dataHandle.selected_count = count

	if count == 0 then
		dataHandle.selected_name = "—"
		dataHandle.selected_health = "—"
		dataHandle.selected_status = "—"
		dataHandle.command_text = "Выберите юнита или постройте генератор (HUD Generator)."
		return
	end

	local unitID = selected[1]
	local defID = Spring.GetUnitDefID(unitID)
	dataHandle.selected_name = GetUnitDisplayName(defID) ..
		(count > 1 and string.format(" (+%d)", count - 1) or "")

	local health, maxHealth = Spring.GetUnitHealth(unitID)
	if health and maxHealth and maxHealth > 0 then
		dataHandle.selected_health = string.format("HP: %.0f / %.0f (%.0f%%)",
			health, maxHealth, 100 * health / maxHealth)
	else
		dataHandle.selected_health = "HP: —"
	end

	local beingBuilt = Spring.GetUnitIsBeingBuilt(unitID)
	local cloaked = Spring.GetUnitIsCloaked(unitID)
	local status = {}
	status[#status + 1] = beingBuilt and "строится" or "готов"
	if cloaked then
		status[#status + 1] = "замаскирован"
	end
	if count > 1 then
		status[#status + 1] = "выбрана группа"
	end
	dataHandle.selected_status = table.concat(status, ", ")

	local cmdText = CollectCommandNames(unitID)
	if cmdText then
		dataHandle.command_text = "Команды: " .. cmdText
	else
		dataHandle.command_text = "Нет доступных команд (юнит без приказов)."
	end
end

function widget:Shutdown()
	if widget.rmlContext then
		if document then
			document:Close()
			document = nil
		end
		widget.rmlContext:RemoveDataModel(MODEL_NAME)
	end
	dataHandle = nil
	Spring.Echo("[rml-hud] RmlUi HUD shutdown")
end
