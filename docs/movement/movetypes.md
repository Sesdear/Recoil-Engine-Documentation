# Типы движения и их выбор

Источники: `rts/Sim/MoveTypes/MoveTypeFactory.cpp`, `MoveType.h/.cpp`, `GroundMoveType.*`, `AAirMoveType.*`, `StrafeAirMoveType.*`, `HoverAirMoveType.*`, `StaticMoveType.*`, `ScriptMoveType.*`, `rts/Sim/Units/UnitDef.*`, `rts/Sim/Units/Unit.cpp`; pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## Фабрика `MoveTypeFactory`

```cpp
if (ud->IsGroundUnit())       -> CGroundMoveType
if (ud->IsAirUnit())
    if (ud->IsStrafingAirUnit()) -> CStrafeAirMoveType
    else                         -> CHoverAirMoveType
else                          -> CStaticMoveType
```

(`VERIFIED_SOURCE`, [MoveTypeFactory.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveTypeFactory.cpp#L23-L60))

- `amtMemBuffer` — буфер внутри `CUnit`, достаточный для любого обычного MoveType (`static_assert` по размерам); `smtMemBuffer` — отдельный буфер под `CScriptMoveType`. Это исключает динамическое выделение памяти на каждый апдейт.
- `GetMoveType` не создаёт объект для `canFly` с `pathType != -1` и т.п.: инварианты проверяются `assert`-ами (`IsGroundUnit` требует `!canfly` и `pathType != -1`; `IsAirUnit` требует `canfly` и `pathType == -1`).
- `CUnit::EnableScriptMoveType()` сохраняет `prevMoveType`, отсоединяет его (`Disconnect`) и подменяет `moveType` на `CScriptMoveType`; `DisableScriptMoveType()` уничтожает скриптовый контроллер, возвращает прежний, вызывает `Connect()`, сбрасывает цель на `oldPos` и останавливает движение ([Unit.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L670-L701)).

## Предикаты `UnitDef`

Определения — в [UnitDef.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L67-L82):

| Предикат | Формула | Значение |
|---|---|---|
| `IsImmobileUnit` | `pathType == -1U && !canfly && speed <= 0` | здание/турель/стационарный объект |
| `IsBuildingUnit` | `IsImmobileUnit() && !yardmap.empty()` | имеет yardmap |
| `IsGroundUnit` | `pathType != -1U && !canfly` | есть MoveDef |
| `IsAirUnit` | `pathType == -1U && canfly` | нет MoveDef |
| `IsStrafingAirUnit` | `IsAirUnit() && !(IsBuilderUnit() \|\| IsTransportUnit() \|\| hoverAttack)` | самолёт |
| `IsHoveringAirUnit` | `IsAirUnit() && (IsBuilderUnit() \|\| IsTransportUnit() \|\| hoverAttack)` | ганшип/витолёт |
| `IsFighterAirUnit` | `IsStrafingAirUnit() && HasWeapon(0) && !HasBomberWeapon(0)` | истребитель (влияет на `loopbackAttack`, `turnRadius`) |
| `IsBomberAirUnit` | `IsStrafingAirUnit() && HasWeapon(0) && HasBomberWeapon(0)` | бомбардировщик (`turnRadius` по умолчанию удваивается) |
| `RequireMoveDef` | `canmove && speed > 0 && !canfly` | нужен `movementClass` |

Связанные поля `UnitDef`:

- `pathType` заполняется в `UnitDef::UnitDef` из `moveDefHandler.GetMoveDefByName(movementClass)`, при отсутствии — `content_error` ([UnitDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L593-L608)).
- `canSubmerge = tag("canSubmerge") && canfly` — подводное погружение доступно только воздушным юнитам ([UnitDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L518-L519)).
- `airStrafe` (default `true`) читается в `CHoverAirMoveType` как режим «стрейфа» при кружении/атаке и **не** выбирает между Strafe и Hover контроллерами ([UnitDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L521), [HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L109-L115), [HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L498-L533)).
- `aircraft` default-значения (строки 553–569): `wingDrag=0.07`, `wingAngle=0.08`, `frontToSpeed=0.1`, `speedToFront=0.07`, `myGravity=0.4`, `crashDrag=0.005`, `maxBank=0.8`, `maxPitch=0.45`, `turnRadius=500`, `verticalSpeed=3`, `maxAileron=0.015`, `maxElevator=0.01`, `maxRudder=0.004`; для истребителей/бомбардировщиков `maxAcc` по умолчанию `0.065`, бомберу `turnRadius` удваивается, если остался `500` ([UnitDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L553-L569), [UnitDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L640-L646)).

## `CStaticMoveType`

- Назначается всему, что `IsImmobileUnit()`. В конструкторе отключает `useWantedSpeed[0/1]` (групповые приказы не меняют скорость) и регистрирует `GeneralMoveType` в ECS ([StaticMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StaticMoveType.cpp#L20-L30)).
- `Update()` всегда `false`; `SlowUpdate()` удерживает здание на поверхности: если юнит плавает (`FloatOnWater() && IsInWater()`) — на `-waterline`, иначе на `CGround::GetHeightReal(x,z)`. Транспортируемые здания пропускаются ([StaticMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StaticMoveType.cpp#L32-L48)).
- `CUnit::FloatOnWater()` для юнитов с `moveDef` спрашивает `moveDef->FloatOnWater()` (`Hover`/`Ship`), для авиации/зданий — `UnitDef::floatOnWater` ([Unit.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1787-L1795)).

## `CScriptMoveType`

Создаётся только через `Spring.MoveCtrl.Enable(unitID)`. Полностью подавляет `StartMoving/StopMoving/KeepPointingTo/SetGoal/SetMaxSpeed/SetWantedMaxSpeed` (переопределены пустыми методами), использует матрицу трансформации вместо `heading` (`UseHeading(false)`) и собственный интегратор ([ScriptMoveType.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.h#L8-L90), [ScriptMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L57-L68)). Подробнее — [script-move.md](script-move.md).

## Жизненный цикл обычного MoveType

- **Ground** (`CGroundMoveType::Update`): ранние выходы для транспортируемого, `IsSkidding()`, `IsFalling()`; применяет `resultantForces`, `AdjustPosToWaterLine()`, затем `OwnerMoved` для проверки «idling» ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L724-L750)). Пока юнит в `SKIDDING`/`FALLING`, обычное следование по пути не работает ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L633-L682)).
- **Air**: `AAirMoveType::Update` поддерживает `UseHeading`-трюк для прикреплённых/отцеплённых юнитов и в основном возвращает `false`; реальное обновление выполняют наследники в своих `Update()` ([AAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.cpp#L153-L165)). Состояния `aircraftState`: `LANDED`, `FLYING`, `LANDING`, `CRASHING`, `TAKEOFF`, `HOVERING` ([AAirMoveType.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.h#L20-L28)).
- **Script**: `CScriptMoveType::Update` обновляет `rot += rotVel` (если `useRotVel`), при `extrapolate` — интегрирует `velVec`, гравитацию, ветер, `relVel`, `drag`; затем `trackGround`/`CheckLimits`/`trackSlope`, блокировку и `MoveCtrlNotify` ([ScriptMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L98-L163)).

## Ограничения переключения

- `MoveCtrl.Enable` **не** сбрасывает `collidableStateBits`/физическое состояние; `CScriptMoveType` при движении вызывает `owner->Block()`, если `noBlocking == false`, но сам не выполняет столкновений с юнитами/рельефом, кроме `trackGround`/`trackLimits` ([ScriptMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L126-L162)).
- После `MoveCtrl.Disable` прежний MoveType получает `SetGoal(oldPos)` и `StopMoving()`, то есть юнит останавливается ([Unit.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L681-L701)).
- Авиация не имеет `MoveDef` и не использует pathfinding; её движение — локальное управление к `goalPos` (см. [air.md](air.md), [hover.md](hover.md)). `Spring.GetUnitEstimatedPath` работает только для `CGroundMoveType` ([LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5893-L5910)).
- `CStaticMoveType` не реагирует на `StartMoving`; чтобы сдвинуть здание, используйте `Spring.SetUnitPosition` или `MoveCtrl.Enable` ([StaticMoveType.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StaticMoveType.h#L17-L26)).
