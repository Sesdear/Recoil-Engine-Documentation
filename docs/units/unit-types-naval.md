# Морские юниты (корабль, Ship)

**Статус:** `VERIFIED_SOURCE` (`MoveDefHandler.cpp`, `ShipMoveMath.cpp`, `MoveMath.cpp`, `UnitDef.cpp`, `GroundMoveType.cpp`).

## Как движок определяет корабль

Корабль — наземный юнит (`canMove=true`, `speed>0`, `canFly=false`, есть `movementClass`), чей `MoveDef::speedModClass = Ship (3)`. Класс задаётся в `moveinfo.tdf` (`speedModClass = 3`) либо угадывается по имени `name`: подстроки `"ship"` или `"boat"` → `Ship` (`ParseSpeedModClass`, [`MoveDefHandler.cpp#L86`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L86)). `followGround=false` для Ship, `depth = minWaterDepth`, `maxSlope` не рассчитывается (`// maxSlope = "n/a"`).

`MoveTypeFactory::GetMoveType` создаёт `CGroundMoveType` (корабль — `IsGroundUnit()`, поскольку `pathType != -1 && !canfly`). `CUnitLoader::NewCommandAI` даёт `CMobileCAI` или `CBuilderCAI`.

## Движение по воде и ограничения

- `ShipSpeedMod` ([`ShipMoveMath.cpp#L11`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/ShipMoveMath.cpp#L11)): клетка проходима, если `-height >= depth` (где `depth = minWaterDepth`); в направленном варианте блокируется выход на сушу (`height >= 0`) и мелководье при движении вверх по склону. `maxSlope` игнорируется.
- `minWaterDepth` — минимальная глубина (отрицательное значение: чем меньше, тем ближе к берегу может подойти корабль). По умолчанию `MoveDef::GetDefaultMinWaterDepth() = -1e6f` (практически не ограничено, если не задать). `maxWaterDepth` для Ship не используется как `depth`, но участвует в `hasUnderwaterCollision` (`waterline > 0 && maxWaterDepth > waterline`, `MoveDefHandler.cpp#L346`).
- `waterline`: для Ship по умолчанию `1` (в `MoveDefHandler.cpp#L329-L337`); `overrideUnitWaterline` (по умолчанию `true`) определяет, какую ватерлинию использовать движению: `GroundMoveType`/`MoveMath` берут `MoveDef.waterline`, если `overrideUnitWaterline=true`, иначе `UnitDef.waterline` (`GroundMoveType.cpp#L3277`). `UnitDef.waterline` (по умолчанию `0`) задаётся в `UnitDef.cpp#L432` и экспортируется в Lua. Для плавучих юнитов без MoveDef `UnitDef::floatOnWater` вычисляется из `floater`/`WaterLine`; для Ship `MoveDef::FloatOnWater()` истинно (`speedModClass == Hover || Ship`), `waterline` хранится в `MoveDef`.
- `CGroundMoveType` для Ship: `turnAccel = turnRate * 0.033` (более инерционный разворот, чем у танков/ботов 0.333, [`GroundMoveType.cpp#L520-L523`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L520)); `turnInPlace` по умолчанию `true`, но для больших кораблей часто ставят `false` и `turnInPlaceSpeedLimit`/`turnInPlaceAngleLimit`; `speed`/`rSpeed`/`maxAcc`/`maxDec` работают как у наземных юнитов; `slideTolerance` может влиять на проходимость.
- `speedModMults` в `MoveDef` (`mobileIdleMult`/`mobileBusyMult`/`mobileMoveMult`) — множители path-cost для мобильных юнитов; в `MoveDefHandler.cpp#L586-L588` значения по умолчанию — `1.0` (в комментариях кода указаны старые значения `0.35`/`0.10`/`0.65`).
- `MapInfo::TerrainType::shipSpeed` — множитель скорости по типу местности для клеток под кораблём (для воды/мели). `allowTerrainCollisions`, `allowRawMovement`, `avoidMobilesOnPath`, `allowDirectionalPathing`, `preferShortestPath`, `heatMapping/flowMapping` — см. [movedefs](../definitions/movedefs/index.md).

## Вооружение и защита

- Корабли обычно несут `Cannon` (артиллерия), `MissileLauncher`, `TorpedoLauncher` (против подлодок; у корабля `waterweapon`/торпеды), `BeamLaser`, `LaserCannon`, `LightningCannon`; `turret=true` с `maxAngleDif=360` и `mainDir` — типично для башен.
- **Против подлодок:** `TorpedoLauncher` у надводного корабля стреляет только по целям в воде (`CTorpedoLauncher::TestTarget`: если `weaponMuzzlePos.y > 0` и цель не в воде — false; если под водой — цель должна быть в воде, если не `submissile`, [`TorpedoLauncher.cpp#L28`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/TorpedoLauncher.cpp#L28)). `projectileType = TorpedoLauncher` создаёт `TorpedoProjectile`; `waterweapon` принудительно `true` для этого типа.
- `waterweapon=true` у оружия задаёт `CWeaponProjectile::ignoreWater = true` (`WeaponProjectile.cpp#L108`): снаряд не сталкивается с поверхностью воды в `CheckGroundCollisions` (но всё равно сталкивается с дном/землёй при `belowGround`). Дополнительно `CWeapon::TestTarget` не разрешает не-waterweapon стрелять по подводным целям надводному владельцу и по целям в воде подводному владельцу (`Weapon.cpp#L1094-L1100`). `fireSubmersed` разрешает стрельбу из-под воды (если `aimFromPos.y <= 0`); при отсутствии тега он имеет fallback на `waterweapon` (`WeaponDef.cpp#L100-L102`). См. [weapons/targeting-and-aiming.md](../weapons/targeting-and-aiming.md).
- **Щиты и перехватчики:** `weaponType="Shield"` (`CPlasmaRepulser`) на корабле/базе; `shield.radius`, `shield.power`, `shield.powerRegen`, `shield.energyUse`, `shield.armorType`, `shield.interceptType`, `shield.repulser`, `shield.smart`, `shield.exterior`; см. [weapons/interceptors-and-shields.md](../weapons/interceptors-and-shields.md).
- `canSubmerge`: в `UnitDef.cpp#L519` читается как `udTable.GetBool("canSubmerge", false) && canfly` — это флаг авиации (ныряющий самолёт), а не подлодки. Для надводного корабля (`canfly=false`) он всегда `false`; погружение корабля задаётся `MoveDef.subMarine`, но `Ship`-корабль без `subMarine` не становится подлодкой.

## Пример (иллюстративно)

```lua
-- units/destroyer.lua (не запускалось)
local unitDef = {
    name          = "destroyer",
    objectName    = "destroyer.s3o",
    movementClass = "Ship3",       -- MoveDef: speedModClass = 3, minWaterDepth = -20
    canMove       = true,
    speed         = 48,
    rSpeed        = 18,
    maxAcc        = 0.04,
    maxDec        = 0.03,
    turnRate      = 450,           -- 1/65536 turn per frame, медленный разворот
    turnInPlace   = false,
    footprintX    = 5,
    footprintZ    = 3,
    mass          = 9000,
    health        = 4200,
    metalCost     = 900,
    energyCost    = 300,
    buildTime     = 34,
    -- minWaterDepth в UnitDef на движение Ship не влияет: глубину хода задаёт MoveDef (moveinfo.tdf)
    waterline     = 0,             -- используется, только если MoveDef.overrideUnitWaterline = false
    weapons = {
        [1] = { name = "destroyer_gun", maxAngleDif = 360, mainDir = { 0, 0, 1 } },
        [2] = { name = "depth_charge", maxAngleDif = 360 },
        [3] = { name = "torpedo_tube", maxAngleDif = 120, mainDir = { 1, 0, 0 } },
    },
    customParams = { role = "ship" },
}
return { destroyer = unitDef }
```

```lua
-- weapons/destroyer_weapons.lua (иллюстративно; отдельный файл оружия)
return {
    destroyer_gun = {
        name        = "Destroyer Gun",
        weaponType  = "Cannon",
        turret      = true,
        range       = 520,
        weaponVelocity = 380,
        reloadTime  = 3.5,
        burst       = 2,
        burstRate   = 0.25,
        damage      = { default = 120, heavy = 90, ship = 140 },
        areaOfEffect = 20,
    },
    depth_charge = {
        name        = "Depth Charge",
        weaponType  = "Cannon",
        turret      = true,
        range       = 300,
        weaponVelocity = 220,
        reloadTime  = 5,
        burst       = 3,
        burstRate   = 0.3,
        waterweapon = true,
        fireSubmersed = true,
        damage      = { default = 180, sub = 240 },
        areaOfEffect = 32,
    },
    torpedo_tube = {
        name        = "Torpedo Tube",
        weaponType  = "TorpedoLauncher",
        turret      = true,
        range       = 420,
        weaponVelocity = 80,
        reloadTime  = 8,
        tracks      = true,
        turnRate    = 6000,
        startvelocity = 10,
        weaponacceleration = 2,
        flighttime  = 20,
        damage      = { default = 260, ship = 300, sub = 200 },
        areaOfEffect = 16,
    },
}
```

Тег `weaponType="Shield"` для щита описан отдельно; в `UnitDef` его указывают как отдельный элемент `weapons`.

## Ссылки

- [`rts/Sim/MoveTypes/MoveMath/ShipMoveMath.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/ShipMoveMath.cpp#L11)
- [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L208-L349`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L208)
- [`rts/Sim/Weapons/TorpedoLauncher.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/TorpedoLauncher.cpp#L28)
- [Подлодки](unit-types-submarines.md) · [Торпеды](../weapons/weapon-types.md) · [MoveDef](../definitions/movedefs/index.md)
