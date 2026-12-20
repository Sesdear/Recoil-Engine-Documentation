# Классы снарядов

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`rts/Sim/Projectiles/**`, `WeaponProjectiles/WeaponProjectileTypes.h`, `WeaponProjectiles/WeaponProjectileFactory.cpp`, `PieceProjectile.*`, `FireProjectile.*`, `FlareProjectile.*`). Классы C++ выбираются движком; Lua/мод не могут создать произвольный C++-класс снаряда, кроме `Spring.SpawnProjectile` с существующим `WeaponDef` (тип определяется `WeaponDef::projectileType`).

Страница перечисляет классы снарядов, которые создаёт движок, и их особенности. Если вы выбираете тип оружия для нового юнита, начните с [Снаряды: как WeaponDef определяет снаряд](index.md); здесь — подробный справочник.

## Снаряды оружия (`CWeaponProjectile`)

`WeaponProjectileFactory::LoadProjectile` сопоставляет `WeaponDef::projectileType` (enum в `WeaponProjectileTypes.h`) конкретному классу:

| `projectileType` | Класс | Кто создаёт | Особенности |
|---|---|---|---|
| `WEAPON_EXPLOSIVE_PROJECTILE` (bit 3) | `CExplosiveProjectile` | `Cannon`, `AircraftBomb`; `CBombDropper` | Баллистика с `mygravity`; по истечении `ttl` (`--ttl == 0`) — `Collision()`, по коллизии — `Explode`; отскок `UpdateGroundBounce`; `noExplode` не удаляет при взрыве до `TraveledRange`; 2D-визуал стадий `stages`/`sizeDecay`/`alphaDecay`/`separation`/`noGap` (если нет модели) |
| `WEAPON_LASER_PROJECTILE` (bit 7) | `CLaserProjectile` | `LaserCannon` | Движется `pos += speed`; визуальная длина `maxLength = duration * speedf * GAME_SPEED`; при попадании останавливается (`CollisionCommon`), ждёт `stayTime` и сжимается/гаснет; `hardstop`/`falloffRate`/`intensity`; урон/взрыв — в `Collision*` |
| `WEAPON_BEAMLASER_PROJECTILE` (bit 1) | `CBeamLaserProjectile` | `BeamLaser` (`largeBeamLaser=false`) | Hitscan-визуал: урон нанесён `CBeamLaser::FireInternal`; `ttl` уменьшается в `Update`, цвета затухают на `beamDecay`, по истечении `ttl <= 0` — `deleteMe`; периодически вызывает `GenExplosion(cegID, ...)`; `textures.1/2/3` (луч, концы, факел) |
| `WEAPON_LARGEBEAMLASER_PROJECTILE` (bit 6) | `CLargeBeamLaserProjectile` | `BeamLaser` с `largeBeamLaser=true` | Тайловая текстура (`tileLength`/`scrollSpeed`), `pulseSpeed`, `thickness`, `coreThickness`; `textures.3` — выхлоп у дула, `textures.4` — факел |
| `WEAPON_LIGHTNING_PROJECTILE` (bit 8) | `CLightningProjectile` | `LightningCannon` | Визуальная молния из сегментов-квадов (`texture1`, `thickness`, `rgbColor`); урон уже нанесён `CLightningCannon::FireImpl`; `beamTTL` |
| `WEAPON_EMG_PROJECTILE` (bit 2) | `CEmgProjectile` | `EmgCannon` | Спрайт `size`; `checkCol &= (ttl >= 0)`; после `ttl <= 0` `intensity -= 0.1`/кадр, `deleteMe \|= intensity <= 0`; при `ttl > 0` испускает CEG |
| `WEAPON_FLAME_PROJECTILE` (bit 5) | `CFlameProjectile` | `Flame` | Радиус растёт на `sizeGrowth`; `physLife = 1/duration` (коллизии только пока `curTime <= physLife`); `Collision()` отражает скорость от нормали земли (`SetVelocityAndSpeed`); `Update` добавляет `spread` к скорости |
| `WEAPON_FIREBALL_PROJECTILE` (bit 4) | `CFireBallProjectile` | `DGun` | Устаревший тип (`WeaponDef.cpp`); огненный шар с `Draw()` на жёстко заданных `explotex`/`dguntex`, `EmitSpark`/`TickSparks` |
| `WEAPON_MISSILE_PROJECTILE` (bit 9) | `CMissileProjectile` | `MissileLauncher` | `maxSpeed = projectilespeed`, ускорение `weaponacceleration`; `tracks` — наведение, `wobble`/`dance`, `trajectoryHeight`; `smokeTrail` — `CSmokeTrailProjectile`; при `ttl <= 0` падает (`speed*0.98 + UpVector*mygravity`) или взрывается при `selfExplode` (`burnblow`) |
| `WEAPON_TORPEDO_PROJECTILE` (bit 11) | `CTorpedoProjectile` | `TorpedoLauncher`, `CBombDropper(useTorps=true)` | `tracking = params.tracking` (из `turnrate * tracks`); при `!submissile && pos.y > 0` — только падение под гравитацией; иначе под водой (и над водой при `submissile=true`) ускоряется до `maxSpeed`, наводится (если есть цель), испускает CEG по кадрам; при `pos.y < -2` создаёт пузыри; при `ttl <= 0` тормозит и падает |
| `WEAPON_STARBURST_PROJECTILE` (bit 10) | `CStarburstProjectile` | `StarburstLauncher` | Три стадии: вертикальный подъём `uptime` (ускорение до `maxSpeed`), поворот к цели (`turnrate`, `maxGoodDif`), финальный полёт с наведением (`tracking`); `distanceToTravel` из `maxRange`; после топлива/`ttl <= 0` падает с `mygravity`; `smokeTrail`/`cegID` |
| `WEAPON_BASE_PROJECTILE` (bit 0) | `CWeaponProjectile` | база/неизвестный | `WeaponProjectileFactory::LoadProjectile` для неподдерживаемых типов (и `shield`/`rifle`/`melee`/`no weapon` без `projectileType`) возвращает `-1u`; база не инстанцируется фабрикой |

### Hitscan-оружие

`WeaponDef::IsHitScanWeapon()` истинно для `BeamLaser`, `LargeBeamLaser`, `LightningCannon` (`WeaponDef.h`). У таких снарядов `hitscan=true`, `checkCol=false` (коллизии считает оружие), `SetPosition(startPos)` и `SetVelocityAndSpeed(targetPos - startPos)`; их `Update` не двигает позицию через `CProjectile::Update`. Урон наносится самим оружием, а снаряд существует только для визуала.

### Общая логика `CWeaponProjectile`

- **Создание.** Конструктор получает `weaponDef`, `hitscan`, `checkCol`, `useAirLos`, текстуры `validTextures[1..4]` из `weaponDef->visuals.texture1..4`, `model` из `params.model`/`weaponDef->LoadModel()`, `damages` (копия `DynDamageArray` оружия владельца или `weaponDef->damages`), `cegID` (`params.cegID` или `ptrailExplosionGeneratorID`).
- **Цель.** `target` может быть `CSolidObject` (зависимость `DEPENDENCE_WEAPONTARGET`) или `CWeaponProjectile` (зависимость `DEPENDENCE_INTERCEPTTARGET`).
- **Регистрация.** `projectileHandler.AddProjectile(this)` и `quadField.AddProjectile(this)`; при `weaponDef->targetable != 0` — `interceptHandler.AddInterceptTarget(this, targetPos)`.
- **Столкновение.** `Collision(...)` перегружает `Explode(hitUnit, hitFeature, hitWeapon, impactPos, impactDir)`, вызывает `helper->Explosion(params)` и (если не `noExplode && !TraveledRange()`) `CProjectile::Collision()` → `Delete()`. Для hitscan `impactPos` выбирается по типу цели (`targetPos`, `unit->pos`, `feature->pos`, позиция владельца оружия), `impactDir = targetPos - startPos`.
- **Поджог фичи.** `Collision(CFeature*)` с вероятностью `weaponDef->fireStarter` вызывает `feature->StartFire()`.
- **Перехват.** `UpdateInterception` проверяет сближение с целью-снарядом; `ShieldRepulse(shieldPos, force, maxSpeed)` возвращает `0` (не отражён), `1` (зеркальное отражение у `CLaserProjectile`) или `2` (изменение скорости/направления); при `luaMoveCtrl=true` возвращается `0`. Подробнее — [interceptors.md](interceptors.md).

## Не-оружейные `CProjectile` и эффекты

### Обломки, flare и CEG-спавнер

| Класс | Файл | Назначение и проверенные детали |
|---|---|---|
| `CPieceProjectile` | `rts/Sim/Projectiles/PieceProjectile.*` | Отстреливаемая часть модели (`CProjectile(pos, speed, owner, true, false, true)`; `checkCol=false`, затем `checkCol \|= age > 10`). Флаги: `PF_Shatter=1`, `PF_Explode=2`, `PF_Fall=4` (не используется), `PF_Smoke=8`, `PF_Fire=16`, `PF_NONE=32`, `PF_NoCEGTrail=64`, `PF_NoHeatCloud=128`, `PF_Recursive=16384`. В конструкторе при `!(flags & PF_NoCEGTrail)` выбирает случайный piece-CEG владельца, испускает его и сохраняет `cegID` (если CEG нет — выставляет `PF_NoCEGTrail`). `Update`: гравитация (`speed.y += mygravity`), `speed *= 0.997`, позиция, вращение (`spinAngle += spinSpeed`), `age++`; если `PF_NoCEGTrail` не установлен — испускает CEG каждый кадр и выходит; иначе обновляет `PF_Fire`/`PF_Smoke` следы. `Collision(unit, feature)` при `PF_Explode` и попадании в юнит/фичу создаёт `CExplosionParams` с `DamageArray(modInfo.debrisDamage)`, `impactOnly=true`, `damageAreaOfEffect = debrisDamage * 0.5`, `craterAreaOfEffect = debrisDamage * 0.25`, `owner=owner()`; `PF_Smoke` создаёт `CSmokeTrailProjectile` только при `PF_NoCEGTrail`; при столкновении с землёй `Collision()` с вероятностью ~2/3 вызывает `CProjectile::Collision()` (удаление), иначе отскакивает от нормали. Обломок-фича не создаётся |
| `CFireProjectile` | `rts/Sim/Projectiles/FireProjectile.*` | Класс существует (`synced=true`), без `weapon`/`piece`; поля `ttl` (`emitTtl`), `emitPos`, `emitRadius`, `particleTime`, `particleSize`, `ageSpeed`, `subParticles`, `subParticles2`, `checkCol=false`, `alwaysVisible=true`. `Update` создаёт псевдочастицы, раз в 32 кадра наносит `DoDamage(DamageArray(30), ...)` юнитам в `emitRadius*2` и с шансом 20% (`if (rng <= 0.8) continue;`) вызывает `f->StartFire()` для фич; `deleteMe \|= ttl <= -particleTime`. **В `2026.11.11` поиск по `rts/` не находит ни одного места инстанцирования `CFireProjectile`**: `CFeature::StartFire` его не создаёт; класс можно считать неиспользуемым движком (`PARTIAL`: не рассчитывайте на огонь фичи через `CFireProjectile`) |
| `CFlareProjectile` | `rts/Sim/Projectiles/FlareProjectile.*` | Создаётся `CUnit::IncomingMissile` при `unitDef->canDropFlare` и соблюдении задержки `flareDelay`; `activateFrame`, `deathFrame = activateFrame + flareTime`; `flareSalvoSize`/`flareSalvoDelay`/`flareDropVector`/`flareEfficiency` управляют субснарядами; по достижении `activateFrame` позиционируется у владельца и переводит часть входящих ракет (`owner->incomingMissiles`) на себя с вероятностью `flareEfficiency` (`missile->SetTargetObject(this)`) |
| `CExpGenSpawner` | `rts/Sim/Projectiles/ExpGenSpawner.*` | Спавнит CEG через `delay` кадров; поля `delay` (int), `damage` (float), `explosionGenerator` (указатель на генератор); при `delay-- <= 0` вызывает `explosionGenerator->Explosion(...)` и `deleteMe=true`; `checkCol=false` |

### Визуальные эффекты и наземные вспышки

| Класс | Файл | Назначение |
|---|---|---|
| `CHeatCloudProjectile`, `CSmokeProjectile`, `CSmokeProjectile2`, `CSmokeTrailProjectile`, `CDirtProjectile`, `CBubbleProjectile`, `CExploSpikeProjectile`, `CBitmapMuzzleFlame`, `CTracerProjectile`, `CWakeProjectile`, `CWreckProjectile`, `CSpherePartProjectile`/`CSpherePartSpawner`, `CSimpleParticleSystem`, `CNanoProjectile`, `CRepulseGfx`, `CGeoSquareProjectile`, `CGeoThermSmokeProjectile`, `CShieldPartProjectile` | `rts/Rendering/Env/Particles/Classes/` | Визуальные эффекты (в основном `unsynced`), создаются `CStdExplosionGenerator`, CEG-спавнами, скриптами (`EmitSfx`) и рендером. Часть из них — `CExpGenSpawnable`-спавнаблы (см. [damage-explosions.md](damage-explosions.md)) |
| `CGroundFlash`, `CStandardGroundFlash`, `CSimpleGroundFlash`, `CSeismicGroundFlash` | `rts/Rendering/GroundFlash.h` | Наземные вспышки (взрывы, сейсмика); `CGroundFlash : CExpGenSpawnable`; `CStandardGroundFlash` используется CEG `groundflash`/`CStdExplosionGenerator` |

Точный список создаваемых классов и условий — `rts/Sim/Projectiles/` и `rts/Rendering/Env/Particles/Classes/`; см. также `inventory/source-files.json`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| В логе `4294967295` после `SpawnProjectile` | `WeaponDef::projectileType` не поддерживается фабрикой (нет projectile-класса) | Использовать тип с снарядом; см. таблицу выше |
| Снаряд невидим у hitscan-оружия | Это визуальный класс (`CBeamLaserProjectile`/`CLightningProjectile`); проверьте текстуры/`beamTTL`/`rgbColor` | Настраивать визуал тегами `BeamLaser`/`LightningCannon`; урон настраивается отдельно |
| `CFireProjectile` не создаёт огонь на фиче | Класс не инстанцируется в `2026.11.11` | Использовать Lua-таймеры/эффекты (`SetFeatureFireTime`, CEG) |
| Обломок части не появляется/не взрывается | Неверные `PF_*` флаги при `Explode` части | Сверить флаги `PF_Explode`/`PF_Smoke`/`PF_NoCEGTrail` и вызов `CUnitScript::Explode` |
| Тайловый луч не работает | `largeBeamLaser` не включён | Для `CLargeBeamLaserProjectile` задать `largeBeamLaser = true` и `tileLength`/`scrollSpeed` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - Конструктор `CWeaponProjectile` (`WeaponProjectile.cpp#L49-L187`): `projectileType` по умолчанию `WEAPON_BASE_PROJECTILE`; для hitscan — `hitscan=true`, `checkCol=false`, `useAirLos=true`; `validTextures[1..4]` из `weaponDef->visuals.texture1..4`; `target` — `CSolidObject` (`DEPENDENCE_WEAPONTARGET`) или `CWeaponProjectile` (`DEPENDENCE_INTERCEPTTARGET`, `po->SetBeingIntercepted(po->IsBeingIntercepted() || weaponDef->interceptSolo)`); `damages` — `DynDamageArray` оружия владельца (`owner->weapons[weaponNum]`) или `weaponDef->damages`; `cegID = params.cegID != -1u ? params.cegID : weaponDef->ptrailExplosionGeneratorID`.
    - `Explode` (`WeaponProjectile.cpp#L190-L230`): `damageArray = damages->GetDynamicDamages(startPos, impactPos)`; `gfxMod = weaponDef->noExplode ? 0.3f : 1.0f`; `impactOnly = weaponDef->impactOnly`; `ignoreOwner = weaponDef->noExplode || weaponDef->noSelfDamage`; `damageGround = true`; `projectileID = id`; при `noExplode && !TraveledRange()` взрыв не удаляет снаряд.
    - `UpdateInterception` (`WeaponProjectile.cpp#L300-L347`): при `owner()==nullptr` обновляет `targetPos = po->pos + po->speed`; hitscan — `ClosestPointOnLine(startPos, targetPos, po->pos).SqDistance(po->pos) < collisionSize²`; не-hitscan — `pos.SqDistance(po->pos) < damages->damageAreaOfEffect²`; при контакте вызывает `po->Collision(weapon)` (если есть валидное оружие владельца) или `po->Collision()`, затем свой `Collision()`.
    - `ShieldRepulse` переопределён в `CExplosiveProjectile`, `CLaserProjectile`, `CFlameProjectile`, `CMissileProjectile`, `CStarburstProjectile`, `CEmgProjectile`; при `luaMoveCtrl=true` возвращает `0`.
    - `CExplosiveProjectile::Update` (`ExplosiveProjectile.cpp#L52`); `CLaserProjectile::Update` (`LaserProjectile.cpp#L62`); `CMissileProjectile::Update` (`MissileProjectile.cpp#L136-L278`); `CTorpedoProjectile::Update` (`TorpedoProjectile.cpp#L100-L185`); `CStarburstProjectile`; `CEmgProjectile::Update` (`EmgProjectile.cpp#L45`).

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectileTypes.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectileTypes.h#L9)
    - [`rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectileFactory.cpp#L19`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectileFactory.cpp#L19)
    - [`rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectile.cpp#L190`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectile.cpp#L190)
    - [`rts/Sim/Projectiles/WeaponProjectiles/MissileProjectile.cpp#L136`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/MissileProjectile.cpp#L136)
    - [`rts/Sim/Projectiles/WeaponProjectiles/TorpedoProjectile.cpp#L100`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/TorpedoProjectile.cpp#L100)
    - [`rts/Sim/Projectiles/WeaponProjectiles/StarburstProjectile.cpp#L193`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/StarburstProjectile.cpp#L193)
    - [`rts/Sim/Projectiles/PieceProjectile.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/PieceProjectile.cpp#L38)
    - [`rts/Sim/Projectiles/FireProjectile.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/FireProjectile.cpp#L46)
    - [`rts/Sim/Projectiles/FlareProjectile.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/FlareProjectile.cpp#L31)
    - Статус: `VERIFIED_SOURCE`; `CFireProjectile` помечен `PARTIAL` (класс не инстанцируется в `2026.11.11`).

## Связанные материалы

- [Снаряды: как WeaponDef определяет снаряд](index.md) · [Жизненный цикл снаряда](lifecycle.md)
- [Взрывы и CEG](damage-explosions.md) · [Перехват и щиты](interceptors.md) · [Визуал снарядов](visuals.md)
- [Типы оружия](../weapons/weapon-types.md) · [Справочник WeaponDefs](../definitions/weapondefs/reference.md)

## Следующий шаг

Изучите, как снаряд создаётся, обновляется и удаляется, — переходите к [Жизненному циклу снаряда](lifecycle.md).
