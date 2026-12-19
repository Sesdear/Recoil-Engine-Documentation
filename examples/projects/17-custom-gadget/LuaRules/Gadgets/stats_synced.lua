-- Synced-гаджет: ведёт счётчики юнитов и синхронизирует их в UI.
-- Обмен в unsynced LuaRules: SendToUnsynced("g17_stats", ...).
-- Публичные GameRulesParams (g17_*) служат резервным каналом для виджета.

function gadget:GetInfo()
	return {
		name = "State Tracker (Synced)",
		desc = "Считает UnitCreated/UnitDestroyed и отправляет состояние в unsynced.",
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

local LOG_TAG = "[gadget-state]"
local stats = {
	created = 0,
	destroyed = 0,
	lastReason = "init",
}

local function Publish(reason)
	local frame = Spring.GetGameFrame() or 0
	local units = #Spring.GetAllUnits()
	stats.lastReason = reason or stats.lastReason

	Spring.SetGameRulesParam("g17_units", units)
	Spring.SetGameRulesParam("g17_created", stats.created)
	Spring.SetGameRulesParam("g17_destroyed", stats.destroyed)
	Spring.SetGameRulesParam("g17_frame", frame)
	Spring.SetGameRulesParam("g17_reason", stats.lastReason)

	SendToUnsynced("g17_stats", units, stats.created, stats.destroyed, frame, stats.lastReason)
end

local function Snap(x, z)
	return 16 * math.floor((x + 8) / 16), 16 * math.floor((z + 8) / 16)
end

local function SpawnScoutsIfNeeded()
	if #Spring.GetAllUnits() > 0 then
		return
	end
	local gaiaTeam = Spring.GetGaiaTeamID()
	for _, teamID in ipairs(Spring.GetTeamList()) do
		if teamID ~= gaiaTeam then
			local x, _, z = Spring.GetTeamStartPosition(teamID)
			if x and z then
				x, z = Snap(x, z)
				local y = Spring.GetGroundHeight(x, z)
				local a = Spring.CreateUnit("g17_scout", x, y, z, "east", teamID)
				local b = Spring.CreateUnit("g17_scout", x + 64, y, z + 48, "east", teamID)
				Spring.Echo(LOG_TAG, "spawned scouts", a, b, "for team", teamID)
			end
			Spring.SetTeamResource(teamID, "ms", 600)
			Spring.SetTeamResource(teamID, "m", 0)
			Spring.AddTeamResource(teamID, "m", 600)
			Spring.SetTeamResource(teamID, "es", 600)
			Spring.SetTeamResource(teamID, "e", 0)
			Spring.AddTeamResource(teamID, "e", 600)
		end
	end
end

function gadget:Initialize()
	Spring.Echo(LOG_TAG, "synced gadget initialized")
	Spring.SetGameRulesParam("g17_units", #Spring.GetAllUnits())
	Spring.SetGameRulesParam("g17_created", 0)
	Spring.SetGameRulesParam("g17_destroyed", 0)
end

function gadget:GameStart()
	SpawnScoutsIfNeeded()
	Publish("gamestart")
	Spring.Echo(LOG_TAG, "GameStart, units:", #Spring.GetAllUnits())
end

function gadget:GameFrame(frame)
	if frame % 30 == 0 then
		Publish("tick")
	end
	if frame % 300 == 0 then
		Spring.Echo(string.format("%s frame=%d created=%d destroyed=%d units=%d",
			LOG_TAG, frame, stats.created, stats.destroyed, #Spring.GetAllUnits()))
	end
end

function gadget:UnitCreated(unitID, unitDefID, unitTeam)
	stats.created = stats.created + 1
	local ud = UnitDefs[unitDefID]
	local defName = ud and (ud.name or "") or ""
	Spring.SetUnitRulesParam(unitID, "g17_def", defName, { allied = true })
	Spring.SetUnitRulesParam(unitID, "g17_created_frame", Spring.GetGameFrame(), { allied = true })
	Spring.SetUnitRulesParam(unitID, "g17_team", unitTeam, { allied = true })
	Publish("unit_created")
	Spring.Echo(string.format("%s UnitCreated id=%d def=%s team=%d",
		LOG_TAG, unitID, tostring(defName), unitTeam))
end

function gadget:UnitDestroyed(unitID, unitDefID, unitTeam)
	stats.destroyed = stats.destroyed + 1
	Publish("unit_destroyed")
	Spring.Echo(string.format("%s UnitDestroyed id=%d defID=%s team=%d",
		LOG_TAG, unitID, tostring(unitDefID), tostring(unitTeam)))
end

function gadget:UnitTaken(unitID, unitDefID, oldTeam, newTeam)
	Spring.SetUnitRulesParam(unitID, "g17_team", newTeam, { allied = true })
	Publish("unit_taken")
end

function gadget:UnitGiven(unitID, unitDefID, newTeam, oldTeam)
	Spring.SetUnitRulesParam(unitID, "g17_team", newTeam, { allied = true })
	Publish("unit_given")
end

function gadget:Shutdown()
	Spring.Echo(LOG_TAG, "synced gadget shutdown")
end
