-- Synced-гаджет нагрузочного теста.
-- Параметры берутся из [MODOPTIONS] start script (Spring.GetModOptions):
--   bench_units    — число юнитов (по умолчанию 200, 1..5000);
--   bench_duration — длительность в секундах (по умолчанию 30, 1..600);
--   bench_unit     — имя UnitDef (по умолчанию bench_unit);
--   bench_action   — "attack" (CMD.FIGHT, по умолчанию) или "move" (CMD.MOVE).
--
-- Важно: Spring.GetTimer/DiffTimers недоступны в synced LuaRules, поэтому
-- синхронный гаджет измеряет кадры (Spring.GetGameFrame) и шлёт события в
-- unsynced через SendToUnsynced; wall-clock/FPS/CSV пишет benchmark_unsynced.

function gadget:GetInfo()
	return {
		name = "Benchmark (Synced)",
		desc = "Спавн N юнитов, выдача приказов и кадровые метрики.",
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

local LOG_TAG = "[benchmark]"
local SPAWN_SPACING = 40
local SPAWN_COLS = 24
local STATUS_FRAMES = 300

local config = nil
local spawnedUnits = {}
local stats = {
	planned = 0,
	spawned = 0,
	failed = 0,
	startFrame = 0,
	durationFrames = 0,
	ordersFrame = nil,
	finished = false,
}

local function ToInt(value, default, minValue, maxValue)
	local n = tonumber(value)
	if not n then
		n = default
	end
	n = math.floor(n)
	if n < minValue then
		n = minValue
	end
	if maxValue and n > maxValue then
		n = maxValue
	end
	return n
end

local function ReadConfig()
	local opts = Spring.GetModOptions() or {}
	local planned = ToInt(opts.bench_units, 200, 1, 5000)
	local duration = ToInt(opts.bench_duration, 30, 1, 600)
	local unitName = type(opts.bench_unit) == "string" and opts.bench_unit ~= "" and opts.bench_unit or "bench_unit"
	if not UnitDefNames[unitName] then
		unitName = "bench_unit"
	end
	local action = type(opts.bench_action) == "string" and string.lower(opts.bench_action) or "attack"
	if action ~= "move" and action ~= "attack" then
		action = "attack"
	end
	if Game.maxUnits and planned > Game.maxUnits - 16 then
		planned = math.max(1, Game.maxUnits - 16)
	end
	return {
		planned = planned,
		durationFrames = duration * 30,
		unitName = unitName,
		action = action,
	}
end

local function GetTeams()
	local teams = {}
	local gaiaTeam = Spring.GetGaiaTeamID()
	for _, teamID in ipairs(Spring.GetTeamList()) do
		if teamID ~= gaiaTeam then
			teams[#teams + 1] = teamID
		end
	end
	table.sort(teams)
	return teams
end

local function GiveResources(teams)
	for _, teamID in ipairs(teams) do
		Spring.SetTeamResource(teamID, "ms", 100000)
		Spring.SetTeamResource(teamID, "m", 0)
		Spring.AddTeamResource(teamID, "m", 100000)
		Spring.SetTeamResource(teamID, "es", 100000)
		Spring.SetTeamResource(teamID, "e", 0)
		Spring.AddTeamResource(teamID, "e", 100000)
	end
end

local function SpawnUnits(teams)
	local unitName = config.unitName
	local mapW, mapZ = Game.mapSizeX, Game.mapSizeZ
	local perTeam = {}
	for i = 1, #teams do
		perTeam[i] = 0
	end

	for i = 0, config.planned - 1 do
		local teamIndex = (i % #teams) + 1
		local teamID = teams[teamIndex]
		local k = perTeam[teamIndex]
		perTeam[teamIndex] = k + 1
		local sx, _, sz = Spring.GetTeamStartPosition(teamID)
		if not sx or not sz then
			sx, sz = mapW * 0.5, mapZ * 0.5
		end
		local col = k % SPAWN_COLS
		local row = math.floor(k / SPAWN_COLS)
		local x = sx + (col - SPAWN_COLS * 0.5) * SPAWN_SPACING
		local z = sz + (row - 4) * SPAWN_SPACING
		x = math.max(64, math.min(mapW - 64, x))
		z = math.max(64, math.min(mapZ - 64, z))
		local y = Spring.GetGroundHeight(x, z) or 0

		local uid = Spring.CreateUnit(unitName, x, y, z, 0, teamID)
		if uid then
			spawnedUnits[#spawnedUnits + 1] = uid
			stats.spawned = stats.spawned + 1
		else
			stats.failed = stats.failed + 1
		end
	end
end

local function IssueOrders(teams)
	local action = config.action
	local enemyX, enemyZ = Game.mapSizeX * 0.5, Game.mapSizeZ * 0.5
	if #teams >= 2 then
		local ex, _, ez = Spring.GetTeamStartPosition(teams[2])
		if ex and ez then
			enemyX, enemyZ = ex, ez
		end
	end

	for i, unitID in ipairs(spawnedUnits) do
		if Spring.ValidUnitID(unitID) and not Spring.GetUnitIsDead(unitID) then
			if action == "attack" then
				local ty = Spring.GetGroundHeight(enemyX, enemyZ) or 0
				Spring.GiveOrderToUnit(unitID, CMD.FIGHT, { enemyX, ty, enemyZ }, {})
			else
				local tx = math.max(64, math.min(Game.mapSizeX - 64, enemyX + ((i % 8) - 4) * 48))
				local tz = math.max(64, math.min(Game.mapSizeZ - 64, enemyZ + ((i % 5) - 2) * 48))
				local ty = Spring.GetGroundHeight(tx, tz) or 0
				Spring.GiveOrderToUnit(unitID, CMD.MOVE, { tx, ty, tz }, {})
			end
		end
	end
end

local function CountAlive()
	local alive = 0
	for _, unitID in ipairs(spawnedUnits) do
		if Spring.ValidUnitID(unitID) and not Spring.GetUnitIsDead(unitID) then
			alive = alive + 1
		end
	end
	return alive
end

local function PublishState(state, alive)
	Spring.SetGameRulesParam("bench_state", state)
	Spring.SetGameRulesParam("bench_units_planned", stats.planned)
	Spring.SetGameRulesParam("bench_units_spawned", stats.spawned)
	Spring.SetGameRulesParam("bench_units_failed", stats.failed)
	Spring.SetGameRulesParam("bench_units_alive", alive or 0)
	Spring.SetGameRulesParam("bench_start_frame", stats.startFrame)
	Spring.SetGameRulesParam("bench_duration_frames", stats.durationFrames)
end

function gadget:Initialize()
	Spring.Echo(LOG_TAG, "synced gadget initialized")
end

function gadget:GameStart()
	config = ReadConfig()
	local frame = Spring.GetGameFrame() or 0
	stats = {
		planned = config.planned,
		spawned = 0,
		failed = 0,
		startFrame = frame,
		durationFrames = config.durationFrames,
		ordersFrame = nil,
		finished = false,
	}
	spawnedUnits = {}

	local teams = GetTeams()
	if #teams == 0 then
		Spring.Echo(LOG_TAG, "no teams to benchmark")
		return
	end

	Spring.Echo(string.format(
		"%s config units=%d duration_s=%d unit=%s action=%s map=%s teams=%d",
		LOG_TAG, config.planned, config.durationFrames / 30, config.unitName,
		config.action, tostring(Game.mapName), #teams))

	GiveResources(teams)
	SendToUnsynced("bench_start", config.planned, config.durationFrames / 30,
		config.unitName, config.action, frame)

	SpawnUnits(teams)
	SendToUnsynced("bench_spawned", stats.spawned, stats.failed, frame)
	PublishState("running", stats.spawned)

	Spring.Echo(string.format("%s spawn frame=%d spawned=%d failed=%d planned=%d",
		LOG_TAG, frame, stats.spawned, stats.failed, stats.planned))
end

function gadget:GameFrame(frame)
	if not config or stats.finished then
		return
	end

	if stats.ordersFrame == nil and frame >= stats.startFrame + 2 then
		stats.ordersFrame = frame
		IssueOrders(GetTeams())
		SendToUnsynced("bench_orders", frame, #spawnedUnits)
		Spring.Echo(string.format("%s orders issued frame=%d count=%d action=%s",
			LOG_TAG, frame, #spawnedUnits, config.action))
	end

	if frame % STATUS_FRAMES == 0 then
		local alive = CountAlive()
		PublishState("running", alive)
		Spring.Echo(string.format("%s status frame=%d alive=%d spawned=%d failed=%d",
			LOG_TAG, frame, alive, stats.spawned, stats.failed))
	end

	if frame >= stats.startFrame + stats.durationFrames then
		local alive = CountAlive()
		local elapsed = frame - stats.startFrame
		stats.finished = true
		PublishState("finished", alive)
		Spring.Echo(string.format(
			"%s finished frame=%d elapsed_frames=%d clamped_fps=%.1f alive=%d spawned=%d failed=%d",
			LOG_TAG, frame, elapsed, elapsed / (config.durationFrames / 30),
			alive, stats.spawned, stats.failed))
		SendToUnsynced("bench_end", alive, elapsed, stats.spawned, stats.failed)
	end
end

function gadget:Shutdown()
	Spring.Echo(LOG_TAG, "synced gadget shutdown")
end
