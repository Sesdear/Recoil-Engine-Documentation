# Самолёты (`CStrafeAirMoveType`)

Источники: `rts/Sim/MoveTypes/StrafeAirMoveType.*`, `AAirMoveType.*`, `rts/Sim/Units/UnitDef.cpp`, `rts/Sim/Misc/ModInfo.cpp`, `rts/Lua/LuaSyncedMoveCtrl.cpp`; pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

`CStrafeAirMoveType` — контроллер для `IsStrafingAirUnit()`: `canFly`, не строитель, не транспорт, `hoverAttack=false` ([MoveTypeFactory.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveTypeFactory.cpp#L39-L50), [UnitDef.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L74-L80)). Это эвристическая «аркадная» аэродинамика, а не физика твёрдого тела (`VERIFIED_SOURCE` по коду).

## Параметры `UnitDef`

| Тег | Default | Где используется |
|---|---|---|
| `maxAcc` (для fighter/bomber) | `0.065` эльмов/кадр², иначе `0.5` | `accRate` |
| `maxDec` / `brakeRate` | `= maxAcc` | `decRate` |
| `turnRadius` | `500` (бомбер: `1000`, если не задан явно) | ограничение манёвра/разворота |
| `verticalSpeed` | `3` эльма/кадр | `altitudeRate` |
| `wingDrag` | `0.07` | сопротивление крыла (доля скорости вдоль нормали крыла) |
| `wingAngle` | `0.08` | наклон плоскости крыла |
| `frontToSpeed` | `0.1` | выравнивание `frontdir` по вектору скорости |
| `speedToFront` | `0.07` | выравнивание скорости по `frontdir` |
| `myGravity` | `0.4` | множитель гравитации карты в воздухе (`fabs(myGravity)`) |
| `crashDrag` | `0.005` | `invDrag` при `AIRCRAFT_CRASHING` (как `1 - crashDrag`) |
| `maxBank` | `0.8` | максимальный крен (используется в ограничениях контроллера) |
| `maxPitch` | `0.45` | максимальный тангаж |
| `maxAileron` | `0.015` | скорость крена (элероны) |
| `maxElevator` | `0.01` | скорость тангажа (руль высоты) |
| `maxRudder` | `0.004` | скорость рыскания (руль направления) |
| `cruiseAltitude` / `cruiseAlt` | `0` | `wantedHeight = cruiseAltitude` |
| `canSubmerge` | `false` | только при `canFly`; меняет `GetHeight` на реальную землю (не above-water) |
| `useSmoothMesh` | `true` | сглаженная высота для набора высоты |
| `collide` | `true` | включены ли столкновения с юнитами |

Источники: [UnitDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L518-L569), [UnitDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L640-L646), [AAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.cpp#L95-L126).

## Конструктор

`CStrafeAirMoveType` ([StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L374-L422)):

- `isFighter = unitDef->IsFighterAirUnit()`, `loopbackAttack = canLoopbackAttack && isFighter`.
- `crashDrag = 1 - unitDef->crashDrag`, `myGravity = fabs(unitDef->myGravity)`.
- `wantedHeight = cruiseAltitude * 1.5 + rand(-0.3..0.7)*15*(isFighter ? 2 : 1)`; `orgWantedHeight = wantedHeight`.
- Небольшой случайный разброс `maxRudder/maxElevator/maxAileron/accRate` (`0.99..1.01`) — синхронизированный RNG.
- `SetMaxSpeed(maxSpeedDef)` пересчитывает `invDrag` так, чтобы установившаяся скорость была близка к `maxSpeed`:
  `drag = 1/(maxSpeed*1.1/accRate) - wingAngle²*wingDrag`, `invDrag = 1 - drag` ([StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1313-L1325)).

## Состояния (`AircraftState`)

`AIRCRAFT_LANDED`, `FLYING`, `LANDING`, `CRASHING`, `TAKEOFF`, `HOVERING` (последнее только для `CHoverAirMoveType`) ([AAirMoveType.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.h#L20-L28), [StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1195-L1250)).

- `SetState(TAKEOFF)` из `LANDED` включает `Activate()`, `UnBlock()`, ставит `FLYING`; из `LANDING`/`LANDED` при `StartMoving` ([StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1195-L1250), [StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1329-L1344)).
- `CRASHING` — необратимое состояние (переходы из него игнорируются); может быть включено скриптом; при `Update` самолёт крутится с `crashAileron/Elevator/Rudder` и погибает при касании земли (`ForcedKillUnit(..., DAMAGE_AIRCRAFT_CRASHED)`) ([StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1195-L1223), [StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L521-L529)).
- `StopMoving`: если `dontLand || !autoLand`, остаётся в `FLYING`; иначе переходит в `LANDING` ([StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1346-L1362)). `dontLand = UnitDef.DontLand()` (флаг `dontLand`/`canLand`?) вычисляется в `AAirMoveType` ([AAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.cpp#L95-L118)).

## Управление полётом

`Update()` ([StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L426-L541)):

- При `IsStunned() && !IsCrashing()` или `beingBuilt` — вызывает `UpdateAirPhysics` с нулевым управлением.
- Под `UnderFirstPersonControl()` — ручное управление (pitch/roll/тяга) и немедленный выход.
- В `AIRCRAFT_FLYING`: если атака и цель удерживается — `UpdateManeuver()` / `UpdateAttack()` / `UpdateFlying()`; иначе `UpdateFlying(wantedHeight, 1.0f)`.
- `AIRCRAFT_LANDED` → `UpdateLanded` (гравитация + прижатие к земле, см. [AAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.cpp#L167-L199)).
- `AIRCRAFT_TAKEOFF` → `UpdateTakeOff`: набирает высоту до `wantedHeight` (начальное ускорение вверх `accRate`, затем вперёд при `currentHeight > 0.4*wantedHeight`), переходит в `FLYING` при достижении `wantedHeight` или 80% `maxWantedSpeed` ([StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L901-L940)).
- `AIRCRAFT_LANDING` → `UpdateLanding`: ищет площадку (`FindLandingPos`: не вода при `water.damage>0`/не floatOnWater/не canSubmerge, не заблокирована, уклон <= 0.03), резервирует через `Block()`, тормозит, снижается вертикально `altitudeRate` до `reservedLandingPos` ([StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L943-L1041), [StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1254-L1278)).
- Возврат `HandleCollisions(collide && !beingBuilt && state != TAKEOFF)` ([StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L540)).

### `UpdateFlying` и `UpdateAirPhysics`

`UpdateFlying` ([StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L808-L890)):

- `CheckForCollision()` раз в 4 кадра (`(frameNum + id) & 3 == 0`), ищет ближайший самолёт впереди в радиусе 200 эльмов (`AAirMoveType::CheckForCollision`, [AAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.cpp#L248-L313)).
- `allowUnlockYawRoll = goalDist2D >= TurnRadius(turnRadius, speed) || goalVec·frontdir > 0`; `TurnRadius = min(1000, turnRadius*speed)`. Принудительная разблокировка через `maneuverBlockTime = 3*GAME_SPEED` кадров после последнего выстрела (`forceUnlockYawRoll`).
- `nearGoal` переключает сторону разворота, чтобы не зациклиться вокруг цели.
- Управляющие отклонения считаются эвристиками `GetRudderDeflection/GetAileronDeflection/GetElevatorDeflection` с ограничениями `maxBank/maxPitch`, смешиваются с предыдущими (`0.6/0.3/0.1`), затем `UpdateAirPhysics({rudder,elevator,aileron,throttle}, frontdir)`.

`UpdateAirPhysics` ([StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1046-L1191)):

1. Гравитация: `spd += Up * (mapGravity * myGravity)`, только если нижняя точка (`midPos.y - radius`) выше `groundHeight`. В `UpdateAirPhysics` `groundHeight = CGround::GetHeightAboveWater(pos.x, pos.z)`; в `UpdateFlying` для навигации используется `amtGetGroundHeightFuncs[5 * UseSmoothMesh()]` (`max(smoothGround, heightAboveWater)`) ([StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1056), [StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L846), [AAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.cpp#L55-L60)).
2. Тяга: `spd += thrustVector * accRate * throttle` (направление тяги — `frontdir`, не вверх).
3. Сопротивление: `spd *= invDrag` (или `crashDrag` при `CRASHING`).
4. Управление ориентацией: `frontdir += rightdir * yaw`, `frontdir += updir * pitch`, `updir += rightdir * roll`; скорости пропорциональны `linearSpeed * maxRudder/Elevator/Aileron`; затем `frontdir` подтягивается к `speedDir` (`frontToSpeed`), скорость — к `frontdir` (`speedToFront`), добавляется демпфирование по нормали крыла (`wingDrag`).
5. Движение `owner->Move(spd)`, затем ограничение высоты: `y` клампится к `[groundHeight, currMaxHeight + wantedHeight*5]`.
6. Если `modInfo.allowAircraftToHitGround` (default `true`): при касании земли (кроме `LANDED/TAKEOFF`) самолёт отталкивается от земли: корректирует позицию на `groundOffset`, при `impactSpeed > 0` меняет скорость (`spd*0.95` или `spd + Up*impactSpeed`) и отражает `spd += groundNormal * impactSpeed * 1.5`; выравнивает `updir/rightdir/frontdir` по нормали. `UpdateAirPhysics` возвращает `crashed = true`; в состоянии `AIRCRAFT_FLYING` результат игнорируется, а в ветке `AIRCRAFT_CRASHING` он приводит к `ForcedKillUnit(..., DAMAGE_AIRCRAFT_CRASHED)` ([StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L521-L529)). Состояние `CRASHING` само по себе выставляется скриптом/`SetState`.
7. `frontdir/rightdir/updir` ортонормируются.

`allowAircraftToLeaveMap` (default `true`) определяет, можно ли вылететь за границы карты: проверка применяется в `CHoverAirMoveType::UpdateAirPhysics`, а в `CStrafeAirMoveType` позиция ограничивается `Move(UpVector * (clamp(...) - pos.y))` и `nextPosInBounds` только в FPS-режиме ([StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1064-L1082), [StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1128-L1132), [ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L32-L33)).

### Атака и манёвры

- `UpdateAttack` (только `isFighter`): наводится на цель, ограничивает тягу вблизи цели; при `goalDist < attackSafetyDistance` (по умолчанию 0) возвращается к `UpdateFlying` ([StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L739-L804)).
- `loopbackAttack` (`UnitDef.canLoopbackAttack && isFighter`): при пролёте цели запускает `SelectLoopBackManeuver` — `MANEUVER_IMMELMAN`/`MANEUVER_IMMELMAN_INV` (полупетли) с шансами 0.3/0.7 в зависимости от высоты ([StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L347-L370), [StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L686-L735)).

### Столкновения в воздухе

`HandleCollisions` ([StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L546-L673)):

- При `pos != oldPos` и `checkCollisions` собирает юнитов в радиусе `owner->radius + 6` через `QuadField::GetUnitsExact`.
- Пропускает юнитов, связанных с загрузкой/выгрузкой транспорта, собственного транспорта и транспортируемых.
- При пересечении сфер (`sqDist < (r1+r2)²`):
  - с иммобильным юнитом — отталкивает самолёт, скорость `spd *= 0.99`; при `allowUnitCollisionDamage` наносит обоим урон `((unit.speed - owner.speed) * 0.1)²` (`DAMAGE_COLLISION_OBJECT`);
  - с мобильным — распределяет отталкивание по массе (`part = m_owner/(m_owner+m_unit)`), скорость `0.99`, другой юнит сдвигается на `dif*(dist-totRad)*part` (если не `UsingScriptMoveType`); урон при `allowUnitCollisionDamage`.
- При `hitBuilding && IsCrashing()` — немедленная гибель (`DAMAGE_AIRCRAFT_CRASHED`).
- Мягко возвращает самолёт в границы карты (`pos.x/z < 0` или `> max`).

### Настройка Lua

`Spring.MoveCtrl.SetAirMoveTypeData(unitID, key|table[, value])` ([LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L838-L909)):

- bool: `collide`, `useSmoothMesh`, `loopbackAttack`.
- number: `wantedHeight`, `turnRadius`, `accRate`, `decRate`, `maxAcc` (=`accRate`), `maxDec` (=`decRate`), `maxBank`, `maxPitch`, `maxAileron`, `maxElevator`, `maxRudder`, `attackSafetyDistance`, `myGravity`.
- int: `maneuverBlockTime`.
- Общие ключи `AMoveType`: `maxSpeed`, `maxWantedSpeed`, `maneuverLeash`, `waterline`, `useWantedSpeed[0/1]`.

Обработка хранится в `CStrafeAirMoveType::SetMemberValue` ([StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1381-L1420)); для неверного типа/ключа функция возвращает число применённых полей и пишет предупреждение ([LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L741-L778)).

## Ограничения

- Нет реальной аэродинамики/сваливания/подъёмной силы: `CStrafeAirMoveType` — набор пропорциональных эвристик. `maxBank/maxPitch` в `GetControlSurfaceAngles` используются для ограничения целевых углов, но часть блокировок осей закомментирована (`#if 0`), поэтому поведение — приближённое (`VERIFIED_SOURCE`).
- `turnRadius` в коде назван «часто слишком маленьким»; `TurnRadius()` ограничивает произведение `turnRadius * speed` величиной 1000 (`VERIFIED_SOURCE`, [StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L100-L103)).
- Скорость самолёта не ограничена жёстко `maxSpeed`: `SetMaxSpeed` лишь подбирает `invDrag` под `accRate`, а ускорение/гравитация/импульсы могут кратковременно превышать её (`VERIFIED_SOURCE` по коду).
- При `allowAircraftToHitGround=false` отключается отскок/выравнивание по нормали при касании земли, но жёсткое ограничение высоты `Move(Up * (clamp(pos.y, groundHeight, maxHeight + wantedHeight*5) - pos.y))` всё равно не даёт уйти ниже `groundHeight` ([StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1128-L1132), [StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1143-L1179)).
- `ApplyImpulse` для `AAirMoveType` всегда разрешён (`CanApplyImpulse` возвращает `true`), поэтому взрывы меняют скорость самолёта ([AAirMoveType.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.h#L58)).
