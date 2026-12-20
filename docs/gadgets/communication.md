# Обмен данными в Gadgets

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (по `LuaGadgets/gadgets.lua`, `actions.lua`, `LuaInterCall.cpp`, `LuaHandleSynced.cpp`, `LuaHandle.cpp`, `LuaUnsyncedCtrl.cpp`). Примеры не запускались (`PARTIAL`).

Страница о том, как гаджеты `LuaRules` обмениваются данными: через общую таблицу `GG`, глобальные функции `Script.Lua*`, `SendToUnsynced`/`RecvFromSynced`, сообщения `SendLuaRulesMsg`/`SendLuaUIMsg` и RulesParams. Для синхронизации игрового состояния с интерфейсом используйте тот же канал, что и для виджетов.

## Внутри одного Lua-состояния: `GG`

`gadget.GG` — обычная таблица, общая для всех гаджетов **одного** состояния (`LuaRules` synced **или** `LuaRules` unsynced **или** `LuaGaia`). Synced и unsynced `LuaRules` — разные Lua state и разные таблицы `GG`.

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

Порядок вызова call-in'ов: низкий `layer` раньше высокого. Используйте `layer` или ленивую инициализацию (`GG.x = GG.x or {}`), чтобы не зависеть от порядка загрузки.

## Глобалы и вызовы `Script.Lua*`

- `gadgetHandler:RegisterGlobal(name, value)` (или `addon.RegisterGlobal` в `LuaHandler`) записывает глобал в `_G` данного окружения; `DeregisterGlobal`/`SetGlobal` управляют им, а при удалении гаджета его глобалы снимаются.
- `Script.LuaXYZ.EventName(args)` — вызов глобальной функции в другом Lua-окружении. Доступны `Script.LuaUI` (в unsynced-окружениях), `Script.LuaRules` и `Script.LuaGaia`; для `LuaRules`/`LuaGaia` вызов из synced попадает в synced-состояние, из unsynced — в unsynced-состояние того же обработчика. `Script.LuaMenu` и `Script.LuaIntro` не зарегистрированы.
- Возвращаемые значения **передаются** вызывающей стороне; если целевое окружение или функция отсутствует, вызов просто не вернёт значений (без ошибки). Проверить наличие функции можно через `Script.LuaUI("EventName")`.
- Для отправки данных из synced в LuaUI напрямую `Script.LuaUI` недоступен: в synced-состоянии зарегистрированы только `Script.LuaGaia`/`Script.LuaRules`. Используйте цепочку synced → unsynced (`SendToUnsynced`) → `Script.LuaUI.*`, `SendLuaUIMsg` или RulesParams.

## Synced → unsynced: `SendToUnsynced` и `RecvFromSynced`

- `SendToUnsynced(...)` — глобальная функция synced-состояния `LuaRules`/`LuaGaia`; передаёт аргументы в `RecvFromSynced(...)` соответствующего unsynced-состояния в том же процессе (не по сети).
- Поддерживаются только `nil`, boolean, number, string, table; таблицы копируются рекурсивно без функций и метатаблиц; неподдерживаемый тип на верхнем уровне вызывает ошибку.
- В базовом `gadgets.lua` `gadgetHandler:RecvFromSynced` сначала пробует `actionHandler:RecvFromSynced` (обработчики `AddSyncAction`), затем перебирает `RecvFromSyncedList`.

```lua
-- LuaRules/Gadgets/score_sync.lua (один файл для synced и unsynced)
if gadgetHandler:IsSyncedCode() then
    local function NotifyUnsynced(kind, payload)
        SendToUnsynced("mymod:" .. kind, payload)
    end

    function gadget:GameFrame(frame)
        if frame % 30 == 0 then
            NotifyUnsynced("score", { frame = frame, units = #Spring.GetAllUnits() })
        end
    end
else
    function gadget:Initialize()
        gadgetHandler:AddSyncAction("mymod:score", function(kind, payload)
            GG.lastScore = payload
            Spring.Echo("unsynced score at frame", payload.frame, "units", payload.units)
            return true
        end, "обновление счёта для unsynced")
    end
end
```

- В `AddSyncAction` первый аргумент сообщения должен быть строкой (`kind`); функция получает `(kind, ...)` и возвращает `true`, чтобы остановить обработку.
- Если нужен обычный `RecvFromSynced(...)`, определите его в unsynced-коде и разбирайте первый аргумент вручную.

## Unsynced → synced: `SendLuaRulesMsg`, `SendLuaUIMsg` и чат

| Канал | Кто отправляет | Кто принимает | Источник |
|---|---|---|---|
| `Spring.SendLuaRulesMsg(msg)` | LuaUI, LuaMenu, unsynced | `RecvLuaMsg(msg, playerID)` в **synced** `LuaRules` (через сеть) | [`LuaUnsyncedCtrl.cpp#L3878`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3878), [`LuaHandleSynced.h#L190`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.h#L190) |
| `Spring.SendLuaUIMsg(msg[, mode])` | unsynced | `widget:RecvLuaMsg` / `gadget:RecvLuaMsg` в LuaUI; `mode`: `""`, `"a"`/`"allies"`, `"s"`/`"specs"` | [`LuaUnsyncedCtrl.cpp#L3834`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3834) |
| `/luarules <text>` | игрок в чате (в MP — через сеть) | `GotChatMsg(text, playerID)` в synced и unsynced `LuaRules` | [`LuaHandle.cpp#L630`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L630), [`LuaHandleSynced.h#L186`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.h#L186) |
| `Script.AddActionFallback` | synced-команда через `/cmd` | `GotChatMsg` | [`LuaHandleSynced.cpp#L2064`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2064) |

**Важный нюанс `SendLuaRulesMsg` (`VERIFIED_SOURCE`):** `CSplitLuaHandle::RecvLuaMsg` реализован как `syncedLuaHandle.RecvLuaMsg(...)` ([`LuaHandleSynced.h#L189`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.h#L189)). Поэтому `Spring.SendLuaRulesMsg` доставляется в **synced** `LuaRules`, а не в unsynced `draw.lua`, несмотря на комментарий-документацию `Callins:RecvLuaMsg` про «LuaRules и LuaUI». Проверяйте получателя по этому коду.

Пример команды из LuaUI в synced-гаджет:

```lua
-- widget LuaUI
Spring.SendLuaRulesMsg("mymod:buy 42")

-- synced gadget LuaRules
function gadget:RecvLuaMsg(msg, playerID)
    local arg = msg:match("^mymod:buy%s+(%d+)$")
    if not arg then
        return false
    end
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

Synced-гаджет публикует состояние, а LuaUI/unsynced читают его с учётом видимости. Подробная таблица API и флагов `losAccess` — в [synced-vs-unsynced.md](synced-vs-unsynced.md#rulesparams).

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

`losAccess`: таблица с флагами `{ allied = true }`, `{ inlos = true }`, `{ typed = true }`, `{ inradar = true }`, `{ public = true }` (по умолчанию `private`); для юнитов LuaUI видит параметр только при выполнении соответствующего условия. C++ разбирает именно таблицу, а не строку.

## `SYNCED` proxy

В `LuaRules/draw.lua` (unsynced) можно читать synced-глобалы через `SYNCED`:

```lua
-- synced: _G.inventory = { metal = 100 }
-- unsynced (draw.lua):
local inv = SYNCED.inventory -- копия таблицы на момент чтения
```

- только чтение; запись вызывает ошибку `Attempt to write to SYNCED table`;
- копируются только базовые типы и таблицы, функции/метатаблицы недоступны;
- копия создаётся при каждом обращении, поэтому не используйте `SYNCED` в горячих циклах и помните, что изменения synced-таблицы не отразятся на уже полученной копии.

Для `LuaUI` `SYNCED` отсутствует; используйте RulesParams или цепочку `SendToUnsynced` → unsynced `LuaRules` → `Script.LuaUI.*`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Данные в `GG` не видны другому гаджету | Гаджеты в разных состояниях synced/unsynced или разные окружения | Synced и unsynced `GG` — разные таблицы; передавайте данные через `SendToUnsynced`/RulesParams |
| `Script.LuaUI` равен `nil` в synced-гаджете | `Script.LuaUI` зарегистрирован только в unsynced-окружениях | Сначала отправьте данные через `SendToUnsynced` в unsynced-часть, оттуда вызывайте `Script.LuaUI.*` |
| `Script.LuaUI(event)` возвращает `false` | Функция с таким именем не зарегистрирована в LuaUI | Опубликуйте глобал через `widgetHandler:RegisterGlobal("Event", fn)` или проверьте имя |
| `SendLuaRulesMsg` не доходит до `draw.lua` | Сообщение доставляется в synced-состояние (`syncedLuaHandle.RecvLuaMsg`) | Обрабатывайте `RecvLuaMsg` в synced-гаджете; для unsynced используйте пути через LuaUI или `GotChatMsg` |
| `SendLuaUIMsg` не доходит до виджета | Неверный `mode` (для `"s"` нужен режим наблюдателя, для `"a"` — альянс) или виджет не определил `RecvLuaMsg` | Проверьте `mode` и `:RecvLuaMsg`; ошибки `Unknown SendLuaUIMsg() mode` нет при пустом `""` |
| `SendToUnsynced` не вызывает обработчик | Первый аргумент не строка или `AddSyncAction` зарегистрирован не в том состоянии | Убедитесь, что `AddSyncAction` вызван в unsynced (`not gadgetHandler:IsSyncedCode()`) и первый аргумент — строка |
| `SYNCED` не обновляется | Каждое чтение создаёт копию | Читайте по событию и кэшируйте; не используйте `SYNCED` каждый кадр |
| LuaUI не видит RulesParam | Параметр `private` или нет доступа по LOS/радару | Передайте `{ public = true }` или подходящий флаг в `losAccess` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `gadgets.lua` создаёт `GG = {}` в `gadgetHandler`, а `NewGadget` присваивает `gadget.GG = self.GG` ([`gadgets.lua#L71`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L71), [`gadgets.lua#L282`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L282)).
    - `LuaInterCall.cpp` создаёт обработчики `Script.LuaGaia`, `Script.LuaRules` (synced и unsynced) и `Script.LuaUI` (только unsynced). `HandleXCall` вызывает `lh->XCall(L, funcName)`; `CLuaHandle::XCall` копирует аргументы и возвращаемые значения через `LuaUtils::CopyData`, а при отсутствии функции/обработчика возвращает 0 ([`LuaInterCall.cpp#L30`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInterCall.cpp#L30), [`LuaInterCall.cpp#L133`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInterCall.cpp#L133), [`LuaHandle.cpp#L302`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L302)).
    - `CSplitLuaHandle::GotChatMsg` проверяет synced, затем unsynced; `RecvLuaMsg` вызывает только `syncedLuaHandle.RecvLuaMsg` ([`LuaHandleSynced.h#L185`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.h#L185), [`LuaHandleSynced.h#L189`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.h#L189)).
    - `SendToUnsynced` (в synced) проверяет типы и вызывает `ulh->RecvFromSynced(L, args)`; `CUnsyncedLuaHandle::RecvFromSynced` находит глобальную `RecvFromSynced` и передаёт скопированные аргументы ([`LuaHandleSynced.cpp#L494`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L494), [`LuaHandleSynced.cpp#L2035`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2035), [`LuaHandleSynced.cpp#L2022`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2022)).
    - `actions.lua` диспетчеризует `AddChatAction` и `AddSyncAction`; `gadgetHandler:RecvFromSynced` пробует `actionHandler.RecvFromSynced`, затем `RecvFromSyncedList` ([`actions.lua#L236`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/actions.lua#L236), [`gadgets.lua#L912`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L912)).
    - `SYNCED` создаётся `LuaSyncedTable::PushEntries` в `CUnsyncedLuaHandle::Init`; при чтении таблицы `SyncTableIndex` копирует значения и устанавливает метатаблицу с запретом записи ([`LuaSyncedTable.cpp#L73`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedTable.cpp#L73), [`LuaSyncedTable.cpp#L92`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedTable.cpp#L92)).
    - `LuaUnsyncedCtrl::SendLuaUIMsg` отправляет `SendLuaMsg(playerNum, LUA_HANDLE_ORDER_UI, mode[0], data)`, а `SendLuaRulesMsg` — `LUA_HANDLE_ORDER_RULES`; приём разбирает `NETMSG_LUAMSG` и вызывает `CLuaHandle::HandleLuaMsg` ([`LuaUnsyncedCtrl.cpp#L3834`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3834), [`LuaUnsyncedCtrl.cpp#L3878`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3878), [`NetCommands.cpp#L1009`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L1009), [`LuaHandle.cpp#L2517`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2517)).
    - RulesParams реализованы в `LuaSyncedCtrl.cpp`/`LuaSyncedRead.cpp`; `losAccess` разбирается как таблица флагов ([`LuaSyncedCtrl.cpp#L1536`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1536), [`LuaSyncedCtrl.cpp#L1585`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1585), [`LuaRulesParams.h#L14`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRulesParams.h#L14)).
    - `Spring.SendLuaRulesMsg` доставляется в synced-часть через `CSplitLuaHandle::RecvLuaMsg`; `Spring.SendLuaUIMsg` фильтрует получателей по `mode` в `HandleLuaMsg` ([`LuaHandleSynced.h#L189`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.h#L189), [`LuaHandle.cpp#L2517`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2517)).

??? info "Источники и проверка достоверности"
    - [`cont/base/springcontent/LuaGadgets/gadgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L71) — `GG`, обёртка `gadgetHandler` (`VERIFIED_SOURCE`).
    - [`cont/base/springcontent/LuaGadgets/actions.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/actions.lua#L125) — `AddChatAction`, `AddSyncAction` (`VERIFIED_SOURCE`).
    - [`rts/Lua/LuaInterCall.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInterCall.cpp#L30) — `Script.LuaGaia`/`LuaRules`/`LuaUI` (`VERIFIED_SOURCE`).
    - [`rts/Lua/LuaHandleSynced.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2035), [`LuaHandle.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L630), [`LuaUnsyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3834) — каналы сообщений (`VERIFIED_SOURCE`).
    - [`doc/site/content/docs/guides/wupget.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/wupget.md) — официальные рекомендации (`DOCUMENTED`).
    - Примеры не запускались (`PARTIAL`).

## Связанные материалы

- [Synced и unsynced](synced-vs-unsynced.md)
- [Обмен данными между виджетами](../widgets/widget-communication.md)
- [Проект 17-custom-gadget](../projects/17-custom-gadget.md) — `SendToUnsynced` → `RecvFromSynced` → `Script.LuaUI`/`SendLuaUIMsg`/RulesParams
- [Поваренная книга: synced → unsynced](../cookbook/send-synced-to-unsynced.md)
- [Поваренная книга: чтение RulesParams](../cookbook/read-rules-params.md)

## Следующий шаг

Перейдите к [примерам гаджетов](examples.md), чтобы собрать экономику, спавн, условие победы и синхронизацию с UI в готовых сценариях.

<div class="lesson-nav" markdown>

[← Synced и unsynced](synced-vs-unsynced.md){ .md-button }

[Далее: Примеры гаджетов →](examples.md){ .md-button .md-button--primary .lesson-next }

</div>
