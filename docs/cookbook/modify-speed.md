# Изменить скорость движения юнита

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для `MoveCtrl.SetGroundMoveTypeData`, `Spring.SetUnitMoveGoal`, `MoveCtrl.*`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Ускорить/замедлить конкретного наземного юнита в рантайме (бафф, эффект местности, оглушение, транспорт) или задать скорость одной команды движения.

## Контекст

- Только **synced** (`LuaRules`/гаджеты): все перечисленные функции находятся в `LuaSyncedCtrl`/`LuaSyncedMoveCtrl`.
- `MoveCtrl.SetGroundMoveTypeData(unitID, key, value)` работает только с юнитами, чей `moveType` является `CGroundMoveType` (наземные юниты с movedef). Для неподходящего типа движения функция выбрасывает Lua-ошибку `incompatible movetype`; при неизвестном ключе/неверном значении возвращается `0` применённых полей — проверяйте тип юнита и результат ([`LuaSyncedMoveCtrl.cpp#L123`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L123)).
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

`SetUnitSpeed` вызывает `Spring.MoveCtrl.SetGroundMoveTypeData(unitID, "maxSpeed", maxSpeed)`. Если движок присвоил поле (`assigned > 0`), значение публикуется в `RulesParam speed_boost` и возвращается `true`; иначе функция сообщает о неудаче. Команда `/luarules boost <unitID> [speed]` по умолчанию использует 180 элмо/с.

## Проверка результата

1. Запустите матч, создайте наземного юнита (с `canmove = true` и `movementclass`) и выполните `/luarules boost <unitID> 240`.
2. Ожидаемо в `infolog.txt`: `[boost] unit <id> speed 240 set`; при ошибке/неподходящем типе — `... failed`.
3. Выдайте юниту приказ движения; визуально он должен двигаться быстрее (до 240 элмо/с). Для воздушного/водного юнита правильный результат — ошибка несовместимого move type, а не молчаливое изменение.
4. Проверьте `Spring.GetUnitMoveTypeData(unitID).maxSpeed` (для наземного юнита) — значение должно примерно соответствовать `speed` (возвращается в элмо/с).

## Пояснение

### Вариант 1: изменить максимальную скорость наземного `moveType`

`MoveCtrl.SetGroundMoveTypeData(unitID, "maxSpeed", value)` — поле `maxSpeed` описано в `GenericMoveType` ([`LuaSyncedMoveCtrl.cpp#L700`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L700), [`LuaSyncedMoveCtrl.cpp#L929`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L929)). Функция возвращает число присвоенных полей (`1` при успехе, `0` — неподходящий ключ/значение). Значение `maxSpeed` задаётся в элмо/с: внутри движок делит его на `GAME_SPEED`. Доступны также ключи:

- `"maxWantedSpeed"`, `"maneuverLeash"`, `"waterline"` — числовые;
- `"useWantedSpeed[0]"`, `"useWantedSpeed[1]"` — boolean (использовать wanted speed для индивидуальных/формационных приказов).

Пример с табличной формой (без включения `MoveCtrl.Enable`):

```lua
local assigned = Spring.MoveCtrl.SetGroundMoveTypeData(unitID, {
    maxSpeed = 140,
    maxWantedSpeed = 140,
    ["useWantedSpeed[0]"] = true,
})
```

Проверьте, что юнит наземный: `Spring.GetUnitMoveTypeData(unitID).name == "ground"` (для других типов возвращается `name = "gunship"` и т. п., а для юнита без нужного типа поля `name` может отсутствовать). `Spring.GetUnitMoveDefID(unitID)` возвращает `moveDefID, moveDefName` или `false` для юнита без MoveDef. Для воздушных/водных/иных moveType смотрите соответствующие `Set*MoveTypeData` в [../lua-api/namespaces/spring-movectrl.md](../lua-api/namespaces/spring-movectrl.md).

### Вариант 2: задать скорость конкретному движению

`Spring.SetUnitMoveGoal(unitID, goalX, goalY, goalZ, goalRadius?, moveSpeed?, moveRaw?)` ([`LuaSyncedCtrl.cpp#L4055`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4055)):

```lua
local goalX, goalZ = 2500, 2500
local goalY = Spring.GetGroundHeight(goalX, goalZ)
Spring.SetUnitMoveGoal(unitID, goalX, goalY, goalZ, 0, 150)
```

Если `moveSpeed` не передан, берётся `GetMaxSpeed()` текущего `moveType` ([`LuaSyncedCtrl.cpp#L4077`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4077)). `moveRaw = true` вызывает `StartMovingRaw` в обход обычного планировщика. Для цели вне текущей позиции можно использовать `Spring.GetGroundHeight(goalX, goalZ)` как `goalY`.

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

??? note "Внутреннее устройство движка (C++): MoveType и SetGroundMoveTypeData"
    - `AMoveType::SetMemberValue` (`MoveType.cpp` L133–L190) для ключей `maxSpeed` и `maxWantedSpeed` делит значение на `GAME_SPEED` и вызывает `SetMaxSpeed`/`SetWantedMaxSpeed` (`maxSpeed` клампится снизу к `0.001f`); `maneuverLeash`/`waterline` передаются как есть. `CGroundMoveType::SetMemberValue` (`GroundMoveType.cpp` L3697–L3730) вызывает базовый метод, а для `maxReverseSpeed` дополнительно делит значение на `GAME_SPEED`.
    - `SetMoveTypeData` (`LuaSyncedMoveCtrl.cpp` L741–L778) принимает либо `(unitID, table)`, либо `(unitID, key, value)`; если `ParseDerivedMoveType<CGroundMoveType>` вернул `nullptr`, выбрасывается `luaL_error("[SetGroundMoveTypeData] unit ... has incompatible movetype")`; иначе возвращает число применённых полей.
    - `SetUnitMoveGoal` (`LuaSyncedCtrl.cpp` L4055–L4086): читает `pos`, `radius = luaL_optfloat(5, 0.0f)`, `speed = luaL_optfloat(6, moveType->GetMaxSpeed())`; при `moveRaw` вызывает `StartMovingRaw(pos, radius)`, иначе `StartMoving(pos, radius, speed)`.
    - `GetUnitMoveTypeData` (`LuaSyncedRead.cpp` L6146–L6235) для `CGroundMoveType` добавляет `name = "ground"` и возвращает `maxSpeed`, `maxWantedSpeed` и другие поля, умноженные на `GAME_SPEED` (в элмо/с).
    - Статус: `VERIFIED_SOURCE`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `insufficient movetype`/`incompatible movetype` | Юнит не наземный (авиация/здание/`MoveCtrl` script move type) | Проверьте `Spring.GetUnitMoveTypeData(unitID).name == "ground"`; для других типов используйте соответствующий `Set*MoveTypeData` |
| `[boost] ... failed` | Неверный ключ/значение или `assigned == 0` | Проверьте ключ `"maxSpeed"` и что функция вызвана из synced-контекста; смотрите предупреждение в `infolog.txt` |
| Скорость изменилась не мгновенно | Новый `maxSpeed` применяется при последующих вычислениях движения | Выдайте новую команду движения/подождите обновления пути |
| Ошибка `attempt to call field 'SetGroundMoveTypeData'` в LuaUI | `MoveCtrl` доступен только в synced | Отправьте `Spring.SendLuaRulesMsg` в synced-гаджет |
| Юнит с `maxSpeed` всё равно медленный | Действует ограничение рельефа/типа местности/`maneuver`/ускорение | Учитывайте `speedModClass`/местность и `accRate`; проверьте `GetUnitMoveTypeData` |
| После `MoveCtrl.Enable` юнит не слушается приказов | Активен `CScriptMoveType` | Обновляйте позицию/скорость вручную в `GameFrame` или вызовите `MoveCtrl.Disable` |

## Ограничения

- `SetGroundMoveTypeData` меняет только `CGroundMoveType`; для других типов используйте соответствующий `MoveCtrl.Set*MoveTypeData` или `MoveCtrl.SetVelocity`.
- Изменения `maxSpeed` не ускоряют уже начатую анимацию/путь мгновенно: скорость применится к последующим вычислениям движения; для немедленного эффекта может потребоваться новая команда движения.
- В synced-коде не используйте `os.clock`/`math.random` для расчёта модификаторов скорости, если результат влияет на симуляцию, — иначе возможен desync.
- В LuaUI функции `MoveCtrl` недоступны; отправьте запрос synced-гаджету.
- `SetGroundMoveTypeData` с таблицей может вернуть число меньше размера таблицы, если часть ключей не распознана; неизвестные ключи пишутся предупреждением в лог.

## Связанные разделы

- [../units/movement-basics.md](../units/movement-basics.md) · [../movement/ground.md](../movement/ground.md) · [../movement/turning-acceleration.md](../movement/turning-acceleration.md) · [../movement/script-move.md](../movement/script-move.md)
- [get-position.md](get-position.md) · [../lua-api/namespaces/spring-movectrl.md](../lua-api/namespaces/spring-movectrl.md)

??? info "Источники и проверка достоверности"
    - `rts/Lua/LuaSyncedMoveCtrl.cpp` L123, L700, L741–L778, L929–L974; `rts/Sim/MoveTypes/MoveType.cpp` L133–L190; `rts/Sim/MoveTypes/GroundMoveType.cpp` L3697–L3730; `rts/Lua/LuaSyncedCtrl.cpp` L4055–L4086; `rts/Lua/LuaSyncedRead.cpp` L6146–L6235.
    - Статус: `VERIFIED_SOURCE`; пример проверен статически (`luac -p`), в движке не запускался (`PARTIAL`).
