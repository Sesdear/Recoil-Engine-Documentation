# Lua AI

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

Имя `shortName` должно совпадать с `LuaAI` в стартовом скрипте (`[TEAMx] LuaAI=myLuaAI`) или с `ShortName` внешнего AI при создании через лобби/`[AI]` (в стартовом скрипте: `LuaAI=name` в секции `[TEAM]` — [`doc/StartScriptFormat.txt#L90-L107`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/StartScriptFormat.txt#L90-L107), `VERIFIED_SOURCE`).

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
    if ud.isBuilder and ud.canMove then
        builders[teamID][unitID] = true
    end
    if ud.isFactory then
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

## Отличия Lua AI от внешнего Skirmish AI

| Аспект | Lua AI | Внешний Skirmish AI (`C 0.1`) |
|---|---|---|
| Где исполняется | Synced `LuaRules` на всех клиентах/сервере | Разделяемая библиотека на хосте игрока (локальный клиент/сервер) |
| Регистрация | `LuaAI.lua` (корень мода), имя в `[TEAM] LuaAI=` | `AIInfo.lua` в `AI/Skirmish/<Name>/<Version>/`, интерфейс `C 0.1` |
| События | Lua call-in'ы (`GameFrame`, `UnitCreated`, ...) | `EVENT_*` + `handleEvent` |
| Доступ к состоянию | Полный synced Lua API | Только `SSkirmishAICallback` (read-only снимок) + команды |
| Детерминизм | Обязателен (как любой synced Lua) | Ответственность AI; читы/недетерминизм ломают синхронизацию |
| Отладка | `Spring.Echo`, `infolog`, Lua-ошибки | Логи AI (`Log_log`), `infolog.txt`, отдельная библиотека |
| Сохранение | Lua state в `.ssf`; `Save`/`Load` для `.slsf` | `EVENT_SAVE`/`EVENT_LOAD` + `loadSupported=yes` |
| Готовые примеры | Пишется модом | `NullAI`, `CppTestAI` в исходниках; `BARb`, `CircuitAI`, `CampaignAI` в рантайме |

## Ограничения

- **Нельзя назначить Lua AI в рантайме** (`Spring.SetTeamLuaAI` отсутствует — `UNSUPPORTED`); стартовый скрипт/лобби должны указать `LuaAI=name` в `[TEAM]` (или `ShortName` AI с тем же именем).
- **Lua AI не изолирован в отдельном потоке/процессе**; тяжёлые вычисления в `GameFrame` напрямую увеличивают время симуляции на всех клиентах. Используйте троттлинг, кэш и `Script.DelayByFrames` для отложенных задач ([`LuaHandle.cpp#L4681-L4708`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4681-L4708), `VERIFIED_SOURCE`).
- **`LuaAI.lua` читается из `SPRING_VFS_MOD_BASE`**; если файла нет, Lua AI молча отсутствуют. Для карт-специфичных Lua AI проверьте, попадает ли `LuaAI.lua` карты в VFS режим `MOD_BASE` в вашем случае (в `LoadInfoItems` явно указан `SPRING_VFS_MOD_BASE` — `VERIFIED_SOURCE`, поведение с map-архивами `PARTIAL`).
- **Версия из строковой формы `LuaAI.lua` пустая:** если нужна версия в `VFS.GetAvailableAIs`, используйте табличный формат `{name=..., version=...}`.

## Связанные разделы

- [index.md](index.md), [skirmish-ai.md](skirmish-ai.md), [unit-ai.md](unit-ai.md), [bot-examples.md](bot-examples.md), [performance.md](performance.md).
- [../game-mechanics/factions.md](../game-mechanics/factions.md) — стороны/стартовый юнит.
- [../game-mechanics/victory-modes.md](../game-mechanics/victory-modes.md) — `game_end.lua` и `GetTeamLuaAI`.
- [../game-mechanics/custom-commands-and-events.md](../game-mechanics/custom-commands-and-events.md) — команды, `AllowCommand`.
- [../configuration/start-scripts.md](../configuration/start-scripts.md) — `[TEAM] LuaAI=`.
