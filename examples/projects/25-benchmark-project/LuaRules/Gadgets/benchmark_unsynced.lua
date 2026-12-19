-- Unsynced-гаджет нагрузочного теста.
-- Принимает события synced-гаджета через RecvFromSynced, измеряет реальное
-- время через Spring.GetTimer/Spring.DiffTimers, логирует FPS/кадры в
-- infolog/stdout и (при доступности io) дописывает CSV-строку в
-- benchmark_results.csv в write-dir/рабочем каталоге.
-- Функции Spring.GetTimer/DiffTimers недоступны в synced LuaRules, поэтому
-- замеры реального времени вынесены сюда.

function gadget:GetInfo()
	return {
		name = "Benchmark (Unsynced)",
		desc = "Wall-clock таймеры, FPS-лог и CSV для нагрузочного теста.",
		author = "Recoil Engine Documentation",
		date = "2026-12-19",
		license = "GPL-3.0-or-later",
		layer = 0,
		enabled = true,
	}
end

if gadgetHandler:IsSyncedCode() then
	return false
end

local LOG_TAG = "[benchmark]"
local LOG_INTERVAL_FRAMES = 60
local CSV_FILE = "benchmark_results.csv"

local run = {
	active = false,
	finished = false,
	startTimer = nil,
	spawnTimer = nil,
	startFrame = 0,
	lastLogFrame = -1,
	config = {},
	spawned = 0,
	failed = 0,
}

local function AppendCsv(line)
	local ok, result = pcall(function()
		local f = io.open(CSV_FILE, "a")
		if not f then
			return false
		end
		f:write(line .. "\n")
		f:close()
		return true
	end)
	return ok and result
end

local function ElapsedMs(startTimer)
	if not startTimer then
		return 0
	end
	local now = Spring.GetTimer()
	if not now then
		return 0
	end
	return Spring.DiffTimers(now, startTimer, true) or 0
end

function gadget:Initialize()
	Spring.Echo(LOG_TAG, "unsynced benchmark logger initialized")
end

function gadget:RecvFromSynced(magic, ...)
	if magic == "bench_start" then
		local planned, duration, unitName, action, frame = ...
		run.active = true
		run.finished = false
		run.startFrame = tonumber(frame) or (Spring.GetGameFrame() or 0)
		run.startTimer = Spring.GetTimer()
		run.spawnTimer = nil
		run.spawned = 0
		run.failed = 0
		run.lastLogFrame = run.startFrame
		run.config = {
			planned = tonumber(planned) or 0,
			duration = tonumber(duration) or 0,
			unitName = tostring(unitName or "?"),
			action = tostring(action or "?"),
		}
		Spring.Echo(string.format(
			"%s unsynced start frame=%d planned=%d duration_s=%.0f unit=%s action=%s",
			LOG_TAG, run.startFrame, run.config.planned, run.config.duration,
			run.config.unitName, run.config.action))
		return true
	elseif magic == "bench_spawned" then
		local spawned, failed, frame = ...
		run.spawned = tonumber(spawned) or 0
		run.failed = tonumber(failed) or 0
		local spawnMs = ElapsedMs(run.startTimer)
		Spring.Echo(string.format(
			"%s spawn_done frame=%s spawned=%d failed=%d wall_ms=%.1f",
			LOG_TAG, tostring(frame), run.spawned, run.failed, spawnMs))
		return true
	elseif magic == "bench_orders" then
		local frame, count = ...
		Spring.Echo(string.format("%s orders_sent frame=%s count=%s wall_ms=%.1f",
			LOG_TAG, tostring(frame), tostring(count), ElapsedMs(run.startTimer)))
		return true
	elseif magic == "bench_end" then
		local alive, elapsedFrames, spawned, failed = ...
		local elapsedMs = ElapsedMs(run.startTimer)
		local wallSeconds = math.max(0.001, elapsedMs / 1000)
		local simFps = (tonumber(elapsedFrames) or 0) / wallSeconds
		local engineFps = Spring.GetFPS() or 0
		run.active = false
		run.finished = true

		local summary = string.format(
			"%s summary planned=%d spawned=%d failed=%d alive=%d elapsed_frames=%d wall_ms=%.1f avg_sim_fps=%.1f engine_fps=%d",
			LOG_TAG, run.config.planned or 0, tonumber(spawned) or run.spawned,
			tonumber(failed) or run.failed, tonumber(alive) or 0,
			tonumber(elapsedFrames) or 0, elapsedMs, simFps, engineFps)
		Spring.Echo(summary)
		Spring.Log(LOG_TAG, LOG.INFO, summary)

		local csvLine = string.format(
			"%.3f,%d,%d,%d,%d,%d,%.1f,%.2f,%d,%s,%s,%s",
			os.time(), run.config.planned or 0, tonumber(spawned) or 0,
			tonumber(failed) or 0, tonumber(alive) or 0,
			tonumber(elapsedFrames) or 0, elapsedMs, simFps, engineFps,
			run.config.unitName or "?", run.config.action or "?",
			tostring(Game and Game.mapName or "?"))
		local wrote = AppendCsv(csvLine)
		if wrote then
			Spring.Echo(LOG_TAG, "CSV строка добавлена в", CSV_FILE)
		else
			Spring.Echo(LOG_TAG, "CSV не записан (io недоступен); итог есть в infolog/stdout")
		end
		return true
	end
	return false
end

function gadget:Update()
	if not run.active or run.finished then
		return
	end
	local frame = Spring.GetGameFrame() or 0
	if frame == run.lastLogFrame or frame % LOG_INTERVAL_FRAMES ~= 0 then
		return
	end
	run.lastLogFrame = frame
	local elapsedMs = ElapsedMs(run.startTimer)
	local wallSeconds = math.max(0.001, elapsedMs / 1000)
	local fps = Spring.GetFPS() or 0
	local elapsedFrames = frame - run.startFrame
	Spring.Echo(string.format(
		"%s progress frame=%d elapsed_frames=%d wall_ms=%.1f engine_fps=%d avg_sim_fps=%.1f",
		LOG_TAG, frame, elapsedFrames, elapsedMs, fps, elapsedFrames / wallSeconds))
end

function gadget:Shutdown()
	Spring.Echo(LOG_TAG, "unsynced benchmark logger shutdown")
end
