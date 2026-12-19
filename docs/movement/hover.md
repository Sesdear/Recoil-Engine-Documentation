# Ганшипы и витолёты (`CHoverAirMoveType`)

Источники: `rts/Sim/MoveTypes/HoverAirMoveType.*`, `AAirMoveType.*`, `rts/Sim/Units/UnitDef.cpp`, `rts/Sim/Misc/ModInfo.cpp`, `rts/Lua/LuaSyncedMoveCtrl.cpp`; pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

`CHoverAirMoveType` используется для `IsHoveringAirUnit()`: `canFly` и при этом `IsBuilderUnit() || IsTransportUnit() || hoverAttack` ([MoveTypeFactory.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveTypeFactory.cpp#L39-L50), [UnitDef.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L74-L80)). Модель — вертолёт/ганшип с мгновенным направлением `wantedSpeed`, плавным разгоном/торможением и удержанием высоты `wantedHeight` (`VERIFIED_SOURCE`).

## Конструктор и параметры

`CHoverAirMoveType` ([HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L109-L155)):

- Начальный `flyState = FLY_CRUISING`, `aircraftState = AIRCRAFT_LANDED` (из `AAirMoveType`).
- `airStrafe = unitDef->airStrafe` (default `true`); влияет только на кружение/атаку (см. ниже).
- `bankingAllowed = unitDef->bankingAllowed` (default `true`).
- `turnRate = unitDef->turnRate`; в `UpdateHeading()` поворот за кадр ограничен `turnRate` (единицы `heading` — 1/65536 оборота).
- `wantedHeight = unitDef->cruiseAltitude + rand(0..5)`; `orgWantedHeight = wantedHeight`.
- `maxDrift = 1.0` (обновляется в `SetGoal(pos, distance)` как `max(16, distance)`).
- `maxTurnAngle = -cos(turnInPlaceAngleLimit°)` (при default `turnInPlaceAngleLimit=0` → `-1`; поле хранится, но в логике `Update`/`UpdateFlying`/`UpdateHovering` этого файла не используется — `PARTIAL`).
- `owner->SetHoldFire(true)` — оружие не стреляет, пока юнит на земле (снимается/устанавливается в `SetState` через `onTempHoldFire`).
- Базовые `AAirMoveType`: `accRate = max(0.01, UnitDef.maxAcc)`, `decRate = max(0.01, maxDec)`, `altitudeRate = max(0.01, verticalSpeed)` (default 3), `landRadiusSq = BrakingDistance(maxSpeed, decRate)²`, `dontLand = UnitDef.DontLand()` (`airHoverFactor >= 0`), `autoLand = true`, `collide = UnitDef.collide`, `canSubmerge`, `useSmoothMesh`, `floatOnWater` ([AAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.cpp#L95-L126), [UnitDef.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L81)).

`UnitDef`-теги: `cruiseAltitude`/`cruiseAlt`, `airHoverFactor` (`dlHoverFactor`, default `-1`), `bankingAllowed` (true), `useSmoothMesh` (true), `turnRate`, `turnInPlaceAngleLimit` (0), `maxAcc` (0.5), `maxDec`, `verticalSpeed` (3), `airStrafe` (true), `hoverAttack`, `canSubmerge` (только при `canFly`) ([UnitDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L518-L569)).

## Состояния и переходы

`SetState(AircraftState)` ([HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L172-L233)):

- `CRASHING` — терминальное (обратные переходы игнорируются).
- `LANDED`: `commandAI->StopMove()`, `Deactivate()`, `Block()` (занимает блокировочную карту), снимает `FLYING`, `onTempHoldFire = true`.
- `TAKEOFF`: `Activate()`, `UnBlock()`, ставит `FLYING`.
- `HOVERING`: `onTempHoldFire = false`, сбрасывает `wantedSpeed`; если `forceHeading` (используется транспортом при погрузке), не сбрасывает `wantedHeight`.
- `FLYING`/`HOVERING` сбрасывают `flyState = FLY_CRUISING`.
- `AIRCRAFT_LANDED` не меняет `useAirLos = false`, в полёте — `true`.

`StartMoving`/`StopMoving` ([HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L253-L284), [HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L369-L383)):

- `StartMoving`: `wantToStop=false`, если `LANDED`/`TAKEOFF`/`LANDING` → `TAKEOFF`, если `HOVERING` → `FLYING`; `SetGoal`, `progressState = Active`.
- `StopMoving`: `wantToStop=true`, сбрасывает `wantedHeight = orgWantedHeight`, снимает `MOVING`; `ExecuteStop()` на следующем `Update` решает, сесть или зависнуть (`HOVERING`) в зависимости от `CanLand(UnitIsBusy(owner))`. `UnitIsBusy` = есть активная команда или очередь move-команд ([HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L85-L101), [HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L325-L367)).
- `SetGoal(pos, distance)` выставляет `maxDrift = max(16, distance)` — «мёртвая зона» вокруг цели, чтобы группа не скучивалась; `wantedHeight = orgWantedHeight` ([HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L158-L170)).

## Полёт (`UpdateFlying`)

`UpdateFlying` ([HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L440-L597)):

- Цель `goalVec` — горизонтальная (y=0). `groundHeight` — по `UseSmoothMesh()`.
- `closeToGoal`: при атаке — `goalDistSq2D < 400` (20 эльмов), иначе `goalDist² < maxDrift²` и `|ground + wantedHeight - pos.y| < maxDrift`.
- При достижении:
  - `FLY_CRUISING`: если нельзя сесть (`CanLand` ложен) или транспорту нужно время на погрузку — `HOVERING`; иначе `LANDING` (или `wantToStop` для немедленной посадки). Транспорт при `CMD_LOAD_UNITS` ждёт ~2 игровых секунды (`GAME_SPEED*2`), чтобы обнаружить цель.
  - `FLY_CIRCLING`: каждые ~3–4 с (`GAME_SPEED*3+10`) при `airStrafe=true` выбирает новую точку на окружности радиуса `goalDistance` относительно `circlingPos`, повернув текущий радиус на ±90° (`rotCCW`/`rotCW` ± `QUARTERPI`), чтобы кружить; иначе просто летит к `goalPos`.
  - `FLY_ATTACKING`: при `airStrafe=true` каждые ~0.4–1.0 рад поворачивает радиус вокруг `circlingPos` на `rotY = 0.6..1.2` рад случайного знака и летит к новой точке на расстоянии `goalDistance`.
- Скорость: `brakeDist = 0.5*curSpeed²/decRate`; если `goalDist > brakeDist`, `wantedSpeed = dir * min(maxSpeed, maxWantedSpeed)`, иначе `curSpeed - decRate`; в пределах `goalSpeed` вызывается `ExecuteStop()` (или `wantedSpeed=0`, если юнит занят).
- `wantedHeading` указывает на цель; после `UpdateAirPhysics` при необходимости корректируется на `circlingPos`/`frontdir`, затем `UpdateHeading`/`UpdateBanking` в `Update()` ([HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L996-L1007)).

## Зависание (`UpdateHovering`)

`UpdateHovering` ([HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L417-L437)):

- Генерирует случайный дрейф `randomWind` (сглаженный по 0.9) с амплитудой `|airHoverFactor| * 0.5`, если `dontLand=true` или цель далеко; при `airHoverFactor = -1` (дефолт) амплитуда 0.5 — небольшое покачивание.
- Добавляет возврат к `goalPos` (`smoothstep(0, 400) * (goalPos - pos)`), ограничивает вектор по `maxSpeed` и вызывает `UpdateAirPhysics`.
- Если `dontLand == true` (через `SetGunshipMoveTypeData("dontLand", true)` или `airHoverFactor >= 0`), юнит всё равно остаётся в воздухе (`CanLand` ложен) и может висеть над точкой.

## Вертикальная скорость и физика

`UpdateVerticalSpeed` ([HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L749-L793)):

- Целевая относительная высота `wh = wantedHeight`; при `collisionState == COLLISION_DIRECT` (нужно отвернуть от другого юнита) цель по высоте слегка меняется (`-30` если препятствие выше, `+50` если ниже).
- `ws = ±altitudeRate` в зависимости от `curRelHeight` vs `wh`, с упреждением по `spd.y`/`accRate`; ускорение вертикальной скорости ограничено `accRate * 1.5` (вверх) или `0.7` (вниз), а ниже 20 эльмов над целью — `accRate * 2`.
- В пределах 2 эльмов от цели вертикальная скорость гасится `*0.95`.

`UpdateAirPhysics` ([HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L796-L880)):

1. `CheckForCollision()` раз в 4 кадра (`(frameNum + id) & 3 == 0`).
2. Горизонтальная скорость плавно стремится к `wantedSpeed` с `accRate`/`decRate`: `delta = wantedSpeed - spd`; если `|delta| < deltaRate` — сразу `wantedSpeed`, иначе шаг `delta/|delta| * deltaRate`.
3. При `modInfo.allowAircraftToHitGround` (true):
   - жёсткое избегание земли: если `groundHeight > midPos.y - radius` и состояние не `LANDED`/`TAKEOFF` — `Move(Up * (ground - minHeight + 0.01))`;
   - мягкое избегание: если точка торможения (`brakePos = pos + spd * (0.5*|spd|/decRate)*4`) ниже земли — `wantedSpeed += Up * altitudeRate`.
4. `UpdateVerticalSpeed(spd, pos.y - max(cpGroundHeight, bpGroundHeight), verticalSpeed)` — высота над землёй берётся по максимуму текущей и тормозной точек, чтобы не врезаться в рельеф.
5. `Move(spd)` только если `modInfo.allowAircraftToLeaveMap` или новая позиция в границах карты.

Банкинг/тангаж (`UpdateBanking`, [HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L680-L745)): `wantedBank = rightDir2D·deltaSpeed / accRate * 0.5`, клампится `sqrt(bankLimit)`, где `bankLimit = min(1, goalDist² * 0.15²)` (крен меньше у цели); `currentBank` меняется шагом до 0.03 за кадр; `currentPitch` для не-upright юнитов следует за наклоном `circlingPos.y - pos.y`; `upDir` поворачивается по `currentBank`.

## Взлёт, посадка, краш

- `UpdateTakeoff`: держит `wantedSpeed=0`, `wantedHeight=orgWantedHeight`; переходит в `FLYING`, когда высота над ground достигает 80% `orgWantedHeight` ([HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L396-L413)).
- `UpdateLanding`: ищет `CanLandAt(pos)` (не вода при `water.damage > 0`/не `floatOnWater`/не `canSubmerge`, не заблокировано футпринтом; `CanLand(false)` требует `!dontLand && autoLand`), при неудаче сдвигает `goalPos` случайно в радиусе 300 и ставит `progressState = Failed`; при дистанции > `landRadiusSq` подлетает, уменьшая `wantedHeight` пропорционально; затем гасит скорость, вызывает `AAirMoveType::UpdateLanding` и `UpdateAirPhysics` ([HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L601-L656), [HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L1019-L1043)). `AAirMoveType::UpdateLanding` переводит в `LANDED`, когда `distSq <= radius²` (radius = `max(owner.radius,10)`) или `distSq2D < landRadiusSq && localAltitude < wantedHeight + radius` ([AAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.cpp#L229-L245)).
- `CRASHING`: `UpdateAirPhysics` продолжает интегрировать скорость; при касании земли/постройки или через ~5 эльмов над водой юнит уничтожается `ForcedKillUnit(..., DAMAGE_AIRCRAFT_CRASHED)`; `wantedHeight` обнуляется, `wantedHeading` крутит юнит вбок ([HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L981-L993)).
- `SetAllowLanding(bool)` (через `SetGunshipMoveTypeData("dontLand", ...)`) переключает `dontLand`; если юнит уже в `LANDED/LANDING`, переводит в `HOVERING` ([HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L235-L251)).

## Столкновения

`HandleCollisions` ([HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L1071-L1167)):

- Выполняется при `pos != oldPos`, `checkCollisions` и `!forceHeading`.
- Собирает юнитов в радиусе `radius + 6`; игнорирует участников погрузки/выгрузки, собственный транспорт и транспортируемых.
- При пересечении сфер:
  - если collidee имеет `mass >= DEFAULT_MASS` или `immobile` — самолёт отодвигается на `-dif * (dist - totRad)`, скорость `*= 0.99`;
  - иначе импульс распределяется по массе: `part = m_owner/(m_owner+m_unit)`, `colSpeed = -owner.speed·dif + unit.speed·dif`; самолёт получает `speed += dif*colSpeed*(1-part)` и сдвиг на `(dist-totRad)*(1-part)`; другой юнит (если не `UsingScriptMoveType`) — противоположно с весом `part`.
- Урона при столкновениях этот код **не** наносит (в отличие от `CStrafeAirMoveType`, где учитывается `allowUnitCollisionDamage`); только разводит тела. `VERIFIED_SOURCE` по коду.
- При `hitBuilding && IsCrashing()` — немедленная гибель; плавно возвращает в границы карты (`0.6` эльма за кадр).

## Lua: `SetGunshipMoveTypeData`

`Spring.MoveCtrl.SetGunshipMoveTypeData(unitID, key|table[, value])` ([LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L780-L836)):

- bool: `collide`, `dontLand` (через `SetAllowLanding(!value)`), `airStrafe`, `useSmoothMesh`, `bankingAllowed`.
- number: `wantedHeight` (через `SetDefaultAltitude` — меняет и `orgWantedHeight`), `accRate`, `decRate`, `turnRate`, `altitudeRate`, `currentBank`, `currentPitch`, `maxDrift`.
- Общие ключи `AMoveType`: `maxSpeed`, `maxWantedSpeed`, `maneuverLeash`, `waterline`, `useWantedSpeed[0/1]`.

Обработка — `CHoverAirMoveType::SetMemberValue` ([HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L1171-L1230)).

Пример (иллюстрация, `PARTIAL`):

```lua
-- Заставить ганшип постоянно висеть на высоте 150 и не садиться
local unitID = Spring.GetSelectedUnits()[1]
if unitID then
    Spring.MoveCtrl.SetGunshipMoveTypeData(unitID, {
        dontLand = true,
        wantedHeight = 150,
        airStrafe = true,
        bankingAllowed = false,
    })
end
```

## Ограничения

- Нет физики подъёмной силы/инерции вращения: скорость по XZ задаётся напрямую `wantedSpeed` с ограничением `accRate/decRate`, вертикальная — отдельным контроллером `UpdateVerticalSpeed`. `VERIFIED_SOURCE`.
- `dlHoverFactor` одновременно означает и амплитуду случайного дрейфа в `HOVERING`, и флаг `DontLand()` (`>= 0`). Значение по умолчанию `-1` → посадка разрешена; задание `0` уже запрещает посадку (`UNSUPPORTED` ожидать «0 = без дрейфа, но садиться можно» — это не так, см. [UnitDef.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L81), [HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L417-L437)).
- `HandleCollisions` не наносит урон от столкновений даже при `allowUnitCollisionDamage=true` (в отличие от self-aircraft Strafe и наземных юнитов). `PARTIAL`/особенность.
- `Corner`-нюанс: `forceHeading` (транспорт при погрузке) отключает столкновения и фиксирует курс; используется `CUnit`/`CommandAI` для посадки транспорта.
