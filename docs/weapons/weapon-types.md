# Типы оружия

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`WeaponLoader.cpp`, `WeaponDef.cpp`, классы `rts/Sim/Weapons/*`). `weaponType` задаёт и класс `CWeapon`, и тип создаваемого снаряда.

Страница помогает выбрать `weaponType` для нового оружия и понять, чем один тип отличается от другого. Если вы только начинаете, сначала прочитайте [Оружие: как добавить пушку юниту](index.md).

## Как тип выбирает класс

`weaponType` — регистрозависимая строка в `WeaponDef`; по умолчанию `"Cannon"`. В `CWeaponLoader::LoadWeapon` класс выбирается по первым одному-двум символам `weaponDef->type`:

| `weaponType` | Класс `CWeapon` | `projectileType` | Снаряд | Назначение и особенности |
|---|---|---|---|---|
| `Cannon` | `CCannon` | `WEAPON_EXPLOSIVE_PROJECTILE` (bit 3) | `CExplosiveProjectile` | Баллистический снаряд с гравитацией, взрыв по цели/земле, навесная траектория `highTrajectory` |
| `LaserCannon` | `CLaserCannon` | `WEAPON_LASER_PROJECTILE` (bit 7) | `CLaserProjectile` | Небаллистический «болт»; урон по пути; `burnblow` по умолчанию `true` для LaserCannon (`WeaponDef.cpp`) |
| `BeamLaser` | `CBeamLaser` | `WEAPON_BEAMLASER_PROJECTILE` (bit 1) или `WEAPON_LARGEBEAMLASER_PROJECTILE` (bit 6) при `largeBeamLaser=true` | `CBeamLaserProjectile` / `CLargeBeamLaserProjectile` | Hitscan-луч: урон наносится сразу в `CBeamLaser::FireInternal`, снаряд — только визуал (`ttl = beamTTL`); `beamtime` растягивает урон по времени, `beamburst` включает burst-механику |
| `MissileLauncher` | `CMissileLauncher` | `WEAPON_MISSILE_PROJECTILE` (bit 9) | `CMissileProjectile` | Ракета; `tracks`, `turnrate`, `trajectoryHeight`, `wobble`, `dance`, `smokeTrail`, `flighttime` |
| `TorpedoLauncher` | `CTorpedoLauncher` (надводный/подводный) или `CBombDropper(useTorps=true)` (если владелец `canFly && !submissile`) | `WEAPON_TORPEDO_PROJECTILE` (bit 11) | `CTorpedoProjectile` | Торпеда; `waterweapon` принудительно `true`; `submissile` позволяет действовать над водой; цель должна быть в воде (если не `submissile`) |
| `StarburstLauncher` | `CStarburstLauncher` | `WEAPON_STARBURST_PROJECTILE` (bit 10) | `CStarburstProjectile` | Вертикальный старт (`uptime`/`weaponTimer`), затем разворот к цели; `fixedLauncher`, `flighttime` |
| `AircraftBomb` | `CBombDropper(useTorps=false)` | `WEAPON_EXPLOSIVE_PROJECTILE` | `CExplosiveProjectile` | Бомба: наследует скорость самолёта, `noAutoTarget=true`, `onlyForward=true`, особый `TestRange` |
| `Flame` | `CFlameThrower` | `WEAPON_FLAME_PROJECTILE` (bit 5) | `CFlameProjectile` | Расширяющийся спрайт-факел; `sizeGrowth`, `flameGfxTime`; коллизия только часть жизни (`physLife`) |
| `LightningCannon` | `CLightningCannon` | `WEAPON_LIGHTNING_PROJECTILE` (bit 8) | `CLightningProjectile` | Hitscan-молния; урон сразу в `FireImpl`, снаряд визуальный (`beamTTL`); игнорирует воду при `!waterweapon` |
| `Melee` | `CMeleeWeapon` | нет снаряда | — | Наносит `DoDamage` цели в контакте; импульс основан на массе атакующего; `HaveFreeLineOfFire` всегда `true` |
| `DGun` | `CDGunWeapon` | `WEAPON_FIREBALL_PROJECTILE` (bit 4) | `CFireBallProjectile` | Устаревший (`deprecated` в `WeaponDef.cpp`), огненный шар; `gravityAffected` — только для этого типа |
| `EmgCannon` | `CEmgCannon` | `WEAPON_EMG_PROJECTILE` (bit 2) | `CEmgProjectile` | Устаревший: спрайтовый снаряд с затуханием; `size` по умолчанию 3 |
| `Rifle` | `CRifle` | нет снаряда (hitscan trace в `FireImpl`) | — | Устаревший: мгновенный луч; `defInterceptType = 128`; `soundTrigger` по умолчанию true |
| `Shield` | `CPlasmaRepulser` | — | — | Не стреляет: поглощает/отражает снаряды; параметры `shield.*`; подробнее [interceptors-and-shields.md](interceptors-and-shields.md) |

Дополнительно:

- если `WeaponDef::isNulled` (имя `NOWEAPON`) — создаётся `CNoWeapon`;
- неизвестный тип — ошибка в лог и `CNoWeapon` (`WeaponLoader.cpp`);
- `NOWEAPON` часто используется как заглушка для `explodeas`/`selfdestructas`, чтобы движок не ругался на отсутствие определения (так сделано в `rts-starter` и проектах 05/06).

## Поведение по типам

### `Cannon`

- Баллистический снаряд: летит с гравитацией и взрывается при попадании в цель, фичу или землю.
- `highTrajectory`: `0` — низкая траектория, `1` — высокая, `2` — переключатель для игрока (нужен `UnitDef.highTrajectory = 2`).
- `flighttime` ограничивает время жизни; при `burnblow` снаряд взрывается при достижении цели, иначе может упасть.
- `trajectoryHeight` для `Cannon` не используется; высота дуги задаётся баллистикой.

### `LaserCannon`

- Небаллистический болт, летит по прямой; урон наносится по пути.
- Визуальная длина болта зависит от `duration`, `weaponVelocity` и `GAME_SPEED`; `burnblow` по умолчанию `true` — болт взрывается у цели/на максимальной дальности.
- `hardstop = true` — на максимальной дальности болт останавливается и втягивается; `hardstop = false` — продолжает лететь и гаснет по `falloffRate`.
- `duration`, `thickness`, `coreThickness`, `rgbColor`, `rgbColor2` — визуальные параметры (см. [projectiles/visuals.md](../projectiles/visuals.md)).

### `BeamLaser`

- Hitscan-луч: урон наносится сразу при выстреле, а `CBeamLaserProjectile` служит визуалом (`beamTTL` — сколько кадров держится спрайт).
- Без `beamburst` луч «держится» `beamtime` секунд и распределяет урон по времени; при `beamburst = true` используются обычные `burst`/`burstRate`, а `beamtime` фактически равен одному кадру.
- `largeBeamLaser = true` включает тайловую текстуру (`tileLength`, `scrollSpeed`, `pulseSpeed`) и отдельный класс снаряда.
- `sweepFire = true` позволяет продолжать стрельбу между целями при переприцеливании; подробность — в [reload-burst-accuracy.md](reload-burst-accuracy.md).
- `minIntensity` ограничивает спад урона к максимальной дальности.

### `MissileLauncher`

- Ракета разгоняется от `startvelocity` до `weaponVelocity` с ускорением `weaponacceleration`; `flighttime` — запас топлива/время жизни.
- `tracks = true` включает наведение на цель, но требует `turnrate > 0`; `trajectoryHeight` задаёт дугу, `wobble`/`dance` — колебания.
- `fixedLauncher = true` — старт по направлению ствола, а не сразу к цели.
- `smokeTrail`, `smokePeriod`, `smokeTime`, `smokeSize`, `smokeColor` и `cegTag` управляют шлейфом.

### `TorpedoLauncher`

- Торпеда; `waterweapon` принудительно `true`.
- `submissile = false` (по умолчанию): надводный лаунчер бьёт только по подводным целям, подводный — по подводным; торпеда не выходит из воды.
- `submissile = true`: торпеда может выходить над водой, а подлодка — стрелять по надводным целям.
- Класс оружия зависит от владельца: у летающего юнита (`canFly && !submissile`) используется `CBombDropper` с торпедами, иначе `CTorpedoLauncher`.
- Морские подробности — [units/unit-types-submarines.md](../units/unit-types-submarines.md).

### `StarburstLauncher`

- Три стадии: вертикальный подъём (`uptime`/`weaponTimer`), поворот к цели с `turnrate`, финальный полёт с наведением (`tracking`).
- `distanceToTravel` (из `maxRange`) ограничивает дальность; после выработки топлива (`flighttime`) снаряд падает с гравитацией.
- `fixedLauncher` — старт по направлению пусковой части.

### `AircraftBomb`

- Бомба наследует скорость самолёта; у неё `noAutoTarget = true` и `onlyForward = true`.
- Цель должна быть впереди и под самолётом (особый `TestRange`); бомба не бьёт по подводным целям, если это не торпеда.

### `Flame`

- Расширяющийся спрайт-факел; радиус растёт на `sizeGrowth` за кадр.
- `duration` задаётся через `flameGfxTime` (по умолчанию `1.2`) и определяет время жизни коллизий (`physLife`).
- Скорость снаряда постоянна, к ней добавляется `spread`.

### `LightningCannon`

- Hitscan-молния: урон наносится сразу через `Explosion` в точке попадания, `CLightningProjectile` — визуальный спрайт с временем жизни `beamTTL`.
- Если `waterweapon = false`, луч останавливается на поверхности воды.

### `Melee`

- Атакует цель в контакте: если цель — юнит, наносит `DoDamage`; импульс основан на массе атакующего.
- `onlyForward` и дистанция проверяются обычными правилами; `impactOnly`/AoE не используются.

### Устаревшие типы (`DGun`, `EmgCannon`, `Rifle`)

- Поддерживаются для совместимости; `WeaponDef.cpp` рекомендует `Cannon`/`LaserCannon` вместо них.
- `DGun` — `CFireBallProjectile` с искрами; `gravityAffected` читается только для этого типа.
- `EmgCannon` — спрайтовый снаряд с затуханием `intensity -= 0.1` после `ttl <= 0`; `size` по умолчанию `3`.
- `Rifle` — мгновенный `TraceRay` + `DoDamage` с импульсом; `soundTrigger` по умолчанию `true`.

## Типичные ошибки

| Симптом | Причина | Как исправить |
|---|---|---|
| В логе `unknown weapon-type`, оружие не стреляет | Опечатка или неверный регистр `weaponType` | Использовать точные имена из таблицы выше |
| `Cannon` стреляет слишком далеко/близко по высоте | Не учтены `highTrajectory`, `heightmod`, `gravity` карты | Проверить `highTrajectory` в `WeaponDef` и `UnitDef`, а также `heightmod` |
| `BeamLaser` не стреляет очередями | Обычный `burst` не действует без `beamburst = true` | Включить `beamburst` или использовать `beamtime` |
| `MissileLauncher` не наводится | `tracks = true` при `turnrate = 0` | Задать `turnrate > 0` |
| `TorpedoLauncher` не бьёт по цели на суше/над водой | `submissile = false` ограничивает торпеду водой | Понимать ограничение или включить `submissile = true` (если это допустимо для баланса) |
| `AircraftBomb` не сбрасывается на цель сзади | Бомба летит только вперёд/под самолёт | Целиться с заходом; не использовать как турельное оружие |
| `Melee` не наносит урон по площади | Тип бьёт только по цели в контакте | Для AoE выбрать `Cannon`/`Flame`/другой тип |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    Выбор класса (`WeaponLoader.cpp#L100-L157`): по `weaponDef->type[0]` и `[1]` — `'C'` → `CCannon`, `'R'` → `CRifle`, `'M'+'e'` → `CMeleeWeapon`, `'M'+'i'` → `CMissileLauncher`, `'S'+'h'` → `CPlasmaRepulser`, `'S'+'t'` → `CStarburstLauncher`, `'F'` → `CFlameThrower`, `'A'` → `CBombDropper(useTorps=false)`, `'T'` → `CBombDropper(useTorps=true)` при `owner->unitDef->canfly && !submissile` иначе `CTorpedoLauncher`, `'L'+'a'` → `CLaserCannon`, `'L'+'i'` → `CLightningCannon`, `'B'` → `CBeamLaser`, `'E'` → `CEmgCannon`, `'D'` → `CDGunWeapon`; иначе ошибка и `CNoWeapon`. `WeaponDef::projectileType`/`defInterceptType` вычисляются по `hashString(type.c_str())` в `WeaponDef.cpp#L460-L568`.

    **`CCannon`:** `CCannon::Init` вычисляет `gravity = mix(mapInfo->map.gravity, -myGravity, myGravity != 0)` и `highTrajectory` из `weaponDef->highTrajectory == 1`; в `SlowUpdate` при `highTrajectory == 2` берёт `owner->useHighTrajectory` ([`Cannon.cpp#L27-L39`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Cannon.cpp#L27), [`#L147-L152`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Cannon.cpp#L147)). TTL: `flighttime` (если >0), иначе при `burnblow` — предсказанное время полёта ± случайность, при bounce — с учётом отскоков, иначе `predict*2` ([`Cannon.cpp#L117-L146`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Cannon.cpp#L117)). `FireImpl` добавляет ошибку `SprayAngleExperience() + SalvoErrorExperience()`. `HaveFreeLineOfFire` проверяет параболическую траекторию.

    **`CLaserCannon`:** длина болта `maxLength = duration * speed * GAME_SPEED` (`LaserProjectile.cpp#L47`); время жизни `ttl = mix(max(ttlreq, ttlmax), min(ttlreq, ttlmax), burnblow)`; при `burnblow=false` болт летит до `range` и гаснет (`laserHardStop`/`falloffRate`); при `hardstop=true` останавливается и втягивается (`LaserProjectile.cpp#L140-L156`). `range`/`projectileSpeed` квантуются по кадрам: `range = max(1, floor(range/projectileSpeed)) * projectileSpeed` (`LaserCannon.cpp`). Изменение скорости/дальности через Lua пересчитывает `range`.

    **`CBeamLaser`:** `CBeamLaser::Init` для `!beamburst` выставляет `salvoSize = max(1, int(beamtime * GAME_SPEED))`, `salvoDelay=0`, `salvoDamageMult = 1/salvoSize`; при `beamburst=true` `CBeamLaser::Init` не переопределяет `salvoSize`/`salvoDelay`/`salvoDamageMult`: используются обычные `burst`/`burstRate` из `WeaponDef`, а `beamtime` для расчёта `salvoSize` не применяется (`WeaponDef.cpp#L143-L144`). `FireInternal` делает до 5 трассировок `TraceRay` с отражением от repulser-щитов и водой; урон начисляется один раз в конце по `minIntensity`/затуханию `1 - curLength/(range*2)`, умножается на `salvoDamageMult`; создаёт `CBeamLaserProjectile` только для визуала (`ttl = beamTTL`). `sweepFire` включает свип между целями (`CBeamLaser::UpdateSweep`).

    **`CMissileLauncher`:** `startvelocity` — начальная скорость; `weaponacceleration` ускоряет до `weaponVelocity` (`projectilespeed`); `flighttime` — топливо/время жизни; после истечения — падение с `myGravity`. `trajectoryHeight` — дуга (доля дистанции как дополнительная высота; в `MissileProjectile`/`MissileLauncher`); `fixedLauncher=true` — старт по направлению ствола; `tracks=true` — наведение при `turnRate > 0`; `wobble`/`dance` — колебания. `CMissileProjectile::UpdateTargeting` отслеживает цель, если `tracks`; `smokeTrail` создаёт `CSmokeTrailProjectile` каждые `smokePeriod` кадров.

    **`CTorpedoLauncher`:** `submissile=false`: надводный лаунчер бьёт только по подводным целям, подводный — только по подводным; `submissile=true`: торпеда может выходить над воду и подлодка может бить по надводным. См. [units/unit-types-submarines.md](../units/unit-types-submarines.md) и [projectiles/projectile-classes.md](../projectiles/projectile-classes.md).

    **`CStarburstLauncher`:** три стадии `CStarburstProjectile::UpdateTrajectory`: подъём `uptime` кадров с ускорением до `maxSpeed`, затем поворот к цели (если `turnToTarget`) с `turnRate` (по умолчанию `turnRate=0` → скорость поворота 0.06/кадр), затем финальная стадия с `tracking`; `distanceToTravel` (из `maxRange`) ограничивает дальность, по истечении топлива — падение с гравитацией. `flighttime` — время жизни.

    **`CBombDropper`:** особый `GetPredictedImpactTime`, `TestTarget` (не бьёт по подводным, если не торпеда), `TestRange` (цель должна быть впереди и под самолётом), `CanFire` игнорирует `angleGood` и `requestedDir` (`BombDropper.cpp#L80-L116`). `noAutoTarget=true` и `onlyForward=true` ставятся конструктором.

    **`CFlameProjectile`:** скорость снаряда постоянна, к ней добавляется `spread`; радиус растёт на `sizeGrowth` за кадр; `physLife = 1/duration` (`CFlameProjectile::Update`, [`FlameProjectile.cpp#L55`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/FlameProjectile.cpp#L55)); `duration` = `flameGfxTime` (в `WeaponDef.cpp#L389-L391`).

    **`CLightningCannon`:** `CLightningCannon::FireImpl` использует `TraceRay`/`TraceRayShields`, сразу наносит урон `helper->Explosion` в точке попадания; создаёт `CLightningProjectile` с `ttl = beamTTL` для визуала. Если `!waterweapon`, луч останавливается на поверхности воды.

    **`CMeleeWeapon`:** `FireImpl`: только если цель — юнит; `currentTarget.unit->DoDamage(*damages, wantedDir * owner->mass * damages->impulseFactor, ...)`. `onlyForward`/дистанция определяются обычными проверками; `impactOnly`/AoE не используются (урон идёт напрямую в цель).

    **Устаревшие:** `DGun` — `CFireBallProjectile` с искрами; `gravityAffected` читается только в контексте `DGun` (`CDGunWeapon::FireImpl` создаёт `ProjectileParams`). `EmgCannon` — спрайтовый снаряд с затуханием `intensity -= 0.1` после `ttl <= 0` (`EmgProjectile.cpp`). `Rifle` — мгновенный `TraceRay` + `DoDamage`/`Feature::DoDamage` с импульсом `CalcImpulseScale` (`Rifle.cpp`).

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Weapons/WeaponLoader.cpp#L100-L157`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponLoader.cpp#L100)
    - [`rts/Sim/Weapons/WeaponDef.cpp#L29-L44`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L29)
    - [`rts/Sim/Weapons/WeaponDef.cpp#L460-L568`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L460)
    - [`rts/Sim/Weapons/Cannon.cpp#L27-L39`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Cannon.cpp#L27), [`#L117-L146`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Cannon.cpp#L117), [`#L147-L152`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Cannon.cpp#L147)
    - [`rts/Sim/Projectiles/WeaponProjectiles/FlameProjectile.cpp#L55`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/FlameProjectile.cpp#L55)
    - Статус: `VERIFIED_SOURCE`; примеры типов сверены с проектами [05-first-weapon-unit](../projects/05-first-weapon-unit.md) (`LaserCannon`), [06-tank-rotating-turret](../projects/06-tank-rotating-turret.md) (`Cannon`), [15-game-hud](../projects/15-game-hud.md) и [18-detection-system](../projects/18-detection-system.md) (`LaserCannon`).

## Связанные материалы

- [Оружие: как добавить пушку юниту](index.md) · [Как составить WeaponDef](weapon-definition-guide.md)
- [Наведение и выбор цели](targeting-and-aiming.md) · [Урон, броня, AoE](damage-and-armor.md)
- [Классы снарядов](../projectiles/projectile-classes.md) · [Визуал снарядов](../projectiles/visuals.md)
- [Перехватчики и щиты](interceptors-and-shields.md)

## Следующий шаг

Разберитесь, как движок выбирает цель и наводит оружие, — переходите к [Наведению и выбору цели](targeting-and-aiming.md).
