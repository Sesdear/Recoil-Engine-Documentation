# Наземное движение (`CGroundMoveType`)

Страница описывает наземное и водное движение юнитов Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): `MoveDef`, скорость и поворот, следование по пути, столкновения/толкание/crush, skid и воду. Сначала — практическая настройка и проверка, затем — подробные правила и внутреннее устройство.

## Что это такое

`CGroundMoveType` обслуживает все юниты с `MoveDef`: танки, боты, ховеры, корабли и подводные лодки. Поведение различается через `MoveDef::speedModClass` (`Tank`, `KBot`, `Hover`, `Ship`) и поля `UnitDef`. Статус обзора — `VERIFIED_SOURCE`.

## Зачем это нужно

`MoveDef` определяет, где юнит может проехать, как быстро он движется по склонам и воде, какой у него футпринт и может ли он давить/толкать других. Ошибка в `MoveDef` приводит к тому, что танк застревает на ровном месте, корабль выходит на сушу или ховер тонет.

## Практическая реализация

### Шаг 1. Опишите `MoveDef`

Файл `gamedata/movedefs.lua` (массив таблиц; ключи читаются без учёта регистра):

```lua
return {
    {
        name          = "tank_small",
        speedModClass = 0,     -- 0 Tank, 1 KBot, 2 Hover, 3 Ship
        footprintX    = 2,     -- клетки heightmap (округляется до нечётного)
        footprintZ    = 2,
        maxSlope      = 25,    -- градусы
        maxWaterDepth = 8,     -- эльмы глубины, которую можно перейти
        crushStrength = 20,
        waterline     = 0,
    },
}
```

### Шаг 2. Подключите к юниту

```lua
local unitDef = {
    -- ...
    canmove       = true,
    speed         = 85,    -- эльмы/с
    rSpeed        = 35,    -- эльмы/с
    maxAcc        = 0.2,   -- эльмы/кадр²
    maxDec        = 0.25,
    turnRate      = 700,   -- 1/65536 оборота за кадр
    turnInPlace   = true,
    movementClass = "tank_small",
    footprintX    = 2,
    footprintZ    = 2,
}
```

Готовые примеры в репозитории:

- `examples/projects/06-tank-rotating-turret/units/tank.lua` (`movementclass = "tank_small"`, `speed = 85`, `rspeed = 35`, `maxacc = 0.2`, `turnrate = 900`);
- `examples/templates/rts-starter/gamedata/movedefs.lua` (`ground_small`, `ground_large`);
- `examples/projects/10-naval-unit/units/patrol_boat.lua` (`ship_small`, `speedModClass = 3`).

### Шаг 3. Настройте параметры в runtime (по желанию)

`Spring.MoveCtrl.SetGroundMoveTypeData(unitID, key|table[, value])` работает с текущим `CGroundMoveType` (включать `MoveCtrl.Enable` не требуется), возвращает количество применённых полей и пишет предупреждение при неверном ключе/типе:

```lua
local unitID = Spring.GetSelectedUnits()[1]
if unitID then
    local applied = Spring.MoveCtrl.SetGroundMoveTypeData(unitID, {
        maxSpeed  = 180,  -- эльмы/с (внутри делится на GAME_SPEED)
        accRate   = 0.25, -- эльмы/кадр²
        decRate   = 0.4,
        turnRate  = 3000, -- 1/65536 оборота за кадр
        sqSkidSpeedMult = 0.7,
    })
    Spring.Echo("applied:", applied)
end
```

Статус примера — `PARTIAL` (иллюстрация API, не запускался в движке в рамках документации).

### Шаг 4. Проверьте в игре

1. Создайте юнит (`/give tank_small` или имя вашего юнита), отдайте приказ движения через склон и воду.
2. Убедитесь, что `Spring.GetUnitMoveTypeData(unitID).name == "ground"`; при движении в `GetUnitEstimatedPath(unitID)` есть waypoint'ы.
3. Проверьте ограничения: на склоне круче `maxSlope` юнит не проходит или замедляется; при глубине больше `maxWaterDepth` (танк) клетка непроходима; корабль с `minWaterDepth > 0` не выходит на мелководье.
4. Если юнит застрял, проверьте `Spring.GetGroundInfo(x, z)` (тип местности, `tankSpeed` и `hardness`) и `MoveDef`-поля.

## `MoveDef`: поля и значения по умолчанию

Загружается из `gamedata/movedefs.lua` (`MoveDefs[i]`).

| Поле Lua | Тип | По умолчанию | Комментарий |
|---|---|---|---|
| `name` | string | `""` | Ключ поиска `movementClass`, приводится к нижнему регистру |
| `speedModClass` | int? | авто | `0=Tank, 1=KBot, 2=Hover, 3=Ship`; если не задан — по подстроке имени (`boat`/`ship`→Ship, `hover`→Hover, `tank`→Tank, иначе KBot) |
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
| `heatMapping` / `heatMod` / `heatProduced` | bool/float/int | `false` / `~0.00417` / `60` | Heat map HAPFS; `heatProduced = GAME_SPEED*2` |
| `flowMapping` / `flowMod` | bool/float | `true` / `1.0` | Flow map; фактически отключён в коде (см. [pathfinding/algorithms.md](../pathfinding/algorithms.md)) |

Дополнительно:

- `mapInfo->water.damage` влияет на ховеров и воду: `noHoverWaterMove = damage >= 1e4`, `waterDamageCost = damage >= 1e3 ? 0 : 1/(1+damage*0.1)`.
- `PostSimInit` снимает `allowDirectionalPathing` и `preferShortestPath`, если выбранный PFS их не поддерживает: HAPFS поддерживает directional, QTPFS — shortest; `AllowShortestPath` для HAPFS = `false`, `AllowDirectionalPathing` для QTPFS = `false`.

## Инициализация контроллера

В `CGroundMoveType::CGroundMoveType`:

- `maxReverseSpeed = UnitDef.rSpeed / GAME_SPEED`.
- `turnRate = clamp(UnitDef.turnRate, 1, 32767)` (единица — `1/65536` оборота за кадр; `SPRING_CIRCLE_DIVS = 65536`).
- `turnAccel = turnRate * mix(0.333, 0.033, Ship)`.
- `accRate = max(0.01, UnitDef.maxAcc)`, `decRate = max(0.01, UnitDef.maxDec)`.
- `myGravity = mix(-abs(UnitDef.myGravity), mapInfo->map.gravity, UnitDef.myGravity == 0)`.
- `ownerRadius = md->CalcFootPrintMinExteriorRadius()`; `owner->xsize/zsize` принудительно заменяются на размеры `MoveDef`.

`UnitDef`-теги движения (эльмы/с и эльмы/кадр²): `speed` (эльмы/с) или legacy `maxVelocity` (эльмы/кадр × `GAME_SPEED`), `rSpeed`/`maxReverseVelocity`, `maxAcc`/`acceleration` (0.5), `maxDec`/`brakeRate` (= `maxAcc`), `turnRate` (0), `turnInPlace` (true), `turnInPlaceSpeedLimit`, `turnInPlaceAngleLimit`, `minCollisionSpeed` (1.0), `rollingResistanceCoefficient` (0.05), `groundFrictionCoefficient` (0.01), `atmosphericDragCoefficient` (1.0), `pushResistant` (false), `minWaterDepth`/`maxWaterDepth`/`waterline`.

> `UnitDef.speed` и `maxAcc` имеют разные единицы: `speed` — эльмы/с, `maxAcc`/`maxDec` — эльмы/кадр² (в коде деление `speed / GAME_SPEED` в `AMoveType`). Это подтверждено комментарием в `UnitDef.cpp`. `VERIFIED_SOURCE`.

## Порядок симуляции за кадр

1. `UpdateTraversalPlan()`: при наличии `nextPathId` проверяется готовность нового пути; `UpdateObstacleAvoidance()` (не чаще `groundUnitCollisionAvoidanceUpdateRate`), `UpdateOwnerAccelAndHeading()` → `FollowPath()` → `ChangeSpeed()`/план поворота.
2. `UpdateUnitPosition()`: применяет `setHeading`, вызывает `UpdateDirectControl` (FPS-режим) и `UpdateOwnerPos(owner->speed, calcSpeedVector...)`; выбирает `CalcSpeedVectorExclGravity` или `InclGravity` в зависимости от `modInfo.allowGroundUnitGravity`.
3. `UpdatePreCollisions()`: применяет `resultantForces`, синхронизирует waypoint'ы, удаляет старый путь, обрабатывает `pathingArrived/pathingFailed`, вызывает `pathManager->UpdatePath(owner, pathID)`, переключает `SKIDDING`/`FALLING` или обновляет скорость.
4. `UpdateCollisionDetections()`: `HandleObjectCollisions()` (пропускается для транспортируемых/skid/falling).
5. `Update()`: применяет `resultantForces`, `AdjustPosToWaterLine()`, проверяет `OwnerMoved`.

Точный порядок вызовов между методами задаётся ECS-системами (`Components/MoveTypesComponents.h`), но семантика методов выше следует из их кода. `VERIFIED_SOURCE` по методам; порядок систем в ECS здесь не проверялся (`PARTIAL`).

## Скорость, поворот и задний ход

`ChangeSpeed(newWantedSpeed, wantReverse, fpsMode)`:

- Целевая скорость `targetSpeed = mix(maxSpeed, maxReverseSpeed, wantReverse)`.
- `groundSpeedMod = CMoveMath::GetPosSpeedMod(*md, owner->pos, flatFrontDir)`; если `0` на текущей клетке, пробуется клетка впереди `owner->pos + flatFrontDir * SQUARE_SIZE`. `wantedSpeed *= max(groundSpeedMod, 1)`, `targetSpeed *= groundSpeedMod` (бонус > 1 сохраняется, штраф применяется).
- Ограничение скорости на развороте: при `turnDeltaHeading != 0` вычисляется `reqTurnAngle` и `maxTurnAngle = (turnRate/65536)*360°`; `turnModSpeed = turnMaxSpeed * clamp(maxTurnAngle/reqTurnAngle, 0.1, 1)`.
  - `turnInPlace == true` (default): `targetSpeed = mix(targetSpeed, turnModSpeed, reqTurnAngle > turnInPlaceAngleLimit)` — на больших углах скорость падает до скорости разворота.
  - `turnInPlace == false`: `targetSpeed = clamp(turnModSpeed, min(turnInPlaceSpeedLimit, turnMaxSpeed), turnMaxSpeed)` — юнит не останавливается для поворота.
- В конце пути (`atEndOfPath`) скорость дополнительно ограничивается `currWayPointDist * π / framesToTurn`, чтобы не кружить вокруг цели.
- Торможение у цели: `startBraking = (команд <= 1 && dist² <= BrakingDistance(currentSpeed, decRate)²)` → `targetSpeed = 0`.
- Изменение скорости считается `pathController.GetDeltaSpeed(...)` с `accRate`/`decRate`. `BrakingDistance` — формула равноускоренного торможения (`v²/(2a)`).

Поворот:

- `ChangeHeading(newHeading)` двигает `heading` с учётом `turnRate`, `turnAccel` и `turnSpeed` (`MODEL_TURN_INERTIA = 1` в этом commit — инерция поворота включена для всех наземных юнитов; см. [turning-acceleration.md](turning-acceleration.md)); скрипту передаётся `script->ChangeHeading(delta)` только если `|delta| >= minScriptChangeHeading`.
- Задний ход возможен, только если `rSpeed > 0` (`canReverse`). `WantReverse(wpDir, ffDir)` сравнивает ETA переднего и заднего хода с учётом угла разворота, `accRate/decRate` и (если заданы Lua-поля `maxReverseDist`/`minReverseAngle`) дистанции/угла.
- `turnAccel` по умолчанию равен `turnRate * 0.333` (сухопутные) или `turnRate * 0.033` (Ship) и используется в модели инерции поворота `pathController.GetDeltaHeading(..., turnRate, turnAccel, BrakingDistance(turnSpeed, turnAccel), &turnSpeed)`.

## Steering / обход препятствий

`GetObstacleAvoidanceDir(desiredDir)` запускается с частотой `groundUnitCollisionAvoidanceUpdateRate` (3 кадра по умолчанию), ищет solid-объекты в радиусе `max(currentSpeed,1) * radius*2` через `QuadField::GetSolidsExact`, учитывает только движущихся/не-idle юнитов и не crush-резистентных, комбинирует вектор избегания с желаемым направлением (`DESIRED_DIR_WEIGHT=0.5`, `AVOIDER_DIR_WEIGHT=1.0`, сглаживание `LAST_DIR_MIX_ALPHA=0.7`). `avoidMobilesOnPath=false` в `MoveDef` отключает обход движущихся юнитов.

## Столкновения, толкание, crush

`HandleObjectCollisions`:

- Не обрабатываются для `beingBuilt`.
- `HandleUnitCollisions` и `HandleFeatureCollisions` наполняют `forceFromMovingCollidees` / `forceFromStaticCollidees`.
- Итоговая сила `tryForce` ограничивается по модулю `maxSpeed * maxSpeed * modInfo.maxCollisionPushMultiplier` (по умолчанию `inf` — без ограничения).
- Если `TestMoveSquare` показывает, что юнит «застрял» (terrain/objects), применяются только силы от статики.
- Modrules (`movement`): `allowUnitCollisionOverlap=true`, `allowUnitCollisionDamage=false`, `allowPushingEnemyUnits=false`, `allowCrushingAlliedUnits=false`, `allowSepAxisCollisionTest=false`, `maxCollisionPushMultiplier=inf`, `groundUnitCollisionAvoidanceUpdateRate=3`.

`HandleUnitCollisions`:

- Поиск collidee: `quadField.GetUnitsExact(pos, speed + colliderRadius + largestFootprintHalf + separationDistance)`; пропускаются skidding/flying/транспортируемые/союзные unloading-жертвы и те, для кого `CMoveMath::IsNonBlocking`.
- Коллизия определяется как пересечение окружностей/футпринтов (`CheckCollisionExclSAT` или `CheckCollisionInclSAT` при `allowSepAxisCollisionTest`/вытянутом футпринте). Для мобильных collidee без пересечения проверяется зазор `separationDistance` (выталкивание заранее).
- **Crush**: если `!alliedCollision || allowCrushingAlliedUnits`, и `collider.speed * collider.mass > collidee.speed * collidee.mass`, и `!CrushResistant(colliderMD, collidee)`, генерируется `UnitCrushEvents` с импульсом `owner->speed * owner->mass * sign(!reversing)`. `CrushResistant` = true, если нет `CSTATE_BIT_SOLIDOBJECTS`, `!crushable` или `crushResistance > crushStrength`.
- **Толкание**: `pushCollider/pushCollidee` разрешены для союзников или при `allowPushingEnemyUnits`/`!blockEnemyPushing`, также не для `beingBuilt`, `UsingScriptMoveType`, `pushResistant`. Враждебные столкновения без push обрабатываются как статическое препятствие.
- Сила толчка (`CalculatePushVector`) — эвристика: `sepResponse = min(2*SQUARE_SIZE, penetration*0.5)`, веса по массе/скорости/ориентации `c = 1 + (1 - |frontdir·dir|)*5`, `colliderMassScale = clamp(1-r1, 0.01, 0.99)` (при `allowUnitCollisionOverlap` дополнительно делится на относительный радиус), плюс боковое скольжение. Комментарий в коде: «far from a realistic treatment, but works».
- **Crush фич**: при столкновении с фичей, не `CrushResistant`, генерируется `FeatureCrushEvents`; для статических фич `HandleStaticObjectCollision` может запросить перестройку пути.

## Skid, полёт от импульса и контролируемый сброс

- `CanApplyImpulse` переводит юнит в `SKIDDING`/`FLYING`, если импульс отклоняет скорость от `frontdir` (`StartSkidding`) или даёт положительную проекцию на нормаль земли > 0.2 (`StartFlying`); запускает `script->StartSkidding`. При `sqSkidSpeedMult` (default `0.95`, настраивается `SetGroundMoveTypeData`) порог определяется формулой из `GroundMoveType.h`.
- `UpdateSkid`: гравитация карты, drag, удар о землю при `allowUnitCollisionDamage` и `minCollisionSpeed`, трение/скольжение по склону, урон/отражение при столкновениях (`CheckCollisionSkid`). Подробнее об импульсах — [physics/falling-and-gravity.md](../physics/falling-and-gravity.md).
- `UpdateControlledDrop`: `acc = min(mapGravity * owner->fallSpeed, 0)` + drag `groundFrictionCoefficient*10`; при касании земли снимает `FALLING` и вызывает `script->Landed()`. `fallSpeed` default `0.2`, `unitFallSpeed` default `0`.

## Высота земли, вода, waterline

- `GetGroundHeight(p)`: для `FloatOnWater()` (`Hover`/`Ship`) возвращает `max(CGround::GetHeightReal, -waterline) * (gh <= 0)`; для Tank/KBot — `GetHeightReal`. `waterline` берётся из `MoveDef`, если `overrideUnitWaterline`, иначе из `UnitDef`.
- `AdjustPosToWaterLine()` при `allowGroundUnitGravity=false` (по умолчанию) жёстко ставит `pos.y = GetGroundHeight(pos)`; при `true` — для плавающих `max(ground, -waterline)`, для остальных `max(ground, pos.y)` (не проваливает, но позволяет «подпрыгивать» от импульсов).
- В `CalcSpeedVectorInclGravity` при `allowGroundUnitGravity=true` гравитация применяется к `vAcc` и скорости вдоль касательной; при `allowGroundUnitGravity=false` вертикальная скорость обнуляется/ограничивается высотой земли (`CalcSpeedVectorExclGravity`).
- `modInfo.allowHoverUnitStrafing` (default `false`) включает для ховеров инерционное скольжение по касательной земли (`gndTangVec`/`slipCoeff`), иначе ховер движется как наземный юнит с `dragCoeff`.

## Настройка через Lua

`Spring.MoveCtrl.SetGroundMoveTypeData(unitID, key|table[, value])` меняет поля конкретного `CGroundMoveType`:

| Ключ | Тип | Комментарий |
|---|---|---|
| `maxSpeed`, `maxWantedSpeed`, `maneuverLeash`, `waterline` | number | общие `AMoveType` (скорость вводится в эльмах/с и делится на `GAME_SPEED`, см. `AMoveType::SetMemberValue`) |
| `useWantedSpeed[0]`, `useWantedSpeed[1]` | bool | индивидуальные/формационные приказы |
| `atGoal`, `atEndOfPath`, `pushResistant` | bool | состояние/флаг |
| `turnRate`, `turnAccel`, `accRate`, `decRate`, `myGravity` | number | эльмы/кадр и эльмы/кадр² |
| `maxReverseSpeed` | number | вводится в эльмах/с, делится на `GAME_SPEED` |
| `maxReverseDist`, `minReverseAngle`, `sqSkidSpeedMult` | number | пороги rear/skid |
| `minScriptChangeHeading` | integer | порог вызова `script->ChangeHeading` (в `SetMemberValue` приводится к short) |

## Ограничения и тонкости

- Столкновения юнитов — 2D-эвристика; нет вращения/упругости/углового момента. `allowUnitCollisionDamage` по умолчанию `false`, `allowPushingEnemyUnits` — `false`, `allowCrushingAlliedUnits` — `false`.
- `allowGroundUnitGravity` по умолчанию `false`: `UnitDef.myGravity` у наземных юнитов не влияет на обычное движение (но влияет в `UpdateSkid`/`UpdateControlledDrop`). `PARTIAL`/неочевидно, подтверждено кодом.
- `TurnRate` в `CGroundMoveType` клампится к `[1, 32767]`: `turnRate = 0` в `UnitDef` не означает «мгновенный поворот», а минимальную скорость поворота `1/65536` оборота за кадр. Это стоит учитывать для стационарных юнитов с `speed=0` — они всё равно получают `CStaticMoveType` при `speed <= 0`.
- `MoveDef.footprintX/Z` всегда округляется до нечётного (`xsize -= (xsize%2==0)`): футпринт симметричен относительно центральной клетки, поэтому `footprintX=2` даёт `3` клетки (`2*2-1`).
- `MoveCtrl.SetGroundMoveTypeData` работает только для `CGroundMoveType` и только для подконтрольного юнита; при неверном ключе пишется предупреждение и возвращается `0`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Танк не появляется/`content_error` | `movementClass` не найден в `MoveDef` | Сверьте имя с `gamedata/movedefs.lua`; проверьте подключение файла |
| Юнит стоит на месте при `speed > 0` | `canmove = false` или `movementClass` отсутствует → `CStaticMoveType` | Проверьте `GetUnitMoveTypeData(id).name == "ground"` |
| Юнит мгновенно разворачивается/не поворачивается | `turnRate = 0` клампится к `1` (очень медленно); огромный `turnRate` даёт быстрый разворот | Задайте `turnRate` в 1/65536 оборота/кадр (например, `700`–`1500`) |
| Неверный разгон/торможение | Указаны эльмы/с² вместо эльмы/кадр² | Разделите желаемое ускорение на `GAME_SPEED² = 900` |
| Корабль выходит на сушу/застревает на мелководье | `minWaterDepth` слишком мал или `maxWaterDepth` неверен для класса | Для Ship `minWaterDepth` — требуемая глубина (`-height >= depth`); для Tank `maxWaterDepth` — допустимая глубина |
| Ховер тонет/не идёт по воде | `speedModClass` не `Hover` или `mapInfo.water.damage >= 1e4` (`noHoverWaterMove`) | Проверьте класс и `water.damage`; `noHoverWaterMove` отключает движение ховеров по воде |
| `SetGroundMoveTypeData` не действует | Тип юнита не `ground`/неверный ключ | Проверьте `GetUnitMoveTypeData(id).name`; ключи см. таблицу выше |
| `avoidMobilesOnPath=false` не помогает | Параметр влияет только на steering/поиск, но не на столкновения | Настройте `allowPushingEnemyUnits`/`setPushResistant`/`SetMoveDef` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **`MoveDef` в памяти:** `MoveDefHandler::Init` читает таблицу `MoveDefs` (не более `MAX_MOVE_DEFS = 256`), кэширует `nameMap`, `mdChecksum`. `MoveDef::MoveDef(const LuaTable&)` вычисляет `speedModClass` (`ParseSpeedModClass`: явное поле или подстрока имени), `maxSlope = DegreesToMaxSlope(degrees)` (clamp `[0,60]`, `*1.5`, `1 - cos`), `slopeMod = 4.0f / (maxSlope + 0.001f)`, `depthModParams` (`minHeight`, `maxHeight`, `maxScale`, `quadraticCoeff`, `linearCoeff` из `depthMod`, `constantCoeff`), `footprintX/Z` (`* SPRING_FOOTPRINT_SCALE`, принудительно нечётные, `xsizeh = xsize >> 1`), `height` (default `xsize*8` или половина для не-KBot), `waterline` (Ship `1`, submarine `xsize*SQUARE_SIZE`, иначе `INT_MAX`, берётся `abs`), `overrideUnitWaterline`, `subMarine`, `followGround`, `isSubmarine`, `hasUnderwaterCollision = isSubmarine || (followGround && depth > height) || (waterline > 0 && maxWaterDepth > waterline)`, `terrainClass` (почти не используется), `speedModMults`, `heatMapping`/`heatMod`/`heatProduced`/`flowMapping`/`flowMod`, `avoidMobilesOnPath`, `allowTerrainCollisions`, `allowDirectionalPathing`, `allowRawMovement`, `preferShortestPath`.

    **`CGroundMoveType::CGroundMoveType`:** `maxReverseSpeed = ud->rSpeed / GAME_SPEED`; `turnRate = clamp(ud->turnRate, 1, 32767)`; `turnAccel = turnRate * mix(0.333f, 0.033f, Ship)`; `accRate = max(0.01f, ud->maxAcc)`; `decRate = max(0.01f, ud->maxDec)`; `myGravity = mix(-abs(ud->myGravity), mapInfo->map.gravity, ud->myGravity == 0)`; `ownerRadius = md->CalcFootPrintMinExteriorRadius()`; `xsize/zsize` заменяются на размеры `MoveDef`.

    **ECS-порядок:** `UpdateTraversalPlan` (`UpdateObstacleAvoidance`, `UpdateOwnerAccelAndHeading`, `FollowPath`, `ChangeSpeed`), `UpdateUnitPosition` (`UpdateDirectControl`, `UpdateOwnerPos`, `CalcSpeedVectorExclGravity`/`InclGravity`), `UpdatePreCollisions` (`resultantForces`, `UpdatePath`, skid/falling), `UpdateCollisionDetections` (`HandleObjectCollisions`), `Update` (`resultantForces`, `AdjustPosToWaterLine`, `OwnerMoved`).

    **Скорость/поворот:** `ChangeSpeed` (`GroundMoveType.cpp#L1285-L1424`): `targetSpeed`, `groundSpeedMod`, `turnModSpeed`, `turnInPlace`, `startBraking`, `GetDeltaSpeed`; `ChangeHeading` (`#L1431-L1458`): `MODEL_TURN_INERTIA=1`, `GetDeltaHeading` с `turnRate/turnAccel/BrakingDistance`, вызов скрипта при `|delta| >= minScriptChangeHeading`. `WantReverse` (`#L3616-L3669`): ETA вперёд/назад, `maxReverseDist`/`minReverseAngle`. `GMTDefaultPathController::GetDeltaSpeed`/`GetDeltaHeading` — в `rts/Sim/Path/IPathController.cpp`.

    **Столкновения:** `HandleObjectCollisions` (`GroundMoveType.cpp#L2514-L2574`), `HandleUnitCollisions` (`#L2787-L2961`), `CalculatePushVector` (`#L2963-L3008`), `HandleFeatureCollisions` (`#L3010-L3060`), `CheckCollisionSkid` (`#L1683-L1803`). `MoveMath::CrushResistant` (`MoveMath.cpp#L209-L218`).

    **Вода/земля:** `GetGroundHeight` (`GroundMoveType.cpp#L3265-L3283`), `AdjustPosToWaterLine` (`#L3285-L3303`), `CalcSpeedVectorInclGravity`/`ExclGravity` (`#L388-L469`), `allowHoverUnitStrafing` (`#L397-L438`, `ModInfo.cpp#L40`).

    **Lua:** `LuaSyncedMoveCtrl::SetGroundMoveTypeData` (`#L911-L974`), `SetMemberValue` (`#L3693-L3707` для `maxReverseSpeed`), `SetMoveDef` (`#L987-L1029`).

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [MoveDefHandler.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.h#L33-L218), [MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L84-L349) — `MoveDef` и парсинг.
    - [MoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L81-L393), [GroundMoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/GroundMoveMath.cpp#L12-L53), [HoverMoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/HoverMoveMath.cpp#L12-L38), [ShipMoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/ShipMoveMath.cpp#L11-L29) — проходимость и скорость.
    - [GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L86-L110), [GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L487-L750), [GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1285-L1803), [GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L2514-L3303) — контроллер.
    - [MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L351-L771) — `DoRawSearch`, `TestMoveSquareRange`, `GetDepthMod`.
    - [UnitDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L424-L464), [UnitDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L518-L569) — теги движения.
    - [ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L31-L46), [ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L221-L237) — modrules движения.
    - [LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L741-L1029) — `SetGroundMoveTypeData`, `SetMoveDef`.
    - [IPathController.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/IPathController.cpp#L6-L95), [pathfinding/index.md](../pathfinding/index.md) — связь с pathfinding.

    Статус: механика и формулы — `VERIFIED_SOURCE`; примеры — `PARTIAL`.

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L741-L778`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L741-L778)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L911-L974`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L911-L974)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L971-L974`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L971-L974)
    - [`rts/Sim/Misc/ModInfo.cpp#L31-L45`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L31-L45)
    - [`rts/Sim/Misc/ModInfo.cpp#L40`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L40)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L1048-L1098`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1048-L1098)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L1285-L1424`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1285-L1424)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L1431-L1458`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1431-L1458)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L1461-L1509`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1461-L1509)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L1511-L1651`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1511-L1651)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L1653-L1681`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1653-L1681)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L1683-L1803`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1683-L1803)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L1843-L2000`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1843-L2000)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L1931-L1936`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1931-L1936)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L2514-L2574`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L2514-L2574)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L2787-L2961`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L2787-L2961)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L2963-L3008`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L2963-L3008)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L3010-L3060`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L3010-L3060)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L3265-L3283`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L3265-L3283)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L3285-L3303`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L3285-L3303)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L3616-L3669`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L3616-L3669)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L3693-L3707`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L3693-L3707)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L388-L469`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L388-L469)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L397-L438`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L397-L438)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L487-L540`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L487-L540)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L518-L521`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L518-L521)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L633-L682`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L633-L682)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L684-L712`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L684-L712)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L714-L722`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L714-L722)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L724-L751`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L724-L751)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L86`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L86)
    - [`rts/Sim/MoveTypes/GroundMoveType.h#L155-L158`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.h#L155-L158)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L120-L166`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L120-L166)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L158-L163`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L158-L163)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L169-L176`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L169-L176)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L208-L349`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L208-L349)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L308-L322`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L308-L322)
    - [`rts/Sim/MoveTypes/MoveMath/GroundMoveMath.cpp#L12-L52`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/GroundMoveMath.cpp#L12-L52)
    - [`rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L209-L218`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L209-L218)
    - [`rts/Sim/MoveTypes/MoveType.h#L76-L84`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveType.h#L76-L84)
    - [`rts/Sim/Path/HAPFS/PathManager.h#L121`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.h#L121)
    - [`rts/Sim/Path/QTPFS/PathManager.h#L60`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.h#L60)
    - [`rts/Sim/Units/UnitDef.cpp#L455-L464`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L455-L464)
    - [`rts/Sim/Units/UnitDef.cpp#L549-L550`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L549-L550)

## Связанные материалы

- [index.md](index.md) — выбор MoveType и `MoveDef`.
- [turning-acceleration.md](turning-acceleration.md) — модель ускорения, торможения и инерции поворота.
- [script-move.md](script-move.md) — `Spring.MoveCtrl` (полный контроль).
- [naval-submarine.md](naval-submarine.md) — корабли и подлодки.
- [physics/falling-and-gravity.md](../physics/falling-and-gravity.md) — skid, импульсы, сброс.
- [pathfinding/movemath.md](../pathfinding/movemath.md) — стоимость клеток и проходимость.

## Следующий шаг

[Ускорение, торможение и разворот →](turning-acceleration.md)
