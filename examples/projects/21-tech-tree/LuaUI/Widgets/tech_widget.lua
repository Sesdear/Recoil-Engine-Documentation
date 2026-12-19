-- Unsynced-виджет технологического дерева: читает публичные TeamRulesParams
-- (tech_progress, tech_state, tech_unlocked, tech_labs) и рисует панель с
-- полосой прогресса исследования.

function widget:GetInfo()
	return {
		name = "Tech Tree Progress",
		desc = "Панель исследования Tech Heavy и подсказки по лаборатории/командиру.",
		author = "Recoil Engine Documentation",
		date = "2026-12-19",
		license = "GPL-3.0-or-later",
		layer = 5,
		enabled = true,
	}
end

local STATE_TEXT = {
	[0] = "не исследовано (постройте Tech Lab)",
	[1] = "исследование идёт",
	[2] = "исследовано — Tech Heavy открыт",
	[3] = "пауза: нет живой Tech Lab",
}

local function GetNum(teamID, key, default)
	local value = Spring.GetTeamRulesParam(teamID, key)
	if type(value) == "number" then
		return value
	end
	return default or 0
end

local function DrawProgressBar(x, y, w, h, progress)
	gl.Color(0.12, 0.15, 0.2, 0.9)
	gl.Rect(x, y, x + w, y + h)
	local clamped = math.max(0, math.min(1, progress or 0))
	if clamped > 0 then
		gl.Color(0.3, 0.75, 1.0, 0.95)
		gl.Rect(x, y, x + w * clamped, y + h)
	end
	gl.Color(0.75, 0.85, 0.95, 0.6)
	gl.Rect(x, y + h - 1, x + w, y + h)
end

function widget:Initialize()
	Spring.Echo("[tech-tree] UI widget initialized")
end

function widget:Shutdown()
	Spring.Echo("[tech-tree] UI widget shutdown")
end

function widget:DrawScreen(viewSizeX, viewSizeY)
	local teamID = Spring.GetMyTeamID()
	if not teamID then
		return
	end

	local progress = GetNum(teamID, "tech_progress", 0)
	local state = math.floor(GetNum(teamID, "tech_state", 0))
	local unlocked = GetNum(teamID, "tech_unlocked", 0) > 0.5
	local labs = math.floor(GetNum(teamID, "tech_labs", 0))
	local costM = math.floor(GetNum(teamID, "tech_cost_metal", 150))
	local costE = math.floor(GetNum(teamID, "tech_cost_energy", 150))
	local denied = Spring.GetTeamRulesParam(teamID, "tech_denied_reason")

	local lines = {
		"Технологическое дерево",
		"Tech Heavy: " .. (STATE_TEXT[state] or "?"),
		string.format("Прогресс: %.0f%%   Лабораторий: %d", progress * 100, labs),
		string.format("Стоимость: %d metal / %d energy, 20 с", costM, costE),
		unlocked and "Командир: в меню строительства добавлен Tech Heavy."
			or "Командир: Tech Heavy заблокирован до исследования.",
	}

	local selected = Spring.GetSelectedUnits()
	if selected and #selected > 0 then
		local unitID = selected[1]
		local defID = Spring.GetUnitDefID(unitID)
		local ud = defID and UnitDefs[defID] or nil
		local name = ud and (ud.humanName or ud.name) or "юнит"
		if ud and ud.customParams and ud.customParams.isLab then
			lines[#lines + 1] = string.format("Выбрана лаборатория %s: команда Research Tech Heavy.", name)
		elseif ud and ud.customParams and ud.customParams.isCommander then
			lines[#lines + 1] = string.format("Выбран командир %s: стройте Lab и исследуйте Tech Heavy.", name)
		else
			lines[#lines + 1] = "Выбран: " .. name
		end
	end
	if type(denied) == "string" and denied ~= "" then
		lines[#lines + 1] = "Последний отказ: " .. denied
	end

	local panelW = 520
	local panelH = 26 + #lines * 21 + 34
	local x, y = 16, viewSizeY - panelH - 16
	gl.Color(0.02, 0.05, 0.1, 0.8)
	gl.Rect(x, y, x + panelW, y + panelH)
	gl.Color(0.35, 0.68, 1.0, 0.95)
	gl.Rect(x, y + panelH - 2, x + panelW, y + panelH)

	for i, line in ipairs(lines) do
		if i == 1 then
			gl.Color(0.7, 0.9, 1.0, 0.98)
		elseif i == 2 then
			gl.Color(unlocked and 0.55 or 0.92, unlocked and 1.0 or 0.93, unlocked and 0.65 or 0.98, 0.96)
		else
			gl.Color(0.9, 0.95, 1.0, 0.93)
		end
		gl.Text(line, x + 12, y + panelH - 22 - (i - 1) * 21, i == 1 and 15 or 13, "so")
	end

	DrawProgressBar(x + 16, y + 20, panelW - 32, 12, progress)
	gl.Color(0.9, 0.95, 1.0, 0.95)
	gl.Text(string.format("%.0f%%", progress * 100), x + panelW - 16, y + 22, 12, "rso")
end
