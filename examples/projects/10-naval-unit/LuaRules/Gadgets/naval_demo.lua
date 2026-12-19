-- Synced-гаджет проекта 10-naval-unit.
-- Ищет на карте воду (глубину >= 8 элмо), спавнит корабль и подлодку.
-- Если вода не найдена — пишет предупреждение и не создаёт юнитов.

function gadget:GetInfo()
	return {
		name    = "Naval Demo",
		desc    = "Ищет воду на карте, спавнит patrol_boat и minisub.",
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

local LOG_TAG = "[10-naval-unit]"
local REQUIRED_DEPTH = 8
local boatID, subID

local function SnapToGrid(x, z)
	return 16 * math.floor((x + 8) / 16), 16 * math.floor((z + 8) / 16)
end

local function IsWaterAt(x, z, minDepth)
	local h = Spring.GetGroundHeight(x, z)
	return h ~= nil and h <= -minDepth
end

local function FindWaterPointNear(x, z, minDepth)
	if not x or not z then
		return nil
	end
	local offsets = {
		{ 0, 0 }, { 128, 0 }, { -128, 0 }, { 0, 128 }, { 0, -128 },
		{ 256, 0 }, { -256, 0 }, { 0, 256 }, { 0, -256 },
	}
	for i = 1, #offsets do
		local wx, wz = SnapToGrid(x + offsets[i][1], z + offsets[i][2])
		if IsWaterAt(wx, wz, minDepth) then
			return wx, wz, Spring.GetGroundHeight(wx, wz)
		end
	end
	return nil
end

local function FindWaterPointGrid(minDepth)
	local step = 256
	local maxX, maxZ = Game.mapSizeX, Game.mapSizeZ
	local z = 128
	while z < maxZ do
		local x = 128
		while x < maxX do
			local h = Spring.GetGroundHeight(x, z)
			if h and h <= -minDepth then
				return x, z, h
			end
			x = x + step
		end
		z = z + step
	end
	return nil
end

local function FindSpawnPoints()
	local gaia = Spring.GetGaiaTeamID()
	local startX, startZ
	for _, teamID in ipairs(Spring.GetTeamList()) do
		if teamID ~= gaia then
			startX, _, startZ = Spring.GetTeamStartPosition(teamID)
			if startX and startZ then
				break
			end
		end
	end

	local x, z, h = FindWaterPointNear(startX, startZ, REQUIRED_DEPTH)
	if not x then
		x, z, h = FindWaterPointGrid(REQUIRED_DEPTH)
	end
	if not x then
		return nil
	end

	local x2, z2
	local deltas = { { 96, 0 }, { -96, 0 }, { 0, 96 }, { 0, -96 }, { 128, 0 }, { -128, 0 } }
	for i = 1, #deltas do
		local cx, cz = SnapToGrid(x + deltas[i][1], z + deltas[i][2])
		if IsWaterAt(cx, cz, REQUIRED_DEPTH) then
			x2, z2 = cx, cz
			break
		end
	end
	if not x2 then
		x2, z2 = x, z
	end
	return x, z, h, x2, z2
end

function gadget:Initialize()
	Spring.Echo(LOG_TAG, "naval gadget initialized; нужна карта с водой")
end

function gadget:GameStart()
	local gaia = Spring.GetGaiaTeamID()
	local ownerTeam
	for _, teamID in ipairs(Spring.GetTeamList()) do
		if teamID ~= gaia then
			ownerTeam = teamID
			break
		end
	end
	if not ownerTeam then
		Spring.Echo(LOG_TAG, "no teams for spawn")
		return
	end

	local x, z, h, x2, z2 = FindSpawnPoints()
	if not x then
		Spring.Echo(string.format(
			"%s WARNING: на карте не найдена вода глубиной >= %d элмо; корабль и подлодка не заспавнены",
			LOG_TAG, REQUIRED_DEPTH))
		return
	end

	Spring.Echo(string.format("%s found water: p1=(%.0f,%.0f,%.0f height=%.1f) p2=(%.0f,%.0f)",
		LOG_TAG, x, h, z, h, x2, z2))

	boatID = Spring.CreateUnit("patrol_boat", x, h, z, 1, ownerTeam, false, false)
	if boatID then
		Spring.Echo(string.format("%s spawned patrol_boat unitID=%d depth=%.1f", LOG_TAG, boatID, h))
	end
	subID = Spring.CreateUnit("minisub", x2, Spring.GetGroundHeight(x2, z2), z2, 1, ownerTeam, false, false)
	if subID then
		Spring.Echo(string.format("%s spawned minisub unitID=%d depth=%.1f",
			LOG_TAG, subID, Spring.GetGroundHeight(x2, z2)))
	end
end

function gadget:GameFrame(frame)
	if frame % 300 ~= 0 then
		return
	end
	if boatID and not Spring.GetUnitIsDead(boatID) then
		local px, py, pz = Spring.GetUnitPosition(boatID)
		local mtd = Spring.GetUnitMoveTypeData(boatID)
		local name = (type(mtd) == "table" and mtd.name) or "?"
		Spring.Echo(string.format("%s status: boat pos=(%.0f,%.0f,%.0f) moveType=%s",
			LOG_TAG, px or 0, py or 0, pz or 0, tostring(name)))
	end
end

function gadget:Shutdown()
	Spring.Echo(LOG_TAG, "naval gadget shutdown")
end
