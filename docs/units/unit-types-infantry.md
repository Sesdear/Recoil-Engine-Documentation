# Пехота (KBot)

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для механик; конфигурационные рекомендации — практика на основе кода, не жёсткие требования движка. Полный список полей — [`UnitDef` reference](../definitions/unitdefs/reference.md).

Пехота в Recoil Engine — это наземный мобильный юнит с классом движения `KBot`: он ходит по земле, поворачивается на месте и обычно имеет малый футпринт. Отдельного C++-класса пехоты нет; её поведение собирается из `UnitDef`, `MoveDef`, оружия и скрипта.

## Как движок узнаёт «пехоту»

- Наземный юнит: `canMove = true`, `speed > 0`, `canFly = false`, задан `movementClass`, указывающий на `MoveDef` со `speedModClass = KBot (1)` (или именем без `tank`/`hover`/`ship`/`boat`, тогда класс угадывается как KBot).
- После загрузки `UnitDef::RequireMoveDef()` истинно, `UnitDef.cpp#L599` находит `MoveDef`, `pathType != -1` → `IsGroundUnit() == true`.
- `MoveTypeFactory::GetMoveType` создаёт `CGroundMoveType`; `CUnitLoader::NewCommandAI` — `CMobileCAI` или `CBuilderCAI` (если есть `builder`).
- `MoveDef.speedModClass` определяет проходимость: KBot пропускает наклоны до своего `maxSlope` (по умолчанию вход 60° → внутреннее значение 1.0), использует `kbotSpeed` из типов местности карты (`MapInfo::TerrainType`), по умолчанию имеет `followGround=true`. См. [movement-basics.md](movement-basics.md), [movedefs](../definitions/movedefs/index.md).

Проверка типа из Lua:

```lua
local ud = UnitDefs[unitDefID]
if ud.moveDef and ud.moveDef.smClass == 1 then
    Spring.Echo(ud.name, "is a KBot")
end
```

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
| `canCapture`, `canRepair`, `canReclaim`, `canResurrect` | `canRepair`/`canReclaim` требуют `builder=true`; `canCapture`/`canResurrect` включаются явным флагом при скорости `> 0` (см. `UnitDef.cpp#L397-L421`) |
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

### Как проверить юнит в игре

1. Скопируйте модель в `objects3d/light_infantry.s3o` (или замените `objectName` на существующую, например `starter_tank.s3o` из `rts-starter`).
2. Создайте `weapons/light_rifle.lua` и добавьте `gamedata/movedefs.lua` с `name = "KBot1"` (`speedModClass = 1`) либо используйте `ground_small` из шаблона.
3. В локальном матче выполните `/cheat` и `/give light_infantry`, либо создайте юнит через `Spring.CreateUnit("light_infantry", x, y, z, 0, teamID)`.
4. Проверьте, что юнит поворачивается на месте, стреляет и не проходит слишком крутые склоны согласно `maxSlope` в `MoveDef`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `Couldn't find a MoveClass named KBot1` | Нет `MoveDef` с таким именем | Добавьте класс в `movedefs.lua`/`moveinfo.tdf` или укажите существующий |
| Юнит двигается как танк/не поворачивается на месте | `speedModClass` у `MoveDef` Tank или `turnInPlace=false` | Задайте `speedModClass = 1` (KBot) и `turnInPlace = true` |
| Оружие не стреляет по цели | `onlyTargetCategory` не включает категорию цели или `turret=false` без доворота корпуса | Проверьте категории юнита и `UnitDefs[id].weapons[i]`; добавьте `turret=true` в `WeaponDef` или `maxAngleDif` |
| `turret = true` в `UnitDef.weapons` не действует | Это тег `WeaponDef`, а не `UnitDefWeapon` | Перенесите в `weapons/light_rifle.lua` |
| Пехоту нельзя перевозить | `modInfo.transportGround=false` или `cantBeTransported=true` | Проверьте `modrules.lua` и поле `cantBeTransported` |
| Энергия не тратится на маскировку | `cloakCost` не списывается движком автоматически | Реализуйте гаджет на `AllowUnitCloak` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - Отдельного класса `CInfantry` нет. Классификация — только через `MoveDef::speedModClass == MoveDef::KBot (1)` и `UnitDef::IsGroundUnit()` (`pathType != -1 && !canFly`).
    - `UnitDef.cpp#L599` ищет `movementClass` в `MoveDefHandler`; `MoveTypeFactory::GetMoveType` возвращает `CGroundMoveType`; `CUnitLoader::NewCommandAI` выбирает `CMobileCAI`/`CBuilderCAI`.
    - `KBot` использует `GroundSpeedMod` с `slopeMod` по умолчанию `4 / (maxSlope + 0.001)`, `followGround = true`, `kbotSpeed` из `MapInfo::TerrainType`. `maxSlope` из `MoveDef`: вход в градусах, `DegreesToMaxSlope` → `1 - cos(clamp(deg, 0, 60) * 1.5°)`; при входе 60° внутреннее значение `1.0`.
    - `seismicSignature` при `-1` вычисляется как `sqrt(mass / 100)` для Tank/KBot (`UnitDef.cpp#L636`).
    - `canCapture`/`canResurrect` включаются только при явном флаге и `*Speed > 0`; `canRepair`/`canReclaim`/`canRestore` требуют `builder=true` (`UnitDef.cpp#L397-L421`).
    - `highTrajectory` читается в `UnitDef.cpp#L508`, копируется в `useHighTrajectory` (`Unit.cpp#L319`, `#L1750`); `fireState`/`moveState` инициализируются в `UnitDef` и наследуются/применяются в `PostInit`.
    - Оружие выбирается `WeaponLoader::LoadWeapon` по `weaponDef->type` (`WeaponLoader.cpp#L100`); `turret=false` выставляет `onlyForward=true` (`Weapon.cpp#L570-L572`); `maxFireAngle` — порог принудительного перенаведения.
    - Опыт: `DoDamage` (`Unit.cpp#L1391`) умножает на `power / attacker->power`; для парализатора и добивания оглушённых есть отдельные множители (`Unit.cpp#L1349-L1369`).
    - Маскировка: `initCloaked` → `wantCloak` (`Unit.cpp#L307`), `decloakOnFire` → `ScriptDecloak` при выстреле (`Weapon.cpp#L594`); `cloakCost`/`cloakCostMoving` только экспортируются.

??? info "Источники и проверка достоверности"
    - [`UnitDef::ParseWeaponsTable`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L756)
    - [`MoveDef::ParseSpeedModClass`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L86)
    - [`Unit.cpp` — `Init`/`Walk`/`Cloak`/`Experience`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L202)
    - [`WeaponLoader.cpp#L100`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponLoader.cpp#L100), [`Weapon.cpp#L570`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L570)
    - Примеры `light_infantry`/`light_rifle` иллюстративные, не запускались; имена полей сверены с `UnitDef.cpp`/`WeaponDef.cpp`.

## Связанные материалы

- [Движение](movement-basics.md) · [Характеристики и броня](stats-armor-categories.md) · [Маскировка](cloaking-detection.md) · [Опыт](experience.md)
- [Оружие: наведение](../weapons/targeting-and-aiming.md) · [MoveDefs](../definitions/movedefs/index.md) · [UnitDef reference](../definitions/unitdefs/reference.md)
- [Танки](unit-types-tanks.md) · [Инженеры и строители](unit-types-engineers-builders.md) · [Примеры для юнитов](examples.md)

## Следующий шаг

Перейдите к [танкам и бронетехнике](unit-types-tanks.md).
