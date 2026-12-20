# Искусственный интеллект

Начните с бота, который умеет отдать один приказ в тестовой игре. Проверьте, что бот назначен нужной команде и управляет её юнитом. Сбор ресурсов и выбор целей добавляйте после этой проверки.

Этот раздел объясняет, как в Recoil Engine `2026.11.11` устроены ИИ-подсистемы: встроенное поведение юнитов (Unit AI), внешние Skirmish AI через интерфейс `C 0.1` и Lua AI, а также производительность AI. Сначала вы соберёте простого автоматического противника на Lua (в духе [урока 08](../tutorials/08-ai-opponent.md) и [проекта 23](../projects/23-simple-game-ai.md)), проверите его в игре и разберёте ограничения, затем найдёте карту остальных страниц раздела.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для архитектуры движка (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`), `VERIFIED_RUNTIME` для состава установленных AI-интерфейсов/библиотек (инвентаризация `inventory/runtime/skirmish-ais.txt`, `ai-interfaces.txt`). Примеры кода — иллюстративные (в движке отдельно не запускались); готовый headless-прогон Lua AI есть у [проекта 23](../projects/23-simple-game-ai.md).

## Что это такое

В Recoil Engine под «AI» понимаются два разных уровня:

1. **Unit AI (`CCommandAI` и наследники)** — встроенное поведение каждого юнита: очередь команд, автонаведение, движение, стройка, ремонт, захват, очередь фабрики. Это не «бот» и не настраивается внешним AI напрямую: внешний AI и Lua лишь выдают юнитам команды и могут влиять на них через `Allow*` call-in'ы/`UnitRulesParam`.
2. **Skirmish AI (AI команды/игрока)** — контроллер, который принимает решения за команду. В `2026.11.11` есть два вида:
   - **внешний (native) Skirmish AI** — разделяемая библиотека (`libSkirmishAI.so`/`SkirmishAI.dll`), загружаемая через интерфейс `C 0.1`; получает события и вызывает callback-функции движка;
   - **Lua AI** — имя, объявленное в `LuaAI.lua` мода; отдельного процесса/потока/библиотеки нет — логика пишется в `LuaRules` (synced), а движок лишь помечает команду как управляемую Lua AI.

## Зачем это нужно

Представьте локальный матч, где игроку нужен противник:

- сам по себе движок не имеет игрового AI (кроме тестовых `NullAI`/`CppTestAI` и устанавливаемых отдельно библиотек);
- проще всего сделать **детерминированного Lua-бота**: synced-гаджет читает состояние команд, создаёт юнитов или заказывает их на фабрике, отдаёт `Spring.GiveOrderToUnit` и не требует сборки C++;
- если нужен полноценный бот с собственными алгоритмами на C++/другом языке, подключается внешний Skirmish AI через интерфейс `C 0.1` и события `EVENT_*`.

Lua AI синхронизируется как часть игры, не требует внешних библиотек и легко отлаживается через `Spring.Echo`/`infolog.txt`, но должен быть детерминированным и работать на всех клиентах.

## Как это работает

Высокоуровневая схема:

```mermaid
flowchart LR
    subgraph Rules["LuaRules (synced)"]
        LUA["Lua-бот / Lua AI:<br/>GameFrame, события,<br/>GiveOrderToUnit, Allow*"]
    end
    LAI["LuaAI.lua<br/>(имена Lua AI)"] --> H["SkirmishAIHandler"]
    START["Стартовый скрипт<br/>[AI0] ShortName=..."] --> H
    H -->|"isLuaAI"| LUA
    EXT["Внешний Skirmish AI<br/>libSkirmishAI.so + AIInfo.lua"] -->|"интерфейс C 0.1"| W["CSkirmishAIWrapper<br/>+ SSkirmishAICallback"]
    W -->|"EVENT_* каждый кадр/события"| EXT
    EXT -->|"Engine_handleCommand"| EOH["CEngineOutHandler"]
    LUA -->|"Spring.GiveOrderToUnit"| CAI["CCommandAI юнитов<br/>(Unit AI)"]
    EOH --> CAI
    CAI --> SIM["Симуляция CUnit"]
```

Ключевые факты:

- **Выбор Unit AI** полностью определяется `UnitDef`: фабрика (`IsFactoryUnit`) → `CFactoryCAI`; мобильный/статический строитель → `CBuilderCAI`; strafing-air (истребитель/бомбардировщик) → `CAirCAI`; остальные самолёты, наземные юниты и транспорты → `CMobileCAI`; иначе базовый `CCommandAI` ([`UnitLoader.cpp#L44-L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitLoader.cpp#L44-L70), `VERIFIED_SOURCE`).
- **Классов `CGroundCAI`, `CUnitAI`, `CGlobalAI` в исходниках `2026.11.11` нет**; если они встречаются в старых описаниях/инвентаризациях — это устаревшие имена (`UNSUPPORTED`/`REMOVED` в данной версии; проверено по `rts/Sim/Units/CommandAI/*.h`).
- **Интерфейс внешних AI в движке один — `C 0.1`** (`shortName = "C"`, `version = "0.1"`, `supportedLanguages = "C, C++"`, `supportsLookup = false`) ([`AI/Interfaces/C/data/InterfaceInfo.lua#L16-L50`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Interfaces/C/data/InterfaceInfo.lua#L16-L50), `VERIFIED_SOURCE`). Нативных интерфейсов Java/Python/JS в этой версии нет: для них потребуется собственная библиотека-интерфейс или внешний bridge (`UNSUPPORTED` «из коробки»).
- **Lua AI не создаёт отдельного AI-контекста:** `CEngineOutHandler::CreateSkirmishAI` при `aiData->isLuaAI` только отправляет состояние `SKIRMAISTATE_ALIVE` и возвращает; вся логика — в `LuaRules` ([`EngineOutHandler.cpp#L523-L537`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L523-L537), `VERIFIED_SOURCE`).
- **Внешний AI выполняется на хосте игрока и получает события синхронно в игровом цикле:** `CEngineOutHandler::Update` вызывается из симуляции каждый кадр (около 30 Гц) и вызывает `Update(gs->frameNum)` для каждого активного AI; обработчики событий/команд также вызываются движком напрямую ([`Game.cpp#L1792`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1792), [`EngineOutHandler.cpp#L128-L131`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L128-L131), `VERIFIED_SOURCE`).
- **События врагов фильтруются по LOS/радару** (если не включены cheat-events): `DO_FOR_ENEMY_SKIRMISH_AIS` проверяет `CheatEventsEnabled()` или `IsUnitInLosOrRadarOfAllyTeam`; `getEnemyUnits` без читов отдаёт только врагов в LOS (а `getEnemyUnitsInRadarAndLos` — в LOS/радаре) ([`EngineOutHandler.cpp#L199-L216`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L199-L216), [`SSkirmishAICallbackImpl.cpp#L3797-L3810`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SSkirmishAICallbackImpl.cpp#L3797-L3810), `VERIFIED_SOURCE`).

## Практическая реализация

Сделаем минимального автоматического противника **SimpleBot** как Lua AI (в духе [проекта 23](../projects/23-simple-game-ai.md)), а в пояснениях укажем, как свести его к простому synced-гаджету из [урока 08](../tutorials/08-ai-opponent.md).

Понадобятся:

- `LuaAI.lua` в корне игры — объявляет имя Lua AI `SimpleBot`;
- `LuaRules/Gadgets/simple_bot.lua` — synced-гаджет, который находит команды с `Spring.GetTeamLuaAI(teamID) == "SimpleBot"`, периодически создаёт юнитов и отправляет их в атаку;
- `start-script.txt` — стартовый скрипт с `[AI0] ShortName=SimpleBot; Host=0; Team=1` (при назначении Lua AI через лобби/стартовый скрипт; без него бот не активируется);
- юнит для спавна: `pulse_tank` из [урока 03](../tutorials/03-first-weapon.md) (мобильный танк с оружием; ему нужны `units/pulse_tank.lua`, `weapons/pulse_cannon.lua`, `scripts/pulse_tank.lua`, `gamedata/movedefs.lua`, framework из урока 03) либо готовый стенд проекта 23 (`ai_builder`, `ai_solar`, `ai_factory`, `ai_tank`).

Структура игры:

```text
minimal-game.sdd/
├── LuaAI.lua                         # список Lua AI (SimpleBot)
├── LuaRules/Gadgets/simple_bot.lua   # synced-логика бота
├── units/pulse_tank.lua              # юнит из урока 03 (или свой)
├── weapons/pulse_cannon.lua          # оружие из урока 03
├── scripts/pulse_tank.lua            # Lua unit script из урока 03
├── gamedata/movedefs.lua             # ground_small из урока 03
└── start-script.txt                  # [AI0] ShortName=SimpleBot, Team=1
```

Порядок действий:

1. Убедитесь, что в игре доступен юнит `pulse_tank` из урока 03 (или замените `UNIT_NAME` в гаджете на существующий юнит, например `ai_tank` из проекта 23).
2. Создайте `LuaAI.lua` и `LuaRules/Gadgets/simple_bot.lua` из раздела [«Пример кода»](#пример-кода).
3. Подготовьте `start-script.txt` (фрагмент ниже; полный шаблон — в [`examples/projects/23-simple-game-ai/start-script.txt`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/23-simple-game-ai/start-script.txt)). Замените `<MAP>` на имя карты, а `GameType` — на `name version` вашей игры из `modinfo.lua`.
4. Запустите игру с этим стартовым скриптом (обычный клиент или `spring-headless`) и проверьте `infolog.txt`.
5. Если нужен вариант из [урока 08](../tutorials/08-ai-opponent.md) без `LuaAI.lua`/стартового скрипта: замените поиск команды на фиксированный `BOT_TEAM = 1`, запускайте обычный матч с двумя командами (team 1 должна существовать) и не создавайте `LuaAI.lua`; остальная логика гаджета останется прежней.

### Проверка в игре

**Вариант Lua AI (проект 23 / наш пример):**

```bash
# обычный запуск (хост-игрок + бот)
./spring --isolation --isolation-dir "$DATA_DIR" --write-dir /tmp/recoil-wd \
         "$PWD/start-script.txt"

# headless-проверка (без рендера)
./spring-headless --isolation --isolation-dir "$DATA_DIR" --write-dir /tmp/recoil-wd \
         "$PWD/start-script.txt"
```

Проверьте в `infolog.txt`:

- `[bot] started for team 1` (или строка `[simple-bot] controlling team 1 via LuaAI=SimpleBot` у проекта 23);
- периодические `[bot] spawned pulse_tank <id>`; при `MAX_UNITS = 6` спавн прекращается после 6 юнитов;
- отсутствие ошибок Lua и `Couldn't find UnitDef pulse_tank` (если UnitDef не найден, `UnitDefNames[UNIT_NAME]` будет `nil`, и бот напишет предупреждение);
- команда `/ailist` в чате показывает AI команды 1 (для Lua AI — соответствующее имя/признак);
- юниты бота получают приказ `CMD.FIGHT` к старту вражеской команды/центру карты.

**Вариант простого гаджета (урок 08):** запустите игру без стартового скрипта с двумя командами; в логе должны появиться `[bot] started for team 1` и спавн юнитов, а если команды 1 нет в `GetTeamList()`, бот ничего не сделает.

## Пример кода

### Часть 1. `LuaAI.lua`

```lua
-- LuaAI.lua в корне мода (иллюстративно; не запускалось в движке отдельно).
-- Формат: массив строк или таблиц { name, desc, version }.
-- name (shortName) должен совпадать с ShortName в [AI0] стартового скрипта
-- и с проверкой Spring.GetTeamLuaAI(teamID) в synced-гаджете.
return {
    {
        name    = "SimpleBot",
        version = "0.1.0",
        desc    = "Simple deterministic Lua-controlled AI",
    },
}
```

`CLuaAIImplHandler::LoadInfoItems` читает этот файл из `SPRING_VFS_MOD_BASE`; строковый элемент массива тоже допустим (`"anotherLuaAI"`), но тогда `version` остаётся пустой строкой. Табличный формат с `version` предпочтительнее для `VFS.GetAvailableAIs`.

### Часть 2. Фрагмент `start-script.txt`

```text
[GAME]
{
    MapName=<MAP>;
    GameType=Minimal Recoil Game 0.1.0;
    IsHost=1;
    MyPlayerName=Player;
    NumTeams=2;
    NumAllyTeams=2;
    StartPosType=1;

    [PLAYER0]
    {
        Name=Player;
        Spectator=0;
        Team=0;
    }

    [AI0]
    {
        Name=SimpleBot;
        ShortName=SimpleBot;
        Version=0.1.0;
        Host=0;
        Team=1;
    }

    [TEAM0]
    {
        TeamLeader=0;
        AllyTeam=0;
    }

    [TEAM1]
    {
        TeamLeader=0;
        AllyTeam=1;
    }

    [ALLYTEAM0] { NumAllies=0; }
    [ALLYTEAM1] { NumAllies=0; }
}
```

Скобки/поля `[AI0]` (`ShortName`, `Version`, `Host`, `Team`) связывают AI с командой 1. `ShortName=SimpleBot` совпадает с `name` в `LuaAI.lua`; движок выставляет `isLuaAI = true` для этого AI, но не создаёт C++-wrapper. Для Lua AI **не используется** `/aicontrol` (он его отклоняет) — назначение происходит только стартовым скриптом/лобби до старта.

### Часть 3. Гаджет: метаданные и поиск AI-команд

```lua
-- LuaRules/Gadgets/simple_bot.lua (иллюстративно; не запускалось в движке).
function gadget:GetInfo()
    return {
        name    = "Simple Lua Bot",
        desc    = "Простейший Lua AI: спавнит юнитов и ведёт их к цели",
        author  = "Me",
        date    = "2026",
        license = "GPL-3.0-or-later",
        layer   = 50,
        enabled = true,
    }
end

if not gadgetHandler:IsSyncedCode() then
    return false
end

local AI_NAME = "SimpleBot"
local UNIT_NAME = "pulse_tank"     -- юнит из урока 03; замените на свой
local SPAWN_INTERVAL = 30 * 10     -- 10 секунд при GAME_SPEED = 30
local THINK_INTERVAL = 30          -- раз в секунду
local MAX_UNITS = 6

local aiTeams = {}                 -- teamID -> true
local lastSpawnFrame = {}          -- teamID -> frame

local function isLuaAITeam(teamID)
    local name = Spring.GetTeamLuaAI(teamID)
    return name ~= nil and name ~= "" and name == AI_NAME
end
```

`GetTeamLuaAI(teamID)` возвращает `shortName` первого Lua AI команды; если Lua AI нет — **ничего** (`nil`), а не пустую строку. Поэтому проверяйте `name ~= nil and name ~= ""` явно. В [уроке 08](../tutorials/08-ai-opponent.md) вместо этого используется фиксированный `BOT_TEAM = 1` и гаджет запускается в матче с двумя командами без `LuaAI.lua`.

### Часть 4. Гаджет: поиск цели, спавн и приказы

```lua
local function findEnemyTarget(teamID, x, y, z)
    local myAllyTeam = Spring.GetTeamAllyTeamID(teamID)
    local gaiaTeam = Spring.GetGaiaTeamID()
    local bestX, bestY, bestZ, bestDist = nil, nil, nil, math.huge

    for _, otherTeam in ipairs(Spring.GetTeamList()) do
        if otherTeam ~= teamID and otherTeam ~= gaiaTeam then
            local ally = Spring.GetTeamAllyTeamID(otherTeam)
            if ally ~= myAllyTeam then
                -- Сначала ищем видимые юниты врага (синхронный код видит всех,
                -- поэтому для честного бота можно ограничиться стартовой позицией).
                local units = Spring.GetTeamUnits(otherTeam) or {}
                for _, enemyID in ipairs(units) do
                    local ex, ey, ez = Spring.GetUnitPosition(enemyID)
                    if ex then
                        local dx, dy, dz = ex - x, ey - y, ez - z
                        local dist = dx * dx + dy * dy + dz * dz
                        if dist < bestDist then
                            bestX, bestY, bestZ, bestDist = ex, ey, ez, dist
                        end
                    end
                end
            end
        end
    end

    if bestX then
        return bestX, bestY, bestZ
    end
    -- Врагов не видно — идём к их стартовой позиции или к центру карты.
    for _, otherTeam in ipairs(Spring.GetTeamList()) do
        if otherTeam ~= teamID and otherTeam ~= Spring.GetGaiaTeamID()
           and not Spring.AreTeamsAllied(teamID, otherTeam) then
            local sx, sy, sz = Spring.GetTeamStartPosition(otherTeam)
            if sx then return sx, sy or 0, sz end
        end
    end
    return Game.mapSizeX * 0.5, 0, Game.mapSizeZ * 0.5
end

local function spawnWave(teamID, frame)
    if frame - (lastSpawnFrame[teamID] or -SPAWN_INTERVAL) < SPAWN_INTERVAL then
        return
    end
    local units = Spring.GetTeamUnits(teamID) or {}
    if #units >= MAX_UNITS then
        return
    end
    local x, _, z = Spring.GetTeamStartPosition(teamID)
    if not x or not z then
        return
    end
    local offsets = { { 0, 0 }, { 80, 0 }, { -80, 0 }, { 0, 80 }, { 0, -80 }, { 80, 80 } }
    local off = offsets[(#units % #offsets) + 1]
    local sx, sz = x + off[1], z + off[2]
    local sy = Spring.GetGroundHeight(sx, sz) or 0
    local unitID = Spring.CreateUnit(UNIT_NAME, sx, sy, sz, 0, teamID)
    if unitID then
        lastSpawnFrame[teamID] = frame
        Spring.Echo("[bot] spawned", UNIT_NAME, unitID)
    end
    return unitID
end

local function think(teamID, frame)
    spawnWave(teamID, frame)

    for _, unitID in ipairs(Spring.GetTeamUnits(teamID) or {}) do
        if (Spring.GetUnitCommandCount(unitID) or 0) == 0 then
            local x, y, z = Spring.GetUnitPosition(unitID)
            if x then
                local tx, ty, tz = findEnemyTarget(teamID, x, y, z)
                if tx then
                    Spring.GiveOrderToUnit(unitID, CMD.FIGHT, { tx, ty, tz }, 0)
                end
            end
        end
    end
end

function gadget:Initialize()
    for _, teamID in ipairs(Spring.GetTeamList()) do
        if isLuaAITeam(teamID) then
            aiTeams[teamID] = true
            Spring.Echo("[bot] started for team", teamID)
        end
    end
end

function gadget:GameFrame(frame)
    if frame % THINK_INTERVAL ~= 0 then
        return
    end
    for teamID in pairs(aiTeams) do
        think(teamID, frame)
    end
end
```

Это минимальный учебный бот (прямой спавн через `Spring.CreateUnit`), показывающий точки интеграции: определение команд AI, `GameFrame`-троттлинг, `Spring.CreateUnit`, `GiveOrderToUnit`. В реальной игре вместо бесплатного прямого спавна используйте экономику/фабрику и `Spring.GiveOrderToUnit(factoryID, -unitDefID, {}, 0)` — как в [проекте 23](../projects/23-simple-game-ai.md), где бот проходит состояния `ECO → BUILD → ATTACK`, строит `ai_solar`/`ai_factory`, заказывает `ai_tank` и помогает заводу через `CMD.GUARD`. Полный готовый пример с проверенным headless-логом — в проекте 23; наш фрагмент можно запустить и с фиксированным `BOT_TEAM = 1` по [уроку 08](../tutorials/08-ai-opponent.md).

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `LuaAI.lua` `name` | string | — | `shortName` Lua AI; совпадает с `ShortName` в `[AI0]` и `GetTeamLuaAI` | `name = "SimpleBot"` |
| `LuaAI.lua` `desc` | string | `name` | Описание AI | `desc = "Simple AI"` |
| `LuaAI.lua` `version` | string | `"<not-versioned>"` (строка → `""`) | Версия AI | `version = "0.1.0"` |
| `[AI0] ShortName` | string | — | Имя AI в стартовом скрипте | `ShortName=SimpleBot` |
| `[AI0] Version` | string | — | Версия AI | `Version=0.1.0` |
| `[AI0] Host` | int | — | Индекс игрока-хоста (для внешнего AI; Lua AI не создаёт wrapper) | `Host=0` |
| `[AI0] Team` | int | — | Команда, за которую играет AI | `Team=1` |
| `[TEAM] LuaAI=` | string | — | Альтернативное назначение Lua AI в секции `[TEAM]` | `LuaAI=SimpleBot` |
| `AI_NAME` | string | `"SimpleBot"` в примере | Имя, которое ищет гаджет через `GetTeamLuaAI` | `Spring.GetTeamLuaAI(teamID) == AI_NAME` |
| `UNIT_NAME` | string | `"pulse_tank"` в примере | Имя `UnitDef` для спавна | `Spring.CreateUnit(UNIT_NAME, ...)` |
| `SPAWN_INTERVAL` | int (кадры) | `300` в примере | Интервал спавна (10 с при 30 Гц) | `30 * 10` |
| `THINK_INTERVAL` | int (кадры) | `30` в примере | Частота решений | `if frame % THINK_INTERVAL ~= 0 then return end` |
| `MAX_UNITS` | int | `6` в примере | Лимит юнитов бота | `if #units >= MAX_UNITS then return end` |
| `GetTeamLuaAI(teamID)` | возврат | `nil`, если Lua AI нет | Имя Lua AI команды | `local name = Spring.GetTeamLuaAI(teamID)` |
| `VFS.GetAvailableAIs()` | table | — | Массив `AIInfo {shortName, version, isLuaAI}` | `for _, ai in ipairs(VFS.GetAvailableAIs()) do ... end` |
| `Game.gameSpeed` | int | `30` | Кадров в секунду для расчёта интервалов | `frame % Game.gameSpeed == 0` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Бот не активируется в Lua AI-режиме | Нет `LuaAI.lua` в корне мода, имя не совпадает с `ShortName`, или нет `[AI0]` в стартовом скрипте | Проверьте `name`/`ShortName`, расположение `LuaAI.lua` и лог `no teams with LuaAI=...` |
| `GetTeamLuaAI` возвращает `nil`, а проверка `~= ""` срабатывает | При отсутствии Lua AI функция возвращает `nil`, а не пустую строку | Проверяйте `name ~= nil and name ~= ""`; в `game_end.lua` есть похожий нюанс |
| Попытка назначить Lua AI в рантайме | `Spring.SetTeamLuaAI` не существует (`UNSUPPORTED`) | Задавайте `[AI0] ShortName=...`/`LuaAI=...` в стартовом скрипте/лобби до старта |
| `/aicontrol` не запускает Lua AI | Команда явно отклоняет Lua AI (`currently not supported to initialize Lua AIs mid-game`) | Назначайте Lua AI только стартовым скриптом; `/aicontrol` работает для внешних AI |
| Юнит не спавнится | `UnitDefNames[UNIT_NAME]` равен `nil` (нет юнита/модели), неверное имя или `Spring.CreateUnit` вне synced | Проверьте `infolog.txt` на ошибки `UnitDef`/модели, имя `UNIT_NAME` и что гаджет работает в `IsSyncedCode()` |
| Бот ничего не делает в матче без стартового скрипта (Lua AI-вариант) | В Lua AI-гаджете нет команд с `GetTeamLuaAI == "SimpleBot"` | Либо запускайте стартовый скрипт с `[AI0]`, либо используйте фиксированный `BOT_TEAM = 1` как в уроке 08 |
| `ud.isFactory`/`ud.isBuilder` всегда истинны | В Lua это функции-предикаты, а не bool-поля | Вызывайте `ud.isFactory()`/`ud.isBuilder()` (см. проект 23 и раздел [«ИИ»](lua-ai.md)) |
| Нагрузка/лаги в матче | Логика выполняется каждый кадр, тяжёлые переборы или цикл по всем врагам | Троттлите `GameFrame` (`frame % 30`), кэшируйте списки, обновляйте цели по событиям; см. [performance.md](performance.md) |
| Desync/расхождения в мультиплеере | Использование `os.time`, unsynced-данных, недетерминированного порядка; тяжёлый Lua AI тормозит всех | Работайте только в synced Lua, используйте `GameFrame`/`GetGameFrame()`, `math.random` в synced Lua детерминирован через `gsRNG`, но потребление случайных чисел должно быть одинаковым на всех клиентах |
| Внешний AI не получает врагов | События врагов фильтруются по LOS/радару без cheat-events | Используйте `getEnemyUnitsInRadarAndLos`/разведку, не включайте читы в мультиплеере — [skirmish-ai.md](skirmish-ai.md) |
| Бот не восстанавливает состояние после сохранения | Таблицы Lua AI не сериализуются в `.slsf`; `.ssf` сохраняет Lua state, но внешний AI требует `loadSupported=yes` | Для `.slsf` используйте `Callins:Save`/`Load`; для внешнего AI — `EVENT_SAVE`/`EVENT_LOAD` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Архитектура AI.** Полная схема из исходников:

    ```mermaid
    flowchart TD
        subgraph Engine["Recoil Engine (симуляция)"]
            CMD["CCommandAI / CMobileCAI / CAirCAI /<br/>CBuilderCAI / CFactoryCAI"]
            EOH["CEngineOutHandler"]
            W["CSkirmishAIWrapper<br/>+ SSkirmishAICallback"]
            LH["SkirmishAIHandler<br/>LuaAIImplHandler / AILibraryManager"]
            RULES["LuaRules (synced)<br/>гаджеты, Lua AI, экономика"]
        end
        subgraph Ext["Внешние библиотеки"]
            IF["AI Interface: C 0.1<br/>libAIInterface.so"]
            AI["Skirmish AI: libSkirmishAI.so<br/>+ AIInfo.lua / AIOptions.lua"]
        end
        subgraph Lua["Lua-скрипты"]
            LAI["LuaAI.lua<br/>(список имён Lua AI)"]
        end

        RULES -->|"GiveOrderToUnit / Allow*"| CMD
        EOH -->|"EVENT_* (30 Гц + события)"| W
        W --> AI
        AI -->|"Engine_handleCommand"| W
        W -->|"AISCommands"| EOH
        EOH -->|"Unit/Move/Build/..."| CMD
        LH -->|"AIInfo.lua / InterfaceInfo.lua"| IF
        IF -->|"loadSkirmishAILibrary"| AI
        LAI --> LH
        LH -->|"isLuaAI"| EOH
        EOH -.->|"Lua AI: wrapper не создаётся"| RULES
        CMD -->|"UnitRulesParam / события"| RULES
    ```

    Источники: [`UnitLoader.cpp#L44-L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitLoader.cpp#L44-L70), [`EngineOutHandler.cpp#L79-L131`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L79-L131), [`EngineOutHandler.cpp#L523-L545`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L523-L545), [`SkirmishAIWrapper.cpp#L102-L145`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIWrapper.cpp#L102-L145), [`Interface.cpp#L31-L177`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Interfaces/C/src/Interface.cpp#L31-L177), [`LuaAIImplHandler.cpp#L25-L91`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/LuaAIImplHandler.cpp#L25-L91) (`VERIFIED_SOURCE`).

    **Установленные AI в проверенном рантайме.** По инвентаризации рантайма (`VERIFIED_RUNTIME`, файлы `inventory/runtime/ai-interfaces.txt` и `skirmish-ais.txt`, каталог `/tmp/opencode/engine-bin`):

    - интерфейс: `C`, версия `0.1` (`AI/Interfaces/C/0.1/libAIInterface.so`, `InterfaceInfo.lua`);
    - Skirmish AI (все через интерфейс `C 0.1`): `BARb` `stable` (`libSkirmishAI.so`, `AIInfo.lua`, `AIOptions.lua`; `loadSupported=yes`, «uses the new C++ wrapper»), `CampaignAI` `stable`, `CircuitAI` `stable`, `NullAI` `0.1` (`loadSupported=no`, «does absolutely nothing»).

    > Это состав конкретной проверенной сборки/установки, а не жёстко зашитый в движок список. В исходниках движка из Skirmish AI присутствуют `NullAI` и `CppTestAI` (`AI/Skirmish/`), а сторонние AI (BARb, CircuitAI, CampaignAI) устанавливаются отдельно.

    **Lua AI.** `CLuaAIImplHandler::LoadInfoItems` парсит `LuaAI.lua` из `SPRING_VFS_MOD_BASE`; `CSkirmishAIHandler::LoadPreGame` добавляет `shortName` в `luaAIShortNames`; `IsLuaAI` проверяет наличие имени; `CompleteSkirmishAI` не заполняет C-опции для Lua AI; `CEngineOutHandler::CreateSkirmishAI` при `aiData->isLuaAI` только шлёт `SKIRMAISTATE_ALIVE` и возвращает; `PostLoadSkirmishAI` пропускает Lua AI ([`LuaAIImplHandler.cpp#L25-L91`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/LuaAIImplHandler.cpp#L25-L91), [`SkirmishAIHandler.cpp#L93-L117`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIHandler.cpp#L93-L117), [`SkirmishAIHandler.cpp#L231-L236`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIHandler.cpp#L231-L236), [`SkirmishAIHandler.cpp#L345-L358`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIHandler.cpp#L345-L358), [`EngineOutHandler.cpp#L523-L537`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L523-L537), `VERIFIED_SOURCE`).

    **Unit AI и внешние события.** `CUnitLoader::NewCommandAI` выбирает класс CommandAI по флагам `UnitDef`; `CEngineOutHandler::Update` вызывается из `CGame::SimFrame` каждый кадр (≈30 Гц), внешние события идут через `CSkirmishAIWrapper::HandleEvent` синхронно; `DO_FOR_ENEMY_SKIRMISH_AIS` фильтрует вражеские события по LOS/радару, если не включены cheat-events ([`UnitLoader.cpp#L44-L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitLoader.cpp#L44-L70), [`Game.cpp#L1792`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1792), [`EngineOutHandler.cpp#L128-L216`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L128-L216), [`SkirmishAIWrapper.cpp#L457-L465`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIWrapper.cpp#L457-L465), `VERIFIED_SOURCE`).

??? info "Источники и проверка достоверности"

    - Архитектура и ключевые факты: [`UnitLoader.cpp#L44-L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitLoader.cpp#L44-L70), [`EngineOutHandler.cpp#L79-L216`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L79-L216), [`EngineOutHandler.cpp#L523-L545`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L523-L545), [`SkirmishAIWrapper.cpp#L102-L465`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIWrapper.cpp#L102-L465), [`Interface.cpp#L31-L177`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Interfaces/C/src/Interface.cpp#L31-L177), [`LuaAIImplHandler.cpp#L25-L91`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/LuaAIImplHandler.cpp#L25-L91), [`SkirmishAIHandler.cpp#L93-L358`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIHandler.cpp#L93-L358), [`AI/Interfaces/C/data/InterfaceInfo.lua#L16-L50`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Interfaces/C/data/InterfaceInfo.lua#L16-L50), [`SSkirmishAICallbackImpl.cpp#L3797-L3810`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SSkirmishAICallbackImpl.cpp#L3797-L3810), [`Game.cpp#L1792`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1792).
    - `VERIFIED_SOURCE`: архитектура, выбор Unit AI, загрузка Lua AI и внешний интерфейс `C 0.1` подтверждены по pinned-исходникам; `VERIFIED_RUNTIME`: состав установленных AI/интерфейсов (`inventory/runtime/ai-interfaces.txt`, `skirmish-ais.txt`); `PARTIAL`: пример `SimpleBot` и фрагмент стартового скрипта иллюстративные и отдельно в движке не запускались. Готовый проверенный пример — [23-simple-game-ai](../projects/23-simple-game-ai.md) (headless runtime smoke).

## Карта раздела

| Страница | Содержание | Статус |
|---|---|---|
| [unit-ai.md](unit-ai.md) | Встроенный Unit AI: классы `CCommandAI`, `CMobileCAI`, `CAirCAI`, `CBuilderCAI`, `CFactoryCAI`, выбор класса, fire/move state, автонаведение, команды | `VERIFIED_SOURCE` |
| [skirmish-ai.md](skirmish-ai.md) | Внешние Skirmish AI: интерфейс `C 0.1`, `SSkirmishAILibrary`/`SSkirmishAICallback`, события/команды, загрузка, фильтрация событий по LOS, читы, сохранение, CMake/установка | `VERIFIED_SOURCE` / `VERIFIED_RUNTIME` |
| [lua-ai.md](lua-ai.md) | Lua AI: `LuaAI.lua`, `SkirmishAIHandler`, `Spring.GetTeamLuaAI`, `VFS.GetAvailableAIs`, стартовый скрипт, архитектура логики в `LuaRules`, пример | `VERIFIED_SOURCE` |
| [cpp-ai.md](cpp-ai.md) | Разработка внешнего AI на C/C++: минимальный C-скелет, C++ wrapper, `AIInfo.lua`/`AIOptions.lua`, CMake, сборка и установка | `VERIFIED_SOURCE`; примеры не компилировались |
| [bot-examples.md](bot-examples.md) | Практические иллюстративные примеры: Lua AI (экономика/стройка) и внешний C AI; чек-листы и ограничения | `PARTIAL` (не запускались) |
| [performance.md](performance.md) | Производительность AI: 30 Гц, синхронные вызовы, таймеры/профайлер, LOS-фильтрация, советы для Lua AI и внешних AI | `VERIFIED_SOURCE` + рекомендации (`DOCUMENTED`) |

## Связанные материалы

- [unit-ai.md](unit-ai.md), [skirmish-ai.md](skirmish-ai.md), [lua-ai.md](lua-ai.md), [cpp-ai.md](cpp-ai.md), [bot-examples.md](bot-examples.md), [performance.md](performance.md).
- [../tutorials/08-ai-opponent.md](../tutorials/08-ai-opponent.md) — учебный урок «Простой AI-противник» (synced-гаджет).
- [../projects/23-simple-game-ai.md](../projects/23-simple-game-ai.md) — готовый проект Lua AI `SimpleBot` с конечным автоматом и headless-проверкой.
- [../game-mechanics/custom-commands-and-events.md](../game-mechanics/custom-commands-and-events.md) — команды, `AllowCommand`, `UnitCommand`, `GiveOrderToUnit`.
- [../game-mechanics/visibility-fog-of-war-los-radar-sonar.md](../game-mechanics/visibility-fog-of-war-los-radar-sonar.md) — LOS/радар, влияющие на видимость для AI.
- [../game-mechanics/teams-allies-diplomacy.md](../game-mechanics/teams-allies-diplomacy.md) — команды/альянсы, `GetTeamLuaAI` и дипломатия.
- [../configuration/start-scripts.md](../configuration/start-scripts.md) — секции `[AI]`, `[TEAM] LuaAI`.
- [../engine-internals/audio-and-ai-subsystems.md](../engine-internals/audio-and-ai-subsystems.md) — обзор подсистем движка.
- [../lua-api/index.md](../lua-api/index.md) — справочник Lua API.

## Следующий шаг

[Перейти к разделу «Пользовательский интерфейс» →](../user-interface/index.md)

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Игровые механики](../game-mechanics/index.md){ .md-button }

[Далее: Пользовательский интерфейс →](../user-interface/index.md){ .md-button .md-button--primary .lesson-next }

</div>
