-- Пример synced-гаджета для минимального шаблона.
-- Обработчик basecontent вызывает gadget:GetInfo(), а затем
-- gadget:Initialize() и call-ins вроде GameFrame/GameStart.
-- Поле описания в обработчике называется `desc` (не `description`):
-- см. cont/base/springcontent/LuaGadgets/gadgets.lua, FinalizeGadget.

function gadget:GetInfo()
	return {
		name    = "Hello World",
		desc    = "Печатает сообщения о старте и раз в 10 секунд — число юнитов.",
		author  = "Recoil Engine Documentation",
		date    = "2026-12-19",
		license = "GPL-3.0-or-later",
		layer   = 0,
		enabled = true,
	}
end

-- Гаджет нужен только в synced-окружении LuaRules.
-- Возврат false означает «тихо не загружать» этот экземпляр (см. gadgets.lua).
if not gadgetHandler:IsSyncedCode() then
	return false
end

local LOG_INTERVAL_FRAMES = 30 * 10 -- 30 симуляционных кадров в секунду

function gadget:Initialize()
	Spring.Echo("[minimal-game] synced gadget initialized")
end

function gadget:GameStart()
	local teams = Spring.GetTeamList()
	Spring.Echo("[minimal-game] GameStart, teams:", #teams, "units:", #Spring.GetAllUnits())
end

function gadget:GameFrame(frame)
	if frame % LOG_INTERVAL_FRAMES ~= 0 then
		return
	end

	local unitCount = #Spring.GetAllUnits()
	Spring.Echo(string.format(
		"[minimal-game] frame=%d time=%.1fs units=%d",
		frame, Spring.GetGameSeconds(), unitCount
	))
end

function gadget:Shutdown()
	Spring.Echo("[minimal-game] synced gadget shutdown")
end
