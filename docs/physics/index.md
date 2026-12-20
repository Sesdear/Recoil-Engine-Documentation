# Физика и движение в Recoil Engine

Сначала решите, что именно вы наблюдаете: обычное движение по приказу, падение или отталкивание. Эти ситуации проверяются по-разному. Для теста возьмите один юнит на ровной карте и меняйте по одному параметру.

В этом разделе описана «физическая» модель Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): гравитация и падение, баллистика снарядов, импульсы от взрывов и прямое управление из Lua. Вы узнаете, почему в движке нет rigid-body физики, как собрать работающий пример юнита и снаряда, как проверить результат в игре и какие ограничения учитывать.

## Что это такое

В Recoil Engine **нет универсального физического движка** (rigid body, ragdoll, constraints solver). Вместо него работает набор специализированных симуляций:

| Область | Модель | Где реализовано |
|---|---|---|
| Юниты | Кинематические MoveType-контроллеры (`GroundMoveType`, `AAirMoveType` и наследники, `StaticMoveType`, `ScriptMoveType`) с ускорением, торможением, поворотом и гравитацией по типу движения | `rts/Sim/MoveTypes/*` |
| Снаряды | Простое интегрирование Эйлера: `speed += gravity; pos += speed` + собственные апдейты типа снаряда (наведение, ускорение, TTL) | `rts/Sim/Projectiles/Projectile.cpp` |
| Фичи | Падение с гравитацией и drag, трение о землю, движение по воде, `MoveCtrl` | `rts/Sim/Features/Feature.cpp` |
| Столкновения | 4 примитива `CollisionVolume`, луч/отрезок `CCollisionHandler`, 2D-блокировка/`QuadField` | `rts/Sim/Misc/CollisionHandler.cpp` |
| Импульсы | Взрыв/удар добавляет вектор к скорости (`ApplyImpulse`), на земле — проекция на нормаль; масса влияет на деление импульса | `rts/Sim/Units/Unit.cpp` |
| Вода/воздух | Постоянные плотности `atmosphere.fluidDensity` / `water.fluidDensity`; drag упрощённый (сфера эквивалентного радиуса по массе) | `rts/Sim/Objects/SolidObject.cpp` |

Следствия: нет твёрдых тел с вращением при ударе, нет суставов/верёвок/тканей, нет столкновений произвольных мешей, нет buoyancy-модели (есть лишь жёстко заданная скорость/плавучесть и `floating` у фич). Всё, что выходит за эти рамки, требует Lua-логики или изменений C++.

## Зачем это нужно

В RTS физика отвечает за узнаваемые механики:

- **Артиллерия** — снаряд `Cannon` летит по баллистической траектории: гравитация карты или `myGravity` оружия, расчёт угла для высокой/низкой траектории.
- **Ракеты и торпеды** — разгон, наведение, падение после топлива; `submissile` у торпеды позволяет выйти из воды.
- **Взрывы** — наносят урон в радиусе и отбрасывают юниты (`ApplyImpulse`), причём импульс делится на массу.
- **Сброс с транспорта** — юнит переходит в `FALLING` и опускается с `fallSpeed` под действием гравитации карты.
- **Самолёты и ганшипы** — эвристические контроллеры с `myGravity`, `wantedHeight` и упрощённым drag.

## Как это работает

### Гравитация: источники и масштаб

1. В `mapinfo.lua` поле `gravity` задаётся в **эльмах/с²** (положительное число, по умолчанию `130.0`). Внутри движок хранит его как `-gravity / GAME_SPEED²` (эльмы/кадр²), где `GAME_SPEED = 30`.
2. Modrule `system.forcedMapGravityStrength` (`gamedata/modrules.lua`, эльмы/с²) может принудительно переопределить гравитацию карты.
3. `Game.gravity` в Lua — read-only, возвращает значение в эльмах/с² (`-mapInfo->map.gravity * GAME_SPEED²`).
4. **Глобальной функции `Spring.SetGravity` нет** (`UNSUPPORTED`). Доступные пути:
   - отдельный юнит в `ScriptMoveType`: `Spring.MoveCtrl.SetGravity(unitID, factor)` — множитель к гравитации карты (работает при `extrapolate=true`);
   - снаряд: `Spring.SetProjectileGravity(projID, g)` — напрямую переопределяет `mygravity` в эльмах/кадр²;
   - оружие: `WeaponDef.myGravity` (0 — использовать гравитацию карты);
   - карта: `mapinfo.gravity` или modrule `system.forcedMapGravityStrength`.

### Базовые уравнения и состояние

- `CWorldObject` хранит `pos` (низ объекта) и `speed` (`float4`: xyz — эльмы/кадр, w — модуль скорости).
- Дискретное время: 1 кадр = 1/30 с (`GAME_SPEED = 30`). Ускорения и гравитация в коде — в эльмах/кадр², скорости — в эльмах/кадр.
- `CSolidObject::UpdatePhysicalState` определяет `ONGROUND/INWATER/UNDERWATER/UNDERGROUND/INAIR/INVOID` по позиции, воде `y=0` и радиусу.
- Drag `GetDragAccelerationVec(atmoDensity, waterDensity, dragCoeff, frictionCoeff)`:
  - при скорости < 0.5 эльма/с возвращает полную остановку;
  - оценивает радиус как сферу из массы при плотности материала 8000 кг/м³, площадь сечения `πr²`;
  - квадратичный drag по воздуху/воде + трение по земле; `dragScales` — маски `(x,y,z)` для воздуха/воды/земли.
- `UnitDef` задаёт коэффициенты `atmosphericDragCoefficient` (1.0), `groundFrictionCoefficient` (0.01), `rollingResistanceCoefficient` (0.05), `mass`, `minCollisionSpeed` (1.0), `slideTolerance` (0.0 — отключено).

### Типы движения (`MoveType`)

| Класс | Когда назначается | Кратко |
|---|---|---|
| `CGroundMoveType` | `IsGroundUnit()` (`pathType != -1 && !canFly`) — танки, боты, корабли, ховеры (по `MoveDef.speedModClass`) | Следует по пути, ускорение/торможение/поворот, skid, падение, столкновения/толкание, terrain speed mod; см. [movement/ground.md](../movement/ground.md) |
| `CStrafeAirMoveType` | `IsStrafingAirUnit()`: самолёты (`!builder && !transport && !hoverAttack`) | Аэродинамичная модель с креном/тангажом, `turnRadius`, `myGravity`; см. [movement/air.md](../movement/air.md) |
| `CHoverAirMoveType` | `IsHoveringAirUnit()`: builders/transports/`hoverAttack` | Ганшип/витолёт: зависание, взлёт/посадка, `wantedHeight`, `airStrafe`; см. [movement/hover.md](../movement/hover.md) |
| `CStaticMoveType` | иммобильные юниты (`IsImmobileUnit()`, без `canFly` и `speed<=0`) | Держит юнит на земле/воде, поддерживает транспорт; см. [movement/movetypes.md](../movement/movetypes.md) |
| `CScriptMoveType` | при `Spring.MoveCtrl.Enable(unitID)` | Полный Lua-контроль позиции/скорости/ускорения; см. [movement/script-move.md](../movement/script-move.md) |

### Импульсы и урон

- При `CUnit::DoDamage(..., impulse, ...)` вызывается `UnitPreDamaged` (Lua может отменить/изменить `impulseMult`), затем `script->WorldHitByWeapon` и `ApplyImpulse((impulse * impulseMult) / mass)`.
- `CUnit::ApplyImpulse`: если юнит в транспорте — передаёт импульс транспорту с пересчётом по массе; на земле проецирует импульс на нормаль земли (убирает компоненту «в землю»); если `moveType->CanApplyImpulse(modImpulse)` разрешает — добавляет к скорости (`speed += impulse`).
- `Spring.AddUnitImpulse(unitID, x, y, z)` ограничивает компоненты диапазоном `[-MAX_EXPLOSION_IMPULSE, +MAX_EXPLOSION_IMPULSE]` (`1e4`) и вызывает `ApplyImpulse`.
- Взрывы: `param.impulseBoost/impulseFactor` влияют на импульс, `expSpeed` — скорость распространения урона; при расстоянии `< expSpeed * DIRECT_EXPLOSION_DAMAGE_SPEED_SCALE` урон применяется сразу, иначе откладывается по кольцевому буферу кадров.
- `Spring.SetUnitMass` / `SetFeatureMass` меняют массу (кламп к `MINIMUM_MASS..MAXIMUM_MASS`).

## Практическая реализация

Соберём два типовых элемента: снаряд с переопределённой гравитацией и юнит, который получает импульс от взрыва/скрипта.

### Шаг 1. Баллистический снаряд

Создайте (или отредактируйте) `weapons/my_howitzer.lua` и добавьте оружие юниту в `units/my_tank.lua`:

```lua
-- weapons/my_howitzer.lua
return {
    my_howitzer = {
        name = "My Howitzer",
        weaponType = "Cannon",
        weaponVelocity = 420,
        range = 700,
        reloadtime = 3.0,
        areaOfEffect = 64,
        damage = { default = 180 },
        myGravity = 0.02, -- эльмы/кадр²; 0 = гравитация карты
        highTrajectory = 0,
        soundStart = "sounds/weapons/my_howitzer_fire.ogg",
    },
}
```

```lua
-- units/my_tank.lua (фрагмент)
local unitDef = {
    -- ...
    weapons = {
        { name = "my_howitzer", maindir = { 0, 0, 1 }, maxangledif = 180 },
    },
}
```

`myGravity` у `Cannon` переопределяет гравитацию карты с самого старта: в коде `gravity = mix(mapGravity, -myGravity, myGravity != 0)`. Знак в теге положительный, внутри он превращается в отрицательное ускорение вниз. Для ракеты `myGravity` влияет только после истечения `flighttime`/топлива.

### Шаг 2. Импульс юниту

Добавьте в synced-гаджет обработчик, который при создании снаряда или по команде толкает выбранный юнит. Для ручной проверки проще вызвать функцию из Lua-консоли/отладочного гаджета:

```lua
-- Толкнуть выбранный юнит вверх и немного вбок (эльмы/кадр)
local unitID = Spring.GetSelectedUnits()[1]
if unitID then
    Spring.AddUnitImpulse(unitID, 4, 6, 0)
end
```

Для взрыва с импульсом используйте `WeaponDef`: `impulseFactor`, `impulseBoost`, `craterMult`, `craterBoost` (кратер создаётся при `damageGround`, `!impactOnly`, `craterAOE > altitude`, `craterMult > 0`; подробнее — [maps/terrain-deformation.md](../maps/terrain-deformation.md#взрывы-и-кратеры)).

### Шаг 3. Проверьте результат в игре

1. Запустите локальную игру с вашим модом, включите `/cheat` и создайте юнит: `/give my_tank`.
2. Проверьте гравитацию карты: `Spring.Echo("gravity", Game.gravity)` (ожидается `-130` для карты по умолчанию, если не переопределено).
3. Сравните выстрелы при `myGravity = 0` (гравитация карты: `130 / 30² ≈ 0.1444` эльма/кадр²) и `myGravity = 0.02`: во втором случае притяжение слабее, поэтому траектория более пологая и дальняя. Для более крутой дуги задайте `myGravity` больше ~`0.144` (например, `0.3`).
4. Для проверки импульса выберите юнит и вызовите `Spring.AddUnitImpulse(unitID, 4, 6, 0)`. Юнит подпрыгнет/сдвинется; на земле вертикальная составляющая импульса проецируется на нормаль земли, а скорость изменится на `импульс / масса`.
5. Для отладки снарядов можно перехватить их создание в `Gadget:ProjectileCreated(projID)` и прочитать `Spring.GetProjectileGravity(projID)`; так проверяется, что оружие действительно применило ожидаемую гравитацию.

> Примеры `PARTIAL`: конфигурации собраны по `WeaponDef`/`UnitDef`-тегам и коду, но не запускались в движке в рамках документации. Подставьте свои модели, звуки и реальные имена файлов.

### Прямое управление «физикой» из Lua

| Функция | Что делает | Ограничения |
|---|---|---|
| `Spring.SetUnitPhysics(unitID, posX,posY,posZ, velX,velY,velZ, rotX,rotY,rotZ[, dragX,dragY,dragZ])` | Устанавливает позицию (`ForcedMove`), скорость, ориентацию (Euler PYR), `dragScales` (кламп 0..1) | Не меняет MoveType; обычный MoveType на следующем апдейте может перезаписать скорость/позицию |
| `Spring.SetFeaturePhysics(...)` | То же для фичи | У фичи есть собственная физика (drag + gravity) |
| `Spring.SetUnitVelocity(unitID, vx,vy,vz)` | Задаёт скорость (компоненты клампятся к `±MAX_UNIT_SPEED = 1000`) | MoveType может перезаписать; для полного контроля используйте `MoveCtrl`/`SetGroundMoveTypeData` |
| `Spring.SetUnitPosition`, `SetUnitRotation`, `SetUnitDirection`, `SetUnitHeadingAndUpDir` | Позиция/ориентация | Позиция 2D ставится на ground/water; см. [movement/script-move.md](../movement/script-move.md) |
| `Spring.MoveCtrl.Enable(unitID)` + `SetPhysics/SetPosition/SetVelocity/SetGravity/SetWindFactor/SetDrag/SetExtrapolate/SetLimits` | Полный scripted-контроль: `CScriptMoveType` сам интегрирует скорость, гравитацию, ветер, drag, ограничения | Работает только пока включён MoveCtrl; см. [movement/script-move.md](../movement/script-move.md) |
| `Spring.SetProjectilePosition/Velocity/MoveControl/Gravity` | Прямое управление снарядом | `SetProjectileMoveControl` доступен только weapon/piece-снарядам; позицию/скорость можно менять и без него, но движок продолжит интегрировать |

## Пример кода

Полный синхронизированный гаджет для контроля гравитации снарядов по `customParams` оружия (иллюстрация, `PARTIAL`):

```lua
-- LuaRules/Gadgets/projectile_gravity.lua
local gadget = gadget or {}
local touched = {}

function gadget:ProjectileCreated(projID)
    local defID = Spring.GetProjectileDefID(projID)
    if not defID or defID < 0 then return end
    local wd = WeaponDefs[defID]
    if not wd then return end
    -- Если у оружия задан множитель гравитации в customParams.gravityScale,
    -- умножаем на него базовую гравитацию снаряда.
    local scale = tonumber(wd.customparams and wd.customparams.gravityscale or "")
    if not scale then return end
    local g = Spring.GetProjectileGravity(projID)
    if g == nil then return end
    Spring.SetProjectileGravity(projID, g * scale)
    touched[projID] = true
end

function gadget:ProjectileDestroyed(projID)
    touched[projID] = nil
end

return gadget
```

Здесь `ProjectileCreated`/`ProjectileDestroyed` — synced call-in'ы, а `GetProjectileGravity`/`SetProjectileGravity` — synced API. Если оружию не задан `gravityscale`, гаджет ничего не меняет. Проверка: создайте снаряд этим оружием и сравните время полёта/дальность при `gravityscale = 1.0` и `0.5`.

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `mapinfo.gravity` | number | `130.0` эльмов/с² | Гравитация карты (положительное значение), хранится как `-gravity / 900` | `gravity = 130.0` |
| `system.forcedMapGravityStrength` | modrule number | не задан | Принудительно переопределяет гравитацию карты (эльмы/с²) | `system = { forcedMapGravityStrength = 98 }` |
| `UnitDef.myGravity` | float | `0.4` (наземные/авиация) | Множитель/значение гравитации для юнита; у ground-юнитов влияет только при `movement.allowGroundUnitGravity=true` | `myGravity = 0.6` |
| `UnitDef.mass` | float | из `UnitDefDefaults` | Масса: делитель импульса и основа для drag | `mass = 900` |
| `WeaponDef.myGravity` | float | `0` | Переопределение гравитации карты для оружия, эльмы/кадр² (0 — карта); в `Cannon` применяется сразу, у ракет — после топлива | `myGravity = 0.02` |
| `WeaponDef.highTrajectory` | int | `2` | `0` — низкая траектория, `1` — высокая, `2` — переключатель для игрока (`Cannon`) | `highTrajectory = 1` |
| `WeaponDef.gravityAffected` | bool | `false` | Включает гравитацию для `DGun`/fireball | `gravityAffected = true` |
| `WeaponDef.impulseFactor` | float | — | Множитель импульса взрыва | `impulseFactor = 0.8` |
| `WeaponDef.impulseBoost` | float | `0` | Добавка к импульсу взрыва | `impulseBoost = 10` |
| `MoveCtrl.SetGravity(unitID, factor)` | number | `0.0` | Множитель гравитации карты для `CScriptMoveType` при `extrapolate=true` | `SetGravity(unitID, 1.0)` |
| `Spring.SetProjectileGravity(projID, g)` | number | `mygravity` снаряда | Прямая установка `mygravity` в эльмах/кадр² | `SetProjectileGravity(projID, -0.05)` |
| `Spring.AddUnitImpulse(unitID, x,y,z)` | float3 | — | Импульс к скорости (делится на массу в `ApplyImpulse`), кламп `±1e4` | `AddUnitImpulse(id, 4, 6, 0)` |

> В doc-аннотации `Spring.AddUnitImpulse` указан необязательный пятый аргумент `decayRate`, но в pinned commit код его не читает — передавайте только `unitID, x, y, z`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `Spring.SetGravity` падает с ошибкой «attempt to call field» | Глобальной функции нет в API | Используйте `MoveCtrl.SetGravity`, `SetProjectileGravity`, `WeaponDef.myGravity` или `mapinfo.gravity` |
| `UnitDef.myGravity` у наземного юнита «не работает» | Modrule `movement.allowGroundUnitGravity` по умолчанию `false`, гравитация в обычном движении не применяется | Включите modrule или управляйте через `MoveCtrl.SetGravity`; помните, что `UpdateSkid`/`UpdateControlledDrop` всегда используют гравитацию карты |
| Снаряд летит не по ожидаемой дуге | `myGravity` и `gravityAffected` перепутаны; у ракет `myGravity` действует только после топлива | Для `Cannon` задайте `myGravity`; для ракеты проверьте `flighttime`/`ttl`; сверьте `GetProjectileGravity` |
| Скорость/позиция из `SetUnitPhysics`/`SetUnitVelocity` сбрасывается | Обычный MoveType перезаписывает их на следующем кадре | Используйте `Spring.MoveCtrl.Enable` + `SetExtrapolate`/`SetVelocity/SetPosition` или Lua-настройки MoveType |
| Взрыв не отбрасывает юнит | `CanApplyImpulse` у MoveType отклонил импульс, юнит в транспорте, или импульс мал относительно массы | Проверьте `mass`, `pushResistant`, `allowUnitCollisionDamage`; для ручного толчка используйте `AddUnitImpulse` с учётом деления на массу |
| Кратер не появляется | `impactOnly`, `damageGround=false`, `craterMult=0`, `craterAOE <= altitude` или карта `notDeformable` | Проверьте теги оружия и `Game.mapDamage`; см. [maps/terrain-deformation.md](../maps/terrain-deformation.md) |
| Снаряд на огромной скорости «проходит сквозь» цель | Интегрирование Эйлера без подшагов; коллизия проверяется по отрезку, но на сверхскорости возможны артефакты | Снизьте `weaponVelocity`, увеличьте `collisionSize` или проверяйте траекторию в Lua |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Снаряд (`CProjectile`):** поля `pos`, `speed` (`float4`, `.w` — модуль), `dir`, `mygravity`, `ttl`, `radius`, `weaponDef`, `target`/`targetPos`. Базовый шаг при `luaMoveCtrl == false`:

    ```cpp
    speed += UpVector * mygravity; // эльмы/кадр^2
    pos   += speed;                // эльмы/кадр
    ```

    `mygravity` по умолчанию равен `mapInfo->map.gravity`. `ProjectileParams` (`pos, end, speed, spread, error, target, owner, weaponDef, ttl, gravity, tracking, maxRange, upTime, ...`) передаются фабрикой `WeaponProjectileFactory`. Тип снаряда задаёт `WeaponDef::projectileType` (`base, beamlaser, emg, explosive, fireball, flame, largebeamlaser, laser, lightning, missile, starburst, torpedo`).

    **Типы оружия и гравитация:**

    - `Cannon`: `CCannon::gravity = mix(mapGravity, -myGravity, myGravity != 0)`; баллистический расчёт `CalcWantedDir` через квадратное уравнение и выбор корня `highTrajectory ? -1 : +1`; TTL прогнозируется по времени падения.
    - `MissileLauncher`: `params.gravity = -weaponDef->myGravity`; до исчерпания `ttl` — ускорение и наведение, после — `speed = speed*0.98 + Up*mygravity` (или `selfExplode`).
    - `TorpedoLauncher`: под водой — ускорение/наведение; вне воды (если не `submissile`) — только гравитация; после TTL — падение.
    - `StarburstLauncher`: 3 стадии (подъём, поворот к цели, финальное наведение), после топлива — `SetDirectionAndSpeed((dir + Up*mygravity).Normalize(), speed.w - mygravity)`.
    - `AircraftBomb`: наследует скорость самолёта, гравитация карты/`myGravity`, предсказывает время падения (`GetPredictedImpactTime`).
    - `LaserCannon`: постоянная скорость, `duration`, `laserHardStop`; `BeamLaser`/`LightningCannon` — hitscan через `TraceRay`; `Flame`, `Melee`, `DGun`/`EmgCannon`/`Rifle` (deprecated), `Shield` (`CPlasmaRepulser`) — без баллистики.

    **Гравитация юнитов и фич по MoveType:**

    - `GroundMoveType`: `modInfo.allowGroundUnitGravity` (по умолчанию `false`) решает, применяется ли `myGravity = mix(-abs(UnitDef.myGravity), mapGravity, UnitDef.myGravity == 0)`; `UpdateSkid` всегда использует гравитацию карты; `UpdateControlledDrop` — `acc = Up * min(mapGravity * owner->fallSpeed, 0)`.
    - `StrafeAirMoveType`: `spd += Up * (mapGravity * myGravity)` (`myGravity = fabs(UnitDef.myGravity)`), пока нижняя точка выше земли.
    - `HoverAirMoveType`: высота удерживается контроллером `wantedHeight`; при `allowAircraftToHitGround` есть жёсткое/мягкое избегание земли.
    - `AAirMoveType::UpdateLanded`: если поверхность ниже, `speed.y += mapGravity` (или `= mapGravity` под водой), drag и прижатие к поверхности.
    - `CScriptMoveType`: `gravVec = Up * mapGravity * gravityFactor; velVec += gravVec; velVec *= (1 - drag); owner->Move(gravVec + velVec + wind + relVel)`.
    - `CFeature::UpdateVelocity`: вне воды `speed += Up*mapGravity + drag`; в воде вертикальная скорость `+ Up*mapGravity*(1-floating)`.

    **Сброс с транспорта:** `CUnit::Drop` ставит `fallSpeed = (unitDef->unitFallSpeed > 0) ? unitDef->unitFallSpeed : parent->unitDef->fallSpeed` (default `fallSpeed = 0.2`, `unitFallSpeed = 0`), выставляет `PSTATE_BIT_FALLING`, вызывает скрипт `Falling()`. `CGroundMoveType` при `IsFalling()` вызывает `UpdateControlledDrop` и пропускает обычное движение/коллизии.

    **Drag:** `CSolidObject::GetDragAccelerationVec` при скорости < 0.5 эльма/с останавливает объект, оценивает радиус сферы из массы при плотности 8000 кг/м³, считает квадратичный drag + трение; порог и коэффициенты берутся из `UnitDef` и `ModInfo`.

    **Ограничения:** нет rigid body/угловых моментов/деформации; `ApplyImpulse` на земле проецируется на нормаль; у `ScriptMoveType` нет коллизий с юнитами/террейном, кроме `trackGround`/`trackLimits`; в воздухе `GMTDefaultPathController::GetDeltaSpeed` обнуляет разгон/торможение; снаряды без подшагов.

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [MapInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L101-L103), [ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L204-L205), [LuaConstGame.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L115-L116) — гравитация карты и `Game.gravity`.
    - [LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L543-L557), [ScriptMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L98-L124) — `MoveCtrl.SetGravity` и интегратор.
    - [LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L5911-L5926) — `SetProjectileGravity`.
    - [WeaponDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L120), [Cannon.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Cannon.cpp#L32-L38) — `myGravity`.
    - [Projectile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/Projectile.cpp#L78-L157), [Projectile.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/Projectile.h#L80-L150) — интегрирование и поля снаряда.
    - [MoveTypeFactory.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveTypeFactory.cpp#L23-L60) — выбор MoveType.
    - [Unit.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L643-L658) (`Drop`), [Unit.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1400-L1427) (`DoDamage`), [Unit.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1475-L1492) (`ApplyImpulse`).
    - [LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4514-L4536) (`AddUnitImpulse`), [GlobalConstants.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L134-L143).
    - [SolidObject.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.cpp#L108-L153), [SolidObject.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.cpp#L335-L395) — физические состояния и drag.
    - [Feature.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.cpp#L560-L648) — физика фич.
    - [GameHelper.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L120-L173) — взрывы и `expSpeed`.

    Статус: факты о классах, формулах и значениях по умолчанию — `VERIFIED_SOURCE`; примеры конфигурации и Lua-фрагменты — `PARTIAL` (не запускались в движке в рамках документации).

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Lua/LuaSyncedCtrl.cpp#L4137-L4157`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4137-L4157)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L4159-L4168`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4159-L4168)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L5623-L5688`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L5623-L5688)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L786-L817`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L786-L817)
    - [`rts/Sim/Misc/CollisionHandler.cpp#L26-L74`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L26-L74)
    - [`rts/Sim/Misc/GlobalConstants.h#L134-L137`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L134-L137)
    - [`rts/Sim/Misc/GlobalConstants.h#L139-L143`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L139-L143)
    - [`rts/Sim/Misc/GlobalConstants.h#L48-L53`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L48-L53)
    - [`rts/Sim/Misc/ModInfo.h#L240-L241`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.h#L240-L241)
    - [`rts/Sim/Objects/SolidObject.cpp#L216-L221`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.cpp#L216-L221)
    - [`rts/Sim/Objects/SolidObject.cpp#L335-L374`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.cpp#L335-L374)
    - [`rts/Sim/Objects/SolidObject.h#L135`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.h#L135)
    - [`rts/Sim/Objects/SolidObject.h#L249`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.h#L249)
    - [`rts/Sim/Objects/WorldObject.h#L43-L55`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/WorldObject.h#L43-L55)
    - [`rts/Sim/Objects/WorldObject.h#L86-L91`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/WorldObject.h#L86-L91)
    - [`rts/Sim/Projectiles/Projectile.cpp#L149-L157`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/Projectile.cpp#L149-L157)
    - [`rts/Sim/Units/UnitDef.cpp#L433-L438`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L433-L438)

## Связанные материалы

- [falling-and-gravity.md](falling-and-gravity.md) — падение, гравитация юнитов/фич/авиации, контролируемый сброс, collision damage.
- [projectile-ballistics.md](projectile-ballistics.md) — баллистика `Cannon`, ракеты, торпеды, Starburst, лазеры, бомбы.
- [limitations.md](limitations.md) — чего нет (rigid body, ragdoll, buoyancy) и что делать вместо этого.
- [movement/index.md](../movement/index.md) — MoveType и параметры движения.
- [collision/index.md](../collision/index.md) — объёмы и обнаружение столкновений.
- [maps/terrain-deformation.md](../maps/terrain-deformation.md#взрывы-и-кратеры) — кратеры и деформация рельефа от взрывов.

## Следующий шаг

[Перейти к разделу «Движение юнитов» →](../movement/index.md)

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Коллизии и объёмы столкновений](../collision/index.md){ .md-button }

[Далее: Движение →](../movement/index.md){ .md-button .md-button--primary .lesson-next }

</div>
