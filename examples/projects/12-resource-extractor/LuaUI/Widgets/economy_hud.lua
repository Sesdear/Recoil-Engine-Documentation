-- Unsynced HUD-виджет проекта 12-resource-extractor.

function widget:GetInfo()
	return {
		name    = "Economy HUD",
		desc    = "Показывает metal/energy: запас, доход, расход, вместимость.",
		author  = "Recoil Engine Documentation",
		date    = "2026-12-19",
		license = "GPL-3.0-or-later",
		layer   = 0,
		enabled = true,
	}
end

function widget:Initialize()
	Spring.Echo("[12-resource-extractor] HUD widget initialized")
end

function widget:DrawScreen(viewSizeX, viewSizeY)
	local teamID = Spring.GetMyTeamID()
	local metal, mStorage, mPull, mIncome, mExpense = Spring.GetTeamResources(teamID, "metal")
	local energy, eStorage, ePull, eIncome, eExpense = Spring.GetTeamResources(teamID, "energy")
	local seconds = Spring.GetGameSeconds() or 0

	local metalText = string.format("Metal: %.0f/%.0f  income %.1f/s  expense %.1f/s  pull %.1f/s",
		metal or 0, mStorage or 0, mIncome or 0, mExpense or 0, mPull or 0)
	local energyText = string.format("Energy: %.0f/%.0f  income %.1f/s  expense %.1f/s  pull %.1f/s",
		energy or 0, eStorage or 0, eIncome or 0, eExpense or 0, ePull or 0)

	gl.Color(1.0, 1.0, 1.0, 0.95)
	gl.Text("Resource Project  |  t = " .. math.floor(seconds) .. " s", viewSizeX * 0.5, 22, 17, "cs")
	gl.Color(0.8, 0.9, 0.75, 0.95)
	gl.Text(metalText, viewSizeX * 0.5, 48, 13, "cs")
	gl.Color(0.75, 0.9, 1.0, 0.95)
	gl.Text(energyText, viewSizeX * 0.5, 68, 13, "cs")
	gl.Color(0.85, 0.85, 0.85, 0.85)
	gl.Text("solar: energyMake; tidal: tidalGenerator*Game.tidal; wind: windGenerator; mex: extractsMetal на металл-карте.",
		viewSizeX * 0.5, 92, 12, "cs")
end

function widget:Shutdown()
	Spring.Echo("[12-resource-extractor] HUD widget shutdown")
end
