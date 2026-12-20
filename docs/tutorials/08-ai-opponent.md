---
hide:
  - footer
---

# Урок 08. Простой AI-противник

**Результат:** вы добавите в игру управляемого гаджетом «бота», который создаёт танки за команду `BOT_TEAM` и отдаёт им приказы атаковать врагов или идти к центру карты.

Продолжайте работать с `minimal-game.sdd` после [уроков 02](02-first-unit.md), [03](03-first-weapon.md) и [04](04-first-gadget.md).

??? info "Источники и проверка достоверности"

    **Статус:** API сверены с `LuaSyncedCtrl.cpp`, `LuaSyncedRead.cpp`; **в движке не запускалось** (`PARTIAL`).

## Что это такое

В Recoil есть два разных подхода к противнику:

- **Skirmish AI** — внешний модуль с интерфейсом `AI/`. Движок запускает его по start script (`[AI0]` и т. п.); модуль общается с движком через AI Interface. Базовый `springcontent.sdz` не содержит игрового AI-кода.
- **Lua-бот** — обычный synced-гаджет. Он читает состояние через `Spring.GetTeamUnits` и `Spring.GetUnitPosition`, отдаёт приказы через `Spring.GiveOrderToUnit` и синхронизируется как часть игры.

Этот урок посвящён второму варианту. Lua-бот не требует внешних библиотек, но обязан быть детерминированным: все клиенты должны выполнять одинаковые вычисления и команды.

## Зачем это нужно

Бот-гаджет полезен для:

- учебного сценария без внешнего AI-модуля;
- простых волн противника и тренировочных матчей;
- автоматизации тестов и headless-прогонов;
- прототипа игровых правил, которые позже можно вынести в полноценный Skirmish AI.

В примере бот работает за команду `BOT_TEAM = 1` и считает, что команда 1 — противник игрока (команда 0).

## Как это работает

1. При старте матча `GameStart` пишет в лог запуск бота.
2. Каждые 10 секунд (`SPAWN_INTERVAL = 30 * 10`) `SpawnWave` проверяет число юнитов команды. Если их меньше `MAX_UNITS`, бот берёт стартовую позицию команды, добавляет небольшой разброс, находит высоту земли и создаёт `pulse_tank` через `Spring.CreateUnit`.
3. Каждую секунду (`THINK_INTERVAL = 30`) `Think` перебирает юнитов бота. Если у юнита нет очереди команд (`GetUnitCommands(unitID, 0) == 0`), бот ищет ближайшего врага среди команд, которые не являются союзниками.
4. Если враг найден, юнит получает `CMD.ATTACK` с ID цели; иначе — `CMD.MOVE` к центру карты.
5. `Spring.GetTeamAllyTeamID`, `Spring.GetTeamList` и `Spring.GetGaiaTeamID` помогают не атаковать себя, союзников и Gaia.
6. Гаджет загружается только в synced-части (`if not gadgetHandler:IsSyncedCode() then return false end`), потому что создаёт юнитов и отдаёт команды.

??? note "Внутреннее устройство движка (C++)"
    - `Spring.GetTeamUnits(teamID)` → массив `UnitID` или `nil` ([`LuaSyncedRead.cpp` L2467](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2467)).
    - `Spring.GetUnitPosition(unitID)` → `x, y, z` (+ mid/aim позиции) или `nil` ([`LuaSyncedRead.cpp` L4472](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4472)).
    - `Spring.GetUnitCommands(unitID, 0)` возвращает **число** команд в очереди; `count = -1` возвращает массив команд ([`LuaSyncedRead.cpp` L6444](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6444), [L6449](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6449)).
    - `Spring.GiveOrderToUnit(unitID, CMD.ATTACK, { targetID }, {})` — параметры команды передаются таблицей; options можно передать `0` или `{}` ([`LuaSyncedCtrl.cpp` L6024](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6024)).
    - `Spring.CreateUnit(unitDef, x, y, z, facing, teamID)` возвращает `UnitID` или `nil` ([`LuaSyncedCtrl.cpp` L1853](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1853)).
    - `Spring.GetTeamAllyTeamID`, `Spring.GetTeamList`, `Spring.GetGaiaTeamID` — чтение команд ([`LuaSyncedRead.cpp` L1816](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1816), [L1658](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1658), [L1536](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1536)).
    - [`LuaHandleSynced.cpp` L457](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L457) — `math.random()` в synced-состоянии подменён на `SyncedRandom`/`SyncedRandomSeed`.

## Практическая реализация

1. Убедитесь, что в проекте есть юнит `pulse_tank` из урока 03: `units/pulse_tank.lua`, `weapons/pulse_cannon.lua`, `scripts/pulse_tank.lua`, `LuaRules/Gadgets/unit_script_framework.lua` и `MoveDef` `ground_small`.
2. Создайте `LuaRules/Gadgets/simple_bot.lua` с кодом из [«Примера кода»](#пример-кода).
3. Запустите игру с двумя командами (например, хост + AI-команда) или в одиночном матче с командой 1. Если команды 1 нет в `GetTeamList()`, бот ничего не сделает — создайте матч с двумя командами.
4. Проверьте `infolog.txt`: должны появиться `[bot] started for team 1` и `[bot] spawned pulse_tank <id>` каждые 10 секунд (до 6 юнитов).
5. Понаблюдайте за танками: они атакуют юниты игрока или идут к центру карты.

## Пример кода

### `LuaRules/Gadgets/simple_bot.lua`

```lua
-- LuaRules/Gadgets/simple_bot.lua
function gadget:GetInfo()
    return {
        name    = "Simple Lua Bot",
        desc    = "Спавнит танки за команду 1 и ведёт их к врагу",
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

local BOT_TEAM = 1
local SPAWN_INTERVAL = 30 * 10   -- каждые 10 секунд
local MAX_UNITS = 6
local THINK_INTERVAL = 30        -- раз в секунду
local UNIT_NAME = "pulse_tank"
local START_ENERGY = 1000

local function FindEnemyTarget(x, y, z)
    local botAlly = Spring.GetTeamAllyTeamID(BOT_TEAM)
    local bestID, bestDist = nil, math.huge
    local gaia = Spring.GetGaiaTeamID()
    for _, teamID in ipairs(Spring.GetTeamList()) do
        if teamID ~= BOT_TEAM and teamID ~= gaia then
            local ally = Spring.GetTeamAllyTeamID(teamID)
            if ally ~= botAlly then
                local units = Spring.GetTeamUnits(teamID) or {}
                for _, enemyID in ipairs(units) do
                    local ex, ey, ez = Spring.GetUnitPosition(enemyID)
                    if ex then
                        local dx, dy, dz = ex - x, ey - y, ez - z
                        local dist = dx * dx + dy * dy + dz * dz
                        if dist < bestDist then
                            bestDist = dist
                            bestID = enemyID
                        end
                    end
                end
            end
        end
    end
    return bestID
end

local function SpawnWave()
    local units = Spring.GetTeamUnits(BOT_TEAM) or {}
    if #units >= MAX_UNITS then
        return
    end
    local x, _, z = Spring.GetTeamStartPosition(BOT_TEAM)
    if not x or not z then
        return
    end
    x = x + (math.random() - 0.5) * 80
    z = z + (math.random() - 0.5) * 80
    local y = Spring.GetGroundHeight(x, z)
    local unitID = Spring.CreateUnit(UNIT_NAME, x, y, z, "south", BOT_TEAM)
    if unitID then
        Spring.SetTeamResource(BOT_TEAM, "e", START_ENERGY)
        Spring.Echo("[bot] spawned", UNIT_NAME, unitID)
    end
end

local function Think()
    local units = Spring.GetTeamUnits(BOT_TEAM) or {}
    for _, unitID in ipairs(units) do
        -- не отдаём приказы юнитам, у которых уже есть очередь
        local cmdCount = Spring.GetUnitCommands(unitID, 0) or 0
        if cmdCount == 0 then
            local x, y, z = Spring.GetUnitPosition(unitID)
            if x then
                local targetID = FindEnemyTarget(x, y, z)
                if targetID then
                    Spring.GiveOrderToUnit(unitID, CMD.ATTACK, { targetID }, {})
                else
                    -- врагов нет: идём к центру карты
                    local cx, cz = Game.mapSizeX * 0.5, Game.mapSizeZ * 0.5
                    local cy = Spring.GetGroundHeight(cx, cz)
                    Spring.GiveOrderToUnit(unitID, CMD.MOVE, { cx, cy, cz }, {})
                end
            end
        end
    end
end

function gadget:GameStart()
    Spring.Echo("[bot] started for team", BOT_TEAM)
end

function gadget:GameFrame(frame)
    if frame % SPAWN_INTERVAL == 0 then
        SpawnWave()
    end
    if frame % THINK_INTERVAL == 0 then
        Think()
    end
end

function gadget:Shutdown()
    Spring.Echo("[bot] shutdown")
end
```

### Как устроен код

- `BOT_TEAM`, `SPAWN_INTERVAL`, `MAX_UNITS`, `THINK_INTERVAL`, `UNIT_NAME` и `START_ENERGY` вынесены в начало файла, чтобы их было легко настроить.
- `FindEnemyTarget` проходит по всем командам, исключая `BOT_TEAM` и Gaia, сравнивает ally team и ищет ближайшего врага по квадрату расстояния.
- `SpawnWave` берёт стартовую позицию команды, добавляет разброс, находит высоту земли (`GetGroundHeight`) и создаёт юнит. `Spring.SetTeamResource(..., "e", START_ENERGY)` каждый спавн — учебный приём.
- `Think` не отдаёт приказ, если у юнита уже есть очередь (`cmdCount > 0`). Без врагов танк идёт в центр карты (`Game.mapSizeX`, `Game.mapSizeZ`).
- `GameFrame` запускает спавн и размышление по таймерам; `Shutdown` пишет сообщение в лог.
- `math.random()` в synced-состоянии использует синхронизированный генератор, поэтому вызовы дают одинаковый результат у всех клиентов при одинаковом порядке.

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `BOT_TEAM` | number | — | Команда, за которую играет бот | `1` |
| `SPAWN_INTERVAL` | number | — | Интервал спавна в симуляционных кадрах | `30 * 10` |
| `MAX_UNITS` | number | — | Максимум одновременно живых юнитов бота | `6` |
| `THINK_INTERVAL` | number | — | Интервал обновления приказов в кадрах | `30` |
| `UNIT_NAME` | string | — | Имя `UnitDef` для спавна | `"pulse_tank"` |
| `START_ENERGY` | number | — | Энергия, выставляемая команде при спавне | `1000` |
| `Spring.CreateUnit` | `unitDef, x, y, z, facing, teamID` | — | Создаёт юнит и возвращает `UnitID` или `nil` | `Spring.CreateUnit(UNIT_NAME, x, y, z, "south", BOT_TEAM)` |
| `Spring.GiveOrderToUnit` | `unitID, cmdID, params, options` | — | Отдаёт приказ юниту | `Spring.GiveOrderToUnit(unitID, CMD.ATTACK, { targetID }, {})` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Бот ничего не делает | в матче нет команды `BOT_TEAM` | проверьте `Spring.GetTeamList()`; создайте матч с двумя командами или измените `BOT_TEAM` |
| Танки не появляются | уже достигнут `MAX_UNITS` или не найдена стартовая позиция | проверьте лог и число юнитов команды; убедитесь, что команда существует |
| Танки не двигаются или не стреляют | у юнита уже есть очередь команд либо нет `pulse_tank`/`ground_small`/скрипта | проверьте `GetUnitCommands`, наличие файлов из урока 03 и ошибки в `infolog.txt` |
| Расхождение состояния в сетевой игре | использование `os.time`/`os.clock` или локальных данных в synced | используйте только synced-API и синхронизированный `math.random` |
| Нагрузка растёт при сотнях юнитов | `Think` перебирает всех врагов и юнитов раз в секунду | кэшируйте списки/цели и увеличивайте интервалы |

## Ограничения

- **Детерминизм:** `math.random()` в synced-состоянии подменён на `SyncedRandom`/`SyncedRandomSeed`, поэтому вызовы дают одинаковый результат у всех клиентов при одинаковом порядке. Не используйте `os.time`/`os.clock` и данные unsynced.
- **Нагрузка:** `Think` перебирает всех врагов и юнитов раз в секунду; при сотнях юнитов кэшируйте списки/цели и увеличивайте интервалы.
- **Спавн ресурсов:** `Spring.SetTeamResource(BOT_TEAM, "e", START_ENERGY)` каждый спавн — учебный приём; в реальной игре используйте экономику или `Spring.SetTeamResource`/`GiveOrderToUnit` фабрикам.
- `FindEnemyTarget` возвращает только `UnitID`; для атаки по позиции передайте `{x, y, z}` в `CMD.ATTACK`. Synced-логика видит всё состояние мира — это нормально для synced-бота.

## Технические подробности

??? info "Источники и проверка достоверности"
    - API сверены с `LuaSyncedCtrl.cpp`, `LuaSyncedRead.cpp`.
    - Запуск в движке не выполнялся (`PARTIAL`).
    - Дополнительно: [Жизненный цикл гаджета](../gadgets/lifecycle.md), [Производительность гаджетов](../gadgets/performance.md), [Dedicated server и start script](../multiplayer/dedicated-server.md).

## Связанные материалы

- [Добавить пользовательскую команду](../cookbook/add-custom-command.md)
- [Диагностировать desync](../cookbook/diagnose-desync.md)
- [Жизненный цикл гаджета](../gadgets/lifecycle.md)
- [Производительность гаджетов](../gadgets/performance.md)
- [Skirmish AI](../artificial-intelligence/skirmish-ai.md)
- [Lua AI](../artificial-intelligence/lua-ai.md)
- [Справочник Lua API](../lua-api/index.md)

## Следующий шаг

Проверьте игру в сетевом матче и убедитесь, что synced-логика не вызывает рассинхронизацию: переходите к [уроку 09 «Проверка мультиплеера и синхронизации»](09-multiplayer-test.md).

<div class="lesson-nav" markdown>

[← Своя экономика](07-custom-economy.md){ .md-button }

[Далее: Мультиплеер →](09-multiplayer-test.md){ .md-button .md-button--primary .lesson-next }

</div>
