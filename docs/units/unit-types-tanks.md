# Танки (Tank / бронетехника)

**Статус:** `VERIFIED_SOURCE` для правил движения/оружия/коллизий; рекомендации — практика на основе кода.

## Идентификация в движке

Танк — наземный юнит (`canMove=true`, `speed>0`, `canFly=false`) с `MoveDef::speedModClass = Tank (0)`. `speedModClass` берётся из `moveinfo.tdf` или угадывается по имени (`...tank...`). `CGroundMoveType` использует `tankSpeed` из `MapInfo::TerrainType` для клеток карты и формулу `GroundSpeedMod` с `maxSlope` по умолчанию 60° (вход MoveDef, внутреннее значение `1 - cos(...)`).

В отличие от KBot, `Tank`-класс в `MoveMath` не имеет отдельной геометрии; отличие — только `speedModClass`, `depthModParams`, `followGround=true`, `TerrainType::tankSpeed`, а также `speedModMults` (влияние на path-cost клеток, занятых мобильными юнитами).

## Движение и поворот

- `turnInPlace=false` часто используется для танков/кораблей: `CGroundMoveType::ChangeSpeed` не даёт скорости упасть ниже `turnInPlaceSpeedLimit` (если она меньше `turnMaxSpeed`), а при `turnInPlaceAngleLimit > 0` скорость не снижается при малом угле поворота ([`GroundMoveType.cpp#L1326-L1358`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1326)). `turnAccel` для Tank/KBot = `turnRate * 0.333`, для Ship = `turnRate * 0.033` ([`GroundMoveType.cpp#L520`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L520)).
- `turnRate` задаётся в единицах 1/65536 полного оборота за кадр; `turnInPlaceSpeedLimit` по умолчанию вычисляется как `(turnRate / 65536) * 2π * SQUARE_SIZE / max(speed / 30, 1)` ([`UnitDef.cpp#L528-L536`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L528)).
- `rSpeed` включает задний ход (`canReverse`) и участвует в выборе направления в `WantReverse` (`GroundMoveType.cpp#L3670`).
- `slideTolerance` умножает `MoveDef::maxSlope` при проверке скольжения (0 — выключено) — `GroundMoveType.cpp#L3243`.
- `crushStrength` (`MoveDef` и `UnitDef`) / `crushResistance` определяют, может ли танк давить препятствия/юниты; `pushResistant` запрещает расталкивание; `collide`/`blocking` — коллизии.

## Оружие

- Танковая пушка — обычно `weaponType="Cannon"` (баллистический `CExplosiveProjectile`) или `LaserCannon`/`BeamLaser` для энергетических танков.
- **Башня:** `turret=true`, `mainDir`/`maxAngleDif` (`UnitDefWeapon`), `maxAngle`/`tolerance` (WeaponDef, в 16-битных угловых единицах). `turret=true` снимает `onlyForward`; без `turret` (`onlyForward=true`) оружие стреляет только в конусе направления корпуса (`Weapon.cpp#L570-L572`, [`Weapon.cpp#L886`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L886)).
- **`highTrajectory`:** `UnitDef.highTrajectory` (`0` — низкая, `1` — высокая, `2` — доступен переключатель `CMD_TRAJECTORY`) задаёт `highTrajectoryType` и `useHighTrajectory` в `CUnit::PreInit` (`Unit.cpp#L319`); оружие с `WeaponDef::highTrajectory=2` следует `owner->useHighTrajectory` в `CCannon::SlowUpdate` ([`Cannon.cpp#L149`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Cannon.cpp#L149)).
- `WeaponDef::heightBoostFactor`, `heightmod` и `range` учитываются в `CCannon::GetWantedDir`/`GetStaticRange2D`; для стрельбы через препятствия важны `avoidFriendly`/`avoidFeature`/`avoidGround` и `HaveFreeLineOfFire` (траектория проверяется `TrajectoryGroundCol`/`TestTrajectoryCone`, [`Cannon.cpp#L43-L116`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Cannon.cpp#L43)).
- `manualfire=true` (`commandfire`) отключает автоматическую наводку на цель и привязывает оружие к `CMD_MANUALFIRE`.

## Броня и живучесть

- `armorType` определяется по имени юнита в `armor.txt`/`ArmorDefs` (см. [stats-armor-categories.md](stats-armor-categories.md)); таблица `damage` оружия задаёт урон по классам.
- `damageModifier` (`armoredMultiple`) умножает получаемый урон; фланкирующий бонус (`flankingBonusMode`, `flankingBonusMax/Min`, `flankingBonusMobilityAdd`, `flankingBonusDir`) по умолчанию включён в `ModInfo` (режим 1, max 1.9, min 0.9) и поощряет обход с фланга: множитель урона зависит от направления атаки относительно `flankingBonusDir` и мобильности (`CUnit::GetFlankingDamageBonus`, [`Unit.cpp#L1259`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1259)).
- `hideDamage`, `showPlayerName`, `minCollisionSpeed` (порог урона от столкновений) настраиваются в `UnitDef`.
- При достаточной массе и `crushStrength` танк может раздавливать юнитов/фичи; проверка — `CMoveMath::CrushResistant` (`MoveMath.cpp#L230`).

## Пример конфигурации (иллюстративно)

```lua
-- moveinfo.tdf: [0] { name = "Tank2"; speedModClass = 0; footprintX = 2; footprintZ = 2; maxSlope = 60; crushStrength = 20; ... }
local unitDef = {
    name          = "battle_tank",
    objectName    = "battle_tank.s3o",
    movementClass = "Tank2",
    canMove       = true,
    speed         = 60,       -- elmo/s
    rSpeed        = 30,
    maxAcc        = 0.12,     -- elmo/frame^2
    maxDec        = 0.15,
    turnRate      = 1200,     -- 1/65536 turn per frame
    turnInPlace   = false,
    turnInPlaceAngleLimit = 15,
    footprintX    = 2,
    footprintZ    = 2,
    mass          = 3000,
    health        = 1800,
    metalCost     = 350,
    buildTime     = 20,
    highTrajectory = 2,
    weapons = {
        [1] = { name = "tank_cannon", mainDir = { 0, 0, 1 }, maxAngleDif = 360, badTargetCategory = "air" },
        [2] = { name = "tank_coax", maxAngleDif = 120, onlyTargetCategory = "infantry light" },
    },
    customParams = { role = "tank" },
}

return { battle_tank = unitDef }
```

```lua
-- weapons/tank_cannon.lua (иллюстративно; отдельный файл оружия)
return {
    tank_cannon = {
        name       = "Tank Cannon",
        weaponType = "Cannon",
        turret     = true,      -- тег WeaponDef, а не UnitDefWeapon
        range      = 350,
        weaponVelocity = 420,   -- projectilespeed elmo/s
        reloadTime = 3.0,
        accuracy   = 200,       -- угол в COB-единицах (tagFunction -> sin)
        damage     = { default = 140, heavy = 180, light = 90 },
        areaOfEffect = 24,
        edgeEffectiveness = 0.4,
        highTrajectory = 2,
        trajectoryHeight = 0,
    },
    tank_coax = {
        name       = "Tank Coax MG",
        weaponType = "Rifle",
        turret     = true,
        range      = 220,
        reloadTime = 0.8,
        damage     = { default = 25 },
    },
}
```

*Примечание:* в `UnitDef.weapons` вложенные таблицы читаются `UnitDefWeapon` (`UnitDef.cpp#L756`): поддерживаются строковое имя или `name`, `slaveTo`, `maxAngleDif`, `mainDir`, `badTargetCategory`, `onlyTargetCategory`, `fastAutoRetargeting`, `fastQueryPointUpdate`, `accurateLeading`, `weaponAimAdjustPriority`, `burstControlWhenOutOfArc`. Lua-поля `badTargets`/`onlyTargets` в `UnitDefs[id].weapons[i]` — вычисляемое представление, не входные ключи. `turret=true` должен быть в `WeaponDef`, а не в `UnitDef.weapons`.

## Ссылки

- [`rts/Sim/Units/UnitDef.cpp#L528` — turnRate/turnInPlace](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L528)
- [`rts/Sim/Weapons/Cannon.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Cannon.cpp#L43)
- [`rts/Sim/Units/Unit.cpp#L1259` — фланкирующий бонус](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1259)
