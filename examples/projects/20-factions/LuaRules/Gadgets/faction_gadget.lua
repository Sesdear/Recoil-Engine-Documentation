-- Synced-гаджет системы фракций.
-- Выбор фракции команды:
--   1) поле Side из start script (Spring.GetTeamInfo -> side, 5-й возврат);
--   2) team custom key faction (8-й возврат GetTeamInfo, если side пуст);
--   3) fallback по чётности teamID.
-- Фракция публикуется в TeamRulesParams (faction/faction_name) для UI.

function gadget:GetInfo()
	return {
		name = "Faction System",
		desc = "Определяет фракцию команды Aurora/Ember и публикует её в RulesParams.",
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

local LOG_TAG = "[factions]"

local FACTIONS = {
	aurora = {
		name = "Aurora",
		side = "Aurora",
		commander = "fac_aurora_commander",
		generator = "fac_aurora_generator",
		tank = "fac_aurora_tank",
	},
	ember = {
		name = "Ember",
		side = "Ember",
		commander = "fac_ember_commander",
		generator = "fac_ember_generator",
		tank = "fac_ember_tank",
	},
}

-- Соответствие sideName из sidedata -> ключ фракции.
local SIDE_ALIASES = {
	aurora = "aurora",
	emb = "ember",
	ember = "ember",
}

local teamFaction = {}
local teamState = {}
local unitInfo = {}

local function RegisterUnitDef(name, factionKey, role)
	local def = UnitDefNames[name]
	if def then
		unitInfo[def.id] = { faction = factionKey, role = role }
	end
end

for key, defs in pairs(FACTIONS) do
	RegisterUnitDef(defs.commander, key, "commander")
	RegisterUnitDef(defs.generator, key, "generator")
	RegisterUnitDef(defs.tank, key, "tank")
end

local function ResolveFaction(teamID)
	local _, _, _, _, side, _, _, teamKeys = Spring.GetTeamInfo(teamID, true)
	if type(side) == "string" and side ~= "" then
		local key = SIDE_ALIASES[string.lower(side)]
		if key then
			return key, "side"
		end
	end
	if type(teamKeys) == "table" then
		local custom = teamKeys.faction or teamKeys.Faction
		if type(custom) == "string" then
			local key = SIDE_ALIASES[string.lower(custom)]
			if key then
				return key, "teamkey"
			end
		end
	end
	local fallback = (teamID % 2 == 0) and "aurora" or "ember"
	return fallback, "parity"
end

local function PublishTeam(teamID)
	local key = teamFaction[teamID]
	if not key then
		return
	end
	local faction = FACTIONS[key]
	local _, _, _, _, side, allyTeam = Spring.GetTeamInfo(teamID, false)
	Spring.SetTeamRulesParam(teamID, "faction", key, { public = true })
	Spring.SetTeamRulesParam(teamID, "faction_name", faction.name, { public = true })
	Spring.SetTeamRulesParam(teamID, "faction_side", type(side) == "string" and side or "", { public = true })
	Spring.SetTeamRulesParam(teamID, "faction_allyteam", allyTeam or 0, { public = true })

	local st = teamState[teamID] or { units = 0, commanders = 0 }
	st.units = 0
	st.commanders = 0
	local units = Spring.GetTeamUnits(teamID)
	if units then
		for _, unitID in ipairs(units) do
			local defID = Spring.GetUnitDefID(unitID)
			local info = defID and unitInfo[defID]
			if info and info.faction == key then
				st.units = st.units + 1
				if info.role == "commander" then
					st.commanders = st.commanders + 1
				end
			end
		end
	end
	teamState[teamID] = st
	Spring.SetTeamRulesParam(teamID, "faction_units", st.units, { public = true })
	Spring.SetTeamRulesParam(teamID, "faction_commanders", st.commanders, { public = true })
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

local function ChatFaction(cmd, line, words, playerID)
	local _, _, _, teamID = Spring.GetPlayerInfo(playerID, false)
	if not teamID then
		Spring.Echo(LOG_TAG, "/faction: игрок не управляет командой")
		return true
	end
	local key = teamFaction[teamID] or "?"
	local faction = FACTIONS[key]
	local _, _, _, _, side = Spring.GetTeamInfo(teamID, false)
	Spring.Echo(string.format("%s team=%d side=%s faction=%s (%s)",
		LOG_TAG, teamID, tostring(side), key, faction and faction.name or "?"))
	if faction then
		Spring.Echo(string.format("%s commander=%s generator=%s tank=%s",
			LOG_TAG, faction.commander, faction.generator, faction.tank))
	end
	return true
end

function gadget:Initialize()
	Spring.Echo(LOG_TAG, "gadget initialized")
end

function gadget:GameStart()
	local gaiaTeam = Spring.GetGaiaTeamID()
	local existingUnits = #Spring.GetAllUnits() > 0

	for _, teamID in ipairs(Spring.GetTeamList()) do
		if teamID ~= gaiaTeam then
			local key, source = ResolveFaction(teamID)
			teamFaction[teamID] = key
			local faction = FACTIONS[key]
			Spring.Echo(string.format("%s team=%d -> faction=%s (%s), source=%s",
				LOG_TAG, teamID, key, faction.name, source))

			if not existingUnits then
				local x, _, z = Spring.GetTeamStartPosition(teamID)
				if x and z then
					x, z = Snap(x, z)
					local y = Spring.GetGroundHeight(x, z)
					local uid = Spring.CreateUnit(faction.commander, x, y, z, "east", teamID)
					Spring.Echo(LOG_TAG, "spawned", faction.commander, uid, "for team", teamID)
				end
				SetStartingResources(teamID)
			end
			PublishTeam(teamID)
		end
	end

	local help = " — показать фракцию своей команды"
	gadgetHandler:AddChatAction("faction", ChatFaction, help)
	Script.AddActionFallback("faction ", help)
end

function gadget:UnitCreated(unitID, unitDefID, unitTeam)
	local info = unitInfo[unitDefID]
	if info then
		Spring.SetUnitRulesParam(unitID, "faction", info.faction, { allied = true })
		Spring.SetUnitRulesParam(unitID, "faction_role", info.role, { allied = true })
	end
end

function gadget:UnitFinished(unitID, unitDefID, unitTeam)
	local info = unitInfo[unitDefID]
	if info then
		if not teamFaction[unitTeam] then
			teamFaction[unitTeam] = ResolveFaction(unitTeam)
		end
		PublishTeam(unitTeam)
	end
end

function gadget:UnitDestroyed(unitID, unitDefID, unitTeam)
	PublishTeam(unitTeam)
end

function gadget:UnitTaken(unitID, unitDefID, oldTeam, newTeam)
	PublishTeam(oldTeam)
	PublishTeam(newTeam)
end

function gadget:UnitGiven(unitID, unitDefID, newTeam, oldTeam)
	PublishTeam(oldTeam)
	PublishTeam(newTeam)
end

function gadget:GameFrame(frame)
	if frame % 60 == 0 then
		for teamID in pairs(teamFaction) do
			PublishTeam(teamID)
		end
	end
	if frame % 300 == 0 then
		for teamID, key in pairs(teamFaction) do
			local st = teamState[teamID] or {}
			Spring.Echo(string.format("%s tick frame=%d team=%d faction=%s units=%d commanders=%d",
				LOG_TAG, frame, teamID, key, st.units or 0, st.commanders or 0))
		end
	end
end

function gadget:Shutdown()
	gadgetHandler:RemoveChatAction("faction", ChatFaction)
	if Script.RemoveActionFallback then
		Script.RemoveActionFallback("faction ")
	end
	Spring.Echo(LOG_TAG, "gadget shutdown")
end
