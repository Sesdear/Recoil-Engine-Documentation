# UnitDefs — определения юнитов

**Статус:** `VERIFIED_SOURCE` (загрузка и парсинг: `cont/base/springcontent/gamedata/defs.lua`, `unitdefs.lua`, `unitdefs_post.lua`, `defs_post.lua`, `rts/Sim/Units/UnitDef.cpp`, `UnitDefHandler.cpp`, `rts/Lua/LuaUnitDefs.cpp`; полный справочник полей — [`reference.md`](reference.md), машинно-читаемый индекс — `inventory/unitdefs.json` (`253` поля, `209` изменяемых, `36` getter'ов, `8` устаревших).

## Где лежат определения

`gamedata/defs.lua` вызывает `LoadDefs('unitDefs')` → `gamedata/unitdefs.lua`:

1. `gamedata/unitdefs_pre.lua` (если существует) — выполняется до чтения файлов; имеет доступ к глобальным `UnitDefs` и `Shared`.
2. `units/*.fbi` — TDF/FBI-файлы через `parse_fbi.lua`; в корне должен быть `unitname` (иначе ошибка). Имя юнита берётся из `unitname`, приводится к нижнему регистру.
3. `units/*.lua` — возвращают таблицу `{ [unitName] = { ... } }` (имя ключа — строка, значение — таблица); **перекрывают** записи из `.fbi` с тем же именем.
4. `gamedata/download_builds.lua` — добавляет записи из download-билдов (если есть).
5. `gamedata/unitdefs_post.lua` (если существует) — постобработка (например, конвертация `pieceTrailCEGTag`/`pieceTrailCEGRange` в `sfxTypes.pieceExplosionGenerators`).
6. Проверки `gamedata/unitdefs.lua`: у каждого определения должен быть `objectName`/`objectname` и существующий файл модели (`objects3d/<object>`, `<object>.3do` или `.s3o`), иначе UnitDef удаляется с ошибкой в лог; из `buildOptions` удаляются несуществующие юниты (с предупреждением). Внимание: проверка модели выполняется по имени `objectName` и пути `objects3d/`.
7. `gamedata/defs.lua` после загрузки всех `*Defs` вызывает `LoadDefs('defs_post')` (`gamedata/defs_post.lua`), который фильтрует `MoveDefs`, не используемые ни одним `UnitDef` (кроме `dont_remove`).

Затем при старте симуляции `CUnitDefHandler::Init(LuaParser*)` читает таблицу `UnitDefs` из итогового парсера, создаёт `UnitDef` для каждого имени (`PushNewUnitDef`), проверяет `buildOptions` и обрабатывает `decoyFor`. Порядок ID соответствует порядку ключей, полученных из LuaParser; **ID 0 зарезервирован под dummy** (`unitDefsVector.emplace_back()` до цикла), первый реальный UnitDef получает ID 1. `CUnitDefHandler::SanitizeUnitDefs` очищает `wreckName`, если соответствующий `FeatureDef` не найден (`GetFeatureDef`).

```mermaid
flowchart LR
  A[units/*.fbi] --> C[unitdefs.lua]
  B[units/*.lua] --> C
  C --> D[unitdefs_post.lua]
  D --> E[defs.lua: UnitDefs]
  E --> F[CUnitDefHandler::Init]
  F --> G[UnitDefs[id] в Lua / C++]
```

## Соответствие входных ключей и Lua-полей

**Важно:** имена в файле конфигурации и в `UnitDefs[id]` часто различаются. `UnitDef` читает входные ключи в `UnitDef.cpp`; прокси `UnitDefs[id]` экспортирует поля уже C++-структуры (`LuaUnitDefs.cpp`).

| Группа | Входные ключи (примеры) | Поля Lua-прокси / примечания |
|---|---|---|
| Имя и описание | ключ таблицы → внутреннее `name`; `name` или `humanName` → `humanName`; `description` → `tooltip` | `UnitDefs[id].name` — **внутреннее имя в нижнем регистре**, `humanName` — отображаемое (из `humanName`, иначе из входного `name`); `description` и `tooltip` — алиасы на `tooltip` |
| Модель/иконка | `objectName` → `modelName` (обязателен), `buildPic`, `iconType`, `script` → `scriptName` (добавляется префикс `scripts/`, по умолчанию `<unitName>.cob`), `objectname` | В Lua нет `objectName`: доступны `modelname`, `modelpath`, `modeltype`, `model`, `height`, `radius`; `scriptName`/`scriptPath` — строка `scripts/...`; `cobID` |
| Стоимость/здоровье | `health` (legacy `maxDamage`), `metalCost` (legacy `buildCostMetal`), `energyCost` (legacy `buildCostEnergy`), `buildTime`, `mass` (по умолчанию `metalCost`), `crushResistance` | `health`, `metalCost`, `energyCost`, `buildTime`, `mass`; `realCost`/`realBuildTime` в Lua-прокси `UnitDefs` отсутствуют (внутренние расчётные поля C++ `UnitDef`) |
| Скорость/движение | `movementClass` (имя `MoveDef`), `speed` (legacy `maxVelocity` в элмо/кадр × `GAME_SPEED`), `rSpeed` (legacy `maxReverseVelocity`), `maxAcc` (legacy `acceleration`), `maxDec` (legacy `brakeRate`), `turnRate`, `turnInPlace`, `turnInPlaceSpeedLimit` | В Lua `speed` уже в элмо/с; `maxAcc`/`maxDec` — в элмо/кадр²; `maxSlope` в Lua **устаревшая функция**, возвращающая `-1` (входной `maxSlope` читается только для расчёта `maxHeightDif` у зданий); `moveData` устаревшая функция возвращает `nil`, используйте `moveDef` |
| Сенсоры/маскировка | `sightDistance`, `sightEmitHeight`/`losEmitHeight`, `airSightDistance`, `radarDistance`, `sonarDistance`, `radarDistanceJam`, `sonarDistanceJam`, `seismicDistance`, `seismicSignature`, `stealth`, `sonarStealth`, `cloakCost`, `cloakCostMoving`, `initCloaked`, `minCloakDistance`, `decloakSpherical`, `decloakOnFire` | Lua: `losRadius`, `losHeight`, `airLosRadius`, `radarRadius`, `sonarRadius`, `jammerRadius`, `sonarJamRadius`, `seismicRadius`, `stealth`, etc.; `cloakCost`/`cloakCostMoving` только экспортируются, в `2026.11.11` не списываются автоматически ([cloaking-detection.md](../../units/cloaking-detection.md)) |
| Броня/урон | `armorType` в файле **не читается**; броня определяется по имени юнита в `armor.txt` (`ArmorDefs`), `damageModifier` → `armoredMultiple` | `armorType` (int ID), `armoredMultiple`; подробнее [stats-armor-categories.md](../../units/stats-armor-categories.md) |
| Оружие | `weapons = { [1] = "weaponName", [2] = { name = "weaponName", ... } }` (или `def` в legacy-обработке `weapondefs_post.lua`), `explodeAs`, `selfDestructAs`, `weaponDefs` (встроенные определения) | `UnitDefWeapon` входные поля: `name`/строка, `slaveTo`, `maxAngleDif`, `mainDir`, `badTargetCategory`, `onlyTargetCategory`, `weaponAimAdjustPriority`, `fastAutoRetargeting`, `fastQueryPointUpdate`, `burstControlWhenOutOfArc`, `accurateLeading`. `turret` — **тег `WeaponDef`**, не `UnitDef.weapons`. Lua `UnitDefs[id].weapons[i]` — таблица `{ weaponDef, slavedTo, maxAngleDif, mainDirX/Y/Z, badTargets, onlyTargets }` (Lua-поля результата, **не входные ключи**) |
| Builder/фабрика | `builder=true`, `workerTime` → `buildSpeed`, `buildDistance` (мин. 38), `buildRange3D`, `repairSpeed`, `maxRepairSpeed`, `reclaimSpeed`, `resurrectSpeed`, `captureSpeed`, `terraformSpeed`, `canRestore`/`canRepair`/`canReclaim`/`canCapture`/`canResurrect`, `canAssist`, `canBeAssisted`, `canSelfRepair`, `buildOptions`, `isFactory`, `yardMap`, `levelGround`, `footprintX`/`footprintZ` | Lua `buildSpeed` (вход `workerTime`), `buildOptions` — getter-массив ID; `isFactory`/`isBuilding`/`isBuilder`/`isMobileBuilder`/`isStaticBuilder` — getter'ы. **Особенность:** в `LuaUnitDefs.cpp#L762` поле прокси `maxRepairSpeed` привязано к `ud.repairSpeed`, а не к `ud.maxRepairSpeed`; в `2026.11.11` чтение `UnitDefs[id].maxRepairSpeed` возвращает `repairSpeed` (`VERIFIED_SOURCE`, см. `inventory/unitdefs.json`) |
| Транспорт | `transportCapacity`, `transportSize`, `minTransportSize`, `transportMass`, `minTransportMass`, `loadingRadius`, `unloadSpread`, `transportUnloadMethod`, `isFirePlatform`, `holdSteady`, `releaseHeld`, `cantBeTransported`, `transportByEnemy`, `fallSpeed`, `unitFallSpeed` | См. [unit-types-apc-transport.md](../../units/unit-types-apc-transport.md); Lua `releaseHeld` по умолчанию `false`, `transportMass` по умолчанию `100000` |
| Ресурсы | `extractsMetal`, `extractRange` (**входной ключ игнорируется**: перезаписывается на `mapInfo->map.extractorRadius * (extractsMetal>0)`), `windGenerator`, `tidalGenerator`, `energyMake`, `metalMake`, `makesMetal`, `metalStorage`, `energyStorage`, `harvestMetalStorage`, `harvestEnergyStorage`, `metalUpkeep`/`metalUse`, `energyUpkeep`/`energyUse` | `needGeo` выставляется только `g`/`j` в `yardMap`; `power` по умолчанию `metalCost + energyCost/60`; см. [unit-types-resource-extractors.md](../../units/unit-types-resource-extractors.md) |
| Классификация/поведение | `category`, `noChaseCategory`, `canMove`, `canFly`, `canSubmerge` (только при `canFly`), `canAttack`, `canFight`, `canPatrol`, `canGuard`, `canRepeat`, `canCloak`, `canSelfDestruct`, `kamikaze`, `kamikazeDistance`, `maxThisUnit` (legacy `unitRestricted`), `isFeature`, `activateWhenBuilt`, `onoffable`, `highTrajectory`, `fireState`, `moveState`, `canManualFire`/`canDGun` | Lua `fireState`/`moveState`; `builder` (Lua-поле) устарело и возвращает `false` — используйте `isBuilder`; `type` и `isCommander`/`canCrash`/`canDGun` устарели (`false`/пустая строка) |
| Авиация | `canFly`, `hoverAttack`, `airStrafe`, `bankingAllowed`, `cruiseAltitude`/`cruiseAlt`, `airHoverFactor`, `wantedHeight`, `maxBank`/`maxPitch`, `turnRadius`, `canLoopbackAttack`, `factoryHeadingTakeoff` | Lua `canFly`, `hoverAttack`, `airStrafe`, `bankingAllowed`, `cruiseAltitude`, `dlHoverFactor`, `wantedHeight`, `maxBank`, `maxPitch`, `turnRadius`, `canLoopbackAttack`; классификация `isAirUnit`, `isHoveringAirUnit`, `isStrafingAirUnit`, `isFighterAirUnit`, `isBomberAirUnit` — getter'ы |
| Прочее | `customParams`, `SFXTypes` (точное имя ключа с заглавными буквами, `UnitDef.cpp#L725`; внутри `explosionGenerators`, `pieceExplosionGenerators`, `crashExplosionGenerators` — массивы имён CEG), `decal*`/`buildingDecal*`, `collisionVolume*`, `selectionVolume*`, `upright`, `collide`, `leaveTracks`, `track*` | `customParams` в Lua — getter-таблица; изменять через `editDefs` нельзя (getter/функция). `customParams` пишутся как строковые пары ключ-значение |

**`customParams`:** в Lua-прокси это **getter-функция** (таблица создаётся при чтении), поэтому `UnitDefs[id].customParams = {...}` не сработает даже при `editDefs` — задавайте `customParams` во входном файле.

## Особенности и подводные камни

- **`name` — ловушка:** во входном файле `name` — это отображаемое имя (если нет `humanName`), а в Lua `UnitDefs[id].name` — внутреннее имя (ключ таблицы в нижнем регистре). Для отображаемого используйте `humanName`.
- **`objectName`:** обязателен для загрузки `unitdefs.lua`; без него UnitDef удаляется. Расширение модели (`.3do`/`.s3o`/Assimp-формат) ищется в `objects3d/`; не указывайте путь `objects3d/` в `objectName`.
- **`armorType`:** не входной ключ. `UnitDef::armorType = damageArrayHandler.GetTypeFromName(name)`; `armor.txt` (`ArmorDefs`) сопоставляет имена юнитов бронеклассам (`default` = индекс 0), поэтому неизвестное имя юнита даёт броню `default` (индекс 0). Отдельно в `damage = { ... }` неизвестное имя бронекласса даёт индекс 0, после чего пара пропускается парсером `WeaponDef` и молча игнорируется (см. [weapondefs/index.md](../weapondefs/index.md)).
- **`maxSlope`:** входной ключ (у зданий) ограничивает `maxHeightDif`; в Lua `UnitDefs[id].maxSlope` — deprecated-функция, возвращающая `-1`, наклоны местности задаются `MoveDef.maxSlope`.
- **`extractRange`:** не задавайте в `UnitDef` для изменения радиуса добычи — он перезаписывается из `mapInfo->map.extractorRadius`; используйте `Spring.SetUnitMetalExtraction` или настройку карты.
- **`weapons`:** поле `turret` внутри `UnitDef.weapons[i]` ни на что не влияет; `onlyTargets`/`badTargets` — только Lua-getter'ы результата; входные ключи — `onlyTargetCategory`/`badTargetCategory` (строки категорий через пробел/запятую — см. `CCategoryHandler`).
- **`weaponDefs`:** вложенные определения оружия в `UnitDef` получают имена `<unitName>_<weaponName>` в `weapondefs_post.lua`; `UnitDef.weapons` может ссылаться на них уже по полному имени (или по короткому `def` в legacy-стиле — конвертируется post-скриптом).
- **`yardMap`:** для зданий без `yardMap` `IsBuildingUnit()` ложно; `needGeo` появляется только при `g`/`j`. Регистронезависимость входных ключей: `LuaParser` с `lowerCppKeys` ищет ключи без учёта регистра для C++-тегов, но Lua-таблицы и post-скрипты могут зависеть от точного имени — придерживайтесь camelCase как в документации.
- **Устаревшие Lua-поля:** `builder`, `floater`, `canDGun`, `canCrash`, `isCommander`, `moveData`, `type`, `maxSlope` — не используйте в новом коде; для проверки флагов применяйте getter'ы (`isBuilder`, `isFactory`, `canFly`, ...).
- **Изменение в рантайме:** запись в `UnitDefs[id].<field>` разрешена только когда включён `gs->editDefsEnabled` (synced-команда/действие `EditDefs`, см. [configuration/commands.md](../../configuration/commands.md)); иначе Lua выбрасывает ошибку `Attempt to write ...`; читать состояние можно через `Spring.IsEditDefsEnabled()`. Примитивные поля (`number`/`boolean`/`string`) записываются в C++-структуру, getter'ы и функции — только для чтения. Модификация определений на лету может рассинхронизировать клиентов/сломать кэши — используйте только в разработке/тестах.

## Пример `UnitDef`

```lua
-- units/scout_vehicle.lua (иллюстративно; не запускалось)
return {
    scout_vehicle = {
        -- name = "Scout Vehicle", -- человекочитаемое имя; в Lua UnitDefs[id].humanName
        humanName   = "Scout Vehicle",
        description = "Fast reconnaissance vehicle",
        objectName  = "scout_vehicle.s3o",
        script      = "scout_vehicle.lua", -- -> scripts/scout_vehicle.lua
        buildPic    = "scout_vehicle.png",
        iconType    = "default",

        health      = 260,
        metalCost   = 90,
        energyCost  = 60,
        buildTime   = 10,
        mass        = 90,

        movementClass = "Tank2",
        canMove     = true,
        speed       = 96,          -- элмо/с
        rSpeed      = 48,
        maxAcc      = 0.18,
        maxDec      = 0.22,
        turnRate    = 3200,
        turnInPlace = true,
        footprintX  = 2,
        footprintZ  = 2,

        sightDistance = 420,
        radarDistance = 600,
        seismicSignature = 6,

        canGuard    = true,
        canPatrol   = true,
        canAttack   = true,
        fireState   = 0,           -- 0 fire-at-will
        moveState   = 0,

        weapons = {
            [1] = {
                name = "scout_cannon",       -- WeaponDef в weapons/scout_cannon.lua
                maxAngleDif = 220,           -- полный угол сектора, градусы
                mainDir = { 0, 0, 1 },
                badTargetCategory = "air",
            },
        },
        explodeAs      = "scout_cannon_hit",
        selfDestructAs = "scout_selfd",
        customParams = { role = "scout" },
    },
}
```

## Ссылки

- [Сгенерированный справочник полей `UnitDefs`](reference.md)
- [`cont/base/springcontent/gamedata/unitdefs.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unitdefs.lua#L18)
- [`cont/base/springcontent/gamedata/unitdefs_post.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unitdefs_post.lua#L1)
- [`rts/Sim/Units/UnitDef.cpp#L282-L895`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L282)
- [`rts/Sim/Units/UnitDefHandler.cpp#L31-L110`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDefHandler.cpp#L31)
- [`rts/Lua/LuaUnitDefs.cpp#L56-L215`, `#L558-L920`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L56)
- [`rts/Game/SyncedGameCommands.cpp#L296-L306` — EditDefs](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp#L296)
- [Юниты](../../units/index.md) · [WeaponDefs](../weapondefs/index.md) · [FeatureDefs](../featuredefs/index.md) · [MoveDefs](../movedefs/index.md)
