-- Synced-гаджет простого Lua AI «SimpleBot».
-- Lua AI в Recoil не исполняет отдельный C++-код: игра объявляет имя в
-- LuaAI.lua, start-script назначает [AI0] ShortName=SimpleBot (или LuaAI=
-- в команде), а синхронизированный гаджет определяет такие команды через
-- Spring.GetTeamLuaAI(teamID). Spring.SetTeamLuaAI в API 2026.11.11
-- отсутствует — назначение делается только в start script.
--
-- Конечный автомат (решение раз в 30 кадров, 1 с):
--   ECO    — строит Solar (до 3) и Factory, затем помогает заводу (Guard);
--   BUILD  — ожидание/стройка завода и обучение танков;
--   ATTACK — при наличии >= 2 танков отправляет их CMD.FIGHT к старту врага.

function gadget:GetInfo()
	return {
		name = "Simple Lua AI",
		desc = "Бот SimpleBot: экономика, строительство, производство танков и атака.",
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

local LOG_TAG = "[simple-bot]"
local BOT_NAME = "SimpleBot"
local DECISION_FRAMES = 30
local ATTACK_COOLDOWN_FRAMES = 150
local MAX_SOLARS = 3
local MAX_TANKS = 6

local DEF_BUILDER = UnitDefNames["ai_builder"] and UnitDefNames["ai_builder"].id
local DEF_SOLAR = UnitDefNames["ai_solar"] and UnitDefNames["ai_solar"].id
local DEF_FACTORY = UnitDefNames["ai_factory"] and UnitDefNames["ai_factory"].id
local DEF_TANK = UnitDefNames["ai_tank"] and UnitDefNames["ai_tank"].id

local bots = {}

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

local function PublishBotState(teamID, st, stats)
	Spring.SetTeamRulesParam(teamID, "bot_active", 1, { public = true })
	Spring.SetTeamRulesParam(teamID, "bot_name", BOT_NAME, { public = true })
	Spring.SetTeamRulesParam(teamID, "bot_state", st.state, { public = true })
	Spring.SetTeamRulesParam(teamID, "bot_builders", stats.builders or 0, { public = true })
	Spring.SetTeamRulesParam(teamID, "bot_solars", stats.solars or 0, { public = true })
	Spring.SetTeamRulesParam(teamID, "bot_factories", stats.factories or 0, { public = true })
	Spring.SetTeamRulesParam(teamID, "bot_tanks", stats.tanks or 0, { public = true })
	Spring.SetTeamRulesParam(teamID, "bot_factory_queue", stats.factoryQueue or 0, { public = true })
end

local function CollectStats(teamID, st)
	local stats = {
		builders = {},
		solars = {},
		factories = {},
		tanks = {},
		factoryQueue = 0,
	}
	local units = Spring.GetTeamUnits(teamID)
	if not units then
		return stats, false
	end
	for _, unitID in ipairs(units) do
		local defID = Spring.GetUnitDefID(unitID)
		if defID == DEF_BUILDER then
			stats.builders[#stats.builders + 1] = unitID
		elseif defID == DEF_SOLAR then
			stats.solars[#stats.solars + 1] = unitID
		elseif defID == DEF_FACTORY then
			stats.factories[#stats.factories + 1] = unitID
			stats.factoryQueue = stats.factoryQueue + (Spring.GetFactoryCommandCount(unitID) or 0)
		elseif defID == DEF_TANK then
			stats.tanks[#stats.tanks + 1] = unitID
		end
	end
	local counts = {
		builders = #stats.builders,
		solars = #stats.solars,
		factories = #stats.factories,
		tanks = #stats.tanks,
		factoryQueue = stats.factoryQueue,
	}
	return stats, counts
end

local function FindBuildPos(teamID, unitDefID, x, y, z, radius)
	if not unitDefID then
		return nil
	end
	local bx, by, bz = Spring.ClosestBuildPos(teamID, unitDefID, x, y, z, radius or 380, 60, 0)
	if bx and bz and bx > -1e5 and bz > -1e5 then
		return bx, by, bz
	end
	return nil
end

local function FindEnemyTarget(teamID)
	local targetX, targetZ = Game.mapSizeX * 0.5, Game.mapSizeZ * 0.5
	for _, otherTeam in ipairs(Spring.GetTeamList()) do
		if otherTeam ~= teamID and not Spring.AreTeamsAllied(teamID, otherTeam) then
			local ex, _, ez = Spring.GetTeamStartPosition(otherTeam)
			if ex and ez then
				return ex, ez, otherTeam
			end
		end
	end
	return targetX, targetZ, nil
end

local function Think(frame, teamID, st)
	local stats, counts = CollectStats(teamID, st)
	if not counts then
		st.state = "IDLE"
		PublishBotState(teamID, st, {})
		return
	end

	local metal = Spring.GetTeamResources(teamID, "metal") or 0
	local energy = Spring.GetTeamResources(teamID, "energy") or 0

	local builder = stats.builders[1]
	local builderBusy = false
	if builder then
		builderBusy = (Spring.GetUnitCommandCount(builder) or 0) > 0
			or Spring.GetUnitIsBuilding(builder) ~= nil
	end

	-- 1) Экономика и завод.
	if builder and not builderBusy then
		local bx, by, bz = Spring.GetUnitPosition(builder)
		if counts.solars < MAX_SOLARS and metal >= 80 and energy >= 60 then
			local x, y, z = FindBuildPos(teamID, DEF_SOLAR, bx, by, bz, 360)
			if x then
				Spring.GiveOrderToUnit(builder, -DEF_SOLAR, { x, y, z, 0 }, {})
				st.state = "ECO"
				Spring.Echo(string.format("%s team=%d ECO build solar at (%.0f,%.0f,%.0f)",
					LOG_TAG, teamID, x, y, z))
				PublishBotState(teamID, st, counts)
				return
			end
		end

		if counts.factories == 0 and metal >= 250 and energy >= 200 then
			local x, y, z = FindBuildPos(teamID, DEF_FACTORY, bx, by, bz, 500)
			if x then
				Spring.GiveOrderToUnit(builder, -DEF_FACTORY, { x, y, z, 0 }, {})
				st.state = "BUILD"
				Spring.Echo(string.format("%s team=%d BUILD factory at (%.0f,%.0f,%.0f)",
					LOG_TAG, teamID, x, y, z))
				PublishBotState(teamID, st, counts)
				return
			end
		end

		if counts.factories > 0 and counts.solars >= MAX_SOLARS then
			local factoryID = stats.factories[1]
			local current = Spring.GetUnitCurrentCommand(builder)
			if current ~= CMD.GUARD then
				Spring.GiveOrderToUnit(builder, CMD.GUARD, { factoryID }, {})
				Spring.Echo(string.format("%s team=%d builder guards factory %d",
					LOG_TAG, teamID, factoryID))
			end
		end
	end

	-- 2) Производство танков на заводе.
	local factory = stats.factories[1]
	if factory and counts.tanks < MAX_TANKS and counts.factoryQueue == 0 and metal >= 130 and energy >= 120 then
		Spring.GiveOrderToUnit(factory, -DEF_TANK, {}, {})
		st.state = "BUILD"
		Spring.Echo(string.format("%s team=%d BUILD train tank (queue=%d)",
			LOG_TAG, teamID, counts.factoryQueue + 1))
	end

	-- 3) Атака группой танков (обновление приказа не чаще раза в 5 с).
	if #stats.tanks >= 2 and (frame - (st.lastAttackFrame or -10000)) >= ATTACK_COOLDOWN_FRAMES then
		local ex, ez, enemyTeam = FindEnemyTarget(teamID)
		local ey = Spring.GetGroundHeight(ex, ez) or 0
		local ordered = 0
		for _, tankID in ipairs(stats.tanks) do
			if (Spring.GetUnitCommandCount(tankID) or 0) == 0 then
				if Spring.GiveOrderToUnit(tankID, CMD.FIGHT, { ex, ey, ez }, {}) then
					ordered = ordered + 1
				end
			end
		end
		if ordered > 0 then
			st.lastAttackFrame = frame
			st.state = "ATTACK"
			Spring.Echo(string.format("%s team=%d ATTACK %d tanks -> enemyTeam=%s (%.0f,%.0f)",
				LOG_TAG, teamID, ordered, tostring(enemyTeam), ex, ez))
		end
	elseif #stats.tanks >= 2 then
		st.state = "ATTACK"
	elseif counts.factories > 0 then
		st.state = "BUILD"
	else
		st.state = "ECO"
	end

	PublishBotState(teamID, st, counts)
end

function gadget:Initialize()
	Spring.Echo(LOG_TAG, "gadget initialized")
end

function gadget:GameStart()
	local gaiaTeam = Spring.GetGaiaTeamID()
	local found = 0
	for _, teamID in ipairs(Spring.GetTeamList()) do
		if teamID ~= gaiaTeam then
			local luaAIName = Spring.GetTeamLuaAI(teamID)
			if luaAIName and luaAIName == BOT_NAME then
				found = found + 1
				local st = {
					state = "ECO",
					lastAttackFrame = -10000,
				}
				bots[teamID] = st

				local units = Spring.GetTeamUnits(teamID)
				if not units or #units == 0 then
					local x, _, z = Spring.GetTeamStartPosition(teamID)
					if x and z then
						x, z = Snap(x, z)
						local y = Spring.GetGroundHeight(x, z)
						local uid = Spring.CreateUnit("ai_builder", x, y, z, "east", teamID)
						Spring.Echo(LOG_TAG, "fallback spawned ai_builder", uid, "for bot team", teamID)
					end
					SetStartingResources(teamID, 800, 800)
				end
				PublishBotState(teamID, st, {})
				Spring.Echo(string.format("%s controlling team %d via LuaAI=%s", LOG_TAG, teamID, luaAIName))
			end
		end
	end
	if found == 0 then
		Spring.Echo(LOG_TAG, "no teams with LuaAI=SimpleBot; используйте start-script.txt из проекта")
	else
		Spring.Echo(LOG_TAG, "active bot teams:", found)
	end
end

function gadget:GameFrame(frame)
	if frame % DECISION_FRAMES ~= 0 then
		return
	end
	for teamID, st in pairs(bots) do
		Think(frame, teamID, st)
	end
	if frame % 300 == 0 and next(bots) ~= nil then
		for teamID, st in pairs(bots) do
			local stats, counts = CollectStats(teamID, st)
			if counts then
				Spring.Echo(string.format("%s tick frame=%d team=%d state=%s builders=%d solars=%d factories=%d tanks=%d queue=%d",
					LOG_TAG, frame, teamID, st.state, counts.builders, counts.solars,
					counts.factories, counts.tanks, counts.factoryQueue))
			end
		end
	end
end

function gadget:Shutdown()
	Spring.Echo(LOG_TAG, "gadget shutdown")
end
