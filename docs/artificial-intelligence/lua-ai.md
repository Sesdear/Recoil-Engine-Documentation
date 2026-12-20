# Lua AI

Страница объясняет, как в Recoil Engine `2026.11.11` устроен Lua AI: это не отдельная библиотека и не процесс, а **имя**, зарегистрированное модом в `LuaAI.lua`; если команда управляется таким AI, движок не создаёт внешний AI-контекст, а логика пишется в synced `LuaRules` и обычно проверяет `Spring.GetTeamLuaAI(teamID)`. Здесь описаны формат `LuaAI.lua`, назначение через стартовый скрипт, Lua API, архитектура логики, пример и ограничения; C++-цепочка загрузки и источники — в закрытых блоках.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Lua AI — это не отдельная библиотека/процесс, а **имя**, зарегистрированное модом в `LuaAI.lua`; если команда управляется таким AI, движок не создаёт внешний AI-контекст, а логика должна быть реализована в synced `LuaRules` (обычно гаджеты проверяют `Spring.GetTeamLuaAI(teamID)`).

## Как движок распознаёт Lua AI

```mermaid
flowchart TD
    L["LuaAI.lua в корне мода<br/>(строка или таблица {name, desc, version})"] --> P["CLuaAIImplHandler::LoadInfoItems"]
    P --> S["CSkirmishAIHandler::LoadPreGame<br/>luaAIShortNames.insert(shortName)"]
    S --> C["CompleteSkirmishAI / IsLuaAI<br/>isLuaAI = luaAIShortNames.find(shortName)"]
    C --> R["CreateSkirmishAI: если isLuaAI →<br/>SKIRMAISTATE_ALIVE, wrapper не создаётся"]
    R --> G["LuaRules: Spring.GetTeamLuaAI(teamID)"]
    G --> B["Бот-логика в synced Lua:<br/>GameFrame, события, GiveOrderToUnit и т. д."]
```

1. `CLuaAIImplHandler::LoadInfoItems` парсит `LuaAI.lua` через `LuaParser("LuaAI.lua", SPRING_VFS_MOD_BASE, SPRING_VFS_MOD_BASE)` ([`rts/ExternalAI/LuaAIImplHandler.cpp#L25-L91`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/LuaAIImplHandler.cpp#L25-L91), `VERIFIED_SOURCE`). Если файла нет или парсер не выполнился — это не ошибка, список пуст.
2. Формат `LuaAI.lua` — корневая таблица-массив с индексами 1..N:
   - элемент-строка → `shortName = строка`, `description = "(please see game description, forum or homepage)"`, `version` остаётся **пустой строкой**;
   - элемент-таблица → поля `name` (обязательно), `desc` (по умолчанию `name`), `version` (по умолчанию `"<not-versioned>"`).
3. `CSkirmishAIHandler::LoadPreGame` собирает `luaAIShortNames` из всех `InfoItem` с ключом `shortName` и затем вызывает `CompleteSkirmishAI(i)` ([`SkirmishAIHandler.cpp#L93-L117`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIHandler.cpp#L93-L117), `VERIFIED_SOURCE`).
4. `IsLuaAI(aiData)` — `luaAIShortNames.find(aiData.shortName) != end` ([`SkirmishAIHandler.h#L182`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIHandler.h#L182), `VERIFIED_SOURCE`). `CompleteSkirmishAI` при `isLuaAI == true` не заполняет опции C AI и выходит ([`SkirmishAIHandler.cpp#L345-L358`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIHandler.cpp#L345-L358), `VERIFIED_SOURCE`).
5. `CEngineOutHandler::CreateSkirmishAI` при `aiData->isLuaAI` **ничего не создаёт** — только отправляет `SKIRMAISTATE_ALIVE` и возвращает управление ([`EngineOutHandler.cpp#L523-L537`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L523-L537), `VERIFIED_SOURCE`). `CSkirmishAIHandler::PostLoadSkirmishAI` также пропускает LuaAI ([`SkirmishAIHandler.cpp#L231-L236`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIHandler.cpp#L231-L236), `VERIFIED_SOURCE`).

### Пример `LuaAI.lua`

```lua
-- LuaAI.lua в корне мода (иллюстративно; не запускалось)
return {
    { name = "myLuaAI", version = "1.0", desc = "Simple Lua-controlled AI" },
    -- можно и строкой: "anotherLuaAI"
}
```

Имя `shortName` должно совпадать с `ShortName` в `[AI0]` стартового скрипта (`[AI0] { ShortName=myLuaAI; ... }`), с `LuaAI=myLuaAI` в секции `[TEAM]` или с `ShortName` внешнего AI при создании через лобби/`[AI]` (в стартовом скрипте: `LuaAI=name` в секции `[TEAM]` — [`doc/StartScriptFormat.txt#L90-L107`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/StartScriptFormat.txt#L90-L107), `VERIFIED_SOURCE`). Готовый пример формата и запуска — [проект 23](../projects/23-simple-game-ai.md).

## API для Lua AI

| API | Поведение | Источник | Статус |
|---|---|---|---|
| `Spring.GetTeamLuaAI(teamID)` | Возвращает `shortName` первого Lua AI команды; если Lua AI у команды нет — **не возвращает значений** (`nil` в Lua), а не пустую строку. Если команда невалидна (`ParseTeam`) — тоже ничего | [`LuaSyncedRead.cpp#L2129-L2159`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2129-L2159), [`LuaSyncedRead.cpp#L172`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L172) | `VERIFIED_SOURCE` (doc `PARTIAL`: `@return string`, фактически может быть ничего) |
| `VFS.GetAvailableAIs([gameArchiveName, mapArchiveName])` | Возвращает массив `AIInfo` `{shortName, version, isLuaAI}`: сначала элементы из `LuaAI.lua` (текущего мода/архивов), затем внешние Skirmish AI из `aiLibManager` | [`LuaArchive.cpp#L300-L382`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L300-L382) | `VERIFIED_SOURCE` |
| `Spring.GetTeamInfo(teamID)` | 4-й возврат `hasAI`: `skirmishAIHandler.HasSkirmishAIsInTeam(teamID)` — будет `true` и для LuaAI (у команды есть запись AI), но это не различает LuaAI и внешний AI; используйте `GetTeamLuaAI` | [`LuaSyncedRead.cpp#L1773-L1814`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1773-L1814) | `VERIFIED_SOURCE` |
| `Spring.SetTeamLuaAI(teamID, name)` | **Не существует**; LuaAI назначается только стартовым скриптом/лобби до старта; в рантайме можно лишь эмулировать поведение своим Lua-кодом | Нет в `LuaSyncedCtrl.cpp` | `UNSUPPORTED` |
| `Spring.SendSkirmishAIMessage(aiTeam, message)` | Unsynced: отправляет `EVENT_LUA_MESSAGE` внешним Skirmish AI команды (для LuaAI wrapper отсутствует — сообщение никто не обработает, если вы не читаете его иначе) | [`LuaUnsyncedCtrl.cpp#L4424-L4450`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4424-L4450) | `VERIFIED_SOURCE` |

> **Нюанс `nil` vs `""`:** базовый `game_end.lua` проверяет `if GetTeamLuaAI(teamID) ~= "" then` ([`game_end.lua#L126-L139`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_end.lua#L126-L139), `VERIFIED_SOURCE`). В Lua `nil ~= ""` истинно, поэтому для команды без LuaAI это условие технически может сработать; проверяйте результат явно:
> ```lua
> local name = Spring.GetTeamLuaAI(teamID)
> if name ~= nil and name ~= "" then ... end
> ```
> (Поведение базового `game_end.lua` с nil — наблюдение по исходнику; `PARTIAL`, требует проверки в рантайме.)

## Архитектура Lua AI в `LuaRules`

Lua AI работает целиком в synced-контексте, поэтому:

- выполняется на всех клиентах и в headless-сервере, детерминированно (каждый клиент считает одинаково);
- имеет доступ ко всему synced Lua API: `Spring.GetAllUnits`, `GetTeamResources`, `GetUnitPosition`, `GiveOrderToUnit`, `SetTeamRulesParam`, `SetUnitRulesParam`, `SetUnitBuildSpeed`, `CreateUnit` (при необходимости), `AllowCommand` и т. д.;
- не имеет отдельного `AIInfo.lua`/`AIOptions.lua`; параметры задаются через `ModOptions`/`TeamRulesParam`/стартовый скрипт (`LuaAI=name` только выбирает имя);
- состояние хранится в Lua-таблицах `LuaRules`/гаджета; `.ssf` сохраняет состояние `LuaRules` автоматически; для `.slsf` нужен `Callins:Save`/`Load` (см. [../game-mechanics/missions-campaigns-save.md](../game-mechanics/missions-campaigns-save.md));
- Lua AI не получает `EVENT_*` внешнего AI; подписывайтесь на обычные Lua call-in'ы (`GameFrame`, `UnitCreated`, `UnitFinished`, `UnitDestroyed`, `UnitDamaged`, `UnitTaken`, `UnitGiven`, `RecvLuaMsg` и т. п.);
- вызовы `Spring.GetTeamLuaAI` доступны в synced-контексте; в UI используйте `TeamRulesParam`/`GameRulesParam` или `Spring.GetAIInfo`.

```mermaid
flowchart LR
    subgraph LR["LuaRules (synced)"]
        D{"Team controlled by LuaAI?<br/>name = GetTeamLuaAI(team)"}
        E["Экономика: GetTeamResources,<br/>строители, фабрики"]
        M["Военное командование:<br/>GiveOrderToUnit, GUARD/FIGHT"]
        S["Общие знания о карте:<br/>LOS, GetUnitsInCylinder, UnitRulesParam"]
        O["Выдача команд юнитам"]
        D --> E --> O
        D --> M --> O
        D --> S --> O
    end
    O --> C["CCommandAI юнитов (native)"]
    C --> W["Симуляция"]
```

### Пример: каркас Lua AI в `LuaRules`

```lua
-- Иллюстративно; не запускалось в движке.
-- LuaRules/main.lua (или гаджет: function gadget:GameFrame ...).
-- Бот для команды, у которой в стартовом скрипте LuaAI=myLuaAI.

local aiTeams = {}          -- teamID -> shortName
local builders = {}         -- teamID -> { [unitID] = true }
local factories = {}        -- teamID -> { [unitID] = true }
local tick = 0

local function isLuaAITeam(teamID)
    local name = Spring.GetTeamLuaAI(teamID)
    return name ~= nil and name ~= ""
end

function Initialize()
    for _, teamID in ipairs(Spring.GetTeamList()) do
        if isLuaAITeam(teamID) then
            aiTeams[teamID] = Spring.GetTeamLuaAI(teamID)
            builders[teamID] = {}
            factories[teamID] = {}
            Spring.SetTeamRulesParam(teamID, "luaAI", aiTeams[teamID])
        end
    end
end

local function trackUnit(unitID, unitDefID, teamID)
    if not aiTeams[teamID] then return end
    local ud = UnitDefs[unitDefID]
    if not ud then return end
    if ud.isBuilder() and ud.canMove then
        builders[teamID][unitID] = true
    end
    if ud.isFactory() then
        factories[teamID][unitID] = true
    end
end

function UnitFinished(unitID, unitDefID, teamID)
    trackUnit(unitID, unitDefID, teamID)
end

function UnitGiven(unitID, unitDefID, newTeam, oldTeam)
    if builders[oldTeam] then builders[oldTeam][unitID] = nil end
    if factories[oldTeam] then factories[oldTeam][unitID] = nil end
    trackUnit(unitID, unitDefID, newTeam)
end

function UnitDestroyed(unitID, unitDefID, teamID)
    if builders[teamID] then builders[teamID][unitID] = nil end
    if factories[teamID] then factories[teamID][unitID] = nil end
end

local function pickBuilder(teamID)
    for unitID in pairs(builders[teamID]) do
        if Spring.ValidUnitID(unitID) then
            return unitID
        end
    end
    return nil
end

local function pickFactory(teamID)
    for unitID in pairs(factories[teamID]) do
        if Spring.ValidUnitID(unitID) then
            return unitID
        end
    end
    return nil
end

local function countQueuedUnit(factoryID, unitDefID)
    local counts = Spring.GetFactoryCounts(factoryID)
    if not counts then return 0 end
    local total = 0
    for i = 1, counts.n or 0 do
        total = total + (counts[i][-unitDefID] or 0)
    end
    return total
end

local function runTeamAI(teamID)
    -- Пример: строить танки на фабрике и посылать строителя расширять базу.
    local factoryID = pickFactory(teamID)
    if factoryID then
        local tankDef = UnitDefNames["tank"]
        if tankDef and countQueuedUnit(factoryID, tankDef.id) < 5 then
            Spring.GiveOrderToUnit(factoryID, -tankDef.id, {}, 0)
        end
    end

    local builderID = pickBuilder(teamID)
    if builderID then
        local def = UnitDefNames["solar"]
        local x, _, z = Spring.GetUnitPosition(builderID)
        if def and x and z then
            -- Простая точка рядом со строителем; в реальном боте нужна проверка
            -- Spring.TestBuildOrder/Pos2BuildPos и свободного места.
            local bx, by, bz = Spring.Pos2BuildPos(def.id, x + 120, 0, z + 120, 0)
            Spring.GiveOrderToUnit(builderID, -def.id, { bx, by, bz, 0 }, 0)
        end
    end
end

function GameFrame(frame)
    tick = tick + 1
    if frame % 30 ~= 0 then return end   -- раз в секунду (GAME_SPEED = 30)
    for teamID in pairs(aiTeams) do
        runTeamAI(teamID)
    end
end
```

Этот пример намеренно минимален и не запускался; он показывает точки интеграции. В реальном боте нужны:

- проверки `Spring.TestBuildOrder`/`TestBuildOrderOverlap`, лимитов `maxThisUnit`, ресурсов и очередей (см. [../construction/index.md](../construction/index.md), [../construction/factories-and-queues.md](../construction/factories-and-queues.md));
- обработка `AllowCommand`/запретов мода (Lua AI не обходит `Allow*` других гаджетов, если они возвращают `false` по цепочке);
- учёт `GameFrame` троттлинга и кэширование `UnitDefs`/списков юнитов (см. [performance.md](performance.md));
- `Initialize`/`GameStart`/`GameLoaded`: при загрузке `.ssf` Lua-состояние восстанавливается, `Initialize` может не вызываться заново (проверяйте жизненный цикл гаджета; для `.slsf` используйте `Save`/`Load`).

> **Важно о `UnitDefs`:** `ud.isBuilder` и `ud.isFactory` в Lua — это **функции-предикаты**, а не boolean-поля. В примере они вызываются как `ud.isBuilder()` и `ud.isFactory()`. Если написать `if ud.isBuilder then`, условие всегда будет истинным.

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `LuaAI.lua` `name` | string | — | `shortName` Lua AI; обязателен для элемента-таблицы | `name = "myLuaAI"` |
| `LuaAI.lua` `desc` | string | `name` | Описание AI | `desc = "Simple Lua-controlled AI"` |
| `LuaAI.lua` `version` | string | `"<not-versioned>"` (строка → `""`) | Версия AI | `version = "1.0"` |
| `[AI0] ShortName` / `[TEAM] LuaAI` | string | — | Назначение Lua AI команде в стартовом скрипте | `ShortName=myLuaAI` / `LuaAI=myLuaAI` |
| `[AI0] Team` | int | — | Команда AI | `Team=1` |
| `GetTeamLuaAI(teamID)` | возврат | `nil` при отсутствии Lua AI | Имя Lua AI команды | `local name = Spring.GetTeamLuaAI(teamID)` |
| `VFS.GetAvailableAIs` | table | — | Список `AIInfo` с `shortName`, `version`, `isLuaAI` | `for _, ai in ipairs(VFS.GetAvailableAIs()) do ... end` |
| `tick` / интервал `GameFrame` | int | — | Троттлинг логики (30 кадров = 1 с при `Game.gameSpeed = 30`) | `if frame % 30 ~= 0 then return end` |
| `GetFactoryCounts` | table | — | Массив групп с полем `n` | `counts[i][-unitDefID]` |
| `Script.DelayByFrames(delay, fn)` | функция | — | Отложенный вызов без опроса `GameFrame`; задержка > 0, сериализуется в `.ssf` | `Script.DelayByFrames(150, fn)` |

## Проверка в игре

1. Создайте `LuaAI.lua` в корне игры и synced-гаджет с логикой AI (ник `myLuaAI`/`SimpleBot` должен совпадать в обоих файлах и в стартовом скрипте).
2. Подготовьте стартовый скрипт с `[AI0] { ShortName=myLuaAI; Host=0; Team=1; }` (см. [../configuration/start-scripts.md](../configuration/start-scripts.md) и [проект 23](../projects/23-simple-game-ai.md)).
3. Запустите игру или `spring-headless` с этим стартовым скриптом; в `infolog.txt` найдите строки вашего гаджета (например, `Initialize`/`GameStart` с найденной AI-командой) и отсутствие Lua-ошибок.
4. Проверьте `VFS.GetAvailableAIs()` из тестового гаджета/UI: в списке должен быть ваш AI с `isLuaAI = true` и версией из `LuaAI.lua`.
5. В игре/логе убедитесь, что бот заказывает юнитов/строит здания и что приказы проходят через `AllowCommand`/`AllowUnitCreation` (попробуйте временно запретить команду и проверьте, что бот её не обходит).
6. Проверьте `Spring.GetTeamLuaAI(teamID)` для команды без Lua AI: должно возвращаться `nil`; для команды с AI — `shortName`.
7. Для проверки сохранения запустите `.ssf`-сохранение/загрузку (Lua-таблицы должны восстановиться) и при необходимости добавьте `Save`/`Load` для `.slsf`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Lua AI не найден в лобби | `LuaAI.lua` лежит не в корне мода/`SPRING_VFS_MOD_BASE`, неверный синтаксис или дубликат имени | Проверьте путь `LuaAI.lua` относительно корня игры, синтаксис (`luac -p`), массив с индексами 1..N и `infolog.txt` |
| Команда не активирует бота | В стартовом скрипте нет `[AI0]`/`[TEAM] LuaAI`, имя не совпадает с `name`, или команда не та | Сравните `ShortName`/`LuaAI` с `name` в `LuaAI.lua`; проверьте `GetTeamLuaAI(teamID)` в гаджете |
| `GetTeamLuaAI` возвращает `nil`, а проверка `~= ""` проходит | При отсутствии Lua AI возвращается `nil`, а не пустая строка | Проверяйте `name ~= nil and name ~= ""`; учитывайте нюанс `game_end.lua` (см. выше) |
| `Spring.SetTeamLuaAI` не найден | Функции нет в API (`UNSUPPORTED`) | Назначайте AI только стартовым скриптом/лобби до старта |
| `/aicontrol` не создаёт Lua AI | Команда явно отклоняет инициализацию Lua AI в середине матча | Используйте стартовый скрипт; `/aicontrol` — для внешних Skirmish AI |
| Версия Lua AI пустая в `VFS.GetAvailableAIs` | Использована строковая форма элемента `LuaAI.lua` | Используйте табличный формат `{ name=..., version=... }` |
| `ud.isBuilder and ud.canMove` всегда истинно | `isBuilder`/`isFactory` — функции, а не bool | Вызывайте `ud.isBuilder()`/`ud.isFactory()` |
| Тяжёлый `GameFrame` тормозит всех клиентов | Synced Lua исполняется на всех клиентах и в headless; логика не троттлится | Проверяйте `frame % N == 0`, кэшируйте списки/`UnitDefs`, используйте события; см. [performance.md](performance.md) |
| Бот обходит запреты мода | Он выдаёт команды напрямую, но `AllowCommand`/`AllowUnitCreation` всё равно вызываются; ошибка в ожидании обхода или в собственных `Allow*` | Помните, что команды AI также проходят `Allow*`; проверяйте возврат `GiveOrderToUnit` (true не гарантирует выполнение) |
| Потеря состояния после `.slsf` | Lua-таблицы не сериализуются старым форматом | Используйте `.ssf` или `Callins:Save`/`Load` |
| `Script.DelayByFrames` с нулевой/отрицательной задержкой | Функция требует положительную задержку и не предназначена для тысяч замыканий | Проверяйте `delay > 0`, используйте умеренное число отложенных вызовов |
| Lua-ошибка в одном клиенте ломает синхронизацию | Synced Lua должен быть детерминирован и одинаков на всех клиентах | Не используйте `os.time`/`os.clock`, unsynced-данные и зависящий от порядка обхода `pairs` вывод; проверяйте ошибки в `infolog.txt` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Загрузка `LuaAI.lua`.** `CLuaAIImplHandler::LoadInfoItems` использует `LuaParser("LuaAI.lua", SPRING_VFS_MOD_BASE, SPRING_VFS_MOD_BASE)`; если файла нет/парсер не выполнился, ошибка не считается фатальной. Для элемента-строки создаётся `InfoItem` с `shortName = строка`, `description = "(please see game description, forum or homepage)"`, `version` пустая; для таблицы — `name` (обязателен), `desc` (default `name`), `version` (default `"<not-versioned>"`) ([`LuaAIImplHandler.cpp#L25-L91`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/LuaAIImplHandler.cpp#L25-L91), `VERIFIED_SOURCE`).

    **`SkirmishAIHandler`.** `LoadPreGame` собирает `luaAIShortNames` из `InfoItem.shortName`, вызывает `CompleteSkirmishAI`; `CompleteSkirmishAI` при `isLuaAI` выходит без заполнения опций C AI; `IsLuaAI` проверяет наличие `shortName` в `luaAIShortNames`; `PostLoadSkirmishAI` пропускает LuaAI ([`SkirmishAIHandler.cpp#L93-L117`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIHandler.cpp#L93-L117), [`SkirmishAIHandler.cpp#L231-L236`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIHandler.cpp#L231-L236), [`SkirmishAIHandler.cpp#L345-L358`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIHandler.cpp#L345-L358), [`SkirmishAIHandler.h#L182`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIHandler.h#L182), `VERIFIED_SOURCE`).

    **`CEngineOutHandler`.** При `aiData->isLuaAI` `CreateSkirmishAI` отправляет `SKIRMAISTATE_ALIVE` и возвращает управление, не создавая `CSkirmishAIWrapper` ([`EngineOutHandler.cpp#L523-L537`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L523-L537), `VERIFIED_SOURCE`). Следовательно, Lua AI не получает `EVENT_*` внешнего AI; его «цикл» — `GameFrame` и другие synced call-in'ы.

    **`GetTeamLuaAI`.** `LuaSyncedRead::GetTeamLuaAI` проверяет команду через `ParseTeam` и ищет в `skirmishAIHandler` AI с `isLuaAI`; при отсутствии возвращает 0 значений (в Lua — `nil`), при невалидной команде — тоже ([`LuaSyncedRead.cpp#L172`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L172), [`LuaSyncedRead.cpp#L2129-L2159`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2129-L2159), `VERIFIED_SOURCE`).

    **`Script.DelayByFrames`.** Регистрируется в LuaHandle; задержка должна быть положительной, функция хранится по номеру кадра и сериализуется в `.ssf` через `delayedCallsByFrame` ([`LuaHandle.cpp#L4681-L4708`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4681-L4708), `VERIFIED_SOURCE`).

??? info "Источники и проверка достоверности"

    - Загрузка и распознавание Lua AI: [`LuaAIImplHandler.cpp#L25-L91`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/LuaAIImplHandler.cpp#L25-L91), [`SkirmishAIHandler.cpp#L93-L117`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIHandler.cpp#L93-L117), [`SkirmishAIHandler.cpp#L231-L236`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIHandler.cpp#L231-L236), [`SkirmishAIHandler.cpp#L345-L358`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIHandler.cpp#L345-L358), [`SkirmishAIHandler.h#L182`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIHandler.h#L182), [`EngineOutHandler.cpp#L523-L537`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L523-L537).
    - API: [`LuaSyncedRead.cpp#L172`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L172), [`LuaSyncedRead.cpp#L1773-L1814`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1773-L1814), [`LuaSyncedRead.cpp#L2129-L2159`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2129-L2159), [`LuaArchive.cpp#L300-L382`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L300-L382), [`LuaUnsyncedCtrl.cpp#L4424-L4450`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4424-L4450), [`LuaHandle.cpp#L4681-L4708`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4681-L4708), [`doc/StartScriptFormat.txt#L90-L107`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/StartScriptFormat.txt#L90-L107).
    - `VERIFIED_SOURCE`: загрузка, API и ограничения подтверждены по pinned-исходникам; `PARTIAL`: пример-каркас Lua AI иллюстративный и в движке не запускался; пример исправлен на вызовы `ud.isBuilder()`/`ud.isFactory()` вместо boolean-полей.

## Связанные материалы

- [index.md](index.md), [skirmish-ai.md](skirmish-ai.md), [unit-ai.md](unit-ai.md), [bot-examples.md](bot-examples.md), [performance.md](performance.md).
- [../tutorials/08-ai-opponent.md](../tutorials/08-ai-opponent.md) — synced-гаджет-бот.
- [../projects/23-simple-game-ai.md](../projects/23-simple-game-ai.md) — готовый Lua AI `SimpleBot`.
- [../game-mechanics/factions.md](../game-mechanics/factions.md) — стороны/стартовый юнит.
- [../game-mechanics/victory-modes.md](../game-mechanics/victory-modes.md) — `game_end.lua` и `GetTeamLuaAI`.
- [../game-mechanics/custom-commands-and-events.md](../game-mechanics/custom-commands-and-events.md) — команды, `AllowCommand`.
- [../configuration/start-scripts.md](../configuration/start-scripts.md) — `[TEAM] LuaAI=`.

## Следующий шаг

[Unit AI: встроенное поведение юнитов →](unit-ai.md)
