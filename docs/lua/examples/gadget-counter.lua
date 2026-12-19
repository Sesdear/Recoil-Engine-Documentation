-- gadget-counter.lua
-- Пример synced/unsynced гаджета для LuaRules (базовый gadget handler).
-- Разместить в LuaRules/Gadgets/ внутри game-архива.
-- Проверено статически (Lua 5.1 / LuaJIT); в движке не запускалось.

function gadget:GetInfo()
  return {
    name    = "Example Unit Counter",
    desc    = "Counts UnitCreated in synced code and logs it via unsynced",
    author  = "Recoil docs example",
    date    = "2026",
    license = "GPL v2 or later",
    layer   = 0,
    enabled = true,
  }
end

local count = 0

if gadgetHandler:IsSyncedCode() then
  function gadget:UnitCreated(unitID, unitDefID, teamID)
    count = count + 1
    SendToUnsynced("example_unit_count", count, unitID, unitDefID, teamID)
  end

  function gadget:GameFrame(frame)
    if frame % 300 == 0 and count > 0 then
      SendToUnsynced("example_unit_count", count, nil, nil, nil)
    end
  end
else
  local lastLogged = -1

  function gadget:RecvFromSynced(tag, value, unitID, unitDefID, teamID)
    if tag ~= "example_unit_count" then
      return
    end
    if value ~= lastLogged then
      lastLogged = value
      Spring.Log("example", LOG.INFO, "created units:", value,
                 "lastUnit:", tostring(unitID),
                 "unitDef:", tostring(unitDefID),
                 "team:", tostring(teamID))
    end
  end
end
