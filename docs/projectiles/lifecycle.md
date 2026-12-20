# Жизненный цикл снаряда

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`rts/Sim/Projectiles/Projectile.cpp`, `ProjectileHandler.cpp`, `WeaponProjectiles/WeaponProjectile.cpp`, `WeaponProjectiles/WeaponProjectileFactory.cpp`, `Lua/LuaHandle.cpp`, `Lua/LuaSyncedCtrl.cpp`, `Lua/LuaSyncedRead.cpp`).

Страница описывает путь снаряда от создания до удаления: где он регистрируется, как обновляется в synced/unsynced потоке, как происходят коллизии и какие функции Lua позволяют читать и менять его состояние.

## Создание

1. **Оружейный снаряд:** `CWeapon::Fire` → `CWeapon::FireImpl` → `WeaponProjectileFactory::LoadProjectile(params)` → конструктор конкретного класса (`CExplosiveProjectile`, `CLaserProjectile`, ...) → `CWeaponProjectile` ctor → `CProjectile` ctor → `CProjectile::Init(owner, offset)`.
   - Если `weaponDef->IsHitScanWeapon()` (`BeamLaser`, `LargeBeamLaser`, `LightningCannon`), `CWeaponProjectile` выставляет `hitscan=true`, `checkCol=false`, `useAirLos=true`, `SetPosition(startPos)`, `SetVelocityAndSpeed(targetPos - startPos)`, `SetRadiusAndHeight(distance, 0)`. В `CProjectile` ctor и `Init` позиция/скорость hitscan-снаряда не перезаписываются.
   - Для остальных снарядов `CProjectile` ctor задаёт `preFrameTra`, радиус `1.7`; `CProjectile::Init` при `!hitscan` делает `SetPosition(pos + offset)` и `SetVelocityAndSpeed(speed)`. `CExpGenSpawnable::Init` сохраняет `createFrame` и пересчитывает `rotParams`.
   - `CWeaponProjectile` задаёт `weaponDef`, `target`, `targetPos = params.end`, `ttl = params.ttl`, `startPos = params.pos`, `animParams1..4`; из `WeaponDef`/оружия владельца берутся `myrange`, `collisionFlags`, `alwaysVisible`, `ignoreWater = waterweapon`, `validTextures[1..4]`, `castShadow`, `model` (`params.model`, иначе `weaponDef->LoadModel()`), а `damages` наследует `DynDamageArray` оружия владельца, если валидны `ownerID` и `weaponNum`, иначе — `weaponDef->damages`.
   - `cegID`: `params.cegID`, если он не равен `-1u`, иначе `weaponDef->ptrailExplosionGeneratorID`.
   - `CWeaponProjectile` сам вызывает `projectileHandler.AddProjectile(this)` и `quadField.AddProjectile(this)`. Если `weaponDef->targetable != 0`, дополнительно вызывается `interceptHandler.AddInterceptTarget(this, targetPos)`.
   - Если `params.owner == nullptr`, `CWeaponProjectile` берёт `ownerID`/`teamID` из `params` и вычисляет `allyteamID`; при невалидной команде он равен `-1`.
2. **`CProjectile::Init`**: при `owner != nullptr` заполняет `ownerID`/`teamID`/`allyteamID`; для **не-weapon и не-piece** снарядов вызывает `projectileHandler.AddProjectile(this)`; для synced не-weapon — ещё и `quadField.AddProjectile(this)`. Оружейные и piece-снаряды добавляют себя сами в конструкторах наследников.
3. **`CProjectileHandler::AddProjectile`**: выдаёт ID из `projectiles[true]` (с перемешиванием) для `synced`, либо из `projectiles[false]` для unsynced, затем вызывает `CreateProjectile(p)`. `CreateProjectile` сбрасывает `createMe`, вызывает `eventHandler.ProjectileCreated(p, p->GetAllyteamID())` (для synced или при `PH_UNSYNCED_PROJECTILE_EVENTS == 1`) и `eventHandler.RenderProjectileCreated(p)`.
4. **Lua call-in `ProjectileCreated(proID, proOwnerID, weaponDefID)`** вызывается только для synced `weapon`/`piece` снарядов и только когда их тип включён в watch (`Script.SetWatchProjectile(weaponDefID, true)` или `Script.SetWatchWeapon(weaponDefID, true)`; для piece-снарядов — отдельный слот watch). Для `LuaSyncedRead` доступны `Spring.GetProjectileDefID`, `GetProjectilePosition` и др.
5. **`Spring.SpawnProjectile(weaponDefID, params)`** вызывает `ParseProjectileParams` и `WeaponProjectileFactory::LoadProjectile(params)`; при включённом watch `ProjectileCreated` приходит синхронно. `params` — `ProjectileParams` (см. [custom-projectiles.md](custom-projectiles.md)).
6. **`CExpGenSpawner`** и CEG-эффекты (обычно unsynced) создаются через `ExecExplosion`/`CExpGenSpawnable::CreateSpawnable`; **piece projectiles** — через `CUnitScript::Explode(piece, flags)` → `CPieceProjectile`.

## Обновление

`CProjectileHandler::Update()`:

```mermaid
flowchart TD
  A[Update] --> B[CheckCollisions]
  B --> C[UpdateProjectiles]
  C --> D[UPDATE_PTR_CONTAINER groundFlashes]
  D --> E[update flyingPieces]
  E --> F[count particles]
```

- **`CheckCollisions()`** всегда вызывает:
  1. `CheckUnitFeatureCollisions(true)` и `CheckUnitFeatureCollisions(false)`;
  2. `CheckGroundCollisions(true)` и `CheckGroundCollisions(false)`.
  Отдельной ветки `useExactCollisions` в `2026.11.11` нет; проверяются снаряды с `p->checkCol` и без `p->deleteMe`. `CheckUnitFeatureCollisions(synced)` перебирает `projectiles[synced]`, получает `QuadField::GetUnitsAndFeaturesColVol(p->pos, p->speed.w + p->radius, ...)` и последовательно вызывает `CheckShieldCollisions`, `CheckUnitCollisions`, `CheckFeatureCollisions`.
- **`UpdateProjectiles()`** вызывает `UpdateProjectilesImpl<true>()`, затем `UpdateProjectilesImpl<false>()`. В каждом:
  1. Проход по контейнеру: если `p->createMe` — `CreateProjectile(p)`; если `p->deleteMe` — `DestroyProjectile(p)` и продолжение; иначе `++i`.
  2. Для **synced** — последовательный цикл: `p->PreUpdate()`, `p->Update()`, `quadField.MovedProjectile(p)`. `PreUpdate()` сохраняет `preFrameTra = Transform{ CQuaternion::MakeFrom(нормализованный dir), pos }`.
  3. Для **unsynced** — `for_mt_chunk(0, pc.size(), ...)`: те же `PreUpdate()`/`Update()`, без `QuadField`.
- `CProjectile::Update()`: если `luaMoveCtrl` — выход; иначе `SetVelocityAndSpeed(speed + UpVector * mygravity)` и `SetPosition(pos + speed)`. Наследники переопределяют обновление: `CExplosiveProjectile` вызывает базовый `CProjectile::Update`, затем обрабатывает `ttl`, CEG, `UpdateGroundBounce`, `UpdateInterception`; `CMissileProjectile`/`CTorpedoProjectile`/`CStarburstProjectile` сами меняют скорость/направление; `CLaserProjectile` сам двигает позицию и длину; `CBeamLaserProjectile`/`CLightningProjectile` в основном визуальные; CEG-спавнаблы (обычно не `CProjectile`) обновляют анимацию/частицы.
- **Lua `Spring.SetProjectileMoveControl(projectileID, true)`** (только для `weapon`/`piece` снарядов) выставляет `luaMoveCtrl=true`: движковое обновление позиции/скорости классов, которые его проверяют, пропускается. `Spring.SetProjectilePosition(projectileID, x,y,z)` и `SetProjectileVelocity(projectileID, vx,vy,vz)` (элмо/кадр) работают и без `MoveControl`, но при `luaMoveCtrl=false` следующее `Update()` может перезаписать позицию/скорость.

## Коллизии

- **`CheckShieldCollisions`**: требует `p->checkCol` и `p->weapon`; проверяет `wpro->GetWeaponDef()->interceptedByShieldType != 0`; для каждого `CPlasmaRepulser` из `tempRepulsers` — `CanIntercept(interceptType, projAllyTeam)`, затем `CCollisionHandler::DetectHit(repulser->owner, &repulser->collisionVolume, CMatrix44f{cvpos}, rppos0, ppos1, &cq)` со сдвигом начала отрезка на `GetDeltaDist()`. Если `InsideHit() && repulser->IgnoreInteriorHit(wpro)` — пропуск; иначе `repulser->IncomingProjectile(wpro, cq.GetHitPos())`. Если он вернул `true` (поглощение), функция выходит. Репульсор (`shieldRepulser=true`) сам `true` не возвращает: он вызывает `p->ShieldRepulse(...)` и оставляет снаряд в симуляции с изменённой скоростью.
- **`CheckUnitCollisions`**: пропускает `!p->checkCol`, `unit == p->owner()`, `!unit->HasCollidableStateBit(CSTATE_BIT_PROJECTILES)`, затем `CheckProjectileCollisionFlags(p, unit)` (`collFlags = p->GetCollisionFlags() * p->weapon`):
  - `NONONTARGETS` (`collideNonTarget=false`) — столкновение разрешено только с `GetTargetObject() == unit`;
  - `NOCLOAKED` (`collideCloaked=false`) — пропустить замаскированный юнит (`u->IsCloaked()`);
  - `NONEUTRALS` (`collideNeutral=false`) — пропустить нейтральный юнит;
  - `NOFIREBASES` (`collideFireBase=false`) — пропустить транспорт владельца с `unitDef->isFirePlatform`;
  - `NOFRIENDLIES` (`collideFriendly=false`) / `NOENEMIES` (`collideEnemy=false`) — по `teamHandler.AlliedAllyTeams(p->GetAllyteamID(), u->allyteam)`.
  При `DetectHit(unit, transform, ppos0, ppos1, &cq)` обновляется `SetLastHitPiece`; если `!cq.InsideHit()`, позиция снаряда на мгновение ставится в `cq.GetHitPos()`, вызывается `p->Collision(unit)`, затем позиция возвращается в `ppos0`; иначе сразу `p->Collision(unit)`. После первой цели — `break`.
- **`CheckFeatureCollisions`**: пропускает `!p->checkCol` или `NOFEATURES` (`collideFeature=false`); пропускает фичу без `CSTATE_BIT_PROJECTILES`; при `DetectHit` обновляет `SetLastHitPiece`, при входе в объём подставляет позицию входа и вызывает `p->Collision(feature)`, затем возвращает `ppos0`; при `InsideHit()` — сразу `p->Collision(feature)`; после первой фичи — `break`.
- **`CheckGroundCollisions`**: пропускает `!p->checkCol`, `Collision::NOGROUND` (`collideGround=false`), а также оружейные снаряды с `HasScheduledBounce()` в этом кадре. `belowGround = py < gy`, `insideWater = py <= waterLevel`; если `!belowGround && (!insideWater || p->ignoreWater)` — пропуск. Для подземного снаряда позиция корректируется через `CGround::LineGroundCol` (если `speed.w > 0 && !blockPreciseCol`) или `pos.y = gy`, затем вызывается `p->Collision()`. Вода не сталкивает снаряд при `ignoreWater=true` (то есть `weaponDef->waterweapon=true`); при `NOGROUND` коллизии с землёй отключены.
- **`CWeaponProjectile::Collision(...)`**:
  - `Collision()` → `Explode(nullptr,nullptr,nullptr, pos, speed)`; для hitscan `impactPos=targetPos`, `impactDir=targetPos-startPos`;
  - `Collision(CUnit* unit)` → `Explode(unit,nullptr,nullptr, pos, speed)`; для hitscan `impactPos=unit->pos`;
  - `Collision(CFeature* feature)` → с вероятностью `weaponDef->fireStarter` вызывает `feature->StartFire()`, затем `Explode(nullptr,feature,nullptr, pos, speed)`;
  - `Collision(CWeapon* weapon)` → `Explode(nullptr,nullptr,weapon, pos, speed)`; для hitscan `impactPos = weapon->owner ? weapon->owner->pos : pos`.
  `Explode` формирует `CExplosionParams` (см. [damage-explosions.md](damage-explosions.md)) и вызывает `helper->Explosion(params)`. Затем: если `weaponDef->noExplode && !TraveledRange()` — снаряд **не** удаляется и продолжает лететь; иначе `CProjectile::Collision()` → `Delete()`. Для `noExplode` `gfxMod=0.3`, `ignoreOwner=true`; при `noSelfDamage` `ignoreOwner=true`; `impactOnly=weaponDef->impactOnly`; `damageGround=true`.

## Удаление

- `CProjectile::Collision()` по умолчанию вызывает `Delete()`: `deleteMe = true; checkCol = false` — без взрыва. Lua: `Spring.DeleteProjectile(projectileID)`.
- `deleteMe` обрабатывается в начале следующего `UpdateProjectiles` (или в том же кадре, если `Delete()` вызван до него). `DestroyProjectile(p)`: вызывает `RenderProjectileDestroyed(p)`; для synced — `eventHandler.ProjectileDestroyed(p, p->GetAllyteamID())` (Lua `ProjectileDestroyed(proID, ownerID, weaponDefID)`, только при активном watch) и `projectiles[true].Del(p->id)`; для unsynced — событие только при `PH_UNSYNCED_PROJECTILE_EVENTS == 1` и `projectiles[false].Del(p->id)`; затем `projMemPool.free(p)`.
- `CProjectile::~CProjectile` удаляет synced-снаряд из `quadField`. `CWeaponProjectile::~CWeaponProjectile` уменьшает ссылку на `DynDamageArray` (`DecRef`).

### Истечение `ttl` по классам

| Класс | Поведение |
|---|---|
| `CExplosiveProjectile` | `CProjectile::Update()`, затем `if (--ttl == 0) Collision()`, иначе при `ttl > 0` — `GenExplosion(cegID, ...)`; `curTime += invttl` (clamp до 1), при `ttl <= 0` при создании `invttl=1`; если `noExplode && TraveledRange()` — `CProjectile::Collision()` (удаление), иначе `UpdateGroundBounce`/`UpdateInterception` |
| `CLaserProjectile` | `UpdateIntensity`, `UpdateLength`, `UpdateInterception`, `UpdatePos`; `checkCol &= ((ttl -= 1) >= 0)`; `deleteMe` при `curLength <= 0.01 && laserHardStop` или `intensity <= 0.01 && !laserHardStop`; при `hardStop` снаряд останавливается, ждёт `stayTime` и сжимается (`curLength`), без `hardStop` `intensity` уменьшается на `max(intensityFalloff * 0.2, 0.2)` за кадр (не менее 5 кадров). При попадании `CollisionCommon` возвращает позицию, обнуляет скорость и (если не `noExplode`) отключает коллизии |
| `CMissileProjectile` | при `--ttl > 0` — наведение/движение; при `ttl <= 0` — падение (`speed * 0.98 + UpVector * mygravity`) или при `selfExplode` (тег `burnblow`) взрыв/удаление |
| `CTorpedoProjectile` | если `!submissile && pos.y > 0` — только падение под гравитацией (без наведения и CEG); иначе при `--ttl > 0` — ускорение/наведение/CEG, при `ttl <= 0` — торможение и падение; при `pos.y < -2` периодически создаёт `CBubbleProjectile` |
| `CStarburstProjectile` | `ttl--`, `uptime--`, `missileAge++`; при исчерпании топлива/`ttl <= 0` переходит в падение с гравитацией; `UpdateInterception()` вызывается всегда |
| `CEmgProjectile` | в `Update` `checkCol &= (ttl >= 0)`; при `ttl <= 0` `intensity -= 0.1` (не ниже 0); `deleteMe \|= (intensity <= 0.0f)`; при `ttl > 0` испускает CEG `cegID`; затем `--ttl`, `UpdateGroundBounce`, `UpdateInterception` |

## Lua API управления снарядами

Все перечисленные функции синхронизированы (`LuaSyncedCtrl`/`LuaSyncedRead`); `ParseProjectile` проверяет `CanControlProjectileAllyTeam` и ищет снаряд по synced-ID (`projectileHandler.GetProjectileBySyncedID`).

### Чтение

- `Spring.GetProjectilePosition`, `GetProjectileDirection`, `GetProjectileVelocity` (4 значения: `vx, vy, vz, speed`), `GetProjectileGravity`, `GetProjectileTimeToLive` (целое `ttl` в кадрах; только `weapon`-снаряды).
- `Spring.GetProjectileTarget` (`targetType` — код символа `'u'`/`'f'`/`'p'` и ID либо для `'g'` — таблица `{x,y,z}`), `GetProjectileIsIntercepted`, `GetProjectileOwnerID`, `GetProjectileTeamID`, `GetProjectileAllyTeamID`.
- `Spring.GetProjectileType` (два boolean: `weapon`, `piece`), `GetProjectileDefID` (WeaponDefID или `nil`).
- `Spring.GetProjectileDamages(projectileID, keyOrArmorIndex)` (только weapon; число, для `dynDamageInverted` — boolean; ключи см. [custom-projectiles.md](custom-projectiles.md)).
- `Spring.GetPieceProjectileParams(projectileID)` (флаги, `spinAngle`, `spinSpeed`, `spinVec[x,y,z]`), `GetPieceProjectileName(projectileID)`.
- `Spring.GetAllProjectiles(excludeWeaponProjectiles?, excludePieceProjectiles?)`, `GetProjectilesInRectangle(xmin, zmin, xmax, zmax, excludeWeapon?, excludePiece?)`, `GetProjectilesInSphere(x, y, z, radius, excludeWeapon?, excludePiece?)` — возвращают IDs активных synced-снарядов.

### Изменение

- `Spring.DeleteProjectile(id)` (тихое удаление), `SetProjectileAlwaysVisible(id, bool)`, `SetProjectileUseAirLos(id, bool)`.
- `Spring.SetProjectileMoveControl(id, bool)` (только `weapon`/`piece`), `SetProjectilePosition(id, x,y,z)`, `SetProjectileVelocity(id, vx,vy,vz)` (элмо/кадр), `SetProjectileGravity(id, grav)` — работают с любым synced-снарядом.
- `Spring.SetProjectileCollision(id)` — немедленный `Collision()`.
- `Spring.SetProjectileTarget(id, targetID, targetType)` (только weapon; `targetType` — числовой код символа: `'u'`=117, `'f'`=102, `'p'`=112; для точки — `SetProjectileTarget(id, x, y, z)`) — меняет/очищает цель.
- `Spring.SetProjectileTimeToLive(id, frames)` (только weapon; кадры), `SetProjectileIsIntercepted(id, bool)` (только weapon), `SetProjectileDamages(id, key, value | table)` (только weapon; в `table` учитываются только строковые ключи), `SetProjectileIgnoreTrackingError(id, bool)` (реализовано для Missile/Starburst/Torpedo).
- `Spring.SetProjectileCEG(id, nameOrID)` (только `weapon`/`piece`; строка — custom CEG без префикса, движок добавляет `custom:`; число — готовый ID; возвращает вычисленный `cegID`; применяет ID только если `GetGenerator(cegID) != nullptr`).
- `Spring.SetPieceProjectileParams(id, explosionFlags?, spinAngle?, spinSpeed?, spinVecX?, spinVecY?, spinVecZ?)` (только piece; `nil`-аргументы не меняются).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `SetProjectileTimeToLive`/`GetProjectileTimeToLive` не работают | Снаряд не `weapon` (например, `piece` или CEG-эффект) | Проверить `Spring.GetProjectileType(id)`; функция только для weapon |
| `SetProjectileDamages` с таблицей не меняет бронеклассы | В табличной форме учитываются только **строковые** ключи; числовые индексы брони пропускаются | Использовать форму `SetProjectileDamages(id, key, value)` или строковые ключи (`impulseFactor`, `dynDamageExp` и т. п.) |
| Снаряд «дёргается» после `SetProjectilePosition`/`SetProjectileVelocity` | Не включён `SetProjectileMoveControl(id, true)`, и следующий `Update()` перезаписывает позицию/скорость | Включить MoveControl или задавать состояние каждый кадр |
| `ProjectileCreated` не приходит | Тип не в watch или снаряд unsynced | Вызвать `Script.SetWatchProjectile(id, true)`/`SetWatchWeapon`; помнить про `PH_UNSYNCED_PROJECTILE_EVENTS == 0` |
| Снаряд не сталкивается с землёй/водой | Флаги `collideGround`/`waterweapon` (`ignoreWater`) или `checkCol=false` у hitscan | Проверить `CollisionFlags`, `collide*` в `WeaponDef`; у hitscan коллизии считает оружие |
| `SetProjectileCollision` не удаляет снаряд | `noExplode` или hitscan/визуальный класс | Учитывать `noExplode`: при `noExplode && !TraveledRange()` снаряд остаётся жить |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `CProjectile::Init` (`rts/Sim/Projectiles/Projectile.cpp#L84-L147`): заполняет `ownerID`/`teamID`/`allyteamID`; для не-weapon/piece вызывает `AddProjectile`; для synced не-weapon — `quadField.AddProjectile`.
    - `CProjectileHandler::AddProjectile`/`CreateProjectile`/`DestroyProjectile` (`ProjectileHandler.cpp#L299-L420`): ID из `projectiles[true]` (с `rngFuncs[true]`) или `projectiles[false]`; `PH_UNSYNCED_PROJECTILE_EVENTS` по умолчанию `0`.
    - `CProjectileHandler::Update`/`UpdateProjectilesImpl`/`CheckCollisions` (`ProjectileHandler.cpp#L166-L420`, `#L648-L656`); `UpdateProjectilesImpl<true>` идёт последовательно с `quadField.MovedProjectile`, `<false>` — `for_mt_chunk`.
    - `CProjectileHandler::CheckShieldCollisions` (`#L515-L568`), `CheckUnitCollisions` (`#L434`), `CheckProjectileCollisionFlags` (`#L391`), `CheckFeatureCollisions` (`#L475`), `CheckGroundCollisions` (`#L595`).
    - `CProjectile::Update` (`Projectile.cpp#L149`); `CWeaponProjectile::Collision`/`Explode` (`WeaponProjectile.cpp#L190-L230`); `CWeaponProjectile::~CWeaponProjectile` уменьшает ref-count `DynDamageArray`.
    - Lua-регистрация `ProjectileCreated`/`ProjectileDestroyed` — `rts/Lua/LuaHandle.cpp#L2214-L2295`; `SetProjectile*` — `rts/Lua/LuaSyncedCtrl.cpp#L5599-L5998`.

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Projectiles/Projectile.cpp#L84-L180`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/Projectile.cpp#L84)
    - [`rts/Sim/Projectiles/ProjectileHandler.cpp#L166-L420`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L166), [`#L430-L680`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L430)
    - [`rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectile.cpp#L49-L430`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectile.cpp#L49)
    - [`rts/Lua/LuaHandle.cpp#L2214-L2295`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2214)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L5599-L5998`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L5599)
    - Статус: `VERIFIED_SOURCE`.

## Связанные материалы

- [Снаряды: как WeaponDef определяет снаряд](index.md) · [Классы снарядов](projectile-classes.md) · [Взрывы и CEG](damage-explosions.md)
- [Пользовательские снаряды и взрывы через Lua](custom-projectiles.md) · [Визуал снарядов](visuals.md) · [Перехват и щиты](interceptors.md)
- [Оружие: перехватчики и щиты](../weapons/interceptors-and-shields.md) · [Lua API: synced control](../lua-api/synced-control/index.md)

## Следующий шаг

Научитесь создавать снаряды, взрывы и CEG из Lua — переходите к [Пользовательским снарядам](custom-projectiles.md).
