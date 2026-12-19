# Подводные лодки (Submarine)

**Статус:** `VERIFIED_SOURCE` (`MoveDefHandler.cpp`, `MoveMath.cpp`, `TorpedoLauncher.cpp`, `TorpedoProjectile.cpp`, `LosHandler.cpp`, `Unit.cpp`). Не путайте `MoveDef::subMarine` (подлодка) с `UnitDef::canSubmerge` (ныряющий самолёт).

## Как задаётся подлодка

1. `movementClass` указывает на `MoveDef` с `speedModClass = Ship (3)` и `subMarine = true` (ключ `moveinfo.tdf`: `subMarine`; в `MoveDef` — `isSubmarine`). Ключ `subMarine` читается только в ветке `speedModClass == Ship` (`MoveDefHandler.cpp#L239-L249`), поэтому подлодка должна иметь Ship-MoveDef и быть наземным юнитом (`canMove=true`, `canFly=false`).
2. В `MoveDef::MoveDef` ([`MoveDefHandler.cpp#L241-L346`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L241)):
   - `isSubmarine = moveDefTable.GetBool("subMarine", false)`;
   - `depth = minWaterDepth`;
   - для `FloatOnWater()` (`Ship/Hover`) и `isSubmarine`: `defaultWaterline = xsize * SQUARE_SIZE` при `isSubmarine`, `1` при `Ship` (без `subMarine`), `0` при `Hover`; `waterline = abs(GetInt("waterline", defaultWaterline))`;
   - `hasUnderwaterCollision = isSubmarine || (followGround && depth > height) || (waterline > 0 && maxWaterDepth > waterline)`;
   - `overrideUnitWaterline` (по умолчанию `true`) определяет, используется ли `MoveDef.waterline` или `UnitDef.waterline` в движении/коллизиях (`GroundMoveType.cpp#L3277`, `MoveDefHandler.h#L109`).
3. `MoveDef::GetDepthMod`/`ShipSpeedMod` работают как для Ship: проходимость по глубине (`-height >= minWaterDepth`), `followGround=false`; `CMoveMath` различает подлодок и надводные объекты в коллизиях: `colliderIsSub`/`collideeIsSub` ([`MoveMath.cpp#L244-L266`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L244)); подлодка не блокируется тем, что полностью над водой/мелководьем, а надводные юниты не сталкиваются с полностью погружённой подлодкой.

`UnitDef::canSubmerge` — **не** про подлодки: в `UnitDef.cpp#L519` оно читается как `udTable.GetBool("canSubmerge", false) && canfly`, то есть влияет только на авиацию (`AAirMoveType::canSubmerge`). Не задавайте `canSubmerge` подлодке в надежде включить погружение.

## Вооружение подлодки

- **Торпеды:** `weaponType = "TorpedoLauncher"` (у не-летающего владельца создаётся `CTorpedoLauncher`, у `canFly && !submissile` — `CBombDropper(useTorps=true)`).
  - `CTorpedoLauncher::TestTarget` ([`TorpedoLauncher.cpp#L28-L59`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/TorpedoLauncher.cpp#L28)): если `weaponMuzzlePos.y > 0` (над водой) — цель обязана быть в воде (`TargetInWater`), иначе `false`; если `weaponMuzzlePos.y <= 0` (под водой) — при `submissile=false` цель также обязана быть в воде, а при `submissile=true` проверка воды снимается; затем вызывается `CWeapon::TestTarget`.
  - `CTorpedoLauncher::FireImpl` ([`TorpedoLauncher.cpp#L61-L83`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/TorpedoLauncher.cpp#L61)): `params.tracking = tracking`, где `tracking = weaponDef->turnrate * def->tracks` (задаётся в конструкторе `CTorpedoLauncher`); `params.ttl = (ttl == 0) ? ceil(max(dist, range) / projectileSpeed + 25) : ttl`; начальная скорость `vel = dir.Normalize() * startvelocity` (при `fixedLauncher` — `weaponDir * startvelocity`), `dir += UpVector * max(0, trajectoryHeight)` до нормализации; `params.end = currentTargetPos`.
  - `CTorpedoProjectile` ([`TorpedoProjectile.cpp#L37-L185`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/TorpedoProjectile.cpp#L37)): `projectileType = WEAPON_TORPEDO_PROJECTILE`; `tracking = params.tracking` (при `tracks=false` равен `0` — наведение не работает); `maxSpeed = weaponDef->projectilespeed`; `ttl = params.ttl`. В `Update`: если `!submissile && pos.y > 0` — только гравитационное падение (`SetVelocityAndSpeed(speed + UpVector * mygravity)`), без ускорения/наведения/CEG; иначе (под водой или при `submissile=true`) при `--ttl > 0` ускоряется `speed.w += max(0.2, tracking) * (speed.w < maxSpeed)`, поворачивает к цели (если `target != nullptr`: `UpdateTargetingPos` / `UpdateTargetingDir`), испускает CEG (`GenExplosion(cegID, ...)`); при `ttl <= 0` тормозит и падает (`speed * 0.98 + UpVector * mygravity`). При `pos.y < -2` периодически создаёт `CBubbleProjectile`; всегда вызывает `UpdateGroundBounce`/`UpdateInterception`.
  - `waterweapon` для `TorpedoLauncher` устанавливается в `true` автоматически в `WeaponDef.cpp#L518-L520`; `fireSubmersed` имеет fallback на `waterweapon` (`WeaponDef.cpp#L100-L102`), разрешая стрельбу из-под воды. `submissile` — отдельный тег: `true` позволяет `CTorpedoProjectile` не переходить в режим падения над водой и подводной `CTorpedoLauncher` стрелять по надводным целям; надводный лаунчер (`weaponMuzzlePos.y > 0`) всё равно целится только по воде.
- **Противолодочное оружие надводных юнитов:** `TorpedoLauncher` с `weaponMuzzlePos` над водой и `submissile=false` может стрелять только по подводным целям; `waterweapon=true` и `depthCharge`-подобные `Cannon` с `waterweapon=true`/`fireSubmersed=true` — другой путь. `MissileLauncher`/`StarburstLauncher` по подлодке не наводятся, если `waterweapon=false` и цель под водой (`CWeapon::TestTarget`: `!waterweapon && !owner->IsUnderWater() && TargetUnderWater(...) => false`; `Weapon.cpp#L1094`).
- **Обнаружение подлодок:** `LosHandler`: подводные юниты не видны в LOS без сонара (`modInfo.requireSonarUnderWater=true`, `LosHandler.cpp#L899`/`#L934`); сонар (`sonarRadius`) и `sonarStealth` управляют радарным контактом (`InRadar`: если `unit->IsInWater()` — проверка `sonar` + `!sonarStealth` + `!InSonarJammer`; [`LosHandler.cpp#L955-L975`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L955)); подлодки могут иметь `sonarDistance`, `sonarStealth`, `sonarDistanceJam`. Авиация/радар без сонара подлодку не обнаружит; `alwaysVisible`/`SetUnitAlwaysVisible` — исключение.

## `UnitDef`-поля подлодки

| Поле | Значение/совет |
|---|---|
| `movementClass` | `MoveDef` с `subMarine = true`, `speedModClass = 3`, `minWaterDepth` задаёт максимальную глубину/близость к берегу |
| `canMove=true`, `speed`, `rSpeed`, `maxAcc`, `maxDec`, `turnRate` | как у корабля; `turnInPlace=false` часто у больших подлодок |
| `minWaterDepth`/`waterline` в `UnitDef` | `UnitDef.minWaterDepth` и `UnitDef.waterline` парсятся и экспортируются в Lua, но движение подлодки определяет `MoveDef.depth`/`MoveDef.waterline`: при `overrideUnitWaterline=true` (по умолчанию) используется `MoveDef.waterline` (для подлодки по умолчанию `xsize*SQUARE_SIZE`), при `false` — `UnitDef.waterline` |
| `canSubmerge` | **не использовать** для подлодки (только `canFly`, `UnitDef.cpp#L519`) |
| `sonarDistance`, `sonarStealth`, `sonarDistanceJam`, `radarDistance`, `stealth` | сенсоры/скрытность; `sonarStealth` мешает сонару, `stealth` — радару |
| `fireState`, `canFireControl`, `canAttack` | управление огнём |
| `weapons` | `TorpedoLauncher` (см. выше); при `fireSubmersed=false` под водой оружие не стреляет (`CWeapon::CanFire`: `aimFromPos.y <= 0 && !fireSubmersed` → false, [`Weapon.cpp#L459`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L459)) |
| `maxWaterDepth` | для Ship `depth` берётся из `minWaterDepth`, но `maxWaterDepth` участвует в `hasUnderwaterCollision`/`waterline` |
| `floatOnWater` | вычисляется из `MoveDef::FloatOnWater()` для Ship; `UnitDef::floater` не требуется |

## Пример (иллюстративно)

```lua
-- units/submarine.lua (не запускалось)
local unitDef = {
    name          = "submarine",
    objectName    = "submarine.s3o",
    movementClass = "Sub1",         -- MoveDef: speedModClass=3, subMarine=true, minWaterDepth=-40
    canMove       = true,
    speed         = 42,
    rSpeed        = 15,
    maxAcc        = 0.05,
    maxDec        = 0.04,
    turnRate      = 500,
    turnInPlace   = false,
    footprintX    = 2,
    footprintZ    = 2,
    health        = 1100,
    metalCost     = 320,
    energyCost    = 200,
    buildTime     = 18,

    sonarDistance = 600,
    sonarStealth  = false,
    radarDistance = 0,
    stealth       = true,           -- не видна радару над водой
    waterline     = 0,              -- используется, только если MoveDef.overrideUnitWaterline=false

    weapons = {
        [1] = { name = "sub_torpedo", maxAngleDif = 360 },
    },
    customParams = { role = "submarine" },
}
return { submarine = unitDef }
```

```lua
-- weapons/sub_torpedo.lua (иллюстративно; отдельный файл оружия)
return {
    sub_torpedo = {
        name        = "Submarine Torpedo",
        weaponType  = "TorpedoLauncher",
        turret      = true,
        range       = 430,
        weaponVelocity = 90,
        startvelocity = 8,
        weaponacceleration = 2,
        reloadTime  = 9,
        burst       = 2,
        burstRate   = 0.5,
        tracks      = true,
        turnRate    = 5000,
        submissile  = false,            -- торпеда только под водой
        fireSubmersed = true,           -- разрешить стрельбу из-под воды (waterweapon=true ставится автоматически)
        flighttime  = 30,
        damage      = { default = 300, ship = 320, sub = 240 },
        areaOfEffect = 18,
    },
}
```

## Ссылки

- [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L241-L346`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L241)
- [`rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L244-L266`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L244)
- [`rts/Sim/Weapons/TorpedoLauncher.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/TorpedoLauncher.cpp#L28)
- [`rts/Sim/Projectiles/WeaponProjectiles/TorpedoProjectile.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/TorpedoProjectile.cpp#L37)
- [`rts/Sim/Misc/LosHandler.cpp#L955-L975`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L955)
