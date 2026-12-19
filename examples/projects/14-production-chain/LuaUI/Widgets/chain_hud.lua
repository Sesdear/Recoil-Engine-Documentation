-- Unsynced HUD проекта «Производственная цепочка».
-- Показывает ресурсы, стадию цепочки, счётчики, очереди заводов и статус
-- блокировки продвинутого юнита (данные из RulesParams synced-гаджета).

function widget:GetInfo()
	return {
		name = "Chain HUD",
		desc = "Панель производственной цепочки и ресурсов команды.",
		author = "Recoil Engine Documentation",
		date = "2026-12-19",
		license = "GPL-3.0-or-later",
		layer = 0,
		enabled = true,
	}
end

local STAGE_NAMES = {
	[0] = "нет шахтёра",
	[1] = "добыча (miner)",
	[2] = "переработка (refinery)",
	[3] = "производство (factory)",
}

local function GetNum(teamID, name, default)
	local value = Spring.GetTeamRulesParam(teamID, name)
	if type(value) == "number" then
		return value
	end
	return default or 0
end

function widget:Initialize()
	Spring.Echo("[production-chain] HUD initialized")
end

function widget:DrawScreen(viewSizeX, viewSizeY)
	local teamID = Spring.GetMyTeamID()
	if not teamID then
		return
	end

	local stage = math.floor(GetNum(teamID, "pc_stage", 0))
	local unlocked = GetNum(teamID, "pc_heavy_unlocked", 0) > 0.5
	local metal, mStore, mPull, mIncome, mExpense = Spring.GetTeamResources(teamID, "metal")
	local energy, eStore, ePull, eIncome, eExpense = Spring.GetTeamResources(teamID, "energy")

	local lines = {
		string.format("Цепочка: стадия %d — %s", stage, STAGE_NAMES[stage] or "?"),
		string.format("Miner: %d  Refinery: %d  Factory: %d",
			math.floor(GetNum(teamID, "pc_miners", 0)),
			math.floor(GetNum(teamID, "pc_refineries", 0)),
			math.floor(GetNum(teamID, "pc_factories", 0))),
		string.format("Tank: %d  Heavy: %d  Очередь заводов: %d",
			math.floor(GetNum(teamID, "pc_tanks", 0)),
			math.floor(GetNum(teamID, "pc_heavies", 0)),
			math.floor(GetNum(teamID, "pc_queue_total", 0))),
		string.format("Metal: %.0f/%.0f  (+%.1f/s, расход %.1f/s)",
			metal or 0, mStore or 0, mIncome or 0, mExpense or 0),
		string.format("Energy: %.0f/%.0f  (+%.1f/s, расход %.1f/s)",
			energy or 0, eStore or 0, eIncome or 0, eExpense or 0),
		string.format("pc_heavy: %s", unlocked and "РАЗБЛОКИРОВАН" or "заблокирован (нужны miner + refinery)"),
	}

	local panelW, panelH = 560, 24 + #lines * 22
	local x, y = 16, viewSizeY - panelH - 16
	gl.Color(0.03, 0.05, 0.08, 0.72)
	gl.Rect(x, y, x + panelW, y + panelH)
	gl.Color(0.55, 0.85, 1.0, 0.9)
	gl.Rect(x, y + panelH - 2, x + panelW, y + panelH)

	gl.Color(0.95, 0.97, 1.0, 0.95)
	for i, line in ipairs(lines) do
		local color = (i == 6 and unlocked) and { 0.55, 1.0, 0.65, 1.0 } or { 0.92, 0.95, 1.0, 0.95 }
		gl.Color(color)
		gl.Text(line, x + 12, y + panelH - 18 - (i - 1) * 22, 14, "do")
	end
end

function widget:Shutdown()
	Spring.Echo("[production-chain] HUD shutdown")
end
