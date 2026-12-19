-- Synced-гаджет для проверки детерминизма в multiplayer.
-- Пишет только публичные GameRulesParams (mp_*) и детерминированный лог.
-- Запрещены любые unsynced-данные (время, io/os, math.random): логика
-- зависит только от номера кадра и синхронизированного состояния мира.

function gadget:GetInfo()
	return {
		name = "MP Determinism Tracker",
		desc = "Детерминированные приказы Probe и публикация Lua-хэша состояния.",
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

local LOG_TAG = "[mp-test]"
local ORDER_INTERVAL = 300
local CHECKSUM_INTERVAL = 30
local SUMMARY_INTERVAL = 300

local DEF_PROBE = UnitDefNames["mp_probe"] and UnitDefNames["mp_probe"].id
local createdCount = 0
local destroyedCount = 0
local waypointOffsets = {
	{ 300, 0 },
	{ 0, 300 },
	{ -300, 0 },
	{ 0, -300 },
}

local function Snap(x, z)
	return 16 * math.floor((x + 8) / 16), 16 * math.floor((z + 8) / 16)
end

local function SetStartingResources(teamID, metal, energy)
	Spring.SetTeamResource(teamID, "ms", metal)
	Spring.SetTeamResource(teamID, "m", 0)
	Spring.AddTeamResource(teamID, "m", metal)
	Spring.SetTeamResource(teamID, "es", energy)
	Spring.SetTeamResource(teamID, "e", 0)
	Spring.AddTeamResource(teamID, "e", energy)
end

local function SortedUnitIDs()
	local units = Spring.GetAllUnits()
	local copy = {}
	for i = 1, #units do
		copy[i] = units[i]
	end
	table.sort(copy)
	return copy
end

local function ComputeLuaHash(frame)
	local hash = frame % 1000003
	local ids = SortedUnitIDs()
	for _, unitID in ipairs(ids) do
		local defID = Spring.GetUnitDefID(unitID) or 0
		local teamID = Spring.GetUnitTeam(unitID) or 0
		local x, y, z = Spring.GetUnitPosition(unitID)
		local qx = math.floor((x or 0) * 8 + 0.5)
		local qy = math.floor((y or 0) * 8 + 0.5)
		local qz = math.floor((z or 0) * 8 + 0.5)
		hash = (hash * 131 + unitID * 17 + defID * 31 + teamID * 19
			+ qx * 7 + qy * 11 + qz * 13) % 1000003
	end
	hash = (hash * 37 + createdCount * 53 + destroyedCount * 61) % 1000003
	return hash, #ids
end

local function PublishHash(frame)
	local hash, count = ComputeLuaHash(frame)
	Spring.SetGameRulesParam("mp_lua_hash", hash)
	Spring.SetGameRulesParam("mp_units", count)
	Spring.SetGameRulesParam("mp_frame", frame)
	Spring.SetGameRulesParam("mp_created", createdCount)
	Spring.SetGameRulesParam("mp_destroyed", destroyedCount)
	Spring.SetGameRulesParam("mp_team_count", #Spring.GetTeamList())
end

local function IssueDeterministicOrders(frame)
	local wave = math.floor(frame / ORDER_INTERVAL) % #waypointOffsets + 1
	local offX, offZ = waypointOffsets[wave][1], waypointOffsets[wave][2]
	local mapW, mapZ = Game.mapSizeX, Game.mapSizeZ

	local teams = Spring.GetTeamList()
	table.sort(teams)
	for _, teamID in ipairs(teams) do
		if teamID ~= Spring.GetGaiaTeamID() then
			local sx, _, sz = Spring.GetTeamStartPosition(teamID)
			if sx and sz then
				local tx = math.max(64, math.min(mapW - 64, sx + offX))
				local tz = math.max(64, math.min(mapZ - 64, sz + offZ))
				local ty = Spring.GetGroundHeight(tx, tz) or 0
				local units = Spring.GetTeamUnits(teamID)
				if units then
					table.sort(units)
					for _, unitID in ipairs(units) do
						if DEF_PROBE and Spring.GetUnitDefID(unitID) == DEF_PROBE then
							Spring.GiveOrderToUnit(unitID, CMD.MOVE, { tx, ty, tz }, {})
						end
					end
				end
			end
		end
	end
end

function gadget:Initialize()
	Spring.Echo(LOG_TAG, "determinism gadget initialized")
	Spring.SetGameRulesParam("mp_lua_hash", 0)
	Spring.SetGameRulesParam("mp_units", 0)
	Spring.SetGameRulesParam("mp_frame", 0)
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
					local uid = Spring.CreateUnit("mp_probe", x, y, z, "east", teamID)
					Spring.Echo(LOG_TAG, "spawned mp_probe", uid, "team", teamID)
				end
				SetStartingResources(teamID, 500, 500)
			end
		end
	end
	PublishHash(0)
	Spring.Echo(LOG_TAG, "GameStart units:", #Spring.GetAllUnits())
end

function gadget:GameFrame(frame)
	if frame % ORDER_INTERVAL == 2 then
		IssueDeterministicOrders(frame)
	end
	if frame % CHECKSUM_INTERVAL == 0 then
		PublishHash(frame)
	end
	if frame % SUMMARY_INTERVAL == 0 then
		local hash, count = ComputeLuaHash(frame)
		Spring.Echo(string.format("%s frame=%d units=%d created=%d destroyed=%d lua_hash=%d",
			LOG_TAG, frame, count, createdCount, destroyedCount, hash))
	end
end

function gadget:UnitCreated(unitID, unitDefID, unitTeam)
	createdCount = createdCount + 1
	PublishHash(Spring.GetGameFrame() or 0)
end

function gadget:UnitDestroyed(unitID, unitDefID, unitTeam)
	destroyedCount = destroyedCount + 1
	PublishHash(Spring.GetGameFrame() or 0)
end

function gadget:Shutdown()
	Spring.Echo(LOG_TAG, "determinism gadget shutdown")
end
