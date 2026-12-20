# Gadgets (LuaRules)

Гаджет добавляет правила или другую логику матча. Первым делом создайте [гаджет с сообщением в логе](#пример-кода) и убедитесь, что он загрузился. Только затем добавляйте правила, которые меняют состояние игры.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (загрузка `LuaRules`, split-окружение, `LuaGadgets/gadgets.lua`). Примеры в движке не запускались (`PARTIAL`); исходный шаблон `minimal-game` подтверждён headless-запуском.

Этот раздел объясняет, как в Recoil Engine `2026.11.11` писать игровую логику на Lua в окружении `LuaRules`: что такое гаджет, как менеджер находит и загружает файлы, как создать и проверить первый гаджет и где искать ошибки.

## Что это такое

**Гаджет (gadget)** — это Lua-скрипт игровой логики, который лежит в `LuaRules/Gadgets/*.lua` и выполняется в окружении `LuaRules`. Движок не знает отдельного типа объекта «гаджет»: он загружает две точки входа — `LuaRules/main.lua` (**synced**) и `LuaRules/draw.lua` (**unsynced**), — а менеджер `LuaGadgets/gadgets.lua` из basecontent сам сканирует папку `Gadgets/`, создаёт для каждого файла таблицу-окружение `gadget` и вызывает его функции в ответ на игровые события.

Гаджет — это **соглашение об аддоне**, а не встроенный класс движка. Один и тот же файл загружается в оба состояния `LuaRules`; внутри файла код проверяет `gadgetHandler:IsSyncedCode()` и решает, в каком состоянии работать.

## Зачем это нужно

Представьте RTS-матч, где нужно:

- начислять каждой команде дополнительный металл и энергию раз в секунду;
- запрещать строительство определённого юнита или менять его стоимость;
- спавнить стартового юнита в начале матча;
- проверять условие победы и завершать игру через `Spring.GameOver`;
- добавить отладочную команду `/luarules hello`.

Всё это — правила симуляции. Они должны выполняться **одинаково у всех участников сетевой игры**, поэтому живут в synced-части `LuaRules`, а не в интерфейсном виджете `LuaUI`. Код, который только рисует HUD или обрабатывает локальную мышь, наоборот, пишется в [виджетах](../widgets/index.md).

## Как это работает

```mermaid
flowchart TD
    A["LuaRules/main.lua (synced)"] --> C["gadgets.lua: менеджер гаджетов"]
    B["LuaRules/draw.lua (unsynced)"] --> C
    C --> D["gadgetHandler:Initialize()"]
    D --> E["VFS.DirList('LuaRules/Gadgets', '*.lua')"]
    E --> F["loadstring + setfenv(chunk, gadget)"]
    F --> G{"вернул false?"}
    G -- да --> X["тихо не загружать в этом состоянии"]
    G -- нет --> H["GetInfo() → сортировка по layer и имени"]
    H --> I["InsertGadget → Initialize()"]
    I --> J["GameStart, GameFrame, UnitCreated, ..."]
```

1. Движок загружает `LuaRules/main.lua` в synced-состоянии и `LuaRules/draw.lua` в unsynced-состоянии. **Обе точки входа обязательны**: если хотя бы одного файла нет или он пуст, `LuaRules` не инициализируется целиком.
2. Оба файла шаблона подключают один и тот же менеджер: `VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)`.
3. Менеджер создаёт `gadgetHandler`, сканирует `LuaRules/Gadgets/*.lua` и загружает каждый файл в отдельное окружение с таблицей `gadget`.
4. Если файл возвращает `false`, экземпляр в этом состоянии тихо не загружается. Так отключают локальную копию гаджета в `draw.lua` или synced-копию в `main.lua`.
5. Менеджер сортирует гаджеты по `layer` (меньше — раньше) и имени, добавляет их в списки call-in'ов и вызывает `GetInfo()`, `Initialize()`, затем игровые события.

Точки входа и менеджеры подробнее:

| Файл | Роль |
|---|---|
| `LuaRules/main.lua` | Synced-точка входа `LuaRules`; обычно подключает `luagadgets/gadgets.lua` |
| `LuaRules/draw.lua` | Unsynced-точка входа `LuaRules`; обязательна для split-обработчика; здесь доступен `gl` |
| `cont/base/springcontent/LuaGadgets/gadgets.lua` | Классический менеджер: сканирует `LuaRules/Gadgets/*.lua`, создаёт `gadgetHandler` и окружение `gadget` |
| `cont/base/springcontent/LuaGadgets/actions.lua` | `AddChatAction` (`/luarules ...`) и `AddSyncAction` (`RecvFromSynced`) |
| `cont/base/springcontent/LuaGadgets/callins.lua` | Список call-in'ов, поддерживаемых менеджером |
| `cont/base/springcontent/LuaHandler/handler.lua` | Универсальный менеджер (по умолчанию настроен на `widget`/`Widgets/`; может быть адаптирован для гаджетов) |

Актуальный список call-in'ов движка и их параметров — в [справочнике call-in'ов](../lua-api/call-ins/index.md) и `inventory/lua-api.json`.

## Практическая реализация

Возьмём проект `minimal-game.sdd` из [урока 01](../tutorials/01-first-game.md) или шаблон [`examples/templates/minimal-game`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/minimal-game/README.md), где уже есть `LuaRules/main.lua` и `LuaRules/draw.lua`, подключающие менеджер гаджетов.

1. В папке игры создайте файл `LuaRules/Gadgets/hello_gadget.lua` с кодом из раздела [«Пример кода»](#пример-кода).
2. Проверьте синтаксис:

   ```bash
   luac -p LuaRules/Gadgets/hello_gadget.lua
   ```

3. Запустите игру из папки движка (замените имя карты на установленную у вас):

   ```bash
   ./spring --isolation --isolation-dir "$PWD" \
            --game "Minimal Recoil Game 0.1.0" --map "<НАЗВАНИЕ КАРТЫ>"
   ```

4. После начала матча откройте `infolog.txt` в каталоге движка (или каталоге записи, если указан `--write-dir`) и найдите строки:

   - `Loaded SYNCED gadget:  Hello Gadget` — менеджер загрузил файл;
   - `[hello-gadget] initialized` — сработал `Initialize`;
   - `[hello-gadget] GameStart; teams: ... units: ...` — сработал `GameStart`;
   - `[hello-gadget] frame=300 time=... units=...` — сработал `GameFrame` через 10 секунд симуляции (300 кадров при 30 кадрах/с).

   (Строка `Loaded ...` печатается менеджером после `Initialize`, поэтому в логе `[hello-gadget] initialized` может идти раньше неё.)

5. Чтобы изменить гаджет и проверить перезагрузку без перезапуска игры, введите в чате `/cheat`, затем после первого кадра симуляции — `/luarules reload`. Появится строка `[hello-gadget] shutdown` и повторная инициализация. Команда `/luarules reloadunsynced` перезагружает только unsynced-часть `LuaRules`.

Гаджет `hello_gadget.lua` — учебный: он ничего не меняет в симуляции, только пишет в лог. Для реальных правил добавьте вызовы synced-API (например, `Spring.AddTeamResource` или `Spring.SetGameRulesParam`), как в [примерах](examples.md).

## Пример кода

### `LuaRules/Gadgets/hello_gadget.lua`

```lua
-- LuaRules/Gadgets/hello_gadget.lua
function gadget:GetInfo()
    return {
        name    = "Hello Gadget",
        desc    = "Пишет в лог события старта и раз в 10 секунд — число юнитов",
        author  = "Me",
        date    = "2026",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

-- Файл загружается в обоих состояниях LuaRules (synced и unsynced).
-- Гаджет нужен только synced-части, поэтому unsynced-копия тихо выходит:
if not gadgetHandler:IsSyncedCode() then
    return false
end

local LOG_INTERVAL_FRAMES = 30 * 10 -- 30 кадров/с × 10 секунд

function gadget:Initialize()
    Spring.Echo("[hello-gadget] initialized")
end

function gadget:GameStart()
    Spring.Echo("[hello-gadget] GameStart; teams:", #Spring.GetTeamList(),
        "units:", #Spring.GetAllUnits())
end

function gadget:GameFrame(frame)
    if frame % LOG_INTERVAL_FRAMES ~= 0 then
        return
    end
    Spring.Echo(string.format("[hello-gadget] frame=%d time=%.1fs units=%d",
        frame, Spring.GetGameSeconds(), #Spring.GetAllUnits()))
end

function gadget:Shutdown()
    Spring.Echo("[hello-gadget] shutdown")
end
```

### Как устроен код

- `gadget:GetInfo()` возвращает описание гаджета: имя, описание, автора, лицензию, слой загрузки и флаг `enabled`. Без `name` менеджер возьмёт имя файла.
- `if not gadgetHandler:IsSyncedCode() then return false end` — штатный способ отключить гаджет в неподходящем окружении. Возврат `false` означает «тихо не загружать»; так же устроены официальные `game_spawn.lua`, `game_end.lua`, `unit_script.lua`.
- `Initialize()` вызывается один раз после загрузки файла и подключения call-in'ов.
- `GameStart()` вызывается при старте матча. `GameFrame(frame)` вызывается каждый симуляционный кадр (30 кадров/с); проверка `frame % LOG_INTERVAL_FRAMES ~= 0` ограничивает работу раз в 10 секунд.
- `Shutdown()` вызывается при выгрузке гаджета, в том числе при `/luarules reload`.

## Описание параметров

### Поля `GetInfo()`

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `name` | string | имя файла (`basename`) | Уникальное отображаемое имя; дубликат активного имени отвергается при загрузке | `name = "Hello Gadget"` |
| `desc` | string | `""` | Описание для менеджера и пользователя; именно `desc`, а не `description` | `desc = "Пишет события в лог"` |
| `author` | string | `""` | Автор гаджета | `author = "Me"` |
| `license` | string | `""` | Лицензия кода | `license = "GPL-3.0-or-later"` |
| `layer` | number | `0` | Порядок вызова: меньший `layer` инициализируется и вызывается раньше | `layer = 0` |
| `enabled` | boolean | `false` (если `GetInfo` есть, но поля нет) | Включать гаджет по умолчанию. Если `GetInfo` отсутствует полностью, менеджер считает его `info == nil` и загружает файл | `enabled = true` |
| `handler` | boolean | `false` | Если `true`, `gadget.gadgetHandler` указывает на полный `gadgetHandler` (методы `EnableGadget`, `DisableGadget` и др.) | `handler = false` |
| `date` | string | не сохраняется менеджером | Дата/версия; встречается в официальных примерах, но в `ghInfo` менеджера не копируется | `date = "2026"` |

`GetInfo()` в базовом менеджере формально не обязателен: без него имя берётся из имени файла, `layer = 0`. Но все официальные примеры и учебный код определяют `GetInfo()`.

### Параметры примера

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `LOG_INTERVAL_FRAMES` | number | `30 * 10` (в примере) | Интервал вывода в симуляционных кадрах; 30 кадров = 1 секунда | `if frame % LOG_INTERVAL_FRAMES ~= 0 then return end` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Гаджет не загружается | Синтаксическая ошибка или ошибка в `GetInfo` | Найдите `Failed to load:` в `infolog.txt`; проверьте `luac -p LuaRules/Gadgets/hello_gadget.lua` |
| `Loaded SYNCED gadget` есть, но `Initialize` не срабатывает | `GetInfo().enabled` равен `false` или отсутствует | Верните `enabled = true` в таблице `GetInfo()` |
| Гаджет не появляется в unsynced/`draw.lua` | Файл возвращает `false` при `not gadgetHandler:IsSyncedCode()` | Это нормально для synced-гаджета; для unsynced-логики проверяйте условие наоборот |
| Ошибка при вызове synced-API в `draw.lua` | Гаджет не отключён в unsynced-состоянии, а `Spring.CreateUnit`/`SetUnitHealth` доступны только synced | Добавьте `if not gadgetHandler:IsSyncedCode() then return false end` в synced-гаджет |
| Дубликат имени | Два гаджета возвращают одинаковый `name` | Сделайте `GetInfo().name` уникальным; менеджер пишет `Failed to load: ... (duplicate name)` |
| Изменения не подхватываются | Не выполнен reload или файл не виден VFS | Введите `/cheat`, затем `/luarules reload` после первого кадра; в обычном режиме менеджер читает `VFS.ZIP_ONLY`, в dev-режиме — `VFS.RAW_ONLY` |
| Ошибка `OpenGL calls can only be used in Draw() call-ins` | Попытка рисовать из synced-гаджета | В synced-состоянии нет `gl`; перенесите отрисовку в `draw.lua` или виджет `LuaUI` |
| Недетерминированное поведение в сети | Использование `math.random` без учёта synced-окружения, `os.time` или локальных файлов | В synced-состоянии `math.random` подменён детерминированной версией, а `os`/`io` недоступны; не используйте локальные настройки в правилах |

## Gadget vs Widget

| Критерий | Gadget | Widget |
|---|---|---|
| Окружение | `LuaRules` (`main.lua` synced + `draw.lua` unsynced), `LuaGaia` | `LuaUI` (unsynced) |
| Назначение | Правила, экономика, спавн, бой, синхронизируемые изменения | HUD, ввод, отображение, локальные удобства |
| Доступ к `gl` | Только в `LuaRules/draw.lua` (unsynced) | Да, в Draw-call-in'ах |
| Синхронизация | Synced-часть должна быть детерминированной; одинаковый код/данные у всех игроков | Не влияет на симуляцию; общение через `SendLuaRulesMsg`/RulesParams |
| Менеджер по умолчанию | `LuaGadgets/gadgets.lua` (basecontent) | `cont/LuaUI/widgets.lua` или `LuaHandler/handler.lua` |
| Общая таблица | `GG` (в каждом окружении своя!) | `WG` / `SG` (в пределах LuaUI) |

Подробнее о различиях — [synced-vs-unsynced.md](synced-vs-unsynced.md) и [../widgets/index.md](../widgets/index.md).

## Важные границы

- `LuaRules/main.lua` и `LuaRules/draw.lua` — **код игры**, движок лишь исполняет их как скрипты в соответствующем Lua-состоянии. Если игра не подключит менеджер гаджетов, файлы `LuaRules/Gadgets/*.lua` сами по себе загружаться не будут (`UNSUPPORTED` как автоматическое поведение движка).
- В synced-состоянии `LuaRules` нет таблицы `gl` и нельзя рисовать HUD; `gl` и `GL` регистрируются только в unsynced-части.
- RmlUi недоступен в `LuaRules` (и synced, и unsynced): `InitializeRmlUi()` вызывается только в конструкторе `CLuaUI`. UI на RmlUi делайте в `LuaUI`.
- Ошибки в synced-гаджете не изолируются менеджером (`SAFEWRAP = 0` в `gadgets.lua`) и могут привести к рассинхронизации; проверяйте `infolog.txt` и тестируйте на сетевом матче.

## Карта раздела

| Тема | Страница |
|---|---|
| Жизненный цикл, порядок загрузки, `GetInfo` | [lifecycle.md](lifecycle.md) |
| API `gadgetHandler`, окружение `gadget`, действия и команды | [gadget-api.md](gadget-api.md) |
| Synced vs unsynced, `SendToUnsynced`, `SYNCED`, RulesParams | [synced-vs-unsynced.md](synced-vs-unsynced.md) |
| Обмен между гаджетами и окружениями | [communication.md](communication.md) |
| Производительность | [performance.md](performance.md) |
| Примеры: экономика, спавн, победа, UI | [examples.md](examples.md) |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `CLuaRules` наследует `CSplitLuaHandle` и создаёт два независимых Lua-состояния: synced (`main.lua`) и unsynced (`draw.lua`). `InitSynced` читает `LuaRules/main.lua`, `InitUnsynced` — `LuaRules/draw.lua`; если файл отсутствует или пуст, вызывается `KillLua()` и весь `LuaRules` не загружается ([`LuaRules.cpp#L22`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L22), [`LuaHandleSynced.cpp#L2405`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2405), [`LuaHandleSynced.cpp#L2435`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2435)).
    - Обе точки входа загружаются в режиме `SPRING_VFS_MOD_BASE` (`VFS.GAME .. VFS.BASE`): `CLuaRules::GetInitFileModes()` возвращает `SPRING_VFS_MOD_BASE` ([`LuaRules.cpp#L62`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L62)).
    - `gadgets.lua` определяет `GADGETS_DIR = Script.GetName() .. "/Gadgets/"` (то есть `LuaRules/Gadgets/`) и `VFSMODE` (`ZIP_ONLY`, либо `RAW_ONLY` при `Spring.IsDevLuaEnabled()`). `gadgetHandler:Initialize()` сканирует `Gadgets/*.lua` и сортирует гаджеты по `layer` (возрастание), затем по `orderList[name]`, затем по имени. В базовом менеджере `orderList` пуст ([`gadgets.lua#L26`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L26), [`gadgets.lua#L145`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L145), [`gadgets.lua#L166`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L166)).
    - `LoadGadget` выполняет `loadstring(text, filename)`, создаёт таблицу `gadget` (`NewGadget`), устанавливает её окружением чанка через `setfenv` и исполняет `pcall`. Возврат `false` означает тихий отказ. `FinalizeGadget` копирует поля `GetInfo()` в read-only прокси `ghInfo`; запись в него вызывает ошибку `ghInfo tables are read-only` ([`gadgets.lua#L197`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L197), [`gadgets.lua#L212`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L212), [`gadgets.lua#L275`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L275), [`gadgets.lua#L352`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L352), [`gadgets.lua#L378`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L378)).
    - `InsertGadget` добавляет гаджет в списки call-in'ов, вызывает `UpdateCallIns()` (в том числе `Script.UpdateCallIn`), затем `gadget:Initialize()`. В `gadgets.lua` `SAFEWRAP = 0`: ошибки call-in'ов не перехватываются обёрткой ([`gadgets.lua#L470`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L470), [`gadgets.lua#L20`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L20)).
    - Поля `GetInfo().date`, `version`, `api`, `before`, `after`, `depend` базовый `gadgets.lua` не сохраняет: это поля универсального `LuaHandler`. При `handler = true` после исполнения файла `gadget.gadgetHandler` заменяется на полный `gadgetHandler` ([`gadgets.lua#L222`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L222)).
    - `LuaRules` в synced-состоянии не регистрирует `gl`/`GL`: в `LuaHandleSynced.cpp` они добавляются только в unsynced-часть ([`LuaHandleSynced.cpp#L137`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L137)); RmlUi инициализируется только в `CLuaUI` ([`LuaUI.cpp#L152`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L152)).
    - `System` (копируется в каждую таблицу `gadget`) содержит `Spring`, `Script`, `VFS`, `Engine`, `Platform`, `Game`, `CMD`, `CMDTYPE`, `LOG`, `UnitDefs`, `FeatureDefs`, `WeaponDefs`, `GG`, `CallAsTeam`, `SendToUnsynced` и `SYNCED`; в synced-состоянии `gl`, `GL`, `io`, `os` равны `nil`, потому что эти таблицы там не открываются ([`system.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/system.lua), [`LuaHandleSynced.cpp#L465`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L465)).

??? info "Источники и проверка достоверности"
    - [`rts/Lua/LuaRules.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L22), [`rts/Lua/LuaHandleSynced.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2405) — загрузка split-окружения (`VERIFIED_SOURCE`).
    - [`cont/base/springcontent/LuaGadgets/gadgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L26) — классический менеджер (`VERIFIED_SOURCE`).
    - [`cont/base/springcontent/LuaGadgets/actions.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/actions.lua#L125), [`callins.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/callins.lua#L1) — действия и список call-in'ов (`VERIFIED_SOURCE`).
    - [`cont/base/springcontent/LuaGadgets/system.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/system.lua) — окружение `gadget` (`VERIFIED_SOURCE`).
    - [`doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md) — официальный обзор (`DOCUMENTED`).
    - Headless-запуск шаблона `minimal-game` подтвердил загрузку `hello_world.lua`: `Loaded SYNCED gadget: Hello World <hello_world.lua>` и `GameStart`; новый файл `hello_gadget.lua` в движке не запускался (`PARTIAL`).

## Связанные материалы

- [Урок 04. Первый гаджет](../tutorials/04-first-gadget.md)
- [Проект 17-custom-gadget: пользовательский гаджет и синхронизация в UI](../projects/17-custom-gadget.md)
- [Проект 19-custom-command: пользовательские команды и `CommandNotify`](../projects/19-custom-command.md)
- [Жизненный цикл гаджета](lifecycle.md) · [Gadget API](gadget-api.md) · [Synced и unsynced](synced-vs-unsynced.md)
- [Обмен данными](communication.md) · [Производительность](performance.md) · [Примеры](examples.md)
- [Отправка данных из synced в unsynced](../cookbook/send-synced-to-unsynced.md) · [Чтение RulesParams](../cookbook/read-rules-params.md)
- [Устранение неполадок: гаджет не загружается](../troubleshooting/gadget-not-loaded.md)

## Следующий шаг

Разберите жизненный цикл и API гаджета в [lifecycle.md](lifecycle.md) и [gadget-api.md](gadget-api.md), затем переходите к [рендерингу](../rendering/index.md).

<div class="lesson-nav" markdown>

[← Widgets](../widgets/index.md){ .md-button }

[Далее: Rendering →](../rendering/index.md){ .md-button .md-button--primary .lesson-next }

</div>
