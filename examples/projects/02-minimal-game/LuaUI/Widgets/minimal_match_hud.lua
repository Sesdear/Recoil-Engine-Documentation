-- Unsynced HUD-виджет проекта 02-minimal-game.
-- Показывает фазу матча, оставшееся время, ресурсы команды и результат.
-- GameRulesParam доступны для чтения из LuaUI (Spring.GetGameRulesParam).

function widget:GetInfo()
	return {
		name    = "Minimal Match HUD",
		desc    = "Фаза матча, таймер, ресурсы команды и итог.",
		author  = "Recoil Engine Documentation",
		date    = "2026-12-19",
		license = "GPL-3.0-or-later",
		layer   = 0,
		enabled = true,
	}
end

local function FormatResource(current, storage, income)
	return string.format("%d/%d (+%.1f/s)",
		math.floor(current or 0),
		math.floor(storage or 0),
		income or 0)
end

function widget:Initialize()
	Spring.Echo("[02-minimal-game] HUD widget initialized")
end

function widget:DrawScreen(viewSizeX, viewSizeY)
	local teamID = Spring.GetMyTeamID()
	local metal, mStorage, _, mIncome = Spring.GetTeamResources(teamID, "metal")
	local energy, eStorage, _, eIncome = Spring.GetTeamResources(teamID, "energy")
	local seconds = Spring.GetGameSeconds() or 0

	local phase = Spring.GetGameRulesParam("match_phase") or "waiting"
	local limit = Spring.GetGameRulesParam("match_time_limit") or 60
	local result = Spring.GetGameRulesParam("match_result") or ""
	local remaining = math.max(0, math.floor(limit - seconds))

	local title = string.format("Minimal Game Project  |  phase: %s  |  t = %ds", phase, math.floor(seconds))
	local timer = string.format("Time limit: %ds  (left: %ds)", limit, remaining)
	local eco = string.format("Metal: %s    Energy: %s",
		FormatResource(metal, mStorage, mIncome),
		FormatResource(energy, eStorage, eIncome))

	gl.Color(1.0, 1.0, 1.0, 0.95)
	gl.Text(title, viewSizeX * 0.5, 22, 17, "cs")

	gl.Color(0.75, 0.9, 1.0, 0.95)
	gl.Text(eco, viewSizeX * 0.5, 48, 15, "cs")
	gl.Text(timer, viewSizeX * 0.5, 70, 13, "cs")

	if phase == "finished" then
		gl.Color(1.0, 0.85, 0.35, 1.0)
		gl.Text("Match finished: " .. result, viewSizeX * 0.5, 98, 18, "cs")
	end

	gl.Color(0.85, 0.85, 0.85, 0.85)
	gl.Text("Юнитов нет: проект проверяет загрузку игры, гаджета, виджета и GameOver по таймеру.",
		viewSizeX * 0.5, viewSizeY - 24, 12, "cs")
end

function widget:Shutdown()
	Spring.Echo("[02-minimal-game] HUD widget shutdown")
end
