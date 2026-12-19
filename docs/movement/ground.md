# Наземное движение (`CGroundMoveType`)

Источники: `rts/Sim/MoveTypes/GroundMoveType.*`, `MoveType.*`, `MoveDefHandler.*`, `MoveMath/*`, `rts/Sim/Units/UnitDef.cpp`, `rts/Sim/Misc/ModInfo.cpp`; pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

`CGroundMoveType` обслуживает все юниты с `MoveDef`: танки, боты, ховеры, корабли и подводные лодки. Поведение различается через `MoveDef::speedModClass` (`Tank`, `KBot`, `Hover`, `Ship`) и поля `UnitDef`. Статус обзора — `VERIFIED_SOURCE`.

## `MoveDef`: поля и значения по умолчанию

Загружается из `gamedata/movedefs.lua` (`MoveDefs[i]`) ([MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L120-L166), [MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L208-L349)).

| Поле Lua | Тип | По умолчанию | Комментарий |
|---|---|---|---|
| `name` | string | `""` | Ключ поиска `movementClass`, приводится к нижнему регистру |
| `speedModClass` | int? | авто | `0=Tank, 1=KBot, 2=Hover, 3=Ship`; если не задан — по подстроке имени |
| `crushStrength` | float | `10.0` | Порог crush (см. `CrushResistant`) |
| `maxWaterDepth` | float | `+1e6` | Для Tank/KBot/Hover: `depth`, при `-height > depth` клетка непроходима |
| `minWaterDepth` | float | `-1e6` | Для Ship: `depth`, требуется `-height >= depth` |
| `maxSlope` | float (deg) | `60` Tank/KBot, `15` Hover | Хранится как `1 - cos(clamp(deg,0,60)*1.5)`; для Ship не используется |
| `slopeMod` | float | `4/(maxSlope()+0.001)` | Замедление на уклоне: `1/(1+slope*slopeMod)` |
| `depthMod` / `depthModParams.*` | float | `0.1` / `{minHeight=0,maxHeight=FLT_MAX,maxScale=FLT_MAX,quadraticCoeff=0,linearCoeff=0.1,constantCoeff=1}` | Множитель скорости на глубине: `1/clamp(a*d²+b*d+c, 0.01, maxScale)` |
| `speedModMults.*` | float | `mobileIdleMult=1.0`, `mobileBusyMult=1.0`, `mobileMoveMult=1.0` | (В конструкторе по умолчанию 0.35/0.10/0.65, но Lua-дефолты в `MoveDef(table)` — 1.0.) Веса стоимости клеток с юнитами для pathfinding |
| `footprintX` / `footprintZ` | int | `1` | В клетках heightmap, умножается на `SPRING_FOOTPRINT_SCALE=2`, принудительно нечётный размер (`xsizeh=xsize>>1`) |
| `height` | int | `xsize*8` (KBot) или половина | Модельная высота для проверок воды/коллизий |
| `waterline` | int | Ship `1`, Submarine `xsize*8`, иначе `INT_MAX` | Для `FloatOnWater()` (`Hover`/`Ship`); иначе не используется |
| `overrideUnitWaterline` | bool | `true` | Если true — использовать `MoveDef.waterline` вместо `UnitDef.waterline` |
| `subMarine` | bool | `false` | `MoveDef::isSubmarine` (Ship) |
| `followGround` | bool | вычисляется | `true` для Tank/KBot, `false` для Hover/Ship |
| `avoidMobilesOnPath` | bool | `true` | Обходить ли движущихся/простаивающих юнитов при steering/поиске |
| `allowTerrainCollisions` | bool | `true` | Учитывать ли рельеф в `TestMoveSquare` |
| `allowDirectionalPathing` | bool | `false` | Учитывать направление при `GetPosSpeedMod`; требует поддержки PFS (HAPFS) |
| `allowRawMovement` | bool | `false` | Разрешение raw-поиска (прямой линии) |
| `preferShortestPath` | bool | `false` | Для QTPFS (`AllowShortestPath()==true`) |
| `heatMapping` / `heatMod` / `heatProduced` | bool/float/int | `false` / `~0.00417` / `60` | Heat map HAPFS; `heatProduced` = `GAME_SPEED*2` |
| `flowMapping` / `flowMod` | bool/float | `true` / `1.0` | Flow map; фактически отключён в коде (см. [pathfinding/algorithms.md](../pathfinding/algorithms.md)) |

Дополнительно:
- `mapInfo->water.damage` влияет на ховеров и воду: `noHoverWaterMove = damage >= 1e4`, `waterDamageCost = damage >= 1e3 ? 0 : 1/(1+damage*0.1)` ([MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L158-L163), [GroundMoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/GroundMoveMath.cpp#L12-L52), [HoverMoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/HoverMoveMath.cpp#L12-L38)).
- `PostSimInit` снимает `allowDirectionalPathing` и `preferShortestPath`, если выбранный PFS их не поддерживает: HAPFS поддерживает directional, QTPFS — shortest; `AllowShortestPath` для HAPFS = `false`, `AllowDirectionalPathing` для QTPFS = `false` ([MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L169-L176), [HAPFS/PathManager.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.h#L121), [QTPFS/PathManager.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.h#L60)).

## Инициализация контроллера

В `CGroundMoveType::CGroundMoveType` ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L487-L540)):

- `maxReverseSpeed = UnitDef.rSpeed / GAME_SPEED`.
- `turnRate = clamp(UnitDef.turnRate, 1, 32767)` (единица — `1/65536` оборота за кадр; `SPRING_CIRCLE_DIVS=65536`).
- `turnAccel = turnRate * mix(0.333, 0.033, Ship)`.
- `accRate = max(0.01, UnitDef.maxAcc)`, `decRate = max(0.01, UnitDef.maxDec)` (единицы — эльмы/кадр², см. [UnitDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L455-L464)).
- `myGravity = mix(-abs(UnitDef.myGravity), mapInfo->map.gravity, UnitDef.myGravity == 0)`.
- `ownerRadius = md->CalcFootPrintMinExteriorRadius()`; `owner->xsize/zsize` принудительно заменяются на размеры `MoveDef`.

`UnitDef`-теги движения (эльмы/с и эльмы/кадр²): `speed` (новое, эльмы/с) или legacy `maxVelocity` (эльмы/кадр × `GAME_SPEED`), `rSpeed`/`maxReverseVelocity`, `maxAcc`/`acceleration` (0.5), `maxDec`/`brakeRate` (= `maxAcc`), `turnRate` (0), `turnInPlace` (true), `turnInPlaceSpeedLimit`, `turnInPlaceAngleLimit`, `minCollisionSpeed` (1.0), `rollingResistanceCoefficient` (0.05), `groundFrictionCoefficient` (0.01), `atmosphericDragCoefficient` (1.0), `pushResistant` (false), `minWaterDepth`/`maxWaterDepth`/`waterline` ([UnitDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L424-L464), [UnitDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L518-L569)).

> `UnitDef.speed` и `maxAcc` имеют разные единицы: `speed` — эльмы/с, `maxAcc`/`maxDec` — эльмы/кадр² (в коде деление `speed / GAME_SPEED` в `AMoveType`). Это подтверждено комментарием в `UnitDef.cpp`. `VERIFIED_SOURCE`.

## Порядок симуляции за кадр

1. `UpdateTraversalPlan()`: при наличии `nextPathId` проверяется готовность нового пути; `UpdateObstacleAvoidance()` (не чаще `groundUnitCollisionAvoidanceUpdateRate`), `UpdateOwnerAccelAndHeading()` → `FollowPath()` → `ChangeSpeed()`/план поворота ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1048-L1098)).
2. `UpdateUnitPosition()`: применяет `setHeading`, вызывает `UpdateDirectControl` (FPS-режим) и `UpdateOwnerPos(owner->speed, calcSpeedVector...)`; выбирает `CalcSpeedVectorExclGravity` или `InclGravity` в зависимости от `modInfo.allowGroundUnitGravity` ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L684-L712)).
3. `UpdatePreCollisions()`: применяет `resultantForces`, синхронизирует waypoint-ы, удаляет старый путь, обрабатывает `pathingArrived/pathingFailed`, вызывает `pathManager->UpdatePath(owner, pathID)`, переключает `SKIDDING`/`FALLING` или обновляет скорость ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L633-L682)).
4. `UpdateCollisionDetections()`: `HandleObjectCollisions()` (пропускается для транспортируемых/skid/falling) ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L714-L722)).
5. `Update()`: применяет `resultantForces`, `AdjustPosToWaterLine()`, проверяет `OwnerMoved` ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L724-L751)).

Точный порядок вызовов между `UpdateTraversalPlan`/`UpdateUnitPosition`/`UpdatePreCollisions`/`UpdateCollisionDetections`/`Update` задаётся ECS-системами (`Components/MoveTypesComponents.h`), но семантика методов выше следует из их кода. `VERIFIED_SOURCE` по методам; порядок систем в ECS здесь не проверялся (`PARTIAL`).

## Скорость, поворот и задний ход

`ChangeSpeed(newWantedSpeed, wantReverse, fpsMode)` ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1285-L1424)):

- Целевая скорость `targetSpeed = mix(maxSpeed, maxReverseSpeed, wantReverse)`.
- `groundSpeedMod = CMoveMath::GetPosSpeedMod(*md, owner->pos, flatFrontDir)`; если `0` на текущей клетке, пробуется клетка впереди `owner->pos + flatFrontDir*SQUARE_SIZE`. `wantedSpeed *= max(groundSpeedMod, 1)`, `targetSpeed *= groundSpeedMod` (бонус > 1 сохраняется, штраф применяется).
- Ограничение скорости на развороте: при `turnDeltaHeading != 0` вычисляется `reqTurnAngle` и `maxTurnAngle = (turnRate/65536)*360°`; `turnModSpeed = turnMaxSpeed * clamp(maxTurnAngle/reqTurnAngle, 0.1, 1)`.
  - `turnInPlace == true` (default): `targetSpeed = mix(targetSpeed, turnModSpeed, reqTurnAngle > turnInPlaceAngleLimit)` — на больших углах скорость падает до скорости разворота.
  - `turnInPlace == false`: `targetSpeed = clamp(turnModSpeed, min(turnInPlaceSpeedLimit, turnMaxSpeed), turnMaxSpeed)` — юнит не останавливается для поворота.
- В конце пути (`atEndOfPath`) скорость дополнительно ограничивается `currWayPointDist * π / framesToTurn`, чтобы не кружить вокруг цели.
- Торможение у цели: `startBraking = (команд <= 1 && dist² <= BrakingDistance(currentSpeed, decRate)²)` → `targetSpeed = 0`.
- Изменение скорости считается `pathController.GetDeltaSpeed(...)` с `accRate`/`decRate`. `BrakingDistance` — формула равноускоренного торможения (`v²/(2a)`), см. `AMoveType::BrakingDistance` ([MoveType.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveType.h#L76-L84)).

Поворот:

- `ChangeHeading(newHeading)` двигает `heading` с учётом `turnRate`, `turnAccel` и `turnSpeed` (`MODEL_TURN_INERTIA=1` в этом commit — инерция поворота включена для всех наземных юнитов; см. [turning-acceleration.md](turning-acceleration.md)); скрипту передаётся `script->ChangeHeading(delta)` только если `|delta| >= minScriptChangeHeading` ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L86), [GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1431-L1458)).
- Задний ход возможен, только если `rSpeed > 0` (`canReverse`). `WantReverse(wpDir, ffDir)` сравнивает ETA переднего и заднего хода с учётом угла разворота, `accRate/decRate` и (если заданы Lua-поля `maxReverseDist`/`minReverseAngle`) дистанции/угла ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L3616-L3669)).
- `turnAccel` по умолчанию равен `turnRate * 0.333` (сухопутные) или `turnRate * 0.033` (Ship) и используется в модели инерции поворота `pathController.GetDeltaHeading(..., turnRate, turnAccel, BrakingDistance(turnSpeed, turnAccel), &turnSpeed)` (подробнее — [turning-acceleration.md](turning-acceleration.md)).

## Steering / обход препятствий

`GetObstacleAvoidanceDir(desiredDir)` запускается с частотой `groundUnitCollisionAvoidanceUpdateRate` (3 кадра по умолчанию), ищет solid-объекты в радиусе `max(currentSpeed,1) * radius*2` через `QuadField::GetSolidsExact`, учитывает только движущиеся/не-idle юнитов и не crush-резистентных, комбинирует вектор избегания с желаемым направлением (`DESIRED_DIR_WEIGHT=0.5`, `AVOIDER_DIR_WEIGHT=1.0`, сглаживание `LAST_DIR_MIX_ALPHA=0.7`) ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1843-L2000)). `avoidMobilesOnPath=false` в MoveDef отключает обход движущихся юнитов ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1931-L1936)).

## Столкновения, толкание, crush

`HandleObjectCollisions` ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L2514-L2574)):

- Не обрабатываются для `beingBuilt`.
- `HandleUnitCollisions` и `HandleFeatureCollisions` наполняют `forceFromMovingCollidees` / `forceFromStaticCollidees`.
- Итоговая сила `tryForce` ограничивается по модулю `maxSpeed * maxSpeed * modInfo.maxCollisionPushMultiplier` (по умолчанию `inf` — без ограничения).
- Если `TestMoveSquare` показывает, что юнит «застрял» (terrain/objects), применяются только силы от статики.
- Modrules (`movement`): `allowUnitCollisionOverlap=true`, `allowUnitCollisionDamage=false`, `allowPushingEnemyUnits=false`, `allowCrushingAlliedUnits=false`, `allowSepAxisCollisionTest=false`, `maxCollisionPushMultiplier=inf`, `groundUnitCollisionAvoidanceUpdateRate=3` ([ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L31-L45), [ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L221-L237)).

`HandleUnitCollisions` ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L2787-L2961)):

- Поиск collidee: `quadField.GetUnitsExact(pos, speed + colliderRadius + largestFootprintHalf + separationDistance)`; пропускаются skidding/flying/транспортируемые/союзные unloading-жертвы и те, для кого `CMoveMath::IsNonBlocking`.
- Коллизия определяется как пересечение окружностей/футпринтов (`CheckCollisionExclSAT` или `CheckCollisionInclSAT` при `allowSepAxisCollisionTest`/вытянутом футпринте). Для мобильных collidee без пересечения проверяется зазор `separationDistance` (выталкивание заранее).
- **Crush**: если `!alliedCollision || allowCrushingAlliedUnits`, и `collider.speed * collider.mass > collidee.speed * collidee.mass`, и `!CrushResistant(colliderMD, collidee)`, генерируется `UnitCrushEvents` с импульсом `owner->speed * owner->mass * sign(!reversing)`. `CrushResistant` = true, если нет `CSTATE_BIT_SOLIDOBJECTS`, `!crushable` или `crushResistance > crushStrength` ([MoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L209-L218)).
- **Толкание**: `pushCollider/pushCollidee` разрешены для союзников или при `allowPushingEnemyUnits`/`!blockEnemyPushing`, также не для `beingBuilt`, `UsingScriptMoveType`, `pushResistant`. Враждебные столкновения без push обрабатываются как статическое препятствие.
- Сила толчка (`CalculatePushVector`) — эвристика: `sepResponse = min(2*SQUARE_SIZE, penetration*0.5)`, веса по массе/скорости/ориентации `c = 1 + (1 - |frontdir·dir|)*5`, `colliderMassScale = clamp(1-r1, 0.01, 0.99)` (при `allowUnitCollisionOverlap` дополнительно делится на относительный радиус), плюс боковое скольжение. Комментарий в коде: «far from a realistic treatment, but works» ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L2963-L3008)).
- **Crush фич**: при столкновении с фичей, не `CrushResistant`, генерируется `FeatureCrushEvents`; для статических фич `HandleStaticObjectCollision` может запросить перестройку пути ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L3010-L3060)).

## Skid, полёт от импульса и контролируемый сброс

- `CanApplyImpulse` переводит юнит в `SKIDDING`/`FLYING`, если импульс отклоняет скорость от `frontdir` (`StartSkidding`) или даёт положительную проекцию на нормаль земли > 0.2 (`StartFlying`); запускает `script->StartSkidding`. При `sqSkidSpeedMult` (default `0.95`, настраивается `SetGroundMoveTypeData`) порог определяется формулой из `GroundMoveType.h` ([GroundMoveType.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.h#L155-L158), [GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1461-L1509)).
- `UpdateSkid`: гравитация карты, drag, удар о землю при `allowUnitCollisionDamage` и `minCollisionSpeed`, трение/скольжение по склону, урон/отражение при столкновениях (`CheckCollisionSkid`) ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1511-L1651), [GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1683-L1803)). Подробнее об импульсах — [physics/falling-and-gravity.md](../physics/falling-and-gravity.md).
- `UpdateControlledDrop`: `acc = min(mapGravity * owner->fallSpeed, 0)` + drag `groundFrictionCoefficient*10`; при касании земли снимает `FALLING` и вызывает `script->Landed()` ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1653-L1681)). `fallSpeed` default `0.2`, `unitFallSpeed` default `0` ([UnitDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L549-L550)).

## Высота земли, вода, waterline

- `GetGroundHeight(p)`: для `FloatOnWater()` (`Hover`/`Ship`) возвращает `max(CGround::GetHeightReal, -waterline) * (gh <= 0)`; для Tank/KBot — `GetHeightReal`. `waterline` берётся из `MoveDef`, если `overrideUnitWaterline`, иначе из `UnitDef` ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L3265-L3283)).
- `AdjustPosToWaterLine()` при `allowGroundUnitGravity=false` (по умолчанию) жёстко ставит `pos.y = GetGroundHeight(pos)`; при `true` — для плавающих `max(ground, -waterline)`, для остальных `max(ground, pos.y)` (не проваливает, но позволяет «подпрыгивать» от импульсов) ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L3285-L3303)).
- В `CalcSpeedVectorInclGravity` при `allowGroundUnitGravity=true` гравитация применяется к `vAcc` (вертикальной составляющей) и скорости вдоль касательной; при `allowGroundUnitGravity=false` вертикальная скорость обнуляется/ограничивается высотой земли (`CalcSpeedVectorExclGravity`) ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L388-L469)).
- `modInfo.allowHoverUnitStrafing` (default `false`) включает для ховеров инерционное скольжение по касательной земли (`gndTangVec`/`slipCoeff`), иначе ховер движется как наземный юнит с `dragCoeff` ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L397-L438), [ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L40)).

## Настройка через Lua

`Spring.MoveCtrl.SetGroundMoveTypeData(unitID, key|table[, value])` меняет поля конкретного `CGroundMoveType` ([LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L911-L974)):

| Ключ | Тип | Комментарий |
|---|---|---|
| `maxSpeed`, `maxWantedSpeed`, `maneuverLeash`, `waterline` | number | общие `AMoveType` (скорость вводится в эльмах/с и делится на `GAME_SPEED`, см. `AMoveType::SetMemberValue`) |
| `useWantedSpeed[0]`, `useWantedSpeed[1]` | bool | индивидуальные/формационные приказы |
| `atGoal`, `atEndOfPath`, `pushResistant` | bool | состояние/флаг |
| `turnRate`, `turnAccel`, `accRate`, `decRate`, `myGravity` | number | эльмы/кадр и эльмы/кадр² |
| `maxReverseSpeed` | number | вводится в эльмах/с, делится на `GAME_SPEED` ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L3693-L3707)) |
| `maxReverseDist`, `minReverseAngle`, `sqSkidSpeedMult` | number | пороги rear/skid |
| `minScriptChangeHeading` | integer | порог вызова `script->ChangeHeading` (в `SetMemberValue` приводится к short) |

Пример (иллюстрация, `PARTIAL`):

```lua
local unitID = Spring.GetSelectedUnits()[1]
if unitID then
    Spring.MoveCtrl.SetGroundMoveTypeData(unitID, {
        maxSpeed = 180,       -- эльмов/с
        accRate = 0.25,       -- эльмов/кадр^2
        decRate = 0.4,
        turnRate = 3000,
        sqSkidSpeedMult = 0.7,
    })
end
```

## Ограничения и тонкости

- Столкновения юнитов — 2D-эвристика; нет вращения/упругости/углового момента. `allowUnitCollisionDamage` по умолчанию `false`, `allowPushingEnemyUnits` — `false`, `allowCrushingAlliedUnits` — `false` ([ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L31-L45)).
- `allowGroundUnitGravity` по умолчанию `false`: `UnitDef.myGravity` у наземных юнитов не влияет на обычное движение (но влияет в `UpdateSkid`/`UpdateControlledDrop`). `PARTIAL`/неочевидно, подтверждено кодом.
- `TurnRate` в `CGroundMoveType` клампится к `[1, 32767]`: `turnRate = 0` в UnitDef не означает «мгновенный поворот», а минимальную скорость поворота 1/65536 оборота за кадр (`VERIFIED_SOURCE`, [GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L518-L521)). Это стоит учитывать для стационарных юнитов с `speed=0` — они всё равно получают `CStaticMoveType` при `speed <= 0`.
- `MoveDef.footprintX/Z` всегда округляется до нечётного (`xsize -= (xsize%2==0)`): футпринт симметричен относительно центральной клетки, поэтому `footprintX=2` даёт `3` клетки (`2*2-1`) ([MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L308-L322)).
- `MoveCtrl.SetGroundMoveTypeData` работает только для `CGroundMoveType` и только для подконтрольного юнита; при неверном ключе пишется предупреждение и возвращается `0` ([LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L741-L778), [LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L971-L974)).
