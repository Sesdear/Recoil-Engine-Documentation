# Ганшипы и витолёты (`CHoverAirMoveType`)

Страница описывает полёт ганшипов, вертолётов-строителей, транспортов и юнитов с `hoverAttack` в Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Сначала — практическая настройка и проверка из Lua, затем — состояния, зависание, посадка, столкновения, ограничения и внутреннее устройство.

## Что это такое

`CHoverAirMoveType` используется для `IsHoveringAirUnit()`: `canFly = true` и при этом `IsBuilderUnit() || IsTransportUnit() || hoverAttack`. Модель — вертолёт/ганшип с мгновенным направлением `wantedSpeed`, плавным разгоном/торможением и удержанием высоты `wantedHeight` (`VERIFIED_SOURCE`). В отличие от самолёта (`CStrafeAirMoveType`), ганшип может висеть на месте, взлетать и садиться.

## Зачем это нужно

Ганшипы и транспорты должны:

- взлетать с земли (`TAKEOFF`), зависать (`HOVERING`) и садиться (`LANDING`/`LANDED`);
- стрелять в движении без заходов (`hoverAttack = true`);
- кружить вокруг цели (`airStrafe = true`, `FLY_CIRCLING`/`FLY_ATTACKING`);
- плавно набирать и сбрасывать скорость с `accRate`/`decRate`, удерживать высоту `wantedHeight`, крениться в поворотах.

## Практическая реализация

### Шаг 1. Опишите ганшип в `UnitDef`

```lua
return {
    sky_gunship = {
        name = "Sky Gunship",
        objectname = "gunship.s3o",

        canmove = true,
        speed = 120,            -- эльмы/с
        canFly = true,
        hoverAttack = true,     -- ключ к CHoverAirMoveType + стрельба в движении
        airStrafe = true,       -- кружение вокруг цели
        bankingAllowed = true,
        cruiseAltitude = 110,   -- базовая wantedHeight
        airHoverFactor = -1,    -- dlHoverFactor < 0: посадка разрешена
        maxAcc = 0.35,          -- эльмы/кадр²
        maxDec = 0.35,
        turnRate = 2000,        -- 1/65536 оборота за кадр
        verticalSpeed = 3,      -- altitudeRate, эльмы/кадр

        canAttack = true,
        weapons = { { name = "gunship_cannon", maxangledif = 360 } },
    },
}
```

Готовый пример — `examples/projects/09-air-unit/units/sky_gunship.lua` (комментарии в файле поясняют, что `canFly = true`, `hoverAttack = true` дают `CHoverAirMoveType`, а `airHoverFactor = -1` разрешает посадку).

### Шаг 2. Настройте через Lua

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

Статус примера — `PARTIAL` (иллюстрация API, не запускался в движке в рамках документации).

### Шаг 3. Проверьте в игре

1. Создайте юнит (`/give sky_gunship`) и отдайте приказ движения. Ганшип должен подняться, полететь и остановиться/зависнуть в точке назначения.
2. Проверьте `Spring.GetUnitMoveTypeData(unitID)`:
   - `name == "gunship"`;
   - `aircraftState`: `landed`, `flying`, `landing`, `crashing`, `takeoff`, `hovering`;
   - `flyState`: `cruising`, `circling`, `attacking`, `landing`;
   - доступны `wantedHeight`, `collide`, `useSmoothMesh`, `goalDistance`, `bankingAllowed`, `currentBank`, `currentPitch`, `turnRate`, `accRate`, `decRate`, `altitudeRate`, `dontLand`, `maxDrift`, а также общие `maxSpeed`/`maxWantedSpeed`/`goalx..z`/`progressState`.
3. Нажмите Stop: при `dontLand = false` юнит сядет, при `dontLand = true` — зависнет. При `airStrafe = true` во время атаки он будет кружить вокруг цели.

## Конструктор и параметры

`CHoverAirMoveType`:

- Начальный `flyState = FLY_CRUISING`, `aircraftState = AIRCRAFT_LANDED` (из `AAirMoveType`).
- `airStrafe = unitDef->airStrafe` (default `true`); влияет только на кружение/атаку.
- `bankingAllowed = unitDef->bankingAllowed` (default `true`).
- `turnRate = unitDef->turnRate`; в `UpdateHeading()` поворот за кадр ограничен `turnRate` (единицы `heading` — 1/65536 оборота).
- `wantedHeight = unitDef->cruiseAltitude + rand(0..5)`; `orgWantedHeight = wantedHeight`.
- `maxDrift = 1.0` (обновляется в `SetGoal(pos, distance)` как `max(16, distance)`).
- `maxTurnAngle = -cos(turnInPlaceAngleLimit°)` (при default `turnInPlaceAngleLimit = 0` → `-1`; поле хранится, но в логике `Update`/`UpdateFlying`/`UpdateHovering` этого файла не используется — `PARTIAL`).
- `owner->SetHoldFire(true)` — оружие не стреляет, пока юнит на земле (снимается/устанавливается в `SetState` через `onTempHoldFire`).
- Базовые `AAirMoveType`: `accRate = max(0.01, UnitDef.maxAcc)`, `decRate = max(0.01, maxDec)`, `altitudeRate = max(0.01, verticalSpeed)` (default `3`), `landRadiusSq = BrakingDistance(maxSpeed, decRate)²`, `dontLand = UnitDef.DontLand()` (`airHoverFactor >= 0`), `autoLand = true`, `collide = UnitDef.collide`, `canSubmerge`, `useSmoothMesh`, `floatOnWater`.

`UnitDef`-теги: `cruiseAltitude`/`cruiseAlt`, `airHoverFactor` (`dlHoverFactor`, default `-1`), `bankingAllowed` (true), `useSmoothMesh` (true), `turnRate`, `turnInPlaceAngleLimit` (0), `maxAcc` (0.5), `maxDec`, `verticalSpeed` (3), `airStrafe` (true), `hoverAttack`, `canSubmerge` (только при `canFly`).

## Состояния и переходы

`SetState(AircraftState)`:

- `CRASHING` — терминальное (обратные переходы игнорируются).
- `LANDED`: `commandAI->StopMove()`, `Deactivate()`, `Block()` (занимает блокировочную карту), снимает `FLYING`, `onTempHoldFire = true`.
- `TAKEOFF`: `Activate()`, `UnBlock()`, ставит `FLYING`.
- `HOVERING`: `onTempHoldFire = false`, сбрасывает `wantedSpeed`; если `forceHeading` (используется транспортом при погрузке), не сбрасывает `wantedHeight`.
- `FLYING`/`HOVERING` сбрасывают `flyState = FLY_CRUISING`.
- `AIRCRAFT_LANDED` не меняет `useAirLos = false`, в полёте — `true`.

`StartMoving`/`StopMoving`:

- `StartMoving`: `wantToStop = false`, если `LANDED`/`TAKEOFF`/`LANDING` → `TAKEOFF`, если `HOVERING` → `FLYING`; `SetGoal`, `progressState = Active`.
- `StopMoving`: `wantToStop = true`, сбрасывает `wantedHeight = orgWantedHeight`, снимает `MOVING`; `ExecuteStop()` на следующем `Update` решает, сесть или зависнуть (`HOVERING`) в зависимости от `CanLand(UnitIsBusy(owner))`. `UnitIsBusy` = есть активная команда или очередь move-команд.
- `SetGoal(pos, distance)` выставляет `maxDrift = max(16, distance)` — «мёртвая зона» вокруг цели, чтобы группа не скучивалась; `wantedHeight = orgWantedHeight`.

## Полёт (`UpdateFlying`)

- Цель `goalVec` — горизонтальная (`y = 0`). `groundHeight` — по `UseSmoothMesh()`.
- `closeToGoal`: при атаке — `goalDistSq2D < 400` (20 эльмов), иначе `goalDist² < maxDrift²` и `|ground + wantedHeight - pos.y| < maxDrift`.
- При достижении:
  - `FLY_CRUISING`: если нельзя сесть (`CanLand` ложен) или транспорту нужно время на погрузку — `HOVERING`; иначе `LANDING` (или `wantToStop` для немедленной посадки). Транспорт при `CMD_LOAD_UNITS` ждёт ~2 игровых секунды (`GAME_SPEED*2`), чтобы обнаружить цель.
  - `FLY_CIRCLING`: каждые ~3–4 с (`GAME_SPEED*3 + 10`) при `airStrafe = true` выбирает новую точку на окружности радиуса `goalDistance` относительно `circlingPos`, повернув текущий радиус на ±90° (`rotCCW`/`rotCW` ± `QUARTERPI`), чтобы кружить; иначе просто летит к `goalPos`.
  - `FLY_ATTACKING`: при `airStrafe = true` каждые ~0.4–1.0 рад поворачивает радиус вокруг `circlingPos` на `rotY = 0.6..1.2` рад случайного знака и летит к новой точке на расстоянии `goalDistance`.
- Скорость: `brakeDist = 0.5*curSpeed²/decRate`; если `goalDist > brakeDist`, `wantedSpeed = dir * min(maxSpeed, maxWantedSpeed)`, иначе `curSpeed - decRate`; в пределах `goalSpeed` вызывается `ExecuteStop()` (или `wantedSpeed = 0`, если юнит занят).
- `wantedHeading` указывает на цель; после `UpdateAirPhysics` при необходимости корректируется на `circlingPos`/`frontdir`, затем `UpdateHeading`/`UpdateBanking` в `Update()`.

## Зависание (`UpdateHovering`)

- Генерирует случайный дрейф `randomWind` (сглаженный по 0.9) с амплитудой `|airHoverFactor| * 0.5`, если `dontLand = true` или цель далеко; при `airHoverFactor = -1` (дефолт) амплитуда 0.5 — небольшое покачивание.
- Добавляет возврат к `goalPos` (`smoothstep(0, 400) * (goalPos - pos)`), ограничивает вектор по `maxSpeed` и вызывает `UpdateAirPhysics`.
- Если `dontLand == true` (через `SetGunshipMoveTypeData("dontLand", true)` или `airHoverFactor >= 0`), юнит всё равно остаётся в воздухе (`CanLand` ложен) и может висеть над точкой.

## Вертикальная скорость и физика

`UpdateVerticalSpeed`:

- Целевая относительная высота `wh = wantedHeight`; при `collisionState == COLLISION_DIRECT` (нужно отвернуть от другого юнита) цель по высоте слегка меняется (`-30`, если препятствие выше, `+50`, если ниже).
- `ws = ±altitudeRate` в зависимости от `curRelHeight` vs `wh`, с упреждением по `spd.y`/`accRate`; ускорение вертикальной скорости ограничено `accRate * 1.5` (вверх) или `0.7` (вниз), а ниже 20 эльмов над целью — `accRate * 2`.
- В пределах 2 эльмов от цели вертикальная скорость гасится `*0.95`.

`UpdateAirPhysics`:

1. `CheckForCollision()` раз в 4 кадра (`(frameNum + id) & 3 == 0`).
2. Горизонтальная скорость плавно стремится к `wantedSpeed` с `accRate`/`decRate`: `delta = wantedSpeed - spd`; если `|delta| < deltaRate` — сразу `wantedSpeed`, иначе шаг `delta/|delta| * deltaRate`.
3. При `modInfo.allowAircraftToHitGround` (true):
   - жёсткое избегание земли: если `groundHeight > midPos.y - radius` и состояние не `LANDED`/`TAKEOFF` — `Move(Up * (ground - minHeight + 0.01))`;
   - мягкое избегание: если точка торможения (`brakePos = pos + spd * (0.5*|spd|/decRate)*4`) ниже земли — `wantedSpeed += Up * altitudeRate`.
4. `UpdateVerticalSpeed(spd, pos.y - max(cpGroundHeight, bpGroundHeight), verticalSpeed)` — высота над землёй берётся по максимуму текущей и тормозной точек, чтобы не врезаться в рельеф.
5. `Move(spd)` только если `modInfo.allowAircraftToLeaveMap` или новая позиция в границах карты.

Банкинг/тангаж (`UpdateBanking`): `wantedBank = rightDir2D·deltaSpeed / accRate * 0.5`, клампится `sqrt(bankLimit)`, где `bankLimit = min(1, goalDist² * 0.15²)` (крен меньше у цели); `currentBank` меняется шагом до 0.03 за кадр; `currentPitch` для не-upright юнитов следует за наклоном `circlingPos.y - pos.y`; `upDir` поворачивается по `currentBank`.

## Взлёт, посадка, краш

- `UpdateTakeoff`: держит `wantedSpeed = 0`, `wantedHeight = orgWantedHeight`; переходит в `FLYING`, когда высота над ground достигает 80% `orgWantedHeight`.
- `UpdateLanding`: ищет `CanLandAt(pos)` (не вода при `water.damage > 0`/не `floatOnWater`/не `canSubmerge`, не заблокировано футпринтом; `CanLand(false)` требует `!dontLand && autoLand`), при неудаче сдвигает `goalPos` случайно в радиусе 300 и ставит `progressState = Failed`; при дистанции > `landRadiusSq` подлетает, уменьшая `wantedHeight` пропорционально; затем гасит скорость, вызывает `AAirMoveType::UpdateLanding` и `UpdateAirPhysics`. `AAirMoveType::UpdateLanding` переводит в `LANDED`, когда `distSq <= radius²` (radius = `max(owner.radius, 10)`) или `distSq2D < landRadiusSq && localAltitude < wantedHeight + radius`.
- `CRASHING`: `UpdateAirPhysics` продолжает интегрировать скорость; при касании земли/постройки или через ~5 эльмов над водой юнит уничтожается `ForcedKillUnit(..., DAMAGE_AIRCRAFT_CRASHED)`; `wantedHeight` обнуляется, `wantedHeading` крутит юнит вбок.
- `SetAllowLanding(bool)` (через `SetGunshipMoveTypeData("dontLand", ...)`) переключает `dontLand`; если юнит уже в `LANDED/LANDING`, переводит в `HOVERING`.

## Столкновения

`HandleCollisions`:

- Выполняется при `pos != oldPos`, `checkCollisions` и `!forceHeading`.
- Собирает юнитов в радиусе `radius + 6`; игнорирует участников погрузки/выгрузки, собственный транспорт и транспортируемых.
- При пересечении сфер:
  - если collidee имеет `mass >= DEFAULT_MASS` или `immobile` — самолёт отодвигается на `-dif * (dist - totRad)`, скорость `*= 0.99`;
  - иначе импульс распределяется по массе: `part = m_owner/(m_owner+m_unit)`, `colSpeed = -owner.speed·dif + unit.speed·dif`; самолёт получает `speed += dif*colSpeed*(1-part)` и сдвиг на `(dist-totRad)*(1-part)`; другой юнит (если не `UsingScriptMoveType`) — противоположно с весом `part`.
- Урона при столкновениях этот код **не** наносит (в отличие от `CStrafeAirMoveType`, где учитывается `allowUnitCollisionDamage`); только разводит тела. `VERIFIED_SOURCE` по коду.
- При `hitBuilding && IsCrashing()` — немедленная гибель; плавно возвращает в границы карты (`0.6` эльма за кадр).

## Lua: `SetGunshipMoveTypeData`

`Spring.MoveCtrl.SetGunshipMoveTypeData(unitID, key|table[, value])`:

- bool: `collide`, `dontLand` (через `SetAllowLanding(!value)`), `airStrafe`, `useSmoothMesh`, `bankingAllowed`.
- number: `wantedHeight` (через `SetDefaultAltitude` — меняет и `orgWantedHeight`), `accRate`, `decRate`, `turnRate`, `altitudeRate`, `currentBank`, `currentPitch`, `maxDrift`.
- Общие ключи `AMoveType`: `maxSpeed`, `maxWantedSpeed`, `maneuverLeash`, `waterline`, `useWantedSpeed[0/1]`.

Обработка — `CHoverAirMoveType::SetMemberValue`.

## Пример кода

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

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример |
|---|---|---|---|---|
| `canFly` | bool | `false` | Делает юнит воздушным | `canFly = true` |
| `hoverAttack` | bool | `false` | Вместе с `canFly` даёт `CHoverAirMoveType` | `hoverAttack = true` |
| `airStrafe` | bool | `true` | Кружение вокруг цели при атаке | `airStrafe = true` |
| `bankingAllowed` | bool | `true` | Разрешить визуальный крен | `bankingAllowed = true` |
| `cruiseAltitude` / `cruiseAlt` | number | `0` | Базовая `wantedHeight` | `cruiseAltitude = 110` |
| `airHoverFactor` / `dlHoverFactor` | number | `-1` | `<0` — посадка разрешена; `>=0` — `dontLand = true`; амплитуда дрейфа `|factor|*0.5` | `airHoverFactor = -1` |
| `maxAcc` / `maxDec` | number | `0.5` | Ускорение/торможение, эльмы/кадр² | `maxAcc = 0.35` |
| `verticalSpeed` | number | `3` | `altitudeRate`, эльмы/кадр | `verticalSpeed = 3` |
| `turnRate` | number | `0` | Скорость поворота, 1/65536 оборота/кадр | `turnRate = 2000` |
| `useSmoothMesh` | bool | `true` | Использовать сглаженную высоту | `useSmoothMesh = true` |
| `dontLand` | Lua `SetGunshipMoveTypeData` | `false` | Запретить посадку | `dontLand = true` |
| `wantedHeight` | Lua `SetGunshipMoveTypeData` | из `cruiseAltitude` | Целевая высота (меняет и `orgWantedHeight`) | `wantedHeight = 150` |
| `maxDrift` | Lua `SetGunshipMoveTypeData` | `max(16, dist)` | Мёртвая зона у цели | `maxDrift = 24` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Ганшип ведёт себя как самолёт (не виснет) | Не задан `hoverAttack`, `builder` или `transport`; тогда `IsStrafingAirUnit()` | Добавьте `hoverAttack = true` или `builder`/`transport`; проверьте `GetUnitMoveTypeData(id).name == "gunship"` |
| Ганшип не садится после Stop | `dontLand = true` или `airHoverFactor >= 0` | Проверьте `airHoverFactor = -1` и `GetUnitMoveTypeData(id).dontLand` |
| `airHoverFactor = 0` не отключает дрейф с сохранением посадки | Значение `>= 0` уже означает `dontLand = true`; дрейф при этом `|0|*0.5 = 0`, но посадка запрещена | Используйте `-1` для разрешённой посадки |
| `SetGunshipMoveTypeData` не действует на самолёт | Юнит — `CStrafeAirMoveType` | Для самолётов используйте `SetAirMoveTypeData` |
| Ганшип не наносит урон при столкновении | `HandleCollisions` в `CHoverAirMoveType` урона не наносит даже при `allowUnitCollisionDamage = true` | Это особенность pinned commit (`PARTIAL`); добавляйте урон в Lua |
| `wantedHeight` «сбрасывается» после StopMoving | `StopMoving` сбрасывает `wantedHeight = orgWantedHeight` | Используйте `SetGunshipMoveTypeData("wantedHeight", ...)` (меняет и `orgWantedHeight`) |
| Транспорт зависает при погрузке/игнорирует столкновения | `forceHeading` (транспорт при погрузке) отключает столкновения и фиксирует курс | Учитывайте при отладке транспорта |

## Ограничения

- Нет физики подъёмной силы/инерции вращения: скорость по XZ задаётся напрямую `wantedSpeed` с ограничением `accRate`/`decRate`, вертикальная — отдельным контроллером `UpdateVerticalSpeed`. `VERIFIED_SOURCE`.
- `dlHoverFactor` одновременно означает и амплитуду случайного дрейфа в `HOVERING`, и флаг `DontLand()` (`>= 0`). Значение по умолчанию `-1` → посадка разрешена; задание `0` уже запрещает посадку (`UNSUPPORTED` ожидать «0 = без дрейфа, но садиться можно» — это не так).
- `HandleCollisions` не наносит урон от столкновений даже при `allowUnitCollisionDamage = true` (в отличие от `CStrafeAirMoveType` и наземных юнитов). `PARTIAL`/особенность.
- `forceHeading` (транспорт при погрузке) отключает столкновения и фиксирует курс; используется `CUnit`/`CommandAI` для посадки транспорта.
- `maxTurnAngle` вычисляется, но в логике `Update`/`UpdateFlying`/`UpdateHovering` этого файла не используется (`PARTIAL`).

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Файлы:** `rts/Sim/MoveTypes/HoverAirMoveType.*`, `AAirMoveType.*`, `rts/Sim/Units/UnitDef.cpp`, `rts/Sim/Misc/ModInfo.cpp`, `rts/Lua/LuaSyncedMoveCtrl.cpp`.

    **Состояния/переходы (`HoverAirMoveType.cpp#L172-L233`):** `LANDED` — `StopMove`, `Deactivate`, `Block`, `onTempHoldFire = true`; `TAKEOFF` — `Activate`, `UnBlock`, `FLYING`; `HOVERING` — `onTempHoldFire = false`, сброс `wantedSpeed` (кроме `forceHeading`), `FLYING`/`HOVERING` → `flyState = FLY_CRUISING`; `AIRCRAFT_LANDED` → `useAirLos=false`, полёт → `true`.

    **Полёт (`#L440-L597`):** `goalVec` (y=0), `groundHeight` по `UseSmoothMesh`; `closeToGoal` (атака `<400` эльмов² или `goalDist² < maxDrift² && |ground+wantedHeight-pos.y| < maxDrift`); `FLY_CRUISING` → `HOVERING`/`LANDING`, `FLY_CIRCLING` (каждые `GAME_SPEED*3+10` кадров ±90° при `airStrafe`), `FLY_ATTACKING` (`rotY = 0.6..1.2` рад); `brakeDist = 0.5*curSpeed²/decRate`; `wantedHeading`, `UpdateHeading`/`UpdateBanking`.

    **Зависание (`#L417-L437`):** `randomWind` с амплитудой `|airHoverFactor|*0.5`, возврат к `goalPos` (`smoothstep(0, 400)`), ограничение по `maxSpeed`, `UpdateAirPhysics`.

    **Вертикальная скорость (`#L749-L793`):** `wh = wantedHeight`, коррекция при `COLLISION_DIRECT` (`-30`/`+50`), `ws = ±altitudeRate`, ускорение `accRate*1.5` вверх / `0.7` вниз / `2` у земли (<20 эльмов), гашение `*0.95` в пределах 2 эльмов.

    **`UpdateAirPhysics` (`#L796-L880`):** `CheckForCollision` раз в 4 кадра; плавное стремление `spd` к `wantedSpeed` шагом `deltaRate`; жёсткое избегание земли (`Move(Up * (ground - minHeight + 0.01))`) и мягкое (`wantedSpeed += Up * altitudeRate`); `UpdateVerticalSpeed` с `max(cpGroundHeight, bpGroundHeight)`; `Move(spd)` только если `allowAircraftToLeaveMap` или в границах.

    **Банкинг (`#L680-L745`):** `wantedBank = rightDir2D·deltaSpeed / accRate * 0.5`, clamp `sqrt(bankLimit)`, `bankLimit = min(1, goalDist²*0.15²)`, шаг `0.03`/кадр; `currentPitch` следует `circlingPos.y - pos.y`; `upDir` поворачивается по `currentBank`.

    **Взлёт/посадка/краш (`#L396-L413`, `#L601-L656`, `#L981-L1043`):** `UpdateTakeoff` (80% `orgWantedHeight`), `UpdateLanding` (`CanLandAt`, `landRadiusSq`, случайный сдвиг `goalPos` в радиусе 300 при неудаче), `CRASHING` (гибель при касании земли/постройки или ~5 эльмов над водой), `SetAllowLanding` (`#L235-L251`).

    **Столкновения (`#L1071-L1167`):** `QuadField::GetUnitsExact(radius + 6)`, проверка сфер, отодвигание/распределение импульса по массе (`part = m_owner/(m_owner+m_unit)`), без урона; `hitBuilding && IsCrashing()` → гибель; возврат в границы `0.6` эльма/кадр.

    **Lua (`LuaSyncedMoveCtrl.cpp#L780-L836`, `HoverAirMoveType.cpp#L1171-L1230`):** `SetGunshipMoveTypeData`, bool/number/общие ключи, `SetMemberValue`.

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`: `rts/Sim/MoveTypes/HoverAirMoveType.*`, `AAirMoveType.*`, `rts/Sim/Units/UnitDef.cpp`, `rts/Sim/Misc/ModInfo.cpp`, `rts/Lua/LuaSyncedMoveCtrl.cpp`, `rts/Lua/LuaSyncedRead.cpp` (`GetUnitMoveTypeData`). Ссылки на строки — в C++-блоке выше.

    Статус: механика и ограничения — `VERIFIED_SOURCE`; примеры — `PARTIAL`.

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L780-L836`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L780-L836)
    - [`rts/Sim/MoveTypes/AAirMoveType.cpp#L229-L245`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.cpp#L229-L245)
    - [`rts/Sim/MoveTypes/AAirMoveType.cpp#L95-L126`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.cpp#L95-L126)
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp#L1019-L1043`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L1019-L1043)
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp#L1071-L1167`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L1071-L1167)
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp#L109-L155`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L109-L155)
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp#L1171-L1230`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L1171-L1230)
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp#L158-L170`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L158-L170)
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp#L172-L233`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L172-L233)
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp#L235-L251`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L235-L251)
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp#L253-L284`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L253-L284)
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp#L325-L367`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L325-L367)
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp#L369-L383`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L369-L383)
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp#L396-L413`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L396-L413)
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp#L417-L437`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L417-L437)
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp#L440-L597`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L440-L597)
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp#L601-L656`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L601-L656)
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp#L680-L745`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L680-L745)
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp#L749-L793`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L749-L793)
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp#L796-L880`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L796-L880)
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp#L85-L101`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L85-L101)
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp#L981-L993`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L981-L993)
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp#L996-L1007`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L996-L1007)
    - [`rts/Sim/MoveTypes/MoveTypeFactory.cpp#L39-L50`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveTypeFactory.cpp#L39-L50)
    - [`rts/Sim/Units/UnitDef.cpp#L518-L569`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L518-L569)
    - [`rts/Sim/Units/UnitDef.h#L74-L80`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L74-L80)
    - [`rts/Sim/Units/UnitDef.h#L81`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L81)

## Связанные материалы

- [index.md](index.md) — выбор MoveType и общие параметры движения.
- [air.md](air.md) — самолёты (`CStrafeAirMoveType`).
- [movetypes.md](movetypes.md) — предикаты и жизненный цикл MoveType.
- [script-move.md](script-move.md) — `Spring.MoveCtrl` и `CScriptMoveType`.
- [physics/falling-and-gravity.md](../physics/falling-and-gravity.md) — гравитация авиации.

## Следующий шаг

[Корабли и подводные лодки →](naval-submarine.md)
