# Обмен данными между виджетами

**Статус:** `VERIFIED_SOURCE` (таблицы `WG`/`SG`, `widgetHandler`, `Script` call-outs, `SendLuaUIMsg`/`SendLuaRulesMsg`, `SYNCED` проверены по исходникам). Примеры не запускались.

## Слой 1: общие таблицы `WG` и `SG`

| Механизм | Где доступен | Кто создаёт | Особенности |
|---|---|---|---|
| `WG` | все legacy-виджеты `LuaUI` | `cont/LuaUI/widgets.lua` (`widgetHandler.WG = {}`) | Обычная таблица Lua в одном Lua state `LuaUI`; в `LuaHandler` для совместимости rev1 `WG` = `handler.SG` ([`widgets.lua#L102`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L102), [`widgets.lua#L501`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L501), [`addonRevisions.lua#L181`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/addonRevisions.lua#L181)) |
| `SG` | rev2-аддоны `LuaHandler` (и rev1 через совместимость) | `LuaHandler/handler.lua` (`handler.SG = {}`) | Аналог `WG` в новом менеджере; имя `SG` (shared global) зафиксировано в коде ([`handler.lua#L106`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L106), [`addonRevisions.lua#L133`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/addonRevisions.lua#L133)) |
| `GG` | gadget'ы внутри одного Lua-окружения (`LuaRules` synced или `LuaRules` unsynced или `LuaGaia`) | `LuaGadgets/gadgets.lua` | **Разные таблицы** для synced и unsynced `LuaRules`; не путать с `WG` ([`gadgets.lua#L71`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L71), [`doc/site/content/docs/guides/wupget.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/wupget.md)) |

Используйте `WG` как пространство имён, чтобы не затирать чужие данные:

```lua
-- widget A (layer = -100, загружается раньше)
function widget:Initialize()
    WG.myMod = WG.myMod or {}
    WG.myMod.state = { enabled = true, count = 0 }
end

-- widget B (layer = 0)
function widget:Update(dt)
    local s = WG.myMod and WG.myMod.state
    if s then s.count = s.count + dt end
end
```

Проверяйте существование таблицы: порядок `Initialize` определяется `layer`/порядком загрузки, а виджет с большим `layer` может инициализироваться позже.

## Слой 2: публичные функции и `RegisterGlobal`

Legacy `widget.widgetHandler:RegisterGlobal(name, value)` записывает глобал в `_G` LuaUI с защитой от перезаписи существующих глобов и call-in'ов ([`widgets.lua#L553`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L553), [`widgets.lua#L1019`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1019)). `DeregisterGlobal`/`SetGlobal`/`RemoveWidgetGlobals` очищают или изменяют только «свои» имена; при удалении виджета его глобалы удаляются автоматически.

В `LuaHandler` аналогичный метод `addon.RegisterGlobal(name, value)` (rev2) / `handler:RegisterGlobal(owner, name, value)`; `handler` проверяет конфликт с `engineCallIns` и уже занятыми именами ([`addonRevisions.lua#L159`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/addonRevisions.lua#L159), [`handler.lua#L919`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L919)).

Для связи с другими окружениями `Script.LuaUI`, `Script.LuaRules`, `Script.LuaGaia`, `Script.LuaMenu` позволяют вызывать глобальные функции другого Lua-окружения (без возврата значений; проверка наличия функции через `Script.LuaUI("Name")`). Это описано в [`doc/site/content/docs/guides/wupget.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/wupget.md) (`DOCUMENTED`; конкретные ограничения вызовов зависят от окружения и прав доступа).

## Слой 3: `widgetHandler` и «сырой» доступ

Legacy `widgets.lua` по умолчанию создаёт для виджета **ограниченную таблицу-обёртку** `widget.widgetHandler` с методами `RemoveWidget`, `GetViewSizes`, `GetHourTimer`, `IsMouseOwner`, `DisownMouse`, `UpdateCallIn`, `RemoveCallIn`, `AddAction`, `RemoveAction`, `AddSyncAction`, `RemoveSyncAction`, `AddLayoutCommand`, `RegisterGlobal`, `DeregisterGlobal`, `SetGlobal`, `ConfigLayoutHandler` ([`widgets.lua#L504`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L504)).

Если `GetInfo().handler = true`, то после исполнения файла `LoadWidget` заменяет `widget.widgetHandler` на настоящий `widgetHandler`, давая доступ к `widgetHandler.widgets`, `widgetHandler:FindWidget(name)`, `widgetHandler:EnableWidget(name)`, `widgetHandler:DisableWidget(name)` и т. д. ([`widgets.lua#L415`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L415)). Официальный пример такого виджета — `selector.lua` ([`selector.lua#L26`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/selector.lua#L26)). В `LuaHandler` rev2 `addon.handler` и `addon[handler.name]` (`widgetHandler` по умолчанию) указывают на настоящий handler; rev1 получает ограниченную обёртку, а при `GetInfo().handler = true` — настоящий `handler` ([`addonRevisions.lua#L164`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/addonRevisions.lua#L164), [`handler.lua#L640`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L640)).

Поиск другого виджета без `handler=true` можно сделать через `WG`: опубликуйте в `WG` функцию/таблицу, либо используйте `Script.LuaUI`/события.

## Сеть: сообщения между окружениями и игроками

| API | Направление | Приёмник | Источник |
|---|---|---|---|
| `Spring.SendLuaUIMsg(message[, mode])` | из unsynced (LuaUI/LuaRules unsynced и т. п.) через сеть | `widget:RecvLuaMsg(msg, playerID)` у всех клиентов/альянса/наблюдателей согласно `mode` (`"a"/"allies"`, `"s"/"specs"`, пусто — всем) | [`LuaUnsyncedCtrl.cpp#L3834`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3834), [`LuaHandle.cpp#L2431`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2431) |
| `Spring.SendLuaRulesMsg(message)` | из LuaUI/LuaMenu | `Callins:RecvLuaMsg(msg, playerID)` в synced `LuaRules` (см. примечание в [../gadgets/communication.md](../gadgets/communication.md)) | [`LuaUnsyncedCtrl.cpp#L3878`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3878), [`LuaHandle.cpp#L2431`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2431) |
| `Spring.SendLuaGaiaMsg(message)` | из unsynced | `LuaGaia` `RecvLuaMsg` | [`LuaUnsyncedCtrl.cpp#L3859`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3859) |
| `Spring.SendLuaMenuMsg(msg)` | из LuaUI/LuaMenu | `LuaMenu:RecvLuaMsg` локально | [`LuaUnsyncedCtrl.cpp#L3896`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3896) |
| `SendToUnsynced(...)` (глобальная в synced LuaRules/LuaGaia) | synced → unsynced того же split-обработчика | `RecvFromSynced(...)` | [`LuaHandleSynced.cpp#L494`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L494), [`LuaHandleSynced.cpp#L2035`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2035) |
| `RecvLuaMsg` в legacy виджете | от `SendLuaUIMsg` | `widget:RecvLuaMsg(msg, playerID)` | [`widgets.lua#L2141`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L2141) |

Важно: `widget["SendToUnsynced"] = Spring.SendToUnsynced` есть в `NewWidget` ([`widgets.lua#L492`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L492)), но `Spring.SendToUnsynced` регистрируется только в synced split-обработчиках (`CSyncedLuaHandle::Init`), а не в `LuaUI` ([`LuaUI.cpp#L100`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L100), [`LuaHandleSynced.cpp#L494`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L494)); в LuaUI это поле фактически `nil`. Глобальный `RecvFromSynced` в legacy `LuaUI` вызывает `widgetHandler:RecvFromSynced`, пересылая данные в `RecvFromSyncedList` и `actionHandler:RecvFromSynced` ([`widgets.lua#L2152`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L2152)); но сам движок не вызывает его для synced-части `LuaRules`. Цепочка должна быть такой: synced `LuaRules` → `SendToUnsynced` → unsynced `LuaRules` → `Script.LuaUI.RecvFromSynced(...)` (работает в legacy-менеджере). В `LuaHandler` надёжнее читать состояние через `RulesParam` или зарегистрировать свой глобальный обработчик; подробнее — [../cookbook/send-synced-to-unsynced.md](../cookbook/send-synced-to-unsynced.md).

Пример сетевого взаимодействия:

```lua
-- widget: отправить запрос в synced LuaRules и принять ответ из synced
function widget:Initialize()
    Spring.SendLuaRulesMsg("mymod:request_state")
end

function widget:RecvLuaMsg(msg, playerID)
    if msg:sub(1, 17) == "mymod:state:" then
        -- разбор ответа от peer/сервера
        return true
    end
    return false
end

function widget:RecvFromSynced(kind, payload)
    if kind == "mymod_updates" then
        WG.mymod.updates = payload
        return true
    end
    return false
end
```

`SendToUnsynced` копирует таблицы рекурсивно, удаляя функции/метатаблицы; допустимы только `nil`, boolean, number, string, table ([`LuaHandleSynced.cpp#L2022`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2022)). `widgetHandler:AddSyncAction` (legacy) позволяет зарегистрировать обработчик по первому строковому ключу `RecvFromSynced` ([`actions.lua#L252`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/actions.lua#L252)).

## Слой 4: `SYNCED` и RulesParams

- `SYNCED` — read-only прокси глобальной таблицы synced `_G` из unsynced `LuaRules`/`LuaGaia`; каждое обращение копирует значение, функции/метатаблицы не копируются, изменения не отражаются динамически ([`LuaSyncedTable.cpp#L79`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedTable.cpp#L79)). В LuaUI `SYNCED` не зарегистрирован (это делает только `CUnsyncedLuaHandle` при включении `LuaSyncedTable` — см. [`LuaHandleSynced.cpp#L120`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L120)); используйте `RecvFromSynced`/RulesParams.
- `Spring.SetGameRulesParam`/`Spring.GetGameRulesParam`, `Spring.SetUnitRulesParam`/`Spring.GetUnitRulesParam` — публикация игрового состояния из synced в LuaUI с учётом `losAccess` — таблица флагов, например `{ public = true }` (также `allied`, `inlos`, `typed`, `inradar`; по умолчанию `private`) ([`LuaSyncedCtrl.cpp#L1536`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1536), [`LuaRulesParams.h#L14`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRulesParams.h#L14)). Это предпочтительный способ передать в виджет игровые параметры (см. [../gadgets/communication.md](../gadgets/communication.md)).

## Ссылки

- [../gadgets/communication.md](../gadgets/communication.md) · [../gadgets/synced-vs-unsynced.md](../gadgets/synced-vs-unsynced.md)
- [`doc/site/content/docs/guides/wupget.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/wupget.md) — официальная статья о коммуникации (`DOCUMENTED`)
