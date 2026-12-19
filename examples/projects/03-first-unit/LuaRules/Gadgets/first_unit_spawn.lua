-- Synced-гаджет проекта 03-first-unit.
-- Спавнит first_unit возле стартовой позиции каждой не-Gaia команды
-- и регистрирует чат-команду /firstunit для дополнительного спавна.

function gadget:GetInfo()
	return {
		name    = "First Unit Spawner",
		desc    = "Спавнит first_unit у стартовых позиций и по команде /firstunit.",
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

local LOG_TAG = "[03-first-unit]"
local UNIT_NAME = "first_unit"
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
	local health, maxHealth = Spring.GetUnitHealth(unitID)
	local radius = Spring.GetUnitRadius(unitID)
	local height = Spring.GetUnitHeight(unitID)
	Spring.Echo(string.format(
		"%s spawned %s unitID=%d defID=%s team=%d pos=(%.0f,%.0f,%.0f) health=%.0f/%.0f radius=%.1f height=%.1f",
		LOG_TAG, UNIT_NAME, unitID, tostring(defID), teamID, x, y, z,
		health or 0, maxHealth or 0, radius or 0, height or 0
	))
	return unitID
end

local function OnChatSpawn(cmd, line, words, playerID)
	local teamID = FindTeamOfPlayer(playerID)
	if not teamID then
		Spring.SendMessageToPlayer(playerID, "Не найдена ваша команда для спавна " .. UNIT_NAME)
		return true
	end
	spawnCounter = spawnCounter + 1
	SpawnUnit(teamID, 64 + (spawnCounter % 5) * 32)
	return true
end

local HELP = " — заспавнить ещё один first_unit возле стартовой позиции"

function gadget:Initialize()
	gadgetHandler:AddChatAction("firstunit", OnChatSpawn, HELP)
	Script.AddActionFallback("firstunit ", HELP)
	Spring.Echo(LOG_TAG, "gadget initialized; chat action: /firstunit")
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
	gadgetHandler:RemoveChatAction("firstunit")
	Script.RemoveActionFallback("firstunit ")
	Spring.Echo(LOG_TAG, "gadget shutdown")
end
