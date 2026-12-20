# Типы движения и их выбор

Страница объясняет, как Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) выбирает класс `MoveType` для юнита, какие поля `UnitDef` на это влияют и как переключить контроллер из Lua. Сначала — практическая таблица и примеры, затем — жизненный цикл и внутреннее устройство.

## Что это такое

`MoveTypeFactory::GetMoveType(unit, unitDef)` при создании юнита выбирает один из пяти контроллеров движения:

| Класс | Когда назначается | Кратко |
|---|---|---|
| `CGroundMoveType` | `IsGroundUnit()` (`pathType != -1 && !canFly`) | Танки, боты, корабли, ховеры; требует `MoveDef` |
| `CStrafeAirMoveType` | `IsAirUnit()` и `IsStrafingAirUnit()` | Самолёты: `!builder && !transport && !hoverAttack` |
| `CHoverAirMoveType` | `IsAirUnit()` и `IsHoveringAirUnit()` | Ганшипы, вертолёты-строители/транспорты, `hoverAttack` |
| `CStaticMoveType` | `IsImmobileUnit()` (`pathType == -1 && !canFly && speed <= 0`) | Здания и стационарные объекты |
| `CScriptMoveType` | `Spring.MoveCtrl.Enable(unitID)` | Полный контроль из Lua; временно заменяет текущий |

## Зачем это нужно

Поля `UnitDef` одновременно определяют и внешний вид движения, и доступные механики:

- `canFly = false`, `canmove = true`, `speed > 0`, `movementClass = "..."` → наземный юнит с pathfinding, уклоном, задним ходом и столкновениями;
- `canFly = true`, `hoverAttack = false` → самолёт, который не может висеть и использует аэродинамические эвристики;
- `canFly = true`, `hoverAttack = true` (или `builder`/`transport`) → ганшип/витолёт, который виснет и садится;
- `canmove = false` → здание с `CStaticMoveType`.

`airStrafe` **не переключает** класс между `CStrafeAirMoveType` и `CHoverAirMoveType` — он читается только внутри `CHoverAirMoveType` и меняет кружение/атаку.

## Практическая реализация

### Выбор типа через `UnitDef`

```lua
-- Наземный танк
canmove = true, speed = 96, canFly = false, movementClass = "ground_small"

-- Самолёт
canFly = true, hoverAttack = false, builder = false, transport = false

-- Ганшип
canFly = true, hoverAttack = true

-- Здание
canmove = false, speed = 0
```

### Переключение в runtime

```lua
local unitID = Spring.GetSelectedUnits()[1]
if unitID then
    -- Включить скриптовый контроллер (полный контроль из Lua)
    Spring.MoveCtrl.Enable(unitID)
    Spring.Echo("now script:", Spring.GetUnitMoveTypeData(unitID).name)

    -- Вернуть обычный MoveType (юнит остановится в oldPos)
    Spring.MoveCtrl.Disable(unitID)
end
```

Для наземного юнита можно сменить `MoveDef` без `MoveCtrl`: `Spring.MoveCtrl.SetMoveDef(unitID, movementClassOrPathType)` (возвращает `true/false`; не работает для авиации и зданий).

### Как проверить

Вызовите `Spring.GetUnitMoveTypeData(unitID).name` у созданного юнита:

- `"ground"` — `CGroundMoveType`;
- `"airplane"` — `CStrafeAirMoveType`;
- `"gunship"` — `CHoverAirMoveType`;
- `"static"` — `CStaticMoveType`;
- `"script"` — `CScriptMoveType`.

Если имя не совпадает с ожидаемым, проверьте `canFly`, `hoverAttack`, `builder`, `transport`, `canmove`, `speed` и `movementClass`.

## Предикаты `UnitDef`

| Предикат | Формула | Значение |
|---|---|---|
| `IsImmobileUnit` | `pathType == -1U && !canfly && speed <= 0` | здание/турель/стационарный объект |
| `IsBuildingUnit` | `IsImmobileUnit() && !yardmap.empty()` | имеет yardmap |
| `IsGroundUnit` | `pathType != -1U && !canfly` | есть `MoveDef` |
| `IsAirUnit` | `pathType == -1U && canfly` | нет `MoveDef` |
| `IsStrafingAirUnit` | `IsAirUnit() && !(IsBuilderUnit() \|\| IsTransportUnit() \|\| hoverAttack)` | самолёт |
| `IsHoveringAirUnit` | `IsAirUnit() && (IsBuilderUnit() \|\| IsTransportUnit() \|\| hoverAttack)` | ганшип/витолёт |
| `IsFighterAirUnit` | `IsStrafingAirUnit() && HasWeapon(0) && !HasBomberWeapon(0)` | истребитель (влияет на `loopbackAttack`, `turnRadius`) |
| `IsBomberAirUnit` | `IsStrafingAirUnit() && HasWeapon(0) && HasBomberWeapon(0)` | бомбардировщик (`turnRadius` по умолчанию удваивается) |
| `RequireMoveDef` | `canmove && speed > 0 && !canfly` | нужен `movementClass` |

Связанные поля `UnitDef`:

- `pathType` заполняется в `UnitDef::UnitDef` из `moveDefHandler.GetMoveDefByName(movementClass)`, при отсутствии — `content_error`.
- `canSubmerge = tag("canSubmerge") && canfly` — подводное погружение доступно только воздушным юнитам.
- `airStrafe` (default `true`) читается в `CHoverAirMoveType` как режим «стрейфа» при кружении/атаке и **не** выбирает между Strafe и Hover контроллерами.
- `aircraft` default-значения: `wingDrag=0.07`, `wingAngle=0.08`, `frontToSpeed=0.1`, `speedToFront=0.07`, `myGravity=0.4`, `crashDrag=0.005`, `maxBank=0.8`, `maxPitch=0.45`, `turnRadius=500`, `verticalSpeed=3`, `maxAileron=0.015`, `maxElevator=0.01`, `maxRudder=0.004`; для истребителей/бомбардировщиков `maxAcc` по умолчанию `0.065`, бомберу `turnRadius` удваивается, если остался `500`.

## `CStaticMoveType`

- Назначается всему, что `IsImmobileUnit()`. В конструкторе отключает `useWantedSpeed[0/1]` и регистрирует `GeneralMoveType` в ECS.
- `Update()` всегда `false`; `SlowUpdate()` удерживает здание на поверхности: если юнит плавает (`FloatOnWater() && IsInWater()`) — на `-waterline`, иначе на `CGround::GetHeightReal(x,z)`. Транспортируемые здания пропускаются.
- `CUnit::FloatOnWater()` для юнитов с `moveDef` спрашивает `moveDef->FloatOnWater()` (`Hover`/`Ship`), для авиации/зданий — `UnitDef::floatOnWater`.

## `CScriptMoveType`

Создаётся только через `Spring.MoveCtrl.Enable(unitID)`. Полностью подавляет `StartMoving/StopMoving/KeepPointingTo/SetGoal/SetMaxSpeed/SetWantedMaxSpeed` (переопределены пустыми методами), использует матрицу трансформации вместо `heading` (`UseHeading(false)`) и собственный интегратор. Подробнее — [script-move.md](script-move.md).

## Жизненный цикл обычного `MoveType`

- **Ground** (`CGroundMoveType::Update`): ранние выходы для транспортируемого, `IsSkidding()`, `IsFalling()`; применяет `resultantForces`, `AdjustPosToWaterLine()`, затем `OwnerMoved` для проверки «idling». Пока юнит в `SKIDDING`/`FALLING`, обычное следование по пути не работает.
- **Air**: `AAirMoveType::Update` поддерживает `UseHeading`-трюк для прикреплённых/отцеплённых юнитов и в основном возвращает `false`; реальное обновление выполняют наследники в своих `Update()`. Состояния `aircraftState`: `LANDED`, `FLYING`, `LANDING`, `CRASHING`, `TAKEOFF`, `HOVERING`.
- **Script**: `CScriptMoveType::Update` обновляет `rot += rotVel` (если `useRotVel`), при `extrapolate` интегрирует `velVec`, гравитацию, ветер, `relVel`, `drag`; затем `trackGround`/`CheckLimits`/`trackSlope`, блокировку и `MoveCtrlNotify`.

## Пример кода

Определение трёх юнитов с разными типами движения (иллюстрация, `PARTIAL`):

```lua
return {
    my_tank = {
        canmove = true, speed = 90, canFly = false,
        movementClass = "ground_small",
        turnRate = 700, maxAcc = 0.2, maxDec = 0.25,
    },
    my_plane = {
        canmove = true, speed = 300, canFly = true,
        hoverAttack = false, builder = false, transport = false,
        turnRadius = 500, myGravity = 0.4,
    },
    my_gunship = {
        canmove = true, speed = 120, canFly = true,
        hoverAttack = true, cruiseAltitude = 110,
        airHoverFactor = -1, airStrafe = true,
    },
}
```

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример |
|---|---|---|---|---|
| `canFly` | bool | `false` | Переключает на авиационный MoveType; убирает требование `MoveDef` | `canFly = true` |
| `hoverAttack` | bool | `false` | Вместе с `canFly` выбирает `CHoverAirMoveType` | `hoverAttack = true` |
| `builder`, `transport` | bool | `false` | Вместе с `canFly` выбирают `CHoverAirMoveType` | `builder = true` |
| `canmove`, `speed` | bool, number | `false`, `0` | Для ground-юнита требуют `movementClass` | `canmove = true, speed = 96` |
| `movementClass` | string | нет | Имя `MoveDef` | `movementClass = "ground_small"` |
| `airStrafe` | bool | `true` | Режим кружения/атаки в `CHoverAirMoveType` | `airStrafe = true` |
| `canSubmerge` | bool | `false` | Только при `canFly`: ныряние под воду | `canSubmerge = true` |
| `myGravity` | float | `0.4` | Множитель гравитации для авиации/юнитов | `myGravity = 0.4` |
| `useWantedSpeed[0/1]` | bool | `true` (static — `false`) | Управление `maxWantedSpeed` индивидуально/группой | `SetGroundMoveTypeData(id, "useWantedSpeed[1]", false)` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `content_error` при загрузке ground-юнита | `canmove=true`, `speed>0`, `!canFly`, но `movementClass` не найден | Сверьте имя с `MoveDef.name`; проверьте подключение `movedefs.lua` |
| Самолёт стал наземным/пропал | Забыт `canFly = true` или `pathType != -1` | Проверьте `GetUnitMoveTypeData(id).name`; для авиации не задавайте `movementClass` |
| `airStrafe=false` не меняет класс движения | `airStrafe` не участвует в выборе MoveType | Класс задают `canFly`, `hoverAttack`, `builder`, `transport` |
| `MoveCtrl.Disable` оставляет юнит в движении/не там | После `Disable` прежний MoveType получает `SetGoal(oldPos)` и `StopMoving()` | Ожидайте остановку в старой позиции; при необходимости отдайте новый приказ |
| `SetMoveDef` возвращает `false` | Юнит не ground-типа или `MoveDef` не найден | Используйте для ground-юнитов; проверьте имя/индекс `MoveDef` |
| Здание реагирует на приказы движения | `CStaticMoveType` не обрабатывает `StartMoving` | Для перемещения здания используйте `SetUnitPosition` или `MoveCtrl.Enable` |
| `canSubmerge` не работает у корабля/подлодки | `canSubmerge` — флаг авиации (`canfly && canSubmerge`) | Для подлодки задавайте `MoveDef.subMarine = true` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    ```cpp
    if (ud->IsGroundUnit())       -> CGroundMoveType
    if (ud->IsAirUnit())
        if (ud->IsStrafingAirUnit()) -> CStrafeAirMoveType
        else                         -> CHoverAirMoveType
    else                          -> CStaticMoveType
    ```

    - `amtMemBuffer` — буфер внутри `CUnit`, достаточный для любого обычного MoveType (`static_assert` по размерам); `smtMemBuffer` — отдельный буфер под `CScriptMoveType`. Это исключает динамическое выделение памяти на каждый апдейт.
    - `GetMoveType` не создаёт объект для `canFly` с `pathType != -1` и т.п.: инварианты проверяются `assert`-ами.
    - `CUnit::EnableScriptMoveType()` сохраняет `prevMoveType`, отсоединяет его (`Disconnect`) и подменяет `moveType` на `CScriptMoveType`; `DisableScriptMoveType()` уничтожает скриптовый контроллер, возвращает прежний, вызывает `Connect()`, сбрасывает цель на `oldPos` и останавливает движение.
    - `CStaticMoveType`: `Update()` = `false`; `SlowUpdate()` ставит `pos.y` на `-waterline` при `FloatOnWater() && IsInWater()`, иначе `CGround::GetHeightReal(x,z)`; транспортируемые пропускаются.
    - `CScriptMoveType` подавляет методы `AMoveType`, устанавливает `UseHeading(false)`, в `Update` интегрирует `rot`, `velVec`, `grav`, `wind`, `relVel`, `drag`, затем `trackGround`/`CheckLimits`/`trackSlope`/`Block`.

    **Ограничения переключения:**

    - `MoveCtrl.Enable` **не** сбрасывает `collidableStateBits`/физическое состояние; `CScriptMoveType` при движении вызывает `owner->Block()`, если `noBlocking == false`, но сам не выполняет столкновений с юнитами/рельефом, кроме `trackGround`/`trackLimits`.
    - После `MoveCtrl.Disable` прежний MoveType получает `SetGoal(oldPos)` и `StopMoving()`.
    - Авиация не имеет `MoveDef` и не использует pathfinding; `Spring.GetUnitEstimatedPath` работает только для `CGroundMoveType`.
    - `CStaticMoveType` не реагирует на `StartMoving`; чтобы сдвинуть здание, используйте `Spring.SetUnitPosition` или `MoveCtrl.Enable`.

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [MoveTypeFactory.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveTypeFactory.cpp#L23-L60) — выбор класса.
    - [UnitDef.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L67-L82), [UnitDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L518-L569), [UnitDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L593-L646) — предикаты, `pathType`, `airStrafe`, авиационные дефолты.
    - [Unit.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L670-L701), [Unit.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1787-L1795) — смена MoveType и `FloatOnWater`.
    - [StaticMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StaticMoveType.cpp#L20-L48), [StaticMoveType.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StaticMoveType.h#L17-L26).
    - [ScriptMoveType.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.h#L8-L90), [ScriptMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L57-L193).
    - [GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L633-L750) — ранние выходы и `OwnerMoved`.
    - [AAirMoveType.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.h#L20-L28), [AAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.cpp#L153-L165).
    - [MoveType.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveType.h#L116-L118) — `useWantedSpeed`.
    - [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5893-L5910) — `GetUnitEstimatedPath` только для ground.
    - [LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L987-L1029) — `SetMoveDef`.

    Статус: правила выбора и ограничения — `VERIFIED_SOURCE`; примеры — `PARTIAL`.

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L633-L682`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L633-L682)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L724-L750`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L724-L750)
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp#L109-L115`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L109-L115)
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp#L498-L533`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L498-L533)
    - [`rts/Sim/MoveTypes/ScriptMoveType.cpp#L126-L162`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L126-L162)
    - [`rts/Sim/MoveTypes/ScriptMoveType.cpp#L57-L68`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L57-L68)
    - [`rts/Sim/MoveTypes/ScriptMoveType.cpp#L98-L163`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L98-L163)
    - [`rts/Sim/MoveTypes/StaticMoveType.cpp#L20-L30`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StaticMoveType.cpp#L20-L30)
    - [`rts/Sim/MoveTypes/StaticMoveType.cpp#L32-L48`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StaticMoveType.cpp#L32-L48)
    - [`rts/Sim/Units/Unit.cpp#L681-L701`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L681-L701)
    - [`rts/Sim/Units/UnitDef.cpp#L518-L519`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L518-L519)
    - [`rts/Sim/Units/UnitDef.cpp#L521`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L521)
    - [`rts/Sim/Units/UnitDef.cpp#L553-L569`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L553-L569)
    - [`rts/Sim/Units/UnitDef.cpp#L593-L608`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L593-L608)
    - [`rts/Sim/Units/UnitDef.cpp#L640-L646`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L640-L646)

## Связанные материалы

- [index.md](index.md) — обзор движения и `MoveDef`.
- [ground.md](ground.md) — `CGroundMoveType`.
- [air.md](air.md) — `CStrafeAirMoveType`.
- [hover.md](hover.md) — `CHoverAirMoveType`.
- [script-move.md](script-move.md) — `Spring.MoveCtrl` и `CScriptMoveType`.
- [physics/index.md](../physics/index.md) — гравитация и импульсы.

## Следующий шаг

[Наземное движение (`CGroundMoveType`) →](ground.md)
