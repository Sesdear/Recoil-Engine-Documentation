-- Unsynced HUD-виджет проекта 11-factory.

function widget:GetInfo()
	return {
		name    = "Factory HUD",
		desc    = "Подсказка по фабрике и ресурсам.",
		author  = "Recoil Engine Documentation",
		date    = "2026-12-19",
		license = "GPL-3.0-or-later",
		layer   = 0,
		enabled = true,
	}
end

local function FormatResource(current, storage, income)
	return string.format("%d/%d (+%.1f/s)", math.floor(current or 0),
		math.floor(storage or 0), income or 0)
end

function widget:Initialize()
	Spring.Echo("[11-factory] HUD widget initialized")
end

function widget:DrawScreen(viewSizeX, viewSizeY)
	local teamID = Spring.GetMyTeamID()
	local metal, mStorage, _, mIncome = Spring.GetTeamResources(teamID, "metal")
	local energy, eStorage, _, eIncome = Spring.GetTeamResources(teamID, "energy")
	local seconds = Spring.GetGameSeconds() or 0

	gl.Color(1.0, 1.0, 1.0, 0.95)
	gl.Text("Factory Project  |  t = " .. math.floor(seconds) .. " s", viewSizeX * 0.5, 22, 17, "cs")
	gl.Color(0.75, 0.9, 1.0, 0.95)
	gl.Text("Metal: " .. FormatResource(metal, mStorage, mIncome) ..
		"    Energy: " .. FormatResource(energy, eStorage, eIncome),
		viewSizeX * 0.5, 48, 14, "cs")
	gl.Color(0.85, 0.85, 0.85, 0.9)
	gl.Text("factory (4x4) строит factory_tank; builder строит factory. /queue_tank — заказать танк.",
		viewSizeX * 0.5, 72, 12, "cs")
end

function widget:Shutdown()
	Spring.Echo("[11-factory] HUD widget shutdown")
end
