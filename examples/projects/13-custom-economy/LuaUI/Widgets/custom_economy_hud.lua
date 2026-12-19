-- Unsynced HUD-виджет проекта 13-custom-economy.
-- Читает TeamRulesParam своей команды (losAccess public) и GameRulesParam.
-- Показывает RP, скорость начисления, уровень исследований и цену уровня.

function widget:GetInfo()
	return {
		name    = "Custom Economy HUD",
		desc    = "Показывает Research Points, research_level и подсказку /research.",
		author  = "Recoil Engine Documentation",
		date    = "2026-12-19",
		license = "GPL-3.0-or-later",
		layer   = 0,
		enabled = true,
	}
end

function widget:Initialize()
	Spring.Echo("[13-custom-economy] HUD widget initialized")
end

function widget:DrawScreen(viewSizeX, viewSizeY)
	local teamID = Spring.GetMyTeamID()
	local rp = Spring.GetTeamRulesParam(teamID, "rp")
	local rate = Spring.GetTeamRulesParam(teamID, "rp_rate")
	local level = Spring.GetTeamRulesParam(teamID, "research_level")
	local cost = Spring.GetGameRulesParam("rp_cost") or 100
	local baseRate = Spring.GetGameRulesParam("rp_base_rate") or 2

	local metal, mStorage, _, mIncome = Spring.GetTeamResources(teamID, "metal")
	local energy, eStorage, _, eIncome = Spring.GetTeamResources(teamID, "energy")
	local seconds = Spring.GetGameSeconds() or 0

	local title = string.format("Custom Economy Project  |  t = %d s", math.floor(seconds))
	local rpText
	if rp == nil then
		rpText = string.format("Research Points: ожидание GameStart (cost=%d, base rate=%d/s)",
			cost, baseRate)
	else
		rpText = string.format(
			"Research Points: %.0f / %d   (+%.0f/s)   research_level: %.0f",
			rp, cost, rate or 0, level or 0)
	end

	gl.Color(1.0, 1.0, 1.0, 0.95)
	gl.Text(title, viewSizeX * 0.5, 22, 17, "cs")

	gl.Color(0.95, 0.85, 0.45, 0.95)
	gl.Text(rpText, viewSizeX * 0.5, 50, 16, "cs")

	gl.Color(0.75, 0.9, 1.0, 0.9)
	gl.Text(string.format("Metal: %.0f (+%.1f/s)   Energy: %.0f (+%.1f/s)",
		metal or 0, mIncome or 0, energy or 0, eIncome or 0), viewSizeX * 0.5, 76, 13, "cs")

	gl.Color(0.85, 0.85, 0.85, 0.9)
	gl.Text("Нативные metal/energy — движок; RP живёт в TeamRulesParam/GameRulesParam (Lua). /research — потратить RP.",
		viewSizeX * 0.5, 100, 12, "cs")
end

function widget:Shutdown()
	Spring.Echo("[13-custom-economy] HUD widget shutdown")
end
