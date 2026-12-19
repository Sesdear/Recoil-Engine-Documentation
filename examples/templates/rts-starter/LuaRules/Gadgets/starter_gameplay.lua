-- Synced-гаджет шаблона RTS Starter.
-- Спавнит стартового builder-а для каждой команды и выдаёт стартовые
-- ресурсы. Использует только документированные функции Spring API.
--
-- Обработчик basecontent вызывает gadget:GetInfo(), Initialize(),
-- GameStart(), GameFrame() и Shutdown() (LuaGadgets/gadgets.lua).

function gadget:GetInfo()
	return {
		name    = "Starter Gameplay",
		desc    = "Спавнит строителей двух фракций и задаёт стартовые ресурсы.",
		author  = "Recoil Engine Documentation",
		date    = "2026-12-19",
		license = "GPL-3.0-or-later",
		layer   = 0,
		enabled = true,
	}
end

if not gadgetHandler:IsSyncedCode() then
	return false
end

local START_METAL = 1000
local START_ENERGY = 1000
local STATUS_INTERVAL_FRAMES = 30 * 30 -- каждые 30 секунд
local LOG_TAG = "[rts-starter]"

local FACTIONS = {
	aurora = { builder = "aurora_builder" },
	ember  = { builder = "ember_builder"  },
}

local function PickFaction(teamID)
	local side = select(5, Spring.GetTeamInfo(teamID))
	side = type(side) == "string" and string.lower(side) or ""

	if FACTIONS[side] then
		return FACTIONS[side], side
	end

	-- Если start-script не указал side, делим команды по чётности teamID.
	local fallback = (teamID % 2 == 0) and "aurora" or "ember"
	return FACTIONS[fallback], fallback
end

local function SnapToBuildGrid(x, z)
	return 16 * math.floor((x + 8) / 16), 16 * math.floor((z + 8) / 16)
end

local function SetStartingResources(teamID)
	Spring.SetTeamResource(teamID, "ms", START_METAL)
	Spring.SetTeamResource(teamID, "m", 0)
	Spring.AddTeamResource(teamID, "m", START_METAL)

	Spring.SetTeamResource(teamID, "es", START_ENERGY)
	Spring.SetTeamResource(teamID, "e", 0)
	Spring.AddTeamResource(teamID, "e", START_ENERGY)
end

local function SpawnBuilder(teamID, faction)
	local x, _, z = Spring.GetTeamStartPosition(teamID)
	if not x or not z then
		Spring.Echo(LOG_TAG, "no start position for team", teamID)
		return
	end

	x, z = SnapToBuildGrid(x, z)
	local y = Spring.GetGroundHeight(x, z)
	local facing = (x > Game.mapSizeX * 0.5) and "west" or "east"

	local unitID = Spring.CreateUnit(faction.builder, x, y, z, facing, teamID)
	if unitID then
		Spring.Echo(string.format("%s spawned %s (unitID=%d) for team %d",
			LOG_TAG, faction.builder, unitID, teamID))
	else
		Spring.Echo(LOG_TAG, "failed to spawn", faction.builder, "for team", teamID)
	end
end

function gadget:Initialize()
	Spring.Echo(LOG_TAG, "gadget initialized")
end

function gadget:GameStart()
	-- Не дублируем стартовые юниты, если движок/другой гаджет уже их создал.
	if #Spring.GetAllUnits() > 0 then
		Spring.Echo(LOG_TAG, "units already exist, skipping starter spawn")
		return
	end

	local gaiaTeamID = Spring.GetGaiaTeamID()
	local teams = Spring.GetTeamList()

	for i = 1, #teams do
		local teamID = teams[i]
		if teamID ~= gaiaTeamID then
			local faction, factionName = PickFaction(teamID)
			SetStartingResources(teamID)
			SpawnBuilder(teamID, faction)
			Spring.Echo(string.format("%s team %d -> faction %s", LOG_TAG, teamID, factionName))
		end
	end
end

function gadget:GameFrame(frame)
	if frame % STATUS_INTERVAL_FRAMES ~= 0 then
		return
	end

	Spring.Echo(string.format("%s frame=%d time=%.0fs units=%d",
		LOG_TAG, frame, Spring.GetGameSeconds(), #Spring.GetAllUnits()))
end

function gadget:Shutdown()
	Spring.Echo(LOG_TAG, "gadget shutdown")
end
