# Баллистика снарядов

Страница объясняет, как в Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) летают снаряды: гравитация и интегрирование, типы оружия (`Cannon`, ракеты, торпеды, `Starburst`, лазеры, бомбы), взрывы и управление из Lua. Сначала — практическая настройка и проверка, затем — подробные формулы и внутреннее устройство.

## Что это такое

Любой снаряд в движке — объект `CProjectile` с позицией `pos`, скоростью `speed` (`float4`, `.w` — модуль скорости), направлением `dir`, гравитацией `mygravity`, временем жизни `ttl`, радиусом `radius` и ссылкой на `weaponDef`. Большинство снарядов обновляются простым интегрированием Эйлера раз в игровой кадр:

```text
speed += UpVector * mygravity;   // эльмы/кадр²
pos   += speed;                  // эльмы/кадр
```

Поверх этого типа снаряда (`WeaponDef.projectileType`) добавляют собственное поведение: баллистический расчёт угла для `Cannon`, наведение и разгон ракет, три стадии `Starburst`, постоянную скорость лазеров, взрыв и отскоки.

## Зачем это нужно

- **Артиллерия (`Cannon`)** — стреляет по параболе с учётом разницы высот, умеет высокую/низкую траекторию (`highTrajectory`), переопределяет гравитацию через `myGravity`.
- **Ракеты (`MissileLauncher`)** — стартуют с `startvelocity`, разгоняются до `projectilespeed`, наводятся с `turnRate`/`tracks`, летят по дуге `trajectoryHeight`; после топлива падают.
- **Торпеды (`TorpedoLauncher`)** — ускоряются и наводятся под водой; вне воды только падают; `submissile` позволяет выйти из воды.
- **`StarburstLauncher`** — вертикальный подъём, поворот к цели, финальное наведение, затем падение.
- **Бомбы (`AircraftBomb`)** — наследуют скорость самолёта, падают с гравитацией, предсказывают время падения.
- **Лазеры/`hitscan`** — `LaserCannon` летит с постоянной скоростью, `BeamLaser`/`LightningCannon` наносят урон сразу через `TraceRay`.
- **Взрывы** — `CWeaponProjectile::Explode` формирует урон по области, импульс и кратер.

## Практическая реализация

### Шаг 1. Настройте баллистическое оружие

Создайте `weapons/my_howitzer.lua`:

```lua
return {
    my_howitzer = {
        name = "My Howitzer",
        weaponType = "Cannon",
        weaponVelocity = 420,
        range = 700,
        reloadtime = 3.0,
        areaOfEffect = 64,
        edgeEffectiveness = 0.25,
        damage = { default = 180 },
        myGravity = 0.02,       -- эльмы/кадр²; 0 = гравитация карты
        highTrajectory = 0,     -- 0 — низкая, 1 — высокая, 2 — переключатель для игрока
        impulseFactor = 0.8,
        impulseBoost = 10,
        craterMult = 1.0,
        craterBoost = 0.0,
        craterAreaOfEffect = 48,
        soundStart = "sounds/weapons/my_howitzer_fire.ogg",
    },
}
```

Подключите оружие юниту в `units/my_tank.lua`:

```lua
weapons = {
    { name = "my_howitzer", maindir = { 0, 0, 1 }, maxangledif = 180 },
},
```

`myGravity` у `Cannon` действует с самого старта: `gravity = mix(mapGravity, -myGravity, myGravity != 0)` (внутри — отрицательное ускорение вниз, эльмы/кадр²). `gravityAffected` относится только к `DGun`/fireball, не к `Cannon`/ракетам.

### Шаг 2. Проверьте в игре

1. Запустите локальную игру, включите `/cheat`, создайте юнит `/give my_tank`, укажите цель на разной высоте.
2. Сравните выстрелы при `myGravity = 0` (гравитация карты, по умолчанию `130 / 30² ≈ 0.144` эльма/кадр²) и `myGravity = 0.02`: значение `0.02` слабее гравитации карты, поэтому траектория получается более пологой и дальней; для более крутой дуги нужно `myGravity` больше ~`0.144`.
3. Перехватите снаряд в гаджете и проверьте его гравитацию:

```lua
-- LuaRules/Gadgets/proj_debug.lua (иллюстрация, PARTIAL)
function gadget:ProjectileCreated(projID)
    local defID = Spring.GetProjectileDefID(projID)
    local g = Spring.GetProjectileGravity(projID)
    local x, y, z = Spring.GetProjectilePosition(projID)
    Spring.Echo(("proj %d def=%s gravity=%s pos=(%.0f,%.0f,%.0f)")
        :format(projID, tostring(defID), tostring(g), x, y, z))
end

return gadget
```

### Шаг 3. Переопределите гравитацию из Lua (по желанию)

```lua
function Gadget:ProjectileCreated(projID)
    local defID = Spring.GetProjectileDefID(projID)
    -- допустим, у оружия есть тег customParams.zeroGravity
    Spring.SetProjectileGravity(projID, -0.05) -- эльмы/кадр² (вниз)
end
```

`SetProjectileGravity` не проверяет тип снаряда и меняет `mygravity` даже у типов, которые его не используют (например, `LaserProjectile`) — эффект зависит от реализации типа (`PARTIAL`). Статус примеров — `PARTIAL` (иллюстрация API, не запускались в движке в рамках документации).

## Типы оружия и их поведение

Список из описания `WeaponDef::type`:

| `weaponType` | Класс/поведение | Ключевые теги | Статус |
|---|---|---|---|
| `Cannon` | Баллистический снаряд (`CExplosiveProjectile`), гравитация + расчёт угла запуска для низкой/высокой траектории; взрыв по TTL/попаданию | `weaponVelocity`, `highTrajectory`, `myGravity`, `heightBoostFactor`, `heightMod` | `VERIFIED_SOURCE` |
| `LaserCannon` | Небаллистический лазерный болт (`CLaserProjectile`), постоянная скорость, TTL = дистанция/скорость или дальность; `duration` — визуальная длина, `laserHardStop` | `projectilespeed`, `duration`, `falloffRate`, `selfExplode`/`burnblow`, `collisionSize` | `VERIFIED_SOURCE` |
| `BeamLaser` | Hitscan: `TraceRay` в `Fire`; визуальный луч `CBeamLaserProjectile` живёт `beamTTL`/`beamtime` | `beamtime`, `beamTTL`, `sweepFire`, `largeBeamLaser`, `minIntensity` | `VERIFIED_SOURCE` |
| `MissileLauncher` | `CMissileProjectile`: стартовая скорость `startvelocity`, разгон `weaponAcceleration` до `projectilespeed`; наведение `tracks`/`turnRate`, `trajectoryHeight` (дуга), `wobble`, `dance`; по истечении `flighttime`/TTL — падение с гравитацией либо `selfExplode` | `startvelocity`, `weaponAcceleration`, `turnRate`, `tracks`, `trajectoryHeight`, `wobble`, `dance`, `flighttime`, `selfExplode` | `VERIFIED_SOURCE` |
| `TorpedoLauncher` | `CTorpedoProjectile`: водное оружие; старт `startvelocity`, ускорение/наведение только под водой, вне воды/после топлива — гравитация; `submissile` позволяет выходить из воды и быть ракетой | `startvelocity`, `turnRate`, `tracks`, `submissile`, `waterweapon`, `fireSubmersed`, `trajectoryHeight` | `VERIFIED_SOURCE` |
| `StarburstLauncher` | `CStarburstProjectile`: 3 стадии — вертикальный подъём `uptime` с ускорением, поворот к цели, финальный участок с `tracking`; после топлива (`ttl`/`range`) — падение по баллистике | `uptime`/`weaponTimer`, `flighttime`, `startvelocity`, `weaponAcceleration`, `tracks`, `turnRate`, `fixedLauncher`, `trajectoryHeight` | `VERIFIED_SOURCE` |
| `AircraftBomb` | `CBombDropper`: наследует скорость самолёта, гравитация карты/`myGravity`, предсказывает время падения; `dropTorpedoes` переключает на торпеду | `myGravity`, `aimFrom` и т.п. | `VERIFIED_SOURCE` |
| `Flame` | `CFlameProjectile`: расширяющийся спрайт, не баллистический | — | `VERIFIED_SOURCE` |
| `LightningCannon` | Hitscan `TraceRay`, визуальный `CLightningProjectile` | — | `VERIFIED_SOURCE` |
| `Melee` | Наносит урон напрямую, без снаряда | — | `VERIFIED_SOURCE` |
| `DGun` | `deprecated`, огненный шар; гравитация только при `gravityAffected=true`; не реализует dgun-механику | `gravityAffected`, `myGravity` | `VERIFIED_SOURCE` |
| `EmgCannon`, `Rifle` | `deprecated` | — | `VERIFIED_SOURCE` |
| `Shield` | Не оружие-снаряд; `CPlasmaRepulser` (щит) | `shield.*` | `VERIFIED_SOURCE` |

## Общая модель и расчёты

- Снаряд хранит `pos`, `speed` (`float4`, `.w` — модуль), `dir`, `mygravity`, `ttl`, `radius`, `weaponDef`, `target`/`targetPos`.
- `mygravity` по умолчанию равен `mapInfo->map.gravity` (отрицательный, эльмы/кадр²).
- `ProjectileParams` (используется фабрикой `WeaponProjectileFactory`): `pos, end, speed, spread, error, target, owner, weaponDef, ttl, gravity, tracking, maxRange, upTime, ...`.
- Тип снаряда определяется `WeaponDef::projectileType` (`WEAPON_*_PROJECTILE`): base, beamlaser, emg, explosive, fireball, flame, largebeamlaser, laser, lightning, missile, starburst, torpedo.

### Ballistic `Cannon`: наведение и полёт

- `CCannon::gravity = mix(mapGravity, -myGravity, myGravity != 0)` (эльмы/кадр², отрицательное).
- `CalcWantedDir(targetVec)` решает баллистическую задачу: `v² = speed²`, `g = gravity`, `dy = target.y`, `D² = |target|²`, `D_xz² = x²+z²`; дискриминант `root1 = v⁴ + 2 v² g dy - g² D_xz²`; `Vxz = sqrt(root2)/(2 D²)`, `Vy = Vxz*dy/dxz - dxz*g/(2*Vxz)`; выбор корня `highTrajectory ? -1 : +1`.
- TTL в `FireImpl`: прогноз времени `predict = ceil(-2*speed*launchDir.y/gravity)` (если горизонтальная скорость ≈ 0) или `sqrt(D_xz²/(speed²*L2D²))`; для обычного снаряда `ttl = 2*predict`, для `selfExplode` — `predict + rand*2.5-0.5`, для bounce — с учётом `numBounce`/`bounceRebound`.
- `CExplosiveProjectile` использует переданную `params.gravity` как `mygravity`; при `ttl == 0` — взрыв; при `ttl > 0` генерирует CEG; `noExplode && TraveledRange()` — коллизия/взрыв; поддержка ground/water bounce.
- Проверка свободной линии огня (`HaveFreeLineOfFire`): если не `avoidGround`, старт под землёй → нельзя; проверка подводных целей для не-`waterweapon`; `TrajectoryGroundCol` (приближённые высоты клеток с шагом 8 эльмов, не последние 1/16 траектории) и `TestTrajectoryCone` (конус по параболе для союзников/нейтралов/фич).
- Дальность баллистики зависит от разницы высот (`heightmod`/`heightBoostFactor`), а `targetBorder`/`cylinderTargeting` влияют на выбор точки прицеливания.

### Ракеты и самонаводящиеся снаряды

- `CMissileProjectile`: `mygravity = mix(mygravity, params.gravity, params.gravity != 0)`; `params.gravity = -weaponDef->myGravity` (0, если тег не задан). Пока `ttl > 0`: `speed.w += weaponDef->weaponacceleration * (speed.w < maxSpeed)`; наведение ограничено `turnrate` к упреждающей точке (`targetVel * (dist/maxSpeed) * 0.7`); `trajectoryHeight` задаёт `extraHeight = dist*trajectoryHeight` и `extraHeightTime = max(dist,maxSpeed)/maxSpeed`, временно поднимая `targetPos.y`; `wobble`/`dance` добавляют случайные отклонения. После `ttl <= 0`: если `selfExplode` — `Collision()`; иначе `speed = speed*0.98 + Up*mygravity` (падение).
- `CTorpedoProjectile`: вне воды (если не `submissile`) — только гравитация; под водой или для `submissile`: ускорение `speed.w += max(0.2, tracking) * (speed.w < maxSpeed)`, наведение к цели по `tracking`, TTL уменьшается; после TTL — падение `speed*0.98 + Up*mygravity`.
- `CTorpedoLauncher::TestTarget`: надводный/воздушный пусковой может бить только по целям в воде; подводный — только по воде, если не `submissile`.
- `CStarburstProjectile::UpdateTrajectory`: stage 1 (`uptime > 0`) — `speed.w += weaponacceleration`, clamp `maxSpeed`, направление `dir`; stage 2 (`turnToTarget && ttl > 0 && distanceToTravel > 0`) — поворот к цели по `turnrate` (или `0.06` при 0), обновление `distanceToTravel -= speed.Length2D()`; stage 3 — `tracking`/`maxGoodDif` наведение, ускорение до `maxSpeed`; out of fuel — `SetDirectionAndSpeed((dir + Up*mygravity).Normalize(), speed.w - mygravity)`.

### Лазеры, hitscan и отскоки

- `CLaserProjectile` не вызывает базовый `CProjectile::Update` (летит с постоянной `speedf`, пока `ttl` уменьшается); `checkCol &= ((ttl -= 1) >= 0)`; визуальная длина растёт/убывает по `duration`; `laserHardStop` останавливает болт на максимальной дальности, иначе затухает `intensity`.
- `CBeamLaserProjectile` — только визуальный (`ttl`, декей цветов), `CBeamLaser` наносит урон сразу через `TraceRay`; при `beamtime > 1` кадра луч может наносить урон в течение `beamtime`.
- `UpdateGroundBounce` вызывается у `CExplosiveProjectile`, `CLaserProjectile`, `CTorpedoProjectile`, `CStarburstProjectile`, `CWeaponProjectile::Update`; теги `waterBounce`/`groundBounce`/`bounceSlip`/`bounceRebound`/`numBounce`.

### Взрыв и урон

- При коллизии (`CProjectile::Collision`/`Collision(unit/feature/weapon)`) `CWeaponProjectile::Explode` формирует `CExplosionParams`: `damageArray` (динамический урон `GetDynamicDamages(startPos, impactPos)`), `pos`/`impactDir`, `craterAreaOfEffect`, `damageAreaOfEffect`, `edgeEffectiveness`, `explosionSpeed`, `impactOnly`, `damageGround = true`, `maxGroundDeformation = 0` и вызывает `helper->Explosion(params)`.
- `CGameHelper::Explosion`:
  - урон по юнитам/фичам в радиусе `damageAOE` с линейным падением (или `edgeEffectiveness`), поверхность коллизии — `GetPointSurfaceDistance`; при `expSpeed > 0` урон может откладываться на кадры (`waitingDamages`);
  - импульс: направление от эпицентра к центру объёма, величина `impulseFactor * expDistanceMod * (damage + impulseBoost)`; для юнитов импульс делится на массу;
  - кратер (если не `impactOnly`, `damageGround`, `craterAOE > altitude`, `craterMult > 0`) — см. [maps/terrain-deformation.md](../maps/terrain-deformation.md#взрывы-и-кратеры);
  - звук попадания выбирается по высоте (над водой/в воде) из `weaponDef->hitSound`.

## Lua-управление снарядами

| Функция | Назначение | Источник |
|---|---|---|
| `Spring.SetProjectileGravity(projectileID, gravity)` | Меняет `proj->mygravity` (эльмы/кадр²) | `VERIFIED_SOURCE` |
| `Spring.GetProjectileGravity(projectileID)` | Читает `mygravity` | `VERIFIED_SOURCE` |
| `Spring.SetProjectileMoveControl(projectileID, enable)` | Отключает встроенное обновление позиции/скорости для weapon/piece-снарядов; для base-снарядов возвращает без изменений | `VERIFIED_SOURCE` |
| `Spring.SetProjectilePosition/Velocity` | Прямая установка `pos`/`speed` | `VERIFIED_SOURCE` |
| `Spring.SetProjectileCollision`, `SetProjectileTarget`, `SetProjectileTimeToLive`, `SetProjectileDamages`, `SetProjectileCEG` | Управление флагами/целью/TTL/уроном/CEG | `VERIFIED_SOURCE` |
| `Spring.SpawnProjectile(weaponDefID, paramsTable)` | Создаёт снаряд; параметры см. `ProjectileParams`/API | `VERIFIED_SOURCE` |

## Пример кода

```lua
-- Внутри Gadget:ProjectileCreated(projID) можно переопределить гравитацию
function Gadget:ProjectileCreated(projID)
    local defID = Spring.GetProjectileDefID(projID)
    -- допустим, у оружия есть тег customParams.zeroGravity
    Spring.SetProjectileGravity(projID, -0.05) -- эльмы/кадр² (вниз)
end
```

Статус примера — `PARTIAL` (иллюстрация; конкретный `defID`/логика не проверялись, `-0.05` — значение в эльмах/кадр²).

## Описание параметров

| Параметр | Где | Тип | По умолчанию | Назначение | Пример |
|---|---|---|---|---|---|
| `weaponType` | `WeaponDef` | string | — | Тип поведения оружия (`Cannon`, `MissileLauncher`, ...) | `weaponType = "Cannon"` |
| `weaponVelocity` | `WeaponDef` | number | — | Начальная скорость снаряда | `weaponVelocity = 420` |
| `myGravity` | `WeaponDef` | float | `0` | Переопределение гравитации карты, эльмы/кадр² (0 — карта); `Cannon` сразу, ракеты после топлива | `myGravity = 0.02` |
| `gravityAffected` | `WeaponDef` | bool | `false` | Гравитация для `DGun`/fireball | `gravityAffected = true` |
| `highTrajectory` | `WeaponDef` | int | `2` | `0` — низкая, `1` — высокая баллистическая траектория `Cannon`, `2` — переключатель для игрока | `highTrajectory = 1` |
| `heightBoostFactor` / `heightmod` | `WeaponDef` | float | — | Влияние разницы высот на дальность | — |
| `startvelocity` | `WeaponDef` | float | — | Стартовая скорость ракет/торпед/Starburst | `startvelocity = 40` |
| `weaponAcceleration` | `WeaponDef` | float | — | Ускорение ракет/торпед/Starburst | `weaponAcceleration = 1.5` |
| `turnRate` | `WeaponDef` | float | — | Скорость поворота наведения | `turnRate = 2.0` |
| `tracks` | `WeaponDef` | bool | `false` | Включить самонаведение | `tracks = true` |
| `trajectoryHeight` | `WeaponDef` | float | `0` | Высота дуги ракеты | `trajectoryHeight = 1.5` |
| `flighttime` | `WeaponDef` | number | `0` | Время работы двигателя (топливо) | `flighttime = 4` |
| `selfExplode` | `WeaponDef` | bool | — | Взрыв по истечении TTL/топлива | `selfExplode = true` |
| `submissile` | `WeaponDef` | bool | `false` | Торпеда может выходить из воды и лететь как ракета | `submissile = true` |
| `numBounce` | `WeaponDef` | int | — | Число отскоков (с `groundBounce`/`waterBounce`) | `numBounce = 2` |
| `bounceRebound` | `WeaponDef` | float | — | Упругость отскока | `bounceRebound = 0.5` |
| `impulseFactor` / `impulseBoost` | `WeaponDef` | float | — | Импульс взрыва | `impulseFactor = 0.8` |
| `craterMult` / `craterBoost` | `WeaponDef` | float | `1` / `0` | Сила и добавка кратера | `craterMult = 1.0` |
| `craterAreaOfEffect` | `WeaponDef` | float | `8.0` | Диаметр зоны деформации | `craterAreaOfEffect = 48` |
| `SetProjectileGravity(projID, g)` | Lua | number | — | Прямая установка гравитации снаряда, эльмы/кадр² | `SetProjectileGravity(pid, -0.05)` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `Cannon` летит слишком далеко/близко | `myGravity` в эльмах/кадр² и переопределяет гравитацию карты; `gravityAffected` не влияет на `Cannon` | Проверяйте `GetProjectileGravity`; для карты ставьте `myGravity = 0` |
| Снаряд на огромной скорости «проходит сквозь» цель | Один шаг Эйлера на кадр, без подшагов | Снизьте скорость, увеличьте `collisionSize`/радиус или проверяйте траекторию в Lua |
| Ракета не падает после топлива | `myGravity` не задан (0) и гравитация карты мала, либо `selfExplode = true` взрывает её раньше | Проверьте `flighttime`/`selfExplode` и `myGravity` |
| Торпеда не выходит из воды | Не задан `submissile = true` или `tracks`; вне воды торпеда только падает | Включите `submissile`, проверьте `waterweapon`/`fireSubmersed` |
| `SetProjectileGravity` не действует на лазер | `CLaserProjectile` не использует `mygravity` | Для лазеров гравитация не применяется; используйте `SetProjectileVelocity`/`MoveControl` |
| `Cannon::HaveFreeLineOfFire` ошибочно разрешает/запрещает выстрел | Приближённая высота клеток в `TrajectoryGroundCol` и оговорка про последнюю 1/16 траектории | Учитывайте эвристику; для сложного рельефа проверяйте траекторию в Lua |
| Кратер не появляется | `impactOnly`, `damageGround=false`, `craterMult=0`, `craterAOE <= altitude` или `notDeformable` | См. [maps/terrain-deformation.md](../maps/terrain-deformation.md#взрывы-и-кратеры) |
| `SpawnProjectile` не создаёт снаряд | Неверный `weaponDefID`/`paramsTable` или неподходящий контекст | Сверьтесь с `docs/lua-api/synced-control/` и `ProjectileParams` |

## Ограничения

- Все расчёты используют дискретное интегрирование Эйлера без подшагов; на высокой скорости возможны туннелирования, частично компенсируемые `DetectHit` по отрезку `ppos0..ppos1`.
- `gravityAffected` относится только к `DGun`/fireball; для `Cannon`/ракет используется `myGravity`.
- `myGravity` у ракеты влияет **только после истечения `flighttime`**, у `Cannon` — с самого старта.
- Прогноз падения бомбы (`GetPredictedImpactTime`) использует постоянную вертикальную скорость самолёта и квадратное уравнение.
- `Cannon::HaveFreeLineOfFire` может давать ложные срабатывания/пропуски из-за приближённой высоты клеток (`GetApproximateHeight` в `TrajectoryGroundCol`).
- `SetProjectileGravity` не проверяет тип снаряда и меняет `mygravity` даже у типов, которые его не используют (`PARTIAL`).

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    - `CProjectile` (`rts/Sim/Projectiles/Projectile.h#L80-L150`): `pos`, `speed` (`float4`), `dir`, `mygravity`, `ttl`, `radius`, `weaponDef`, `target`/`targetPos`. Базовый `Update` (`Projectile.cpp#L149-L157`): `speed += UpVector * mygravity; pos += speed;`.
    - `ProjectileParams` (`ProjectileParams.h#L13-L43`): `pos, end, speed, spread, error, target, owner, weaponDef, ttl, gravity, tracking, maxRange, upTime, ...`.
    - `WeaponProjectileTypes.h#L6-L19`: типы снарядов (`WEAPON_*_PROJECTILE`).
    - `Cannon.cpp`: `gravity` (`#L32-L35`), `CalcWantedDir` (`#L177-L223`), `FireImpl` TTL (`#L111-L144`), `HaveFreeLineOfFire` (`#L60-L109`).
    - `ExplosiveProjectile.cpp#L25-L79`: `params.gravity`, TTL, `noExplode`, bounce.
    - `MissileLauncher.cpp#L40-L69`, `MissileProjectile.cpp#L51-L104`, `MissileProjectile.cpp#L136-L245`: параметры, наведение, падение.
    - `TorpedoLauncher.cpp#L28-L78`, `TorpedoProjectile.cpp#L94-L173`: водные правила и движение.
    - `StarburstLauncher.cpp#L20-L60`, `StarburstProjectile.cpp#L62-L257`: три стадии.
    - `BombDropper.cpp#L47-L77`, `BombDropper.cpp#L118-L168`: сброс бомб и прогноз.
    - `LaserCannon.cpp#L28-L68`, `LaserProjectile.cpp#L32-L119`: постоянная скорость/TTL/`laserHardStop`.
    - `BeamLaser.cpp#L319-L362`, `BeamLaserProjectile.cpp#L80-L106`, `LightningCannon.cpp#L59-L73`, `FireBallProjectile.cpp#L102-L109`, `WeaponDef.cpp#L29-L45`, `WeaponDef.cpp#L85-L147`.
    - `WeaponProjectile.cpp#L190-L298`: `Explode` и `UpdateGroundBounce`; `GameHelper.cpp#L102-L355`: урон, импульс, кратер, звук.
    - `LuaSyncedCtrl.cpp#L5623-L5690`, `#L5908-L5926`, `#L7516`: Lua-управление снарядами.

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`: `rts/Sim/Weapons/WeaponDef.cpp`, `Cannon.cpp`, `LaserCannon.cpp`, `MissileLauncher.cpp`, `TorpedoLauncher.cpp`, `StarburstLauncher.cpp`, `BombDropper.cpp`, `rts/Sim/Projectiles/Projectile.cpp`, `ProjectileParams.h`, `WeaponProjectiles/*`, `rts/Lua/LuaSyncedCtrl.cpp`. Полные пути и номера строк — в C++-блоке выше и в таблицах.

    Статус: формулы, типы и ограничения — `VERIFIED_SOURCE`; примеры — `PARTIAL`.

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Game/GameHelper.cpp#L102-L355`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L102-L355)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L5623-L5646`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L5623-L5646)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L5648-L5688`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L5648-L5688)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L5690-L5908`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L5690-L5908)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L5911-L5926`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L5911-L5926)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L7516`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7516)
    - [`rts/Lua/LuaSyncedRead.cpp#L7483-L7498`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7483-L7498)
    - [`rts/Map/Ground.cpp#L591-L621`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L591-L621)
    - [`rts/Map/Ground.cpp#L608-L618`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L608-L618)
    - [`rts/Sim/Projectiles/Projectile.cpp#L149-L157`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/Projectile.cpp#L149-L157)
    - [`rts/Sim/Projectiles/Projectile.cpp#L78-L105`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/Projectile.cpp#L78-L105)
    - [`rts/Sim/Projectiles/Projectile.h#L80-L150`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/Projectile.h#L80-L150)
    - [`rts/Sim/Projectiles/ProjectileHandler.cpp#L583-L592`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L583-L592)
    - [`rts/Sim/Projectiles/ProjectileParams.h#L13-L43`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileParams.h#L13-L43)
    - [`rts/Sim/Projectiles/WeaponProjectiles/BeamLaserProjectile.cpp#L80-L106`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/BeamLaserProjectile.cpp#L80-L106)
    - [`rts/Sim/Projectiles/WeaponProjectiles/ExplosiveProjectile.cpp#L25-L79`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/ExplosiveProjectile.cpp#L25-L79)
    - [`rts/Sim/Projectiles/WeaponProjectiles/FireBallProjectile.cpp#L102-L109`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/FireBallProjectile.cpp#L102-L109)
    - [`rts/Sim/Projectiles/WeaponProjectiles/LaserProjectile.cpp#L32-L119`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/LaserProjectile.cpp#L32-L119)
    - [`rts/Sim/Projectiles/WeaponProjectiles/MissileProjectile.cpp#L136-L245`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/MissileProjectile.cpp#L136-L245)
    - [`rts/Sim/Projectiles/WeaponProjectiles/MissileProjectile.cpp#L231-L243`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/MissileProjectile.cpp#L231-L243)
    - [`rts/Sim/Projectiles/WeaponProjectiles/MissileProjectile.cpp#L51-L104`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/MissileProjectile.cpp#L51-L104)
    - [`rts/Sim/Projectiles/WeaponProjectiles/MissileProjectile.cpp#L74`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/MissileProjectile.cpp#L74)
    - [`rts/Sim/Projectiles/WeaponProjectiles/MissileProjectile.cpp#L79-L93`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/MissileProjectile.cpp#L79-L93)
    - [`rts/Sim/Projectiles/WeaponProjectiles/StarburstProjectile.cpp#L193-L257`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/StarburstProjectile.cpp#L193-L257)
    - [`rts/Sim/Projectiles/WeaponProjectiles/StarburstProjectile.cpp#L62-L257`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/StarburstProjectile.cpp#L62-L257)
    - [`rts/Sim/Projectiles/WeaponProjectiles/TorpedoProjectile.cpp#L113-L173`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/TorpedoProjectile.cpp#L113-L173)
    - [`rts/Sim/Projectiles/WeaponProjectiles/TorpedoProjectile.cpp#L94-L173`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/TorpedoProjectile.cpp#L94-L173)
    - [`rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectile.cpp#L190-L290`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectile.cpp#L190-L290)
    - [`rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectile.cpp#L292-L298`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectile.cpp#L292-L298)
    - [`rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectileTypes.h#L6-L19`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectileTypes.h#L6-L19)
    - [`rts/Sim/Weapons/BeamLaser.cpp#L319-L362`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/BeamLaser.cpp#L319-L362)
    - [`rts/Sim/Weapons/BombDropper.cpp#L118-L168`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/BombDropper.cpp#L118-L168)
    - [`rts/Sim/Weapons/BombDropper.cpp#L47-L77`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/BombDropper.cpp#L47-L77)
    - [`rts/Sim/Weapons/Cannon.cpp#L111-L144`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Cannon.cpp#L111-L144)
    - [`rts/Sim/Weapons/Cannon.cpp#L177-L223`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Cannon.cpp#L177-L223)
    - [`rts/Sim/Weapons/Cannon.cpp#L32-L144`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Cannon.cpp#L32-L144)
    - [`rts/Sim/Weapons/Cannon.cpp#L32-L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Cannon.cpp#L32-L35)
    - [`rts/Sim/Weapons/Cannon.cpp#L60-L109`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Cannon.cpp#L60-L109)
    - [`rts/Sim/Weapons/Cannon.cpp#L90-L108`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Cannon.cpp#L90-L108)
    - [`rts/Sim/Weapons/LaserCannon.cpp#L28-L68`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/LaserCannon.cpp#L28-L68)
    - [`rts/Sim/Weapons/LightningCannon.cpp#L59-L73`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/LightningCannon.cpp#L59-L73)
    - [`rts/Sim/Weapons/MissileLauncher.cpp#L40-L69`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/MissileLauncher.cpp#L40-L69)
    - [`rts/Sim/Weapons/MissileLauncher.cpp#L61-L67`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/MissileLauncher.cpp#L61-L67)
    - [`rts/Sim/Weapons/StarburstLauncher.cpp#L20-L60`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/StarburstLauncher.cpp#L20-L60)
    - [`rts/Sim/Weapons/TorpedoLauncher.cpp#L28-L53`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/TorpedoLauncher.cpp#L28-L53)
    - [`rts/Sim/Weapons/TorpedoLauncher.cpp#L28-L78`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/TorpedoLauncher.cpp#L28-L78)
    - [`rts/Sim/Weapons/WeaponDef.cpp#L106-L114`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L106-L114)
    - [`rts/Sim/Weapons/WeaponDef.cpp#L119-L120`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L119-L120)
    - [`rts/Sim/Weapons/WeaponDef.cpp#L120`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L120)
    - [`rts/Sim/Weapons/WeaponDef.cpp#L140-L147`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L140-L147)
    - [`rts/Sim/Weapons/WeaponDef.cpp#L179-L219`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L179-L219)
    - [`rts/Sim/Weapons/WeaponDef.cpp#L29-L45`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L29-L45)
    - [`rts/Sim/Weapons/WeaponDef.cpp#L39`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L39)
    - [`rts/Sim/Weapons/WeaponDef.cpp#L41`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L41)
    - [`rts/Sim/Weapons/WeaponDef.cpp#L42`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L42)
    - [`rts/Sim/Weapons/WeaponDef.cpp#L43-L44`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L43-L44)
    - [`rts/Sim/Weapons/WeaponDef.cpp#L85-L90`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L85-L90)

## Связанные материалы

- [index.md](index.md) — обзор физики и движения.
- [falling-and-gravity.md](falling-and-gravity.md) — гравитация юнитов, фич, сброс и `MoveCtrl`.
- [limitations.md](limitations.md) — общие ограничения физики.
- [../collision/detection.md](../collision/detection.md) — как снаряды проверяют столкновения.
- [../maps/terrain-deformation.md](../maps/terrain-deformation.md#взрывы-и-кратеры) — кратеры от взрывов.

## Следующий шаг

[Ограничения физики →](limitations.md)
