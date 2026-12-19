-- Unsynced HUD-виджет проекта 06-tank-rotating-turret.

function widget:GetInfo()
	return {
		name    = "Tank HUD",
		desc    = "Подсказка по танку с вращающейся башней.",
		author  = "Recoil Engine Documentation",
		date    = "2026-12-19",
		license = "GPL-3.0-or-later",
		layer   = 0,
		enabled = true,
	}
end

function widget:Initialize()
	Spring.Echo("[06-tank-rotating-turret] HUD widget initialized")
end

function widget:DrawScreen(viewSizeX, viewSizeY)
	local teamID = Spring.GetMyTeamID()
	local metal = Spring.GetTeamResources(teamID, "metal") or 0
	local energy = Spring.GetTeamResources(teamID, "energy") or 0
	local seconds = Spring.GetGameSeconds() or 0

	gl.Color(1.0, 1.0, 1.0, 0.95)
	gl.Text("Tank Turret Project  |  t = " .. math.floor(seconds) .. " s", viewSizeX * 0.5, 22, 17, "cs")
	gl.Color(0.75, 0.9, 1.0, 0.95)
	gl.Text(string.format("Metal: %d    Energy: %d", math.floor(metal), math.floor(energy)),
		viewSizeX * 0.5, 48, 14, "cs")
	gl.Color(0.85, 0.85, 0.85, 0.9)
	gl.Text("tank.lua: AimWeapon1 вращает turret/barrel; /spawntarget — новая мишень.",
		viewSizeX * 0.5, 72, 12, "cs")
end

function widget:Shutdown()
	Spring.Echo("[06-tank-rotating-turret] HUD widget shutdown")
end
