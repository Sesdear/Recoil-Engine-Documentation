-- Минимальный HUD-виджет (unsynced LuaUI).
-- Обработчик basecontent вызывает widget:GetInfo(), затем Initialize()
-- и DrawScreen(viewSizeX, viewSizeY). Поле описания — `desc`.
-- API: Spring.GetMyTeamID/GetTeamResources (LuaSyncedRead), gl.Color/gl.Text (LuaOpenGL).

function widget:GetInfo()
	return {
		name    = "Hello HUD",
		desc    = "Выводит строку состояния с ресурсами команды.",
		author  = "Recoil Engine Documentation",
		date    = "2026-12-19",
		license = "GPL-3.0-or-later",
		layer   = 0,
		enabled = true,
	}
end

function widget:Initialize()
	Spring.Echo("[minimal-game] LuaUI widget initialized")
end

function widget:DrawScreen(viewSizeX, viewSizeY)
	local teamID = Spring.GetMyTeamID()
	local metal, metalStorage = Spring.GetTeamResources(teamID, "metal")
	local energy, energyStorage = Spring.GetTeamResources(teamID, "energy")
	local seconds = Spring.GetGameSeconds() or 0

	local text = string.format(
		"[minimal-game]  t=%ds  metal=%d/%d  energy=%d/%d",
		math.floor(seconds),
		math.floor(metal or 0), math.floor(metalStorage or 0),
		math.floor(energy or 0), math.floor(energyStorage or 0)
	)

	gl.Color(1.0, 1.0, 1.0, 0.95)
	gl.Text(text, viewSizeX * 0.5, 24, 16, "cs")
end

function widget:Shutdown()
	Spring.Echo("[minimal-game] LuaUI widget shutdown")
end
