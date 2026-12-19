-- Unsynced HUD-виджет проекта 01-hello-world.
-- Менеджер LuaHandler из basecontent вызывает GetInfo(), Initialize(),
-- DrawScreen(viewSizeX, viewSizeY) и Shutdown().
-- API: Spring.GetMyTeamID, Spring.GetTeamResources, Spring.GetGameSeconds (LuaSyncedRead),
-- gl.Color/gl.Text (LuaOpenGL; только внутри DrawScreen).

function widget:GetInfo()
	return {
		name    = "Hello HUD",
		desc    = "Выводит приветствие и базовое состояние команды на экран.",
		author  = "Recoil Engine Documentation",
		date    = "2026-12-19",
		license = "GPL-3.0-or-later",
		layer   = 0,
		enabled = true,
	}
end

function widget:Initialize()
	Spring.Echo("[01-hello-world] LuaUI widget initialized")
end

function widget:DrawScreen(viewSizeX, viewSizeY)
	local teamID = Spring.GetMyTeamID()
	local metal = Spring.GetTeamResources(teamID, "metal") or 0
	local energy = Spring.GetTeamResources(teamID, "energy") or 0
	local seconds = Spring.GetGameSeconds() or 0

	gl.Color(0.55, 0.85, 1.0, 0.95)
	gl.Text("Hello World from LuaUI!", viewSizeX * 0.5, 28, 20, "cs")

	gl.Color(1.0, 1.0, 1.0, 0.9)
	gl.Text(string.format(
		"[01-hello-world] t=%ds  metal=%d  energy=%d",
		math.floor(seconds), math.floor(metal), math.floor(energy)
	), viewSizeX * 0.5, 58, 14, "cs")
end

function widget:Shutdown()
	Spring.Echo("[01-hello-world] LuaUI widget shutdown")
end
