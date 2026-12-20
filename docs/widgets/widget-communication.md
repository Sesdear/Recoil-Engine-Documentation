# Обмен данными между виджетами

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (таблицы `WG`/`SG`, `widgetHandler`, `Script` call-outs, `SendLuaUIMsg`/`SendLuaRulesMsg`, `SYNCED` проверены по исходникам). Примеры не запускались (`PARTIAL`).

Страница объясняет, как виджеты `LuaUI` делят данные между собой и обмениваются сообщениями с гаджетами `LuaRules`, `LuaMenu` и другими клиентами: общие таблицы `WG`/`SG`, глобальные функции `RegisterGlobal`, ограниченный и полный `widgetHandler`, сетевые сообщения и RulesParams.

## Слой 1: общие таблицы `WG` и `SG`

| Механизм | Где доступен | Кто создаёт | Особенности |
|---|---|---|---|
| `WG` | все legacy-виджеты `LuaUI` | `cont/LuaUI/widgets.lua` (`widgetHandler.WG = {}`) | Обычная таблица Lua в одном Lua state `LuaUI`; в `LuaHandler` для совместимости rev1 `WG` = `handler.SG` |
| `SG` | rev2-аддоны `LuaHandler` (и rev1 через совместимость) | `LuaHandler/handler.lua` (`handler.SG = {}`) | Аналог `WG` в новом менеджере; имя `SG` (shared global) зафиксировано в коде |
| `GG` | гаджеты внутри одного Lua-окружения (`LuaRules` synced или `LuaRules` unsynced или `LuaGaia`) | `LuaGadgets/gadgets.lua` | **Разные таблицы** для synced и unsynced `LuaRules`; не путать с `WG` |

Используйте `WG`/`SG` как пространство имён, чтобы не затирать чужие данные:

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

Проверяйте существование таблицы: порядок `Initialize` определяется `layer`/порядком загрузки, и виджет с большим `layer` может инициализироваться позже. `WG` существует только внутри LuaUI; для связи с `LuaRules` используйте сообщения или RulesParams.

## Слой 2: публичные функции и `RegisterGlobal`

- Legacy `widget.widgetHandler:RegisterGlobal(name, value)` записывает глобал в `_G` LuaUI с защитой от перезаписи существующих глоболов и call-in'ов ([`widgets.lua#L553`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L553), [`widgets.lua#L1019`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1019)). `DeregisterGlobal`/`SetGlobal`/`RemoveWidgetGlobals` очищают или изменяют только «свои» имена; при удалении виджета его глобалы удаляются.
- В `LuaHandler` используется `addon.RegisterGlobal(name, value)` (rev2) или `handler:RegisterGlobal(owner, name, value)`; менеджер проверяет конфликт с именами call-in'ов (`engineCallIns`) и уже занятыми именами ([`addonRevisions.lua#L164`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/addonRevisions.lua#L164), [`handler.lua#L919`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L919)).
- Для связи с другими окружениями есть динамические вызовы `Script.LuaUI`, `Script.LuaRules`, `Script.LuaGaia`:
  - `Script.LuaUI.EventName(args)` доступен в unsynced-окружениях (`LuaRules/draw.lua`, `LuaGaia/draw.lua`, сам `LuaUI`);
  - `Script.LuaRules` и `Script.LuaGaia` доступны в synced/unsynced обработчиках `LuaRules`/`LuaGaia` и вызывают состояние той же синхронизации (из synced — synced, из unsynced — unsynced);
  - `Script.LuaMenu` и `Script.LuaIntro` не зарегистрированы; для меню используйте `Spring.SendLuaMenuMsg`, для LuaUI — `Spring.SendLuaUIMsg`/`RecvLuaMsg`;
  - возвращаемые значения передаются вызывающей стороне; при отсутствии обработчика/функции вызов не падает и не возвращает значений; проверить наличие функции можно через `Script.LuaUI("EventName")`.
- Передача данных **из synced-гаджета в LuaUI** напрямую через `Script.LuaUI` невозможна (в synced зарегистрированы только `Script.LuaGaia`/`Script.LuaRules`). Используйте цепочку synced → unsynced (`SendToUnsynced`) → `Script.LuaUI.*` или `Spring.SendLuaUIMsg` → `widget:RecvLuaMsg`, либо RulesParams.

## Слой 3: `widgetHandler` и «сырой» доступ

Legacy `widgets.lua` по умолчанию создаёт для виджета **ограниченную таблицу-обёртку** `widget.widgetHandler` с методами `RemoveWidget`, `GetViewSizes`, `GetHourTimer`, `IsMouseOwner`, `DisownMouse`, `UpdateCallIn`, `RemoveCallIn`, `AddAction`, `RemoveAction`, `AddSyncAction`, `RemoveSyncAction`, `AddLayoutCommand`, `RegisterGlobal`, `DeregisterGlobal`, `SetGlobal`, `ConfigLayoutHandler` ([`widgets.lua#L504`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L504)).

Если `GetInfo().handler = true`, то после исполнения файла `LoadWidget` заменяет `widget.widgetHandler` на настоящий `widgetHandler`, давая доступ к `widgetHandler.widgets`, `widgetHandler:FindWidget(name)`, `widgetHandler:EnableWidget(name)`, `widgetHandler:DisableWidget(name)` и т. д. ([`widgets.lua#L415`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L415)). Официальный пример такого виджета — `selector.lua` ([`selector.lua#L26`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/selector.lua#L26)).

В `LuaHandler` rev2 `addon.handler` и `addon[handler.name]` (`widgetHandler` по умолчанию) указывают на настоящий handler; rev1 получает ограниченную обёртку, а при `GetInfo().handler = true` — настоящий `handler` ([`addonRevisions.lua#L164`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/addonRevisions.lua#L164), [`handler.lua#L640`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L640)).

Поиск другого виджета без `handler=true` можно сделать через `WG`: опубликуйте в `WG` функцию/таблицу, либо используйте `Script.LuaUI`/события.

## Сеть: сообщения между окружениями и игроками

| API | Направление | Приёмник | Источник |
|---|---|---|---|
| `Spring.SendLuaUIMsg(message[, mode])` | из unsynced (LuaUI/LuaRules unsynced и т. п.) через сеть | `widget:RecvLuaMsg(msg, playerID)` у клиентов согласно `mode`: `""` — всем, `"a"`/`"allies"` — альянсу, `"s"`/`"specs"` — наблюдателям | [`LuaUnsyncedCtrl.cpp#L3834`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3834), [`LuaHandle.cpp#L2517`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2517) |
| `Spring.SendLuaRulesMsg(message)` | из LuaUI/LuaMenu/unsynced | `RecvLuaMsg(msg, playerID)` в **synced** `LuaRules` | [`LuaUnsyncedCtrl.cpp#L3878`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3878), [`LuaHandle.cpp#L2517`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2517) |
| `Spring.SendLuaGaiaMsg(message)` | из unsynced | `LuaGaia:RecvLuaMsg` | [`LuaUnsyncedCtrl.cpp#L3859`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3859) |
| `Spring.SendLuaMenuMsg(msg)` | из LuaUI/LuaMenu | `LuaMenu:RecvLuaMsg` локально | [`LuaUnsyncedCtrl.cpp#L3896`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3896) |
| `SendToUnsynced(...)` (глобальная в synced LuaRules/LuaGaia) | synced → unsynced того же split-обработчика | `RecvFromSynced(...)` | [`LuaHandleSynced.cpp#L494`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L494), [`LuaHandleSynced.cpp#L2035`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2035) |
| `RecvLuaMsg` в legacy виджете | от `SendLuaUIMsg`/`SendLuaRulesMsg` по сети | `widget:RecvLuaMsg(msg, playerID)`; `widgetHandler:RecvLuaMsg` вызывает все виджеты и возвращает `true`, если хотя бы один вернул `true` | [`widgets.lua#L2141`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L2141) |

**Важно о `SendToUnsynced` в LuaUI:** `widget["SendToUnsynced"] = Spring.SendToUnsynced` есть в `NewWidget` ([`widgets.lua#L492`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L492)), но `Spring.SendToUnsynced` регистрируется только в synced split-обработчиках (`CSyncedLuaHandle::Init`), а не в `LuaUI` ([`LuaUI.cpp#L100`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L100), [`LuaHandleSynced.cpp#L494`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L494)); в LuaUI это поле фактически `nil`.

Глобальный `RecvFromSynced` в legacy `LuaUI` вызывает `widgetHandler:RecvFromSynced`, пересылая данные в `RecvFromSyncedList` и `actionHandler:RecvFromSynced` ([`widgets.lua#L2152`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L2152)); но сам движок не вызывает его для synced-части `LuaRules`.

Рабочая цепочка: synced `LuaRules` → `SendToUnsynced` → unsynced `LuaRules` → `Script.LuaUI.<функция>` (например, `Script.LuaUI.RecvFromSynced(...)` в legacy-менеджере) или `Spring.SendLuaUIMsg` → `widget:RecvLuaMsg`. В `LuaHandler` надёжнее зарегистрировать свой глобальный обработчик (`widgetHandler:RegisterGlobal`) или читать RulesParams.

Пример сетевого взаимодействия и цепочки через `RecvLuaMsg`:

```lua
-- widget: отправить запрос в synced LuaRules и принять ответ из synced
function widget:Initialize()
    Spring.SendLuaRulesMsg("mymod:request_state")
end

function widget:RecvLuaMsg(msg, playerID)
    if msg:sub(1, 12) == "mymod:state:" then
        -- разбор ответа от peer/сервера
        return true
    end
    return false
end

function widget:RecvFromSynced(kind, payload)
    if kind == "mymod_updates" then
        WG.mymod = WG.mymod or {}
        WG.mymod.updates = payload
        return true
    end
    return false
end
```

`SendToUnsynced` копирует таблицы рекурсивно, отбрасывая функции/метатаблицы; на верхнем уровне допустимы только `nil`, boolean, number, string, table ([`LuaHandleSynced.cpp#L2022`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2022)). `widgetHandler:AddSyncAction` (legacy) позволяет зарегистрировать обработчик по первому строковому ключу `RecvFromSynced` ([`actions.lua#L252`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/actions.lua#L252)).

## Слой 4: `SYNCED` и RulesParams

- `SYNCED` — read-only прокси глобальной таблицы synced `_G` из unsynced `LuaRules`/`LuaGaia`; каждое обращение копирует значение, функции/метатаблицы не копируются, изменения не отражаются динамически ([`LuaSyncedTable.cpp#L79`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedTable.cpp#L79)).
  - В `LuaUI` `SYNCED` не зарегистрирован (это делает только `CUnsyncedLuaHandle` для split-обработчика — [`LuaHandleSynced.cpp#L120`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L120)); используйте `RecvFromSynced`/RulesParams.
- `Spring.SetGameRulesParam`/`GetGameRulesParam`, `Spring.SetUnitRulesParam`/`GetUnitRulesParam` (и Team/Player/Feature варианты) публикуют игровое состояние из synced в LuaUI с учётом `losAccess` — таблицы флагов, например `{ public = true }` (`allied`, `inlos`, `typed`, `inradar`; по умолчанию `private`) ([`LuaSyncedCtrl.cpp#L1536`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1536), [`LuaRulesParams.h#L14`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRulesParams.h#L14)).
  - Это предпочтительный способ передать в виджет игровые параметры (см. [../gadgets/communication.md](../gadgets/communication.md)).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `Script.LuaUI` равен `nil` | Вызов из synced-гаджета или другого окружения без `Script.LuaUI` | `Script.LuaUI` доступен только в unsynced; из synced используйте `SendToUnsynced` |
| `Script.LuaMenu` равен `nil` | Такого вызова нет в движке | Для LuaMenu используйте `Spring.SendLuaMenuMsg`; для LuaUI — `SendLuaUIMsg`/`RecvLuaMsg` |
| `Script.LuaUI("Event")` возвращает `false` | Функция не опубликована в `_G` LuaUI | Зарегистрируйте её через `widgetHandler:RegisterGlobal` или `addon.RegisterGlobal` |
| `widget.SendToUnsynced` равен `nil` | В `LuaUI` `Spring.SendToUnsynced` не зарегистрирован | Отправляйте данные в synced через `Spring.SendLuaRulesMsg`; synced→UI — через RulesParams/`SendLuaUIMsg` |
| `RecvLuaMsg` не вызывается | Виджет не определил `RecvLuaMsg` или сообщение ушло не в то окружение | Проверьте, что отправитель использует `SendLuaUIMsg` (в LuaUI), а виджет возвращает `true`; для `SendLuaRulesMsg` приёмник — synced `LuaRules` |
| `WG` не виден в другом менеджере/состоянии | `WG`/`SG` — таблицы LuaUI; synced и unsynced `GG` раздельны | Не используйте `WG` для связи с `LuaRules`; применяйте RulesParams/сообщения |
| `RegisterGlobal` возвращает `false` | Имя занято call-in'ом или другим аддоном | Используйте уникальный префикс модификации (`mymod_...`) |
| LuaUI не видит RulesParam | Параметр `private` (по умолчанию) | Передайте `{ public = true }` или подходящий `losAccess` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `widgetHandler.WG = {}` создаётся в `cont/LuaUI/widgets.lua`; `NewWidget` присваивает `widget.WG = self.WG`. `handler.SG = {}` создаётся в `LuaHandler/handler.lua`; rev2-аддон получает `addonEnv.SG = handler.SG`, rev1 — `addonEnv.SG = handler.SG` и `addonEnv.WG = handler.SG` ([`widgets.lua#L102`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L102), [`widgets.lua#L501`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L501), [`addonRevisions.lua#L181`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/addonRevisions.lua#L181), [`addonRevisions.lua#L133`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/addonRevisions.lua#L133)).
    - `LuaInterCall.cpp` создаёт `Script.LuaGaia`/`LuaRules` в synced-обработчиках, `LuaGaia`/`LuaRules`/`LuaUI` в unsynced-обработчиках и только `LuaUI` в самом `CLuaUI`; `XCall` копирует аргументы и возвращает результаты через `LuaUtils::CopyData` ([`LuaInterCall.cpp#L30`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInterCall.cpp#L30), [`LuaInterCall.cpp#L133`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInterCall.cpp#L133), [`LuaHandle.cpp#L302`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L302)).
    - `NewWidget` создаёт ограниченную обёртку `widget.widgetHandler`; при `GetInfo().handler` `LoadWidget` заменяет её на `self` (полный `widgetHandler`) ([`widgets.lua#L504`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L504), [`widgets.lua#L415`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L415)).
    - `RegisterGlobal` в legacy проверяет `_G[name]`, `self.globals[name]`, `CALLIN_MAP[name]` и возвращает `false` при конфликте; `RemoveWidgetGlobals` удаляет только записи своего владельца ([`widgets.lua#L1019`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1019), [`widgets.lua#L1051`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1051)).
    - `CLuaHandle::HandleLuaMsg` разбирает `LUA_HANDLE_ORDER_UI`: `mode == 0` — всем, `'s'` — наблюдателям, `'a'` — альянсу/спектаторам; для `LUA_HANDLE_ORDER_RULES` вызывает `luaRules->RecvLuaMsg`, что через `CSplitLuaHandle::RecvLuaMsg` идёт в synced-состояние ([`LuaHandle.cpp#L2517`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2517), [`LuaHandleSynced.h#L189`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.h#L189)).
    - `SendLuaMenuMsg` в C++ вызывает `luaMenu->RecvLuaMsg(msg, gu->myPlayerNum)` напрямую; `SendLuaGaiaMsg` уходит пакетом `LUA_HANDLE_ORDER_GAIA` ([`LuaUnsyncedCtrl.cpp#L3859`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3859), [`LuaUnsyncedCtrl.cpp#L3896`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3896)).
    - `LuaSyncedTable.cpp` реализует `SYNCED` как прокси с метатаблицей и ошибкой при записи; в `LuaUI`/`LuaMenu` он не добавляется ([`LuaSyncedTable.cpp#L92`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedTable.cpp#L92), [`LuaHandleSynced.cpp#L120`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L120)).
    - `widgets.lua` `UpdateCallIn` всегда экспортирует глобальный `RecvFromSynced` в legacy LuaUI, даже если ни один виджет его не определяет ([`widgets.lua#L798`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L798)).

??? info "Источники и проверка достоверности"
    - [`cont/LuaUI/widgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L102) — `WG`, обёртка `widgetHandler`, `RecvLuaMsg`/`RecvFromSynced` (`VERIFIED_SOURCE`).
    - [`cont/base/springcontent/LuaHandler/handler.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L106), [`addonRevisions.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/addonRevisions.lua#L133) — `SG` и обёртки (`VERIFIED_SOURCE`).
    - [`rts/Lua/LuaInterCall.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInterCall.cpp#L30), [`LuaUnsyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3834), [`LuaHandle.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2517) — сообщения и вызовы `Script.Lua*` (`VERIFIED_SOURCE`).
    - [`doc/site/content/docs/guides/wupget.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/wupget.md) — официальные рекомендации (`DOCUMENTED`).
    - Примеры не запускались (`PARTIAL`).

## Связанные материалы

- [Обзор Widgets](index.md) · [Жизненный цикл](lifecycle.md) · [События и ввод](events-and-input.md)
- [Synced и unsynced в LuaRules](../gadgets/synced-vs-unsynced.md) · [Обмен данными в Gadgets](../gadgets/communication.md)
- [Поваренная книга: synced → unsynced](../cookbook/send-synced-to-unsynced.md) · [Поваренная книга: чтение RulesParams](../cookbook/read-rules-params.md)
- [Проект 17-custom-gadget](../projects/17-custom-gadget.md) — обмен данными с UI тремя способами

## Следующий шаг

Изучите [производительность виджетов](performance.md) и [рисование](drawing.md), чтобы эффективно использовать полученные данные в интерфейсе.

<div class="lesson-nav" markdown>

[← События и ввод](events-and-input.md){ .md-button }

[Далее: Производительность →](performance.md){ .md-button .md-button--primary .lesson-next }

</div>
