-- Unsynced-виджет пользовательских команд:
--   * кнопки в панели и горячие клавиши B (beacon), H (щит Warden);
--   * GiveOrderToUnit из LuaUI;
--   * CommandNotify — наблюдает выдачу пользовательских команд;
--   * IsAbove/GetTooltip/MousePress — обработка панели.

function widget:GetInfo()
	return {
		name = "Custom Command Panel",
		desc = "Панель и горячие клавиши пользовательских команд (B — маяк, H — щит).",
		author = "Recoil Engine Documentation",
		date = "2026-12-19",
		license = "GPL-3.0-or-later",
		layer = 10,
		enabled = true,
	}
end

local CMD_BEACON = 34000
local CMD_SHIELD = 34001

local beaconKey = nil
local shieldKey = nil
local buttonRects = { beacon = nil, shield = nil }
local titleRect = nil

local function GetRole(unitID)
	local defID = Spring.GetUnitDefID(unitID)
	if not defID then
		return nil
	end
	local ud = UnitDefs[defID]
	return ud and ud.customParams and ud.customParams.cmdRole or nil
end

local function FindSelectedByRole(role)
	local selected = Spring.GetSelectedUnits()
	if not selected then
		return nil
	end
	for _, unitID in ipairs(selected) do
		if GetRole(unitID) == role then
			return unitID
		end
	end
	return nil
end

local function IssueCommand(cmdID, role, label)
	local unitID = FindSelectedByRole(role)
	if not unitID then
		Spring.Echo("[custom-command] выберите юнита с ролью " .. tostring(role))
		return false
	end
	local ok = Spring.GiveOrderToUnit(unitID, cmdID, {}, {})
	Spring.Echo(string.format("[custom-command] %s -> unit %d, ok=%s", label, unitID, tostring(ok)))
	return ok
end

local function ComputePanel(viewSizeX, viewSizeY)
	local x = 16
	local w = 430
	local h = 150
	local y = viewSizeY - h - 16
	buttonRects.beacon = { x + 12, y + 18, x + 204, y + 58 }
	buttonRects.shield = { x + 216, y + 18, x + 408, y + 58 }
	titleRect = { x, y, x + w, y + h }
	return x, y, w, h
end

local function InRect(px, py, rect)
	return rect and px >= rect[1] and px <= rect[3] and py >= rect[2] and py <= rect[4]
end

function widget:Initialize()
	beaconKey = Spring.GetKeyCode("b")
	shieldKey = Spring.GetKeyCode("h")
	Spring.Echo("[custom-command] command widget initialized (B/H)")
end

function widget:Shutdown()
	Spring.Echo("[custom-command] command widget shutdown")
end

function widget:KeyPress(key, mods, isRepeat)
	if isRepeat then
		return false
	end
	if key == beaconKey then
		return IssueCommand(CMD_BEACON, "commander", "Build Beacon (B)") and true or false
	elseif key == shieldKey then
		return IssueCommand(CMD_SHIELD, "warden", "Warden Shield (H)") and true or false
	end
	return false
end

function widget:CommandNotify(cmdID, cmdParams, options)
	if cmdID == CMD_BEACON or cmdID == CMD_SHIELD then
		Spring.Echo(string.format("[custom-command] CommandNotify cmdID=%d", cmdID))
	end
	return false -- не удалять команду
end

function widget:IsAbove(x, y)
	local vsx, vsy = Spring.GetViewGeometry()
	ComputePanel(vsx, vsy)
	return InRect(x, y, titleRect)
end

function widget:GetTooltip(x, y)
	local vsx, vsy = Spring.GetViewGeometry()
	ComputePanel(vsx, vsy)
	if InRect(x, y, buttonRects.beacon) then
		return "Построить маяк рядом с выбранным командиром (50M/50E)"
	end
	if InRect(x, y, buttonRects.shield) then
		return "Переключить щит выбранного Warden (расход энергии)"
	end
	return "Панель пользовательских команд"
end

function widget:MousePress(x, y, button)
	if button ~= 1 then
		return false
	end
	if InRect(x, y, buttonRects.beacon) then
		IssueCommand(CMD_BEACON, "commander", "Build Beacon (клик)")
		return true
	end
	if InRect(x, y, buttonRects.shield) then
		IssueCommand(CMD_SHIELD, "warden", "Warden Shield (клик)")
		return true
	end
	return false
end

function widget:DrawScreen(viewSizeX, viewSizeY)
	local x, y, w, h = ComputePanel(viewSizeX, viewSizeY)
	local teamID = Spring.GetMyTeamID()

	gl.Color(0.08, 0.05, 0.02, 0.78)
	gl.Rect(x, y, x + w, y + h)
	gl.Color(0.95, 0.62, 0.3, 0.9)
	gl.Rect(x, y + h - 2, x + w, y + h)

	gl.Color(0.98, 0.95, 0.9, 0.98)
	gl.Text("Пользовательские команды (B / H)", x + 12, y + h - 20, 15, "so")

	for name, rect in pairs(buttonRects) do
		local selected = (name == "beacon") and FindSelectedByRole("commander") or FindSelectedByRole("warden")
		gl.Color(selected and 0.25 or 0.15, selected and 0.24 or 0.15, selected and 0.18 or 0.14, 0.92)
		gl.Rect(rect[1], rect[2], rect[3], rect[4])
		gl.Color(selected and 0.95 or 0.6, selected and 0.7 or 0.55, selected and 0.35 or 0.45, 0.95)
		gl.Rect(rect[1], rect[4] - 2, rect[3], rect[4])
		local label = (name == "beacon") and "B: Build Beacon" or "H: Warden Shield"
		gl.Color(0.95, 0.95, 0.95, 0.95)
		gl.Text(label, (rect[1] + rect[3]) * 0.5, rect[2] + 16, 14, "cso")
	end

	local beaconCount = teamID and (Spring.GetTeamRulesParam(teamID, "cmd_beacons") or 0) or 0
	local info = string.format("Маяков: %d  |  Выбранных юнитов: %d",
		math.floor(beaconCount), #(Spring.GetSelectedUnits() or {}))
	gl.Color(0.82, 0.78, 0.7, 0.9)
	gl.Text(info, x + 12, y + h - 56, 12, "so")
	gl.Text("Щит: CommandFallback + EditUnitCmdDesc; маяк: CreateUnit (50M/50E).", x + 12, y + 6, 11, "so")
end
