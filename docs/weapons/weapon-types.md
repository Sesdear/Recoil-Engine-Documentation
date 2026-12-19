# Типы оружия

**Статус:** `VERIFIED_SOURCE` (`WeaponLoader.cpp#L100-L157`, `WeaponDef.cpp#L29-L44`, `#L460-L571`, классы `rts/Sim/Weapons/*`). `WeaponDef::type` задаётся тегом `weaponType` (по умолчанию `Cannon`). В `CWeaponLoader::LoadWeapon` класс выбирается по первым одному-двум символам `weaponDef->type` (регистрозависимо): `'C'`→`CCannon`, `'R'`→`CRifle`, `'M'+'e'`→`CMeleeWeapon`, `'M'+'i'`→`CMissileLauncher`, `'S'+'h'`→`CPlasmaRepulser`, `'S'+'t'`→`CStarburstLauncher`, `'F'`→`CFlameThrower`, `'A'`→`CBombDropper(useTorps=false)`, `'T'`→`CBombDropper(useTorps=true)` (если `owner->unitDef->canfly && !submissile`) иначе `CTorpedoLauncher`, `'L'+'a'`→`CLaserCannon`, `'L'+'i'`→`CLightningCannon`, `'B'`→`CBeamLaser`, `'E'`→`CEmgCannon`, `'D'`→`CDGunWeapon`; иначе — ошибка в лог и `CNoWeapon`. `WeaponDef::projectileType`/`defInterceptType` выбираются по `hashString(type.c_str())` в `WeaponDef.cpp#L460-L568`; используйте канонические имена.

## Сводная таблица

| `weaponType` | Класс `CWeapon` | `projectileType` | Снаряд | Назначение и особенности |
|---|---|---|---|---|
| `Cannon` | `CCannon` | `WEAPON_EXPLOSIVE_PROJECTILE` (bit 3) | `CExplosiveProjectile` | Баллистический снаряд с гравитацией, взрыв по цели/земле, навесная траектория `highTrajectory` |
| `LaserCannon` | `CLaserCannon` | `WEAPON_LASER_PROJECTILE` (bit 7) | `CLaserProjectile` | Небаллистический «болт»; урон по пути; `burnblow` по умолчанию `true` для LaserCannon (`WeaponDef.cpp#L412`) |
| `BeamLaser` | `CBeamLaser` | `WEAPON_BEAMLASER_PROJECTILE` (bit 1) или `WEAPON_LARGEBEAMLASER_PROJECTILE` (bit 6) при `largeBeamLaser=true` | `CBeamLaserProjectile`/`CLargeBeamLaserProjectile` | Hitscan-луч: урон наносится сразу в `CBeamLaser::FireInternal`, снаряд — только визуал (`ttl = beamTTL`); `beamtime` растягивает урон по времени, `beamburst` включает burst-механику |
| `MissileLauncher` | `CMissileLauncher` | `WEAPON_MISSILE_PROJECTILE` (bit 9) | `CMissileProjectile` | Ракета; `tracks`, `turnrate`, `trajectoryHeight`, `wobble`, `dance`, `smokeTrail`, `flighttime` |
| `TorpedoLauncher` | `CTorpedoLauncher` (надводный/подводный) или `CBombDropper(useTorps=true)` (если владелец `canFly && !submissile`) | `WEAPON_TORPEDO_PROJECTILE` (bit 11) | `CTorpedoProjectile` | Торпеда; `waterweapon` принудительно `true`; `submissile` позволяет действовать над водой; цель должна быть в воде (если не `submissile`) |
| `StarburstLauncher` | `CStarburstLauncher` | `WEAPON_STARBURST_PROJECTILE` (bit 10) | `CStarburstProjectile` | Вертикальный старт (`uptime`/`weaponTimer`), затем разворот к цели; `fixedLauncher`, `flighttime` |
| `AircraftBomb` | `CBombDropper(useTorps=false)` | `WEAPON_EXPLOSIVE_PROJECTILE` | `CExplosiveProjectile` | Бомба: наследует скорость самолёта, `noAutoTarget=true`, `onlyForward=true`, особый `TestRange` |
| `Flame` | `CFlameThrower` | `WEAPON_FLAME_PROJECTILE` (bit 5) | `CFlameProjectile` | Расширяющийся спрайт-факел; `sizeGrowth`, `flameGfxTime`; коллизия только часть жизни (`physLife`) |
| `LightningCannon` | `CLightningCannon` | `WEAPON_LIGHTNING_PROJECTILE` (bit 8) | `CLightningProjectile` | Hitscan-молния; урон сразу в `FireImpl`, снаряд визуальный (`beamTTL`); игнорирует воду при `!waterweapon` |
| `Melee` | `CMeleeWeapon` | нет снаряда | — | Наносит `DoDamage` цели в контакте; импульс основан на массе атакующего; `HaveFreeLineOfFire` всегда `true` |
| `DGun` | `CDGunWeapon` | `WEAPON_FIREBALL_PROJECTILE` (bit 4) | `CFireBallProjectile` | Устаревший (`deprecated` в `WeaponDef.cpp#L42`), огненный шар; `gravityAffected` — только для этого типа |
| `EmgCannon` | `CEmgCannon` | `WEAPON_EMG_PROJECTILE` (bit 2) | `CEmgProjectile` | Устаревший: спрайтовый снаряд с затуханием; `size` по умолчанию 3 |
| `Rifle` | `CRifle` | нет снаряда (hitscan trace в `FireImpl`) | — | Устаревший: мгновенный луч; `defInterceptType = 128`; `soundTrigger` по умолчанию true |
| `Shield` | `CPlasmaRepulser` | — | — | Не стреляет: поглощает/отражает снаряды; параметры `shield.*`; подробнее [interceptors-and-shields.md](interceptors-and-shields.md) |

Дополнительно: если `WeaponDef::isNulled` (имя `NOWEAPON`) — `CNoWeapon`; неизвестный тип — ошибка в лог и `CNoWeapon` (`WeaponLoader.cpp#L156-L157`).

## Детали по типам

### `Cannon`
- `CCannon::Init` вычисляет `gravity = mix(mapInfo->map.gravity, -myGravity, myGravity != 0)` и `highTrajectory` из `weaponDef->highTrajectory == 1`; в `SlowUpdate` при `highTrajectory == 2` берёт `owner->useHighTrajectory` ([`Cannon.cpp#L27-L39`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Cannon.cpp#L27), [`#L147-L152`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Cannon.cpp#L147)).
- TTL: `flighttime` (если >0), иначе при `burnblow` — предсказанное время полёта ± случайность, при bounce — с учётом отскоков, иначе `predict*2` ([`Cannon.cpp#L117-L146`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Cannon.cpp#L117)).
- `FireImpl` добавляет ошибку `SprayAngleExperience() + SalvoErrorExperience()`. `HaveFreeLineOfFire` проверяет параболическую траекторию.

### `LaserCannon`
- Длина болта `maxLength = duration * speed * GAME_SPEED` (`LaserProjectile.cpp#L47`); время жизни `ttl = mix(max(ttlreq, ttlmax), min(ttlreq, ttlmax), burnblow)`; при `burnblow=false` болт летит до `range` и гаснет (`laserHardStop`/`falloffRate`); при `hardstop=true` останавливается и втягивается (`LaserProjectile.cpp#L140-L156`).
- `range`/`projectileSpeed` квантуются по кадрам: `range = max(1, floor(range/projectileSpeed)) * projectileSpeed` (`LaserCannon.cpp`). Изменение скорости/дальности через Lua пересчитывает `range`.

### `BeamLaser`
- `CBeamLaser::Init` для `!beamburst` выставляет `salvoSize = max(1, int(beamtime * GAME_SPEED))`, `salvoDelay=0`, `salvoDamageMult = 1/salvoSize`; т.е. луч «держится» `beamtime` секунд, нанося долю урона за кадр. При `beamburst=true` `CBeamLaser::Init` не переопределяет `salvoSize`/`salvoDelay`/`salvoDamageMult`: используются обычные `burst`/`burstRate` из `WeaponDef`, а `beamtime` для расчёта `salvoSize` не применяется (`WeaponDef.cpp#L143-L144`).
- `FireInternal` делает до 5 трассировок `TraceRay` с отражением от repulser-щитов и водой; урон начисляется один раз в конце по `minIntensity`/затуханию `1 - curLength/(range*2)`, умножается на `salvoDamageMult`; создаёт `CBeamLaserProjectile` только для визуала (`ttl = beamTTL`). `sweepFire` включает свип между целями (`CBeamLaser::UpdateSweep`).

### `MissileLauncher`
- `startvelocity` — начальная скорость; `weaponacceleration` ускоряет до `weaponVelocity` (`projectilespeed`); `flighttime` — топливо/время жизни; после истечения — падение с `myGravity`.
- `trajectoryHeight` — дуга (доля дистанции как дополнительная высота; в `MissileProjectile`/`MissileLauncher`); `fixedLauncher=true` — старт по направлению ствола; `tracks=true` — наведение при `turnRate > 0`; `wobble`/`dance` — колебания.
- `CMissileProjectile::UpdateTargeting` отслеживает цель, если `tracks`; `smokeTrail` создаёт `CSmokeTrailProjectile` каждые `smokePeriod` кадров.

### `TorpedoLauncher`
- См. [units/unit-types-submarines.md](../units/unit-types-submarines.md) и [projectiles/projectile-classes.md](../projectiles/projectile-classes.md). `submissile=false`: надводный лаунчер бьёт только по подводным целям, подводный — только по подводным; `submissile=true`: торпеда может выходить над воду и подлодка может бить по надводным.

### `StarburstLauncher`
- Три стадии `CStarburstProjectile::UpdateTrajectory`: подъём `uptime` кадров с ускорением до `maxSpeed`, затем поворот к цели (если `turnToTarget`) с `turnRate` (по умолчанию `turnRate=0` → скорость поворота 0.06/кадр), затем финальная стадия с `tracking`; `distanceToTravel` (из `maxRange`) ограничивает дальность, по истечении топлива — падение с гравитацией. `flighttime` — время жизни.

### `AircraftBomb` / `CBombDropper`
- Особый `GetPredictedImpactTime`, `TestTarget` (не бьёт по подводным, если не торпеда), `TestRange` (цель должна быть впереди и под самолётом), `CanFire` игнорирует `angleGood` и `requestedDir` (`BombDropper.cpp#L80-L116`). `noAutoTarget=true` и `onlyForward=true` ставятся конструктором.

### `Flame`
- `CFlameProjectile`: скорость снаряда постоянна, к ней добавляется `spread`; радиус растёт на `sizeGrowth` за кадр; `physLife = 1/duration` (`CFlameProjectile::Update`, [`FlameProjectile.cpp#L55`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/FlameProjectile.cpp#L55)); `duration` = `flameGfxTime` (в `WeaponDef.cpp#L389-L391`).

### `LightningCannon`
- `CLightningCannon::FireImpl` использует `TraceRay`/`TraceRayShields`, сразу наносит урон `helper->Explosion` в точке попадания; создаёт `CLightningProjectile` с `ttl = beamTTL` для визуала. Если `!waterweapon`, луч останавливается на поверхности воды.

### `Melee`
- `CMeleeWeapon::FireImpl`: только если цель — юнит; `currentTarget.unit->DoDamage(*damages, wantedDir * owner->mass * damages->impulseFactor, ...)`. `onlyForward`/дистанция определяются обычными проверками; `impactOnly`/AoE не используются (урон идёт напрямую в цель).

### Устаревшие типы (`DGun`, `EmgCannon`, `Rifle`)
- Поддерживаются для совместимости (`WeaponDef.cpp#L41-L44` прямо рекомендует `Cannon`/`LaserCannon` вместо них). `DGun`: `CFireBallProjectile` с искрами; `gravityAffected` читается только в контексте `DGun` (см. `UnitDef`/`WeaponDef`, но в `CDGunWeapon::FireImpl` текущая реализация просто создаёт `ProjectileParams`). `EmgCannon`: спрайтовый снаряд с затуханием `intensity -= 0.1` после `ttl <= 0` (`EmgProjectile.cpp`). `Rifle`: мгновенный `TraceRay` + `DoDamage`/`Feature::DoDamage` с импульсом `CalcImpulseScale` (`Rifle.cpp`).

## Ссылки

- [`rts/Sim/Weapons/WeaponLoader.cpp#L100-L157`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponLoader.cpp#L100)
- [`rts/Sim/Weapons/WeaponDef.cpp#L29-L44`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L29)
- [`rts/Sim/Weapons/WeaponDef.cpp#L460-L568`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L460)
- [Снаряды: классы](../projectiles/projectile-classes.md) · [Примеры](examples.md)
