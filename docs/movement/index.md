# Движение юнитов (`MoveType`)

Если юнит не едет, сначала проверьте, разрешено ли движение в `UnitDef`, затем — существует ли указанный класс движения. Начните с команды по ровной суше. Воду, уклоны и препятствия проверяйте отдельно.

В этом разделе объясняется, как Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) выбирает контроллер движения для юнита: наземный, воздушный, ганшип, статический или скриптовый. Вы увидите, как связать `UnitDef` с `MoveDef` через `movementClass`, как проверить выбранный тип движения в игре и какие ошибки возникают чаще всего.

## Что это такое

**`MoveType`** (`AMoveType` и наследники) — это контроллер, который каждый кадр двигает экземпляр юнита (`CUnit`): меняет скорость и направление, следует по пути, поворачивает, сталкивается с препятствиями или держит юнита на месте. В Recoil Engine один юнит всегда имеет ровно один активный `MoveType`; при включении `Spring.MoveCtrl` обычный контроллер временно заменяется на `CScriptMoveType`.

Движение бывает пяти видов:

- **Ground** (`CGroundMoveType`) — наземные юниты, корабли, подлодки, ховеры; требует `MoveDef`.
- **Air / Strafe** (`CStrafeAirMoveType`) — самолёты с аэродинамической моделью.
- **Hover** (`CHoverAirMoveType`) — ганшипы, вертолёты-строители/транспорты и юниты с `hoverAttack`.
- **Static** (`CStaticMoveType`) — здания и неподвижные объекты.
- **Script** (`CScriptMoveType`) — временный контроллер для полного управления из Lua (`Spring.MoveCtrl`).

## Зачем это нужно

От выбранного `MoveType` зависит поведение юнита в игре:

- Танк с `canmove = true`, `speed > 0` и `movementClass = "tank_small"` получает `CGroundMoveType`: ищет путь через pathfinding, замедляется на уклонах и в воде, умеет задний ход и толкает препятствия.
- Самолёт с `canFly = true`, `hoverAttack = false` получает `CStrafeAirMoveType`: не может висеть на месте, разворачивается через крен и тангаж, не использует pathfinding.
- Ганшип с `canFly = true`, `hoverAttack = true` получает `CHoverAirMoveType`: виснет, взлетает/садится, кружит вокруг цели.
- Здание с `canmove = false` получает `CStaticMoveType`: стоит на земле/воде и не реагирует на приказы движения.

Если ошибиться в `movementClass` или предикатах, юнит либо не загрузится с `content_error`, либо получит не тот контроллер (например, самолёт без `canFly` станет наземным и потребует `MoveDef`).

## Как это работает

Движку нужны две вещи: чем юнит умеет двигаться и по какой поверхности ему разрешено ехать. Возможности задаются в `UnitDef`, проходимость наземного юнита — в `MoveDef`. Если класс назван неверно, игра сообщает об ошибке при загрузке.

??? note "Подробности реализации"

    `MoveTypeFactory::GetMoveType(unit, unitDef)` создаёт объект `AMoveType` в заранее выделенном буфере юнита (`amtMemBuffer`); `MoveCtrl.Enable` создаёт `CScriptMoveType` в отдельном `smtMemBuffer`. Классификация задаётся предикатами `UnitDef`:

    | Условие `UnitDef` | MoveType | Примечание |
    |---|---|---|
    | `IsGroundUnit()`: `pathType != -1 && !canFly` | `CGroundMoveType` | Наземные/водные юниты; обязателен `MoveDef` (`movementClass`) |
    | `IsAirUnit()` и `IsStrafingAirUnit()`: `canFly && !(builder \|\| transport \|\| hoverAttack)` | `CStrafeAirMoveType` | Самолёты с аэродинамическим управлением |
    | `IsAirUnit()` и `IsHoveringAirUnit()`: `canFly && (builder \|\| transport \|\| hoverAttack)` | `CHoverAirMoveType` | Ганшипы, вертолёты-строители/транспорты, `hoverAttack` |
    | `IsImmobileUnit()`: `pathType == -1 && !canFly && speed <= 0` | `CStaticMoveType` | Здания/стационарные юниты |
    | `MoveCtrl.Enable(unitID)` | `CScriptMoveType` | Временно заменяет текущий MoveType, сохраняя `prevMoveType` |

    > Важно (`VERIFIED_SOURCE`): UnitDef-тег `airStrafe` **не переключает** класс `StrafeAirMoveType`/`HoverAirMoveType`. Он читается только в `CHoverAirMoveType` (влияет на манёвр кружения/атаки) и доступен через `SetGunshipMoveTypeData`. Выбор класса определяется `IsStrafingAirUnit()`/`IsHoveringAirUnit()`.

    `UnitDef` назначает `pathType` по `movementClass` при `RequireMoveDef()` (`canmove && speed > 0 && !canFly`); если `movementClass` не найден — ошибка загрузки определения. `Spring.MoveCtrl.SetMoveDef(unitID, moveDef)` умеет менять `MoveDef` у ground-юнита во время игры (по имени или `pathType`), но не для авиации/зданий.

    ```mermaid
    flowchart TD
        A[CUnit::Update] --> B[MoveType::Update]
        B --> C{тип MoveType}
        C -->|Ground| D["CGroundMoveType::Update\nTraversalPlan: path + avoidance + accel/heading\nPreCollisions: collisions/skid/falling"]
        D --> E[HandleObjectCollisions → resultantForces]
        E --> F[Update: Move + AdjustPosToWaterLine]
        C -->|StrafeAir| G["CStrafeAirMoveType::Update\nUpdateAirPhysics / Maneuver / Attack / Land"]
        C -->|HoverAir| H["CHoverAirMoveType::Update\nFlying / Hovering / Landing / Takeoff"]
        C -->|Static| I["UpdateLanded: держит на ground/water"]
        C -->|Script| J["CScriptMoveType::Update\nэкстраполяция velVec + gravity/wind/drag"]
    ```

### Общая база `AMoveType`

Для обычной настройки скорости не трогайте внутренний класс. Используйте `speed` у типа юнита и сравнивайте поведение на одинаковой местности.

??? note "Подробности реализации"

    `AMoveType` хранит `goalPos`, `progressState` (`Done=0`, `Active=1`, `Failed=2`), `maxSpeed` (текущий лимит, эльмы/кадр), `maxSpeedDef` (из `UnitDef.speed / GAME_SPEED`), `maxWantedSpeed`, `maneuverLeash`, `waterline`, `useWantedSpeed[2]`; `GAME_SPEED = 30`.

    - `SetMaxSpeed` используется главным образом Lua (`MoveCtrl.SetGroundMoveTypeData("maxSpeed", ...)`) и клампится снизу к `0.001`.
    - `useWantedSpeed[0]` (индивидуальные приказы) и `useWantedSpeed[1]` (групповые/формационные) управляют тем, будет ли `CSelectedUnitsHandlerAI` перезаписывать `maxWantedSpeed` (см. [groups-formations.md](groups-formations.md)).
    - `AMoveType::SlowUpdate()` обновляет блокировочную карту (`UpdateGroundBlockMap`) для наземных юнитов на земле/в воде — юнит перерегистрируется в `GroundBlockingObjectMap` при смене клетки.
    - `UpdateCollisionMap()` вызывает `quadField.MovedUnit(owner)` при изменении позиции; частота задаётся modrule `unitQuadPositionUpdateRate` (по умолчанию 3 кадра).

### `MoveDef` (movement class)

`MoveDef` описывает проходимость, футпринт, скорость на типах местности и параметры pathfinding. Загружается из `gamedata/movedefs.lua` (таблица `MoveDefs`, не более `MAX_MOVE_DEFS = 256`). Подробная таблица полей — в [ground.md](ground.md#movedef-поля-и-значения-по-умолчанию) и [pathfinding/movemath.md](../pathfinding/movemath.md).

Классы скорости (`MoveDef::SpeedModClass`): `Tank=0`, `KBot=1`, `Hover=2`, `Ship=3`. Если `speedModClass` не задан, он угадывается по имени `MoveDef`: `boat`/`ship` → `Ship`, `hover` → `Hover`, `tank` → `Tank`, иначе `KBot`.

## Практическая реализация

Сделаем наземный юнит с собственным `MoveDef` из шаблона `examples/templates/rts-starter` и проверим, что движок выбрал `CGroundMoveType`.

### Шаг 1. Создайте `MoveDef`

Файл `gamedata/movedefs.lua` возвращает массив таблиц (ключи читаются без учёта регистра):

```lua
return {
    {
        name          = "ground_small",
        footprintX    = 2,
        footprintZ    = 2,
        maxSlope      = 30,
        maxWaterDepth = 12,
        speedModClass = 0, -- 0 = Tank, 1 = KBot, 2 = Hover, 3 = Ship
        crushStrength = 0,
    },
}
```

Для юнита-танка можно взять готовый пример из `examples/projects/06-tank-rotating-turret/gamedata/movedefs.lua` (`tank_small`, `speedModClass = 0`, `footprintX/Z = 2`, `maxSlope = 25`, `maxWaterDepth = 8`, `crushStrength = 20`).

### Шаг 2. Подключите `MoveDef` к `UnitDef`

В `units/my_tank.lua` задайте движение и `movementClass`, совпадающий с `name` из `MoveDef`:

```lua
return {
    my_tank = {
        name = "My Tank",
        objectname = "starter_tank.s3o",
        script = "none.lua",

        canmove    = true,       -- включает RequireMoveDef()
        speed      = 96,         -- эльмы/с
        rSpeed     = 40,         -- скорость заднего хода, эльмы/с
        maxAcc     = 0.2,        -- эльмы/кадр² (НЕ эльмы/с²)
        maxDec     = 0.25,
        turnRate   = 700,        -- 1/65536 оборота за кадр
        turnInPlace = true,

        footprintX = 2,
        footprintZ = 2,
        movementClass = "ground_small",
    },
}
```

Для готового примера см. `examples/projects/06-tank-rotating-turret/units/tank.lua` (танк с `movementClass = "tank_small"`), `examples/projects/08-infantry-unit/units/light_infantry.lua` (KBot `infantry_bot`), `examples/projects/09-air-unit/units/sky_gunship.lua` (ганшип без `MoveDef`), `examples/projects/10-naval-unit/units/patrol_boat.lua` и `minisub.lua` (Ship/подлодка).

### Шаг 3. Проверьте в игре

1. Запустите локальную игру, выполните `/cheat` и `/give my_tank`.
2. Выделите танк и отдайте приказ на движение по пересечённой местности. Танк должен плавно разгоняться/тормозить, поворачивать с инерцией и замедляться на склоне/в воде (согласно `MoveDef`).
3. Выполните в консоли или отладочном виджете:

```lua
local unitID = Spring.GetSelectedUnits()[1]
if unitID then
    local mt = Spring.GetUnitMoveTypeData(unitID)
    Spring.Echo("movetype:", mt.name, "maxSpeed:", mt.maxSpeed, "goalRadius:", mt.goalRadius)
end
```

Ожидаемый результат: `name == "ground"`; `maxSpeed` примерно равен `speed` юнита (в эльмах/с); при движении заполняются поля текущей/следующей точки пути. Для самолёта `name == "airplane"`, для ганшипа `name == "gunship"`, для здания `name == "static"`, для `MoveCtrl` — `name == "script"`.

4. Чтобы проверить, что путь действительно строится, вызовите `Spring.GetUnitEstimatedPath(unitID)` у движущегося ground-юнита — он вернёт массив точек текущего оценочного пути (для авиации/зданий не работает).
5. Ошибки загрузки `movementClass` ищите в `infolog.txt`: при отсутствии `MoveDef` движок пишет `content_error` и определение юнита не загружается.

### Настройка движения в runtime

`Spring.MoveCtrl.SetGroundMoveTypeData`, `SetAirMoveTypeData` и `SetGunshipMoveTypeData` работают с текущим обычным MoveType (включать `MoveCtrl.Enable` не требуется) и возвращают число применённых полей. Пример для наземного юнита (`PARTIAL`, иллюстрация API):

```lua
local unitID = Spring.GetSelectedUnits()[1]
if unitID then
    local applied = Spring.MoveCtrl.SetGroundMoveTypeData(unitID, {
        maxSpeed  = 140,  -- эльмы/с
        accRate   = 0.25, -- эльмы/кадр²
        decRate   = 0.4,
        turnRate  = 1200, -- 1/65536 оборота за кадр
        sqSkidSpeedMult = 0.7,
    })
    Spring.Echo("applied fields:", applied)
end
```

Если тип движения не `ground`, функция вернёт Lua error о несовместимом MoveType. Неизвестный ключ даёт предупреждение и не применяется.

## Пример кода

Пример synced-гаджета, который проверяет наличие `MoveDef` у созданного юнита и логирует выбранный тип движения (иллюстрация, `PARTIAL`):

```lua
-- LuaRules/Gadgets/move_audit.lua
local gadget = gadget or {}

function gadget:UnitCreated(unitID, unitDefID, unitTeam)
    local ud = UnitDefs[unitDefID]
    if not ud then return end
    local mt = Spring.GetUnitMoveTypeData(unitID)
    local md = ud.moveDef
    Spring.Echo(("[move_audit] %s: moveType=%s moveDef=%s")
        :format(ud.name, mt and mt.name or "?", md and md.name or "(нет)"))
end

return gadget
```

> В `UnitDefs` Lua-таблица `MoveDef` доступна как `ud.moveDef` (`moveData` — устаревший алиас), а тег определения по-прежнему называется `movementClass`. У авиации и зданий `moveDef` отсутствует. Точный перечень полей смотрите в сгенерированном справочнике `docs/definitions/unitdefs/` и `inventory/unitdefs.json`.

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `UnitDef.canmove` | bool | `false` | Разрешает движение; вместе с `speed > 0` и `!canFly` требует `movementClass` | `canmove = true` |
| `UnitDef.speed` | float | `0` | Максимальная скорость в эльмах/с | `speed = 96` |
| `UnitDef.rSpeed` | float | `0` | Скорость заднего хода, эльмы/с; 0 — задний ход недоступен | `rSpeed = 40` |
| `UnitDef.maxAcc`, `maxDec` | float | `0.5` / `= maxAcc` | Ускорение/торможение в **эльмах/кадр²** | `maxAcc = 0.2` |
| `UnitDef.turnRate` | int | `0` | Скорость поворота, 1/65536 оборота за кадр; у ground клампится к `[1, 32767]` | `turnRate = 700` |
| `UnitDef.movementClass` | string | нет | Имя `MoveDef` из `gamedata/movedefs.lua` (обязателен для ground-юнита) | `movementClass = "ground_small"` |
| `UnitDef.canFly` | bool | `false` | Переключает на авиационный MoveType и убирает требование `MoveDef` | `canFly = true` |
| `UnitDef.hoverAttack` | bool | `false` | Вместе с `canFly` даёт `CHoverAirMoveType` | `hoverAttack = true` |
| `UnitDef.airStrafe` | bool | `true` | Влияет только на кружение/атаку `CHoverAirMoveType`, не выбирает класс | `airStrafe = true` |
| `MoveDef.name` | string | `""` | Ключ для `movementClass` (нижний регистр) | `name = "ground_small"` |
| `MoveDef.speedModClass` | int | авто по имени | `0` Tank, `1` KBot, `2` Hover, `3` Ship | `speedModClass = 0` |
| `MoveDef.footprintX/Z` | int | `1` | Футпринт в клетках heightmap (округляется до нечётного размера) | `footprintX = 2` |
| `MoveDef.maxSlope` | float | `60` Tank/KBot, `15` Hover | Максимальный уклон в градусах (клампится к 60 и пересчитывается в `1 - cos(угол*1.5)`) | `maxSlope = 30` |
| `MoveDef.maxWaterDepth` | float | `+1e6` | Для Tank/KBot/Hover: при `-height > depth` клетка непроходима | `maxWaterDepth = 12` |
| `MoveDef.minWaterDepth` | float | `-1e6` | Для Ship: требуется `-height >= depth` | `minWaterDepth = 2` |
| `MoveDef.crushStrength` | float | `10.0` | Порог crush для юнитов/фич | `crushStrength = 20` |
| `MoveDef.subMarine` | bool | `false` | Только для `Ship`: подлодка (меняет `waterline` по умолчанию и правила блокировки) | `subMarine = true` |
| `MoveDef.avoidMobilesOnPath` | bool | `true` | Учитывать движущихся/простаивающих юнитов при steering | `avoidMobilesOnPath = true` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Юнит не появляется, в логе `content_error`, упоминается `movementClass` | `canmove = true`, `speed > 0`, `!canFly`, но `movementClass` не найден среди `MoveDef.name` | Сверьте строку с `gamedata/movedefs.lua` (регистр не важен); убедитесь, что файл `movedefs.lua` подключён в `gamedata/defs.lua` |
| Танк не двигается, но ошибок загрузки нет | `canmove = false`, `speed = 0` или юнит получил `CStaticMoveType` | Проверьте `Spring.GetUnitMoveTypeData(unitID).name` — должно быть `"ground"`; для здания это нормально |
| Самолёт ведёт себя как наземный/не летает | Забыт `canFly = true`; тогда юнит попадает в `IsGroundUnit()`/`IsImmobileUnit()` | Добавьте `canFly = true`; для ганшипа также `hoverAttack = true` или `builder`/`transport` |
| `airStrafe = false` не делает самолёт истребителем/ганшипом другого класса | `airStrafe` не участвует в выборе класса MoveType | Класс задают `canFly`, `builder`, `transport`, `hoverAttack` |
| `turnRate = 0` не даёт мгновенный поворот | У `CGroundMoveType` `turnRate` клампится к `[1, 32767]`; 0 превращается в минимальную скорость поворота | Задайте `turnRate` явно (например, `700`) |
| `SetGroundMoveTypeData` возвращает 0 или ошибку типа | Юнит не ground-типа (авиация/здание/`MoveCtrl`) или неверный ключ | Проверьте `GetUnitMoveTypeData(id).name`; для авиации используйте `SetAirMoveTypeData`/`SetGunshipMoveTypeData` |
| `maxAcc = 5` даёт мгновенный разгон | `maxAcc`/`maxDec` измеряются в эльмах/**кадр²**, а не в эльмах/с² | Умножьте желаемое ускорение в эльмах/с² на 1/900 (разделите на `GAME_SPEED² = 900`) |
| Юнит «стоит» на воде или не выходит на берег | Неверный `speedModClass`/`maxWaterDepth`/`minWaterDepth` в `MoveDef` | Для корабля `minWaterDepth` задаёт требуемую глубину; для танка `maxWaterDepth` — допустимую глубину воды; см. [movement/naval-submarine.md](naval-submarine.md) |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Фабрика `MoveTypeFactory`:**

    ```cpp
    if (ud->IsGroundUnit())       -> CGroundMoveType
    if (ud->IsAirUnit())
        if (ud->IsStrafingAirUnit()) -> CStrafeAirMoveType
        else                         -> CHoverAirMoveType
    else                          -> CStaticMoveType
    ```

    `amtMemBuffer` — буфер внутри `CUnit`, достаточный для любого обычного MoveType (`static_assert` по размерам); `smtMemBuffer` — отдельный буфер под `CScriptMoveType`, чтобы не выделять память в рантайме. `GetMoveType` полагается на инварианты (`IsGroundUnit` требует `!canfly && pathType != -1`; `IsAirUnit` требует `canfly && pathType == -1`).

    **Смена MoveType через `MoveCtrl`:** `CUnit::EnableScriptMoveType()` сохраняет `prevMoveType`, вызывает `Disconnect()`, создаёт `CScriptMoveType`; `DisableScriptMoveType()` удаляет скриптовый контроллер, восстанавливает прежний, вызывает `Connect()`, сбрасывает цель на `oldPos` и останавливает движение.

    **Предикаты `UnitDef`:**

    | Предикат | Формула |
    |---|---|
    | `IsImmobileUnit` | `pathType == -1U && !canfly && speed <= 0` |
    | `IsBuildingUnit` | `IsImmobileUnit() && !yardmap.empty()` |
    | `IsGroundUnit` | `pathType != -1U && !canfly` |
    | `IsAirUnit` | `pathType == -1U && canfly` |
    | `IsStrafingAirUnit` | `IsAirUnit() && !(IsBuilderUnit() \|\| IsTransportUnit() \|\| hoverAttack)` |
    | `IsHoveringAirUnit` | `IsAirUnit() && (IsBuilderUnit() \|\| IsTransportUnit() \|\| hoverAttack)` |
    | `IsFighterAirUnit` | `IsStrafingAirUnit() && HasWeapon(0) && !HasBomberWeapon(0)` |
    | `IsBomberAirUnit` | `IsStrafingAirUnit() && HasWeapon(0) && HasBomberWeapon(0)` |
    | `RequireMoveDef` | `canmove && speed > 0 && !canfly` |

    `pathType` заполняется из `moveDefHandler.GetMoveDefByName(movementClass)`, при отсутствии — `content_error`. `canSubmerge = tag("canSubmerge") && canfly` — только для воздушных юнитов.

    **Поля `UnitDef` движения:** `speed`, `rSpeed`/`maxReverseVelocity`, `maxAcc`/`acceleration` (0.5), `maxDec`/`brakeRate` (= `maxAcc`), `turnRate` (0), `turnInPlace` (true), `turnInPlaceSpeedLimit`, `turnInPlaceAngleLimit`, `minCollisionSpeed` (1.0), `rollingResistanceCoefficient` (0.05), `groundFrictionCoefficient` (0.01), `atmosphericDragCoefficient` (1.0), `pushResistant` (false), `minWaterDepth`/`maxWaterDepth`/`waterline`. Значения `aircraft`: `wingDrag=0.07`, `wingAngle=0.08`, `frontToSpeed=0.1`, `speedToFront=0.07`, `myGravity=0.4`, `crashDrag=0.005`, `maxBank=0.8`, `maxPitch=0.45`, `turnRadius=500`, `verticalSpeed=3`, `maxAileron=0.015`, `maxElevator=0.01`, `maxRudder=0.004`; для истребителей/бомбардировщиков `maxAcc = 0.065`, бомберу `turnRadius` удваивается, если остался `500`.

    **`CStaticMoveType`:** отключает `useWantedSpeed[0/1]`; `Update()` всегда `false`; `SlowUpdate()` удерживает здание: если `FloatOnWater() && IsInWater()` — на `-waterline`, иначе на `CGround::GetHeightReal(x, z)`; транспортируемые здания пропускаются. `CUnit::FloatOnWater()` для юнитов с `moveDef` спрашивает `moveDef->FloatOnWater()` (`Hover`/`Ship`), для остальных — `UnitDef::floatOnWater`.

    **`CScriptMoveType`:** создаётся только через `MoveCtrl.Enable`; подавляет `StartMoving/StopMoving/KeepPointingTo/SetGoal/SetMaxSpeed/SetWantedMaxSpeed`; использует матрицу вместо `heading` (`UseHeading(false)`). Подробнее — [script-move.md](script-move.md).

    **Ограничения:** `MoveCtrl.Enable` не сбрасывает `collidableStateBits`/физическое состояние; `CScriptMoveType` не выполняет столкновений с юнитами/рельефом, кроме `trackGround`/`trackLimits`; после `Disable` прежний MoveType получает `SetGoal(oldPos)` и останавливается; авиация не имеет `MoveDef` и не использует pathfinding; `SetMoveDef` не работает для авиации/зданий.

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [MoveTypeFactory.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveTypeFactory.cpp#L23-L60) — выбор контроллера.
    - [UnitDef.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L67-L82), [UnitDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L518-L625) — предикаты и поля.
    - [MoveType.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveType.h#L24-L118), [MoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveType.cpp#L65-L114) — база `AMoveType`, блокировочная карта и `QuadField`.
    - [MoveDefHandler.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.h#L33-L218), [MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L84-L176) — загрузка `MoveDef`, `SpeedModClass`, `PostSimInit`.
    - [StaticMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StaticMoveType.cpp#L20-L48) — статический контроллер.
    - [ScriptMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L57-L193) — скриптовый контроллер.
    - [LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L780-L1029) — `SetMoveDef`, `Set*MoveTypeData`.
    - [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5895-L5910), [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6143-L6160) — `GetUnitEstimatedPath`, `GetUnitMoveTypeData`.
    - [HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L109-L115) — `airStrafe` только в hover-контроллере.

    Статус: архитектура и значения — `VERIFIED_SOURCE`; примеры и Lua-фрагменты — `PARTIAL` (не запускались в движке в рамках документации). Поле `UnitDefs[id].movetype`/`movementclass` проверяйте по сгенерированному справочнику `docs/definitions/unitdefs/`.

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L987-L1029`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L987-L1029)
    - [`rts/Sim/Misc/ModInfo.cpp#L43`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L43)
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp#L498-L533`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L498-L533)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L120-L166`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L120-L166)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L97-L116`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L97-L116)
    - [`rts/Sim/MoveTypes/MoveDefHandler.h#L115-L142`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.h#L115-L142)
    - [`rts/Sim/MoveTypes/MoveType.cpp#L65-L79`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveType.cpp#L65-L79)
    - [`rts/Sim/MoveTypes/MoveType.cpp#L81-L114`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveType.cpp#L81-L114)
    - [`rts/Sim/MoveTypes/MoveType.cpp#L87-L94`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveType.cpp#L87-L94)
    - [`rts/Sim/Units/Unit.cpp#L670-L701`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L670-L701)
    - [`rts/Sim/Units/UnitDef.cpp#L518-L523`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L518-L523)
    - [`rts/Sim/Units/UnitDef.cpp#L593-L625`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L593-L625)
    - [`rts/Sim/Units/UnitDef.h#L82`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L82)

## Связанные материалы

- [movetypes.md](movetypes.md) — выбор и жизненный цикл MoveType, смена через `MoveCtrl`, `StaticMoveType`.
- [ground.md](ground.md) — `CGroundMoveType`: `MoveDef`, скорость, поворот, столкновения, толкание, crush, skid, вода/waterline.
- [air.md](air.md) — `CStrafeAirMoveType`: самолёты, аэродинамика, взлёт/посадка, краш, `SetAirMoveTypeData`.
- [hover.md](hover.md) — `CHoverAirMoveType`: ганшипы/транспорты/строители, зависание, патрулирование, `SetGunshipMoveTypeData`.
- [naval-submarine.md](naval-submarine.md) — корабли, подводные лодки, `minWaterDepth`, `waterline`, `isSubmarine`, `canSubmerge`.
- [script-move.md](script-move.md) — `Spring.MoveCtrl` и `CScriptMoveType` (полный API и примеры).
- [groups-formations.md](groups-formations.md) — групповые приказы, CTRL/ALT-модификаторы, формации.
- [turning-acceleration.md](turning-acceleration.md) — ускорение, торможение, разворот, задний ход, инерция поворота.
- [pathfinding/index.md](../pathfinding/index.md) — как MoveType получает путь.

## Следующий шаг

[Перейти к разделу «Pathfinding» →](../pathfinding/index.md)

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Физика](../physics/index.md){ .md-button }

[Далее: Pathfinding →](../pathfinding/index.md){ .md-button .md-button--primary .lesson-next }

</div>
