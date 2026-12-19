-- Synced-гаджет проекта 05-first-weapon-unit.
-- Спавнит турель gun_turret и мишень target_dummy на другой команде,
-- отдаёт приказ CMD.ATTACK и периодически логирует здоровье/перезарядку.

function gadget:GetInfo()
	return {
		name    = "Weapon Demo",
		desc    = "Спавнит турель и мишень, отдаёт приказ атаки и логирует стрельбу.",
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

local LOG_TAG = "[05-first-weapon-unit]"
local OWNER_TEAM_INDEX = 1
local turretID = nil
local targetID = nil
local ownerTeam = nil
local enemyTeam = nil
local lastStatusFrame = -1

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
	ownerTeam = teams[OWNER_TEAM_INDEX] or teams[1]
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
	return ownerTeam, enemyTeam
end

local function SpawnTarget(teamID, x, z)
	local y = Spring.GetGroundHeight(x, z)
	local id = Spring.CreateUnit("target_dummy", x, y, z, 0, teamID, false, true)
	if id then
		Spring.Echo(string.format("%s spawned target_dummy unitID=%d team=%d at (%.0f,%.0f,%.0f)",
			LOG_TAG, id, teamID, x, y, z))
	end
	return id
end

local function OrderAttack()
	if not turretID or not targetID then
		return
	end
	if Spring.GetUnitIsDead(turretID) or Spring.GetUnitIsDead(targetID) then
		return
	end
	local ok = Spring.GiveOrderToUnit(turretID, CMD.ATTACK, { targetID }, 0)
	Spring.Echo(string.format("%s GiveOrderToUnit(turret=%d, CMD.ATTACK, {%d}) -> %s",
		LOG_TAG, turretID, targetID, tostring(ok)))
end

local function RespawnDemo(teamID)
	local oTeam, eTeam = PickTeams()
	if not oTeam then
		Spring.Echo(LOG_TAG, "no teams to spawn demo")
		return
	end
	ownerTeam, enemyTeam = oTeam, eTeam

	local x, _, z = Spring.GetTeamStartPosition(ownerTeam)
	if not x or not z then
		x, z = Game.mapSizeX * 0.5, Game.mapSizeZ * 0.5
	end
	local tx, tz = SnapToGrid(x - 96, z)
	local ex, ez = SnapToGrid(x + 160, z)

	turretID = Spring.CreateUnit("gun_turret", tx, Spring.GetGroundHeight(tx, tz), tz, 0, ownerTeam, false, true)
	if turretID then
		Spring.Echo(string.format("%s spawned gun_turret unitID=%d team=%d at (%.0f,%.0f,%.0f)",
			LOG_TAG, turretID, ownerTeam, tx, Spring.GetGroundHeight(tx, tz), tz))
	end

	if enemyTeam then
		targetID = SpawnTarget(enemyTeam, ex, ez)
	else
		Spring.Echo(LOG_TAG, "WARNING: no second team/gaia for enemy target; spawn skipped")
		targetID = nil
	end

	if turretID and targetID then
		OrderAttack()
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
		Spring.SendMessageToPlayer(playerID, "Нет команды для спавна мишени")
		return true
	end

	local tx, tz
	if turretID and not Spring.GetUnitIsDead(turretID) then
		local px, _, pz = Spring.GetUnitPosition(turretID)
		if px and pz then
			tx, tz = SnapToGrid(px + 200, pz)
		end
	end
	if not tx then
		local x, _, z = Spring.GetTeamStartPosition(ownerTeam or targetTeam)
		tx, tz = SnapToGrid((x or Game.mapSizeX * 0.5) + 200, z or Game.mapSizeZ * 0.5)
	end
	targetID = SpawnTarget(targetTeam, tx, tz)
	OrderAttack()
	return true
end

local HELP = " — заспавнить новую мишень target_dummy и приказать турели атаковать"

function gadget:Initialize()
	gadgetHandler:AddChatAction("spawntarget", OnChatSpawnTarget, HELP)
	Script.AddActionFallback("spawntarget ", HELP)
	Spring.Echo(LOG_TAG, "gadget initialized; chat action: /spawntarget")
end

function gadget:GameStart()
	RespawnDemo()
end

function gadget:GameFrame(frame)
	if frame % 150 ~= 0 then -- каждые 5 секунд
		return
	end
	if frame == lastStatusFrame then
		return
	end
	lastStatusFrame = frame

	if not turretID or Spring.GetUnitIsDead(turretID) then
		Spring.Echo(LOG_TAG, "turret is dead or missing")
		return
	end

	local reload = Spring.GetUnitWeaponState(turretID, 1, "reloadTime") or -1
	local health, maxHealth = Spring.GetUnitHealth(turretID)
	local targetAlive = targetID and not Spring.GetUnitIsDead(targetID)
	local targetText = "none"
	if targetAlive then
		local th, thMax = Spring.GetUnitHealth(targetID)
		targetText = string.format("%.0f/%.0f", th or 0, thMax or 0)
	end
	Spring.Echo(string.format("%s status: turretHP=%.0f/%.0f reloadTime=%.2f targetHP=%s",
		LOG_TAG, health or 0, maxHealth or 0, reload, targetText))

	if not targetAlive then
		if enemyTeam then
			local px, _, pz = Spring.GetUnitPosition(turretID)
			local ex, ez = SnapToGrid((px or Game.mapSizeX * 0.5) + 200, pz or Game.mapSizeZ * 0.5)
			targetID = SpawnTarget(enemyTeam, ex, ez)
			OrderAttack()
		end
	end
end

function gadget:Shutdown()
	gadgetHandler:RemoveChatAction("spawntarget")
	Script.RemoveActionFallback("spawntarget ")
	Spring.Echo(LOG_TAG, "gadget shutdown")
end
