---
hide:
  - footer
---

# Урок 08. Простой AI-противник

**Цели:** добавить в игру управляемого гаджетом «бота», который создаёт юниты и отдаёт им приказы; понять, чем это отличается от Skirmish AI движка.  
**Статус:** API сверены с `LuaSyncedCtrl.cpp`, `LuaSyncedRead.cpp`; **в движке не запускалось** (`PARTIAL`).

## Предварительные знания

- Уроки [02-first-unit.md](02-first-unit.md), [03-first-weapon.md](03-first-weapon.md), [04-first-gadget.md](04-first-gadget.md).
- [../gadgets/lifecycle.md](../gadgets/lifecycle.md), [../gadgets/performance.md](../gadgets/performance.md).

## Skirmish AI или Lua-бот?

- **Skirmish AI** — внешний модуль (интерфейс `AI/`), запускается движком по start script (`[AI0]` и т. п.) и общается с движком через AI Interface; базовый `springcontent.sdz` не содержит игрового AI-кода. См. [../multiplayer/dedicated-server.md](../multiplayer/dedicated-server.md) (раздел о start script) и [../lua-api/index.md](../lua-api/index.md).
- **Lua-бот** — обычный synced-гаджет, который читает состояние через `Spring.GetTeamUnits`/`GetUnitPosition` и отдаёт приказы `Spring.GiveOrderToUnit`. Он синхронизируется как часть игры и не требует внешних библиотек, но должен быть детерминированным.

Ниже — Lua-бот для команды `BOT_TEAM = 1` (настраивается в начале файла). Он рассчитан на то, что команда 1 — противник игрока (команда 0).

## Шаг 1. Юниты для бота

Используйте `pulse_tank` из урока 03 (или любой юнит с оружием и движением) и `weapons/pulse_cannon.lua`. Для спавна бота нужны `units/pulse_tank.lua`, `weapons/pulse_cannon.lua`, `scripts/pulse_tank.lua`, `LuaRules/Gadgets/unit_script_framework.lua`, movedef `ground_small` (см. урок 03).

## Шаг 2. Гаджет `LuaRules/Gadgets/simple_bot.lua`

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

### Пояснения к API

- `Spring.GetTeamUnits(teamID)` → массив `UnitID` или `nil` ([`LuaSyncedRead.cpp#L2467`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2467)).
- `Spring.GetUnitPosition(unitID)` → `x, y, z` (+ mid/aim позиции) или `nil` ([`LuaSyncedRead.cpp#L4472`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4472)).
- `Spring.GetUnitCommands(unitID, 0)` возвращает **число** команд в очереди; `count = -1` — массив команд ([`LuaSyncedRead.cpp#L6444`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6444), [`LuaSyncedRead.cpp#L6449`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6449)).
- `Spring.GiveOrderToUnit(unitID, CMD.ATTACK, { targetID }, {})` — параметры команды передаются таблицей; options можно передать `0` или `{}` ([`LuaSyncedCtrl.cpp#L6024`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6024)).
- `Spring.CreateUnit(unitDef, x, y, z, facing, teamID)` возвращает `UnitID` или `nil` ([`LuaSyncedCtrl.cpp#L1853`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1853)).
- `Spring.GetTeamAllyTeamID`, `Spring.GetTeamList`, `Spring.GetGaiaTeamID` — чтение команд ([`LuaSyncedRead.cpp#L1816`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1816), [`LuaSyncedRead.cpp#L1658`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1658), [`LuaSyncedRead.cpp#L1536`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1536)).

## Проверка

1. Запустите игру с двумя командами (например, хост + AI-команда) или в одиночном матче с командой 1; если команды 1 нет в `GetTeamList()`, бот ничего не сделает — создайте матч с двумя командами.
2. В логе: `[bot] started for team 1`, `[bot] spawned pulse_tank <id>` каждые 10 секунд (до 6 юнитов).
3. Танки бота атакуют юниты игрока или идут к центру карты.

## Ограничения

- **Детерминизм:** `math.random()` в synced-состоянии подменён на `SyncedRandom`/`SyncedRandomSeed`, поэтому вызовы дают одинаковый результат у всех клиентов при одинаковом порядке ([`LuaHandleSynced.cpp#L457`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L457)). Не используйте `os.time`/`os.clock` и данные unsynced.
- **Нагрузка:** `Think` перебирает всех врагов и юнитов раз в секунду; при сотнях юнитов кэшируйте списки/цели и увеличивайте интервалы ([`../gadgets/performance.md`](../gadgets/performance.md)).
- **Спавн ресурсов:** `Spring.SetTeamResource(BOT_TEAM, "e", START_ENERGY)` каждый спавн — учебный приём; в реальной игре используйте экономику или `Spring.SetTeamResource`/`GiveOrderToUnit` фабрикам.
- `FindEnemyTarget` возвращает только `UnitID`; для атаки по позиции передайте `{x, y, z}` в `CMD.ATTACK`. Если цель скрыта/невидима для бота (synced видит всё), это нормально для synced-логики.

## Ссылки

- [../cookbook/add-custom-command.md](../cookbook/add-custom-command.md) · [../cookbook/diagnose-desync.md](../cookbook/diagnose-desync.md)

<div class="lesson-nav" markdown>

[← Своя экономика](07-custom-economy.md){ .md-button }

[Далее: Мультиплеер →](09-multiplayer-test.md){ .md-button .md-button--primary .lesson-next }

</div>
