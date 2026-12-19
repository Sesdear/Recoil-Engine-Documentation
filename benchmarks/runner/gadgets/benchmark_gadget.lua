-- benchmark_gadget.lua
-- Шаблон нагрузочного/измерительного гаджета для Recoil Engine 2026.11.11.
-- Загружается и в synced, и в unsynced LuaRules (например, через стандартный
-- загрузчик basecontent LuaGadgets/gadgets.lua, если положить файл в
-- LuaRules/Gadgets/benchmark_gadget.lua в КОПИИ тестовой игры).
--
-- Статус: статически проверен синтаксис Lua 5.1; в движке НЕ запускался.
-- Требуется игровой архив с UnitDef, имя которого задано modoption bench_unit.
--
-- Modoptions (строки в [MODOPTIONS] start script):
--   bench_unit      (string)  имя UnitDef; обязательно
--   bench_count     (int)     число создаваемых юнитов, по умолчанию 50
--   bench_warmup    (int)     прогревочных sim-кадров до измерения, 90
--   bench_frames    (int)     длительность окна измерения в sim-кадрах, 300
--   bench_order     (string)  "none" (по умолчанию) или "move"
--   bench_spacing   (int)     шаг сетки в эльмах, по умолчанию 64
--   bench_retarget  (int)     как часто переназначать MOVE в кадрах, 150
--   bench_team      (int)     TeamID для CreateUnit, по умолчанию 0
--   bench_quit      (int)     1 = вызвать /quitforce после записи CSV, 0
--
-- Запись результата: benchmark_results.csv в writable data-dir (текущий CWD
-- движка), через io.open в unsynced-части. Если io недоступен, вывод идёт
-- только в infolog через Spring.Log.
-- ВАЖНО: сам замер выполняется в unsynced-коде; накладные расходы на
-- обработчики и таймеры влияют на цифры. Для точных замеров используйте
-- также встроенный профайлер / Tracy (см. docs/performance/profiling.md).

local isSynced = (SendToUnsynced ~= nil)

local function getOpt(name, default)
    local opts = Spring.GetModOptions and Spring.GetModOptions() or {}
    local v = opts[name]
    if v == nil or v == "" then
        return default
    end
    return v
end

local function toInt(v, default)
    local n = tonumber(v)
    if n == nil then return default end
    return math.floor(n)
end

local function log(msg)
    if Spring.Log then
        Spring.Log("Benchmark", LOG.NOTICE, tostring(msg))
    else
        Spring.Echo("[Benchmark] " .. tostring(msg))
    end
end

function gadget:GetInfo()
    return {
        name      = "BenchmarkGadget",
        desc      = "Synthetic statistic benchmark helper (template, not run in engine)",
        author    = "Recoil Engine Documentation",
        date      = "2026-12-19",
        license   = "GPL-2.0-or-later",
        layer     = 0,
        enabled   = true,
    }
end

----------------------------------------------------------------------------
-- Synced part: create units, issue orders, signal phases
----------------------------------------------------------------------------

local synced = {
    initialized = false,
    created = false,
    unitName = nil,
    count = 50,
    warmup = 90,
    frames = 300,
    order = "none",
    spacing = 64,
    retarget = 150,
    team = 0,
    quit = 0,
    unitIDs = {},
    startFrame = nil,
    measureStart = nil,
    measureEnd = nil,
    started = false,
    stopped = false,
    nextRetarget = 0,
    target = 0,
}

local function initSyncedOptions()
    if synced.initialized then return end
    synced.initialized = true
    synced.unitName = getOpt("bench_unit", "")
    synced.count     = math.max(0, toInt(getOpt("bench_count", "50"), 50))
    synced.warmup    = math.max(0, toInt(getOpt("bench_warmup", "90"), 90))
    synced.frames    = math.max(1, toInt(getOpt("bench_frames", "300"), 300))
    synced.order     = string.lower(getOpt("bench_order", "none"))
    synced.spacing   = math.max(8, toInt(getOpt("bench_spacing", "64"), 64))
    synced.retarget  = math.max(1, toInt(getOpt("bench_retarget", "150"), 150))
    synced.team      = toInt(getOpt("bench_team", "0"), 0)
    synced.quit      = toInt(getOpt("bench_quit", "0"), 0)

    log(string.format(
        "options unit=%s count=%d warmup=%d frames=%d order=%s spacing=%d team=%d",
        tostring(synced.unitName), synced.count, synced.warmup,
        synced.frames, synced.order, synced.spacing, synced.team))
end

local function createUnits(frame)
    if synced.created then return end
    synced.created = true

    if synced.unitName == "" then
        log("ERROR: modoption bench_unit is required (UnitDef name)")
        return
    end
    if synced.count <= 0 then
        log("ERROR: bench_count must be > 0")
        return
    end

    local mapX = Game.mapSizeX or 0
    local mapZ = Game.mapSizeZ or 0
    if mapX <= 0 or mapZ <= 0 then
        log("ERROR: mapSize is zero; map not loaded?")
        return
    end

    local cols = math.ceil(math.sqrt(synced.count))
    local spacing = synced.spacing
    local margin = spacing * 2
    local usableX = math.max(1, mapX - 2 * margin)
    local usableZ = math.max(1, mapZ - 2 * margin)

    local created = 0
    for i = 0, synced.count - 1 do
        local col = i % cols
        local row = math.floor(i / cols)
        local x = margin + ((col * spacing) % usableX)
        local z = margin + ((row * spacing) % usableZ)
        x = math.max(8, math.min(mapX - 8, x))
        z = math.max(8, math.min(mapZ - 8, z))
        local y = Spring.GetGroundHeight(x, z) or 0
        local unitID = Spring.CreateUnit(
            synced.unitName, x, y, z, 0, synced.team, false, false)
        if unitID then
            synced.unitIDs[#synced.unitIDs + 1] = unitID
            created = created + 1
        end
    end

    synced.startFrame = frame
    log(string.format("created %d/%d units of '%s' at frame %d",
        created, synced.count, tostring(synced.unitName), frame))

    if created == 0 then
        SendToUnsynced("bench_error", "no units created; check bench_unit/team/map")
    end
end

local function issueMoveOrder(frame)
    if synced.order ~= "move" or #synced.unitIDs == 0 then return end
    if frame < synced.nextRetarget then return end
    synced.nextRetarget = frame + synced.retarget

    local mapX = Game.mapSizeX or 0
    local mapZ = Game.mapSizeZ or 0
    local margin = math.max(64, synced.spacing * 2)
    local zTarget = margin
    if synced.target == 1 then
        zTarget = math.max(margin, mapZ - margin)
    end
    synced.target = 1 - synced.target

    local xTarget = math.max(margin, math.min(mapX - margin, mapX * 0.5))
    local yTarget = Spring.GetGroundHeight(xTarget, zTarget) or 0
    local ok = Spring.GiveOrderToUnitArray(
        synced.unitIDs, CMD.MOVE, {xTarget, yTarget, zTarget}, {})
    if not ok then
        log("WARNING: GiveOrderToUnitArray failed (packet too large?)")
    end
end

local function syncedGameFrame(frame)
    initSyncedOptions()

    if frame < 5 then return end
    if not synced.created then
        createUnits(frame)
        return
    end

    if not synced.started then
        if synced.measureStart == nil then
            synced.measureStart = frame + synced.warmup
            log(string.format("warmup until frame %d", synced.measureStart))
        end
        if frame >= synced.measureStart then
            synced.started = true
            synced.measureEnd = frame + synced.frames
            synced.nextRetarget = frame
            SendToUnsynced("bench_start", frame, #synced.unitIDs)
            log(string.format("measurement started at frame %d (end %d)",
                frame, synced.measureEnd))
        end
        return
    end

    if synced.started and not synced.stopped then
        issueMoveOrder(frame)
        if frame >= synced.measureEnd then
            synced.stopped = true
            SendToUnsynced("bench_stop", frame)
            log(string.format("measurement stopped at frame %d", frame))
        end
    end
end

----------------------------------------------------------------------------
-- Unsynced part: timers, CSV and infolog summary
----------------------------------------------------------------------------

local unsynced = {
    file = nil,
    fileName = "benchmark_results.csv",
    measuring = false,
    frameCount = 0,
    updateCount = 0,
    startFrame = 0,
    endFrame = 0,
    startTimer = nil,
    endTimer = nil,
    lastSimTimer = nil,
    lastUpdateTimer = nil,
    simSamples = {},
    updateSamples = {},
    unitCount = 0,
}

local function unsyncedInit()
    if unsynced.file ~= nil then return end
    if io and io.open then
        local f, err = io.open(unsynced.fileName, "w")
        if f then
            unsynced.file = f
            log("writing results to " .. unsynced.fileName)
        else
            log("WARNING: cannot open " .. unsynced.fileName .. ": " .. tostring(err))
        end
    else
        log("WARNING: io library unavailable; results only in infolog")
    end
end

local function elapsedMs(now, before)
    if Spring.DiffTimers then
        return Spring.DiffTimers(now, before, true, true)
    end
    return 0
end

local function stats(values)
    local n = #values
    if n == 0 then return 0, 0, 0, 0 end
    local sum, maxV = 0, 0
    for i = 1, n do
        local v = values[i]
        sum = sum + v
        if v > maxV then maxV = v end
    end
    local avg = sum / n
    local sorted = {}
    for i = 1, n do sorted[i] = values[i] end
    table.sort(sorted)
    local p95 = sorted[math.max(1, math.ceil(n * 0.95))]
    local minV = sorted[1]
    return avg, maxV, p95, minV
end

local function writeResults()
    local wallMs = 0
    if unsynced.startTimer and unsynced.endTimer then
        wallMs = elapsedMs(unsynced.endTimer, unsynced.startTimer)
    end
    local simAvg, simMax, simP95, simMin = stats(unsynced.simSamples)
    local upAvg, upMax, upP95, upMin = stats(unsynced.updateSamples)
    local framesMeasured = unsynced.frameCount
    local simFps = 0
    if wallMs > 0 then
        simFps = framesMeasured * 1000.0 / wallMs
    end

    local summary = string.format(
        "unit=%s unitsCreated=%d measuredSimFrames=%d measuredUpdateFrames=%d " ..
        "wallMs=%.3f simFrameAvgMs=%.4f simFrameMaxMs=%.4f simFrameP95Ms=%.4f " ..
        "simFps=%.2f updateAvgMs=%.4f updateMaxMs=%.4f updateP95Ms=%.4f " ..
        "effectiveDrawFps=%.2f",
        tostring(getOpt("bench_unit", "")), unsynced.unitCount,
        framesMeasured, unsynced.updateCount, wallMs,
        simAvg, simMax, simP95, simFps,
        upAvg, upMax, upP95,
        (wallMs > 0 and unsynced.updateCount * 1000.0 / wallMs or 0))

    log("RESULT " .. summary)

    local f = unsynced.file
    if f then
        f:write("# Recoil Engine benchmark (template)\n")
        f:write("# engine=" .. tostring(Engine.versionFull or Engine.version) .. "\n")
        f:write("# date=" .. tostring(os.date and os.date("!%Y-%m-%dT%H:%M:%SZ") or "unknown") .. "\n")
        f:write("# startFrame=" .. tostring(unsynced.startFrame) .. " endFrame=" .. tostring(unsynced.endFrame) .. "\n")
        f:write("# unit=" .. tostring(getOpt("bench_unit", "")) .. "\n")
        f:write("metric,value\n")
        f:write(string.format("units_created,%d\n", unsynced.unitCount))
        f:write(string.format("measured_sim_frames,%d\n", framesMeasured))
        f:write(string.format("measured_update_frames,%d\n", unsynced.updateCount))
        f:write(string.format("wall_ms,%.3f\n", wallMs))
        f:write(string.format("sim_frame_avg_ms,%.4f\n", simAvg))
        f:write(string.format("sim_frame_max_ms,%.4f\n", simMax))
        f:write(string.format("sim_frame_p95_ms,%.4f\n", simP95))
        f:write(string.format("sim_fps,%.2f\n", simFps))
        f:write(string.format("update_avg_ms,%.4f\n", upAvg))
        f:write(string.format("update_max_ms,%.4f\n", upMax))
        f:write(string.format("update_p95_ms,%.4f\n", upP95))
        f:write("\nframe,sim_delta_ms,update_delta_ms\n")
        local n = math.max(#unsynced.simSamples, #unsynced.updateSamples)
        for i = 1, n do
            f:write(string.format("%d,%.4f,%.4f\n",
                i,
                unsynced.simSamples[i] or 0,
                unsynced.updateSamples[i] or 0))
        end
        f:flush()
        f:close()
        unsynced.file = nil
    end

    if toInt(getOpt("bench_quit", "0"), 0) == 1 and Spring.SendCommands then
        Spring.SendCommands("quitforce")
    end
end

local function unsyncedGameFrame(frameNum)
    if not unsynced.measuring then return end
    unsynced.frameCount = unsynced.frameCount + 1
    local now = Spring.GetTimerMicros()
    if unsynced.lastSimTimer then
        unsynced.simSamples[#unsynced.simSamples + 1] =
            elapsedMs(now, unsynced.lastSimTimer)
    end
    unsynced.lastSimTimer = now
end

local function unsyncedUpdate(dt)
    if not unsynced.measuring then return end
    unsynced.updateCount = unsynced.updateCount + 1
    if not Spring.GetTimerMicros then return end
    local now = Spring.GetTimerMicros()
    if unsynced.lastUpdateTimer then
        unsynced.updateSamples[#unsynced.updateSamples + 1] =
            elapsedMs(now, unsynced.lastUpdateTimer)
    end
    unsynced.lastUpdateTimer = now
end

local function unsyncedRecvFromSynced(magic, a, b)
    if magic == "bench_start" then
        unsyncedInit()
        unsynced.startFrame = tonumber(a) or 0
        unsynced.unitCount = tonumber(b) or 0
        unsynced.frameCount = 0
        unsynced.updateCount = 0
        unsynced.simSamples = {}
        unsynced.updateSamples = {}
        unsynced.lastSimTimer = nil
        unsynced.lastUpdateTimer = nil
        unsynced.startTimer = Spring.GetTimerMicros()
        unsynced.measuring = true
    elseif magic == "bench_stop" then
        unsynced.endFrame = tonumber(a) or 0
        unsynced.endTimer = Spring.GetTimerMicros()
        unsynced.measuring = false
        writeResults()
    elseif magic == "bench_error" then
        log("ERROR from synced gadget: " .. tostring(a))
    end
end

----------------------------------------------------------------------------
-- Engine call-ins (shared by both environments)
----------------------------------------------------------------------------

function gadget:Initialize()
    if isSynced then
        initSyncedOptions()
    else
        unsyncedInit()
    end
end

function gadget:GameFrame(frameNum)
    if isSynced then
        syncedGameFrame(frameNum)
    else
        unsyncedGameFrame(frameNum)
    end
end

function gadget:Update(dt)
    if not isSynced then
        unsyncedUpdate(dt)
    end
end

function gadget:RecvFromSynced(magic, a, b)
    if not isSynced then
        unsyncedRecvFromSynced(magic, a, b)
    end
end

function gadget:Shutdown()
    if not isSynced and unsynced.file then
        unsynced.file:close()
        unsynced.file = nil
    end
end
