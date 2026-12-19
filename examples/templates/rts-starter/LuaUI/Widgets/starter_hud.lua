-- Unsynced HUD-виджет шаблона RTS Starter.
-- Показывает ресурсы своей команды, время матча и подсказку по управлению.
-- Использует только API из LuaSyncedRead / LuaOpenGL.

function widget:GetInfo()
	return {
		name    = "Starter HUD",
		desc    = "Минимальный HUD: ресурсы, время, подсказка.",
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
	Spring.Echo("[rts-starter] HUD widget initialized")
end

function widget:DrawScreen(viewSizeX, viewSizeY)
	local teamID = Spring.GetMyTeamID()
	local metal, mStorage, _, mIncome = Spring.GetTeamResources(teamID, "metal")
	local energy, eStorage, _, eIncome = Spring.GetTeamResources(teamID, "energy")
	local seconds = Spring.GetGameSeconds() or 0

	local title = string.format("RTS Starter  |  t = %d s", math.floor(seconds))
	local eco = string.format("Metal: %s    Energy: %s",
		FormatResource(metal, mStorage, mIncome),
		FormatResource(energy, eStorage, eIncome))
	local hint = "Select builder -> build Factory (4x4) or Generator (2x2); Factory builds Tanks."

	gl.Color(1.0, 1.0, 1.0, 0.95)
	gl.Text(title, viewSizeX * 0.5, 22, 18, "cs")

	gl.Color(0.75, 0.9, 1.0, 0.95)
	gl.Text(eco, viewSizeX * 0.5, 48, 15, "cs")

	gl.Color(0.85, 0.85, 0.85, 0.85)
	gl.Text(hint, viewSizeX * 0.5, 70, 12, "cs")
end

function widget:Shutdown()
	Spring.Echo("[rts-starter] HUD widget shutdown")
end
