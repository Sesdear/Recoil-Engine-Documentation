-- Пользовательский LuaUI-виджет: координатный и статистический оверлей.
-- Демонстрирует жизненный цикл виджета, горячую клавишу F8, обработку
-- мыши (сворачивание панели по клику на заголовок), IsAbove/GetTooltip,
-- обновление данных в Update и рисование в DrawScreen/DrawWorld.
--
-- Координаты LuaUI: начало (0,0) — левый нижний угол области вида;
-- MousePress/GetMouseState/DrawScreen используют одну систему координат.

function widget:GetInfo()
	return {
		name = "Coordinate & Selection Overlay",
		desc = "Оверлей камеры, курсора, FPS и статистики выбранного юнита (F8).",
		author = "Recoil Engine Documentation",
		date = "2026-12-19",
		license = "GPL-3.0-or-later",
		layer = 10,
		enabled = true,
	}
end

local CONFIG_KEY = "coord_overlay_visible"
local UPDATE_INTERVAL = 0.05
local PANEL_LEFT = 16
local PANEL_WIDTH = 360
local PANEL_MARGIN = 16
local HEADER_HEIGHT = 26
local LINE_HEIGHT = 19
local FOOTER_HEIGHT = 22

local visible = true
local expanded = true
local accumulator = 0
local toggleKey = nil

local state = {
	viewSizeX = 0,
	viewSizeY = 0,
	fps = 0,
	frame = 0,
	time = 0,
	camX = 0, camY = 0, camZ = 0,
	dirX = 0, dirY = 0, dirZ = 0,
	mouseX = 0, mouseY = 0,
	groundValid = false,
	groundX = 0, groundY = 0, groundZ = 0,
	selectedCount = 0,
	selValid = false,
	selName = "-",
	selHealth = 0,
	selMaxHealth = 0,
	selX = 0, selY = 0, selZ = 0,
	selSpeed = 0,
	selStatus = "-",
}

local function GetPanelRect(viewSizeX, viewSizeY)
	local panelTop = viewSizeY - PANEL_MARGIN
	local bodyLines = expanded and 8 or 0
	local panelHeight = HEADER_HEIGHT + bodyLines * LINE_HEIGHT + (expanded and FOOTER_HEIGHT or 0)
	local panelBottom = panelTop - panelHeight
	return PANEL_LEFT, panelBottom, PANEL_LEFT + PANEL_WIDTH, panelTop
end

local function IsInRect(x, y, x1, y1, x2, y2)
	return x >= x1 and x <= x2 and y >= y1 and y <= y2
end

local function IsInPanel(x, y)
	if not visible then
		return false
	end
	local vsx, vsy = Spring.GetViewGeometry()
	local x1, y1, x2, y2 = GetPanelRect(vsx, vsy)
	return IsInRect(x, y, x1, y1, x2, y2)
end

local function IsInHeader(x, y)
	if not visible then
		return false
	end
	local vsx, vsy = Spring.GetViewGeometry()
	local x1, y1, x2, y2 = GetPanelRect(vsx, vsy)
	return IsInRect(x, y, x1, y2 - HEADER_HEIGHT, x2, y2)
end

function widget:Initialize()
	local saved = Spring.GetConfigInt(CONFIG_KEY, 1)
	visible = (saved ~= 0)
	toggleKey = Spring.GetKeyCode("f8")
	Spring.Echo("[widget-overlay] initialized: F8 toggles overlay, click header to collapse")
end

function widget:Shutdown()
	Spring.Echo("[widget-overlay] shutdown")
end

function widget:KeyPress(key, mods, isRepeat)
	if key == toggleKey and not isRepeat then
		visible = not visible
		Spring.SetConfigInt(CONFIG_KEY, visible and 1 or 0)
		Spring.Echo("[widget-overlay] overlay " .. (visible and "visible" or "hidden"))
		return true
	end
	return false
end

function widget:MousePress(x, y, button)
	if not visible then
		return false
	end
	if button ~= 1 then
		return false
	end
	if IsInHeader(x, y) then
		expanded = not expanded
		return true
	end
	if IsInPanel(x, y) then
		return true
	end
	return false
end

function widget:IsAbove(x, y)
	return IsInPanel(x, y)
end

function widget:GetTooltip(x, y)
	if IsInHeader(x, y) then
		return "ЛКМ: свернуть/развернуть оверлей; F8: скрыть/показать"
	end
	return "Оверлей координат и выбранного юнита (перетаскивание не поддерживается)"
end

local function RefreshState()
	local vsx, vsy = Spring.GetViewGeometry()
	state.viewSizeX = vsx
	state.viewSizeY = vsy
	state.fps = Spring.GetFPS() or 0
	state.frame = Spring.GetGameFrame() or 0
	state.time = Spring.GetGameSeconds() or 0
	state.camX, state.camY, state.camZ = Spring.GetCameraPosition()
	state.dirX, state.dirY, state.dirZ = Spring.GetCameraDirection()
	state.mouseX, state.mouseY = Spring.GetMouseState()

	local desc, gpos = Spring.TraceScreenRay(state.mouseX, state.mouseY, true)
	if type(gpos) == "table" then
		state.groundValid = true
		state.groundX = gpos[1] or 0
		state.groundY = gpos[2] or 0
		state.groundZ = gpos[3] or 0
	else
		state.groundValid = false
	end

	local selected = Spring.GetSelectedUnits()
	state.selectedCount = selected and #selected or 0
	state.selValid = false
	if state.selectedCount > 0 then
		local unitID = selected[1]
		local defID = Spring.GetUnitDefID(unitID)
		local ud = defID and UnitDefs[defID] or nil
		local health, maxHealth = Spring.GetUnitHealth(unitID)
		local x, y, z = Spring.GetUnitPosition(unitID)
		local vx, vy, vz = Spring.GetUnitVelocity(unitID)
		local losRaw = Spring.GetUnitLosState(unitID, Spring.GetMyAllyTeamID(), true) or 0
		local status = {}
		if losRaw > 0 then
			status[#status + 1] = string.format("LOS=0x%X", losRaw)
		end
		if Spring.IsUnitInLos(unitID) then
			status[#status + 1] = "inLOS"
		end
		if Spring.IsUnitInRadar(unitID) then
			status[#status + 1] = "inRadar"
		end
		if Spring.GetUnitIsCloaked(unitID) then
			status[#status + 1] = "cloaked"
		end

		state.selValid = true
		state.selName = ud and (ud.humanName or ud.name) or ("unit #" .. tostring(unitID))
		state.selHealth = health or 0
		state.selMaxHealth = maxHealth or 0
		state.selX = x or 0
		state.selY = y or 0
		state.selZ = z or 0
		state.selSpeed = math.sqrt((vx or 0) ^ 2 + (vy or 0) ^ 2 + (vz or 0) ^ 2)
		state.selStatus = #status > 0 and table.concat(status, " ") or "ok"
	end
end

function widget:Update(dt)
	accumulator = accumulator + (dt or 0)
	if accumulator < UPDATE_INTERVAL then
		return
	end
	accumulator = 0
	RefreshState()
end

function widget:DrawScreen(viewSizeX, viewSizeY)
	if not visible then
		return
	end

	local x1, y1, x2, y2 = GetPanelRect(viewSizeX, viewSizeY)

	gl.Color(0.02, 0.04, 0.08, 0.78)
	gl.Rect(x1, y1, x2, y2)
	gl.Color(0.55, 0.48, 0.95, 0.95)
	gl.Rect(x1, y2 - 2, x2, y2)

	local title = string.format("Overlay (F8): %s   [%s]", visible and "ON" or "OFF", expanded and "▼" or "▶")
	gl.Color(0.95, 0.96, 1.0, 0.98)
	gl.Text(title, x1 + 10, y2 - 18, 14, "so")

	if not expanded then
		return
	end

	local gx = state.groundValid and string.format("%.0f, %.0f, %.0f", state.groundX, state.groundY, state.groundZ) or "вне карты"
	local lines = {
		string.format("Frame %d  t=%.1fs  FPS=%d", state.frame, state.time, state.fps),
		string.format("Camera %.0f, %.0f, %.0f", state.camX, state.camY, state.camZ),
		string.format("LookDir %.2f, %.2f, %.2f", state.dirX, state.dirY, state.dirZ),
		string.format("Mouse ground: %s", gx),
		string.format("Selected: %d", state.selectedCount),
		state.selValid and string.format("%s  HP %.0f/%.0f", state.selName, state.selHealth, state.selMaxHealth) or "Юнит не выбран",
		state.selValid and string.format("Pos %.0f, %.0f, %.0f  v=%.1f", state.selX, state.selY, state.selZ, state.selSpeed) or "—",
		state.selValid and state.selStatus or "—",
	}
	for i, line in ipairs(lines) do
		local ty = y2 - HEADER_HEIGHT - (i - 1) * LINE_HEIGHT - 6
		if i == 7 and state.selValid then
			gl.Color(0.82, 0.86, 1.0, 0.95)
		else
			gl.Color(0.90, 0.93, 0.97, 0.95)
		end
		gl.Text(line, x1 + 10, ty, 13, "so")
	end

	gl.Color(0.72, 0.78, 0.88, 0.9)
	gl.Text("F8 — скрыть; ЛКМ по заголовку — свернуть", x1 + 10, y1 + 6, 11, "so")
end

function widget:DrawWorld()
	if not visible then
		return
	end
	gl.Color(1.0, 0.82, 0.2, 0.95)
	gl.LineWidth(2.0)
	gl.DepthTest(false)

	if state.groundValid then
		local x, y, z = state.groundX, state.groundY, state.groundZ
		gl.BeginEnd(GL.LINES, function()
			gl.Vertex(x, y, z)
			gl.Vertex(x, y + 80, z)
			gl.Vertex(x - 20, y, z)
			gl.Vertex(x + 20, y, z)
			gl.Vertex(x, y, z - 20)
			gl.Vertex(x, y, z + 20)
		end)
	end

	if state.selValid then
		local x, y, z = state.selX, state.selY, state.selZ
		local radius = 28
		gl.Color(0.45, 0.85, 1.0, 0.95)
		gl.BeginEnd(GL.LINE_LOOP, function()
			for i = 0, 31 do
				local a = i * math.pi * 2 / 32
				gl.Vertex(x + math.cos(a) * radius, y + 2, z + math.sin(a) * radius)
			end
		end)
	end

	gl.LineWidth(1.0)
	gl.Color(1, 1, 1, 1)
	gl.DepthTest(false)
end
