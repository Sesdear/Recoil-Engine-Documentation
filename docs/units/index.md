# Юниты

Здесь вы добавите один юнит и проверите, что его можно создать на карте. Параметры типа пишутся в `units/`, модель кладётся в `objects3d/`, а анимация живёт отдельно в `scripts/`. Если игра ещё не запускается, начните с [первого урока](../tutorials/01-first-game.md).

Этот раздел объясняет, как в Recoil Engine `2026.11.11` устроены юниты: от простого описания типа (`UnitDef`) до конкретного объекта на карте (`CUnit`). Сначала вы создадите учебный юнит `light_turret` по шагам, затем разберёте, из чего он состоит, а в конце найдёте карту остальных страниц раздела: жизненный цикл, бой, движение, транспорт, строительство и типовые классы юнитов.

??? info "Источники и проверка достоверности"

    **Статус раздела.** Факты о классах, полях и порядке вызовов помечены `VERIFIED_SOURCE`; данные получены из исходников движка (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Прикладные примеры конфигураций не запускались в движке, если это не указано отдельно. Полный перечень полей `UnitDef` — в сгенерированном [`../definitions/unitdefs/reference.md`](../definitions/unitdefs/reference.md) и `inventory/unitdefs.json`.

## Что это такое

**Юнит** — любой отдельный игровой объект на карте: танк, пехотинец, самолёт, корабль или здание. У него есть положение в мире, здоровье, принадлежность команде и набор возможностей.

В Recoil Engine юнит существует на двух уровнях:

- **`UnitDef`** (определение юнита) — Lua-таблица, которая описывает *тип*: сколько у него здоровья, сколько стоит постройка, какая модель, какое оружие и может ли он двигаться. Обычно лежит в `units/<имя>.lua` и возвращает таблицу `{ [имя] = unitDef }`.
- **Экземпляр юнита** (`CUnit`) — конкретный юнит на карте с уникальным числовым `UnitID`: его позиция, текущее здоровье, очередь команд, замаскированность, опыт и прочее.

Проще говоря, `UnitDef` — это чертёж, а экземпляр — построенная по чертежу единица. Один `UnitDef` может использоваться десятками экземпляров одновременно.

Рядом с определением в проекте лежат:

- **модель** (`.s3o` или `.3do`) в `objects3d/` и **текстура** в `unittextures/` — то, что видит игрок;
- **скрипт юнита** (COB или Lua unit script) — анимации, повороты башен, точки выстрела;
- **определения оружия** (`WeaponDef`) в `weapons/` — сами пушки, ракеты и параметры урона;
- **класс движения** (`MoveDef`) в `gamedata/movedefs.lua` / `moveinfo.tdf` — проходимость и скорость по местности;
- **команды и здоровье** — симуляция в гаджетах LuaRules, ИИ команд (`CommandAI`) и система урона (`DoDamage`).

## Зачем это нужно

Представьте RTS-матч: у одной команды на холме стоит неподвижная турель `light_turret`. Игрок видит её модель, может выделить, проверить здоровье и стоимость. Когда турель получает урон, меняется только здоровье *экземпляра*; описание типа при этом остаётся неизменным, и следующая турель, поставленная игроком, снова появится с полным здоровьем из `UnitDef`.

Такое разделение важно для разработки игры:

- вы описываете баланс и внешний вид один раз в `UnitDef` и переиспользуете для всех копий;
- можете менять параметры юнита правкой Lua-файла и перезапуском матча, не пересобирая движок;
- разные типы юнитов (танк, самолёт, фабрика) собираются из одних и тех же компонентов: полей `UnitDef`, выбранного движения, оружия и скрипта.

## Как это работает

1. Игра читает описание типа юнита из `units/`.
2. Когда на карте появляется экземпляр, он получает свою позицию, команду и здоровье. Движок подключает модель и остальные компоненты из описания.
3. Если описание не загрузилось, проверьте первую ошибку в `infolog.txt` и имя файла модели. Если тип загрузился, но его не видно на карте, проверьте, был ли юнит действительно создан.

??? note "Внутреннее устройство движка (C++)"

    Последовательность от файла до юнита в игре выглядит так:

    ```mermaid
    flowchart LR
        A["units/light_turret.lua"] --> B["gamedata/unitdefs.lua"]
        B --> C["CUnitDefHandler: UnitDef"]
        C --> D["Spring.CreateUnit / фабрика / /give"]
        D --> E["Экземпляр CUnit на карте"]
        E --> F["Модель + скрипт"]
        E --> G["Оружие CWeapon"]
        E --> H["Движение AMoveType"]
        E --> I["Команды CCommandAI"]
    ```

    1. **Загрузка определений.** При старте игры `gamedata/defs.lua` вызывает `gamedata/unitdefs.lua`, который читает `units/*.fbi` и `units/*.lua`. Каждый `UnitDef` попадает в C++-реестр.
    2. **Проверка модели.** Загрузчик проверяет, что у определения есть `objectName`/`objectname` и файл модели существует в `objects3d/`. Иначе определение удаляется с ошибкой в лог.
    3. **Создание экземпляра.** В матче юнит создаётся фабрикой, строителем, гаджетом через `Spring.CreateUnit` или тестовой командой `/give`.
    4. **Инициализация.** Движок создаёт `CUnit` (или специализированный подкласс), назначает команду, загружает модель, скрипт, оружие и выбирает тип движения и `CommandAI`.
    5. **Обновление.** Каждый кадр симуляция обновляет движение, команды, оружие, здоровье и сенсоры экземпляра, а клиент отрисовывает модель.

## Практическая реализация

Ниже — минимальный юнит, полностью совместимый с [уроком 02](../tutorials/02-first-unit.md). Основа — проект `minimal-game.sdd` из уроков 01–02; ассеты берём из [`examples/templates/rts-starter`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/rts-starter/README.md).

### 1. Подготовьте папки и ассеты

В папке вашей игры (`Recoil/games/minimal-game.sdd`) должны быть каталоги `units/`, `weapons/`, `objects3d/`, `unittextures/`. Скопируйте два файла из `examples/templates/rts-starter/`:

| Из шаблона `rts-starter` | В вашу игру | Назначение |
|---|---|---|
| `objects3d/starter_tank.s3o` | `objects3d/starter_tank.s3o` | модель юнита |
| `unittextures/starter_unit.tga` | `unittextures/starter_unit.tga` | текстура модели |

Не переименовывайте текстуру отдельно от модели: S3O хранит ссылку на файл текстуры.

### 2. Создайте `units/light_turret.lua`

```lua
return {
    light_turret = {
        name = "Light Turret",
        description = "My first unit",
        objectname = "starter_tank.s3o",
        script = "none.lua",

        health = 450,
        metalcost = 90,
        energycost = 60,
        buildtime = 120,

        canmove = false,
        canattack = false,
        footprintx = 2,
        footprintz = 2,
        sightdistance = 380,

        explodeas = "noweapon",
        selfdestructas = "noweapon",
    },
}
```

Ключ таблицы `light_turret` — внутреннее имя, по которому юнит вызывают команды и скрипты (`/give light_turret`, `Spring.CreateUnit("light_turret", ...)`). Поле `name` задаёт отображаемое имя, если не указан `humanName`. `objectname` — файл в `objects3d/` без пути к папке. `script = "none.lua"` означает, что анимации не используются; загрузчик ищет скрипт в `scripts/`.

### 3. Создайте заглушку `weapons/noweapon.lua`

Поля `explodeas` и `selfdestructas` ссылаются на `WeaponDef` для эффекта уничтожения. Пока создадим пустую заглушку:

```lua
return {
    noweapon = {
        name = "No Weapon",
        weapontype = "Cannon",
        range = 1,
        reloadtime = 1.0,
        weaponvelocity = 100,
        damage = { default = 0 },
        size = 1,
        rgbcolor = [[0.2 0.2 0.2]],
    },
}
```

Это не пушка юнита: в `UnitDef` нет поля `weapons`, поэтому `light_turret` не атакует. Заглушка нужна только для ссылок `explodeas`/`selfdestructas`.

Итоговая структура:

```text
minimal-game.sdd/
├── modinfo.lua
├── LuaRules/                  (из урока 01)
├── LuaUI/                     (из урока 01)
├── gamedata/                  (из урока 01)
├── units/light_turret.lua
├── weapons/noweapon.lua
├── objects3d/starter_tank.s3o
└── unittextures/starter_unit.tga
```

### 4. Запустите и создайте юнит

Запустите игру командой из [урока 01](../tutorials/01-first-game.md). В локальном матче откройте чат (обычно Enter) и введите:

```text
/cheat
/give light_turret
```

Команда создаёт юнит по внутреннему имени около курсора. Ожидаемый результат: на карте появилась модель `starter_tank.s3o`, юнит можно выделить, он не двигается и не стреляет. `/give` — тестовый способ, а не штатное производство в RTS.

### 5. Проверьте здоровье

Проверить, что движок видит определение и здоровье, можно через synced-гаджет. Добавьте в конец `LuaRules/Gadgets/hello_world.lua`:

```lua
function gadget:UnitCreated(unitID, unitDefID, unitTeam, builderID)
    local hp, maxHp = Spring.GetUnitHealth(unitID)
    Spring.Echo("Created", UnitDefs[unitDefID].name, "max HP:", maxHp)
end
```

Перезапустите матч и снова создайте юнит. В `infolog.txt` должно появиться `Created light_turret max HP: 450`. Замените в `units/light_turret.lua` `health = 450` на `health = 1000`, перезапустите игру и повторите `/give light_turret` — в логе будет `max HP: 1000`.

Тот же юнит можно создать из гаджета через `Spring.CreateUnit` (так устроен проект [`examples/projects/03-first-unit`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/README.md), проверенный headless-запуском `VERIFIED_RUNTIME` на загрузку и спавн, но не на визуальный рендер).

## Пример кода

Проект [03-first-unit](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/README.md) (синтаксически проверенный и прогнанный в headless-режиме для загрузки/спавна) использует спавн из synced-гаджета. Ниже — разбитый по частям **иллюстративный** вариант для `light_turret` (отдельным runtime-логом не проверялся).

### Часть 1. Определение юнита

```lua
-- units/light_turret.lua
return {
    light_turret = {
        name        = "Light Turret",
        description = "My first unit",
        objectname  = "starter_tank.s3o",
        script      = "none.lua",
        buildpic    = "light_turret.png", -- необязательно: иконка в UI

        health      = 450,
        metalcost   = 90,
        energycost  = 60,
        buildtime   = 120,

        canmove     = false,
        canattack   = false,
        footprintx  = 2,
        footprintz  = 2,
        sightdistance = 380,

        explodeas      = "noweapon",
        selfdestructas = "noweapon",
        customparams   = { role = "tutorial_unit" },
    },
}
```

`buildpic` и `customparams` необязательны. `customparams` — свободная таблица строк для Lua-кода игры; движок её не интерпретирует. `footprintX`/`footprintZ` задают размер занимаемой площади в клетках (внутри движок умножает их на `SPRING_FOOTPRINT_SCALE = 2`). `canmove = false` и отсутствие `speed > 0` делают юнит неподвижным — `MoveDef` ему не нужен.

### Часть 2. Гаджет спавна и проверки

```lua
-- LuaRules/Gadgets/light_turret_spawn.lua
function gadget:GetInfo()
    return {
        name    = "Light Turret Spawner",
        desc    = "Создаёт light_turret на стартовой позиции каждой команды",
        author  = "My Game",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

if not gadgetHandler:IsSyncedCode() then
    return false
end

local UNIT_NAME = "light_turret"

function gadget:GameStart()
    for _, teamID in ipairs(Spring.GetTeamList()) do
        if teamID ~= Spring.GetGaiaTeamID() then
            local x, _, z = Spring.GetTeamStartPosition(teamID)
            if x and z then
                local y = Spring.GetGroundHeight(x, z)
                local unitID = Spring.CreateUnit(UNIT_NAME, x, y, z, "south", teamID, false, true)
                if unitID then
                    local defID = Spring.GetUnitDefID(unitID)
                    local hp, maxHp = Spring.GetUnitHealth(unitID)
                    Spring.Echo("[light_turret] spawned", unitID, UnitDefs[defID].name, hp .. "/" .. maxHp)
                end
            end
        end
    end
end
```

`Spring.CreateUnit(unitDef, x, y, z, facing, teamID?, build?, flattenGround?, ...)` работает только в synced-контексте (`LuaRules`, `LuaGaia` synced). Строка `facing` (`"south"`, `"east"`, `"north"`, `"west"`) или число `0..3` задаёт начальный поворот. `build = false` создаёт готовый юнит, `flattenGround = true` выравнивает площадку. `Spring.GetUnitHealth` возвращает текущее и максимальное здоровье; их можно увидеть в `infolog.txt`.

### Часть 3. Проверка в игре

После запуска в `infolog.txt` ищите строки:

```text
[light_turret] spawned ... light_turret 450/450
```

Затем измените `health` в `units/light_turret.lua`, перезапустите матч и убедитесь, что второе число изменилось. Если юнит не появился, смотрите раздел «Типичные ошибки».

## Описание параметров

Ключевые поля `UnitDef` (полный справочник — [`../definitions/unitdefs/reference.md`](../definitions/unitdefs/reference.md)). Значения по умолчанию сверены с `rts/Sim/Units/UnitDef.cpp`; «—» означает, что значение не задано явно или зависит от контекста.

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `name` | string | `""` | Отображаемое имя, если не задан `humanName`; ключ таблицы — внутреннее имя | `name = "Light Turret"` |
| `humanName` | string | = `name` | Явное отображаемое имя | `humanName = "Light Turret"` |
| `description` | string | = внутреннее имя | Подсказка/описание юнита | `description = "My first unit"` |
| `objectName`/`objectname` | string | — (обязателен) | Файл модели в `objects3d/` | `objectname = "starter_tank.s3o"` |
| `script` | string | `<unitName>.cob` | Скрипт анимации; путь дополняется `scripts/` | `script = "none.lua"` |
| `health` | number | `100` (legacy `maxDamage`) | Максимальное здоровье; `<= 0` — ошибка загрузки | `health = 450` |
| `metalCost` | number | `0` (legacy `buildCostMetal`) | Стоимость в металле | `metalcost = 90` |
| `energyCost` | number | `0` (legacy `buildCostEnergy`) | Стоимость в энергии | `energycost = 60` |
| `buildTime` | number | `100` | Объём работы на постройку (не секунды); `<= 0` — ошибка | `buildtime = 120` |
| `mass` | number | `metalCost` | Масса (влияет на импульс, транспорт, сейсмику) | `mass = 120` |
| `canMove` | bool | `false` | Разрешить движение | `canmove = false` |
| `speed` | number | `0` | Максимальная скорость, элмо/с (legacy `maxVelocity` — элмо/кадр) | `speed = 48` |
| `movementClass` | string | — | Имя `MoveDef`; обязательно при `canMove && speed > 0 && !canFly` | `movementClass = "ground_small"` |
| `footprintX`, `footprintZ` | int | `1` | Размер футпринта в клетках (внутри `xsize = footprintX * 2`) | `footprintx = 2` |
| `sightDistance` | number | `0` | Радиус обзора LOS, элмо | `sightdistance = 380` |
| `canAttack` | bool | `true` | Разрешена ли команда атаки | `canattack = false` |
| `canSelfDestruct` | bool | `true` | Разрешает `CMD_SELFD`; в Lua поле `canSelfD` | `canSelfDestruct = false` |
| `weapons` | table | `{}` | Массив оружий: строки или `{ name = "weaponName", ... }` | `weapons = { { name = "pulse_cannon" } }` |
| `maxThisUnit` | int | `MAX_UNITS` (32000) | Лимит юнитов типа на команду | `maxThisUnit = 10` |
| `customParams` | table | `{}` | Строковые пары для гаджетов; движок не интерпретирует | `customparams = { role = "tutorial_unit" }` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| В логе `removed <name> unitDef, missing model file` | Нет файла модели в `objects3d/` или неверное имя в `objectName` | Проверьте имя файла и расширение `.s3o`/`.3do`; не пишите путь `objects3d/` в поле |
| В логе `removed <name> unitDef, missing objectname param` | Не задано поле `objectName`/`objectname` | Добавьте поле с именем файла модели |
| `/give light_turret` ничего не делает | Не включён cheat, матч не запущен или неверное внутреннее имя | Введите `/cheat`, проверьте ключ таблицы (строчные буквы), посмотрите ошибки в `infolog.txt` |
| Ошибка `Couldn't find WeaponDef NOWEAPON` | Нет заглушки `noweapon` для `explodeas`/`selfdestructas` | Создайте `weapons/noweapon.lua` с ключом `noweapon` |
| `bad unitDef name/ID` при `Spring.CreateUnit` | Вызывается из unsynced-кода или имя не загружено | Вызывайте только из `LuaRules/Gadgets` после проверки `IsSyncedCode()`, сверьте имя |
| `Couldn't find a MoveClass` | Указан `canMove = true` и `speed > 0`, но `movementClass` отсутствует или не найден | Добавьте `MoveDef` в `gamedata/movedefs.lua` или уберите движение у статичного юнита |
| Юнит есть, но не двигается/не стреляет | `canmove = false`/`canattack = false` или нет `weapons` | Для статичной турели это ожидаемо; см. [урок 03](../tutorials/03-first-weapon.md) и [движение](movement-basics.md) |
| `health <= 0` или `buildTime <= 0` | Некорректное значение поля | Поставьте положительные числа |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    Конкретный юнит на карте — объект `CUnit` (`rts/Sim/Units/Unit.h`), наследник `CSolidObject` → `CWorldObject`; тип описывает `UnitDef`, наследник `SolidObjectDef` (`rts/Sim/Units/UnitDef.h`). `unitDefID` — индекс в `unitDefsVector` (`UnitDefs[id]` в Lua), а `UnitID` — слот в `CUnitHandler::units` (0…`maxUnits-1`). ID переиспользуются после удаления через `SimObjectIDPool`; в Lua ID освобождается с задержкой после смерти (`CUnitHandler::DeleteUnit`, [`UnitHandler.cpp#L277`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L277)); `Spring.DestroyUnit(..., cleanupImmediately=true)` ускоряет переиспользование.

    - `UnitDef` (`rts/Sim/Units/UnitDef.h`, `UnitDef.cpp`) — разбор и хранение определения: здоровье, стоимость, оружие, `MoveDef`, флаги способностей, модель, скрипт, `armorType`, `category`, `customParams`.
    - `CUnit` (`rts/Sim/Units/Unit.cpp`) — экземпляр: `unitDef`, `featureDefID`, `moveType`, `moveDef`, `commandAI`, `script`, `weapons`, `localModel`, `team`, `allyteam`, `paletteIndex`, `heading`, `buildFacing`, `xsize`/`zsize`, `mass`, `health`/`maxHealth`, `cost`/`buildTime`, `armorType`, `category`; ресурсные поля `storage`, `harvestStorage`, `resourcesMake/Use`, `metalExtract`, `upkeep`/`makesResources`; сенсоры `losRadius`/`airLosRadius`, `radarRadius`, `sonarRadius`, `jammerRadius`, `sonarJamRadius`, `seismicRadius`, `seismicSignature`, `stealth`, `sonarStealth`; транспортные поля `transportedUnits`, `transporter`, `transportCapacityUsed`, `transportMassUsed`, `loadingTransportId`, `unloadingTransportId`; выделение и группы `isSelected`, `noSelect`, `noGroup`, `uiGroupHandlers[team]`; прочее `activated`, `beingBuilt`, `buildProgress`, `paralyzeDamage`, `captureProgress`, `experience`/`limExperience`, `delayedWreckLevel`, `deathScriptFinished`, `isDead`, `stunned`, `isCloaked`, `wantCloak`, `useHighTrajectory`.
    - Поля создаются в `CUnit::PreInit`/`PostInit` ([`Unit.cpp#L202`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L202), [`Unit.cpp#L335`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L335)).
    - `moveType` выбирает `MoveTypeFactory`; `commandAI` — `CUnitLoader::NewCommandAI`; `script` — COB-, Lua-инстанс или `CNullUnitScript`; `weapons` создаёт `CWeaponLoader::LoadWeapons` ([`WeaponLoader.cpp#L52`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponLoader.cpp#L52)).

    **Специализированные подклассы.** `CUnitHandler::NewUnit(const UnitDef*)` ([`UnitHandler.cpp#L73`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L73)) выбирает класс по предикатам `UnitDef`:

    | Условие (`UnitDef::...`) | Класс |
    |---|---|
    | `IsFactoryUnit()` (`isFactory`) | `CFactory` |
    | `IsMobileBuilderUnit() \|\| IsStaticBuilderUnit()` (`builder && buildSpeed>0 && buildDistance>0`) | `CBuilder` |
    | `IsBuildingUnit() && IsExtractorUnit()` (`extractsMetal>0 && extractRange>0`) | `CExtractorBuilding` |
    | иначе | `CUnit` |

    Предикаты определены в `rts/Sim/Units/UnitDef.h#L66-L89` ([`UnitDef.h#L66`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L66)). Фабрика должна быть и строителем, и зданием (`isFactory` проверяется в `UnitDef.cpp#L717`); если `isFactory=true` без `builder`/`yardMap`, движок сбрасывает флаг с предупреждением.

    **Загрузка определений.** `gamedata/defs.lua` последовательно загружает `unitDefs`, `featureDefs`, `weaponDefs`, `armorDefs`, `moveDefs` и `defs_post` ([`defs.lua#L39`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/defs.lua#L39)). Для `UnitDefs`:

    1. выполняется `gamedata/unitdefs_pre.lua` (если есть);
    2. читаются `units/*.fbi` через TDF-парсер (`parse_fbi.lua`);
    3. читаются `units/*.lua` — они перекрывают FBI-записи с тем же именем;
    4. выполняется `gamedata/unitdefs_post.lua`;
    5. `CUnitDefHandler::Init` обрабатывает таблицу `UnitDefs`, затем `CleanBuildOptions()` и `ProcessDecoys()` ([`UnitDefHandler.cpp#L31`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDefHandler.cpp#L31)).

    В исходниках `2026.11.11` нет каталога `gamedata/unitdefs/*.lua` как места хранения определений: загрузчик читает `units/`. `gamedata/unitdefs.lua` — сборочный скрипт, а не сами определения ([`unitdefs.lua#L51`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unitdefs.lua#L51)).

    **Lua-представление.** В Lua доступны `UnitDefs` (по `unitDefID`), `UnitDefNames` (по имени), `Spring.GetUnitDefID`, `Spring.GetUnitDefDimensions` (`LuaUnitDefs.cpp`, `LuaSyncedRead.cpp`). Прокси `UnitDefs[id]` отдаёт поля из `InitParamMap()` ([`LuaUnitDefs.cpp#L558`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L558)); геттеры (`buildOptions`, `weapons`, `customParams`, `model`, `moveDef`, `sounds`, `modCategories`, `springCategories`, `noChaseCategories`) возвращают вложенные таблицы. Часть имён в Lua — legacy-алиасы (`canSelfD`, `sightDistance`/`losRadius`, `sightEmitHeight`/`losHeight`, `cruiseAltitude`/`wantedHeight`).

    **Лимиты и границы.** `MAX_UNITS = 32000`, `MAX_FEATURES = 32000` (`rts/Sim/Misc/GlobalConstants.h`, [`GlobalConstants.h#L114`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L114)). Глобальный `maxUnits` вычисляется как сумма лимитов команд (`CUnitHandler::Init`, [`UnitHandler.cpp#L113`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L113)); `UnitDef::maxThisUnit` ограничивает число юнитов типа на команду.

    В движке нет отдельного C++-класса юнита для танка, пехоты, самолёта или корабля: поведение складывается из полей `UnitDef`, выбранного `AMoveType`, `CCommandAI`, типа оружия/снаряда и скрипта. Исключения — `CBuilder`, `CFactory`, `CExtractorBuilding`.

    Определения (`UnitDef`) меняются только при загрузке (или в режиме редактирования определений, если он включён); экземпляр хранит копии многих величин (здоровье, броня, радиусы сенсоров, стоимость) и может менять их во время игры (`VERIFIED_SOURCE`).

??? info "Источники и проверка достоверности"
    - `rts/Sim/Units/Unit.h`, `Unit.cpp` — `CUnit`, урон, стройка, транспорт, маскировка, опыт.
    - `rts/Sim/Units/UnitDef.h`, `UnitDef.cpp` — разбор и хранение определения.
    - `rts/Sim/Units/UnitHandler.cpp`, `rts/Sim/Units/UnitLoader.cpp` — реестр ID, создание и удаление, выбор подкласса и `CommandAI`.
    - `rts/Sim/Units/UnitTypes/` — `CBuilder`, `CFactory`, `CExtractorBuilding`.
    - `rts/Sim/Units/CommandAI/` — очереди команд и исполнители.
    - `rts/Sim/Units/Scripts/` — COB- и Lua-скрипты, см. [анимации](../animations/index.md).
    - `rts/Lua/LuaUnitDefs.cpp`, `rts/Lua/LuaSyncedCtrl.cpp`, `rts/Lua/LuaSyncedRead.cpp` — Lua-интерфейс.
    - `rts/Sim/Misc/ModInfo.h`, `rts/Sim/Misc/ModInfo.cpp` — правила мода (`gamedata/modrules.lua`).
    - [Загрузчик определений `unitdefs.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unitdefs.lua#L51).
    - Учебные примеры: [урок 02 «Первый юнит»](../tutorials/02-first-unit.md), [проект 03-first-unit](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/README.md) и его [headless-лог](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/reports/runtime/examples/03-first-unit.log). Лог подтверждает загрузку и спавн, не визуальное отображение (`PARTIAL` для рендера).
    - Тот же `light_turret` в пошаговом уроке не проверялся отдельным runtime-логом; поля сверены с `UnitDef.cpp` (`VERIFIED_SOURCE`).

## Связанные материалы

- [Что такое юнит](what-is-unit.md) — подробнее о `UnitDef` и `CUnit`.
- [Жизненный цикл](lifecycle.md) — создание, стройка, смерть и удаление.
- [Примеры для юнитов](examples.md) — дополнительные примеры `UnitDef` и Lua.
- [UnitDefs: определения](../definitions/unitdefs/index.md) · [Справочник полей UnitDef](../definitions/unitdefs/reference.md)
- [Оружие](../weapons/index.md) · [Снаряды](../projectiles/index.md) · [Фичи](../features/index.md) · [Анимации](../animations/index.md) · [Модели](../models/index.md)
- [Урок 03. Первое оружие](../tutorials/03-first-weapon.md)

## Следующий шаг

Изучите [что такое юнит](what-is-unit.md), затем добавьте оружие по [уроку 03](../tutorials/03-first-weapon.md).

## Карта раздела

| Тема | Страница |
|---|---|
| Что такое юнит, `CUnit`, `UnitDef`, `UnitHandler`, ID | [what-is-unit.md](what-is-unit.md) |
| Создание, строительство, смерть, уничтожение, TeamChanged | [lifecycle.md](lifecycle.md) |
| Здоровье, броня, категории урона, `DamageArrayHandler` | [stats-armor-categories.md](stats-armor-categories.md) |
| Скорость, ускорение, поворот, `MoveDef` и типы движения | [movement-basics.md](movement-basics.md) |
| `Command`, `CommandAI`, очередь, `CMD.*`, `CommandDescription` | [commands.md](commands.md) |
| Строители и фабрики | [builders-and-factories.md](builders-and-factories.md) |
| Транспорт | [transports.md](transports.md) |
| Ремонт, реклейм, ресёррект, захват | [repair-reclaim-capture.md](repair-reclaim-capture.md) |
| Маскировка, сенсоры, LOS/радар/сонар/сейсмика | [cloaking-detection.md](cloaking-detection.md) |
| Ветеранство и боевой опыт | [veterancy.md](veterancy.md), [experience.md](experience.md) |
| Смерть, обломки, самоуничтожение | [wrecks-and-death.md](wrecks-and-death.md) |
| Группы и выделение | [groups-and-selection.md](groups-and-selection.md) |
| Типовые классы юнитов | [unit-types-infantry.md](unit-types-infantry.md), [unit-types-tanks.md](unit-types-tanks.md), [unit-types-apc-transport.md](unit-types-apc-transport.md), [unit-types-siege-artillery.md](unit-types-siege-artillery.md), [unit-types-aircraft.md](unit-types-aircraft.md), [unit-types-gunships-helicopters.md](unit-types-gunships-helicopters.md), [unit-types-naval.md](unit-types-naval.md), [unit-types-submarines.md](unit-types-submarines.md), [unit-types-buildings-factories.md](unit-types-buildings-factories.md), [unit-types-engineers-builders.md](unit-types-engineers-builders.md), [unit-types-resource-extractors.md](unit-types-resource-extractors.md) |
| Практические примеры `UnitDef`/Lua | [examples.md](examples.md) |

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Lua API](../lua-api/index.md){ .md-button }

[Далее: оружие →](../weapons/index.md){ .md-button .md-button--primary .lesson-next }

</div>
