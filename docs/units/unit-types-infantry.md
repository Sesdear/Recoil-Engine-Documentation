# Пехота (KBot)

**Статус:** `VERIFIED_SOURCE` для механик; конфигурационные рекомендации — практика на основе кода, не жёсткие требования движка. Полный список полей — [`UnitDef` reference](../definitions/unitdefs/reference.md).

## Как движок узнаёт «пехоту»

Отдельного класса `CInfantry` нет. Пехота в терминах движка — наземный юнит с `MoveDef::speedModClass = KBot (1)`:

- `canMove = true`, `speed > 0`, `canFly = false`, `movementClass = "<имя MoveDef>"` → `UnitDef::RequireMoveDef()` истинно, `UnitDef.cpp#L599` находит `MoveDef`, `pathType != -1` → `IsGroundUnit() == true`.
- `MoveTypeFactory::GetMoveType` создаёт `CGroundMoveType`; `CUnitLoader::NewCommandAI` — `CMobileCAI` или `CBuilderCAI` (если есть `builder`).
- `MoveDef.speedModClass` (или имя с `tank`/`hover`/`ship`/`boat`; иначе KBot) определяет проходимость: KBot пропускает наклоны до своего `maxSlope` (по умолчанию вход 60° → внутреннее значение 1.0), использует `kbotSpeed` из типов местности карты (`MapInfo::TerrainType`), по умолчанию имеет `followGround=true`. См. [movement-basics.md](movement-basics.md), [movedefs](../definitions/movedefs/index.md).

## Типичные поля `UnitDef`

| Поле | Комментарий |
|---|---|
| `footprintX`/`footprintZ` | Для пехоты обычно 1×1 (`xsize = zsize = 2` после `SPRING_FOOTPRINT_SCALE=2`); чем больше, тем выше требования к ширине прохода и транспорту |
| `speed` | элмо/с; `rSpeed` — задний ход (если 0 — назад не ездит) |
| `maxAcc`/`maxDec` | элмо/кадр²; для лёгкой пехоты обычно высокие (быстрый разгон/торможение) |
| `turnRate` | единицы 1/65536 оборота за кадр; `turnInPlace` (по умолчанию true) и `turnInPlaceSpeedLimit`/`turnInPlaceAngleLimit` управляют поворотом на ходу |
| `health`, `mass` | `mass` по умолчанию равен `metalCost`; влияет на импульс, транспорт и сейсмику (`seismicSignature` вычисляется как `sqrt(mass/100)` для KBot/Tank, если не задан явно) |
| `armorType` через `armor.txt` | Обычно лёгкая броня; урон задаётся таблицей `damage` оружия по классу брони |
| `minCollisionSpeed`, `slideTolerance`, `separationDistance` | Предотвращение давки/застревания и расталкивания |
| `transportSize`/`transportMass`/`minTransportSize` | Учитываются транспортом; `cantBeTransported` по умолчанию `false` для мобильных |
| `cloakCost`/`cloakCostMoving`/`canCloak` | См. [cloaking-detection.md](cloaking-detection.md); помните, что энергия не списывается автоматически |
| `canCapture`, `canRepair`, `canReclaim`, `canResurrect` | Только при `builder=true` и соответствующих скоростях (см. `UnitDef.cpp#L397-L421`) |
| `highTrajectory` | Входной ключ `UnitDef`; в Lua-прокси поле называется `highTrajectoryType`: `0` — низкая, `1` — высокая (`useHighTrajectory = (highTrajectoryType == 1)`), `2` — доступна команда `CMD_TRAJECTORY` (`UnitDef.cpp#L508`, `Unit.cpp#L319`, `#L1750`) |
| `fireState`/`moveState` | `-1` — наследовать/по умолчанию; иначе начальное состояние (`0..3`/`0..2`) |

## Вооружение и поведение

- Типичные оружия пехоты — `Rifle` (мгновенный луч, `defInterceptType=128`), `EmgCannon` (снаряд-спрайт), `LaserCannon` (болт), `Cannon` (малокалиберный баллистический), `Melee` (урон в контакте). Класс оружия выбирается по `weaponType` (`WeaponLoader::LoadWeapon`, [`WeaponLoader.cpp#L100`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponLoader.cpp#L100)).
- `turret=true` (в `WeaponDef`!) позволяет оружию наводиться в пределах `maxAngle`/`mainDir`; для пехоты часто `turret=false` (`onlyForward=true` → оружие стреляет только по направлению корпуса, `Weapon.cpp#L570-L572`), но тогда `tolerance` (`maxAngle`) задаёт конус, а `maxFireAngle` (`firetolerance`) — порог принудительного перенаведения.
- `onlyTargetCategory`/`badTargetCategory` в таблице элемента `UnitDef.weapons` ограничивают/понижают приоритет целей по категориям (`UnitDef.cpp#L26-L59`, `UnitDef.cpp#L756`).
- `SB`-наведение/упреждение: `predictBoost`, `leadLimit`, `targetMoveError`, `ownerExpAccWeight` (см. [weapons/targeting-and-aiming.md](../weapons/targeting-and-aiming.md)).

## Опыт и боевая роль

Пехота быстро набирает `experience` за счёт добивания юнитов с малым `power`: формула `0.1 * expMult * attackerPower / victimPower` (в `DoDamage` — `power / attacker->power` для получающего атакующего: чем меньше `power` у цели относительно атакующего, тем больше опыта; при равном `power` — `0.1 * damageFraction`). См. [experience.md](experience.md).

## `Cloak`

- `initCloaked=true` ставит `wantCloak=true` при создании (`Unit.cpp#L307`); `minCloakDistance`/`decloakDistance` задаёт радиус принудительного снятия маскировки; `decloakOnFire=true` снимает маскировку при выстреле (`Weapon.cpp#L594`); `decloakSpherical` — форма проверки.
- `Spring.SetUnitCloak(unitID, bool)`/`CMD_CLOAK` меняют `wantCloak`. В `2026.11.11` `cloakCost`/`cloakCostMoving` не тратятся движком — нужен гаджет на `AllowUnitCloak` (подробнее в [cloaking-detection.md](cloaking-detection.md)).

## Пример (иллюстративный `UnitDef`)

```lua
-- units/light_infantry.lua (пример конфигурации, не запускался)
local unitDef = {
    name          = "light_infantry",
    humanName     = "Light Infantry",
    objectName    = "light_infantry.s3o",
    script        = "light_infantry.lua",
    buildPic      = "light_infantry.png",

    health        = 120,
    metalCost     = 40,
    energyCost    = 20,
    buildTime     = 8,
    mass          = 40,

    movementClass = "KBot1",
    canMove       = true,
    speed         = 45,
    rSpeed        = 25,
    maxAcc        = 0.25,
    maxDec        = 0.25,
    turnRate      = 3000,
    turnInPlace   = true,
    footprintX    = 1,
    footprintZ    = 1,

    builder       = false,
    canGuard      = true,
    canPatrol     = true,
    canFight      = true,

    weapons = {
        [1] = {
            name = "light_rifle",              -- имя WeaponDef (weapons/light_rifle.lua)
            maxAngleDif = 120,                 -- сектор наведения в градусах
            badTargetCategory = "air",         -- категории-штрафы (строка имён)
            onlyTargetCategory = "infantry light", -- только эти категории
        },
    },
}

return { light_infantry = unitDef }
```

```lua
-- weapons/light_rifle.lua (иллюстративно; отдельный файл)
return {
    light_rifle = {
        name       = "Light Rifle",
        weaponType = "Rifle",
        turret     = false,        -- стреляет по курсу корпуса (onlyForward)
        range      = 190,
        reloadTime = 0.8,
        damage     = { default = 18 },
        soundStart = "rifle_fire",
        rgbColor   = { 1.0, 0.9, 0.4 },
    },
}
```

Примечания: `badTargetCategory`/`onlyTargetCategory` — строки категорий, разделённых пробелами (`CCategoryHandler::GetCategories`); `onlyTargets`/`badTargets` существуют только в Lua-представлении `UnitDefs[id].weapons[i]` и не читаются из файла. `turret` задаётся в `WeaponDef`, а `maxAngleDif`/`mainDir` — в `UnitDefWeapon`.

## Ссылки

- [`UnitDef::ParseWeaponsTable`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L756)
- [`MoveDef::ParseSpeedModClass`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L86)
- [`Unit.cpp` — Init/Walk/Cloak/Experience](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L202)
