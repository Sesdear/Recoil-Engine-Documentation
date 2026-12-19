-- Synced-гаджет проекта 08-infantry-unit.
-- Спавнит пехотинца и мишень, даёт приказ движения (анимация шага),
-- затем через несколько секунд — приказ атаки.

function gadget:GetInfo()
	return {
		name    = "Infantry Demo",
		desc    = "Спавнит пехоту и мишень; Move показывает шаг, Attack — выстрел.",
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

local LOG_TAG = "[08-infantry-unit]"
local ATTACK_DELAY_FRAMES = 30 * 4
local infantryID, targetID, ownerTeam, enemyTeam
local attackOrdered = false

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

local function PickTeams()
	local gaia = Spring.GetGaiaTeamID()
	local teams = {}
	for _, teamID in ipairs(Spring.GetTeamList()) do
		if teamID ~= gaia then
			teams[#teams + 1] = teamID
		end
	end
	ownerTeam = teams[1]
	enemyTeam = nil
	for _, teamID in ipairs(teams) do
		if teamID ~= ownerTeam then
			enemyTeam = teamID
			break
		end
	end
	if not enemyTeam and gaia and gaia ~= ownerTeam then
		enemyTeam = gaia
	end
end

local function SpawnTarget(teamID, x, z)
	local id = Spring.CreateUnit("target_dummy", x, Spring.GetGroundHeight(x, z), z, 0, teamID, false, true)
	if id then
		Spring.Echo(string.format("%s spawned target_dummy unitID=%d team=%d", LOG_TAG, id, teamID))
	end
	return id
end

local function OrderAttack()
	if infantryID and targetID and not Spring.GetUnitIsDead(infantryID) and not Spring.GetUnitIsDead(targetID) then
		Spring.GiveOrderToUnit(infantryID, CMD.ATTACK, { targetID }, 0)
		Spring.Echo(string.format("%s attack order: infantry=%d -> target=%d", LOG_TAG, infantryID, targetID))
	end
end

local function OnChatSpawnTarget(cmd, line, words, playerID)
	local myTeam = FindTeamOfPlayer(playerID)
	local targetTeam = enemyTeam
	if myTeam and myTeam == enemyTeam then
		targetTeam = ownerTeam
	end
	if not targetTeam then
		targetTeam = Spring.GetGaiaTeamID() or ownerTeam
	end
	if not targetTeam then
		Spring.SendMessageToPlayer(playerID, "Нет команды для мишени")
		return true
	end
	local x, z
	if infantryID and not Spring.GetUnitIsDead(infantryID) then
		local px, _, pz = Spring.GetUnitPosition(infantryID)
		if px and pz then
			x, z = SnapToGrid(px + 180, pz)
		end
	end
	if not x then
		local sx, _, sz = Spring.GetTeamStartPosition(ownerTeam or targetTeam)
		x, z = SnapToGrid((sx or Game.mapSizeX * 0.5) + 180, sz or Game.mapSizeZ * 0.5)
	end
	targetID = SpawnTarget(targetTeam, x, z)
	OrderAttack()
	return true
end

local HELP = " — заспавнить новую мишень target_dummy"

function gadget:Initialize()
	gadgetHandler:AddChatAction("spawntarget", OnChatSpawnTarget, HELP)
	Script.AddActionFallback("spawntarget ", HELP)
	Spring.Echo(LOG_TAG, "gadget initialized; chat action: /spawntarget")
end

function gadget:GameStart()
	PickTeams()
	if not ownerTeam then
		return
	end

	local x, _, z = Spring.GetTeamStartPosition(ownerTeam)
	if not x or not z then
		x, z = Game.mapSizeX * 0.5, Game.mapSizeZ * 0.5
	end
	local ix, iz = SnapToGrid(x, z)
	local tx, tz = SnapToGrid(x + 220, z)

	infantryID = Spring.CreateUnit("light_infantry", ix, Spring.GetGroundHeight(ix, iz), iz, 1, ownerTeam, false, true)
	if infantryID then
		Spring.Echo(string.format("%s spawned light_infantry unitID=%d team=%d", LOG_TAG, infantryID, ownerTeam))
		-- Движение вперёд на 110 элмо: демонстрирует StartMoving/WalkLoop.
		local mx, mz = SnapToGrid(ix + 110, iz)
		Spring.GiveOrderToUnit(infantryID, CMD.MOVE, { mx, Spring.GetGroundHeight(mx, mz), mz }, 0)
	else
		Spring.Echo(LOG_TAG, "failed to spawn light_infantry")
	end

	if enemyTeam then
		targetID = SpawnTarget(enemyTeam, tx, tz)
	else
		Spring.Echo(LOG_TAG, "WARNING: no second team/gaia for target")
	end
end

function gadget:GameFrame(frame)
	if frame == ATTACK_DELAY_FRAMES and not attackOrdered then
		attackOrdered = true
		OrderAttack()
	end

	if frame % 150 ~= 0 then
		return
	end
	if infantryID and not Spring.GetUnitIsDead(infantryID) then
		local hp, maxHp = Spring.GetUnitHealth(infantryID)
		local px, py, pz = Spring.GetUnitPosition(infantryID)
		local targetHp = -1
		if targetID and not Spring.GetUnitIsDead(targetID) then
			targetHp = Spring.GetUnitHealth(targetID) or -1
		end
		Spring.Echo(string.format("%s status: hp=%.0f/%.0f pos=(%.0f,%.0f,%.0f) targetHP=%.0f",
			LOG_TAG, hp or 0, maxHp or 0, px or 0, py or 0, pz or 0, targetHp))
	end
end

function gadget:Shutdown()
	gadgetHandler:RemoveChatAction("spawntarget")
	Script.RemoveActionFallback("spawntarget ")
	Spring.Echo(LOG_TAG, "gadget shutdown")
end
