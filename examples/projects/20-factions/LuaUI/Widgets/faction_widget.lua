-- UI-индикация фракций: своя фракция, цвет команды, состав и список команд.

function widget:GetInfo()
	return {
		name = "Faction Panel",
		desc = "Показывает фракцию (side), allyteam и состав команды.",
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
	Spring.Echo("[factions] UI panel initialized")
end

function widget:Shutdown()
	Spring.Echo("[factions] UI panel shutdown")
end

function widget:DrawScreen(viewSizeX, viewSizeY)
	local teamID = Spring.GetMyTeamID()
	if not teamID then
		return
	end

	local factionKey = GetStr(teamID, "faction", "?")
	local factionName = GetStr(teamID, "faction_name", factionKey)
	local side = GetStr(teamID, "faction_side", "?")
	local _, leader, isDead, hasAI, teamSide, allyTeam, income = Spring.GetTeamInfo(teamID, false)
	local r, g, b = Spring.GetTeamColor(teamID)

	local lines = {
		"Фракции Recoil",
		string.format("Команда %d: %s (%s)", teamID, factionName, factionKey),
		string.format("side (start-script) = %s | allyteam = %s",
			tostring(side ~= "" and side or teamSide or "?"), tostring(allyTeam or "?")),
		string.format("Юнитов фракции: %d  Командиров: %d",
			math.floor(GetNum(teamID, "faction_units")),
			math.floor(GetNum(teamID, "faction_commanders"))),
		string.format("AI: %s  income x%.2f  /faction — сведения в чат",
			hasAI and "да" or "нет", tonumber(income) or 1),
	}

	local panelW, panelH = 470, 24 + #lines * 22 + 28
	local x, y = 16, viewSizeY - panelH - 16
	gl.Color(0.04, 0.03, 0.08, 0.78)
	gl.Rect(x, y, x + panelW, y + panelH)
	gl.Color(r or 0.6, g or 0.6, b or 0.9, 0.95)
	gl.Rect(x, y + panelH - 3, x + panelW, y + panelH)

	-- Цветовой образец команды.
	gl.Rect(x + 12, y + 12, x + 52, y + 28)

	for i, line in ipairs(lines) do
		if i == 1 then
			gl.Color(0.82, 0.95, 1.0, 0.98)
		else
			gl.Color(0.92, 0.9, 0.96, 0.94)
		end
		gl.Text(line, x + 64, y + panelH - 22 - (i - 1) * 22, i == 1 and 15 or 13, "so")
	end

	-- Список известных команд с фракциями.
	local listY = y + panelH - 22 - #lines * 22 - 4
	gl.Color(0.65, 0.72, 0.85, 0.9)
	local shown = 0
	for _, tid in ipairs(Spring.GetTeamList()) do
		local name = Spring.GetTeamRulesParam(tid, "faction_name")
		if type(name) == "string" and #name > 0 then
			local key = GetStr(tid, "faction", "?")
			local marker = (tid == teamID) and " *" or ""
			gl.Text(string.format("team %d: %s (%s)%s", tid, name, key, marker),
				x + 16, listY - shown * 18, 12, "so")
			shown = shown + 1
			if shown >= 6 then
				break
			end
		end
	end
end
