-- Виджет системы обнаружения: панель телеметрии (RulesParams), состояние
-- выбранного юнита (cloak/LOS/radar) и мировые кольца радиуса сенсора/ghost.
-- F7 скрывает/показывает оверлей (состояние хранится в конфиге).

function widget:GetInfo()
	return {
		name = "Detection Overlay",
		desc = "Индикация обнаружения, маскировки и радиусов сенсора (F7).",
		author = "Recoil Engine Documentation",
		date = "2026-12-19",
		license = "GPL-3.0-or-later",
		layer = 5,
		enabled = true,
	}
end

local CONFIG_KEY = "detection_overlay_visible"
local LOS_INLOS = (LosMask and LosMask.INLOS) or 1
local LOS_INRADAR = (LosMask and LosMask.INRADAR) or 2
local LOS_PREVLOS = (LosMask and LosMask.PREVLOS) or 4
local LOS_CONTRADAR = (LosMask and LosMask.CONTRADAR) or 8

local visible = true
local toggleKey = nil
local cachedSelected = nil

local function GetNum(teamID, name, default)
	local value = Spring.GetTeamRulesParam(teamID, name)
	if type(value) == "number" then
		return value
	end
	return default or 0
end

local function HasBit(value, bit)
	return math.floor((tonumber(value) or 0) / bit) % 2 >= 1
end

local function DecodeLos(mask)
	mask = tonumber(mask) or 0
	local parts = {}
	if HasBit(mask, LOS_INLOS) then parts[#parts + 1] = "LOS" end
	if HasBit(mask, LOS_INRADAR) then parts[#parts + 1] = "RADAR" end
	if HasBit(mask, LOS_PREVLOS) then parts[#parts + 1] = "PREVLOS" end
	if HasBit(mask, LOS_CONTRADAR) then parts[#parts + 1] = "CONTRADAR" end
	if #parts == 0 then parts[1] = "нет" end
	return table.concat(parts, "+")
end

local function DrawGroundCircle(x, y, z, radius, segments)
	if radius <= 0 then
		return
	end
	segments = segments or 48
	gl.BeginEnd(GL.LINE_LOOP, function()
		for i = 0, segments - 1 do
			local a = (i / segments) * math.pi * 2
			gl.Vertex(x + math.cos(a) * radius, y, z + math.sin(a) * radius)
		end
	end)
end

function widget:Initialize()
	visible = Spring.GetConfigInt(CONFIG_KEY, 1) ~= 0
	toggleKey = Spring.GetKeyCode("f7")
	Spring.Echo("[detection] overlay widget initialized (F7 toggles)")
end

function widget:Shutdown()
	Spring.Echo("[detection] overlay widget shutdown")
end

function widget:KeyPress(key, mods, isRepeat)
	if key == toggleKey and not isRepeat then
		visible = not visible
		Spring.SetConfigInt(CONFIG_KEY, visible and 1 or 0)
		return true
	end
	return false
end

local function RefreshSelected()
	local selected = Spring.GetSelectedUnits()
	if not selected or #selected == 0 then
		cachedSelected = nil
		return
	end
	local unitID = selected[1]
	local defID = Spring.GetUnitDefID(unitID)
	local ud = defID and UnitDefs[defID] or nil
	local x, y, z = Spring.GetUnitPosition(unitID)
	local allyTeam = Spring.GetMyAllyTeamID()
	local losMask = Spring.GetUnitLosState(unitID, allyTeam, true) or 0
	local cloaked = Spring.GetUnitIsCloaked(unitID)
	local name = ud and (ud.humanName or ud.name) or ("#" .. tostring(unitID))
	local role = Spring.GetUnitRulesParam(unitID, "det_role")
	cachedSelected = {
		unitID = unitID,
		name = name,
		role = role or (ud and ud.customParams and ud.customParams.detectRole) or "?",
		x = x or 0, y = y or 0, z = z or 0,
		cloaked = cloaked and true or false,
		losMask = losMask,
		inLos = Spring.IsUnitInLos(unitID, allyTeam) and true or false,
		inRadar = Spring.IsUnitInRadar(unitID, allyTeam) and true or false,
		defID = defID,
		isSensor = (role == "sensor") or (ud and ud.customParams and ud.customParams.detectRole == "sensor") or false,
		defRadar = ud and ud.radarDistance or 0,
		pingedFrame = Spring.GetUnitRulesParam(unitID, "det_pinged_frame"),
		losMasks = Spring.GetUnitRulesParam(unitID, "det_los_masks"),
	}
end

function widget:Update(dt)
	if not visible then
		return
	end
	RefreshSelected()
end

function widget:DrawWorld()
	if not visible or not cachedSelected then
		return
	end
	local sel = cachedSelected
	local y = sel.y + 3

	gl.LineWidth(2.0)
	gl.DepthTest(false)

	if sel.isSensor then
		gl.Color(0.25, 0.95, 1.0, 0.85)
		DrawGroundCircle(sel.x, y, sel.z, 500)
		if sel.defRadar and sel.defRadar > 0 then
			gl.Color(1.0, 0.85, 0.25, 0.65)
			DrawGroundCircle(sel.x, y, sel.z, sel.defRadar, 64)
		end
	elseif sel.role == "ghost" then
		if sel.cloaked then
			gl.Color(0.35, 1.0, 0.55, 0.95)
		else
			gl.Color(1.0, 0.35, 0.35, 0.95)
		end
		DrawGroundCircle(sel.x, y, sel.z, 34, 32)
	end

	gl.LineWidth(1.0)
	gl.Color(1, 1, 1, 1)
	gl.DepthTest(false)
end

function widget:DrawScreen(viewSizeX, viewSizeY)
	if not visible then
		return
	end
	local teamID = Spring.GetMyTeamID()
	if not teamID then
		return
	end

	local lines = {
		"Обнаружение (F7)",
		string.format("Сенсоры: %d  Ghost: %d  В маскировке: %d",
			math.floor(GetNum(teamID, "det_sensors")),
			math.floor(GetNum(teamID, "det_ghosts")),
			math.floor(GetNum(teamID, "det_cloaked"))),
		string.format("Контакты пина: %d  Ближние: %d  LOS/радар: %d",
			math.floor(GetNum(teamID, "det_contacts")),
			math.floor(GetNum(teamID, "det_close_contacts")),
			math.floor(GetNum(teamID, "det_los_contacts"))),
		string.format("Событий пинга по нашим Ghost: %d  кадр скана: %d",
			math.floor(GetNum(teamID, "det_ping_events")),
			math.floor(GetNum(teamID, "det_scan_frame"))),
	}

	if cachedSelected then
		local sel = cachedSelected
		lines[#lines + 1] = string.format("Выбран: %s [%s]", sel.name, tostring(sel.role))
		lines[#lines + 1] = string.format("Cloak: %s   LOS: %s   Radar: %s",
			sel.cloaked and "да" or "нет",
			sel.inLos and "да" or "нет",
			sel.inRadar and "да" or "нет")
		lines[#lines + 1] = string.format("GetUnitLosState: %s", DecodeLos(sel.losMask))
		if sel.role == "ghost" and sel.losMasks then
			lines[#lines + 1] = "Маски по allyteam: " .. tostring(sel.losMasks)
		end
		if sel.role == "sensor" then
			lines[#lines + 1] = string.format("Радиусы: Lua-пинг 500, radar %d",
				math.floor(sel.defRadar or 0))
		end
	else
		lines[#lines + 1] = "Выберите Ghost или Sensor для деталей."
	end

	local panelW, panelH = 520, 18 + #lines * 21
	local x, y = 16, viewSizeY - panelH - 16
	gl.Color(0.02, 0.07, 0.08, 0.78)
	gl.Rect(x, y, x + panelW, y + panelH)
	gl.Color(0.25, 0.8, 0.75, 0.9)
	gl.Rect(x, y + panelH - 2, x + panelW, y + panelH)
	for i, line in ipairs(lines) do
		if i == 1 then
			gl.Color(0.65, 1.0, 0.92, 0.98)
		elseif string.find(line, "Выбран", 1, true) then
			gl.Color(1.0, 0.95, 0.7, 0.95)
		else
			gl.Color(0.9, 0.97, 0.96, 0.94)
		end
		gl.Text(line, x + 12, y + panelH - 20 - (i - 1) * 21, i == 1 and 15 or 13, "so")
	end
end
