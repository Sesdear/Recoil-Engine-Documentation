-- calls-between-contexts.lua
-- Пример гаджета LuaRules для передачи данных:
-- synced LuaRules -> SendToUnsynced -> unsynced LuaRules -> Script.LuaUI -> LuaUI.
-- Разместить в LuaRules/Gadgets/ внутри game-архива.
-- На стороне LuaUI виджет должен зарегистрировать глобальную функцию OnUnitCount
-- через widgetHandler:RegisterGlobal("OnUnitCount", func) или обычной global-функцией.
-- Проверено статически (Lua 5.1 / LuaJIT); в движке не запускалось.

function gadget:GetInfo()
  return {
    name    = "Example Context Calls",
    desc    = "Demonstrates SendToUnsynced and Script.LuaUI calls",
    author  = "Recoil docs example",
    date    = "2026",
    license = "GPL v2 or later",
    layer   = 0,
    enabled = true,
  }
end

local IS_SYNCED = (SendToUnsynced ~= nil)
local count = 0

if IS_SYNCED then
  function gadget:UnitCreated(unitID, unitDefID, teamID)
    count = count + 1
    -- SendToUnsynced — глобальная функция synced LuaRules/LuaGaia.
    -- Допустимые типы аргументов: nil, boolean, number, string, table.
    SendToUnsynced("context_example_unit", {
      count = count,
      unitID = unitID,
      unitDefID = unitDefID,
      teamID = teamID,
    })
  end
else
  -- Вызывается движком в unsynced LuaRules через глобальный RecvFromSynced,
  -- который базовый gadgets.lua маршрутизирует в gadget:RecvFromSynced.
  function gadget:RecvFromSynced(tag, data)
    if tag ~= "context_example_unit" or type(data) ~= "table" then
      return
    end

    -- Script.LuaUI доступен в unsynced LuaRules; проверяем наличие функции.
    if Script.LuaUI and Script.LuaUI("OnUnitCount") then
      Script.LuaUI.OnUnitCount(data.count, data.unitID, data.unitDefID)
    end

    -- Альтернатива: сетевое сообщение виджетам (осторожно с правами/областью видимости).
    Spring.SendLuaUIMsg("context_example:" .. tostring(data.count))
  end
end
