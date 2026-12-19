# Основы движения

**Статус:** `VERIFIED_SOURCE` (`UnitDef.cpp`, `MoveDefHandler.cpp`, `MoveTypeFactory.cpp`, `GroundMoveType.cpp`, `MoveMath/*.cpp`). Подробности физики пути и коллизий — в `docs/movement/` (если раздел создан отдельным агентом), здесь — прикладная картина для `UnitDef` и `MoveDef`.

## Выбор типа движения

`MoveTypeFactory::GetMoveType(unit, ud)` ([`MoveTypeFactory.cpp#L26`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveTypeFactory.cpp#L26)):

| Условие | `AMoveType` | `moveDef` |
|---|---|---|
| `ud->IsGroundUnit()` (`pathType != -1 && !canFly`) | `CGroundMoveType` | обязателен `MoveDef` по `pathType` |
| `ud->IsAirUnit()` и `IsStrafingAirUnit()` | `CStrafeAirMoveType` | `nullptr` |
| `ud->IsAirUnit()` и не strafing (строитель, транспорт, `hoverAttack`) | `CHoverAirMoveType` | `nullptr` |
| `IsImmobileUnit()` (`pathType == -1 && !canFly && speed <= 0`) | `CStaticMoveType` | `nullptr` |
| через `Spring.MoveCtrl` / Lua | `CScriptMoveType` | — |

`UnitDef::RequireMoveDef()` = `canMove && speed > 0 && !canFly` (`UnitDef.h#L84`); именно для таких юнитов `UnitDef.cpp#L599` ищет `movementClass` в `MoveDefHandler` и заполняет `pathType`. Если `movementClass` не найден — `content_error` при загрузке. У воздушных юнитов `canFly=true` и `movementClass` не требуется.

## Наземное движение (`CGroundMoveType`)

- `speed` (`UnitDef`) — максимальная скорость в элмо/с; внутри `AMoveType` преобразуется в `maxSpeed = speed / GAME_SPEED` (элмо/кадр; `GAME_SPEED = 30`). `rSpeed` — макс. скорость заднего хода (`maxReverseSpeed`).
- `maxAcc`/`maxDec` (legacy `acceleration`/`brakeRate`) — ускорение и торможение в **элмо/кадр²**; в `GroundMoveType` это `accRate`/`decRate` (`GroundMoveType.cpp#L522-L524`). `maxDec` по умолчанию равен `maxAcc`.
- `turnRate` — скорость поворота в единицах `SPRING_CIRCLE_DIVS = 65536` (полный оборот) за кадр. В `CGroundMoveType` ограничивается `[1, 32767]` и используется в `ChangeHeading`; при `turnRate == 0` фактически становится 1 (очень медленный поворот). `turnAccel = turnRate * (0.333` или `0.033` для кораблей`)` моделирует инерцию разворота (`GroundMoveType.cpp#L520`).
- `turnInPlace` (по умолчанию `true`): при `true` юнит может разворачиваться на месте; `turnInPlaceSpeedLimit` ограничивает минимальную скорость в повороте при `turnInPlace=false` (вычисляется из `turnRate`, `speed`, `SQUARE_SIZE`, либо задаётся явно), `turnInPlaceAngleLimit` — угол (в градусах), до которого разрешено снижение скорости в повороте (`GroundMoveType.cpp#L1326-L1358`, `UnitDef.cpp#L528-L536`). В `UnitDef` эти поля читаются как `float`/`bool`; `turnInPlaceAngleLimit` сравнивается с `reqTurnAngle` в градусах.
- `slideTolerance`: при `> 0` умножает допустимый уклон `MoveDef::maxSlope` (иначе 0 отключает послабление) — `GroundMoveType.cpp#L3243`.
- `minCollisionSpeed`, `rollingResistanceCoefficient`, `groundFrictionCoefficient`, `atmosphericDragCoefficient`, `pushResistant`, `upright`, `upDirSmoothing`, `separationDistance` влияют на физику/коллизии (см. `UnitDef.cpp#L425-L456`).
- `CGroundMoveType::Update`/ECS-системы (`GroundMoveSystem`, `GeneralMoveSystem`, `UnitTrapCheckSystem`) обрабатывают путь и коллизии; `CUnitHandler::UpdateUnitMoveTypes()` вызывается в начале тика юнитов (`UnitHandler.cpp#L436`).

### Скорость на местности и вода

`CMoveMath::GetPosSpeedMod` умножает максимальную скорость на:

- `GroundSpeedMod` (`Tank`/`KBot`): `1 / (1 + slope * slopeMod)` для уклона в [0..1], где `slopeMod` по умолчанию `4 / (maxSlope + 0.001)` ([`MoveDefHandler.cpp#L273-L284`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L273)); также умножается на `GetDepthMod(height)` и `waterDamageCost` (если клетка под водой и карта наносит урон воде). При `slope > maxSlope` или глубине больше `MoveDef::depth` (`maxWaterDepth`) скорость 0 — клетка непроходима (`GroundMoveMath.cpp#L12`).
- `HoverSpeedMod`: над водой скорость 1 (если карта не запрещает движение по воде), на суше `1/(1+slope*slopeMod)`, блок при `slope > maxSlope`.
- `ShipSpeedMod`: корабль не может выйти на сушу; `depth = minWaterDepth`; клетка проходима при `-height >= depth` (над водой — нет).
- `GetDepthMod(height)`: для `height > -minHeight` возвращает 1; ниже `-maxHeight` — 0; иначе `1 / clamp(a*depth² + b*depth + c, 0.01, maxScale)`, `depth = -height` ([`MoveDefHandler.cpp#L744`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L744)). Коэффициенты задаются в `depthModParams` (`minHeight`, `maxHeight`, `maxScale`, `quadraticCoeff`, `linearCoeff`, `constantCoeff`); legacy `depthMod` задаёт `linearCoeff`.

**Важно о `maxSlope`:** в `MoveDef::MoveDef` значение из конфига (градусы) преобразуется функцией `DegreesToMaxSlope`: `deg = clamp(input, 0, 60) * 1.5`, затем хранится `1 - cos(deg * DEG_TO_RAD)`. То есть в рантайме `MoveDef.maxSlope` — не градусы, а число в [0, 1] (0…~0.5·π после множителя 1.5), а входное значение > 60 фактически ограничено 60. Для Lua `UnitDefs[id].moveDef.maxSlope` возвращает именно это внутреннее значение (`LuaUnitDefs.cpp#L460`). Значения по умолчанию: 60° для Tank/KBot, 15° для Hover; для Ship поле не используется.

### `MoveDef` (кратко)

`MoveDef` читается из `gamedata/moveinfo.tdf` (`MoveDefHandler::Init`, [`MoveDefHandler.cpp#L120`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L120)). Ключевые поля:

- `name` (обязателен для поиска по `movementClass`), `speedModClass` (0 Tank, 1 KBot, 2 Hover, 3 Ship; если не задан — угадывается по подстрокам имени `tank`/`hover`/`ship`/`boat`, иначе KBot), `footprintX/Z` (в клетках; внутри масштабируются `SPRING_FOOTPRINT_SCALE` и приводятся к нечётной ширине), `height`, `maxWaterDepth`, `minWaterDepth`, `waterline`, `subMarine`, `maxSlope`, `slopeMod`, `crushStrength`, `avoidMobilesOnPath`, `allowTerrainCollisions`, `allowDirectionalPathing`, `allowRawMovement`, `preferShortestPath`, `heatMapping`, `flowMapping`, `heatMod`, `flowMod`, `heatProduced`, `speedModMults.mobileIdleMult/mobileBusyMult/mobileMoveMult`, `depthModParams.*`, `overrideUnitWaterline`.
- `MoveDef::FloatOnWater()` = `speedModClass == Hover || speedModClass == Ship`; `followGround` = `Tank || KBot` (`MoveDefHandler.cpp#L286-L289`).
- `speedModClass` определяет, какие множители скорости из `MapInfo::TerrainType` применяются (`tankSpeed`, `kbotSpeed`, `hoverSpeed`, `shipSpeed`) и выбор формул `MoveMath`.

Полный перечень 33 ключей и Lua-полей `moveDef` — в [`../definitions/movedefs/index.md`](../definitions/movedefs/index.md) и `inventory/movedefs.json`.

## Воздушное движение

Разделение определяется `UnitDef::IsStrafingAirUnit()` / `IsHoveringAirUnit()` (`UnitDef.h#L76-L77`):

- **Strafe (самолёты, бомбардировщики, перехватчики):** `canFly=true`, `hoverAttack=false` (и не строитель/не транспорт). `CStrafeAirMoveType` — самолёт не может остановиться в воздухе; движется вперёд, разворачивается через крен/тангаж/рыскание, выполняет заходы. Основные поля `UnitDef`: `maxBank`, `maxPitch`, `turnRadius`, `wingDrag`, `wingAngle`, `frontToSpeed`, `speedToFront`, `maxAileron`, `maxElevator`, `maxRudder`, `myGravity` (0.4 по умолчанию), `crashDrag` (0.005), `canLoopbackAttack` (только для истребителей), `canCrash`, `maxAcc` (для самолётов по умолчанию 0.065, если не задан). `speed` и `maxAcc` используются как скорость/ускорение; `wantedHeight` (`cruiseAltitude`) — желаемая высота. `CStrafeAirMoveType` переключает `Activate`/`Deactivate` при взлёте/посадке и вызывает `StartMoving`/`StopMoving` только при обнулении скорости.
- **Hover (вертолёты/гоншипы, летающие строители, транспорты, `hoverAttack=true`):** `CHoverAirMoveType` может висеть, останавливаться и садиться (если `airHoverFactor`/`dlHoverFactor < 0` и `dontLand` не мешает). Поля: `hoverAttack` (включает hover-режим для не-строителей/не-транспортов), `airStrafe`, `bankingAllowed`, `cruiseAltitude` (`wantedHeight`), `bankingAllowed`, `turnRate` (скорость поворота), `maxAcc`/`maxDec` (по умолчанию 0.5, если не заданы), `ai`/`altitude` параметры. `hoverAttack=true` также означает, что юнит может стрелять без захода (см. `CAirCAI`).
- **`canFly` и `hoverAttack`:** `canFly=true` и `hoverAttack=false` у строителя или транспорта всё равно даёт `CHoverAirMoveType` (см. `IsHoveringAirUnit`), даже без `hoverAttack`.
- `canSubmerge` (только при `canFly`) позволяет самолёту нырять под воду для укрытия от радара/оружия (влияет на `AAirMoveType::canSubmerge`); не путать с подлодками (`MoveDef::subMarine`).
- `UnitDef::bankingAllowed` влияет на визуальный крен в `CHoverAirMoveType`; `useSmoothMesh` — использовать сглаженную сетку высот.

## Специальные режимы

- **Подлодки:** `MoveDef::subMarine` (ключ `subMarine`) и `speedModClass=Ship`; `canSubmerge` у юнита — отдельный флаг для воздуха. `MoveDef::isSubmarine` влияет на `hasUnderwaterCollision`, воду/сонар и коллизии с надводными объектами (`MoveMath.cpp#L244-L266`).
- **Скриптовое движение:** `CScriptMoveType` создаётся через `Spring.MoveCtrl.Enable(unitID)`; `LuaSyncedMoveCtrl` меняет скорость/позицию в обход обычного `AMoveType`. В `CUnit::PreInit` создаётся штатный `moveType`; `EnableScriptMoveType` сохраняет старый (`prevMoveType`).
- **Транспорт:** переносимый юнит не использует собственный `moveType` для позиции — её задаёт `CUnit::UpdateTransportees()` каждый кадр после анимации (`UnitHandler::UpdatePostAnimation` → `UpdateTransportees`). См. [transports.md](transports.md).
- **Статика:** `CStaticMoveType` не двигает юнит, но получает команды (например, фабрики/здания) и участвует в `GetMoveType`-запросах.

## Полезные Lua-функции

- `Spring.GetUnitMoveTypeData(unitID)` — таблица с `name` (`ground`/`gunship`/`airplane`/`static`/`script`), скоростями, waypoint'ами, состоянием самолёта (`aircraftState`, `flyState`, `wantedHeight`, `dontLand`, …). Для ground-типа возвращает `maxSpeed`, `maxReverseSpeed`, `wantedSpeed`, `currentSpeed`, `accRate`, `decRate`, `turnRate`, `currwaypoint*`, `nextwaypoint*`, `goalRadius`.
- `Spring.SetUnitMoveGoal(unitID, x, y, z, radius?, speed?, moveRaw?)` — прямой goal для moveType (обходит очередь команд); `Spring.SetUnitLandGoal`, `Spring.ClearUnitGoal`, `Spring.GetUnitMaxWantedSpeed`.
- `Spring.MoveCtrl.*` — полный контроль позиции/скорости (см. `docs/lua/` и `LuaSyncedMoveCtrl.cpp`).

## Ссылки

- [`rts/Sim/MoveTypes/MoveDefHandler.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.h#L31)
- [`rts/Sim/MoveTypes/GroundMoveType.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L505)
- [`rts/Sim/MoveTypes/MoveMath/MoveMath.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L81)
- [`rts/Sim/Units/UnitDef.cpp` (обработка `speed`, `maxAcc`, `turnRate`, `movementClass`)](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L446)
