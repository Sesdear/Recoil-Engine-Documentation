# Осадная артиллерия и дальнобойные системы

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`Cannon.cpp`, `Weapon.cpp`, `WeaponDef.cpp`, `StarburstLauncher.cpp`, `BombDropper.cpp`). Практические рекомендации помечены как нежёсткие.

Осадный юнит — это дальнобойная установка: гаубица, ракетная батарея или бомбардировщик с тяжёлым оружием. Страница объясняет, какие типы `weaponType` подходят для таких систем, чем отличаются баллистические и самонаводящиеся снаряды и какие «подводные камни» встречаются при настройке.

## Классы вооружения

| Роль | `weaponType` | Класс оружия | Снаряд |
|---|---|---|---|
| Баллистическая пушка/гаубица | `Cannon` | `CCannon` | `CExplosiveProjectile` |
| Самонаводящаяся ракета большой дальности | `MissileLauncher` | `CMissileLauncher` | `CMissileProjectile` |
| Вертикальный старт (тактическая/стратегическая ракета) | `StarburstLauncher` | `CStarburstLauncher` | `CStarburstProjectile` |
| Бомбардировщик | `AircraftBomb` | `CBombDropper` (с `dropTorpedoes=false`) | `CExplosiveProjectile` |
| Торпеда с воздуха | `TorpedoLauncher` (владелец `canFly`, `submissile=false`) | `CBombDropper(useTorps=true)` | `CTorpedoProjectile` |

`WeaponLoader::LoadWeapon` выбирает класс по первым буквам `weaponDef->type` ([`WeaponLoader.cpp#L100`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponLoader.cpp#L100)); `WeaponDef::projectileType` задаётся в `WeaponDef.cpp#L490-L560` и далее в `WeaponProjectileFactory::LoadProjectile`.

## Основные настройки осадного юнита

- **`turret` и доворот корпуса.** Для дальнобойной артиллерии с ограниченным сектором (`turret=true`, `maxAngleDif` < 180) юнит вынужден доворачивать корпус; при `turret=false` (`onlyForward`) оружие стреляет только вперёд, а `CMobileCAI`/`CGroundMoveType` разворачивают юнит к цели. `stopToAttack`, `strafeToAttack` влияют на поведение `CMobileCAI` (`MobileCAI.cpp#L763`).
- **`maxRange`/`autoTargetRangeBoost`.** `UnitDef::maxWeaponRange` вычисляется по `WeaponDef::range` в `ParseWeaponsTable`; Lua `Spring.SetUnitMaxRange` меняет `unit->maxRange`, а `Spring.SetUnitWeaponState(unitID, weaponNum, "autoTargetRangeBoost", x)` расширяет зону автонаведения (нужно для баллистики, летящей дальше номинального `range`).
- **`manualfire=true`** делает оружие управляемым только `CMD_MANUALFIRE` (ручной выстрел по точке/цели) — типично для стратегических ракет/ядерных боеголовок. `stockpile=true` требует накопления боеприпасов: `stockpileTime` (сек на раунд), `CMD_STOCKPILE`, `Spring.GetUnitStockpile`.
- **Урон по площади и своим:** `noSelfDamage=true` не защищает союзников; для стрельбы вблизи своих используйте `avoidFriendly=true` (по умолчанию) и `collideFriendly` (для снаряда). `impactOnly=true` наносит урон только прямой цели.
- **Минимальной дальности (`minRange`) в `WeaponDef` нет** (в `inventory/weapondefs.json` среди 182 тегов отсутствует). Ограничение «мёртвой зоны» достигается `maxAngle`/`maxFireAngle`, `turret=false` с сектором, `cylinderTargeting`, скриптом `AimWeapon`/`BlockShot` или гаджетом `AllowWeaponTarget`.
- **Дуга и препятствия:** для `Cannon` `avoidGround=true` проверяет траекторию; для `MissileLauncher` с `trajectoryHeight > 0` `HaveFreeLineOfFire` использует приближённую кривую погони (Heun) и не проверяет последние `damageAreaOfEffect` элмо (`MissileLauncher.cpp#L69-L260`). Для `StarburstLauncher` `HaveFreeLineOfFire` смотрит только начальный конус 100 элмо по вертикали/`weaponDir`.
- **`commandfire`** (`manualfire`) также отключает автоматическое наведение (см. `WeaponDef::noAutoTarget` в `WeaponDef.cpp#L571`).

## Пример: гаубица и тактическая ракета

```lua
-- weapons/heavy_howitzer.lua (иллюстративно, не запускалось)
return {
    heavy_howitzer = {
        name        = "heavy_howitzer",
        weaponType  = "Cannon",
        turret      = true,
        range       = 900,
        weaponVelocity = 480,
        reloadTime  = 6.0,
        accuracy    = 350,
        sprayAngle  = 300,
        damage      = { default = 420, heavy = 520, building = 300 },
        areaOfEffect = 64,
        edgeEffectiveness = 0.35,
        craterAreaOfEffect = 96,
        highTrajectory = 2,
        trajectoryHeight = 0,
        avoidFriendly = true,
        avoidFeature  = true,
        avoidGround   = false,
        soundStart  = "howitzer_fire",
        soundHitDry = "howitzer_hit",
        explosionGenerator = "custom:howitzer_impact",
        customParams = { role = "artillery" },
    },
}
```

```lua
-- units/howitzer.lua (иллюстративно; фрагмент)
local unitDef = {
    name          = "howitzer",
    objectName    = "starter_tank.s3o", -- замените на свою модель в objects3d/
    movementClass = "ground_small",
    canMove       = true,
    speed         = 24,
    maxAcc        = 0.06,
    maxDec        = 0.08,
    turnRate      = 500,
    turnInPlace   = true,
    footprintX    = 2,
    footprintZ    = 2,
    health        = 900,
    metalCost     = 400,
    energyCost    = 300,
    buildTime     = 25,
    highTrajectory = 2,
    stopToAttack  = true,
    weapons = {
        [1] = { name = "heavy_howitzer", maxAngleDif = 120, mainDir = { 0, 0, 1 } },
    },
}
return { howitzer = unitDef }
```

### Проверка дальности и наведения

```lua
local function EnableAutoTargetBoost(unitID, weaponNum, range)
    Spring.SetUnitWeaponState(unitID, weaponNum, "autoTargetRangeBoost", range)
end

local function ManualFire(unitID, x, y, z)
    Spring.GiveOrderToUnit(unitID, CMD.MANUALFIRE, { x, y, z }, 0)
end
```

В игре проверьте: наведение по цели на пределе `range`, поведение на ближней дистанции (если нужно ограничить мёртвую зону — через сектор/скрипт), отсутствие урона по своим при стрельбе рядом (`avoidFriendly`). `Spring.GetUnitWeaponState(unitID, 1, "range")` и `GetUnitMoveTypeData` помогают увидеть фактические параметры.

## Стратегические/тактические ракеты

- **`StarburstLauncher`:** вертикальный подъём `weaponTimer` (`uptime`, секунды), затем поворот к цели с `turnRate` (`turnrate`, COB-угловые единицы/с) при `tracks=true`; `flighttime` — время жизни; `fixedLauncher=true` — старт строго по направлению дула. `range` считается как `range + ydiff * heightmod` (`StarburstLauncher::GetRange2D`). `StarburstLauncher` создаёт `CStarburstProjectile`, который имеет три стадии: подъём (`uptime`), разворот к цели, полёт к цели; по истечении топлива/`flighttime` падает под гравитацией. `canAttackGround` и `avoid*` работают как у других.
- **`MissileLauncher`:** `tracks` (самонаведение, требует `turnRate > 0`), `wobble`/`dance`/`trajectoryHeight` (дуга), `flighttime`, `startvelocity`, `weaponacceleration`; при `flighttime` истечении теряет топливо и падает (`myGravity`). `fixedLauncher=true` — старт по направлению `weaponDir`, иначе по направлению на цель (с учётом `trajectoryHeight`).
- **Interceptor-ракеты** (`interceptor` > 0, `coverageRange`/`coverage`): зенитные перехватчики, см. [weapons/interceptors-and-shields.md](../weapons/interceptors-and-shields.md).
- **`AircraftBomb`:** `CBombDropper` не стреляет вперёд: бомба наследует скорость самолёта (`owner->speed + dif`) и падает с гравитацией; `TestRange` проверяет, что цель впереди/под самолётом и время падения позволяет сбросить бомбу (`BombDropper.cpp#L93-L116`); `manualfire`/`noAutoTarget=true` у `CBombDropper` (он всегда `noAutoTarget`, наводится по наземной цели через `CMobileCAI`/`CAirCAI`).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Снаряд не наводится/не стреляет | `manualfire`/`commandfire=true` требует `CMD_MANUALFIRE` | Отправьте `CMD.MANUALFIRE` или отключите `manualfire` |
| `tracks=true` у ракеты не работает | `turnRate = 0` или слишком мал | Задайте `turnRate > 0` (в COB-единицах/с) и проверьте `WeaponDefs[id].turnRate` |
| `minRange` в `WeaponDef` не действует | Такого тега нет | Ограничивайте сектором (`maxAngle`/`turret=false`/`maxFireAngle`), `cylinderTargeting`, скриптом или `AllowWeaponTarget` |
| Артиллерия стреляет ближе номинальной дальности | Баллистика `Cannon` зависит от высоты, `myGravity`, `weaponVelocity`; `autoTargetRangeBoost` не задан | Увеличьте `weaponVelocity`/`range`, задайте `autoTargetRangeBoost`; проверьте `heightBoostFactor`/`heightmod` |
| Стратегическая ракета не летит по прямой | `fixedLauncher`/`tracks`/`trajectoryHeight` влияют на старт | Настройте `tracks`, `fixedLauncher`, `trajectoryHeight`, `turnRate` |
| Урон по своим при выстреле рядом | `avoidFriendly=false` или `collideFriendly` не задан | Включите `avoidFriendly = true`; помните, что `noSelfDamage` не защищает союзников |
| `stockpile` работает не так | Движок поддерживает stockpile только для первого stockpile-оружия юнита; `stockpileTime=0` останавливает производство | Проверьте порядок оружий и `stockpileTime` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **Баллистика `Cannon`.**

    - `weaponVelocity` (`projectilespeed`, elmo/s), `weaponacceleration` (elmo/s², по умолчанию 0 — постоянная скорость), `myGravity` (0 — гравитация карты `mapInfo->map.gravity`; иначе `-myGravity`), `flighttime` (TTL; если 0 — `CCannon::FireImpl` считает TTL по времени полёта/`burnblow`/bounce).
    - `CCannon::CalcWantedDir` решает баллистическую задачу для выстрела в `currentTargetPos` с учётом `highTrajectory` (`0` низкая, `1` высокая, `2` наследовать `owner->useHighTrajectory`, `Cannon.cpp#L36`, `#L149`). Выбор низкой/высокой ветви меняет знак корня в формуле; настильность/высокая дуга — только при достаточной скорости (`projectileSpeed`) и `heightBoostFactor`/`heightmod` для расчёта дальности.
    - `burnblow` (`selfExplode` в `WeaponDef`) — для `Cannon` означает взрыв при достижении цели (иначе продолжает падать/лететь после промаха). `noExplode=true` — не удаляется при взрыве, продолжает лететь и взрываться (осторожно: умножает урон); `noSelfDamage=true` — не наносит урон владельцу (иначе `ignoreOwner=false`).
    - `avoidFriendly`/`avoidFeature`/`avoidNeutral`/`avoidGround`/`avoidCloaked` — проверки `CCannon::HaveFreeLineOfFire` (`Cannon.cpp#L43`): траектория проверяется `CGround::TrajectoryGroundCol` (последние ~1/16 дистанции игнорируются) и `TraceRay::TestTrajectoryCone`; для навесной стрельбы через препятствия эти флаги обычно выключают или увеличивают угол.
    - `areaOfEffect` (`damageAreaOfEffect`) — диаметр в элмо (не радиус!), `edgeEffectiveness` — степень спада урона к краю (`0` — линейный, `1` — без спада ядра), `craterAreaOfEffect` — диаметр воронки, `impulseFactor`/`impulseBoost`.
    - `targetBorder` (`-1..1`) — стрельба в край/центр коллизионного объёма цели; `cylinderTargeting` — цилиндрическая зона поражения; `heightmod` — вытягивание зоны наведения по вертикали; `range` — максимальная дальность наведения (баллистическая дальность может быть меньше/больше в зависимости от высоты).
    - `accuracy`/`sprayAngle`/`movingAccuracy`/`targetMoveError`/`leadLimit`/`predictBoost` — ошибки наведения/упреждения; `ownerExpAccWeight` — улучшение точности с опытом (по умолчанию 0).

    **Тип-специфичные детали.** `WeaponLoader::LoadWeapon` выбирает класс по `weaponDef->type` (`WeaponLoader.cpp#L100`); `projectileType` выставляется в `WeaponDef.cpp#L490-L560`. `StarburstLauncher` — см. [StarburstLauncher.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/StarburstLauncher.cpp#L31), `MissileLauncher` — [MissileLauncher.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/MissileLauncher.cpp#L38), `BombDropper` — [BombDropper.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/BombDropper.cpp#L80). `StarburstLauncher::GetRange2D` учитывает `heightmod`; `CBombDropper` устанавливает `onlyForward=true`, `doTargetGroundPos=true`, `noAutoTarget=true` (`BombDropper.cpp#L36-L42`).

    **Примечание о `gravityAffected`:** `gravityAffected` описан в `WeaponDef.cpp#L120` как тег только для `DGun`; для `Cannon` гравитация всегда применяется (`CCannon::Init` устанавливает `gravity = mix(map info, -myGravity, myGravity != 0)`). Не полагайтесь на `gravityAffected` для пушки.

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Weapons/Cannon.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Cannon.cpp#L43)
    - [`rts/Sim/Weapons/StarburstLauncher.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/StarburstLauncher.cpp#L31)
    - [`rts/Sim/Weapons/MissileLauncher.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/MissileLauncher.cpp#L38)
    - [`rts/Sim/Weapons/BombDropper.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/BombDropper.cpp#L80)
    - [`rts/Sim/Weapons/WeaponDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L106)
    - Примеры `heavy_howitzer`/`howitzer` иллюстративные, не запускались; `starter_tank.s3o`/`ground_small` взяты из `examples/templates/rts-starter` (загрузка шаблона подтверждена headless-логом).

## Связанные материалы

- [Оружие: виды](../weapons/weapon-types.md) · [Оружие: наведение](../weapons/targeting-and-aiming.md) · [Оружие: перезарядка и точность](../weapons/reload-burst-accuracy.md)
- [Перехватчики и щиты](../weapons/interceptors-and-shields.md) · [Урон и броня](../weapons/damage-and-armor.md) · [Снаряды](../projectiles/index.md)
- [WeaponDefs: определения](../definitions/weapondefs/index.md) · [Справочник WeaponDef](../definitions/weapondefs/reference.md)
- [Танки](unit-types-tanks.md) · [Самолёты](unit-types-aircraft.md) · [Примеры оружия](../weapons/examples.md)

## Следующий шаг

Перейдите к [самолётам](unit-types-aircraft.md) или [анимациям выстрела](../animations/events-callins.md).
