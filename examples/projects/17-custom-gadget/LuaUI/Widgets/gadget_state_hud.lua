-- Виджет отображает состояние synced-гаджета. Получает данные:
--   1) напрямую из unsynced LuaRules через Script.LuaUI -> глобальная G17Update;
--   2) из RecvLuaMsg (SendLuaUIMsg из unsynced-гаджета);
--   3) fallback: читает публичные GameRulesParams g17_*.

function widget:GetInfo()
	return {
		name = "Gadget State HUD",
		desc = "Показывает счётчики UnitCreated/UnitDestroyed из synced-гаджета.",
		author = "Recoil Engine Documentation",
		date = "2026-12-19",
		license = "GPL-3.0-or-later",
		layer = 0,
		enabled = true,
	}
end

local stats = {
	units = 0,
	created = 0,
	destroyed = 0,
	frame = 0,
	reason = "ожидание",
	source = "rulesparams",
}

local function ApplyStats(units, created, destroyed, frame, reason, source)
	stats.units = tonumber(units) or stats.units
	stats.created = tonumber(created) or stats.created
	stats.destroyed = tonumber(destroyed) or stats.destroyed
	stats.frame = tonumber(frame) or stats.frame
	stats.reason = tostring(reason or stats.reason)
	stats.source = source
end

function G17Update(units, created, destroyed, frame, reason)
	ApplyStats(units, created, destroyed, frame, reason, "Script.LuaUI")
end

function widget:Initialize()
	if widgetHandler.RegisterGlobal then
		widgetHandler:RegisterGlobal("G17Update", G17Update)
	end
	Spring.Echo("[gadget-state] HUD widget initialized")
end

function widget:RecvLuaMsg(msg, playerID)
	if type(msg) ~= "string" or msg:sub(1, 10) ~= "g17_stats:" then
		return false
	end
	local units, created, destroyed, frame, reason =
		msg:match("^g17_stats:(%-?%d+):(%-?%d+):(%-?%d+):(%-?%d+):(.*)$")
	if units then
		ApplyStats(units, created, destroyed, frame, reason, "SendLuaUIMsg")
	end
	return false
end

function widget:DrawScreen(viewSizeX, viewSizeY)
	-- Fallback: публичные GameRulesParam доступны всегда.
	local units = Spring.GetGameRulesParam("g17_units")
	if type(units) == "number" then
		stats.units = units
		stats.created = Spring.GetGameRulesParam("g17_created") or stats.created
		stats.destroyed = Spring.GetGameRulesParam("g17_destroyed") or stats.destroyed
		stats.frame = Spring.GetGameRulesParam("g17_frame") or stats.frame
		stats.reason = tostring(Spring.GetGameRulesParam("g17_reason") or stats.reason)
		stats.source = "GameRulesParam"
	end

	local lines = {
		"Пользовательский Gadget — состояние",
		string.format("Юнитов сейчас: %d", stats.units),
		string.format("Создано (UnitCreated): %d", stats.created),
		string.format("Уничтожено (UnitDestroyed): %d", stats.destroyed),
		string.format("Последнее событие: %s (frame %d)", stats.reason, stats.frame),
		string.format("Источник данных: %s", stats.source),
		"Уничтожьте юнита командой /destroy или постройте нового.",
	}

	local x, y = 16, viewSizeY - 200
	gl.Color(0.03, 0.06, 0.04, 0.72)
	gl.Rect(x, y, x + 420, y + 184)
	gl.Color(0.45, 0.9, 0.55, 0.9)
	gl.Rect(x, y + 182, x + 420, y + 184)
	for i, line in ipairs(lines) do
		if i == 1 then
			gl.Color(0.7, 1.0, 0.75, 0.98)
		elseif i == #lines then
			gl.Color(0.65, 0.72, 0.68, 0.9)
		else
			gl.Color(0.92, 0.98, 0.93, 0.95)
		end
		gl.Text(line, x + 12, y + 166 - (i - 1) * 22, i == 1 and 15 or 13, "so")
	end
end

function widget:Shutdown()
	if widgetHandler.DeregisterGlobal then
		widgetHandler:DeregisterGlobal("G17Update")
	end
	Spring.Echo("[gadget-state] HUD widget shutdown")
end
