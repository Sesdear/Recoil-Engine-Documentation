-- Unsynced HUD-виджет проекта 04-first-unit-model.

function widget:GetInfo()
	return {
		name    = "Model Unit HUD",
		desc    = "Подсказка по модельному юниту и ресурсы команды.",
		author  = "Recoil Engine Documentation",
		date    = "2026-12-19",
		license = "GPL-3.0-or-later",
		layer   = 0,
		enabled = true,
	}
end

function widget:Initialize()
	Spring.Echo("[04-first-unit-model] HUD widget initialized")
end

function widget:DrawScreen(viewSizeX, viewSizeY)
	local teamID = Spring.GetMyTeamID()
	local metal = Spring.GetTeamResources(teamID, "metal") or 0
	local energy = Spring.GetTeamResources(teamID, "energy") or 0
	local seconds = Spring.GetGameSeconds() or 0

	gl.Color(1.0, 1.0, 1.0, 0.95)
	gl.Text("First Unit Model Project  |  t = " .. math.floor(seconds) .. " s",
		viewSizeX * 0.5, 22, 17, "cs")

	gl.Color(0.75, 0.9, 1.0, 0.95)
	gl.Text(string.format("Metal: %d    Energy: %d", math.floor(metal), math.floor(energy)),
		viewSizeX * 0.5, 48, 14, "cs")

	gl.Color(0.85, 0.85, 0.85, 0.9)
	gl.Text("model_unit: S3O из двух pieces (base, top), TGA-текстура, collisionVolume box. /modelunit — ещё один.",
		viewSizeX * 0.5, 72, 12, "cs")
end

function widget:Shutdown()
	Spring.Echo("[04-first-unit-model] HUD widget shutdown")
end
