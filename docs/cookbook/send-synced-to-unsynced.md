# Отправить данные из synced в unsynced (и в LuaUI)

**Статус:** `VERIFIED_SOURCE` для `SendToUnsynced`, `RecvFromSynced`, `Script.LuaUI`, `SendLuaRulesMsg`, `AddSyncAction`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Передать событие или данные из synced-гаджета `LuaRules` в unsynced-часть (для звука/эффекта/отладки) или в LuaUI (для уведомления/HUD), не нарушая синхронизацию симуляции.

## Контекст: три разных канала

| Канал | Направление | Кто получает |
|---|---|---|
| `SendToUnsynced(...)` | synced `LuaRules`/`LuaGaia` → **unsynced часть того же split-обработчика** (`LuaRules/draw.lua`, `LuaGaia/draw.lua`) | `Callins:RecvFromSynced(...)` в unsynced `LuaRules`/`LuaGaia` (не LuaUI!) |
| `Script.LuaUI.<Func>(...)` | unsynced `LuaRules`/`LuaGaia` → глобальная функция `<Func>` в `LuaUI` | LuaUI; в legacy `widgets.lua` глобальные `RecvFromSynced`/события диспетчеризуются в виджеты |
| `RulesParam` (`SetTeamRulesParam`/`SetUnitRulesParam`/`SetGameRulesParam`) | synced → любой контекст | чтение через `Get*RulesParam` в LuaUI/других контекстах |

- `SendToUnsynced` в `2026.11.11` **не доставляет данные напрямую в LuaUI**: в synced-части `CSyncedLuaHandle::SendToUnsynced` вызывает `RecvFromSynced` у парного `CUnsyncedLuaHandle` (split `LuaRules`/`LuaGaia`) ([`LuaHandleSynced.cpp#L2035`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2035)). В LuaUI глобальная `SendToUnsynced` равна `nil`.
- Чтобы дойти до LuaUI, unsynced-часть `LuaRules` должна сама вызвать `Script.LuaUI.<...>` (это разрешено только из unsynced `LuaRules`/`LuaGaia`/`LuaUI`, но не из synced `LuaRules`: `LuaInterCall::PushEntriesSynced` не добавляет `LuaUI` ([`LuaInterCall.cpp#L139`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInterCall.cpp#L139))).
- Для состояния, которое UI читает по запросу, предпочтительнее `RulesParam` (см. [read-rules-params.md](read-rules-params.md)); для одноразовых событий — `SendToUnsynced` + `Script.LuaUI`.

## Минимальный пример: synced → unsynced → LuaUI

### 1. Общий файл гаджета `LuaRules/Gadgets/toast_bridge.lua`

Файл загружается и в synced `main.lua`, и в unsynced `draw.lua` (как в `minimal-game`), поэтому `gadgetHandler:IsSyncedCode()` разделяет поведение:

```lua
-- LuaRules/Gadgets/toast_bridge.lua
function gadget:GetInfo()
    return {
        name    = "Toast Bridge",
        desc    = "Synced -> unsynced -> LuaUI уведомления",
        author  = "Me",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

local isSynced = gadgetHandler:IsSyncedCode()

if isSynced then
    function gadget:Initialize()
        gadgetHandler:AddChatAction("toast", function(cmd, line, words, playerID)
            local text = table.concat(words, " ")
            if text == "" then
                text = "Hello from synced LuaRules"
            end
            -- SendToUnsynced — глобальная функция synced-части LuaRules
            SendToUnsynced("toast", text)
            return true
        end, " <text>: отправить уведомление в LuaUI")
    end
else
    -- Unsynced-часть LuaRules (draw.lua)
    function gadget:RecvFromSynced(kind, text)
        if kind ~= "toast" then
            return false
        end
        -- Передаём в LuaUI глобальную функцию RecvFromSynced.
        -- В legacy widgets.lua она всегда экспортирована и вызывает widget:RecvFromSynced.
        Script.LuaUI.RecvFromSynced("toast", text)
        return true
    end
end
```

### 2. LuaUI-виджет (legacy-менеджер `cont/LuaUI/widgets.lua`)

```lua
-- LuaUI/Widgets/toast_listener.lua
function widget:GetInfo()
    return {
        name    = "Toast Listener",
        desc    = "Принимает уведомления из LuaRules",
        author  = "Me",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

function widget:RecvFromSynced(kind, text)
    if kind ~= "toast" then
        return false
    end
    Spring.Echo("[toast]", text)
    return true
end
```

В legacy `widgets.lua` `RecvFromSynced` — flex-call-in: `widgetHandler:RecvFromSynced(...)` перебирает `RecvFromSyncedList` (виджеты) и `actionHandler:RecvFromSynced` ([`widgets.lua#L2152`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L2152)).

### 3. Если LuaUI работает через `LuaHandler` (шаблоны `minimal-game`/`rts-starter`)

В `LuaHandler/handler.lua` экспорт `RecvFromSynced` в `_G` условен (`actionHandler.HaveSyncAction()`), а виджеты живут в собственных окружениях; не рассчитывайте, что `widget:RecvFromSynced` будет вызван автоматически ([`handler.lua#L1009`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L1009)). Надёжные варианты для `LuaHandler`:

1. **RulesParam + опрос в виджете** — публикуйте значение/номер события в synced-гаджете (`SetGameRulesParam("toast_seq", n, { public = true })`, `SetGameRulesParam("toast_text", text, { public = true })`) и в `Update`/`DrawScreen` виджета проверяйте изменение `toast_seq`. Работает в любом менеджере и не зависит от экспорта глобалов.
2. **Свой глобальный обработчик в LuaUI**: в `LuaUI/main.lua` или через `handler:RegisterGlobal` зарегистрируйте глобальную функцию (например, `NotifyToast`), а unsynced-гаджет вызывает `Script.LuaUI.NotifyToast(text)`. Помните, что `RegisterGlobal` не перезаписывает существующие глобалы и engine call-ins ([`handler.lua#L919`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L919)).

## Пояснение

### `SendToUnsynced(...)`

- Доступна как глобальная функция в synced-состоянии `LuaRules`/`LuaGaia`; в unsynced равна `nil` ([`LuaHandleSynced.cpp#L494`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L494)).
- Принимает один или несколько аргументов типов `nil`, `boolean`, `number`, `string`, `table`; таблицы копируются рекурсивно, функции/метатаблицы/потоки запрещены (вызывается Lua-ошибка) ([`LuaHandleSynced.cpp#L2022`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2022)).
- Вызывает `RecvFromSynced` в unsynced-части **в том же процессе**; это не сетевой вызов, но каждый клиент выполняет его для своего synced-состояния.
- В `LuaGadgets` обработчик в unsynced может зарегистрировать `gadgetHandler:AddSyncAction(cmd, func, help)`: тогда `func(cmd, ...)` вызывается по первому строковому аргументу `cmd`; возврат `true` останавливает дальнейшую обработку ([`actions.lua#L236`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/actions.lua#L236)). Пример:

```lua
-- в unsynced-ветке гаджета
function gadget:Initialize()
    gadgetHandler:AddSyncAction("toast", function(kind, text)
        Spring.Echo("[unsynced toast]", text)
        return true
    end, "toast notification")
end
```

### `Script.LuaUI.<Func>(...)`

- `Script.LuaUI` есть только в unsynced-контекстах (`LuaInterCall::PushEntriesUnsynced`), в synced `LuaRules` его нет ([`LuaInterCall.cpp#L139`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInterCall.cpp#L139)).
- Вызов передаёт аргументы в глобальную функцию `Func` LuaUI; возвращаемые значения не копируются обратно в вызывающий контекст. Если функции нет — вызов безопасно игнорируется (проверить наличие: `if Script.LuaUI("Func") then ... end`).
- В LuaUI `RecvFromSynced` (в legacy-менеджере) — удобная точка входа для виджетов; в `LuaHandler` используйте опрос RulesParam или собственный глобальный обработчик.

### Обратное направление: LuaUI → synced LuaRules

```lua
-- LuaUI-виджет или любой unsynced-код
Spring.SendLuaRulesMsg("mymod:request 42")

-- synced-гаджет LuaRules
function gadget:RecvLuaMsg(msg, playerID)
    local arg = msg:match("^mymod:request%s+(%d+)$")
    if not arg then
        return false
    end
    Spring.Echo("[rules] request from player", playerID, "arg", arg)
    return true
end
```

`Spring.SendLuaRulesMsg` отправляет сетевое сообщение в `LuaRules`; `CSplitLuaHandle::RecvLuaMsg` пересылает его в synced-часть, поэтому принимает `RecvLuaMsg` именно synced-гаджет ([`LuaUnsyncedCtrl.cpp#L3878`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3878), [`LuaHandleSynced.h#L189`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.h#L189)). Всегда проверяйте `playerID`/права и валидируйте строку: сообщение может прислать любой клиент.

## Ограничения

- `SendToUnsynced` не является каналом для LuaUI; не пытайтесь вызывать его из виджета (`Spring.SendToUnsynced` отсутствует) и не ждите `widget:RecvFromSynced` в `LuaHandler` без явной регистрации/диспетчера.
- Не передавайте через `SendToUnsynced` каждый кадр большие таблицы: копирование и Lua-вызов стоят дорого; отправляйте дельты/события и используйте `RulesParam` для состояния.
- Не используйте `Script.LuaUI` из synced-части: в synced `LuaRules` таблицы `Script.LuaUI` нет; сначала `SendToUnsynced` в unsynced, затем оттуда — `Script.LuaUI`.
- Не полагайтесь на `SendToUnsynced` для синхронизации игрового состояния между клиентами: это локальная передача synced→unsynced для отображения/побочных эффектов.

## Связанные разделы

- [../gadgets/communication.md](../gadgets/communication.md) · [../gadgets/synced-vs-unsynced.md](../gadgets/synced-vs-unsynced.md) · [../widgets/widget-communication.md](../widgets/widget-communication.md)
- [read-rules-params.md](read-rules-params.md) · [../lua-api/call-ins/unsynced-callins.md](../lua-api/call-ins/unsynced-callins.md)
