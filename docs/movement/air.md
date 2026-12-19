# Самолёты (`CStrafeAirMoveType`)

Страница описывает полёт самолётов в Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): выбор класса, параметры `UnitDef`, состояния, управление, взлёт/посадку, столкновения и настройку из Lua. Сначала — практическая настройка и проверка, затем — подробности поведения и внутреннее устройство.

## Что это такое

`CStrafeAirMoveType` — контроллер для `IsStrafingAirUnit()`: юнит с `canFly = true`, который не строитель, не транспорт и не имеет `hoverAttack`. Это эвристическая «аркадная» аэродинамика (крен, тангаж, рыскание, тяга, drag), а не физика твёрдого тела (`VERIFIED_SOURCE` по коду). Самолёт не использует pathfinding и не может висеть на месте: он постоянно движется вперёд и разворачивается через манёвры.

## Зачем это нужно

Самолёты в RTS выполняют заходы на цель, патрулируют, сбрасывают бомбы и возвращаются на базу. `CStrafeAirMoveType` управляет:

- разгоном/торможением через тягу и drag (`invDrag` подбирается под `maxSpeed`);
- креном/тангажом/рысканием через `maxAileron`/`maxElevator`/`maxRudder`;
- взлётом (`TAKEOFF`), полётом (`FLYING`), посадкой (`LANDING`), аварийным падением (`CRASHING`);
- манёврами атаки (`UpdateAttack`, `loopbackAttack` для истребителей);
- столкновениями в воздухе (при `collide = true`).

## Практическая реализация

### Шаг 1. Опишите самолёт в `UnitDef`

```lua
return {
    my_fighter = {
        name = "My Fighter",
        objectname = "my_fighter.s3o",

        canmove = true,
        speed = 300,          -- эльмы/с
        canFly = true,        -- ключевой флаг для CStrafeAirMoveType
        hoverAttack = false,  -- false + не builder/transport => StrafeAir
        builder = false,
        transport = false,

        maxAcc = 0.065,       -- эльмы/кадр² (дефолт для fighter/bomber)
        maxDec = 0.065,
        turnRadius = 500,
        cruiseAltitude = 120, -- используется как wantedHeight
        myGravity = 0.4,
        collide = true,
        canLoopbackAttack = true, -- для истребителей

        maxBank = 0.8, maxPitch = 0.45,
        maxAileron = 0.015, maxElevator = 0.01, maxRudder = 0.004,
    },
}
```

`movementClass` авиации не нужен: при `canFly = true` `RequireMoveDef()` не требует `MoveDef`. `speed` — максимальная скорость в эльмах/с (внутри делится на `GAME_SPEED = 30`), `maxAcc`/`maxDec` — в эльмах/кадр².

### Шаг 2. Настройте параметры в runtime (по желанию)

`Spring.MoveCtrl.SetAirMoveTypeData(unitID, key|table[, value])` работает с текущим `CStrafeAirMoveType` (включать `MoveCtrl.Enable` не нужно) и возвращает число применённых полей:

```lua
local unitID = Spring.GetSelectedUnits()[1]
if unitID then
    local applied = Spring.MoveCtrl.SetAirMoveTypeData(unitID, {
        wantedHeight = 180,
        turnRadius = 400,
        maxBank = 0.7,
        accRate = 0.08,       -- синоним maxAcc
        decRate = 0.08,       -- синоним maxDec
        myGravity = 0.3,
        collide = true,
        useSmoothMesh = true,
    })
    Spring.Echo("applied:", applied)
end
```

Статус примера — `PARTIAL` (иллюстрация API, не запускался в движке в рамках документации).

### Шаг 3. Проверьте в игре

1. Создайте юнит (`/give my_fighter`) и отдайте приказ движения/атаки.
2. Проверьте тип движения: `Spring.GetUnitMoveTypeData(unitID).name` должно быть `"airplane"`. В таблице также доступны `aircraftState` (`landed`/`flying`/`landing`/`crashing`/`takeoff`), `wantedHeight`, `collide`, `useSmoothMesh`, `myGravity`, `maxBank`, `maxPitch`, `turnRadius`, `maxAcc`, `maxAileron`, `maxElevator`, `maxRudder`. (В pinned commit поле `maxPitch` в `GetUnitMoveTypeData` для `airplane` фактически возвращает `maxBank` — особенность кода, `PARTIAL`.)
3. Понаблюдайте поведение: самолёт разгоняется по прямой, разворачивается дугой (радиус зависит от `turnRadius` и скорости), при `StopMoving` переходит в `LANDING` (если `dontLand`/`autoLand` разрешают) и садится, либо остаётся в `FLYING` при `dontLand`.
4. Если самолёт ведёт себя как наземный — проверьте `canFly = true` и отсутствие `movementClass`.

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

## Конструктор

`CStrafeAirMoveType`:

- `isFighter = unitDef->IsFighterAirUnit()`, `loopbackAttack = canLoopbackAttack && isFighter`.
- `crashDrag = 1 - unitDef->crashDrag`, `myGravity = fabs(unitDef->myGravity)`.
- `wantedHeight = cruiseAltitude * 1.5 + rand(-0.3..0.7)*15*(isFighter ? 2 : 1)`; `orgWantedHeight = wantedHeight`.
- Небольшой случайный разброс `maxRudder/maxElevator/maxAileron/accRate` (`0.99..1.01`) — синхронизированный RNG.
- `SetMaxSpeed(maxSpeedDef)` пересчитывает `invDrag` так, чтобы установившаяся скорость была близка к `maxSpeed`: `drag = 1/(maxSpeed*1.1/accRate) - wingAngle²*wingDrag`, `invDrag = 1 - drag`.

## Состояния (`AircraftState`)

`AIRCRAFT_LANDED`, `FLYING`, `LANDING`, `CRASHING`, `TAKEOFF`, `HOVERING` (последнее только для `CHoverAirMoveType`).

- `SetState(TAKEOFF)` из `LANDED` включает `Activate()`, `UnBlock()`, ставит `FLYING`; из `LANDING`/`LANDED` при `StartMoving`.
- `CRASHING` — необратимое состояние (переходы из него игнорируются); может быть включено скриптом; при `Update` самолёт крутится с `crashAileron/Elevator/Rudder` и погибает при касании земли (`ForcedKillUnit(..., DAMAGE_AIRCRAFT_CRASHED)`).
- `StopMoving`: если `dontLand || !autoLand`, остаётся в `FLYING`; иначе переходит в `LANDING`.
- `dontLand` = `UnitDef.DontLand()` (вычисляется в `AAirMoveType`).

## Управление полётом

`Update()`:

- При `IsStunned() && !IsCrashing()` или `beingBuilt` — вызывает `UpdateAirPhysics` с нулевым управлением.
- Под `UnderFirstPersonControl()` — ручное управление (pitch/roll/тяга) и немедленный выход.
- В `AIRCRAFT_FLYING`: если атака и цель удерживается — `UpdateManeuver()` / `UpdateAttack()` / `UpdateFlying()`; иначе `UpdateFlying(wantedHeight, 1.0f)`.
- `AIRCRAFT_LANDED` → `UpdateLanded` (гравитация + прижатие к земле).
- `AIRCRAFT_TAKEOFF` → `UpdateTakeOff`: набирает высоту до `wantedHeight` (начальное ускорение вверх `accRate`, затем вперёд при `currentHeight > 0.4*wantedHeight`), переходит в `FLYING` при достижении `wantedHeight` или 80% `maxWantedSpeed`.
- `AIRCRAFT_LANDING` → `UpdateLanding`: ищет площадку (`FindLandingPos`: не вода при `water.damage>0`/не `floatOnWater`/не `canSubmerge`, не заблокирована, уклон <= 0.03), резервирует через `Block()`, тормозит, снижается вертикально `altitudeRate` до `reservedLandingPos`.
- Возврат `HandleCollisions(collide && !beingBuilt && state != TAKEOFF)`.

### `UpdateFlying` и `UpdateAirPhysics`

`UpdateFlying`:

- `CheckForCollision()` раз в 4 кадра (`(frameNum + id) & 3 == 0`), ищет ближайший самолёт впереди в радиусе 200 эльмов (`AAirMoveType::CheckForCollision`).
- `allowUnlockYawRoll = goalDist2D >= TurnRadius(turnRadius, speed) || goalVec·frontdir > 0`; `TurnRadius = min(1000, turnRadius*speed)`. Принудительная разблокировка через `maneuverBlockTime = 3*GAME_SPEED` кадров после последнего выстрела (`forceUnlockYawRoll`).
- `nearGoal` переключает сторону разворота, чтобы не зациклиться вокруг цели.
- Управляющие отклонения считаются эвристиками `GetRudderDeflection/GetAileronDeflection/GetElevatorDeflection` с ограничениями `maxBank/maxPitch`, смешиваются с предыдущими (`0.6/0.3/0.1`), затем `UpdateAirPhysics({rudder,elevator,aileron,throttle}, frontdir)`.

`UpdateAirPhysics`:

1. Гравитация: `spd += Up * (mapGravity * myGravity)`, только если нижняя точка (`midPos.y - radius`) выше `groundHeight`. В `UpdateAirPhysics` `groundHeight = CGround::GetHeightAboveWater(pos.x, pos.z)`; в `UpdateFlying` для навигации используется `amtGetGroundHeightFuncs[5 * UseSmoothMesh()]` (`max(smoothGround, heightAboveWater)`).
2. Тяга: `spd += thrustVector * accRate * throttle` (направление тяги — `frontdir`, не вверх).
3. Сопротивление: `spd *= invDrag` (или `crashDrag` при `CRASHING`).
4. Управление ориентацией: `frontdir += rightdir * yaw`, `frontdir += updir * pitch`, `updir += rightdir * roll`; скорости пропорциональны `linearSpeed * maxRudder/Elevator/Aileron`; затем `frontdir` подтягивается к `speedDir` (`frontToSpeed`), скорость — к `frontdir` (`speedToFront`), добавляется демпфирование по нормали крыла (`wingDrag`).
5. Движение `owner->Move(spd)`, затем ограничение высоты: `y` клампится к `[groundHeight, currMaxHeight + wantedHeight*5]`.
6. Если `modInfo.allowAircraftToHitGround` (default `true`): при касании земли (кроме `LANDED/TAKEOFF`) самолёт отталкивается от земли: корректирует позицию на `groundOffset`, при `impactSpeed > 0` меняет скорость (`spd*0.95` или `spd + Up*impactSpeed`) и отражает `spd += groundNormal * impactSpeed * 1.5`; выравнивает `updir/rightdir/frontdir` по нормали. `UpdateAirPhysics` возвращает `crashed = true`; в `AIRCRAFT_FLYING` результат игнорируется, а в `AIRCRAFT_CRASHING` ведёт к `ForcedKillUnit(..., DAMAGE_AIRCRAFT_CRASHED)`. Состояние `CRASHING` выставляется скриптом/`SetState`.
7. `frontdir/rightdir/updir` ортонормируются.

`allowAircraftToLeaveMap` (default `true`) определяет, можно ли вылететь за границы карты: проверка применяется в `CHoverAirMoveType::UpdateAirPhysics`, а в `CStrafeAirMoveType` позиция ограничивается `Move(UpVector * (clamp(...) - pos.y))` и `nextPosInBounds` только в FPS-режиме.

### Атака и манёвры

- `UpdateAttack` (только `isFighter`): наводится на цель, ограничивает тягу вблизи цели; при `goalDist < attackSafetyDistance` (по умолчанию 0) возвращается к `UpdateFlying`.
- `loopbackAttack` (`UnitDef.canLoopbackAttack && isFighter`): при пролёте цели запускает `SelectLoopBackManeuver` — `MANEUVER_IMMELMAN`/`MANEUVER_IMMELMAN_INV` (полупетли) с шансами 0.3/0.7 в зависимости от высоты.

### Столкновения в воздухе

`HandleCollisions`:

- При `pos != oldPos` и `checkCollisions` собирает юнитов в радиусе `owner->radius + 6` через `QuadField::GetUnitsExact`.
- Пропускает юнитов, связанных с загрузкой/выгрузкой транспорта, собственного транспорта и транспортируемых.
- При пересечении сфер (`sqDist < (r1+r2)²`):
  - с иммобильным юнитом — отталкивает самолёт, скорость `spd *= 0.99`; при `allowUnitCollisionDamage` наносит обоим урон `((unit.speed - owner.speed) * 0.1)²` (`DAMAGE_COLLISION_OBJECT`);
  - с мобильным — распределяет отталкивание по массе (`part = m_owner/(m_owner+m_unit)`), скорость `0.99`, другой юнит сдвигается на `dif*(dist-totRad)*part` (если не `UsingScriptMoveType`); урон при `allowUnitCollisionDamage`.
- При `hitBuilding && IsCrashing()` — немедленная гибель (`DAMAGE_AIRCRAFT_CRASHED`).
- Мягко возвращает самолёт в границы карты (`pos.x/z < 0` или `> max`).

### Настройка Lua

`Spring.MoveCtrl.SetAirMoveTypeData(unitID, key|table[, value])`:

- bool: `collide`, `useSmoothMesh`, `loopbackAttack`.
- number: `wantedHeight`, `turnRadius`, `accRate`, `decRate`, `maxAcc` (= `accRate`), `maxDec` (= `decRate`), `maxBank`, `maxPitch`, `maxAileron`, `maxElevator`, `maxRudder`, `attackSafetyDistance`, `myGravity`.
- int: `maneuverBlockTime`.
- Общие ключи `AMoveType`: `maxSpeed`, `maxWantedSpeed`, `maneuverLeash`, `waterline`, `useWantedSpeed[0/1]`.

Обработка хранится в `CStrafeAirMoveType::SetMemberValue`; для неверного типа/ключа функция возвращает число применённых полей и пишет предупреждение.

## Пример кода

Пример synced-гаджета, проверяющего класс движения и выводящего состояние для выбранного самолёта (иллюстрация, `PARTIAL`):

```lua
-- LuaRules/Gadgets/air_probe.lua (фрагмент)
local function probe(unitID)
    local mt = Spring.GetUnitMoveTypeData(unitID)
    if not mt then return end
    Spring.Echo(("[air_probe] type=%s state=%s wantedHeight=%s")
        :format(tostring(mt.name), tostring(mt.aircraftState), tostring(mt.wantedHeight)))
end

return { probe = probe }
```

Вызовите `probe(unitID)` из отладочной команды/виджета. Для самолёта ожидается `name = "airplane"`, для ганшипа — `"gunship"`.

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример |
|---|---|---|---|---|
| `canFly` | bool | `false` | Делает юнит воздушным | `canFly = true` |
| `hoverAttack` | bool | `false` | `false` → StrafeAir; `true` → HoverAir | `hoverAttack = false` |
| `speed` | number | `0` | Максимальная скорость, эльмы/с | `speed = 300` |
| `maxAcc` / `maxDec` | number | `0.065` (fighter/bomber) / `0.5` | Ускорение/торможение, эльмы/кадр² | `maxAcc = 0.065` |
| `turnRadius` | number | `500` (бомбер `1000`) | Подсказка радиуса разворота | `turnRadius = 400` |
| `wingDrag` / `wingAngle` | number | `0.07` / `0.08` | Сопротивление и наклон крыла | `wingDrag = 0.07` |
| `maxBank` / `maxPitch` | number | `0.8` / `0.45` | Ограничения крена/тангажа | `maxBank = 0.7` |
| `maxAileron` / `maxElevator` / `maxRudder` | number | `0.015` / `0.01` / `0.004` | Скорости крена/тангажа/рыскания | `maxAileron = 0.015` |
| `myGravity` | number | `0.4` | Множитель гравитации карты | `myGravity = 0.3` |
| `crashDrag` | number | `0.005` | Drag в `CRASHING` | `crashDrag = 0.005` |
| `cruiseAltitude` | number | `0` | Начальная `wantedHeight` | `cruiseAltitude = 120` |
| `canSubmerge` | bool | `false` | Ныряние под воду (только `canFly`) | `canSubmerge = true` |
| `useSmoothMesh` | bool | `true` | Использовать сглаженную высоту | `useSmoothMesh = true` |
| `collide` | bool | `true` | Столкновения с юнитами | `collide = true` |
| `SetAirMoveTypeData(unitID, "wantedHeight", h)` | Lua | — | Runtime-изменение параметров | `SetAirMoveTypeData(id, "wantedHeight", 180)` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Самолёт стал наземным/зданием | Не задан `canFly = true` (плюс `pathType`/`speed` попали в другую ветку) | Проверьте `GetUnitMoveTypeData(id).name == "airplane"`; добавьте `canFly = true` |
| Самолёт виснет на месте вместо полёта | У юнита `hoverAttack = true` или `builder`/`transport` → `CHoverAirMoveType` | Уберите эти флаги для истребителя/бомбера |
| Не садится после `StopMoving` | `dontLand`/`autoLand` запрещают посадку | Проверьте `dontLand` (`UnitDef.DontLand()`) и `StopMoving` |
| `SetAirMoveTypeData` не действует | Юнит не `StrafeAir` (например, ганшип) | Для ганшипа используйте `SetGunshipMoveTypeData`; проверьте `name == "airplane"` |
| Самолёт не разворачивается/летит по кругу | `turnRadius`/`turnRadius * speed` ограничен `1000`, `nearGoal` переключает сторону | Увеличьте `turnRadius`/проверьте `maneuverBlockTime` после выстрелов |
| В воздухе скорость превышает `maxSpeed` | `SetMaxSpeed` лишь подбирает `invDrag` под `maxSpeed`; ускорение/гравитация/импульсы могут кратковременно превышать её | Учитывайте при балансе; ограничивайте через Lua при необходимости |
| Столкновение с землёй не убивает самолёт | В `AIRCRAFT_FLYING` `crashed` игнорируется; `CRASHING` надо выставить скриптом/`SetState` | Для аварийного падения установите состояние `CRASHING` |

## Ограничения

- Нет реальной аэродинамики/сваливания/подъёмной силы: `CStrafeAirMoveType` — набор пропорциональных эвристик. `maxBank/maxPitch` в `GetControlSurfaceAngles` используются для ограничения целевых углов, но часть блокировок осей закомментирована (`#if 0`), поэтому поведение приближённое (`VERIFIED_SOURCE`).
- `turnRadius` в коде назван «часто слишком маленьким»; `TurnRadius()` ограничивает произведение `turnRadius * speed` величиной `1000` (`VERIFIED_SOURCE`).
- Скорость самолёта не ограничена жёстко `maxSpeed`: `SetMaxSpeed` лишь подбирает `invDrag` под `accRate`, а ускорение/гравитация/импульсы могут кратковременно превышать её (`VERIFIED_SOURCE` по коду).
- При `allowAircraftToHitGround=false` отключается отскок/выравнивание по нормали при касании земли, но жёсткое ограничение высоты `Move(Up * (clamp(pos.y, groundHeight, maxHeight + wantedHeight*5) - pos.y))` всё равно не даёт уйти ниже `groundHeight`.
- `ApplyImpulse` для `AAirMoveType` всегда разрешён (`CanApplyImpulse` возвращает `true`), поэтому взрывы меняют скорость самолёта.

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Файлы:** `rts/Sim/MoveTypes/StrafeAirMoveType.cpp/.h`, `AAirMoveType.cpp/.h`, `rts/Lua/LuaSyncedMoveCtrl.cpp`, `rts/Sim/Units/UnitDef.cpp`, `rts/Sim/Misc/ModInfo.cpp`.

    **Формулы управления:** `UpdateFlying` (`StrafeAirMoveType.cpp#L808-L890`): `CheckForCollision` раз в 4 кадра, `allowUnlockYawRoll`, `TurnRadius = min(1000, turnRadius*speed)`, `forceUnlockYawRoll` на `maneuverBlockTime = 3*GAME_SPEED` кадров после выстрела. `UpdateAirPhysics` (`#L1046-L1191`): гравитация `Up * (mapGravity * myGravity)` при `midPos.y - radius > groundHeight`; тяга `thrustVector * accRate * throttle`; `spd *= invDrag`/`crashDrag`; поворот `frontdir`/`updir` через `rightdir`, `pitch`, `roll`; выравнивание `frontToSpeed`/`speedToFront`; `wingDrag`; кламп `y` в `[groundHeight, currMaxHeight + wantedHeight*5]`; отскок при `allowAircraftToHitGround` (`groundOffset`, `spd*0.95`/`spd + Up*impactSpeed`, `spd += groundNormal * impactSpeed * 1.5`); ортонормировка осей.

    **`SetMaxSpeed`:** `invDrag = 1 - (1/(maxSpeed*1.1/accRate) - wingAngle²*wingDrag)` (`#L1313-L1325`). `SetState` переходы (`#L1195-L1250`), `TakeOff` (`#L901-L940`), `Landing` (`#L943-L1041`, `#L1254-L1278`), `CRASHING` (`#L521-L529`).

    **Столкновения:** `HandleCollisions` (`#L546-L673`): `QuadField::GetUnitsExact(owner->radius + 6)`, проверка сфер, распределение импульса по массе, урон `((unit.speed - owner.speed) * 0.1)²` при `allowUnitCollisionDamage`, `hitBuilding && IsCrashing()` → гибель.

    **Lua:** `LuaSyncedMoveCtrl::SetAirMoveTypeData` (`#L838-L909`), `CStrafeAirMoveType::SetMemberValue` (`#L1381-L1420`).

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`: `rts/Sim/MoveTypes/StrafeAirMoveType.*`, `AAirMoveType.*`, `rts/Sim/Units/UnitDef.cpp`, `rts/Sim/Misc/ModInfo.cpp`, `rts/Lua/LuaSyncedMoveCtrl.cpp`. Ссылки на строки — в C++-блоке выше.

    Статус: механика и ограничения — `VERIFIED_SOURCE`; примеры — `PARTIAL`.

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L741-L778`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L741-L778)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L838-L909`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L838-L909)
    - [`rts/Sim/Misc/ModInfo.cpp#L32-L33`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L32-L33)
    - [`rts/Sim/MoveTypes/AAirMoveType.cpp#L167-L199`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.cpp#L167-L199)
    - [`rts/Sim/MoveTypes/AAirMoveType.cpp#L248-L313`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.cpp#L248-L313)
    - [`rts/Sim/MoveTypes/AAirMoveType.cpp#L55-L60`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.cpp#L55-L60)
    - [`rts/Sim/MoveTypes/AAirMoveType.cpp#L95-L118`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.cpp#L95-L118)
    - [`rts/Sim/MoveTypes/AAirMoveType.cpp#L95-L126`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.cpp#L95-L126)
    - [`rts/Sim/MoveTypes/AAirMoveType.h#L20-L28`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.h#L20-L28)
    - [`rts/Sim/MoveTypes/AAirMoveType.h#L58`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.h#L58)
    - [`rts/Sim/MoveTypes/MoveTypeFactory.cpp#L39-L50`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveTypeFactory.cpp#L39-L50)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L100-L103`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L100-L103)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1046-L1191`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1046-L1191)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1056`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1056)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1064-L1082`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1064-L1082)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1128-L1132`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1128-L1132)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1143-L1179`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1143-L1179)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1195-L1223`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1195-L1223)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1195-L1250`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1195-L1250)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1254-L1278`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1254-L1278)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1313-L1325`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1313-L1325)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1329-L1344`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1329-L1344)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1346-L1362`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1346-L1362)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1381-L1420`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1381-L1420)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L347-L370`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L347-L370)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L374-L422`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L374-L422)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L426-L541`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L426-L541)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L521-L529`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L521-L529)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L540`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L540)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L546-L673`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L546-L673)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L686-L735`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L686-L735)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L739-L804`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L739-L804)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L808-L890`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L808-L890)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L846`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L846)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L901-L940`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L901-L940)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L943-L1041`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L943-L1041)
    - [`rts/Sim/Units/UnitDef.cpp#L518-L569`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L518-L569)
    - [`rts/Sim/Units/UnitDef.cpp#L640-L646`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L640-L646)
    - [`rts/Sim/Units/UnitDef.h#L74-L80`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L74-L80)

## Связанные материалы

- [index.md](index.md) — выбор MoveType и общие параметры движения.
- [hover.md](hover.md) — ганшипы и витолёты (`CHoverAirMoveType`).
- [movetypes.md](movetypes.md) — предикаты и жизненный цикл MoveType.
- [physics/falling-and-gravity.md](../physics/falling-and-gravity.md) — гравитация авиации.
- [script-move.md](script-move.md) — `Spring.MoveCtrl` и `CScriptMoveType`.

## Следующий шаг

[Ганшипы и витолёты (`CHoverAirMoveType`) →](hover.md)
