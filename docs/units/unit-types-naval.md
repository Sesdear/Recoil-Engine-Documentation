# Морские юниты (корабль, Ship)

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`MoveDefHandler.cpp`, `ShipMoveMath.cpp`, `MoveMath.cpp`, `UnitDef.cpp`, `GroundMoveType.cpp`).

Корабль — наземный по классификации движка юнит с классом движения `Ship`: он ходит только по воде, использует `minWaterDepth` как глубину проходимости и обычно имеет торпеды/орудия. Страница описывает, как собрать корабль в `UnitDef`/`MoveDef`, какие оружия работают против подлодок и как проверить плавание из Lua.

## Как движок определяет корабль

Корабль — наземный юнит (`canMove=true`, `speed>0`, `canFly=false`, есть `movementClass`), чей `MoveDef::speedModClass = Ship (3)`. Класс задаётся в `moveinfo.tdf` (`speedModClass = 3`) либо угадывается по имени `name`: подстроки `"ship"` или `"boat"` → `Ship` (`ParseSpeedModClass`, [`MoveDefHandler.cpp#L86`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L86)). `followGround=false` для Ship, `depth = minWaterDepth`, `maxSlope` не рассчитывается (`// maxSlope = "n/a"`).

`MoveTypeFactory::GetMoveType` создаёт `CGroundMoveType` (корабль — `IsGroundUnit()`, поскольку `pathType != -1 && !canfly`). `CUnitLoader::NewCommandAI` даёт `CMobileCAI` или `CBuilderCAI`.

```lua
local ud = UnitDefs[unitDefID]
if ud.moveDef and ud.moveDef.smClass == 3 then
    Spring.Echo(ud.name, "is a Ship; depth:", ud.moveDef.depth, "submarine:", ud.moveDef.isSubmarine)
end
```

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

### Проверка в игре

1. Создайте `MoveDef` с `name = "Ship3"`, `speedModClass = 3`, `minWaterDepth = -20` и поместите корабль на воду (или создайте через `Spring.CreateUnit` в воде).
2. Проверьте `GetUnitMoveTypeData(unitID).name == "ground"`, что юнит не выходит на сушу и тормозит в мелководье согласно `minWaterDepth`.
3. Проверьте, что торпеды (`TorpedoLauncher`) не стреляют по наземным целям, а `depth_charge` с `waterweapon=true` может поражать подводные.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Корабль идёт по суше | `minWaterDepth` слишком мал (слишком отрицательный) или `speedModClass` не Ship | Задайте `speedModClass = 3` и `minWaterDepth` по глубине карты; `maxSlope` для Ship не работает |
| Корабль застрял на мели | `minWaterDepth` больше локальной глубины (клетка мельче) | Уменьшите `minWaterDepth` (сделайте более отрицательным) или создайте корабль на глубокой воде |
| Торпеда не стреляет по подлодке | `submissile=false` и цель не в воде; `TorpedoLauncher` от надводного корабля требует цель в воде | Проверьте `smClass`, `waterweapon`, `fireSubmersed`; для надводных целей используйте `submissile=true` только если нужно |
| `canSubmerge = true` не погружает корабль | `canSubmerge` работает только при `canFly=true` | Для подлодки задайте `MoveDef.subMarine = true`; см. [unit-types-submarines.md](unit-types-submarines.md) |
| `waterline` в `UnitDef` не влияет | `MoveDef.overrideUnitWaterline=true` по умолчанию | Установите `overrideUnitWaterline = false` в `MoveDef` или задайте `waterline` в `MoveDef` |
| Щит не появляется | Неверный `weaponType` или отсутствуют поля `shield.*` | Используйте `weaponType = "Shield"` и вложенную таблицу `shield`; см. [interceptors-and-shields](../weapons/interceptors-and-shields.md) |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `MoveDefHandler.cpp#L208-L349`: `speedModClass = Ship (3)`; `FloatOnWater()` = `Hover || Ship`; `followGround` = `Tank || KBot`; `depth = minWaterDepth` для Ship; `waterline` по умолчанию `1`; `overrideUnitWaterline` default `true`; `hasUnderwaterCollision = isSubmarine || (followGround && depth > height) || (waterline > 0 && maxWaterDepth > waterline)`.
    - `ShipMoveMath.cpp#L11`: `ShipSpeedMod` проверяет `-height >= depth` и в направленном варианте запрещает `height >= 0`; `maxSlope` не используется (`MoveDefHandler.cpp`: `// maxSlope = "n/a"`).
    - `GroundMoveType.cpp#L520-L523`: `turnAccel = turnRate * 0.033` для Ship; `#L3277`: выбор `waterline` (`overrideUnitWaterline ? moveDef->waterline : unitDef->waterline`).
    - `MoveDefHandler.cpp#L586-L588`: `speedModMults.*` default `1.0` (комментарии: старые `0.35`/`0.10`/`0.65`); `shipSpeed` из `MapInfo::TerrainType`; флаги pathfinding (`allowTerrainCollisions`, `allowRawMovement`, `avoidMobilesOnPath`, `allowDirectionalPathing`, `preferShortestPath`, `heatMapping/flowMapping`) описаны в [movedefs](../definitions/movedefs/index.md).
    - `TorpedoLauncher.cpp#L28`: `CTorpedoLauncher::TestTarget` — при `weaponMuzzlePos.y > 0` цель обязана быть в воде (`TargetInWater`); при `y <= 0` и `submissile=false` тоже; `TorpedoLauncher` принудительно выставляет `waterweapon=true` (`WeaponDef.cpp#L518-L520`).
    - `WeaponProjectile.cpp#L108`: `waterweapon` → `ignoreWater = true`; `CheckGroundCollisions` всё равно сталкивается с дном при `belowGround`; `Weapon.cpp#L1094-L1100`: запрет неподходящих целей (надводный по подводным, подводный по надводным); `fireSubmersed` fallback на `waterweapon` (`WeaponDef.cpp#L100-L102`).
    - `UnitDef.cpp#L519`: `canSubmerge = table.GetBool("canSubmerge", false) && canfly`; `UnitDef.waterline` default `0` (`UnitDef.cpp#L432`); `floatOnWater` для юнитов без `MoveDef` из `floater`/`WaterLine`.

??? info "Источники и проверка достоверности"
    - [`rts/Sim/MoveTypes/MoveMath/ShipMoveMath.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/ShipMoveMath.cpp#L11)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L208-L349`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L208)
    - [`rts/Sim/Weapons/TorpedoLauncher.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/TorpedoLauncher.cpp#L28)
    - [Подлодки](unit-types-submarines.md) · [Торпеды](../weapons/weapon-types.md) · [MoveDef](../definitions/movedefs/index.md)
    - Примеры `destroyer`/`destroyer_weapons` иллюстративные, не запускались; поля сверены с `UnitDef.cpp`/`WeaponDef.cpp`.

## Связанные материалы

- [Подводные лодки](unit-types-submarines.md) · [Движение](movement-basics.md) · [MoveDefs](../definitions/movedefs/index.md)
- [Оружие: наведение](../weapons/targeting-and-aiming.md) · [Перехватчики и щиты](../weapons/interceptors-and-shields.md) · [Оружие: виды](../weapons/weapon-types.md)
- [Маскировка и сенсоры](cloaking-detection.md) · [Примеры для юнитов](examples.md)

## Следующий шаг

Изучите [подводные лодки](unit-types-submarines.md).
