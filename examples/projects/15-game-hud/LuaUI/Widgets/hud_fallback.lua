-- Минимальный OpenGL-виджет (запасной HUD без RmlUi).
-- Если RmlUi доступен, виджет отключается в Initialize; иначе рисует
-- компактную строку ресурсов через gl.Color/gl.Text.

function widget:GetInfo()
	return {
		name = "Minimal HUD Fallback",
		desc = "Минимальный OpenGL HUD, если RmlUi недоступен.",
		author = "Recoil Engine Documentation",
		date = "2026-12-19",
		license = "GPL-3.0-or-later",
		layer = 1,
		enabled = true,
	}
end

function widget:Initialize()
	if RmlUi then
		widgetHandler:RemoveWidget()
		return
	end
	Spring.Echo("[rml-hud] fallback OpenGL HUD active")
end

function widget:DrawScreen(viewSizeX, viewSizeY)
	local teamID = Spring.GetMyTeamID()
	if not teamID then
		return
	end
	local metal, mStore = Spring.GetTeamResources(teamID, "metal")
	local energy, eStore = Spring.GetTeamResources(teamID, "energy")
	local text = string.format("Metal %.0f/%.0f   Energy %.0f/%.0f   t=%ds",
		metal or 0, mStore or 0, energy or 0, eStore or 0,
		math.floor(Spring.GetGameSeconds() or 0))
	gl.Color(0.04, 0.07, 0.1, 0.7)
	gl.Rect(12, viewSizeY - 44, 12 + 500, viewSizeY - 12)
	gl.Color(0.85, 0.95, 1.0, 0.95)
	gl.Text(text, 22, viewSizeY - 34, 15, "so")
end
