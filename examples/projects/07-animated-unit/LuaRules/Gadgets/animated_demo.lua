-- Synced-гаджет проекта 07-animated-unit.
-- Спавнит animated_beacon у стартовой позиции каждой команды.

function gadget:GetInfo()
	return {
		name    = "Animated Beacon Demo",
		desc    = "Спавнит animated_beacon с Lua-анимацией и командой /spawnbeacon.",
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

local LOG_TAG = "[07-animated-unit]"
local UNIT_NAME = "animated_beacon"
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

local function SpawnBeacon(teamID, offsetX)
	local x, _, z = Spring.GetTeamStartPosition(teamID)
	if not x or not z then
		x, z = Game.mapSizeX * 0.5, Game.mapSizeZ * 0.5
	end
	x, z = SnapToGrid(x + (offsetX or 0), z)
	local y = Spring.GetGroundHeight(x, z)
	local id = Spring.CreateUnit(UNIT_NAME, x, y, z, 0, teamID, false, false)
	if id then
		Spring.Echo(string.format("%s spawned %s unitID=%d team=%d at (%.0f,%.0f,%.0f)",
			LOG_TAG, UNIT_NAME, id, teamID, x, y, z))
	else
		Spring.Echo(LOG_TAG, "failed to spawn", UNIT_NAME, "for team", teamID)
	end
	return id
end

local function OnChatSpawn(cmd, line, words, playerID)
	local teamID = FindTeamOfPlayer(playerID)
	if not teamID then
		Spring.SendMessageToPlayer(playerID, "Не найдена ваша команда")
		return true
	end
	spawnCounter = spawnCounter + 1
	SpawnBeacon(teamID, 96 + (spawnCounter % 4) * 64)
	return true
end

local HELP = " — заспавнить animated_beacon возле старта"

function gadget:Initialize()
	gadgetHandler:AddChatAction("spawnbeacon", OnChatSpawn, HELP)
	Script.AddActionFallback("spawnbeacon ", HELP)
	Spring.Echo(LOG_TAG, "gadget initialized; chat action: /spawnbeacon")
end

function gadget:GameStart()
	for _, teamID in ipairs(Spring.GetTeamList()) do
		if teamID ~= Spring.GetGaiaTeamID() then
			SpawnBeacon(teamID, 64)
		end
	end
end

function gadget:Shutdown()
	gadgetHandler:RemoveChatAction("spawnbeacon")
	Script.RemoveActionFallback("spawnbeacon ")
	Spring.Echo(LOG_TAG, "gadget shutdown")
end
