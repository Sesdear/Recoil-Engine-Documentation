-- Synced-гаджет «Minimal Recoil RTS».
-- * Определяет фракцию команды по TeamInfo.side (sidedata.lua) / team key /
--   чётности teamID и публикует rts_faction* в TeamRulesParams.
-- * На GameStart спавнит командира (если движок/basecontent не сделал этого),
--   выдаёт стартовые ресурсы и инициализирует состояние партии.
-- * Отслеживает потери (нет юнитов -> rts_defeated=1) и простую победу:
--   при двух и более командах и одной живой команде вызывает Spring.GameOver.

function gadget:GetInfo()
	return {
		name = "Minimal RTS Gameplay",
		desc = "Старт, фракции, ресурсы, простая система победы/поражения.",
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

local LOG_TAG = "[minimal-rts]"
local START_METAL = 1200
local START_ENERGY = 1200
local CHECK_INTERVAL = 30
local STATUS_INTERVAL = 300

local FACTIONS = {
	aurora = "Aurora",
	ember = "Ember",
}

local teamFaction = {}
local teamState = {}
local unitMeta = {}
local gameState = {
	startFrame = 0,
	initialTeams = 0,
	gameOver = false,
	winner = nil,
}

local function BuildUnitMeta()
	for unitName, def in pairs(UnitDefNames) do
		local role = nil
		local faction = nil
		if unitName:sub(1, 7) == "aurora_" then
			faction = "aurora"
			role = unitName:sub(8)
		elseif unitName:sub(1, 6) == "ember_" then
			faction = "ember"
			role = unitName:sub(7)
		end
		if faction and role and def and def.id then
			unitMeta[def.id] = { faction = faction, role = role }
		end
	end
end

local function Snap(x, z)
	return 16 * math.floor((x + 8) / 16), 16 * math.floor((z + 8) / 16)
end

local function ResolveFaction(teamID)
	local _, _, _, _, side, _, _, teamKeys = Spring.GetTeamInfo(teamID, true)
	if type(side) == "string" and side ~= "" then
		local lower = string.lower(side)
		if FACTIONS[lower] then
			return lower, "side"
		end
	end
	if type(teamKeys) == "table" then
		local key = teamKeys.faction or teamKeys.Faction
		if type(key) == "string" then
			local lower = string.lower(key)
			if FACTIONS[lower] then
				return lower, "teamkey"
			end
		end
	end
	if teamID % 2 == 0 then
		return "aurora", "parity"
	end
	return "ember", "parity"
end

local function SetStartingResources(teamID, metal, energy)
	Spring.SetTeamResource(teamID, "ms", metal)
	Spring.SetTeamResource(teamID, "m", 0)
	Spring.AddTeamResource(teamID, "m", metal)
	Spring.SetTeamResource(teamID, "es", energy)
	Spring.SetTeamResource(teamID, "e", 0)
	Spring.AddTeamResource(teamID, "e", energy)
end

local function GetTeamState(teamID)
	local st = teamState[teamID]
	if not st then
		st = {
			units = 0,
			commanderCount = 0,
			factoryCount = 0,
			defeated = false,
		}
		teamState[teamID] = st
	end
	return st
end

local function CountRole(teamID, role)
	local count = 0
	local units = Spring.GetTeamUnits(teamID)
	if units then
		for _, unitID in ipairs(units) do
			local defID = Spring.GetUnitDefID(unitID)
			local meta = defID and unitMeta[defID]
			if meta and meta.role == role then
				count = count + 1
			end
		end
	end
	return count
end

local function PublishTeam(teamID)
	local st = GetTeamState(teamID)
	local key = teamFaction[teamID]
	if not key then
		return st
	end
	local count = Spring.GetTeamUnitCount(teamID) or 0
	st.units = count
	st.commanderCount = CountRole(teamID, "commander")
	st.factoryCount = CountRole(teamID, "factory")

	Spring.SetTeamRulesParam(teamID, "rts_faction", key, { public = true })
	Spring.SetTeamRulesParam(teamID, "rts_faction_name", FACTIONS[key] or key, { public = true })
	Spring.SetTeamRulesParam(teamID, "rts_units_live", st.units, { public = true })
	Spring.SetTeamRulesParam(teamID, "rts_commanders", st.commanderCount, { public = true })
	Spring.SetTeamRulesParam(teamID, "rts_factories", st.factoryCount, { public = true })
	Spring.SetTeamRulesParam(teamID, "rts_defeated", st.defeated and 1 or 0, { public = true })
	return st
end

local function CheckVictory()
	if gameState.gameOver then
		return
	end
	local aliveTeams = {}
	local defeatedTeams = {}
	local gaiaTeam = Spring.GetGaiaTeamID()
	for _, teamID in ipairs(Spring.GetTeamList()) do
		if teamID ~= gaiaTeam and teamFaction[teamID] then
			local st = GetTeamState(teamID)
			if st.defeated then
				defeatedTeams[#defeatedTeams + 1] = teamID
			else
				aliveTeams[#aliveTeams + 1] = teamID
			end
		end
	end
	Spring.SetGameRulesParam("rts_alive_teams", #aliveTeams)
	if #aliveTeams == 1 and gameState.initialTeams >= 2 and #defeatedTeams >= 1 then
		local winnerTeam = aliveTeams[1]
		local _, _, _, _, _, allyTeam = Spring.GetTeamInfo(winnerTeam, false)
		gameState.gameOver = true
		gameState.winner = winnerTeam
		Spring.SetGameRulesParam("rts_game_over", 1)
		Spring.SetGameRulesParam("rts_winner", winnerTeam)
		Spring.Echo(string.format("%s GAME OVER: winning team=%d faction=%s",
			LOG_TAG, winnerTeam, tostring(teamFaction[winnerTeam])))
		if allyTeam then
			Spring.GameOver({ allyTeam })
		end
	end
end

function gadget:Initialize()
	BuildUnitMeta()
	Spring.Echo(LOG_TAG, "gadget initialized")
end

function gadget:GameStart()
	local frame = Spring.GetGameFrame() or 0
	gameState.startFrame = frame
	local gaiaTeam = Spring.GetGaiaTeamID()
	local initialTeams = 0

	for _, teamID in ipairs(Spring.GetTeamList()) do
		if teamID ~= gaiaTeam then
			local key, source = ResolveFaction(teamID)
			teamFaction[teamID] = key
			initialTeams = initialTeams + 1

			local units = Spring.GetTeamUnits(teamID)
			if not units or #units == 0 then
				local x, _, z = Spring.GetTeamStartPosition(teamID)
				if x and z then
					x, z = Snap(x, z)
					local y = Spring.GetGroundHeight(x, z)
					local uid = Spring.CreateUnit(key .. "_commander", x, y, z, "east", teamID)
					Spring.Echo(LOG_TAG, "spawned", key .. "_commander", uid, "for team", teamID)
				end
			end
			SetStartingResources(teamID, START_METAL, START_ENERGY)
			Spring.Echo(string.format("%s team=%d faction=%s (%s), source=%s",
				LOG_TAG, teamID, key, FACTIONS[key] or key, source))
			PublishTeam(teamID)
		end
	end

	gameState.initialTeams = initialTeams
	gameState.gameOver = false
	gameState.winner = nil
	Spring.SetGameRulesParam("rts_start_frame", frame)
	Spring.SetGameRulesParam("rts_started", 1)
	Spring.SetGameRulesParam("rts_game_over", 0)
	Spring.SetGameRulesParam("rts_winner", -1)
	Spring.SetGameRulesParam("rts_alive_teams", initialTeams)
	Spring.Echo(LOG_TAG, "GameStart, teams:", initialTeams, "units:", #Spring.GetAllUnits())
end

function gadget:UnitCreated(unitID, unitDefID, unitTeam)
	local meta = unitMeta[unitDefID]
	if meta then
		Spring.SetUnitRulesParam(unitID, "rts_role", meta.role, { allied = true })
		Spring.SetUnitRulesParam(unitID, "rts_faction", meta.faction, { allied = true })
	end
end

function gadget:UnitFinished(unitID, unitDefID, unitTeam)
	local meta = unitMeta[unitDefID]
	if meta then
		Spring.SetUnitRulesParam(unitID, "rts_ready", 1, { allied = true })
	end
	if teamFaction[unitTeam] then
		PublishTeam(unitTeam)
	end
end

function gadget:UnitDestroyed(unitID, unitDefID, unitTeam)
	if teamFaction[unitTeam] then
		PublishTeam(unitTeam)
	end
end

function gadget:UnitTaken(unitID, unitDefID, oldTeam, newTeam)
	if teamFaction[oldTeam] then
		PublishTeam(oldTeam)
	end
	if teamFaction[newTeam] then
		PublishTeam(newTeam)
	end
end

function gadget:UnitGiven(unitID, unitDefID, newTeam, oldTeam)
	if teamFaction[oldTeam] then
		PublishTeam(oldTeam)
	end
	if teamFaction[newTeam] then
		PublishTeam(newTeam)
	end
end

function gadget:GameFrame(frame)
	if frame % CHECK_INTERVAL ~= 0 then
		return
	end

	if frame > gameState.startFrame + CHECK_INTERVAL then
		local gaiaTeam = Spring.GetGaiaTeamID()
		for _, teamID in ipairs(Spring.GetTeamList()) do
			if teamID ~= gaiaTeam and teamFaction[teamID] then
				local st = PublishTeam(teamID)
				if not st.defeated and st.units == 0 then
					st.defeated = true
					Spring.SetTeamRulesParam(teamID, "rts_defeated", 1, { public = true })
					Spring.Echo(string.format("%s team %d (%s) defeated: no units",
						LOG_TAG, teamID, tostring(teamFaction[teamID])))
				end
			end
		end
		CheckVictory()
	end

	if frame % STATUS_INTERVAL == 0 then
		for _, teamID in ipairs(Spring.GetTeamList()) do
			if teamFaction[teamID] then
				local st = teamState[teamID] or {}
				Spring.Echo(string.format(
					"%s tick frame=%d team=%d faction=%s units=%d commanders=%d factories=%d defeated=%s winner=%s",
					LOG_TAG, frame, teamID, tostring(teamFaction[teamID]),
					st.units or 0, st.commanderCount or 0, st.factoryCount or 0,
					tostring(st.defeated), tostring(gameState.winner)))
			end
		end
	end
end

function gadget:Shutdown()
	Spring.Echo(LOG_TAG, "gadget shutdown")
end
