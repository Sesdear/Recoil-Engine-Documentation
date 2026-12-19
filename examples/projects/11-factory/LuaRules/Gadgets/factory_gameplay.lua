-- Synced-гаджет проекта 11-factory.
-- Выдаёт ресурсы, спавнит builder и factory, ставит в очередь первый
-- factory_tank штатной командой фабрики (-unitDefID) и логирует очередь.

function gadget:GetInfo()
	return {
		name    = "Factory Gameplay",
		desc    = "Спавнит строителя и фабрику, ставит в очередь factory_tank.",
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

local LOG_TAG = "[11-factory]"
local START_METAL = 2000
local START_ENERGY = 2000
local factoryIDs = {}
local builderIDs = {}
local autoQueued = {}
local tankDefID = nil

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

local function QueueTank(teamID)
	if not tankDefID then
		local udName = UnitDefNames["factory_tank"]
		tankDefID = udName and udName.id or nil
	end
	local factoryID = factoryIDs[teamID]
	if not factoryID or Spring.GetUnitIsDead(factoryID) then
		return false
	end
	if not tankDefID then
		Spring.Echo(LOG_TAG, "UnitDefNames.factory_tank not found")
		return false
	end

	-- CFactoryCAI: команды постройки имеют отрицательный ID = -unitDefID.
	local ok = Spring.GiveOrderToUnit(factoryID, -tankDefID, {}, 0)
	local queue = Spring.GetFactoryCommands(factoryID, 10) or {}
	Spring.Echo(string.format("%s queue factory_tank: factory=%d defID=%d ok=%s queueLen=%d metal=%.0f energy=%.0f",
		LOG_TAG, factoryID, tankDefID, tostring(ok), #queue,
		Spring.GetTeamResources(teamID, "metal") or 0,
		Spring.GetTeamResources(teamID, "energy") or 0))
	return ok
end

local function OnChatQueueTank(cmd, line, words, playerID)
	local teamID = FindTeamOfPlayer(playerID)
	if not teamID then
		Spring.SendMessageToPlayer(playerID, "Не найдена ваша команда")
		return true
	end
	if not QueueTank(teamID) then
		Spring.SendMessageToPlayer(playerID, "Фабрика не найдена или недоступна")
	end
	return true
end

local HELP = " — поставить factory_tank в очередь своей фабрики"

function gadget:Initialize()
	gadgetHandler:AddChatAction("queue_tank", OnChatQueueTank, HELP)
	Script.AddActionFallback("queue_tank ", HELP)
	Spring.Echo(LOG_TAG, "gadget initialized; chat action: /queue_tank")
end

function gadget:GameStart()
	tankDefID = nil
	factoryIDs = {}
	autoQueued = {}

	for _, teamID in ipairs(Spring.GetTeamList()) do
		if teamID ~= Spring.GetGaiaTeamID() then
			Spring.SetTeamResource(teamID, "metal", START_METAL)
			Spring.SetTeamResource(teamID, "energy", START_ENERGY)

			local x, _, z = Spring.GetTeamStartPosition(teamID)
			if not x or not z then
				x, z = Game.mapSizeX * 0.5, Game.mapSizeZ * 0.5
			end

			local bx, bz = SnapToGrid(x - 64, z)
			local fx, fz = SnapToGrid(x + 96, z)

			builderIDs[teamID] = Spring.CreateUnit("factory_builder", bx, Spring.GetGroundHeight(bx, bz), bz, 0, teamID, false, true)
			factoryIDs[teamID] = Spring.CreateUnit("factory", fx, Spring.GetGroundHeight(fx, fz), fz, 0, teamID, false, true)

			Spring.Echo(string.format("%s team %d: builder=%s factory=%s resources=%d/%d",
				LOG_TAG, teamID, tostring(builderIDs[teamID]), tostring(factoryIDs[teamID]),
				START_METAL, START_ENERGY))
		end
	end
end

function gadget:GameFrame(frame)
	-- Через 3 секунды после старта ставим первый танк в очередь каждой фабрики.
	if frame == 90 then
		for _, teamID in ipairs(Spring.GetTeamList()) do
			local factoryID = factoryIDs[teamID]
			if not autoQueued[teamID] and factoryID and not Spring.GetUnitIsDead(factoryID) then
				autoQueued[teamID] = true
				QueueTank(teamID)
			end
		end
	end

	if frame % 300 ~= 0 then
		return
	end

	for _, teamID in ipairs(Spring.GetTeamList()) do
		local factoryID = factoryIDs[teamID]
		if factoryID and not Spring.GetUnitIsDead(factoryID) then
			local queue = Spring.GetFactoryCommands(factoryID, 10) or {}
			local tankDef = UnitDefNames["factory_tank"]
			local tankDefIDNow = tankDef and tankDef.id or -1
			local tankCount = 0
			for _, unitID in ipairs(Spring.GetAllUnits()) do
				if Spring.GetUnitTeam(unitID) == teamID and Spring.GetUnitDefID(unitID) == tankDefIDNow then
					tankCount = tankCount + 1
				end
			end
			local metal, mStorage, mPull, mIncome, mExpense = Spring.GetTeamResources(teamID, "metal")
			Spring.Echo(string.format("%s status team=%d factoryQueue=%d tanks=%d metal=%.0f/%.0f (+%.1f/s) pull=%.1f exp=%.1f",
				LOG_TAG, teamID, #queue, tankCount, metal or 0, mStorage or 0,
				mIncome or 0, mPull or 0, mExpense or 0))
		end
	end
end

function gadget:Shutdown()
	gadgetHandler:RemoveChatAction("queue_tank")
	Script.RemoveActionFallback("queue_tank ")
	Spring.Echo(LOG_TAG, "gadget shutdown")
end
