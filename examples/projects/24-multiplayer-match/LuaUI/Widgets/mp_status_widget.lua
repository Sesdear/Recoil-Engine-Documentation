-- Unsynced-виджет: показывает публичный Lua-хэш synced-гаджета и движковый
-- sync checksum (Spring.GetPrevFrameSyncChecksum) и пишет их в infolog.
-- При сравнении логов клиентов значения frame/engine_sync/lua_hash должны
-- совпадать; расхождение свидетельствует о desync.

function widget:GetInfo()
	return {
		name = "MP Sync Status",
		desc = "Мониторинг sync checksum и Lua-хэша для multiplayer-теста.",
		author = "Recoil Engine Documentation",
		date = "2026-12-19",
		license = "GPL-3.0-or-later",
		layer = 0,
		enabled = true,
	}
end

local LOG_TAG = "[mp-test]"
local LOG_INTERVAL_FRAMES = 150

local lastLoggedFrame = -1
local cached = {
	frame = 0,
	luaHash = 0,
	units = 0,
	syncChecksum = "n/a",
	hasSyncChecksums = (Platform and Platform.hasSyncChecksums) and true or false,
}

local function ReadState()
	local frame = Spring.GetGameFrame() or 0
	cached.frame = frame
	cached.luaHash = Spring.GetGameRulesParam("mp_lua_hash") or 0
	cached.units = Spring.GetGameRulesParam("mp_units") or 0
	if Spring.GetPrevFrameSyncChecksum then
		cached.syncChecksum = Spring.GetPrevFrameSyncChecksum()
	end
end

function widget:Initialize()
	Spring.Echo("[mp-test] sync status widget initialized; hasSyncChecksums=" ..
		tostring(cached.hasSyncChecksums))
end

function widget:GameFrame(frame)
	if frame % LOG_INTERVAL_FRAMES ~= 0 or frame == lastLoggedFrame then
		return
	end
	lastLoggedFrame = frame
	ReadState()
	-- Лог в infolog.txt/stdout: сравните строки между клиентами.
	Spring.Echo(string.format("%s syncframe=%d engine_sync=%s lua_hash=%d units=%d",
		LOG_TAG, frame, tostring(cached.syncChecksum), cached.luaHash, cached.units))
end

function widget:DrawScreen(viewSizeX, viewSizeY)
	ReadState()
	local lines = {
		"Multiplayer Determinism Test",
		string.format("Frame: %d   Units: %d", cached.frame, math.floor(cached.units)),
		string.format("Lua hash (synced gadget): %d", math.floor(cached.luaHash)),
		string.format("Engine sync checksum: %s", tostring(cached.syncChecksum)),
		string.format("Platform.hasSyncChecksums: %s", tostring(cached.hasSyncChecksums)),
		"Сравните engine_sync и lua_hash на всех клиентах — они должны совпадать.",
	}
	local panelW, panelH = 560, 18 + #lines * 21
	local x, y = 16, viewSizeY - panelH - 16
	gl.Color(0.02, 0.06, 0.08, 0.78)
	gl.Rect(x, y, x + panelW, y + panelH)
	gl.Color(0.25, 0.8, 0.8, 0.9)
	gl.Rect(x, y + panelH - 2, x + panelW, y + panelH)
	for i, line in ipairs(lines) do
		gl.Color(i == 1 and 0.7 or 0.92, i == 1 and 0.95 or 0.96, i == 1 and 1.0 or 0.96, 0.95)
		gl.Text(line, x + 12, y + panelH - 18 - (i - 1) * 21, i == 1 and 15 or 13, "so")
	end
end

function widget:Shutdown()
	Spring.Echo("[mp-test] sync status widget shutdown")
end
