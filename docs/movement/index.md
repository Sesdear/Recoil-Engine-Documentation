# Движение юнитов (`MoveType`)

Обзор подсистемы передвижения Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Исходники: `rts/Sim/MoveTypes/*`, `rts/Sim/Units/UnitDef.*`, `rts/Sim/Units/Unit.cpp`, `rts/Lua/LuaSyncedMoveCtrl.cpp`, `rts/Game/SelectedUnitsAI.cpp`.

## Как выбирается контроллер движения

`MoveTypeFactory::GetMoveType(unit, unitDef)` создаёт объект `AMoveType` в заранее выделенном буфере юнита (`amtMemBuffer`); `MoveCtrl.Enable` создаёт `CScriptMoveType` в отдельном `smtMemBuffer` ([MoveTypeFactory.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveTypeFactory.cpp#L23-L60), [Unit.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L670-L701)). `VERIFIED_SOURCE`.

Классификация задаётся предикатами `UnitDef` ([UnitDef.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L67-L82)):

| Условие `UnitDef` | MoveType | Примечание |
|---|---|---|
| `IsGroundUnit()`: `pathType != -1 && !canFly` | `CGroundMoveType` | Наземные/водные юниты; обязателен `MoveDef` (`movementClass`) |
| `IsAirUnit()` и `IsStrafingAirUnit()`: `canFly && !(builder \|\| transport \|\| hoverAttack)` | `CStrafeAirMoveType` | Самолёты с аэродинамическим управлением |
| `IsAirUnit()` и `IsHoveringAirUnit()`: `canFly && (builder \|\| transport \|\| hoverAttack)` | `CHoverAirMoveType` | Ганшипы, вертолёты-строители/транспорты, `hoverAttack` |
| `IsImmobileUnit()`: `pathType == -1 && !canFly && speed <= 0` | `CStaticMoveType` | Здания/стационарные юниты |
| `MoveCtrl.Enable(unitID)` | `CScriptMoveType` | Временно заменяет текущий MoveType, сохраняя `prevMoveType` |

> Важно (`VERIFIED_SOURCE`): UnitDef-тег `airStrafe` **не переключает** класс `StrafeAirMoveType`/`HoverAirMoveType`. Он читается только в `CHoverAirMoveType` (влияет на манёвр кружения/атаки) и доступен через `SetGunshipMoveTypeData`. Выбор класса определяется `IsStrafingAirUnit()`/`IsHoveringAirUnit()` ([UnitDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L518-L523), [HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L109-L115), [HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L498-L533)).

`UnitDef` назначает `pathType` по `movementClass` при `RequireMoveDef()` (`canmove && speed > 0 && !canFly`); если `movementClass` не найден — ошибка загрузки определения ([UnitDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L593-L625), [UnitDef.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L82)). `Spring.MoveCtrl.SetMoveDef(unitID, moveDef)` умеет менять `MoveDef` у ground-юнита во время игры (по имени или pathType), но не для авиации/зданий ([LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L987-L1029)).

## Общая база `AMoveType`

`AMoveType` хранит `goalPos`, `progressState` (`Done=0`, `Active=1`, `Failed=2`), `maxSpeed` (текущий лимит, эльмы/кадр), `maxSpeedDef` (из `UnitDef.speed / GAME_SPEED`), `maxWantedSpeed`, `maneuverLeash`, `waterline`, `useWantedSpeed[2]` ([MoveType.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveType.h#L24-L118), [MoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveType.cpp#L65-L79)). `GAME_SPEED = 30` кадров/с.

- `SetMaxSpeed` используется главным образом Lua (`MoveCtrl.SetGroundMoveTypeData("maxSpeed", ...)`) и клампится снизу к `0.001`.
- `useWantedSpeed[0]` (индивидуальные приказы) и `useWantedSpeed[1]` (групповые/формационные) управляют тем, будет ли `CSelectedUnitsHandlerAI` перезаписывать `maxWantedSpeed` (см. [groups-formations.md](groups-formations.md)).
- `AMoveType::SlowUpdate()` обновляет блокировочную карту (`UpdateGroundBlockMap`) для наземных юнитов на земле/в воде — юнит перерегистрируется в `GroundBlockingObjectMap` при смене клетки ([MoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveType.cpp#L81-L114)).
- `UpdateCollisionMap()` вызывает `quadField.MovedUnit(owner)` при изменении позиции; частота вызова задаётся modrule `unitQuadPositionUpdateRate` (по умолчанию 3 кадра) ([MoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveType.cpp#L87-L94), [ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L43)).

## `MoveDef` (movement class)

`MoveDef` описывает проходимость, футпринт, скорость на типах местности и параметры pathfinding. Загружается из `gamedata/movedefs.lua` (таблица `MoveDefs`, не более `MAX_MOVE_DEFS = 256`) ([MoveDefHandler.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.h#L33-L218), [MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L120-L166)). Подробная таблица полей — в [ground.md](ground.md#movedef-поля-и-значения-по-умолчанию) и [pathfinding/movemath.md](../pathfinding/movemath.md).

Классы скорости (`MoveDef::SpeedModClass`): `Tank=0`, `KBot=1`, `Hover=2`, `Ship=3` ([MoveDefHandler.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.h#L115-L142)). Если `speedModClass` не задан, он угадывается по имени MoveDef: `boat`/`ship` → `Ship`, `hover` → `Hover`, `tank` → `Tank`, иначе `KBot` ([MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L97-L116)).

## Структура обновления (упрощённо)

```mermaid
flowchart TD
    A[CUnit::Update] --> B[MoveType::Update]
    B --> C{тип MoveType}
    C -->|Ground| D[CGroundMoveType::Update\nTraversalPlan: path + avoidance + accel/heading\nPreCollisions: collisions/skid/falling]
    D --> E[HandleObjectCollisions -> resultantForces]
    E --> F[Update: Move + AdjustPosToWaterLine]
    C -->|StrafeAir| G[CStrafeAirMoveType::Update\nUpdateAirPhysics / Maneuver / Attack / Land]
    C -->|HoverAir| H[CHoverAirMoveType::Update\nFlying/Hovering/Landing/Takeoff]
    C -->|Static| I[UpdateLanded: держит на ground/water]
    C -->|Script| J[CScriptMoveType::Update\nэкстраполяция velVec + gravity/wind/drag]
```

## Разделы

- [movetypes.md](movetypes.md) — выбор и жизненный цикл MoveType, смена через `MoveCtrl`, `StaticMoveType`.
- [ground.md](ground.md) — `CGroundMoveType`: MoveDef, скорость, поворот, столкновения, толкание, crush, skid, вода/waterline.
- [air.md](air.md) — `CStrafeAirMoveType`: самолёты, аэродинамика, взлёт/посадка, краш, `SetAirMoveTypeData`.
- [hover.md](hover.md) — `CHoverAirMoveType`: ганшипы/транспорты/строители, зависание, патрулирование, `SetGunshipMoveTypeData`.
- [naval-submarine.md](naval-submarine.md) — корабли, подводные лодки, `minWaterDepth`, `waterline`, `isSubmarine`, `canSubmerge`.
- [script-move.md](script-move.md) — `Spring.MoveCtrl` и `CScriptMoveType` (полный API и примеры).
- [groups-formations.md](groups-formations.md) — групповые приказы, CTRL/ALT-модификаторы, `MakeFormationFrontOrder`, `GiveOrderArrayToUnitArray`.
- [turning-acceleration.md](turning-acceleration.md) — ускорение, торможение, разворот, задний ход, инерция поворота и как их настраивать.
- [physics/index.md](../physics/index.md) — гравитация, импульсы, ограничения физики.
- [pathfinding/index.md](../pathfinding/index.md) — как MoveType получает путь.
