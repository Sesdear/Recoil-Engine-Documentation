# Отправить данные из synced в unsynced (и в LuaUI)

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для `SendToUnsynced`, `RecvFromSynced`, `Script.LuaUI`, `SendLuaRulesMsg`, `AddSyncAction`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Передать событие или данные из synced-гаджета `LuaRules` в unsynced-часть (для звука/эффекта/отладки) или в LuaUI (для уведомления/HUD), не нарушая синхронизацию симуляции.

## Контекст

Есть три разных канала для передачи данных между окружениями:

| Канал | Направление | Кто получает |
|---|---|---|
| `SendToUnsynced(...)` | synced `LuaRules`/`LuaGaia` → **unsynced часть того же split-обработчика** (`LuaRules/draw.lua`, `LuaGaia/draw.lua`) | `Callins:RecvFromSynced(...)` в unsynced `LuaRules`/`LuaGaia` (не LuaUI!) |
| `Script.LuaUI.<Func>(...)` | unsynced `LuaRules`/`LuaGaia` → глобальная функция `<Func>` в `LuaUI` | LuaUI; в legacy `widgets.lua` глобальные `RecvFromSynced`/события диспетчеризуются в виджеты |
| `RulesParam` (`SetTeamRulesParam`/`SetUnitRulesParam`/`SetGameRulesParam`) | synced → любой контекст | чтение через `Get*RulesParam` в LuaUI/других контекстах |

- `SendToUnsynced` в `2026.11.11` **не доставляет данные напрямую в LuaUI**: в synced-части `CSyncedLuaHandle::SendToUnsynced` вызывает `RecvFromSynced` у парного `CUnsyncedLuaHandle` (split `LuaRules`/`LuaGaia`) ([`LuaHandleSynced.cpp#L2035`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2035)). В LuaUI глобальная `SendToUnsynced` равна `nil`.
- Чтобы дойти до LuaUI, unsynced-часть `LuaRules` должна сама вызвать `Script.LuaUI.<...>` (это разрешено только из unsynced `LuaRules`/`LuaGaia`/`LuaUI`, но не из synced `LuaRules`: `LuaInterCall::PushEntriesSynced` не добавляет `LuaUI` ([`LuaInterCall.cpp#L139`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInterCall.cpp#L139))).
- Для состояния, которое UI читает по запросу, предпочтительнее `RulesParam` (см. [read-rules-params.md](read-rules-params.md)); для одноразовых событий — `SendToUnsynced` + `Script.LuaUI`.

## Минимальный пример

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

В synced-ветке команда `/luarules toast <text>` вызывает `SendToUnsynced("toast", text)`. Unsynced-экземпляр того же гаджета получает `RecvFromSynced("toast", text)` и пересылает событие в LuaUI через `Script.LuaUI.RecvFromSynced`.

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

В legacy `widgets.lua` `RecvFromSynced` — flex-call-in: `widgetHandler:RecvFromSynced(...)` перебирает `RecvFromSyncedList` (виджеты) и `actionHandler:RecvFromSynced` ([`widgets.lua#L2152`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L2152)). Виджет получает вызов и печатает `[toast] <text>`.

### 3. Если LuaUI работает через `LuaHandler` (шаблоны `minimal-game`/`rts-starter`)

В `LuaHandler/handler.lua` экспорт `RecvFromSynced` в `_G` условен (`actionHandler.HaveSyncAction()`), а виджеты живут в собственных окружениях; не рассчитывайте, что `widget:RecvFromSynced` будет вызван автоматически ([`handler.lua#L1009`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L1009)). Надёжные варианты для `LuaHandler`:

1. **RulesParam + опрос в виджете** — публикуйте значение/номер события в synced-гаджете (`SetGameRulesParam("toast_seq", n, { public = true })`, `SetGameRulesParam("toast_text", text, { public = true })`) и в `Update`/`DrawScreen` виджета проверяйте изменение `toast_seq`. Работает в любом менеджере и не зависит от экспорта глобалов.
2. **Свой глобальный обработчик в LuaUI**: в `LuaUI/main.lua` или через `handler:RegisterGlobal` зарегистрируйте глобальную функцию (например, `NotifyToast`), а unsynced-гаджет вызывает `Script.LuaUI.NotifyToast(text)`. Помните, что `RegisterGlobal` не перезаписывает существующие глобалы и engine call-ins ([`handler.lua#L919`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L919)).

## Проверка результата

1. Запустите матч с гаджетом `toast_bridge.lua` и виджетом `toast_listener.lua`. В логе должны присутствовать загрузка synced- и unsynced-экземпляров гаджета (а также `Loaded SYNced gadget`/`Loaded UNSYNCED gadget` или аналогичные строки) без ошибок Lua.
2. Выполните `/luarules toast Проверка связи`. Ожидаемо в `infolog.txt` появится строка `[toast] Проверка связи`.
3. Если используется `LuaHandler` (например, шаблон `minimal-game`) и `widget:RecvFromSynced` не вызывается — это ожидаемо; переключитесь на вариант с `RulesParam` + опросом или зарегистрируйте глобальный `NotifyToast`.
4. Проверьте, что при отсутствии цели/текста команда `/luarules toast` выводит `[toast] Hello from synced LuaRules`.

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

??? note "Внутреннее устройство движка (C++): split handle и Script.LuaUI"
    - `CUnsyncedLuaHandle::RecvFromSynced` (`LuaHandleSynced.cpp` L184–L201) ищет глобальную функцию `RecvFromSynced` в unsynced-состоянии, копирует аргументы через `LuaUtils::CopyData(L, srcState, args)` и вызывает `RunCallIn(L, cmdStr, args, 0)`. `CSyncedLuaHandle::SendToUnsynced` (`LuaHandleSynced.cpp` L2023–L2060) копирует данные из synced-состояния в unsynced.
    - `gadgets.lua` L912–L920: `gadgetHandler:RecvFromSynced(...)` сначала вызывает `actionHandler.RecvFromSynced(...)` (sync actions), затем проходит `RecvFromSyncedList` гаджетов; `actions.lua` L236–L258 диспетчеризует `func(cmd, ...)` по строковому `arg1`.
    - `LuaInterCall::PushEntriesSynced` (`LuaInterCall.cpp` L131–L136) добавляет обработчики `LuaGaia` и `LuaRules`; `PushEntriesUnsynced` (`L139–L145`) добавляет также `LuaUI`. Call-хендлер для `LUA_UI` возвращает `luaUI` (`LuaInterCall.cpp` L30–L48); вызов не копирует возвраты.
    - `Spring.SendLuaRulesMsg` (unsynced) посылает сетевое сообщение; `RecvLuaMsg` вызывается в synced-обработчике (`LuaUnsyncedCtrl.cpp` L3878–L3895; `LuaHandleSynced.h` L189).
    - `LuaHandler/handler.lua` экспортирует `RecvFromSynced` в `_G` только при наличии sync actions (`actionHandler.HaveSyncAction()`), а `RegisterGlobal` не перезаписывает существующие глобалы/engine call-ins (`handler.lua` L919, L1009).
    - Статус: `VERIFIED_SOURCE`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `SendToUnsynced` не доходит до LuaUI | Канал доставляет только в unsynced `LuaRules`/`LuaGaia`; LuaUI не получает его напрямую | Добавьте unsynced-обработчик `RecvFromSynced` и вызовите из него `Script.LuaUI...` или используйте `RulesParam` |
| `widget:RecvFromSynced` не вызывается в `LuaHandler` | В `LuaHandler` экспорт `RecvFromSynced` условен, виджеты в своих окружениях | Используйте `RulesParam` + опрос или зарегистрируйте глобальную функцию `NotifyToast` и вызывайте `Script.LuaUI.NotifyToast` |
| `attempt to call field 'LuaUI' (nil)` в synced-гаджете | `Script.LuaUI` отсутствует в synced `LuaRules` | Сначала `SendToUnsynced` в unsynced-часть, оттуда `Script.LuaUI.<Func>` |
| `SendToUnsynced` равна `nil` в LuaUI/unsynced | Глобальная `SendToUnsynced` определена только в synced `LuaRules`/`LuaGaia` | Не вызывайте её из виджета/unsynced; используйте `Spring.SendLuaRulesMsg` для обратного направления |
| Ошибка при передаче таблицы с функцией/метатаблицей | `SendToUnsynced` рекурсивно копирует только допустимые типы | Передавайте простые таблицы (`nil/boolean/number/string/table`) без функций, метатаблиц и потоков |
| Untrusted-сообщение ломает synced-логику | `RecvLuaMsg` может прийти от любого клиента | Проверяйте `playerID`/права и валидируйте строку; не выполняйте произвольный код |

## Ограничения

- `SendToUnsynced` не является каналом для LuaUI; не пытайтесь вызывать его из виджета (`Spring.SendToUnsynced` отсутствует) и не ждите `widget:RecvFromSynced` в `LuaHandler` без явной регистрации/диспетчера.
- Не передавайте через `SendToUnsynced` каждый кадр большие таблицы: копирование и Lua-вызов стоят дорого; отправляйте дельты/события и используйте `RulesParam` для состояния.
- Не используйте `Script.LuaUI` из synced-части: в synced `LuaRules` таблицы `Script.LuaUI` нет; сначала `SendToUnsynced` в unsynced, затем оттуда — `Script.LuaUI`.
- Не полагайтесь на `SendToUnsynced` для синхронизации игрового состояния между клиентами: это локальная передача synced→unsynced для отображения/побочных эффектов.
- `SendToUnsynced` вызывается в каждом клиенте для его synced-состояния; побочные эффекты в unsynced не должны влиять на симуляцию.

## Связанные разделы

- [../gadgets/communication.md](../gadgets/communication.md) · [../gadgets/synced-vs-unsynced.md](../gadgets/synced-vs-unsynced.md) · [../widgets/widget-communication.md](../widgets/widget-communication.md)
- [read-rules-params.md](read-rules-params.md) · [../lua-api/call-ins/unsynced-callins.md](../lua-api/call-ins/unsynced-callins.md)

??? info "Источники и проверка достоверности"
    - `rts/Lua/LuaHandleSynced.cpp` L179–L201, L494, L2022–L2060; `rts/Lua/LuaInterCall.cpp` L30–L48, L131–L145; `cont/base/springcontent/LuaGadgets/gadgets.lua` L912–L920; `cont/base/springcontent/LuaGadgets/actions.lua` L236–L258; `cont/base/springcontent/LuaHandler/handler.lua` L919, L1009; `cont/LuaUI/widgets.lua` L2152; `rts/Lua/LuaUnsyncedCtrl.cpp` L3834–L3895; `rts/Lua/LuaHandleSynced.h` L189.
    - Статус: `VERIFIED_SOURCE`; пример проверен статически (`luac -p`), в движке не запускался (`PARTIAL`).
