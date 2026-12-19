-- Unsynced-гаджет: принимает RecvFromSynced от synced-гаджета и передаёт
-- состояние в LuaUI через Script.LuaUI (глобальная функция виджета) и
-- SendLuaUIMsg -> widget:RecvLuaMsg.

function gadget:GetInfo()
	return {
		name = "State Relay (Unsynced)",
		desc = "Ретранслирует RecvFromSynced в LuaUI.",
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

local LOG_TAG = "[gadget-state]"

function gadget:Initialize()
	Spring.Echo(LOG_TAG, "unsynced relay initialized")
end

function gadget:RecvFromSynced(magic, units, created, destroyed, frame, reason)
	if magic ~= "g17_stats" then
		return false
	end

	if Script.LuaUI("G17Update") then
		Script.LuaUI.G17Update(units, created, destroyed, frame, reason)
	end

	Spring.SendLuaUIMsg(string.format("g17_stats:%d:%d:%d:%d:%s",
		tonumber(units) or 0, tonumber(created) or 0,
		tonumber(destroyed) or 0, tonumber(frame) or 0, tostring(reason or "")))
	return true
end

function gadget:Shutdown()
	Spring.Echo(LOG_TAG, "unsynced relay shutdown")
end
