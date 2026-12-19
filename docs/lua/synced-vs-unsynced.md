# Synced и unsynced: изоляция, обмен данными, права и desync-риски

Страница объясняет, чем отличаются synced- и unsynced-части Lua в Recoil, как передавать данные между ними и какие правила нужно соблюдать, чтобы не сломать синхронизацию сетевого матча. Она нужна каждому, кто пишет гаджеты `LuaRules`/`LuaGaia` или общается с ними из `LuaUI`.

## Что такое synced и unsynced

`LuaRules` и `LuaGaia` — это `CSplitLuaHandle`, состоящий из двух независимых `lua_State`:

- **synced** (`main.lua`) — часть симуляции; выполняется на всех клиентах/хосте и обязан давать одинаковый результат;
- **unsynced** (`draw.lua`) — локальная часть клиента (отрисовка, ввод, UI-логика).

`LuaUI`, `LuaMenu`, `LuaIntro` — только unsynced. `LuaUI`/`LuaIntro` обращаются к симуляции через read-only API с учётом видимости игрока (LoS/radar/spectator), но не могут изменять игровую логику. [VERIFIED_SOURCE]

## Зачем это нужно

В сетевом RTS все клиенты должны получить одинаковое состояние игры при одинаковых командах. Поэтому код, меняющий юнитов, ресурсы и правила, обязан быть детерминированным и выполняться в synced-контексте. А то, что зависит от компьютера игрока — разрешение экрана, нажатия клавиш, отрисовка HUD, — вынесено в unsynced и не влияет на симуляцию.

## Как устроены состояния

```mermaid
flowchart LR
    subgraph Synced["Synced lua_State (LuaRules / LuaGaia)"]
        SG["_G synced\nSpring.* (SyncedCtrl, SyncedRead, UnsyncedCtrl)\nSendToUnsynced, CallAsTeam\nбез io/os/debug(по умолчанию)"]
    end
    subgraph Unsynced["Unsynced lua_State (draw.lua)"]
        UG["_G unsynced\nSYNCED proxy\nSpring.* (SyncedRead, UnsyncedCtrl/Read)\nio/os/debug\nCallAsTeam"]
    end
    SG -->|"SendToUnsynced(args...) — копия допустимых типов"| UG
    UG -->|"SYNCED.x — копия при каждом чтении"| SG
    UG -.->|"нельзя читать synced напрямую"| SG
```

## `Script.GetSynced()`

`Script.GetSynced()` — общий call-out для всех контекстов; возвращает `true`, если текущий `lua_State` является synced-handle (`GetLuaContextData(L)->synced`), и `false` для unsynced-состояний (включая LuaUI/LuaMenu/LuaIntro и unsynced `draw.lua`). [VERIFIED_SOURCE]

Базовые `gadgets.lua` используют эквивалентную проверку `SendToUnsynced ~= nil`, чтобы выбирать ветку synced/unsynced. [VERIFIED_SOURCE]

```lua
-- В гаджете LuaRules/LuaGaia:
if Script.GetSynced() then
  -- код симуляции
else
  -- локальная отрисовка/логика клиента
end
```

## Изоляция состояний

- У synced и unsynced разные глобальные таблицы `_G`, разные таблицы API и разные наборы функций; synced-код **не может читать** unsynced-состояние. [VERIFIED_SOURCE]
- В synced нет `io`, `os`, `debug` (кроме пустой/полной в dev mode), `dofile`, `loadfile`, `loadlib`, `require`, `rawget`/`rawset`/`rawequal`, `newproxy`, `gcinfo`, `collectgarbage`. [VERIFIED_SOURCE]
- В unsynced (`draw.lua`) есть `io`, `os`, `debug`, `rawget`/`rawset`/`rawequal`, `newproxy`, `collectgarbage`, `gcinfo`, `SYNCED`, `CallAsTeam`, но **нет** `SendToUnsynced`, `Script.Kill`, `LuaSyncedCtrl` (создание/изменение юнитов и т.д.). [VERIFIED_SOURCE]
- Synced-код может вызывать функции из `LuaUnsyncedCtrl`, поскольку `LuaUnsyncedCtrl::PushEntries` также добавляется в synced `Spring` (например, логирование, конфиг, звук); но это не даёт доступа к Lua-состоянию unsynced. [VERIFIED_SOURCE]
- Важно: `Spring.SendLuaUIMsg`/`SendLuaRulesMsg`/`SendLuaGaiaMsg` — это сетевые сообщения между unsynced и (на клиентах/хосте) соответствующими handle, а не доступ к другому `lua_State`. [VERIFIED_SOURCE]

## `SYNCED` proxy

### Что это

Глобальная таблица `SYNCED` создаётся в unsynced-части `LuaRules`/`LuaGaia` (`CUnsyncedLuaHandle::Init` → `LuaSyncedTable::PushEntries`). Она позволяет читать synced `_G`: `_G.foo` из synced доступен как `SYNCED.foo` в unsynced. [VERIFIED_SOURCE]

```lua
-- LuaRules/main.lua (synced)
sharedInfo = { count = 3, label = "alpha", func = function() end }

-- LuaRules/draw.lua (unsynced)
local info = SYNCED.sharedInfo
Spring.Echo(info.count, info.label)  -- 3, "alpha"
-- info.func == nil; запись в info запрещена
```

### Семантика

- `SYNCED` — таблица с метатаблицей `__index = SyncTableIndex`, `__newindex = SyncTableNewIndex`, `__metatable = SyncTableMetatable`. [VERIFIED_SOURCE]
- На **каждое чтение** `SyncTableIndex` копирует ключ/значение между состояниями через `LuaUtils::CopyData`; результат — новая таблица-копия, не ссылка на оригинал. [VERIFIED_SOURCE]
- Копируются только `boolean`, `number`, `string`, `table` (рекурсивно, глубина до 16, циклы поддерживаются); функции, userdata, thread и метатаблицы **не копируются**. [VERIFIED_SOURCE]
- Если значение — таблица, ей назначается защитная метатаблица: запись вызывает `"Attempt to write to SYNCED table"`, доступ к метатаблице — `"Attempt to access SYNCED metatable"`. [VERIFIED_SOURCE]
- Изменения в synced-таблице **не отражаются** в ранее полученной копии; копирование медленное, поэтому кэшируйте результат и обновляйте по событиям/кадрам. [VERIFIED_SOURCE]
- `SYNCED` отсутствует в synced-части (в synced он `nil`; подтверждено runtime) и не регистрируется в `LuaUI`/`LuaMenu`/`LuaIntro` (по исходникам). [VERIFIED_RUNTIME] [VERIFIED_SOURCE]
- Рекомендуемый паттерн — не использовать `SYNCED` как основной канал, а строить зеркальную таблицу на стороне unsynced по тем же событиям (`SendToUnsynced` или симметричные call-in'ы), как советует и doc-комментарий. [DOCUMENTED]

## `SendToUnsynced` / `RecvFromSynced`

### Фактическая регистрация

`SendToUnsynced` — **глобальная** функция synced-части (не `Spring.SendToUnsynced`). Она отсутствует в unsynced. В рантайме: synced `SendToUnsynced == function`, `Spring.SendToUnsynced == nil`; unsynced `SendToUnsynced == nil`. [VERIFIED_SOURCE] [VERIFIED_RUNTIME]

### Поведение

- Требуется минимум один аргумент, иначе ошибка `"Incorrect arguments to SendToUnsynced()"`. [VERIFIED_SOURCE]
- Допустимые типы аргументов верхнего уровня: `nil`, `boolean`, `number`, `string`, `table`; иначе ошибка `"Incorrect data type for SendToUnsynced(), arg <i>"`. [VERIFIED_SOURCE]
- Аргументы рекурсивно копируются в unsynced-состояние (`CUnsyncedLuaHandle::RecvFromSynced` → `LuaUtils::CopyData`), таблицы копируются без метатаблиц, глубокие/неподдерживаемые значения обрезаются правилами `CopyData`; возвращаемого значения нет. [VERIFIED_SOURCE]
- В unsynced вызывается глобальный call-in `RecvFromSynced(...)`. Если используется базовый `gadgets.lua`, он регистрирует глобальную обёртку `RecvFromSynced` и диспетчеризует в `gadgetHandler:RecvFromSynced(...)` → `gadget:RecvFromSynced(...)`; первым аргументом обычно передают имя/тег сообщения. [VERIFIED_SOURCE]
- Вызов `SendToUnsynced` происходит синхронно: `CUnsyncedLuaHandle::RecvFromSynced` сразу вызывает `RunCallIn` в локальном unsynced handle; если unsynced handle ещё не инициализирован (например, во время выполнения synced `main.lua` до `InitUnsynced`), `RecvFromSynced` видит `!IsValid()` и молча выходит — сообщение теряется. [VERIFIED_SOURCE]
- `SendToUnsynced` не является RPC на другой клиент: он передаёт данные в unsynced-часть **того же процесса**; synced-код исполняется на каждом клиенте, поэтому результат локального unsynced у каждого свой. [VERIFIED_SOURCE]
- Проверка типов на верхнем уровне в `SendToUnsynced` не пропускает функции/userdata/thread; вложенные неподдерживаемые значения в таблицах становятся `nil` при копировании. [VERIFIED_SOURCE]

### Последовательность

```mermaid
sequenceDiagram
    participant S as LuaRules synced
    participant U as LuaRules unsynced
    participant H as gadgets.lua (unsynced)
    S->>S: SendToUnsynced("evt", data)
    S->>U: RecvFromSynced("evt", copy(data))
    U->>H: глобальный RecvFromSynced(...)
    H->>H: gadgetHandler:RecvFromSynced(...)
    H->>H: gadget:RecvFromSynced("evt", copy(data))
```

```lua
-- synced gadget
function gadget:UnitCreated(unitID, unitDefID, teamID)
  SendToUnsynced("unit_created", unitID, unitDefID, teamID)
end

-- unsynced gadget
function gadget:RecvFromSynced(tag, unitID, unitDefID, teamID)
  if tag ~= "unit_created" then return end
  Spring.Echo("new unit", unitID, unitDefID, teamID)
end
```

## `CallAsTeam`

### Фактическая функция

`CallAsTeam` — **глобальная** функция synced и unsynced `LuaRules`/`LuaGaia` (не `Spring.CallAsTeam`; runtime: `Spring.CallAsTeam == nil`, `CallAsTeam == function`). В `LuaUI` её нет (подтверждено runtime), в `LuaMenu`/`LuaIntro` — по исходникам. [VERIFIED_SOURCE] [VERIFIED_RUNTIME]

### Сигнатуры и примеры

```lua
local function withTeam(teamID, func, ...)
  return CallAsTeam(teamID, func, ...)
end

local function withOptions(options, func, ...)
  return CallAsTeam(options, func, ...)
end
-- options = { ctrl = teamID, read = teamID, select = teamID }
```

- Первый аргумент — числовой `TeamID` или таблица с ключами `ctrl`, `read`, `select`; второй — функция; остальные аргументы передаются функции. [VERIFIED_SOURCE]
- Допустимый `teamID`: `teamID >= CEventClient::MinSpecialTeam (-2)` и `< teamHandler.ActiveTeams()`; специальные значения: `Script.NO_ACCESS_TEAM = -1`, `Script.ALL_ACCESS_TEAM = -2`. [VERIFIED_SOURCE]
- Числовой `teamID` устанавливает все права: `ctrlTeam=teamID`, `fullCtrl=(teamID==ALL)`, `readTeam=teamID`, `readAllyTeam=(teamID<0 ? teamID : AllyTeam(teamID))`, `fullRead=(teamID==ALL)`, `selectTeam=teamID`. [VERIFIED_SOURCE]
- Таблица `options` меняет только указанные поля (`ctrl`, `read`, `select`); неизвестные/нестроковые ключи игнорируются, при недопустимом `teamID` права восстанавливаются и выбрасывается ошибка. [VERIFIED_SOURCE]
- Функция вызывается через `lua_pcall`; после вызова все права **восстанавливаются** даже при ошибке, затем ошибка перебрасывается. [VERIFIED_SOURCE]
- Возвращает значения, возвращённые функцией. [VERIFIED_SOURCE]

```lua
local pos = CallAsTeam(0, function(unitID)
  return Spring.GetUnitPosition(unitID)
end, someUnitID)
```

## Права доступа и видимость

### Access Modes (`LuaREADME.txt`)

| Handle | `userMode` | `fullRead` | `readAllyTeam` | `fullCtrl` | `ctrlTeam` | `selectTeam` |
|---|---|---|---|---|---|---|
| LuaRules | false | true | ALL | true | ALL | ALL |
| LuaGaia | false | true | ALL | true | ALL | Gaia |
| LuaUI | true | false | PlayerTeam | false | PlayerTeam | PlayerTeam |
| LuaUI (spectator/full view) | true | true | ALL | false | NONE | *depends* |

[DOCUMENTED]

### Как права задаются в LuaUI и LuaRules

- `CSplitLuaHandle::Init` выставляет обоим (synced/unsynced) `fullCtrl=true`, `fullRead=true`, `ctrlTeam=ALL`, `readTeam=ALL`, `readAllyTeam=ALL`, `selectTeam=GetInitSelectTeam()`; для LuaRules это `AllAccessTeam`, для LuaGaia — `teamHandler.GaiaTeamID()`. [VERIFIED_SOURCE]
- `CLuaUI::UpdateTeams()` выставляет права по состоянию игрока:
  - `allAccessCtrl = (gs->godMode == GODMODE_MAX_VAL)`;
  - `noAccessCtrl = (gs->godMode == 0 && gu->spectating)`;
  - `fullCtrl = allAccessCtrl`, `ctrlTeam = allAccessCtrl ? ALL : (noAccessCtrl ? NONE : gu->myTeam)`;
  - `fullRead = gu->spectatingFullView`, `readTeam = fullRead ? ALL : gu->myTeam`, `readAllyTeam = fullRead ? ALL : gu->myAllyTeam`;
  - `selectTeam = gu->spectatingFullSelect ? ALL : gu->myTeam`. [VERIFIED_SOURCE]
- `UpdateTeams()` вызывается при создании `LuaUI`, а также из `CGame` при изменении команд/режима (например, в `CGame::Update`/смене spectator). [VERIFIED_SOURCE]
- `LuaUI` имеет `userMode=true`; в `CLuaHandle::Save` при `GetUserMode()` возвращается без вызова Lua-`Save` — UI не получает этот call-in. [VERIFIED_SOURCE]

### Как права влияют на чтение

- `LuaSyncedRead` проверяет `GetHandleFullRead`/`GetHandleReadAllyTeam`/`GetHandleReadTeam`: например, `Spring.GetAllUnits` возвращает все юниты только при `FullRead`, иначе фильтрует через `LuaUtils::IsUnitVisible`; `Spring.GetTeamUnits` возвращает `nil`/ничего при `NoAccessTeam`, а для врагов фильтрует по видимости. [VERIFIED_SOURCE]
- `LuaUtils::IsUnitVisible` считает союзные юниты видимыми, а вражеские — только если `losStatus[readAllyTeam]` содержит `LOS_INLOS | LOS_INRADAR`; `IsUnitInLos` — только `LOS_INLOS`. [VERIFIED_SOURCE]
- `ParseInLosUnit` возвращает `nullptr` для юнита вне LOS/не союзного, поэтому функции вроде `Spring.GetUnitVectors` возвращают пустой результат. [VERIFIED_SOURCE]
- `CanControlUnit` для изменяющих API проверяет `CtrlTeam`: `ALL` — можно всё, конкретная команда — только юниты своей команды; иначе возвращает `false`/пустой результат. [VERIFIED_SOURCE]

```lua
-- В LuaUI (обычный игрок): читаем только видимое, управляем только своим
local pos = Spring.GetUnitPosition(enemyUnitID) -- nil, если враг не в LOS/radar
Spring.SetUnitHealth(enemyUnitID, 1)            -- API отсутствует в LuaUI (нет LuaSyncedCtrl)

-- В LuaRules synced: полный доступ
Spring.SetUnitHealth(unitID, 100)               -- доступно [VERIFIED_SOURCE]
```

## Команды и сообщения между контекстами

- `SendToUnsynced`/`RecvFromSynced` — synced → unsynced в пределах одного процесса (см. выше).
- `Spring.SendLuaRulesMsg(msg)` / `Spring.SendLuaGaiaMsg(msg)` — отправка сообщения через сеть целевому handle; на получателе вызывается call-in `RecvLuaMsg(msg, playerID)`. [VERIFIED_SOURCE]
- `Spring.SendLuaUIMsg(msg, mode?)` — сообщение виджетам (всем `all`, союзникам `a`/`allies`, наблюдателям `s`/`specs`); в `LuaHandle::HandleLuaMsg` проверяются права (`mode`) и вызывается `luaUI->RecvLuaMsg(msg, playerID)`. [VERIFIED_SOURCE]
- `Spring.SendLuaMenuMsg(msg)` — только на локальном клиенте вызывает `luaMenu->RecvLuaMsg(msg, gu->myPlayerNum)`. [VERIFIED_SOURCE]
- `Script.LuaRules`/`Script.LuaGaia`/`Script.LuaUI` — прямые межсостоятельные вызовы через C++ `XCall`: копируют аргументы через `CopyData`, вызывают глобальную функцию в целевом handle, копируют возвраты обратно (если состояние не совпадает). В synced доступны `LuaRules` и `LuaGaia` (целевой handle той же syncedness), в unsynced `LuaRules`/`LuaGaia`/`LuaUI`; в `LuaUI` — только `LuaUI`. [VERIFIED_SOURCE] В `wupget.md` отмечено `[DOCUMENTED]`, что возвраты не передаются, но исходник `XCall` копирует возвращаемые значения через `CopyData`; на практике возврат зависит от копируемости типов. [VERIFIED_SOURCE]
- `Script.LuaRules.Foo` при вызове использует `XCall`; если целевой handle отсутствует (`nullptr`), `HandleXCall` возвращает 0, не выбрасывая ошибку. Если handle есть, но глобальной функции `Foo` нет, `XCall` также возвращает 0 значений. Проверить наличие функции заранее можно вызовом `Script.LuaRules("Foo")` (`CallHook` → `HasXCall`). [VERIFIED_SOURCE]

## Desync-риски и правила синхронизации

1. **Недетерминизм в synced.** В synced `math.random` заменён на `gsRNG` (детерминированный поток), а `os.clock`/`os.time`/`io` отсутствуют; однако порядок обхода `pairs`/`next` не является частью контракта Lua и зависит от внутреннего хэширования таблицы, поэтому не используйте его как источник игрового порядка. [VERIFIED_SOURCE] [PARTIAL]
2. **Чтение локальных данных в synced.** `VFS.RAW`/`VFS.MENU` недоступны в synced без dev mode; `io`/`os` отсутствуют; `SendToUnsynced` только отправляет, но ничего не возвращает — synced не может получить ответ от unsynced. [VERIFIED_SOURCE]
3. **Изменение общих таблиц без копирования.** `SYNCED` возвращает копии; мутировать их бессмысленно/запрещено. Для обмена используйте `SendToUnsynced` и локальные таблицы unsynced. [VERIFIED_SOURCE]
4. **Функции/замыкания через границы.** `CopyData` не копирует функции (становятся `nil`), метатаблицы теряются; передавайте данные, а не поведение. [VERIFIED_SOURCE]
5. **Порядок вызовов и итерации.** В synced-коде избегайте зависимости от порядка `pairs` и от порядка `gadgetHandler`/`widgetHandler` без явного `layer`/сортировки; движок логирует ошибки `LUA_ERRRUN` из synced в netlog для диагностики desync. [VERIFIED_SOURCE]
6. **Float-арифметика.** Все числа — `float`; используйте движковые математические функции/streflop и избегайте платформо-зависимых вычислений; `tostring`/`string.format` уже синхронизированы движком. [VERIFIED_SOURCE]
7. **`CallAsTeam` меняет только права вызовов, а не данные.** Внутри callback'а `Spring.GetUnitPosition`/`GetAllUnits` будут фильтроваться правами новой команды; после выхода права восстанавливаются. [VERIFIED_SOURCE]

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `Spring.SendToUnsynced` равен `nil` | Функция глобальная, а не поле `Spring`. | Вызывайте `SendToUnsynced(...)` в synced-ветке. |
| `CallAsTeam` отсутствует в `LuaUI` | Это глобальная функция только split-контекстов. | Выполняйте вызов из `LuaRules`/`LuaGaia` или передайте запрос через `Spring.SendLuaRulesMsg`. |
| В synced нет `io`/`os`/`SYNCED`/`debug.traceback` | Ограничения synced-песочницы. | Не читайте локальные данные в synced; для логов используйте `Spring.Echo`/`Spring.Log`. |
| `SendToUnsynced` из `main.lua` потерялся | Unsynced-состояние ещё не инициализировано (`draw.lua` загружается позже). | Отправляйте данные после инициализации или из call-in'а, когда оба состояния готовы. |
| Запись в `SYNCED.foo` вызывает ошибку | `SYNCED` отдаёт защищённые read-only копии. | Стройте локальную таблицу в unsynced по событиям. |
| Функция из таблицы стала `nil` после передачи | `CopyData` не копирует функции/userdata/thread и метатаблицы. | Передавайте только `boolean`/`number`/`string`/`table`. |
| Desync в сетевом матче | В synced используется `pairs` как порядок, недетерминированный float или несинхронизированный `math.randomseed`. | Используйте детерминированный порядок, `math.random` synced-обёртку и одинаковый seed. |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **Регистрация `SendToUnsynced`** выполняется в synced-окружении:

    ```cpp
    LuaPushNamedCFunc(L, "SendToUnsynced", SendToUnsynced); // synced LuaRules/LuaGaia
    ```

    **Копирование (`CopyData`).** `LuaUtils::CopyData` поддерживает `boolean`, `number`, `string`, `table`; функции, userdata и thread не копируются. Для таблиц есть кэш циклических ссылок и ограничение глубины 16 (`maxDepth`); при превышении подставляется `nil` с предупреждением.

    **`SYNCED` (`LuaSyncedTable`).** Таблица создаётся в `CUnsyncedLuaHandle::Init` через `LuaSyncedTable::PushEntries`. `SyncTableIndex` на каждое чтение вызывает `CopyData` из synced-состояния; результат получает защитную метатаблицу с `__newindex`/`__metatable`, запрещающими запись и доступ к метатаблице.

    **`CallAsTeam` (`LuaHandleSynced`).** Регистрируется глобально в обоих split-контекстах (`LuaHandleSynced.cpp:113`, `:495`, `:2548-2563`). Принимает `TeamID` или таблицу `{ctrl, read, select}`, проверяет диапазон `MinSpecialTeam..ActiveTeams()`, сохраняет старые права, выполняет функцию через `lua_pcall` и восстанавливает права даже при ошибке.

    **Межсостоятельные вызовы (`LuaInterCall`).** `LuaInterCall::PushCallHandler` создаёт в `Script` поля `LuaRules`, `LuaGaia`, `LuaUI`; userdata имеет `__index` (C-замыкание `HandleXCall`) и `__call` (`CallHook`/`HasXCall`), `__metatable = "can't touch this"`. `GetLuaHandle` выбирает synced/unsynced половину по `GetHandleSynced(L)`. `XCall` при совпадении `lua_State` вызывает функцию напрямую, иначе копирует аргументы и возвраты через `CopyData`.

    **Ошибки synced.** `RunCallInTraceback` логирует `[<handle>::RunCallInTraceback] error=... trace=...`; для `LUA_ERRRUN` в synced добавляется запись в клиентский netlog.

??? info "Источники и проверка достоверности"
    Все ссылки ведут на commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

    - Базовый принцип и изоляция: [LuaREADME.txt:1-24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaREADME.txt#L1), [LuaREADME.txt:17-24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaREADME.txt#L17), [LuaHandleSynced.cpp:2405-2473](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2405), [LuaHandleSynced.cpp:88-165](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L88), [LuaHandleSynced.cpp:439-474](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L439), [LuaHandleSynced.cpp:96-144](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L96), [LuaHandleSynced.cpp:509-512](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L509).
    - `Script.GetSynced` и `gadgets.lua`: [LuaHandle.cpp:4570-4578](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4570), [gadgets.lua:95-99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L95).
    - `SYNCED`: [LuaHandleSynced.cpp:120](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L120), [LuaSyncedTable.cpp:18-53](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedTable.cpp#L18), [LuaSyncedTable.cpp:37-67](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedTable.cpp#L37), [LuaSyncedTable.cpp:73-108](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedTable.cpp#L73), [LuaSyncedTable.cpp:92-108](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedTable.cpp#L92), [LuaUtils.cpp:39-133](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L39).
    - `SendToUnsynced`/`RecvFromSynced`: [LuaHandleSynced.cpp:493-495](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L493), [LuaHandleSynced.cpp:2022-2059](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2022), [LuaHandleSynced.cpp:193-200](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L193), [LuaHandleSynced.cpp:2038-2041](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2038), [LuaHandleSynced.cpp:2043-2056](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2043), [LuaHandleSynced.cpp:2058-2059](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2058), [LuaHandleSynced.cpp:184-201](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L184), [LuaUtils.cpp:51-133](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L51), [gadgets.lua:912-921](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L912), [wupget.md:42-54](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/wupget.md#L42).
    - `CallAsTeam`: [LuaHandleSynced.cpp:113](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L113), [LuaHandleSynced.cpp:495](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L495), [LuaHandleSynced.cpp:2548-2653](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2548), [LuaHandleSynced.cpp:2563-2631](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2563), [LuaHandleSynced.cpp:2580-2583](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2580), [LuaHandleSynced.cpp:2585-2593](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2585), [LuaHandleSynced.cpp:2595-2631](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2595), [LuaHandleSynced.cpp:2633-2652](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2633), [LuaHandleSynced.cpp:2634-2652](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2634), [EventClient.h:60-64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/EventClient.h#L60), [LuaHandle.cpp:4536-4539](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4536).
    - Права: [LuaREADME.txt:27-34](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaREADME.txt#L27), [LuaHandleSynced.cpp:2462-2473](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2462), [LuaRules.cpp:67-70](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L67), [LuaGaia.cpp:63-66](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.cpp#L63), [LuaHandleSynced.h:241-252](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.h#L241), [LuaUI.cpp:247-261](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L247), [LuaUI.cpp:81](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L81), [Game.cpp:1731](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1731), [LuaHandle.cpp:2572-2577](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2572).
    - Влияние прав на чтение: [LuaSyncedRead.cpp:2443-2505](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2443), [LuaUtils.cpp:1877-1891](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L1877), [LuaSyncedRead.cpp:645-656](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L645), [LuaUtils.h:490-498](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.h#L490), [LuaSyncedCtrl.cpp:427-430](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L427).
    - Сообщения и `XCall`: [LuaUnsyncedCtrl.cpp:3834-3907](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3834), [LuaUnsyncedCtrl.cpp:3859-3895](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3859), [LuaUnsyncedCtrl.cpp:3898-3907](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3898), [LuaHandle.cpp:2431-2564](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2431), [LuaHandle.cpp:2517-2564](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2517), [LuaHandle.cpp:2525-2551](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2525), [LuaInterCall.cpp:58-150](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInterCall.cpp#L58), [LuaInterCall.cpp:131-150](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInterCall.cpp#L131), [LuaHandle.cpp:302-348](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L302), [LuaHandle.cpp:338-343](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L338), [wupget.md:29-29](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/wupget.md#L29).
    - Desync-риски: [LuaHandleSynced.cpp:1963-2008](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1963), [LuaVFS.cpp:253-260](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L253), [LuaHandleSynced.cpp:2035-2060](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2035), [LuaHandleSynced.cpp:470-474](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L470), [LuaHandle.cpp:461-466](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L461), [luaconf.h:511-514](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L511), [LuaUser.cpp:488-605](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaUser.cpp#L488).
    - Runtime-факты: `reports/runtime/probe-lua-facts.log`.

## См. также

- [contexts-overview.md](contexts-overview.md) — карта всех контекстов.
- [luarules.md](luarules.md) — `LuaRules` и гаджеты.
- [lua-cpp-interaction.md](lua-cpp-interaction.md) — `XCall`, `LuaInterCall` и регистрация C-функций.
- [sandboxing-security.md](sandboxing-security.md) — песочница и доверие к unsynced-коду.
- [limitations.md](limitations.md) — сводка ограничений языка и API.
