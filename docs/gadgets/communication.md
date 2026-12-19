# Обмен данными в Gadgets

**Статус:** `VERIFIED_SOURCE` (по `LuaGadgets/gadgets.lua`, `actions.lua`, `LuaHandleSynced.cpp`, `LuaHandle.cpp`, `LuaUnsyncedCtrl.cpp`). Примеры не запускались.

## Внутри одного Lua-состояния: `GG`

`gadget.GG` — обычная таблица, общая для всех гаджетов данного состояния (`LuaRules` synced **или** `LuaRules` unsynced **или** `LuaGaia`). Важно: synced и unsynced `LuaRules` — **разные** Lua state и разные таблицы `GG` ([`gadgets.lua#L71`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L71), [`gadgets.lua#L282`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L282), [`doc/site/content/docs/guides/wupget.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/wupget.md)).

```lua
-- gadget A (layer = -10, инициализируется раньше)
function gadget:Initialize()
    GG.economy = GG.economy or { incomeBonus = {} }
end

-- gadget B (layer = 0)
function gadget:TeamChanged(teamID)
    local eco = GG.economy
    if eco then eco.incomeBonus[teamID] = 0 end
end
```

Порядок вызова call-in'ов: низкий `layer` раньше высокого (см. [lifecycle.md](lifecycle.md)); используйте `layer` или ленивую инициализацию, чтобы не зависеть от порядка.

## Глобалы и `Script.Lua*`

- `gadget.gadgetHandler:RegisterGlobal(name, value)` (или `addon.RegisterGlobal` в `LuaHandler`) записывает глобал в `_G` данного окружения; `DeregisterGlobal`/`SetGlobal` управляют им; при удалении гаджета его глобалы удаляются ([`gadgets.lua#L757`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L757), [`gadgets.lua#L788`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L788)).
- `Script.LuaXYZ.EventName(args)` — вызов глобальной функции в другом окружении того же типа/syncedness (например, unsynced LuaRules может вызвать `Script.LuaUI.SomeEvent(...)`, synced LuaRules — `Script.LuaGaia`/`Script.LuaRules`); возвращаемые значения не передаются, вызов безопасен при отсутствии функции ([`doc/site/content/docs/guides/wupget.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/wupget.md), [`LuaInterCall.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInterCall.cpp)).
- Для синхронизации с LuaUI из synced используется цепочка synced → unsynced (`SendToUnsynced`) → `Script.LuaUI.*` или RulesParams; напрямую synced не может вызвать `Script.LuaUI`.

## Synced → unsynced: `SendToUnsynced` / `RecvFromSynced`

- `SendToUnsynced(...)` — глобальная функция synced-состояния `LuaRules`/`LuaGaia`; передаёт аргументы в `RecvFromSynced(...)` соответствующего unsynced-состояния в том же процессе ([`LuaHandleSynced.cpp#L494`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L494), [`LuaHandleSynced.cpp#L2035`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2035)).
- Поддерживаются только `nil`, boolean, number, string, table; таблицы копируются рекурсивно без функций/метатаблиц ([`LuaHandleSynced.cpp#L2022`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2022)).
- В базовом `gadgets.lua` `gadgetHandler:RecvFromSynced` сначала пробует `actionHandler:RecvFromSynced` (`AddSyncAction` в unsynced), затем перебирает `RecvFromSyncedList` ([`gadgets.lua#L912`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L912)).

```lua
-- synced gadget
local function NotifyUnsynced(kind, payload)
    SendToUnsynced("mymod:" .. kind, payload)
end

-- unsynced gadget: через AddSyncAction
function gadget:Initialize()
    if gadgetHandler:IsSyncedCode() then return false end
    gadgetHandler:AddSyncAction("mymod:score", function(kind, teamID, score)
        GG.lastScore = { team = teamID, value = score }
        return true
    end, "team score update")
end
```

## Unsynced → synced: `SendLuaRulesMsg` и чат

| Канал | Кто отправляет | Кто принимает | Источник |
|---|---|---|---|
| `Spring.SendLuaRulesMsg(msg)` | LuaUI, LuaMenu, unsynced | `Callins:RecvLuaMsg(msg, playerID)` в `LuaRules` (synced и unsynced; у `CSplitLuaHandle::RecvLuaMsg` — только synced! см. ниже) | [`LuaUnsyncedCtrl.cpp#L3878`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3878), [`LuaHandleSynced.h#L190`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.h#L190) |
| `Spring.SendLuaUIMsg(msg[, mode])` | unsynced | `widget:RecvLuaMsg` / `gadget:RecvLuaMsg` (в LuaUI); `mode`: `""`, `"a"`/`"allies"`, `"s"`/`"specs"` | [`LuaUnsyncedCtrl.cpp#L3834`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3834) |
| `/luarules <text>` | игрок в чате (в MP — через сеть) | `GotChatMsg(text, playerID)` в synced и unsynced `LuaRules` | [`LuaHandle.cpp#L630`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L630), [`LuaHandleSynced.h#L186`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.h#L186) |
| `Script.AddActionFallback` | synced-команда через `/cmd` | `GotChatMsg` | [`LuaHandleSynced.cpp#L2064`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2064) |

Примечание `VERIFIED_SOURCE`: `CSplitLuaHandle::RecvLuaMsg` реализован как `syncedLuaHandle.RecvLuaMsg(...)` ([`LuaHandleSynced.h#L189`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.h#L189)) — то есть сообщение `SendLuaRulesMsg` доставляется в **synced** `LuaRules` (а не в unsynced `draw.lua`), несмотря на комментарий-документацию `Callins:RecvLuaMsg` про «LuaRules и LuaUI». Проверяйте получателя по этому коду.

Пример команды из LuaUI в synced:

```lua
-- widget LuaUI
Spring.SendLuaRulesMsg("mymod:buy 42")

-- synced gadget LuaRules
function gadget:RecvLuaMsg(msg, playerID)
    local cmd, arg = msg:match("^mymod:buy%s+(%d+)$")
    if not arg then return false end
    local unitID = tonumber(arg)
    if unitID and Spring.ValidUnitID(unitID) then
        local health, maxHealth = Spring.GetUnitHealth(unitID)
        if health and maxHealth then
            Spring.SetUnitHealth(unitID, math.min(maxHealth, health + 100))
        end
        return true
    end
    return false
end
```

## RulesParams — рекомендуемый канал для игровых данных

Synced-гаджет публикует состояние, LuaUI/unsynced читают его с учётом видимости ([`LuaSyncedCtrl.cpp#L1536`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1536), [`LuaRulesParams.h#L14`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRulesParams.h#L14)):

```lua
-- synced gadget
function gadget:GameStart()
    Spring.SetGameRulesParam("mymod_phase", "build")
end

function gadget:UnitCreated(unitID, unitDefID, teamID)
    Spring.SetUnitRulesParam(unitID, "mymod_level", 1, { public = true })
end

-- LuaUI widget
function widget:DrawScreen()
    local phase = Spring.GetGameRulesParam("mymod_phase")
    local sel = Spring.GetSelectedUnits()
    if sel[1] then
        local lvl = Spring.GetUnitRulesParam(sel[1], "mymod_level")
        -- ...
    end
end
```

`losAccess`: таблица с флагами `{ allied = true }`, `{ inlos = true }`, `{ typed = true }`, `{ inradar = true }`, `{ public = true }` (по умолчанию `private`); для юнитов LuaUI видит параметр только при выполнении соответствующего условия ([`LuaSyncedCtrl.cpp#L1585`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1585), [`LuaSyncedRead.cpp#L1088`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1088)).

## `SYNCED` proxy

В `LuaRules/draw.lua` (unsynced) можно читать synced-глобалы через `SYNCED` ([`LuaSyncedTable.cpp#L73`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedTable.cpp#L73)):
- только чтение; запись вызывает ошибку `Attempt to write to SYNCED table`;
- копируются только базовые типы и таблицы, функции/метатаблицы недоступны;
- копия создаётся при каждом обращении, поэтому не используйте в горячих циклах и помните, что изменения synced-таблицы не отразятся на уже полученной копии.

Для `LuaUI` `SYNCED` отсутствует; используйте RulesParams или `RecvFromSynced` (через synced→unsynced→`Script.LuaUI`).

## Ссылки

- [synced-vs-unsynced.md](synced-vs-unsynced.md)
- [../widgets/widget-communication.md](../widgets/widget-communication.md)
- [`doc/site/content/docs/guides/wupget.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/wupget.md) — официальные рекомендации (`DOCUMENTED`)
