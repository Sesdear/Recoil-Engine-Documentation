# Жизненный цикл снаряда

**Статус:** `VERIFIED_SOURCE` (`rts/Sim/Projectiles/Projectile.cpp`, `ProjectileHandler.cpp`, `WeaponProjectiles/WeaponProjectile.cpp`, `WeaponProjectiles/WeaponProjectileFactory.cpp`, `Lua/LuaHandle.cpp`, `Lua/LuaSyncedCtrl.cpp`, `Lua/LuaSyncedRead.cpp`).

## Создание

1. **Оружейный снаряд:** `CWeapon::Fire` → `CWeapon::FireImpl` → `WeaponProjectileFactory::LoadProjectile(params)` → конструктор конкретного класса (`CExplosiveProjectile`, `CLaserProjectile`, ...) → `CWeaponProjectile` ctor → `CProjectile` ctor → `CProjectile::Init(owner, offset)`.
   - Если `weaponDef->IsHitScanWeapon()` (`BeamLaser`, `LargeBeamLaser`, `LightningCannon`), `CWeaponProjectile` выставляет `hitscan=true`, `checkCol=false`, `useAirLos=true`, `SetPosition(startPos)`, `SetVelocityAndSpeed(targetPos - startPos)`, `SetRadiusAndHeight(distance, 0)`. В `CProjectile` ctor и `Init` позиция/скорость hitscan-снаряда не перезаписываются.
   - Для остальных снарядов `CProjectile` ctor задаёт `preFrameTra`, радиус `1.7`; `CProjectile::Init` при `!hitscan` делает `SetPosition(pos + offset)` и `SetVelocityAndSpeed(speed)`. `CExpGenSpawnable::Init` сохраняет `createFrame` и пересчитывает `rotParams`.
   - `CWeaponProjectile` задаёт `weaponDef`, `target`, `targetPos = params.end`, `ttl = params.ttl`, `startPos = params.pos`, `animParams1..4`; из `WeaponDef`/оружия владельца берутся `myrange`, `collisionFlags`, `alwaysVisible`, `ignoreWater = waterweapon`, `validTextures[1..4]`, `castShadow`, `model` (`params.model`, иначе `weaponDef->LoadModel()`), а `damages` наследует `DynDamageArray` оружия владельца, если валидны `ownerID` и `weaponNum`, иначе — `weaponDef->damages`.
   - `cegID`: `params.cegID`, если он не равен `-1u`, иначе `weaponDef->ptrailExplosionGeneratorID`.
   - `CWeaponProjectile` сам вызывает `projectileHandler.AddProjectile(this)` и `quadField.AddProjectile(this)`. Если `weaponDef->targetable != 0`, дополнительно вызывается `interceptHandler.AddInterceptTarget(this, targetPos)`.
   - Если `params.owner == nullptr`, `CWeaponProjectile` берёт `ownerID`/`teamID` из `params` и вычисляет `allyteamID`; при невалидной команде он равен `-1`.
2. **`CProjectile::Init`** (`Projectile.cpp#L84-L147`): при `owner != nullptr` заполняет `ownerID/teamID/allyteamID`; для **не-weapon и не-piece** снарядов вызывает `projectileHandler.AddProjectile(this)`; для synced не-weapon — ещё и `quadField.AddProjectile(this)`. Оружейные и piece-снаряды добавляют себя сами в конструкторах наследников.
3. **`CProjectileHandler::AddProjectile`** (`ProjectileHandler.cpp#L368`): выдаёт ID из `projectiles[true]` (с перемешиванием) для `synced`, либо из `projectiles[false]` для unsynced, затем вызывает `CreateProjectile(p)`. `CreateProjectile` сбрасывает `createMe`, вызывает `eventHandler.ProjectileCreated(p, p->GetAllyteamID())` (для synced или при `PH_UNSYNCED_PROJECTILE_EVENTS == 1`) и `eventHandler.RenderProjectileCreated(p)`.
4. **Lua call-in `ProjectileCreated(proID, proOwnerID, weaponDefID)`** вызывается только для synced `weapon`/`piece` снарядов и только когда их тип включён в watch (`Script.SetWatchProjectile(weaponDefID, true)` или `Script.SetWatchWeapon(weaponDefID, true)`; для piece-снарядов — отдельный слот watch). Для `LuaSyncedRead` доступны `Spring.GetProjectileDefID`, `GetProjectilePosition` и др.
5. **`Spring.SpawnProjectile(weaponDefID, params)`** вызывает `ParseProjectileParams` и `WeaponProjectileFactory::LoadProjectile(params)`; при включённом watch `ProjectileCreated` приходит синхронно. `params` — `ProjectileParams` (см. [custom-projectiles.md](custom-projectiles.md)).
6. **`CExpGenSpawner`** и CEG-эффекты (обычно unsynced) создаются через `ExecExplosion`/`CExpGenSpawnable::CreateSpawnable`; **piece projectiles** — через `CUnitScript::Explode(piece, flags)` → `CPieceProjectile`.

## Обновление

`CProjectileHandler::Update()` (`ProjectileHandler.cpp#L328`):

```mermaid
flowchart TD
  A[Update] --> B[CheckCollisions]
  B --> C[UpdateProjectiles]
  C --> D[UPDATE_PTR_CONTAINER groundFlashes]
  D --> E[update flyingPieces]
  E --> F[count particles]
```

- **`CheckCollisions()`** (`ProjectileHandler.cpp#L648`) всегда вызывает:
  1. `CheckUnitFeatureCollisions(true)` и `CheckUnitFeatureCollisions(false)`;
  2. `CheckGroundCollisions(true)` и `CheckGroundCollisions(false)`.
  Отдельной ветки `useExactCollisions` в `2026.11.11` нет; проверяются снаряды с `p->checkCol` и без `p->deleteMe`. `CheckUnitFeatureCollisions(synced)` перебирает `projectiles[synced]`, получает `QuadField::GetUnitsAndFeaturesColVol(p->pos, p->speed.w + p->radius, ...)` и последовательно вызывает `CheckShieldCollisions`, `CheckUnitCollisions`, `CheckFeatureCollisions`.
- **`UpdateProjectiles()`** вызывает `UpdateProjectilesImpl<true>()`, затем `UpdateProjectilesImpl<false>()`. В каждом (`ProjectileHandler.cpp#L166`):
  1. Проход по контейнеру: если `p->createMe` — `CreateProjectile(p)`; если `p->deleteMe` — `DestroyProjectile(p)` и продолжение; иначе `++i`.
  2. Для **synced** — последовательный цикл: `p->PreUpdate()`, `p->Update()`, `quadField.MovedProjectile(p)`. `PreUpdate()` сохраняет `preFrameTra = Transform{ CQuaternion::MakeFrom(нормализованный dir), pos }`.
  3. Для **unsynced** — `for_mt_chunk(0, pc.size(), ...)`: те же `PreUpdate()`/`Update()`, без `QuadField`.
- `CProjectile::Update()` (`Projectile.cpp#L149`): если `luaMoveCtrl` — выход; иначе `SetVelocityAndSpeed(speed + UpVector * mygravity)` и `SetPosition(pos + speed)`. Наследники переопределяют обновление: `CExplosiveProjectile` вызывает базовый `CProjectile::Update`, затем обрабатывает `ttl`, CEG, `UpdateGroundBounce`, `UpdateInterception`; `CMissileProjectile`/`CTorpedoProjectile`/`CStarburstProjectile` сами меняют скорость/направление; `CLaserProjectile` сам двигает позицию и длину; `CBeamLaserProjectile`/`CLightningProjectile` в основном визуальные; CEG-спавнаблы (обычно не `CProjectile`) обновляют анимацию/частицы.
- **Lua `Spring.SetProjectileMoveControl(projectileID, true)`** (только для `weapon`/`piece` снарядов) выставляет `luaMoveCtrl=true`: движковое обновление позиции/скорости классов, которые его проверяют, пропускается. `Spring.SetProjectilePosition(projectileID, x,y,z)` и `SetProjectileVelocity(projectileID, vx,vy,vz)` (элмо/кадр) работают и без `MoveControl`, но при `luaMoveCtrl=false` следующее `Update()` может перезаписать позицию/скорость.

## Коллизии

`ProjectileHandler.cpp`:

- **`CheckShieldCollisions`** (`#L515`): требует `p->checkCol` и `p->weapon`; проверяет `wpro->GetWeaponDef()->interceptedByShieldType != 0`; для каждого `CPlasmaRepulser` из `tempRepulsers` — `CanIntercept(interceptType, projAllyTeam)`, затем `CCollisionHandler::DetectHit(repulser->owner, &repulser->collisionVolume, CMatrix44f{cvpos}, rppos0, ppos1, &cq)` со сдвигом начала отрезка на `GetDeltaDist()` (`rppos0`). Если `InsideHit() && repulser->IgnoreInteriorHit(wpro)` — пропуск; иначе вызывается `repulser->IncomingProjectile(wpro, cq.GetHitPos())`. Если он вернул `true` (поглощение: `IncomingProjectile` вызвал `p->Collision(this)`), функция выходит. Репульсор (`shieldRepulser=true`) сам `true` не возвращает: он вызывает `p->ShieldRepulse(...)`, меняет скорость снаряда и оставляет его в симуляции.
- **`CheckUnitCollisions`** (`#L434`): пропускает `!p->checkCol`, `unit == p->owner()`, `!unit->HasCollidableStateBit(CSTATE_BIT_PROJECTILES)`, затем `CheckProjectileCollisionFlags(p, unit)` (`#L391`). Флаги работают только у `weapon`-снарядов (`collFlags = p->GetCollisionFlags() * p->weapon`):
  - `NONONTARGETS` (`collideNonTarget=false`) — столкновение разрешено только с `static_cast<CWeaponProjectile*>(p)->GetTargetObject() == unit`;
  - `NOCLOAKED` (`collideCloaked=false`) — пропустить замаскированный юнит (`u->IsCloaked()`);
  - `NONEUTRALS` (`collideNeutral=false`) — пропустить нейтральный юнит;
  - `NOFIREBASES` (`collideFireBase=false`) — пропустить транспорт владельца с `unitDef->isFirePlatform` (`u == trans && trans->unitDef->isFirePlatform`);
  - `NOFRIENDLIES` (`collideFriendly=false`) / `NOENEMIES` (`collideEnemy=false`) — по `teamHandler.AlliedAllyTeams(p->GetAllyteamID(), u->allyteam)`.
  При `CCollisionHandler::DetectHit(unit, transform, ppos0, ppos1, &cq)` обновляется `SetLastHitPiece` (если есть `cq.GetHitPiece()`); если `!cq.InsideHit()`, позиция снаряда на мгновение ставится в `cq.GetHitPos()`, вызывается `p->Collision(unit)`, затем позиция возвращается в `ppos0`; иначе сразу `p->Collision(unit)`. После первой цели — `break`.
- **`CheckFeatureCollisions`** (`#L475`): пропускает `!p->checkCol` или `NOFEATURES` (`collideFeature=false`); пропускает фичу без `CSTATE_BIT_PROJECTILES`; при `DetectHit(feature, transform, ppos0, ppos1, &cq)` обновляет `SetLastHitPiece`, при входе в объём подставляет позицию входа и вызывает `p->Collision(feature)`, затем возвращает `ppos0`; при `InsideHit()` — сразу `p->Collision(feature)`; после первой фичи — `break`.
- **`CheckGroundCollisions`** (`#L595`): пропускает `!p->checkCol`, `Collision::NOGROUND` (`collideGround=false`), а также оружейные снаряды с `HasScheduledBounce()` в этом кадре. `belowGround = py < gy`, `insideWater = py <= waterLevel`; если `!belowGround && (!insideWater || p->ignoreWater)` — пропуск. Для подземного снаряда позиция корректируется через `CGround::LineGroundCol` (если `speed.w > 0 && !blockPreciseCol`) или `pos.y = gy`, затем вызывается `p->Collision()`. Вода не сталкивает снаряд при `ignoreWater=true` (то есть `weaponDef->waterweapon=true`); при `NOGROUND` коллизии с землёй отключены.
- **`CWeaponProjectile::Collision(...)`**:
  - `Collision()` → `Explode(nullptr,nullptr,nullptr, pos, speed)`; для hitscan `impactPos=targetPos`, `impactDir=targetPos-startPos`;
  - `Collision(CUnit* unit)` → `Explode(unit,nullptr,nullptr, pos, speed)`; для hitscan `impactPos=unit->pos`;
  - `Collision(CFeature* feature)` → с вероятностью `weaponDef->fireStarter` вызывает `feature->StartFire()`, затем `Explode(nullptr,feature,nullptr, pos, speed)`;
  - `Collision(CWeapon* weapon)` → `Explode(nullptr,nullptr,weapon, pos, speed)`; для hitscan `impactPos = weapon->owner ? weapon->owner->pos : pos`.
  `Explode` формирует `CExplosionParams` (см. [damage-explosions.md](damage-explosions.md)) и вызывает `helper->Explosion(params)`. Затем: если `weaponDef->noExplode && !TraveledRange()` — снаряд **не** удаляется и продолжает лететь; иначе `CProjectile::Collision()` → `Delete()`. Для `noExplode` `gfxMod=0.3`, `ignoreOwner=true`; при `noSelfDamage` `ignoreOwner=true`; `impactOnly=weaponDef->impactOnly`; `damageGround=true`.

## Удаление

- `CProjectile::Collision()` по умолчанию вызывает `Delete()`: `deleteMe = true; checkCol = false` — без взрыва. Lua: `Spring.DeleteProjectile(projectileID)`.
- `deleteMe` обрабатывается в начале следующего `UpdateProjectiles` (или в том же кадре, если `Delete()` вызван до него). `DestroyProjectile(p)` (`ProjectileHandler.cpp#L299`): вызывает `RenderProjectileDestroyed(p)`; для synced — `eventHandler.ProjectileDestroyed(p, p->GetAllyteamID())` (Lua `ProjectileDestroyed(proID, ownerID, weaponDefID)`, только при активном watch) и `projectiles[true].Del(p->id)`; для unsynced — событие только при `PH_UNSYNCED_PROJECTILE_EVENTS == 1` и `projectiles[false].Del(p->id)`; затем `projMemPool.free(p)`.
- `CProjectile::~CProjectile` удаляет synced-снаряд из `quadField`. `CWeaponProjectile::~CWeaponProjectile` уменьшает ссылку на `DynDamageArray` (`DecRef`).
- Истечение `ttl`/жизненного цикла зависит от класса:
  - `CExplosiveProjectile` (`ExplosiveProjectile.cpp#L52`): `CProjectile::Update()`, затем `if (--ttl == 0) Collision()`, иначе при `ttl > 0` — `GenExplosion(cegID, ...)`; `curTime += invttl` (clamp до 1), при `ttl <= 0` при создании `invttl=1`; если `noExplode && TraveledRange()` — `CProjectile::Collision()` (удаление), иначе `UpdateGroundBounce`/`UpdateInterception`.
  - `CLaserProjectile` (`LaserProjectile.cpp#L62`): `UpdateIntensity`, `UpdateLength`, `UpdateInterception`, `UpdatePos`; `checkCol &= ((ttl -= 1) >= 0)`; `deleteMe` при `curLength <= 0.01 && laserHardStop` или `intensity <= 0.01 && !laserHardStop`; при `hardStop` снаряд останавливается, ждёт `stayTime` и сжимается (`curLength`), без `hardStop` `intensity` уменьшается на `max(intensityFalloff * 0.2, 0.2)` за кадр (не менее 5 кадров). При попадании `CollisionCommon` возвращает позицию, обнуляет скорость и (если не `noExplode`) отключает коллизии, чтобы болт догорел/погас.
  - `CMissileProjectile` (`MissileProjectile.cpp#L136-L278`): при `--ttl > 0` — наведение/движение; при `ttl <= 0` — падение (`speed * 0.98 + UpVector * mygravity`) или при `selfExplode` (тег `burnblow`) взрыв/удаление.
  - `CTorpedoProjectile` (`TorpedoProjectile.cpp#L100-L185`): если `!submissile && pos.y > 0` — только падение под гравитацией (без наведения и CEG); иначе при `--ttl > 0` — ускорение/наведение/CEG, при `ttl <= 0` — торможение и падение; при `pos.y < -2` периодически создаёт `CBubbleProjectile`.
  - `CStarburstProjectile`: `ttl--`, `uptime--`, `missileAge++`; при исчерпании топлива/`ttl <= 0` переходит в падение с гравитацией; `UpdateInterception()` вызывается всегда.
  - `CEmgProjectile` (`EmgProjectile.cpp#L45`): в `Update` `checkCol &= (ttl >= 0)`; при `ttl <= 0` `intensity -= 0.1` (не ниже 0); `deleteMe |= (intensity <= 0.0f)`; при `ttl > 0` испускает CEG `cegID`; затем `--ttl`, `UpdateGroundBounce`, `UpdateInterception`.
- Lua API управления (полные сигнатуры и ограничения — ниже и в [custom-projectiles.md](custom-projectiles.md)):
  - Чтение (`LuaSyncedRead.cpp#L7428-L7815`): `Spring.GetProjectilePosition`, `GetProjectileDirection`, `GetProjectileVelocity` (4 значения: `vx,vy,vz,speed`), `GetProjectileGravity`, `GetProjectileTimeToLive` (целое `ttl` в кадрах; только `weapon`-снаряды), `GetProjectileTarget` (`targetType` — код символа `'u'`/`'f'`/`'p'` и ID либо для `'g'` — таблица `{x,y,z}`), `GetProjectileIsIntercepted`, `GetProjectileOwnerID`, `GetProjectileTeamID`, `GetProjectileAllyTeamID`, `GetProjectileType` (два boolean: `weapon`, `piece`), `GetProjectileDefID` (WeaponDefID или `nil`), `GetProjectileDamages(projectileID, keyOrArmorIndex)` (только weapon; число, для `dynDamageInverted` — boolean; ключи см. [custom-projectiles.md](custom-projectiles.md)), `GetPieceProjectileParams(projectileID)` (флаги, `spinAngle`, `spinSpeed`, `spinVec[x,y,z]`), `GetPieceProjectileName(projectileID)`, `GetAllProjectiles(excludeWeaponProjectiles?, excludePieceProjectiles?)`, `GetProjectilesInRectangle(xmin, zmin, xmax, zmax, excludeWeapon?, excludePiece?)`, `GetProjectilesInSphere(x, y, z, radius, excludeWeapon?, excludePiece?)` — последние три возвращают IDs активных synced-снарядов.
  - Изменение (`LuaSyncedCtrl.cpp#L5599-L5997`): `Spring.DeleteProjectile(id)` (тихое удаление), `SetProjectileAlwaysVisible(id, bool)`, `SetProjectileUseAirLos(id, bool)`; `SetProjectileMoveControl(id, bool)` (только `weapon`/`piece`), `SetProjectilePosition(id, x,y,z)`, `SetProjectileVelocity(id, vx,vy,vz)` (элмо/кадр), `SetProjectileGravity(id, grav)` — работают с любым synced-снарядом; `SetProjectileCollision(id)` — немедленный `Collision()`; `SetProjectileTarget(id, targetID, targetType)` (только weapon; `targetType` — числовой код символа: `'u'`=117, `'f'`=102, `'p'`=112; для точки — `SetProjectileTarget(id, x, y, z)`) — меняет/очищает цель; `SetProjectileTimeToLive(id, frames)` (только weapon; кадры); `SetProjectileIsIntercepted(id, bool)` (только weapon); `SetProjectileDamages(id, key, value | table)` (только weapon; в `table` учитываются только строковые ключи — см. [custom-projectiles.md](custom-projectiles.md)); `SetProjectileIgnoreTrackingError(id, bool)` (реализовано для Missile/Starburst/Torpedo); `SetProjectileCEG(id, nameOrID)` (только weapon/piece; строка — custom CEG без префикса, движок добавляет `custom:`; число — готовый ID; возвращает вычисленный `cegID`); `SetPieceProjectileParams(id, explosionFlags?, spinAngle?, spinSpeed?, spinVecX?, spinVecY?, spinVecZ?)` (только piece; `nil`-аргументы не меняются).

### Lua API управления снарядами

- Все перечисленные функции синхронизированы (`LuaSyncedCtrl`/`LuaSyncedRead`); `ParseProjectile` проверяет `CanControlProjectileAllyTeam` и ищет снаряд по synced-ID (`projectileHandler.GetProjectileBySyncedID`).
- `SetProjectileCEG` возвращает вычисленный `cegID` (число), но применяет его к снаряду только если `explGenHandler.GetGenerator(cegID) != nullptr`; имена без `custom:` для строкового аргумента добавляются автоматически.
- `SetProjectileDamages`/`GetProjectileDamages` работают через `DynDamageArray`; список строковых свойств и особенности форматов см. в [custom-projectiles.md](custom-projectiles.md).

## Ссылки

- [`rts/Sim/Projectiles/Projectile.cpp#L84-L180`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/Projectile.cpp#L84)
- [`rts/Sim/Projectiles/ProjectileHandler.cpp#L166-L420`, `#L430-L680`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L166)
- [`rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectile.cpp#L49-L430`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectile.cpp#L49)
- [`rts/Lua/LuaHandle.cpp#L2214-L2295`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2214)
- [`rts/Lua/LuaSyncedCtrl.cpp#L5599-L5998`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L5599)
- [Классы снарядов](projectile-classes.md) · [Взрывы и CEG](damage-explosions.md) · [Пользовательские снаряды](custom-projectiles.md)
