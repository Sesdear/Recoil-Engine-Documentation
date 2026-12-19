-- Synced-гаджет пользовательских команд.
-- Демонстрирует:
--   * InsertUnitCmdDesc — добавление CMD_BEACON (commander) и CMD_SHIELD (warden);
--   * EditUnitCmdDesc   — обновление params/tooltip переключателя щита;
--   * RemoveUnitCmdDesc — удаление описаний при Shutdown;
--   * AllowCommand      — валидация команды до попадания в очередь;
--   * UnitCommand       — наблюдение за принятой командой;
--   * CommandFallback   — выполнение не-нативных команд (queueing=false).

function gadget:GetInfo()
	return {
		name = "Custom Commands",
		desc = "Маяк и щит Warden через пользовательские команды.",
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

local LOG_TAG = "[custom-command]"
local CMD_BEACON = 34000
local CMD_SHIELD = 34001

local BEACON_COST_METAL = 50
local BEACON_COST_ENERGY = 50
local BEACON_COOLDOWN_FRAMES = 150
local BEACON_DISTANCE = 110

local SHIELD_DRAIN_INTERVAL = 15
local SHIELD_ENERGY_DRAIN = 1
local SHIELD_DAMAGE_MULT = 0.35

local DEF_COMMANDER = UnitDefNames["cmd_commander"] and UnitDefNames["cmd_commander"].id
local DEF_WARDEN = UnitDefNames["cmd_warden"] and UnitDefNames["cmd_warden"].id
local DEF_BEACON = UnitDefNames["cmd_beacon"] and UnitDefNames["cmd_beacon"].id

local lastBeaconFrame = {}
local shieldActive = {}
local beaconCount = {}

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

local function UpdateShieldDesc(unitID, active)
	local idx = Spring.FindUnitCmdDesc(unitID, CMD_SHIELD)
	if not idx then
		return
	end
	Spring.EditUnitCmdDesc(unitID, idx, {
		params = { active and "1" or "0", "Щит: выкл", "Щит: вкл" },
		tooltip = active
			and "Щит активен: урон x0.35, расход 2 энергии/с. Нажмите для отключения."
			or "Активировать щит Warden: урон x0.35, расход 2 энергии/с.",
	})
end

local function InsertCustomDescs(unitID, unitDefID)
	if unitDefID == DEF_COMMANDER and not Spring.FindUnitCmdDesc(unitID, CMD_BEACON) then
		Spring.InsertUnitCmdDesc(unitID, {
			id = CMD_BEACON,
			type = CMDTYPE.ICON,
			name = "Build Beacon",
			action = "cmd_build_beacon",
			tooltip = string.format(
				"Построить маяк рядом с командиром (%d metal / %d energy, перезарядка %d с).",
				BEACON_COST_METAL, BEACON_COST_ENERGY, BEACON_COOLDOWN_FRAMES / 30),
			queueing = false,
			hidden = false,
			disabled = false,
		})
	elseif unitDefID == DEF_WARDEN and not Spring.FindUnitCmdDesc(unitID, CMD_SHIELD) then
		Spring.InsertUnitCmdDesc(unitID, {
			id = CMD_SHIELD,
			type = CMDTYPE.ICON_MODE,
			name = "Warden Shield",
			action = "cmd_warden_shield",
			tooltip = "Переключить щит Warden (урон x0.35, расход 2 энергии/с).",
			params = { "0", "Щит: выкл", "Щит: вкл" },
			queueing = false,
			hidden = false,
			disabled = false,
		})
	end
end

local function FindBeaconPosition(unitID, unitTeam)
	local x, y, z = Spring.GetUnitPosition(unitID)
	if not x or not z then
		return nil
	end
	local fx, fy, fz = Spring.GetUnitDirection(unitID)
	local tx = x + (fx or 1) * BEACON_DISTANCE
	local tz = z + (fz or 0) * BEACON_DISTANCE
	local bx, bz = Snap(tx, tz)
	local by = Spring.GetGroundHeight(bx, bz)
	if DEF_BEACON then
		local blocking = Spring.TestBuildOrder(DEF_BEACON, bx, by, bz, 0)
		if blocking and blocking >= 2 then
			return bx, by, bz
		end
		local cx, cy, cz = Spring.ClosestBuildPos(unitTeam, DEF_BEACON, x, y, z, 260, 40, 0)
		if cx and cx > -1e5 and cz > -1e5 then
			return cx, cy, cz
		end
	end
	return nil
end

local function UpdateTeamParams(teamID)
	local active = 0
	for unitID, state in pairs(shieldActive) do
		if state then
			local team = Spring.GetUnitTeam(unitID)
			if team == teamID then
				active = active + 1
			end
		end
	end
	Spring.SetTeamRulesParam(teamID, "cmd_beacons", beaconCount[teamID] or 0, { allied = true })
	Spring.SetTeamRulesParam(teamID, "cmd_shields_active", active, { allied = true })
end

function gadget:Initialize()
	gadgetHandler:RegisterCMDID(CMD_BEACON)
	gadgetHandler:RegisterCMDID(CMD_SHIELD)
	Spring.Echo(LOG_TAG, "gadget initialized; commands:", CMD_BEACON, CMD_SHIELD)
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
					local uid = Spring.CreateUnit("cmd_commander", x, y, z, "east", teamID)
					Spring.Echo(LOG_TAG, "spawned cmd_commander", uid, "for team", teamID)
				end
				SetStartingResources(teamID, 800, 800)
				UpdateTeamParams(teamID)
			end
		end
	end
end

function gadget:UnitCreated(unitID, unitDefID, unitTeam)
	InsertCustomDescs(unitID, unitDefID)
end

function gadget:UnitFinished(unitID, unitDefID, unitTeam)
	InsertCustomDescs(unitID, unitDefID)
	if unitDefID == DEF_WARDEN then
		shieldActive[unitID] = false
		Spring.SetUnitRulesParam(unitID, "shield_active", 0, { allied = true })
		UpdateShieldDesc(unitID, false)
	end
end

function gadget:UnitDestroyed(unitID, unitDefID, unitTeam)
	lastBeaconFrame[unitID] = nil
	shieldActive[unitID] = nil
	if unitDefID == DEF_BEACON then
		beaconCount[unitTeam] = math.max(0, (beaconCount[unitTeam] or 0) - 1)
	end
	UpdateTeamParams(unitTeam)
end

function gadget:UnitTaken(unitID, unitDefID, oldTeam, newTeam)
	InsertCustomDescs(unitID, unitDefID)
	if unitDefID == DEF_BEACON then
		beaconCount[oldTeam] = math.max(0, (beaconCount[oldTeam] or 0) - 1)
		beaconCount[newTeam] = (beaconCount[newTeam] or 0) + 1
	end
	UpdateTeamParams(newTeam)
end

function gadget:UnitGiven(unitID, unitDefID, newTeam, oldTeam)
	InsertCustomDescs(unitID, unitDefID)
end

function gadget:AllowCommand(unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag, playerID, fromSynced, fromLua)
	if cmdID == CMD_BEACON then
		if unitDefID ~= DEF_COMMANDER then
			Spring.SetUnitRulesParam(unitID, "cmd_denied_reason", "wrong_unit", { allied = true })
			return false
		end
		local frame = Spring.GetGameFrame() or 0
		local last = lastBeaconFrame[unitID]
		if last and (frame - last) < BEACON_COOLDOWN_FRAMES then
			Spring.SetUnitRulesParam(unitID, "cmd_denied_reason", "cooldown", { allied = true })
			return false
		end
		local metal = Spring.GetTeamResources(unitTeam, "metal") or 0
		local energy = Spring.GetTeamResources(unitTeam, "energy") or 0
		if metal < BEACON_COST_METAL or energy < BEACON_COST_ENERGY then
			Spring.SetUnitRulesParam(unitID, "cmd_denied_reason", "resources", { allied = true })
			return false
		end
		Spring.SetUnitRulesParam(unitID, "cmd_denied_reason", "", { allied = true })
		return true
	elseif cmdID == CMD_SHIELD then
		if unitDefID ~= DEF_WARDEN then
			Spring.SetUnitRulesParam(unitID, "cmd_denied_reason", "wrong_unit", { allied = true })
			return false
		end
		Spring.SetUnitRulesParam(unitID, "cmd_denied_reason", "", { allied = true })
		return true
	end
	return true
end

function gadget:UnitCommand(unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag)
	if cmdID == CMD_BEACON or cmdID == CMD_SHIELD then
		Spring.SetUnitRulesParam(unitID, "cmd_last_id", cmdID, { allied = true })
		Spring.SetUnitRulesParam(unitID, "cmd_last_frame", Spring.GetGameFrame(), { allied = true })
		Spring.Echo(string.format("%s UnitCommand unit=%d id=%d", LOG_TAG, unitID, cmdID))
	end
end

function gadget:CommandFallback(unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag)
	if cmdID == CMD_BEACON then
		local frame = Spring.GetGameFrame() or 0
		lastBeaconFrame[unitID] = frame

		local bx, by, bz = FindBeaconPosition(unitID, unitTeam)
		if not bx then
			Spring.Echo(LOG_TAG, "no valid build position for beacon near unit", unitID)
			Spring.SetUnitRulesParam(unitID, "cmd_denied_reason", "no_position", { allied = true })
			return true, true
		end

		local metalOk = Spring.UseTeamResource(unitTeam, "metal", BEACON_COST_METAL)
		local energyOk = metalOk and Spring.UseTeamResource(unitTeam, "energy", BEACON_COST_ENERGY)
		if not (metalOk and energyOk) then
			if metalOk then
				Spring.AddTeamResource(unitTeam, "metal", BEACON_COST_METAL)
			end
			Spring.Echo(LOG_TAG, "insufficient resources for beacon")
			return true, true
		end

		local beaconID = Spring.CreateUnit("cmd_beacon", bx, by, bz, 0, unitTeam)
		if beaconID then
			beaconCount[unitTeam] = (beaconCount[unitTeam] or 0) + 1
			Spring.SetUnitRulesParam(beaconID, "cmd_beacon_owner", unitID, { allied = true })
			Spring.Echo(string.format("%s beacon spawned id=%d team=%d pos=(%.0f,%.0f,%.0f)",
				LOG_TAG, beaconID, unitTeam, bx, by, bz))
		else
			Spring.AddTeamResource(unitTeam, "metal", BEACON_COST_METAL)
			Spring.AddTeamResource(unitTeam, "energy", BEACON_COST_ENERGY)
			Spring.Echo(LOG_TAG, "CreateUnit failed for beacon")
		end
		UpdateTeamParams(unitTeam)
		return true, true
	elseif cmdID == CMD_SHIELD then
		if unitDefID ~= DEF_WARDEN then
			return true, true
		end
		local active = not shieldActive[unitID]
		shieldActive[unitID] = active
		Spring.SetUnitRulesParam(unitID, "shield_active", active and 1 or 0, { allied = true })
		UpdateShieldDesc(unitID, active)
		UpdateTeamParams(unitTeam)
		Spring.Echo(string.format("%s warden %d shield=%s", LOG_TAG, unitID, tostring(active)))
		return true, true
	end
	return false, true
end

function gadget:UnitPreDamaged(unitID, unitDefID, unitTeam, damage, paralyzer, weaponDefID, projectileID, attackerID, attackerDefID, attackerTeam)
	if shieldActive[unitID] and damage and damage > 0 then
		return damage * SHIELD_DAMAGE_MULT, 1.0
	end
	return damage, 1.0
end

function gadget:GameFrame(frame)
	if frame % SHIELD_DRAIN_INTERVAL == 0 then
		for unitID, active in pairs(shieldActive) do
			if active then
				if Spring.ValidUnitID(unitID) and not Spring.GetUnitIsDead(unitID) then
					local teamID = Spring.GetUnitTeam(unitID)
					if teamID and not Spring.UseTeamResource(teamID, "energy", SHIELD_ENERGY_DRAIN) then
						shieldActive[unitID] = false
						Spring.SetUnitRulesParam(unitID, "shield_active", 0, { allied = true })
						UpdateShieldDesc(unitID, false)
						Spring.Echo(LOG_TAG, "shield deactivated (no energy), unit", unitID)
						UpdateTeamParams(teamID)
					end
				else
					shieldActive[unitID] = nil
				end
			end
		end
	end
	if frame % 300 == 0 then
		Spring.Echo(LOG_TAG, "tick frame", frame, "beacons tracked:", beaconCount[0] or 0)
	end
end

function gadget:Shutdown()
	for _, unitID in ipairs(Spring.GetAllUnits()) do
		local idx = Spring.FindUnitCmdDesc(unitID, CMD_BEACON)
		if idx then
			Spring.RemoveUnitCmdDesc(unitID, idx)
		end
		idx = Spring.FindUnitCmdDesc(unitID, CMD_SHIELD)
		if idx then
			Spring.RemoveUnitCmdDesc(unitID, idx)
		end
	end
	Spring.Echo(LOG_TAG, "gadget shutdown (custom cmd descs removed)")
end
