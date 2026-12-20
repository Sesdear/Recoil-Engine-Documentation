# Перехват и щиты (со стороны снаряда)

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectile.cpp`, `rts/Sim/Misc/InterceptHandler.cpp`, `rts/Sim/Projectiles/ProjectileHandler.cpp`, `rts/Sim/Weapons/PlasmaRepulser.cpp`, `rts/Game/Game.cpp`, `rts/Lua/LuaHandleSynced.cpp`).

Страница рассматривает перехват и щиты с точки зрения летящего снаряда: когда он может быть целью перехвата, как перехватчик его находит, что происходит при столкновении со щитом. Полная логика параметров оружия и щитов — в [weapons/interceptors-and-shields.md](../weapons/interceptors-and-shields.md).

## Кто может быть перехвачен

- `CWeaponProjectile::CanBeInterceptedBy(const WeaponDef* wd) const` = `(weaponDef->targetable & wd->interceptor) != 0`.
- `WeaponDef::targetable` — битовая маска типов перехватчиков; **по умолчанию `0`**, то есть без явного `targetable` снаряд вообще не может быть целью перехвата.
- `defInterceptType` вычисляется в `WeaponDef.cpp` (`Cannon`/`EmgCannon` → 1, `LaserCannon`/`BeamLaser` → 2, `MissileLauncher`/`StarburstLauncher` → 4, `AircraftBomb` → 8, `Flame` → 16, `TorpedoLauncher` → 32, `LightningCannon` → 64, `Rifle` → 128, `Melee` → 256, остальные → 0) и используется как значение по умолчанию для `interceptedByShieldType`, но **не** для `targetable`.
- `WeaponDef::interceptor` (по умолчанию `0`) — битовая маска типов снарядов, которые перехватывает оружие; при ненулевом `interceptor` оружие становится перехватчиком (`noAutoTarget=true`, `CWeapon::Init` регистрирует его в `interceptHandler`).
- Описание тега `targetable` предупреждает, что instant-hitting оружие (`BeamLaser`, `LightningCannon`, `Rifle`) не может быть целью перехвата; при этом `CanBeInterceptedBy` проверяет только битовую маску, а `CWeaponProjectile::UpdateInterception` поддерживает hitscan-перехватчики отдельной проверкой по отрезку (`collisionSize`). На практике `targetable=0` у большинства типов по умолчанию исключает перехват; явно задавайте биты только для совместимых снарядов.
- `CWeaponProjectile` в конструкторе при `weaponDef->targetable != 0` вызывает `interceptHandler.AddInterceptTarget(this, targetPos)`. `AddInterceptTarget` добавляет снаряд в `interceptables`, регистрирует death-зависимость и немедленно вызывает `interceptHandler.Update(true)`.
- Если `target` снаряда-перехватчика — `CWeaponProjectile*`, то в его конструкторе:
  - `po->SetBeingIntercepted(po->IsBeingIntercepted() || weaponDef->interceptSolo)` — при `interceptSolo=true` цель помечается как уже перехватываемая;
  - добавляется зависимость `DEPENDENCE_INTERCEPTTARGET` (при смерти цели `CWeaponProjectile::DependentDied` обнуляет `target`).
- `WeaponDef::interceptSolo` (по умолчанию `true`) не даёт другим перехватчикам наводиться на уже помеченный `IsBeingIntercepted()` снаряд; при `false` несколько перехватчиков могут целиться в один снаряд.

## Как работает `CInterceptHandler::Update`

`InterceptHandler.cpp`; вызывается из `Game::SimFrame` каждый кадр (`interceptHandler.Update(false)`), но внутри сразу выходит, если `(frameNum % UNIT_SLOWUPDATE_RATE) != 0 && !forced` (то есть фактически раз в `UNIT_SLOWUPDATE_RATE` кадров; принудительно `Update(true)` вызывается из `AddInterceptTarget`). Для каждой пары (перехватчик `w`, перехватываемый снаряд `p`):

- пропуск, если `!p->CanBeInterceptedBy(wDef)`, если `wDef->interceptSolo && p->IsBeingIntercepted()`, если `w->HasIncomingProjectile(p->id)`, если `p` принадлежит альянсу владельца перехватчика;
- вызывается `eventHandler.AllowWeaponInterceptTarget(wOwner, w, p)` (Lua `AllowWeaponInterceptTarget(interceptorUnitID, interceptorWeaponNum, targetProjectileID) -> allowed`; только если `WeaponDef` перехватчика отслеживается через `Script.SetWatchAllowTarget`/`Script.SetWatchWeapon`; по умолчанию `true`);
- проверяются 4 геометрических условия (`coverageRange` — радиус в элмо):
  1. `p->GetTargetPos()` в круге `coverageRange` от `w->aimFromPos` (2D);
  2. текущая `p->pos` в круге;
  3. прогнозируемая точка падения `p->pos + p->dir * impactDist` в круге (с дополнительной проверкой совпадения направлений `dot >= 0.999`);
  4. минимальное расстояние от `w->aimFromPos` до отрезка траектории `p` в пределах круга.
- При совпадении `w->AddDeathDependence(p, DEPENDENCE_INTERCEPT)` и `w->AddIncomingProjectile(p->id)`. В `CWeapon::UpdateInterceptTarget` перехватчик выбирает ближайший подходящий снаряд к `aimFromPos` (`minInterceptTargetDistSq`); `currentTarget` получает `SWeaponTarget(newTarget)` типа `Target_Intercept`. При `interceptSolo` и появлении `HaveDeniedInterceptTarget()` (`currentTarget.intercept->IsBeingIntercepted()`) цель сбрасывается.

## Поведение снаряда-перехватчика

- `CWeapon::GetProjectileParams` для `Target_Intercept` передаёт `params.target = currentTarget.intercept` (`CWeaponProjectile*`).
- `CWeaponProjectile::UpdateInterception()` каждый кадр:
  - выходит, если `target == nullptr` или `dynamic_cast<CWeaponProjectile*>(target) == nullptr`;
  - если `owner() == nullptr` (владелец погиб), обновляет `targetPos = po->pos + po->speed`; при живом владельце `targetPos` задаётся обычным наведением/лаунчером;
  - `GetWeapon(po)` берёт `po->owner()->weapons[po->weaponNum]`, если владелец и индекс валидны, иначе `nullptr`;
  - для hitscan-перехватчика проверяет `ClosestPointOnLine(startPos, targetPos, po->pos).SqDistance(po->pos) < Square(weaponDef->collisionSize)`;
  - для не-hitscan — `pos.SqDistance(po->pos) < Square(damages->damageAreaOfEffect)` (для перехватчика это радиус из `DynDamageArray`, то есть половина `areaOfEffect` из `WeaponDef`);
  - при сближении вызывает `po->Collision(weapon)` (если `GetWeapon(po)` не null), иначе `po->Collision()`, и затем собственный `Collision()` (взрыв/удаление перехватчика).
- Какие классы переопределяют `ShieldRepulse`: `CLaserProjectile` возвращает `1` при зеркальном отражении скорости относительно нормали от центра щита (`speed - 2*rdir*dot(rdir,speed)`); `CExplosiveProjectile`, `CFlameProjectile`, `CEmgProjectile`, `CMissileProjectile`, `CStarburstProjectile` возвращают `2` при успешном изменении скорости/направления и `0` иначе; при `luaMoveCtrl=true` все переопределения возвращают `0`. Базовое/непереопределённое поведение — `0`.

## Щиты: столкновение снаряда с `CPlasmaRepulser`

- `CProjectileHandler::CheckShieldCollisions`: пропускает, если `!p->checkCol` или `!p->weapon`; читает `wp->GetWeaponDef()->interceptedByShieldType` (0 — выход). Для каждого `CPlasmaRepulser` из выборки `QuadField` с `CanIntercept(interceptType, projAllyTeam)` (проверяет `shieldInterceptType & interceptType`, `smartShield` и `IsActive()`) выполняет `DetectHit` со сферой щита (`repulser->owner`, `&repulser->collisionVolume`, сдвиг начала отрезка на `GetDeltaDist()` для движущегося щита). Если `cq.InsideHit() && repulser->IgnoreInteriorHit(wpro)` (`exteriorShield && !IsRepulsing(p)`) — пропуск; иначе `repulser->IncomingProjectile(wpro, cq.GetHitPos())`; если вернул `true` — функция выходит (поглощение с `p->Collision(this)`). Для репульсора возврат всегда `false`: отражённый снаряд остаётся в симуляции с изменённой скоростью.
- `CPlasmaRepulser::IncomingProjectile`:
  1. `eventHandler.ShieldPreDamaged(p, this, owner, weaponDef->shieldRepulser, nullptr, nullptr, p->pos, hitPos)` — если вернул `true`, движок считает столкновение обработанным (`return false`; снаряд не уничтожается/не отражается движком).
  2. `shieldDamage = damageArray.Get(weaponDef->shieldArmorType)`, где `damageArray = p->damages->GetDynamicDamages(p->GetStartPos(), p->pos)`; `shieldArmorType` — индекс брони (по умолчанию `"default"`).
  3. Если `curPower < shieldDamage` или у команды владельца нет ресурсов `shieldResourceUse` (`HaveResources`) — `return false` (снаряд летит дальше).
  4. `SetRechargeDelay(shieldRechargeDelay, false)` (поле `shieldRechargeDelay` хранится в кадрах, входной тег `rechargeDelay` в секундах × `GAME_SPEED`).
  5. Если `shieldRepulser=true`: `code = p->ShieldRepulse(weaponMuzzlePos, shieldForce, shieldMaxSpeed)`:
     - `0` — `return false` без эффектов;
     - `1` — `owner->UseResources(shieldResourceUse)` один раз, `curPower -= shieldDamage * (shieldPower != 0.0f)`;
     - иначе (`2`) — `owner->UseResources(shieldResourceUse / GAME_SPEED)`, `curPower -= (shieldDamage / GAME_SPEED) * (shieldPower != 0.0f)`.
     Уникальное добавление `p` в `repulsedProjectiles` (через `VectorInsertUnique`) добавляет death-зависимость `DEPENDENCE_REPULSED`; при `visibleShieldRepulse` создаётся `CRepulseGfx`; при `visibleShieldHitFrames > 0` выставляется `hitFrameCount`; `return false`.
  6. Если `shieldRepulser=false` (поглотитель): при успешном `owner->UseResources(shieldResourceUse)` уменьшается `curPower` (если `shieldPower != 0`; `curPower = min(shieldPower, curPower)`), вызывается `p->Collision(this)` (немедленный взрыв/удаление снаряда) и возвращается `true`; иначе `return false`.
- `CPlasmaRepulser::IncomingBeam` (вызывается для `BeamLaser`/`LightningCannon`): `ShieldPreDamaged(nullptr, this, owner, shieldRepulser, emitter, emitter->owner, startPos, hitPos)`; если `true` — `return false`; `shieldDamage = GetDynamicDamages(startPos, weaponMuzzlePos).Get(shieldArmorType)`; если `curPower < shieldDamage` или нет `HaveResources(shieldResourceUse)` — `return false`; иначе `curPower -= shieldDamage * damageMultiplier * (shieldPower > 0)` и `return true` (луч обрезается/отражается в `CBeamLaser::FireInternal`). В отличие от `IncomingProjectile` этот метод не вызывает `SetRechargeDelay` и не тратит ресурсы (только проверяет `HaveResources`).
- `CPlasmaRepulser::Init`: `radius = shieldRadius`, `sqRadius = radius²`, `curPower = mix(10 000 000, shieldStartingPower, shieldPower != 0)`; сферический `collisionVolume`, регистрация в `QuadField` (`MovedRepulser`), коллекция сегментов щита.
- `CPlasmaRepulser::Update`: `rechargeDelay -= (rechargeDelay > 0)`, `hitFrameCount -= (hitFrameCount > 0)`; при `IsActive() && curPower < shieldPower && rechargeDelay <= 0` регенерирует `curPower += (shieldPowerRegen * INV_GAME_SPEED) * owner->UseResources(shieldPowerRegenCost * INV_GAME_SPEED)`; при движении обновляет `QuadField`. `IsActive()` = `isEnabled && !owner->IsStunned() && !owner->beingBuilt`. `SlowUpdate` вызывает `owner->script->AimShieldWeapon(this)` (Lua `AimShield(weaponNum)`).

## Lua-хуки и API

- `AllowWeaponInterceptTarget(interceptorUnitID, interceptorWeaponNum, targetProjectileID) -> allowed` — synced call-in, вызывается только для отслеживаемых `WeaponDef` перехватчика; возврат `false` запрещает перехват конкретного снаряда.
- `ShieldPreDamaged(projectileID, projectileOwnerID, shieldWeaponNum, shieldCarrierID, bounceProjectile, beamEmitterWeaponNum?, beamEmitterUnitID?, startX, startY, startZ, hitX, hitY, hitZ) -> handle` — synced call-in; `shieldWeaponNum` 1-based; для лучей `projectileID = -1`, `projectileOwnerID = -1`, а `beamEmitterWeaponNum`/`beamEmitterUnitID` заданы; `bounceProjectile` = `shieldRepulser`; возврат `true` означает, что гаджет обработал столкновение и движок не трогает снаряд/луч.
- `Spring.GetUnitShieldState(unitID, weaponNum?)` → `isEnabled` (число 0/1), `currentPower` (число); `Spring.SetUnitShieldState(unitID, weaponID?, enabled?, power?)`: если 2-й аргумент — число и передано больше 2 аргументов, он трактуется как 1-based номер оружия; boolean включает/выключает щит, число задаёт `curPower`; `Spring.SetUnitShieldRechargeDelay(unitID, weaponID?, seconds?)` (`nil` эмулирует обычное попадание; подробнее — [custom-logic.md](../weapons/custom-logic.md)).
- `Spring.GetProjectileIsIntercepted(projectileID)` → `targeted` (`IsBeingIntercepted`); `Spring.SetProjectileIsIntercepted(projectileID, bool)` — принудительно ставит/снимает флаг `BeingIntercepted` (влияет на `interceptSolo` и `TestTarget`).
- `Spring.SetProjectileTarget` — перенацелить перехватчик/снаряд; `Spring.SetProjectileMoveControl` — ручное управление; `Spring.SetProjectileCollision(projectileID)` — принудительный `Collision()` (взрыв/удаление).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Перехватчик не видит снаряд | `targetable = 0` у снаряда или не пересекаются биты `targetable & interceptor` | Сверить маску; пример: `interceptor = 4` и `targetable = 4` |
| Снаряд можно перехватить, но перехватчик не наводится | `coverage = 0` или снаряд вне радиуса; для `interceptSolo=true` снаряд уже занят другим | Задать `coverage`; проверить `IsBeingIntercepted`/`GetProjectileIsIntercepted` |
| Щит не поглощает снаряд | `interceptedByShieldType` не пересекается с `shield.interceptType` или щит неактивен | Проверить биты и `GetUnitShieldState`; `IsActive` требует `!IsStunned && !beingBuilt` |
| Щит отражает снаряд, но тот не меняет направление | `ShieldRepulse` вернул `0` или включён `luaMoveCtrl` | Для `LaserCannon` — зеркальное отражение (код 1); для остальных нужна реализация в классе; при `luaMoveCtrl` отражение отключено |
| `ShieldPreDamaged` не вызывается | Неверное имя или функция не synced | Проверить, что функция объявлена как `gadget:ShieldPreDamaged` в synced-гаджете |
| `AllowWeaponInterceptTarget` не вызывается | `WeaponDef` перехватчика не под watch | Вызвать `Script.SetWatchAllowTarget(id, true)` или `Script.SetWatchWeapon(id, true)` |
| После `SetProjectileIsIntercepted(id, true)` снаряд не перехватывают | Флаг влияет только на `interceptSolo`/`TestTarget`, но не на `targetable & interceptor` | Проверить маску; флаг не заменяет `targetable` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `CWeaponProjectile` ctor (`WeaponProjectile.cpp#L49-L187`): при `targetable != 0` вызывает `interceptHandler.AddInterceptTarget(this, targetPos)`; для `target`-снаряда — `DEPENDENCE_INTERCEPTTARGET` и `po->SetBeingIntercepted(po->IsBeingIntercepted() || weaponDef->interceptSolo)`.
    - `CWeaponProjectile::UpdateInterception` (`WeaponProjectile.cpp#L300-L347`): `GetWeapon(po)` → `po->owner()->weapons[po->weaponNum]`; hitscan-проверка `ClosestPointOnLine(...).SqDistance(...) < Square(collisionSize)`; не-hitscan `pos.SqDistance(po->pos) < Square(damages->damageAreaOfEffect)`; `po->Collision(weapon)`/`po->Collision()` и собственный `Collision()`.
    - `CInterceptHandler::Update` (`InterceptHandler.cpp#L33-L122`): выход при `(frameNum % UNIT_SLOWUPDATE_RATE) != 0 && !forced`; `AllowWeaponInterceptTarget`; 4 геометрических условия; `AddDeathDependence(p, DEPENDENCE_INTERCEPT)`, `AddIncomingProjectile`; `CWeapon::UpdateInterceptTarget` (`minInterceptTargetDistSq`); `interceptSolo`/`HaveDeniedInterceptTarget`.
    - `CPlasmaRepulser::Init` (`PlasmaRepulser.cpp#L107`), `Update`, `IncomingProjectile` (`#L191-L278`), `IncomingBeam` (`#L280-L302`).
    - `CProjectileHandler::CheckShieldCollisions` (`ProjectileHandler.cpp#L515-L568`): `CanIntercept`, `DetectHit` с `GetDeltaDist()`, `IgnoreInteriorHit`, `IncomingProjectile`.
    - `Game::SimFrame` вызывает `interceptHandler.Update(false)` каждый кадр (`Game.cpp#L1854`).
    - `CSyncedLuaHandle::AllowWeaponInterceptTarget` проверяет `watchAllowTargetDefs[interceptorWeapon->weaponDef->id]`; `ShieldPreDamaged` watch-флага не требует, аргументы: для снаряда 13 аргументов (ID/владелец/номер щита/носитель/bounce/nil/nil/start/hit), для луча — `-1,-1` и emitter-поля.

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectile.cpp#L49-L432`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectile.cpp#L49)
    - [`rts/Sim/Misc/InterceptHandler.cpp#L33-L160`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/InterceptHandler.cpp#L33)
    - [`rts/Sim/Projectiles/ProjectileHandler.cpp#L515-L568`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L515)
    - [`rts/Sim/Weapons/PlasmaRepulser.cpp#L107-L302`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/PlasmaRepulser.cpp#L107)
    - [`rts/Lua/LuaHandleSynced.cpp#L1640-L1735`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1640)
    - Статус: `VERIFIED_SOURCE`.

## Связанные материалы

- [Оружие: перехватчики и щиты](../weapons/interceptors-and-shields.md)
- [Снаряды: как WeaponDef определяет снаряд](index.md) · [Жизненный цикл снаряда](lifecycle.md) · [Пользовательские снаряды](custom-projectiles.md)
- [Классы снарядов](projectile-classes.md) · [Урон и броня](../weapons/damage-and-armor.md)

## Следующий шаг

Изучите, как создавать и изменять снаряды из Lua, — переходите к [Пользовательским снарядам](custom-projectiles.md).
