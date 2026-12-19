-- Synced-гаджет «Производственная цепочка».
-- Отслеживает нативные производство/потребление через GetUnitResources и
-- GetTeamResources, публикует состояние команды в RulesParams и блокирует
-- заказ продвинутого юнита pc_heavy до постройки шахтёра + переработчика.

function gadget:GetInfo()
	return {
		name = "Production Chain",
		desc = "Учёт цепочки шахтёр -> переработчик -> завод -> продвинутый юнит.",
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

local LOG_TAG = "[production-chain]"
local REFRESH_FRAMES = 15
local SUMMARY_FRAMES = 300

local ROLE_BY_DEF = {}
local DEF_BY_ROLE = {}

local function RegisterDef(role, name)
	local def = UnitDefNames[name]
	if def then
		ROLE_BY_DEF[def.id] = role
		DEF_BY_ROLE[role] = def.id
	end
end

RegisterDef("commander", "pc_commander")
RegisterDef("miner", "pc_miner")
RegisterDef("refinery", "pc_refinery")
RegisterDef("factory", "pc_factory")
RegisterDef("tank", "pc_tank")
RegisterDef("heavy", "pc_heavy")

local HEAVY_DEF_ID = DEF_BY_ROLE.heavy
local teamState = {}

local function NewTeamState()
	return {
		miners = 0,
		refineries = 0,
		factories = 0,
		tanks = 0,
		heavies = 0,
		queueTotal = 0,
		heavyUnlocked = false,
		stage = 0,
	}
end

local function GetTeamState(teamID)
	local st = teamState[teamID]
	if not st then
		st = NewTeamState()
		teamState[teamID] = st
	end
	return st
end

local function SnapToBuildGrid(x, z)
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

local function SpawnMissingCommanders()
	local gaiaTeam = Spring.GetGaiaTeamID()
	for _, teamID in ipairs(Spring.GetTeamList()) do
		if teamID ~= gaiaTeam then
			local units = Spring.GetTeamUnits(teamID)
			local hasCommander = false
			if units then
				for _, unitID in ipairs(units) do
					if Spring.GetUnitDefID(unitID) == DEF_BY_ROLE.commander then
						hasCommander = true
						break
					end
				end
			end
			if not hasCommander then
				local x, _, z = Spring.GetTeamStartPosition(teamID)
				if x and z then
					x, z = SnapToBuildGrid(x, z)
					local y = Spring.GetGroundHeight(x, z)
					local uid = Spring.CreateUnit("pc_commander", x, y, z, "east", teamID)
					Spring.Echo(LOG_TAG, "spawned pc_commander", uid, "for team", teamID)
				end
			end
		end
	end
end

local function RefreshTeam(teamID)
	local st = GetTeamState(teamID)
	st.miners = 0
	st.refineries = 0
	st.factories = 0
	st.tanks = 0
	st.heavies = 0
	st.queueTotal = 0

	local metalProd, metalUse, energyProd, energyUse = 0, 0, 0, 0

	local units = Spring.GetTeamUnits(teamID)
	if units then
		for _, unitID in ipairs(units) do
			local defID = Spring.GetUnitDefID(unitID)
			local role = defID and ROLE_BY_DEF[defID]
			if role then
				local beingBuilt = Spring.GetUnitIsBeingBuilt(unitID)
				if not beingBuilt then
					if role == "miner" then
						st.miners = st.miners + 1
					elseif role == "refinery" then
						st.refineries = st.refineries + 1
					elseif role == "factory" then
						st.factories = st.factories + 1
					elseif role == "tank" then
						st.tanks = st.tanks + 1
					elseif role == "heavy" then
						st.heavies = st.heavies + 1
					end
				end

				if role == "factory" then
					local queueCount = Spring.GetFactoryCommandCount(unitID) or 0
					st.queueTotal = st.queueTotal + queueCount
					local heavyQueued = 0
					if queueCount > 0 and HEAVY_DEF_ID then
						local cmds = Spring.GetFactoryCommands(unitID, 8)
						if cmds then
							for _, cmd in ipairs(cmds) do
								if cmd.id == -HEAVY_DEF_ID then
									heavyQueued = heavyQueued + 1
								end
							end
						end
					end
					Spring.SetUnitRulesParam(unitID, "pc_queue_len", queueCount, { allied = true })
					Spring.SetUnitRulesParam(unitID, "pc_queue_heavy", heavyQueued, { allied = true })
				end
			end

			local mp, mu, ep, eu = Spring.GetUnitResources(unitID)
			if mp then
				metalProd = metalProd + (mp or 0)
				metalUse = metalUse + (mu or 0)
				energyProd = energyProd + (ep or 0)
				energyUse = energyUse + (eu or 0)
			end
		end
	end

	st.heavyUnlocked = (st.miners >= 1 and st.refineries >= 1)
	if st.factories == 0 then
		if st.refineries > 0 and st.miners > 0 then
			st.stage = 2
		elseif st.miners > 0 then
			st.stage = 1
		else
			st.stage = 0
		end
	else
		st.stage = 3
	end

	local metal, mStorage, mPull, mIncome, mExpense = Spring.GetTeamResources(teamID, "metal")
	local energy, eStorage, ePull, eIncome, eExpense = Spring.GetTeamResources(teamID, "energy")

	local params = {
		pc_stage = st.stage,
		pc_miners = st.miners,
		pc_refineries = st.refineries,
		pc_factories = st.factories,
		pc_tanks = st.tanks,
		pc_heavies = st.heavies,
		pc_queue_total = st.queueTotal,
		pc_heavy_unlocked = st.heavyUnlocked and 1 or 0,
		pc_metal_prod = metalProd,
		pc_metal_use = metalUse,
		pc_energy_prod = energyProd,
		pc_energy_use = energyUse,
		pc_metal_income = mIncome or 0,
		pc_metal_expense = mExpense or 0,
		pc_energy_income = eIncome or 0,
		pc_energy_expense = eExpense or 0,
		pc_metal = metal or 0,
		pc_metal_storage = mStorage or 0,
		pc_energy = energy or 0,
		pc_energy_storage = eStorage or 0,
	}
	for key, value in pairs(params) do
		Spring.SetTeamRulesParam(teamID, key, value, { allied = true })
	end
	return st
end

function gadget:Initialize()
	Spring.Echo(LOG_TAG, "gadget initialized")
end

function gadget:GameStart()
	local spawned = false
	if #Spring.GetAllUnits() == 0 then
		SpawnMissingCommanders()
		spawned = true
	end
	local gaiaTeam = Spring.GetGaiaTeamID()
	for _, teamID in ipairs(Spring.GetTeamList()) do
		if teamID ~= gaiaTeam then
			if spawned then
				SetStartingResources(teamID, 800, 800)
			end
			RefreshTeam(teamID)
		end
	end
	Spring.Echo(LOG_TAG, "GameStart, units:", #Spring.GetAllUnits())
end

function gadget:GameFrame(frame)
	if frame % REFRESH_FRAMES == 0 then
		local gaiaTeam = Spring.GetGaiaTeamID()
		for _, teamID in ipairs(Spring.GetTeamList()) do
			if teamID ~= gaiaTeam then
				RefreshTeam(teamID)
			end
		end
	end
	if frame % SUMMARY_FRAMES == 0 then
		for _, teamID in ipairs(Spring.GetTeamList()) do
			local st = teamState[teamID]
			if st then
				Spring.Echo(string.format(
					"%s team=%d stage=%d miners=%d refineries=%d factories=%d queue=%d heavy_unlocked=%s",
					LOG_TAG, teamID, st.stage, st.miners, st.refineries, st.factories,
					st.queueTotal, tostring(st.heavyUnlocked)))
			end
		end
	end
end

function gadget:AllowCommand(unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag, playerID, fromSynced, fromLua)
	if HEAVY_DEF_ID and cmdID == -HEAVY_DEF_ID then
		local st = RefreshTeam(unitTeam)
		if not st.heavyUnlocked then
			Spring.SetTeamRulesParam(unitTeam, "pc_last_denied", Spring.GetGameFrame(), { allied = true })
			Spring.Echo(LOG_TAG, "order denied: build pc_miner and pc_refinery first")
			return false
		end
	end
	return true
end

function gadget:UnitCommand(unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag)
	if cmdID and cmdID < 0 then
		Spring.SetUnitRulesParam(unitID, "pc_last_order_def", -cmdID, { allied = true })
		Spring.SetUnitRulesParam(unitID, "pc_last_order_frame", Spring.GetGameFrame(), { allied = true })
	end
end

function gadget:UnitCreated(unitID, unitDefID, unitTeam)
	local role = ROLE_BY_DEF[unitDefID]
	if role then
		Spring.SetUnitRulesParam(unitID, "pc_role", role, { allied = true })
	end
end

function gadget:UnitFinished(unitID, unitDefID, unitTeam)
	local role = ROLE_BY_DEF[unitDefID]
	if role then
		Spring.SetUnitRulesParam(unitID, "pc_role", role, { allied = true })
		Spring.SetUnitRulesParam(unitID, "pc_ready", 1, { allied = true })
	end
	RefreshTeam(unitTeam)
end

function gadget:UnitDestroyed(unitID, unitDefID, unitTeam)
	teamState[unitTeam] = nil
end

function gadget:UnitTaken(unitID, unitDefID, unitTeam, newTeam)
	teamState[unitTeam] = nil
	teamState[newTeam] = nil
end

function gadget:UnitGiven(unitID, unitDefID, unitTeam, oldTeam)
	teamState[unitTeam] = nil
	teamState[oldTeam] = nil
end

function gadget:Shutdown()
	Spring.Echo(LOG_TAG, "gadget shutdown")
end
