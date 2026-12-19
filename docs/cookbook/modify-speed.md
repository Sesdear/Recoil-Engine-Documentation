# Изменить скорость движения юнита

**Статус:** `VERIFIED_SOURCE` для `MoveCtrl.SetGroundMoveTypeData`, `Spring.SetUnitMoveGoal`, `MoveCtrl.*`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Ускорить/замедлить конкретного наземного юнита в рантайме (бафф, эффект местности, оглушение, транспорт) или задать скорость одной команды движения.

## Контекст

- Только **synced** (`LuaRules`/гаджеты): все перечисленные функции находятся в `LuaSyncedCtrl`/`LuaSyncedMoveCtrl`.
- `MoveCtrl.SetGroundMoveTypeData(unitID, key, value)` работает только с юнитами, чей `moveType` является `CGroundMoveType` (наземные юниты с movedef); для других типов (воздух, корабли/иная реализация движения) возвращается ошибка Lua или 0 присвоенных значений — проверяйте тип юнита/`UnitDef` и результат ([`LuaSyncedMoveCtrl.cpp#L123`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L123)).
- В `UnitDef` скорость задаётся полем `speed`, но это статическое значение; менять `UnitDefs` в рантайме нельзя.

## Минимальный пример

```lua
-- LuaRules/Gadgets/speed_boost.lua
function gadget:GetInfo()
    return {
        name    = "Speed Boost",
        desc    = "Ускоряет помеченные юниты через MoveCtrl.SetGroundMoveTypeData",
        author  = "Me",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

if not gadgetHandler:IsSyncedCode() then
    return false
end

local function SetUnitSpeed(unitID, maxSpeed)
    local assigned = Spring.MoveCtrl.SetGroundMoveTypeData(unitID, "maxSpeed", maxSpeed)
    if assigned and assigned > 0 then
        Spring.SetUnitRulesParam(unitID, "speed_boost", maxSpeed, { public = true })
        return true
    end
    return false
end

function gadget:Initialize()
    gadgetHandler:AddChatAction("boost", function(cmd, line, words, playerID)
        local unitID = tonumber(words[1])
        local speed = tonumber(words[2]) or 180
        if not unitID then
            Spring.Echo("[boost] usage: /luarules boost <unitID> <speed>")
            return true
        end
        local ok = SetUnitSpeed(unitID, speed)
        Spring.Echo("[boost] unit", unitID, "speed", speed, ok and "set" or "failed")
        return true
    end, " <unitID> <speed>: set ground maxSpeed")
end
```



## Пояснение

### Вариант 1: изменить максимальную скорость наземного `moveType`

`MoveCtrl.SetGroundMoveTypeData(unitID, "maxSpeed", value)` — поле `maxSpeed` описано в `GenericMoveType` ([`LuaSyncedMoveCtrl.cpp#L700`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L700), [`LuaSyncedMoveCtrl.cpp#L929`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L929)). Функция возвращает число присвоенных полей (`1` при успехе, `0` — неподходящий тип/ключ). Доступны также ключи:

- `"maxWantedSpeed"`, `"maneuverLeash"`, `"waterline"` — числовые;
- `"useWantedSpeed[0]"`, `"useWantedSpeed[1]"` — boolean (использовать wanted speed для индивидуальных/формационных приказов).

Пример:

```lua
local assigned = Spring.MoveCtrl.SetGroundMoveTypeData(unitID, {
    maxSpeed = 140,
    maxWantedSpeed = 140,
    ["useWantedSpeed[0]"] = true,
})
```

Проверьте, что юнит наземный: `UnitDefs[Spring.GetUnitDefID(unitID)].moveDef` не `nil` и тип движения поддерживает `CGroundMoveType`. Для воздушных/водных/иных moveType смотрите соответствующие `Set*MoveTypeData` в [../lua-api/namespaces/spring-movectrl.md](../lua-api/namespaces/spring-movectrl.md).

### Вариант 2: задать скорость конкретному движению

`Spring.SetUnitMoveGoal(unitID, goalX, goalY, goalZ, goalRadius?, moveSpeed?, moveRaw?)` ([`LuaSyncedCtrl.cpp#L4055`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4055)):

```lua
local goalX, goalZ = 2500, 2500
local goalY = Spring.GetGroundHeight(goalX, goalZ)
Spring.SetUnitMoveGoal(unitID, goalX, goalY, goalZ, 0, 150)
```

Если `moveSpeed` не передан, берётся `GetMaxSpeed()` текущего `moveType` ([`LuaSyncedCtrl.cpp#L4077`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4077)). `moveRaw = true` вызывает `StartMovingRaw` в обход обычного планировщика.

### Вариант 3: полностью ручное движение через `MoveCtrl`

Для кинематического управления (полёт снаряда, скриптовое движение, телепорт) используйте:

```lua
Spring.MoveCtrl.Enable(unitID)
Spring.MoveCtrl.SetPosition(unitID, x, y, z)
Spring.MoveCtrl.SetVelocity(unitID, vx, vy, vz)
-- ... в GameFrame обновляйте позицию/скорость ...
Spring.MoveCtrl.Disable(unitID) -- вернуть обычный moveType
```

`MoveCtrl.Enable` заменяет moveType на `CScriptMoveType`; пока он включён, обычные приказы движения могут не работать как раньше. Подробнее — [../movement/script-move.md](../movement/script-move.md) и [../lua-api/namespaces/spring-movectrl.md](../lua-api/namespaces/spring-movectrl.md).

### Изменение скорости через `UnitDef` (только при загрузке)

Если скорость должна быть постоянной для всех юнитов этого типа, задайте `speed` в `UnitDef` (например, `units/foo.lua`) — это не требует Lua API и работает для всех клиентов одинаково. См. [../units/movement-basics.md](../units/movement-basics.md) и [../movement/movetypes.md](../movement/movetypes.md).

## Ограничения

- `SetGroundMoveTypeData` меняет только `CGroundMoveType`; для других типов используйте соответствующий `MoveCtrl.Set*MoveTypeData` или `MoveCtrl.SetVelocity`.
- Изменения `maxSpeed` не ускоряют уже начатую анимацию/путь мгновенно: скорость применится к последующим вычислениям движения; для немедленного эффекта может потребоваться новая команда движения.
- В synced-коде не используйте `os.clock`/`math.random` для расчёта модификаторов скорости, если результат влияет на симуляцию, — иначе возможен desync.
- В LuaUI функции `MoveCtrl` недоступны; отправьте запрос synced-гаджету.

## Связанные разделы

- [../units/movement-basics.md](../units/movement-basics.md) · [../movement/ground.md](../movement/ground.md) · [../movement/turning-acceleration.md](../movement/turning-acceleration.md) · [../movement/script-move.md](../movement/script-move.md)
- [get-position.md](get-position.md) · [../lua-api/namespaces/spring-movectrl.md](../lua-api/namespaces/spring-movectrl.md)
