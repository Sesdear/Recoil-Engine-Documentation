-- Unsynced HUD «Minimal Recoil RTS» на OpenGL (gl.Rect/gl.Text).
-- Панель ресурсов, фракции, выбранного юнита, подсказок и баннер победы/поражения.
-- Данные фракции/победы читаются из публичных RulesParams synced-гаджета.

function widget:GetInfo()
	return {
		name = "Minimal RTS HUD",
		desc = "Ресурсы, фракция, выбранный юнит, подсказки и баннер победы/поражения.",
		author = "Recoil Engine Documentation",
		date = "2026-12-19",
		license = "GPL-3.0-or-later",
		layer = 0,
		enabled = true,
	}
end

local ROLE_HINTS = {
	commander = "Командир: постройте Generator, затем Factory.",
	engineer = "Инженер: строит/ремонтирует Generator.",
	infantry = "Пехота: приказы Move/Attack; дешёвый юнит.",
	tank = "Танк: основная ударная сила, Fight к врагу.",
	air = "Авиация: быстрый юнит, летает над картой.",
	factory = "Factory: производит Engineer, Infantry, Tank, Air.",
	generator = "Generator: +8 энергии/с и +2 металла/с.",
}

local function GetNum(teamID, key, default)
	local value = Spring.GetTeamRulesParam(teamID, key)
	if type(value) == "number" then
		return value
	end
	return default or 0
end

local function GetStr(teamID, key, default)
	local value = Spring.GetTeamRulesParam(teamID, key)
	if type(value) == "string" then
		return value
	end
	return default or ""
end

local function FormatTime(seconds)
	seconds = math.floor(seconds or 0)
	return string.format("%d:%02d", math.floor(seconds / 60), seconds % 60)
end

local function DrawBar(x, y, w, h, fraction, color)
	gl.Color(0.12, 0.15, 0.2, 0.9)
	gl.Rect(x, y, x + w, y + h)
	local f = math.max(0, math.min(1, fraction or 0))
	if f > 0 then
		gl.Color(color[1], color[2], color[3], 0.95)
		gl.Rect(x, y, x + w * f, y + h)
	end
end

local function DrawBanner(viewSizeX, viewSizeY)
	if (Spring.GetGameRulesParam("rts_game_over") or 0) < 0.5 then
		return
	end
	local myTeam = Spring.GetMyTeamID()
	local winner = Spring.GetGameRulesParam("rts_winner") or -1
	local text
	if type(winner) == "number" and winner >= 0 then
		local name = GetStr(winner, "rts_faction_name", "?")
		if myTeam and myTeam == winner then
			text = string.format("ПОБЕДА! Фракция %s", name)
		else
			text = string.format("ПОБЕДА команды %d (%s)", winner, name)
		end
	else
		text = "Матч завершён"
	end
	local w, h = 620, 74
	local x = (viewSizeX - w) * 0.5
	local y = viewSizeY * 0.72
	gl.Color(0.05, 0.03, 0.02, 0.85)
	gl.Rect(x, y, x + w, y + h)
	gl.Color(1.0, 0.85, 0.35, 0.95)
	gl.Rect(x, y + h - 3, x + w, y + h)
	gl.Color(1.0, 0.95, 0.8, 0.98)
	gl.Text(text, viewSizeX * 0.5, y + 28, 24, "cso")
end

function widget:Initialize()
	Spring.Echo("[minimal-rts] HUD initialized")
end

function widget:Shutdown()
	Spring.Echo("[minimal-rts] HUD shutdown")
end

function widget:DrawScreen(viewSizeX, viewSizeY)
	local teamID = Spring.GetMyTeamID()
	if not teamID then
		DrawBanner(viewSizeX, viewSizeY)
		return
	end

	local factionKey = GetStr(teamID, "rts_faction", "?")
	local factionName = GetStr(teamID, "rts_faction_name", factionKey)
	local defeated = GetNum(teamID, "rts_defeated", 0) > 0.5
	local winner = Spring.GetGameRulesParam("rts_winner") or -1
	local metal, mStore, _, mIncome = Spring.GetTeamResources(teamID, "metal")
	local energy, eStore, _, eIncome = Spring.GetTeamResources(teamID, "energy")
	local seconds = Spring.GetGameSeconds() or 0

	local panelW, panelH = 640, 196
	local x, y = 16, viewSizeY - panelH - 16
	gl.Color(0.02, 0.04, 0.08, 0.78)
	gl.Rect(x, y, x + panelW, y + panelH)

	local r, g, b = Spring.GetTeamColor(teamID)
	gl.Color(r or 0.5, g or 0.7, b or 1.0, 0.95)
	gl.Rect(x, y + panelH - 3, x + panelW, y + panelH)
	gl.Rect(x + 12, y + 12, x + 52, y + 28)

	local lines = {
		string.format("Minimal Recoil RTS — %s (%s)   t=%s", factionName, factionKey, FormatTime(seconds)),
		string.format("Metal: %.0f / %.0f  (%+.1f/s)     Energy: %.0f / %.0f  (%+.1f/s)",
			metal or 0, mStore or 0, mIncome or 0, energy or 0, eStore or 0, eIncome or 0),
		string.format("Живых юнитов: %d  Командиров: %d  Заводов: %d",
			math.floor(GetNum(teamID, "rts_units_live")),
			math.floor(GetNum(teamID, "rts_commanders")),
			math.floor(GetNum(teamID, "rts_factories"))),
	}

	local selected = Spring.GetSelectedUnits()
	if selected and #selected > 0 then
		local unitID = selected[1]
		local defID = Spring.GetUnitDefID(unitID)
		local ud = defID and UnitDefs[defID] or nil
		local name = ud and (ud.humanName or ud.name) or ("#" .. tostring(unitID))
		local health, maxHealth = Spring.GetUnitHealth(unitID)
		local role = Spring.GetUnitRulesParam(unitID, "rts_role") or "?"
		local hint = ROLE_HINTS[role] or "Выберите юнита или отдайте приказ."
		lines[#lines + 1] = string.format("Выбран: %s [%s]  HP %.0f/%.0f",
			name, tostring(role), health or 0, maxHealth or 0)
		lines[#lines + 1] = hint
	else
		lines[#lines + 1] = "Выберите командира и постройте Generator / Factory."
		lines[#lines + 1] = "Factory строит Engineer, Infantry, Tank и Air; победа — уничтожить врага."
	end

	for i, line in ipairs(lines) do
		if i == 1 then
			gl.Color(0.78, 0.93, 1.0, 0.98)
		elseif i == 3 then
			gl.Color(0.85, 0.95, 0.9, 0.95)
		elseif i == 5 then
			gl.Color(1.0, 0.92, 0.65, 0.95)
		else
			gl.Color(0.92, 0.95, 0.98, 0.94)
		end
		gl.Text(line, x + 64, y + panelH - 22 - (i - 1) * 22, i == 1 and 15 or 13, "so")
	end

	DrawBar(x + 16, y + 26, 280, 10, (mStore and mStore > 0) and (metal / mStore) or 0, { 0.35, 0.75, 1.0 })
	DrawBar(x + 316, y + 26, 280, 10, (eStore and eStore > 0) and (energy / eStore) or 0, { 0.95, 0.8, 0.3 })
	gl.Color(0.8, 0.88, 0.95, 0.9)
	gl.Text("Metal", x + 16, y + 8, 11, "so")
	gl.Text("Energy", x + 316, y + 8, 11, "so")

	if defeated then
		gl.Color(0.02, 0.02, 0.02, 0.72)
		gl.Rect(x, y, x + panelW, y + panelH)
		gl.Color(1.0, 0.35, 0.35, 0.98)
		gl.Text("ПОРАЖЕНИЕ: ваша команда потеряла все юниты", x + panelW * 0.5, y + panelH * 0.5, 18, "cso")
	end

	if type(winner) == "number" and winner >= 0 and winner == teamID then
		gl.Color(0.55, 1.0, 0.65, 0.96)
		gl.Text("Победа!", x + panelW - 16, y + panelH - 22, 15, "rso")
	end

	DrawBanner(viewSizeX, viewSizeY)
end
