-- Виджет наблюдения за Lua AI: показывает публичные TeamRulesParams bot_*
-- для команд, которыми управляет SimpleBot (видно в том числе зрителям).

function widget:GetInfo()
	return {
		name = "Bot HUD",
		desc = "Состояние Lua AI SimpleBot по командам (RulesParams).",
		author = "Recoil Engine Documentation",
		date = "2026-12-19",
		license = "GPL-3.0-or-later",
		layer = 5,
		enabled = true,
	}
end

local function GetStr(teamID, key, default)
	local value = Spring.GetTeamRulesParam(teamID, key)
	if type(value) == "string" then
		return value
	end
	return default or ""
end

local function GetNum(teamID, key, default)
	local value = Spring.GetTeamRulesParam(teamID, key)
	if type(value) == "number" then
		return value
	end
	return default or 0
end

function widget:Initialize()
	Spring.Echo("[simple-bot] HUD widget initialized")
end

function widget:DrawScreen(viewSizeX, viewSizeY)
	local lines = {}
	for _, teamID in ipairs(Spring.GetTeamList()) do
		if GetNum(teamID, "bot_active", 0) > 0.5 then
			lines[#lines + 1] = string.format(
				"Team %d (%s): %s | builder %d, solar %d, factory %d, tank %d, queue %d",
				teamID, GetStr(teamID, "bot_name", "?"),
				GetStr(teamID, "bot_state", "?"),
				math.floor(GetNum(teamID, "bot_builders")),
				math.floor(GetNum(teamID, "bot_solars")),
				math.floor(GetNum(teamID, "bot_factories")),
				math.floor(GetNum(teamID, "bot_tanks")),
				math.floor(GetNum(teamID, "bot_factory_queue")))
		end
	end

	if #lines == 0 then
		lines[1] = "Lua AI SimpleBot не активен (нужен start-script с [AI0] ShortName=SimpleBot)."
	else
		table.insert(lines, 1, "Lua AI SimpleBot")
	end

	local panelW, panelH = 640, 16 + #lines * 20
	local x, y = 16, viewSizeY - panelH - 16
	gl.Color(0.05, 0.045, 0.02, 0.78)
	gl.Rect(x, y, x + panelW, y + panelH)
	gl.Color(0.95, 0.82, 0.35, 0.9)
	gl.Rect(x, y + panelH - 2, x + panelW, y + panelH)
	for i, line in ipairs(lines) do
		gl.Color(i == 1 and 1.0 or 0.94, i == 1 and 0.92 or 0.92, i == 1 and 0.65 or 0.85, 0.95)
		gl.Text(line, x + 12, y + panelH - 18 - (i - 1) * 20, i == 1 and 15 or 12, "so")
	end
end
