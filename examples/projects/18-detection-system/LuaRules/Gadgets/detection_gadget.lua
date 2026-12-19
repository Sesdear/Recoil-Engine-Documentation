-- Synced-гаджет системы обнаружения.
-- Нативные механизмы (LOS, radar, sonar, stealth, cloak) задаются в unitDefs;
-- гаджет добавляет Lua-логику: автоматическую маскировку Ghost, периодический
-- сенсорный "пинг" (GetUnitsInCylinder + SetUnitCloak), подсчёт ближних
-- контактов (GetUnitsInSphere), чтение LOS/radar-битов (GetUnitLosState) и
-- публикацию состояния команды в RulesParams для виджета.
--
-- Важно: в 2026.11.11 используется Spring.SetUnitCloak (не SetUnitCloaked).

function gadget:GetInfo()
	return {
		name = "Detection System",
		desc = "Lua-сканер, маскировка Ghost и телеметрия обнаружения.",
		author = "Recoil Engine Documentation",
		date = "2026-12-19",
		license = "GPL-3.0-or-later",
		layer = 0,
		enabled = true,
	}
end

if not gadgetHandler:IsSyncedCode() then
	return false
end

local LOG_TAG = "[detection]"
local SCAN_FRAMES = 30
local PING_RADIUS = 500
local CLOSE_RADIUS = 220
local SUMMARY_FRAMES = 300

local LOS_INLOS = (LosMask and LosMask.INLOS) or 1
local LOS_INRADAR = (LosMask and LosMask.INRADAR) or 2

local function HasBit(value, bit)
	return math.floor((tonumber(value) or 0) / bit) % 2 >= 1
end

local DEF_SENSOR = UnitDefNames["det_sensor"] and UnitDefNames["det_sensor"].id
local DEF_GHOST = UnitDefNames["det_ghost"] and UnitDefNames["det_ghost"].id

local ROLE_BY_DEF = {}
for name, role in pairs({
	det_builder = "builder",
	det_sensor = "sensor",
	det_ghost = "ghost",
	det_tank = "tank",
}) do
	local def = UnitDefNames[name]
	if def then
		ROLE_BY_DEF[def.id] = role
	end
end

local teamState = {}
local ghostUnits = {}
local sensorUnits = {}

local function GetTeamState(teamID)
	local st = teamState[teamID]
	if not st then
		st = {
			sensors = 0,
			ghosts = 0,
			cloaked = 0,
			pinged = 0,
			contacts = 0,
			closeContacts = 0,
			losContacts = 0,
			scanFrame = 0,
			pingEvents = 0,
		}
		teamState[teamID] = st
	end
	return st
end

local function PublishTeamState(teamID, st)
	local params = {
		det_sensors = st.sensors,
		det_ghosts = st.ghosts,
		det_cloaked = st.cloaked,
		det_pinged = st.pinged,
		det_contacts = st.contacts,
		det_close_contacts = st.closeContacts,
		det_los_contacts = st.losContacts,
		det_scan_frame = st.scanFrame,
		det_ping_events = st.pingEvents,
	}
	for key, value in pairs(params) do
		Spring.SetTeamRulesParam(teamID, key, value, { allied = true })
	end
end

local function Snap(x, z)
	return 16 * math.floor((x + 8) / 16), 16 * math.floor((z + 8) / 16)
end

local function SetStartingResources(teamID)
	Spring.SetTeamResource(teamID, "ms", 900)
	Spring.SetTeamResource(teamID, "m", 0)
	Spring.AddTeamResource(teamID, "m", 900)
	Spring.SetTeamResource(teamID, "es", 900)
	Spring.SetTeamResource(teamID, "e", 0)
	Spring.AddTeamResource(teamID, "e", 900)
end

local function ConfigureUnit(unitID, unitDefID, unitTeam)
	local role = ROLE_BY_DEF[unitDefID]
	if not role then
		return
	end
	Spring.SetUnitRulesParam(unitID, "det_role", role, { allied = true })

	if role == "ghost" then
		-- Явно включаем скрытность/антисонар и маскировку через Lua API.
		Spring.SetUnitStealth(unitID, true)
		Spring.SetUnitSonarStealth(unitID, true)
		Spring.SetUnitCloak(unitID, true)
		ghostUnits[unitID] = unitTeam
		Spring.SetUnitRulesParam(unitID, "det_cloaked", 1, { allied = true })
		Spring.SetUnitRulesParam(unitID, "det_stealth", 1, { allied = true })
		Spring.SetUnitRulesParam(unitID, "det_sonar_stealth", 1, { allied = true })
		Spring.Echo(LOG_TAG, "ghost configured (stealth + sonarStealth + cloak):", unitID)
	elseif role == "sensor" then
		sensorUnits[unitID] = unitTeam
		Spring.SetUnitRulesParam(unitID, "det_ping_radius", PING_RADIUS, { allied = true })
	end
	local st = GetTeamState(unitTeam)
	PublishTeamState(unitTeam, st)
end

local function RefreshCounts()
	for teamID, st in pairs(teamState) do
		st.sensors = 0
		st.ghosts = 0
		st.cloaked = 0
	end
	for unitID, teamID in pairs(sensorUnits) do
		if Spring.ValidUnitID(unitID) and not Spring.GetUnitIsDead(unitID) then
			local st = GetTeamState(teamID)
			st.sensors = st.sensors + 1
		else
			sensorUnits[unitID] = nil
		end
	end
	for unitID, teamID in pairs(ghostUnits) do
		if Spring.ValidUnitID(unitID) and not Spring.GetUnitIsDead(unitID) then
			local st = GetTeamState(teamID)
			st.ghosts = st.ghosts + 1
			if Spring.GetUnitIsCloaked(unitID) then
				st.cloaked = st.cloaked + 1
			end
		else
			ghostUnits[unitID] = nil
		end
	end
end

local function ScanTeams(frame)
	RefreshCounts()
	local allyTeams = Spring.GetAllyTeamList()

	for teamID, st in pairs(teamState) do
		st.contacts = 0
		st.closeContacts = 0
		st.losContacts = 0
		st.pinged = 0
		st.scanFrame = frame
	end

	for sensorID, sensorTeam in pairs(sensorUnits) do
		if Spring.ValidUnitID(sensorID) and not Spring.GetUnitIsDead(sensorID) then
			local sx, sy, sz = Spring.GetUnitPosition(sensorID)
			local sensorAlly = Spring.GetUnitAllyTeam(sensorID)
			if sx and sy and sz and sensorAlly then
				local st = GetTeamState(sensorTeam)
				local inCylinder = Spring.GetUnitsInCylinder(sx, sz, PING_RADIUS)
				local inSphere = Spring.GetUnitsInSphere(sx, sy, sz, CLOSE_RADIUS)

				-- 1) Сенсорный пинг: обнаруживает и деактивирует маскировку
				--    вражеских Ghost в радиусе 500 (2D-цилиндр).
				if inCylinder then
					for _, unitID in ipairs(inCylinder) do
						local unitTeam = Spring.GetUnitTeam(unitID)
						if unitTeam and not Spring.AreTeamsAllied(sensorTeam, unitTeam) then
							if ghostUnits[unitID] then
								st.contacts = st.contacts + 1
								if Spring.GetUnitIsCloaked(unitID) then
									Spring.SetUnitCloak(unitID, false)
									local gst = GetTeamState(unitTeam)
									gst.pingEvents = gst.pingEvents + 1
									Spring.SetUnitRulesParam(unitID, "det_pinged_frame", frame)
									Spring.SetUnitRulesParam(unitID, "det_pinged_by", sensorID)
									Spring.SetUnitRulesParam(unitID, "det_cloaked", 0, { allied = true })
								end
							end

							-- Нативное состояние LOS/radar этого юнита для команды сенсора.
							local losMask = Spring.GetUnitLosState(unitID, sensorAlly, true) or 0
							if HasBit(losMask, LOS_INLOS) or HasBit(losMask, LOS_INRADAR) then
								st.losContacts = st.losContacts + 1
							end
						end
					end
				end

				-- 2) Ближний сферический контакт (3D): считаем вражеские Ghost
				--    в радиусе 220 от вышки.
				if inSphere then
					for _, unitID in ipairs(inSphere) do
						local unitTeam = Spring.GetUnitTeam(unitID)
						if unitTeam and not Spring.AreTeamsAllied(sensorTeam, unitTeam) and ghostUnits[unitID] then
							st.closeContacts = st.closeContacts + 1
						end
					end
				end
			end
		end
	end

	-- 3) Сводка по маскировке и LOS-битам для каждой команды.
	for teamID, st in pairs(teamState) do
		-- Проверяем, как native LOS/radar видит наши Ghost с точки зрения
		-- каждой вражеской allyteam (только чтение, без изменения состояния).
		local ownCloaked = 0
		for unitID, gteam in pairs(ghostUnits) do
			if gteam == teamID and Spring.ValidUnitID(unitID) and not Spring.GetUnitIsDead(unitID) then
				local cloaked = Spring.GetUnitIsCloaked(unitID)
				if cloaked then
					ownCloaked = ownCloaked + 1
				end
				Spring.SetUnitRulesParam(unitID, "det_cloaked", cloaked and 1 or 0, { allied = true })
				local masks = {}
				for _, allyTeam in ipairs(allyTeams) do
					if allyTeam ~= Spring.GetUnitAllyTeam(unitID) then
						local mask = Spring.GetUnitLosState(unitID, allyTeam, true) or 0
						masks[#masks + 1] = string.format("%d:%d", allyTeam, mask)
					end
				end
				if #masks > 0 then
					Spring.SetUnitRulesParam(unitID, "det_los_masks", table.concat(masks, ","), { public = true })
				end
			end
		end
		st.cloaked = ownCloaked
		PublishTeamState(teamID, st)
	end
end

function gadget:Initialize()
	Spring.Echo(LOG_TAG, "gadget initialized")
end

function gadget:GameStart()
	if #Spring.GetAllUnits() == 0 then
		local gaiaTeam = Spring.GetGaiaTeamID()
		for _, teamID in ipairs(Spring.GetTeamList()) do
			if teamID ~= gaiaTeam then
				local x, _, z = Spring.GetTeamStartPosition(teamID)
				if x and z then
					x, z = Snap(x, z)
					local y = Spring.GetGroundHeight(x, z)
					local uid = Spring.CreateUnit("det_builder", x, y, z, "east", teamID)
					Spring.Echo(LOG_TAG, "spawned det_builder", uid, "for team", teamID)
				end
				SetStartingResources(teamID)
				GetTeamState(teamID)
			end
		end
	end
	Spring.Echo(LOG_TAG, "GameStart, units:", #Spring.GetAllUnits())
end

function gadget:UnitCreated(unitID, unitDefID, unitTeam)
	if ROLE_BY_DEF[unitDefID] then
		Spring.SetUnitRulesParam(unitID, "det_role", ROLE_BY_DEF[unitDefID], { allied = true })
	end
end

function gadget:UnitFinished(unitID, unitDefID, unitTeam)
	ConfigureUnit(unitID, unitDefID, unitTeam)
end

function gadget:UnitDestroyed(unitID, unitDefID, unitTeam)
	ghostUnits[unitID] = nil
	sensorUnits[unitID] = nil
	GetTeamState(unitTeam)
end

function gadget:UnitTaken(unitID, unitDefID, unitTeam, newTeam)
	if ghostUnits[unitID] then
		ghostUnits[unitID] = newTeam
	elseif sensorUnits[unitID] then
		sensorUnits[unitID] = newTeam
	end
end

function gadget:UnitGiven(unitID, unitDefID, unitTeam, oldTeam)
	if ghostUnits[unitID] then
		ghostUnits[unitID] = unitTeam
	elseif sensorUnits[unitID] then
		sensorUnits[unitID] = unitTeam
	end
end

function gadget:UnitCloaked(unitID, unitDefID, unitTeam)
	if ghostUnits[unitID] then
		Spring.SetUnitRulesParam(unitID, "det_cloaked", 1, { allied = true })
	end
end

function gadget:UnitDecloaked(unitID, unitDefID, unitTeam)
	if ghostUnits[unitID] then
		Spring.SetUnitRulesParam(unitID, "det_cloaked", 0, { allied = true })
	end
end

function gadget:GameFrame(frame)
	if frame % SCAN_FRAMES == 0 then
		ScanTeams(frame)
	end
	if frame % SUMMARY_FRAMES == 0 then
		for teamID, st in pairs(teamState) do
			Spring.Echo(string.format(
				"%s team=%d sensors=%d ghosts=%d cloaked=%d contacts=%d close=%d los=%d",
				LOG_TAG, teamID, st.sensors, st.ghosts, st.cloaked,
				st.contacts, st.closeContacts, st.losContacts))
		end
	end
end

function gadget:Shutdown()
	Spring.Echo(LOG_TAG, "gadget shutdown")
end
