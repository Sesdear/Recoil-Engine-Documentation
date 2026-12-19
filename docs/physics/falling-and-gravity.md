# Падение и гравитация

Страница объясняет, как в Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) работают гравитация, падение юнитов, фич и авиации, сброс с транспорта и полёт после импульса. Сначала — практические примеры из Lua и проверка, затем — подробная карта гравитации по типам объектов и внутреннее устройство.

## Что это такое

Гравитация в Recoil Engine всегда направлена вниз по мировой оси `-Y` и задаётся картой (`mapinfo.gravity`, по умолчанию `130` эльмов/с²), но каждый тип объекта использует её по-своему:

- **снаряды** интегрируют `mygravity` каждый кадр;
- **наземные юниты** в обычном движении гравитацию не применяют (modrule `allowGroundUnitGravity=false`), но используют её при skid/полёте от импульса и при контролируемом сбросе;
- **авиация** применяет `myGravity` как множитель гравитации карты (или удерживает высоту через `wantedHeight`);
- **фичи** падают под действием гравитации карты и drag, в воде тонут или плавают (`floating`);
- **`CScriptMoveType`** (`Spring.MoveCtrl`) интегрирует скорость, гравитацию (`gravityFactor`), ветер и drag.

## Зачем это нужно

- **Сброс десанта с транспорта** — юнит переходит в `FALLING`, снижается с `fallSpeed` и приземляется с вызовом скрипта `Landed()`.
- **Взрыв подбрасывает юнит** — импульс переводит юнит в `SKIDDING`/`FLYING`; дальше работают гравитация карты, drag и урон от столкновения при `allowUnitCollisionDamage`.
- **Самолёт и ганшип** — `myGravity` влияет на снижение самолёта без тяги; ганшип удерживает `wantedHeight`.
- **Падающие фичи** — обломки/камни без `upright`/`floating` падают на землю.

## Практическая реализация

### Пример 1. Управляемый сброс/полёт юнита через `MoveCtrl`

```lua
local unitID = Spring.GetSelectedUnits()[1]
if unitID then
    Spring.MoveCtrl.Enable(unitID)
    Spring.MoveCtrl.SetExtrapolate(unitID, true)  -- интегрировать скорость/гравитацию/ветер/drag
    Spring.MoveCtrl.SetGravity(unitID, 1.0)       -- 1.0 = обычная гравитация карты
    Spring.MoveCtrl.SetDrag(unitID, 0.02)         -- velVec *= (1 - drag) каждый кадр
    Spring.MoveCtrl.SetVelocity(unitID, 2, 8, 0)  -- эльмы/кадр
    Spring.MoveCtrl.SetTrackGround(unitID, true)
    Spring.MoveCtrl.SetGroundOffset(unitID, 0)
    Spring.MoveCtrl.SetCollideStop(unitID, true)  -- при касании земли остановиться и вызвать MoveCtrlNotify
end
```

Статус примера `PARTIAL` (иллюстрация API, не запускался в движке в рамках документации).

Проверка: после запуска код подбрасывает выбранный юнит вверх, затем он падает. `Spring.GetUnitPosition(unitID)` покажет рост и снижение `y`, `Spring.GetUnitVelocity(unitID)` — вертикальную скорость (требует LOS на юнит). При касании земли сработает call-in `MoveCtrlNotify(unitID, unitDefID, unitTeam, data)` с `data = 1` (`HitGround`); если вернуть `true`, движок отключит `MoveCtrl` и вернёт обычный `MoveType`.

### Пример 2. Импульс от взрыва/толчок

```lua
local unitID = Spring.GetSelectedUnits()[1]
if unitID then
    Spring.AddUnitImpulse(unitID, 0, 6, 0) -- вверх; величина делится на массу
end
```

На земле `ApplyImpulse` проецирует импульс на нормаль земли (убирает компоненту «в землю»), поэтому вертикальный толчок подбросит юнит только если `moveType->CanApplyImpulse` разрешит и импульс даст положительную проекцию на нормаль > 0.2 (юнит перейдёт в `SKIDDING`/`FLYING`).

### Пример 3. Гравитация карты и снаряда

`mapinfo.gravity` задаётся в эльмах/с² в `mapinfo.lua`:

```lua
local mapinfo = {
    -- ...
    gravity = 130, -- эльмы/с², положительное значение
}
return mapinfo
```

`Game.gravity` в Lua read-only и возвращает `-130` (эльмы/с²). Для отдельного снаряда используйте `Spring.SetProjectileGravity(projID, g)` (эльмы/кадр², отрицательное — вниз), для оружия — `WeaponDef.myGravity` (0 — гравитация карты), для юнита в `MoveCtrl` — `SetGravity(unitID, factor)`.

## Карта гравитации по типам объектов

| Объект/режим | Где применяется | Формула/параметр | Статус |
|---|---|---|---|
| Снаряды (база) | `CProjectile::Update` | `speed += Up * mygravity; pos += speed`; `mygravity` = `mapInfo->map.gravity` (отрицательное, эльмы/кадр²) по умолчанию | `VERIFIED_SOURCE` |
| `Cannon` | `CCannon::Init` | `gravity = mix(mapGravity, -weaponDef->myGravity, myGravity != 0)` | `VERIFIED_SOURCE` |
| `Missile` | после истечения TTL | `speed = speed*0.98 + Up*mygravity` | `VERIFIED_SOURCE` |
| `Starburst` | после исчерпания топлива | `SetDirectionAndSpeed((dir+Up*mygravity).Normalize(), speed.w - mygravity)` | `VERIFIED_SOURCE` |
| `Torpedo` | вне воды или после TTL | `speed += Up*mygravity` / `speed*0.98 + Up*mygravity` | `VERIFIED_SOURCE` |
| `FireBall` (DGun/Flame) | `CFireBallProjectile::Update` | `speed.y += mygravity * weaponDef->gravityAffected * (1 - luaMoveCtrl)` | `VERIFIED_SOURCE` |
| Фичи | `CFeature::UpdateVelocity` | вне воды: `speed += Up*mapGravity + drag`; в воде: вертикальная скорость `+ Up*mapGravity*(1-floating)` (постоянное погружение, если не `floating`) | `VERIFIED_SOURCE` |
| `GroundMoveType` (обычный) | `CalcSpeedVectorExclGravity`/`InclGravity` | При `modInfo.allowGroundUnitGravity=false` (по умолчанию) гравитация в обычном движении не применяется; при `true` `myGravity = mix(-abs(unitDef->myGravity), mapGravity, unitDef->myGravity==0)` | `VERIFIED_SOURCE` |
| `GroundMoveType` (skid/полёт от удара) | `UpdateSkid` | Всегда гравитация карты: при полёте `speed += Up*mapGravity`; на земле при скольжении учитывается наклон и `mapGravity` | `VERIFIED_SOURCE` |
| `GroundMoveType` (контролируемый сброс/парашют) | `UpdateControlledDrop` | `acc = Up * min(mapGravity * owner->fallSpeed, 0)` + drag; по достижении земли сбрасывается `FALLING` | `VERIFIED_SOURCE` |
| `StrafeAirMoveType` | `UpdateFlying` | Гравитация `Up * (mapGravity * myGravity)`, пока нижняя точка выше земли; `myGravity = fabs(unitDef->myGravity)` (дефолт `UnitDef` 0.4) | `VERIFIED_SOURCE` |
| `HoverAirMoveType` | `UpdateLanding`/`UpdateFlying` | В воздухе гравитация не моделируется напрямую (высота удерживается `wantedHeight`); при посадке/падении — состояние aircraft | `VERIFIED_SOURCE` |
| `AAirMoveType::UpdateLanded` | `AAirMoveType` | Если поверхность ниже, `speed.y += mapGravity` (или `= mapGravity` под водой), drag + Move на поверхность | `VERIFIED_SOURCE` |
| `CScriptMoveType` | `Update` при `extrapolate` | `gravVec = Up * mapGravity * gravityFactor`; `velVec += gravVec; velVec *= (1-drag)`; `owner->Move(gravVec+velVec + wind + relVel)` | `VERIFIED_SOURCE` |

## Гравитация карты и её переопределения

- `mapInfo->map.gravity = -max(0.001, gravity) / GAME_SPEED²` (эльмы/кадр²), где `gravity` — положительное значение из `mapinfo.lua` (по умолчанию `130` эльмов/с²) или `modInfo.forcedMapGravityStrength`.
- `Game.gravity` в Lua возвращает `-mapInfo->map.gravity * 900` — значение в эльмах/с².
- **Нет** `Spring.SetGravity` (глобальной/карты) в `2026.11.11` (`UNSUPPORTED`; проверка по `inventory/lua-api.json` и `LuaSyncedCtrl.cpp`).
- Направление «вниз» — мировая ось `-Y`; локальной гравитации планет/центров тяжести нет. Ветер (`envResHandler.GetCurrentWindVec()`) влияет на `CScriptMoveType` при `windFactor != 0`; `Spring.SetWind(min,max)` меняет силу ветра.

### Сброс юнита с транспорта (`CUnit::Drop` и `FALLING`)

- При сбросе (`Drop(parentPos, parentDir, parent)`) юнит получает `fallSpeed = (unitDef->unitFallSpeed > 0) ? unitDef->unitFallSpeed : parent->unitDef->fallSpeed`, горизонтальную скорость сохраняет (`speed * XZVector`), ставится под транспортом, выставляется бит `PSTATE_BIT_FALLING`, вызывается скрипт `Falling()` (парашют).
- В `CGroundMoveType::UpdatePreCollisions`: если `owner->IsFalling()`, вызывается `UpdateControlledDrop()`; в `Update()` при `IsFalling()` ранний выход — обычное движение/коллизии пропускаются.
- `UpdateControlledDrop`: ускорение вниз = `mapGravity * fallSpeed` (умножение отрицательной гравитации на `fallSpeed`, по умолчанию `0.2`), drag с `groundFrictionCoefficient * 10`; при достижении земли снимается `FALLING` и вызывается `script->Landed()`.
- Значения по умолчанию: `UnitDef::fallSpeed = 0.2f`, `unitFallSpeed = 0`. Lua: поля `UnitDefs[unitDefID].fallSpeed`/`unitFallSpeed` доступны только для чтения; `MoveCtrl` не меняет `fallSpeed`.

### Skid (занос/скольжение после импульса) и урон от столкновений

- Грунтовый юнит переходит в skid, когда угол между скоростью и направлением превышает порог `sqSkidSpeedMult` (по умолчанию `0.95`; `SetGroundMoveTypeData("sqSkidSpeedMult")`).
- `UpdateSkid`:
  - применяет drag (`GetDragAccelerationVec` с плотностями воздуха/воды и коэффициентами `UnitDef`);
  - если юнит «летит» (`PSTATE_BIT_FLYING`), при касании земли наносит урон от удара при `allowUnitCollisionDamage` и скорости > `minCollisionSpeed`, иначе продолжает падение с `mapGravity`;
  - на земле — трение/уклон: на склоне добавляет компоненту гравитации вдоль нормали (`Up*mapGravity - normal*(normal·Up*mapGravity)`), иначе экспоненциальное затухание скорости (`speedReduction = 0.35`), поворот вокруг оси;
  - при столкновении с юнитами/фичами в `CheckCollisionSkid` считает импульс и (при `allowUnitCollisionDamage`) урон: для не-иммобильных тел скорость сближения делится пополам (намеренно не упругий и не полностью неупругий удар), импульсы распределяются по относительным массам; для статичных — отражает скорость с коэффициентом `1.8`; фичи получают урон всегда (без проверки `allowUnitCollisionDamage` для collidee).
- Modrules движения (`gamedata/modrules.lua`, секция `movement`): `allowGroundUnitGravity` (false), `allowUnitCollisionDamage` (false), `allowUnitCollisionOverlap` (true), `allowPushingEnemyUnits` (false), `allowCrushingAlliedUnits` (false), `allowSepAxisCollisionTest` (false), `maxCollisionPushMultiplier` (inf), `groundUnitCollisionAvoidanceUpdateRate` (3), `unitQuadPositionUpdateRate` (3).

### Падение фич

- Фичи с `upright=false`/`floating=false` падают под действием гравитации карты и drag; в воде вертикальная скорость не накапливается (если `floating=true`, вертикальная гравитация умножается на `(1-floating)`; если `false` — тонет с постоянной скоростью вниз). При достижении земли вертикальная скорость корректируется, чтобы не провалиться.
- `Spring.SetFeatureMoveCtrl(featureID, true, vx,vy,vz, ax,ay,az)` — прямое управление: скорость меняется на `accVector` каждый кадр и позиция обновляется без гравитации/масок; `Spring.SetFeatureMoveCtrl(featureID, false, velocityMask..., impulseMask..., movementMask...)` — возвращает физику с масками осей (0 — заблокировать).

### Управление гравитацией в `CScriptMoveType` (`MoveCtrl`)

- `gravityFactor` — множитель к `mapInfo->map.gravity`; по умолчанию `0` (гравитации нет).
- `extrapolate` по умолчанию `true`; если выключить — блок `Move`/`velVec` в `Update` не выполняется, но `trackGround`/`trackLimits` продолжают работать.
- `drag` — линейное затухание `velVec *= (1 - drag)`, не квадратичное; `windFactor` добавляет ветер без затухания.
- `SetLimits` задаёт AABB `mins/maxs`; при `SetTrackLimits(true)` выход за границу вызывает `MoveCtrlNotify(..., data = 2)` (`HitLimit`); `SetLimitsStop` останавливает у границы.

## Описание параметров

| Параметр | Где | Тип | По умолчанию | Назначение | Пример |
|---|---|---|---|---|---|
| `gravity` | `mapinfo.lua` | number | `130.0` | Гравитация карты, эльмы/с² (положительное) | `gravity = 130` |
| `system.forcedMapGravityStrength` | modrules | number | не задан | Принудительная гравитация карты, эльмы/с² | `forcedMapGravityStrength = 98` |
| `UnitDef.myGravity` | `UnitDef` | float | `0.4` | Множитель/значение гравитации юнита (у ground — только при `allowGroundUnitGravity=true`) | `myGravity = 0.4` |
| `UnitDef.fallSpeed` | `UnitDef` | float | `0.2` | Множитель гравитации при контролируемом сбросе | `fallSpeed = 0.2` |
| `UnitDef.unitFallSpeed` | `UnitDef` | float | `0` | Личный `fallSpeed` юнита (0 — брать у транспорта) | `unitFallSpeed = 0.5` |
| `sqSkidSpeedMult` | `SetGroundMoveTypeData` | number | `0.95` | Порог перехода в skid | `sqSkidSpeedMult = 0.7` |
| `movement.allowGroundUnitGravity` | modrules | bool | `false` | Включает гравитацию в обычном движении ground-юнитов | `allowGroundUnitGravity = true` |
| `movement.allowUnitCollisionDamage` | modrules | bool | `false` | Разрешает урон от столкновений/skid | `allowUnitCollisionDamage = true` |
| `MoveCtrl.SetGravity(unitID, factor)` | Lua | number | `0.0` | Множитель гравитации карты для `CScriptMoveType` | `SetGravity(id, 1.0)` |
| `MoveCtrl.SetDrag(unitID, drag)` | Lua | number | `0.0` | Линейное затухание `velVec *= (1-drag)` за кадр | `SetDrag(id, 0.02)` |
| `SetFeatureMoveCtrl(featureID, true, vx,vy,vz, ax,ay,az)` | Lua | numbers | — | Скорость и постоянное ускорение фичи каждый кадр | `SetFeatureMoveCtrl(fid, true, 0,0,0, 0,-0.01,0)` |
| `Spring.SetProjectileGravity(projID, g)` | Lua | number | `mygravity` | Гравитация снаряда, эльмы/кадр² | `SetProjectileGravity(pid, -0.05)` |
| `Spring.SetWind(min,max)` | Lua | numbers | — | Сила ветра (влияет на `MoveCtrl` с `windFactor`) | `SetWind(0, 20)` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `Spring.SetGravity` не существует | Глобальной функции нет в API | Используйте `MoveCtrl.SetGravity`, `MapInfo.gravity`/modrule, `WeaponDef.myGravity`, `SetProjectileGravity` |
| `myGravity` у наземного юнита не действует | `allowGroundUnitGravity` по умолчанию `false`; гравитация в обычном движении не применяется | Включите modrule или используйте `MoveCtrl`; помните, что `UpdateSkid`/`UpdateControlledDrop` всегда используют гравитацию карты |
| `SetGravity(unitID, 1.0)` не влияет на юнит | Вызван без `MoveCtrl.Enable`/`SetExtrapolate(true)`; `gravityFactor` по умолчанию 0 | Включите `MoveCtrl`, `SetExtrapolate(unitID, true)` и затем `SetGravity` |
| Юнит не падает при сбросе с транспорта | `fallSpeed`/`unitFallSpeed` не влияют на обычное движение; нужен `FALLING` (команда сброса/транспорт) | Используйте штатный сброс или `MoveCtrl`; `fallSpeed` — только для контролируемого сброса |
| `SetUnitPhysics`/`SetUnitVelocity` не удерживают скорость | Обычный `MoveType` перезаписывает состояние на следующем кадре | Для устойчивого управления используйте `MoveCtrl` или `Set*MoveTypeData` |
| `MoveCtrl.SetCollideStop` не сталкивает с юнитами | Это `groundStop` для `trackGround`, а не коллизии с объектами | `CScriptMoveType` не проверяет столкновения с юнитами/террейном, кроме `trackGround`/`trackLimits`; проверяйте коллизии в Lua |
| `SetTrackGround` не держит над водой/waterline | `trackGround` использует `CGround::GetHeightReal` (дно), а не воду | Учитывайте `-waterline`/`0` вручную или используйте обычный `MoveType` |
| `SetLimits` не останавливает юнит | Не включён `SetTrackLimits(true)` или `SetLimitsStop(true)` | Включите оба флага; при `trackLimits` приходит `MoveCtrlNotify(..., 2)` |
| Фича в воде тонет слишком быстро/не плавает | `floating=true` умножает вертикальную гравитацию на `(1-floating)`; при `false` — постоянное погружение | Настройте `floating`/`upright` или используйте `SetFeatureMoveCtrl` |

## Ограничения

- Нет столкновения с землёй как физического контакта (отскок/деформация): `GroundMoveType`/`ScriptMoveType` просто прижимают юнит к поверхности или останавливают по условию; урон от удара — отдельная эвристика.
- `allowGroundUnitGravity` по умолчанию `false`, поэтому `myGravity` ground-юнитов не влияет на обычное движение без включения modrule (`PARTIAL` — неочевидное поведение).
- Нет плавучести/архимедовой силы: фича в воде либо тонет с постоянной вертикальной скоростью, либо плавает (`floating=true`); юниты используют `waterline` и `MoveDef`-класс, а не расчёт выталкивающей силы.
- Гравитация только вдоль `-Y`; нет притяжения к объектам/точкам.
- `Spring.SetUnitPhysics` не переключает MoveType: обычный `CGroundMoveType`/`AAirMoveType` в следующем кадре пересчитает скорость/позицию; для полного контроля нужен `MoveCtrl`.

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    - `CWorldObject` хранит `pos` (низ объекта) и `speed` (`float4`, xyz — эльмы/кадр, w — модуль). `CSolidObject::UpdatePhysicalState` определяет `ONGROUND/INWATER/UNDERWATER/UNDERGROUND/INAIR/INVOID` по позиции, воде `y=0` и радиусу.
    - `CProjectile::Update`: `speed += Up * mygravity; pos += speed;` (`Projectile.cpp#L149-L157`).
    - `CFeature::UpdateVelocity` (`Feature.cpp#L560-L648`): вне воды `speed += Up*mapGravity + drag`; в воде вертикальная скорость `+= Up*mapGravity*(1-floating)`, ограничение при касании земли.
    - `CGroundMoveType::CalcSpeedVectorExclGravity`/`InclGravity` (`GroundMoveType.cpp#L388-L469`), `UpdateSkid` (`#L1511-L1627`), `UpdateControlledDrop` (`#L1653-L1681`): поведение гравитации и drag; `UpdateControlledDrop` использует `acc = Up * min(mapGravity * owner->fallSpeed, 0)` и drag `groundFrictionCoefficient * 10`.
    - `CUnit::Drop` (`Unit.cpp#L643-L658`) выставляет `PSTATE_BIT_FALLING` и `fallSpeed`; `CGroundMoveType::Update` пропускает обычное движение при `IsFalling()`.
    - `CStrafeAirMoveType::UpdateAirPhysics` (`StrafeAirMoveType.cpp#L1046-L1191`): `spd += Up * (mapGravity * myGravity)` при нижней точке выше земли; `AAirMoveType::UpdateLanded` (`AAirMoveType.cpp#L167-L199`); `CHoverAirMoveType` удерживает `wantedHeight` и обрабатывает землю в `UpdateAirPhysics`.
    - `CScriptMoveType::Update` (`ScriptMoveType.cpp#L98-L163`): `gravVec = Up * mapGravity * gravityFactor`, `velVec += gravVec`, `velVec *= (1-drag)`, движение суммой `gravVec + velVec + wind + relVel`, затем `trackGround`/`CheckLimits`/`trackSlope`.
    - `CBasicMapDamage` не участвует; физика фич и `SetFeatureMoveCtrl` — `Feature.cpp#L598-L648`, `LuaSyncedCtrl.cpp#L5046-L5118`.
    - Ограничения: отсутствие rigid body/buoyancy, гравитация только вниз, `MoveCtrl` не делает коллизий с юнитами/террейном, кроме `trackGround`/`trackLimits`.

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [Projectile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/Projectile.cpp#L78-L157), [Cannon.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Cannon.cpp#L32-L38), [MissileProjectile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/MissileProjectile.cpp#L231-L243), [StarburstProjectile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/StarburstProjectile.cpp#L254-L256), [TorpedoProjectile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/TorpedoProjectile.cpp#L113-L150), [FireBallProjectile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/FireBallProjectile.cpp#L102-L109) — гравитация снарядов.
    - [Feature.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.cpp#L560-L648) — падение фич и `SetFeatureMoveCtrl`.
    - [GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L388-L439), [GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1511-L1803) — гравитация, skid, контролируемый сброс, урон столкновений.
    - [Unit.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L643-L658), [UnitDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L549-L550) — `Drop` и `fallSpeed`.
    - [StrafeAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1046-L1191), [HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L752-L880), [AAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/AAirMoveType.cpp#L167-L199) — авиация.
    - [ScriptMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L98-L193), [ScriptMoveType.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.h#L31-L77), [LuaSyncedMoveCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L543-L673) — `MoveCtrl` и `SetGravity`.
    - [ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L32-L46), [ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L204-L237) — modrules и гравитация.
    - [MapInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L101-L103), [LuaConstGame.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L115-L116), [LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1179-L1188) — `gravity`, `Game.gravity`, `SetWind`.

    Статус: факты и формулы — `VERIFIED_SOURCE`; Lua-примеры — `PARTIAL` (не запускались в движке в рамках документации).

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Lua/LuaSyncedCtrl.cpp#L5046-L5118`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L5046-L5118)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L543-L557`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L543-L557)
    - [`rts/Lua/LuaSyncedMoveCtrl.cpp#L594-L673`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedMoveCtrl.cpp#L594-L673)
    - [`rts/Sim/Features/Feature.cpp#L560-L596`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.cpp#L560-L596)
    - [`rts/Sim/Features/Feature.cpp#L577-L583`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.cpp#L577-L583)
    - [`rts/Sim/Features/Feature.cpp#L598-L648`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.cpp#L598-L648)
    - [`rts/Sim/Misc/ModInfo.cpp#L204-L205`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L204-L205)
    - [`rts/Sim/Misc/ModInfo.cpp#L221-L237`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L221-L237)
    - [`rts/Sim/Misc/ModInfo.cpp#L232`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L232)
    - [`rts/Sim/Misc/ModInfo.cpp#L32-L44`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L32-L44)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L1511-L1627`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1511-L1627)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L1511-L1651`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1511-L1651)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L1653-L1681`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1653-L1681)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L1683-L1803`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1683-L1803)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L1702-L1803`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1702-L1803)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L526-L527`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L526-L527)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L674-L678`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L674-L678)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L710-L711`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L710-L711)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L724-L739`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L724-L739)
    - [`rts/Sim/MoveTypes/GroundMoveType.h#L155-L157`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.h#L155-L157)
    - [`rts/Sim/MoveTypes/GroundMoveType.h#L252`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.h#L252)
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp#L752-L800`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L752-L800)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L324-L346`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L324-L346)
    - [`rts/Sim/MoveTypes/ScriptMoveType.cpp#L104-L124`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L104-L124)
    - [`rts/Sim/MoveTypes/ScriptMoveType.cpp#L107-L117`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L107-L117)
    - [`rts/Sim/MoveTypes/ScriptMoveType.cpp#L166-L193`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L166-L193)
    - [`rts/Sim/MoveTypes/ScriptMoveType.cpp#L98-L124`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L98-L124)
    - [`rts/Sim/MoveTypes/ScriptMoveType.cpp#L98-L163`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.cpp#L98-L163)
    - [`rts/Sim/MoveTypes/ScriptMoveType.h#L31-L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.h#L31-L35)
    - [`rts/Sim/MoveTypes/ScriptMoveType.h#L69-L77`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.h#L69-L77)
    - [`rts/Sim/MoveTypes/ScriptMoveType.h#L75`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/ScriptMoveType.h#L75)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1084-L1086`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L1084-L1086)
    - [`rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L393`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/StrafeAirMoveType.cpp#L393)
    - [`rts/Sim/Projectiles/Projectile.cpp#L149-L157`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/Projectile.cpp#L149-L157)
    - [`rts/Sim/Projectiles/Projectile.cpp#L78-L105`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/Projectile.cpp#L78-L105)
    - [`rts/Sim/Units/UnitDef.h#L344-L348`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L344-L348)

## Связанные материалы

- [projectile-ballistics.md](projectile-ballistics.md) — баллистика `Cannon`, ракеты, торпеды, Starburst, лазеры, бомбы.
- [limitations.md](limitations.md) — чего нет (rigid body, ragdoll, buoyancy) и что делать вместо этого.
- [../movement/script-move.md](../movement/script-move.md) — полный API `Spring.MoveCtrl`.
- [../movement/ground.md](../movement/ground.md) — скорость, skid, столкновения и вода наземных юнитов.
- [../maps/terrain-deformation.md](../maps/terrain-deformation.md) — кратеры и деформация.

## Следующий шаг

[Баллистика снарядов →](projectile-ballistics.md)
