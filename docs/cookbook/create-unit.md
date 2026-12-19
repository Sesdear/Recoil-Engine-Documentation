# Создать юнит

**Статус:** `VERIFIED_SOURCE` для сигнатуры и ограничений `Spring.CreateUnit`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Создать юнит в заданной точке карты из synced-кода (гаджета `LuaRules`), например при старте матча, по событию или из скриптового AI.

## Контекст

- Только **synced** (`LuaRules/Gadgets/*.lua`, `LuaGaia` synced): в `LuaUI` и unsynced-части `LuaRules` функции `Spring.CreateUnit` нет.
- Функция требует прав на управление командой: в synced `LuaRules` обычно `FullCtrl`; иначе `teamID` должен совпадать с управляемой командой.
- Учитывается лимит юнитов команды (`CanBuildUnit`); при достижении лимита или ошибке загрузки возвращается `nil`.

## Минимальный пример

```lua
-- LuaRules/Gadgets/spawn_starter.lua
function gadget:GetInfo()
    return {
        name    = "Spawn Starter",
        desc    = "Создаёт по одному юниту на стартовой позиции каждой команды",
        author  = "Me",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

if not gadgetHandler:IsSyncedCode() then
    return false
end

local UNIT_NAME = "light_turret"

function gadget:GameStart()
    if #Spring.GetAllUnits() > 0 then
        return
    end
    local gaia = Spring.GetGaiaTeamID()
    for _, teamID in ipairs(Spring.GetTeamList()) do
        if teamID ~= gaia then
            local x, y, z = Spring.GetTeamStartPosition(teamID)
            if x and z then
                y = y or Spring.GetGroundHeight(x, z)
                local unitID = Spring.CreateUnit(UNIT_NAME, x, y, z, "south", teamID)
                if unitID then
                    Spring.Echo("[spawn] created", UNIT_NAME, unitID, "for team", teamID)
                end
            end
        end
    end
end
```

## Пояснение

Сигнатура `Spring.CreateUnit` ([`LuaSyncedCtrl.cpp#L1853`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1853)):

```text
Spring.CreateUnit(
    unitDef,          -- string (имя UnitDef) или integer (UnitDefID)
    posX, posY, posZ, -- координаты в elmos; позиция вне карты обрезается (clamp)
    facing,           -- "south" | "east" | "north" | "west" или 0..3
    teamID?,          -- по умолчанию CtrlTeam(L)
    build?,           -- true: нанофрейм с buildProgress = 0 (по умолчанию false)
    flattenGround?,   -- выравнивать ли землю под юнитом (по умолчанию true)
    unitID?,          -- запрошенный UnitID (по умолчанию -1 — автоматически)
    builderID?        -- ID строителя (по умолчанию -1)
) -> UnitID? unitID
```

- Строки `facing` разбираются по первой букве `S/E/N/W` без учёта регистра, числа ограничиваются диапазоном `0..3` ([`LuaUtils.cpp#L1258`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L1258)).
- Для неизвестного `unitDef` выбрасывается Lua-ошибка (`bad unitDef name/ID`); `nil` возвращается, если не пройден лимит или загрузка не удалась ([`LuaSyncedCtrl.cpp#L1860`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1860)).
- `Spring.GetTeamStartPosition(teamID)` возвращает стартовую позицию команды ([`LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp)).
- Юнит проходит обычные call-in'ы `AllowUnitCreation(unitDefID, builderID, builderTeam, x, y, z, facing)` → `UnitCreated(unitID, unitDefID, teamID, builderID)`; их можно использовать для запрета или пост-настройки ([`LuaHandleSynced.cpp#L654`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L654), [`LuaHandle.cpp#L1123`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1123)).

## Альтернатива: выдать команду фабрике

Если юнит должен строиться по правилам игры, создайте команду `CMD.BUILD` фабрике/строителю вместо прямого `CreateUnit`:

```lua
-- UnitDefNames создаётся setupdefs.lua менеджера аддонов (basecontent):
local unitDefID = UnitDefNames[UNIT_NAME] and UnitDefNames[UNIT_NAME].id
```

`UnitDefs` индексируется числовым `UnitDefID`; если вы не уверены, что `UnitDefNames` доступна в вашем окружении, найдите ID один раз при инициализации:

```lua
local unitDefID
for id, ud in pairs(UnitDefs) do
    if ud.name == UNIT_NAME then
        unitDefID = id
        break
    end
end
```

После этого:

```lua
Spring.GiveOrderToUnit(factoryID, CMD.BUILD, { unitDefID }, {})
```

Порядок параметров команды зависит от `CommandDescription` юнита; подробнее — [../units/commands.md](../units/commands.md) и [../units/builders-and-factories.md](../units/builders-and-factories.md). Команда проходит через `AllowCommand`, а также может обрабатываться `CommandFallback`.

## Ограничения

- `CreateUnit` не обходит `AllowUnitCreation` и лимит юнитов; если другой гаджет запрещает создание, вернётся `nil` или юнит не появится.
- Не создавайте юниты из `DrawScreen`/`Update` LuaUI — там функции нет.
- Для детерминированного спавна в мультиплеере вызывайте `CreateUnit` из synced-логики в одинаковом порядке у всех клиентов (например, в `GameFrame`, `GameStart` или по сетевой команде), а не из локального таймера.

## Связанные разделы

- [../units/lifecycle.md](../units/lifecycle.md) · [../units/what-is-unit.md](../units/what-is-unit.md) · [../gadgets/lifecycle.md](../gadgets/lifecycle.md)
- [destroy-unit.md](destroy-unit.md) · [detect-unit-created.md](detect-unit-created.md)
