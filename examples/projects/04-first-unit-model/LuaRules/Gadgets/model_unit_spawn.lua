-- Synced-гаджет проекта 04-first-unit-model.
-- Спавнит model_unit и выводит в лог pieces, radius/height из S3O-модели.

function gadget:GetInfo()
	return {
		name    = "Model Unit Spawner",
		desc    = "Спавнит model_unit и печатает pieces/radius/height модели.",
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

local LOG_TAG = "[04-first-unit-model]"
local UNIT_NAME = "model_unit"
local spawnCounter = 0

local function SnapToGrid(x, z)
	return 16 * math.floor((x + 8) / 16), 16 * math.floor((z + 8) / 16)
end

local function FindTeamOfPlayer(playerID)
	for _, teamID in ipairs(Spring.GetTeamList()) do
		if teamID ~= Spring.GetGaiaTeamID() then
			local players = Spring.GetPlayerList(teamID, true)
			if players then
				for i = 1, #players do
					if players[i] == playerID then
						return teamID
					end
				end
			end
		end
	end
	return nil
end

local function ListPieces(unitID)
	local map = Spring.GetUnitPieceMap(unitID)
	if not map then
		return "?"
	end
	local names = {}
	for name, index in pairs(map) do
		names[#names + 1] = string.format("%s=%d", tostring(name), index)
	end
	table.sort(names)
	return table.concat(names, ", ")
end

local function SpawnUnit(teamID, offsetX)
	local x, _, z = Spring.GetTeamStartPosition(teamID)
	if not x or not z then
		x = Game.mapSizeX * 0.5
		z = Game.mapSizeZ * 0.5
	end
	x, z = SnapToGrid(x + (offsetX or 0), z)
	local y = Spring.GetGroundHeight(x, z)

	local unitID = Spring.CreateUnit(UNIT_NAME, x, y, z, 0, teamID, false, false)
	if not unitID then
		Spring.Echo(LOG_TAG, "failed to spawn", UNIT_NAME, "for team", teamID)
		return nil
	end

	local defID = Spring.GetUnitDefID(unitID)
	local radius = Spring.GetUnitRadius(unitID) or 0
	local height = Spring.GetUnitHeight(unitID) or 0
	Spring.Echo(string.format(
		"%s spawned %s unitID=%d defID=%s team=%d pos=(%.0f,%.0f,%.0f) radius=%.2f height=%.2f pieces=[%s]",
		LOG_TAG, UNIT_NAME, unitID, tostring(defID), teamID, x, y, z,
		radius, height, ListPieces(unitID)
	))
	return unitID
end

local function OnChatSpawn(cmd, line, words, playerID)
	local teamID = FindTeamOfPlayer(playerID)
	if not teamID then
		Spring.SendMessageToPlayer(playerID, "Не найдена ваша команда")
		return true
	end
	spawnCounter = spawnCounter + 1
	SpawnUnit(teamID, 96 + (spawnCounter % 4) * 64)
	return true
end

local HELP = " — заспавнить model_unit возле стартовой позиции"

function gadget:Initialize()
	gadgetHandler:AddChatAction("modelunit", OnChatSpawn, HELP)
	Script.AddActionFallback("modelunit ", HELP)
	Spring.Echo(LOG_TAG, "gadget initialized; chat action: /modelunit")
end

function gadget:GameStart()
	local spawned = 0
	for _, teamID in ipairs(Spring.GetTeamList()) do
		if teamID ~= Spring.GetGaiaTeamID() then
			if SpawnUnit(teamID, 48) then
				spawned = spawned + 1
			end
		end
	end
	Spring.Echo(string.format("%s GameStart: spawned %d unit(s)", LOG_TAG, spawned))
end

function gadget:Shutdown()
	gadgetHandler:RemoveChatAction("modelunit")
	Script.RemoveActionFallback("modelunit ")
	Spring.Echo(LOG_TAG, "gadget shutdown")
end
