-- Synced-гаджет проекта 06-tank-rotating-turret.
-- Спавнит танк и мишень, отдаёт приказ атаки и логирует состояние.

function gadget:GetInfo()
	return {
		name    = "Tank Demo",
		desc    = "Спавнит танк с Lua-скриптом башни и мишень, приказывает атаковать.",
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

local LOG_TAG = "[06-tank-rotating-turret]"
local tankID, targetID, ownerTeam, enemyTeam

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

local function OrderAttack()
	if tankID and targetID and not Spring.GetUnitIsDead(tankID) and not Spring.GetUnitIsDead(targetID) then
		Spring.GiveOrderToUnit(tankID, CMD.ATTACK, { targetID }, 0)
		Spring.Echo(string.format("%s attack order: tank=%d -> target=%d", LOG_TAG, tankID, targetID))
	end
end

local function SpawnTarget(teamID, x, z)
	local id = Spring.CreateUnit("target_dummy", x, Spring.GetGroundHeight(x, z), z, 0, teamID, false, true)
	if id then
		Spring.Echo(string.format("%s spawned target_dummy unitID=%d team=%d", LOG_TAG, id, teamID))
	end
	return id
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
	if tankID and not Spring.GetUnitIsDead(tankID) then
		local px, _, pz = Spring.GetUnitPosition(tankID)
		if px and pz then
			x, z = SnapToGrid(px + 220, pz)
		end
	end
	if not x then
		local sx, _, sz = Spring.GetTeamStartPosition(ownerTeam or targetTeam)
		x, z = SnapToGrid((sx or Game.mapSizeX * 0.5) + 220, sz or Game.mapSizeZ * 0.5)
	end
	targetID = SpawnTarget(targetTeam, x, z)
	OrderAttack()
	return true
end

local HELP = " — заспавнить новую мишень target_dummy и атаковать её"

function gadget:Initialize()
	gadgetHandler:AddChatAction("spawntarget", OnChatSpawnTarget, HELP)
	Script.AddActionFallback("spawntarget ", HELP)
	Spring.Echo(LOG_TAG, "gadget initialized; chat action: /spawntarget")
end

function gadget:GameStart()
	PickTeams()
	if not ownerTeam then
		Spring.Echo(LOG_TAG, "no teams found")
		return
	end

	local x, _, z = Spring.GetTeamStartPosition(ownerTeam)
	if not x or not z then
		x, z = Game.mapSizeX * 0.5, Game.mapSizeZ * 0.5
	end
	local tx, tz = SnapToGrid(x - 64, z)
	local ex, ez = SnapToGrid(x + 240, z)

	tankID = Spring.CreateUnit("tank", tx, Spring.GetGroundHeight(tx, tz), tz, 0, ownerTeam, false, true)
	if tankID then
		Spring.Echo(string.format("%s spawned tank unitID=%d team=%d", LOG_TAG, tankID, ownerTeam))
	end
	if enemyTeam then
		targetID = SpawnTarget(enemyTeam, ex, ez)
		OrderAttack()
	else
		Spring.Echo(LOG_TAG, "WARNING: no second team/gaia for target")
	end
end

function gadget:GameFrame(frame)
	if frame % 150 ~= 0 then
		return
	end
	if tankID and not Spring.GetUnitIsDead(tankID) then
		local hp, maxHp = Spring.GetUnitHealth(tankID)
		local aimGood = Spring.GetUnitWeaponState(tankID, 1)
		local targetHp = -1
		if targetID and not Spring.GetUnitIsDead(targetID) then
			targetHp = Spring.GetUnitHealth(targetID) or -1
		end
		Spring.Echo(string.format("%s status: tankHP=%.0f/%.0f aimGood=%s targetHP=%.0f",
			LOG_TAG, hp or 0, maxHp or 0, tostring(aimGood), targetHp))
	end
end

function gadget:Shutdown()
	gadgetHandler:RemoveChatAction("spawntarget")
	Script.RemoveActionFallback("spawntarget ")
	Spring.Echo(LOG_TAG, "gadget shutdown")
end
