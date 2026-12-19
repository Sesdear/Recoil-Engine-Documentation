-- Synced-гаджет проекта 01-hello-world.
-- Обработчик basecontent (LuaGadgets/gadgets.lua) вызывает GetInfo(),
-- Initialize(), GameStart(), GameFrame() и Shutdown().
-- Гаджет только для synced-части LuaRules: в unsynced он тихо не грузится.

function gadget:GetInfo()
	return {
		name    = "Hello World",
		desc    = "Печатает Hello World при старте и периодически — номер кадра.",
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

local LOG_TAG = "[01-hello-world]"
local STATUS_INTERVAL_FRAMES = 30 * 5 -- каждые 5 секунд симуляции (30 FPS)
local framesSeen = 0

function gadget:Initialize()
	Spring.Echo(LOG_TAG, "synced gadget initialized")
end

function gadget:GameStart()
	local teams = Spring.GetTeamList()
	Spring.Echo(LOG_TAG, "Hello World! GameStart; teams:", #teams, "units:", #Spring.GetAllUnits())
end

function gadget:GameFrame(frame)
	framesSeen = framesSeen + 1

	if frame % STATUS_INTERVAL_FRAMES ~= 0 then
		return
	end

	Spring.Echo(string.format(
		"%s frame=%d time=%.1fs frames_seen=%d units=%d",
		LOG_TAG, frame, Spring.GetGameSeconds() or 0, framesSeen, #Spring.GetAllUnits()
	))
end

function gadget:Shutdown()
	Spring.Echo(LOG_TAG, "synced gadget shutdown")
end
