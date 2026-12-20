# Определения Recoil Engine

Названия похожи, но назначение разное: `UnitDef` описывает тип юнита, `MoveDef` — где он может ехать, `WeaponDef` — параметры игрового оружия, `FeatureDef` — объекты вроде деревьев. Меняйте одно определение за раз и проверяйте после нового запуска матча.

Recoil Engine загружает описания игровых объектов из Lua-файлов (`gamedata/*.lua`) через `LuaParser` и специализированные обработчики. Эта версия документации описывает определения, которые реально обрабатываются движком **2026.11.11** (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).

Страница объясняет, зачем нужны определения, как они загружаются, как устроен минимальный пример и как проверить результат в игре. Полные таблицы параметров находятся в сгенерированных справочниках `reference.md`; здесь — вход и ключевые отличия входных имён от Lua-полей.

> **Граница движка и игры.** Движок читает перечисленные ниже поля и придаёт им фиксированный смысл. Поле `customParams` (а также произвольные ключи, не распознанные движком) не интерпретируется движком и предназначено для Lua-кода игры. Подробнее: [CustomParams](../configuration/customparams.md).

## Что это такое и зачем

**Определение** (definition, `*Def`) — Lua-таблица, которая описывает тип игрового объекта: юнита, оружия, фичи (камня, дерева, обломка) или класса движения. Движок читает определения один раз при загрузке игры и создаёт по ним C++-структуры; в рантайме Lua получает доступ к прокси-таблицам `UnitDefs`, `WeaponDefs`, `FeatureDefs` и `UnitDefs[id].moveDef`.

Зачем это нужно:

- **Баланс и поведение** задаются данными, без пересборки движка: здоровье, стоимость, оружие, проходимость, модель.
- **Повторное использование**: один `WeaponDef` может быть у многих юнитов, один `MoveDef` — у целой группы танков.
- **Связи между определениями**: `UnitDef.weapons` ссылается на `WeaponDef`, `UnitDef.movementClass` — на `MoveDef`, `UnitDef.corpse` — на `FeatureDef`.
- **Собственная логика игры** хранит параметры в `customParams` и читает их гаджетами.

## Справочники определений

| Определение | Руководство | Сгенерированный справочник | Машинно-читаемый индекс |
|---|---|---|---|
| `UnitDefs` | [UnitDefs](unitdefs/index.md) | [reference.md](unitdefs/reference.md) (253 Lua-поля) | `inventory/unitdefs.json` |
| `WeaponDefs` | [WeaponDefs](weapondefs/index.md) | [reference.md](weapondefs/reference.md) (182 тега + 130 Lua-полей) | `inventory/weapondefs.json` |
| `FeatureDefs` | [FeatureDefs](featuredefs/index.md) | [reference.md](featuredefs/reference.md) (43 Lua-поля) | `inventory/featuredefs.json` |
| `MoveDefs` | [MoveDefs](movedefs/index.md) | [reference.md](movedefs/reference.md) (33 ключа + 14 Lua-полей) | `inventory/movedefs.json` |

## Практическая реализация: минимальный пример

Типичный проект хранит определения в разных каталогах (подробнее — [Структура проекта](../project-structure/index.md)):

```text
MyGame.sdd/
├── modinfo.lua
├── gamedata/
│   ├── modrules.lua      # правила мода (modrules)
│   └── movedefs.lua      # или moveinfo.tdf — классы движения
├── units/
│   └── scout.lua         # return { scout = { ... UnitDef ... } }
├── weapons/
│   └── scout_gun.lua     # return { scout_gun = { ... WeaponDef ... } }
├── features/
│   └── rock.lua          # return { rock = { ... FeatureDef ... } }
└── objects3d/
    └── scout.s3o         # модель, на которую ссылается objectName
```

Минимальный `UnitDef` (полный справочник полей — [UnitDef reference](unitdefs/reference.md)):

```lua
-- units/scout.lua
return {
    scout = {
        name          = "Scout",
        description   = "Лёгкий разведчик",
        objectName    = "scout.s3o",
        health        = 260,
        metalCost     = 90,
        energyCost    = 60,
        buildTime     = 10,
        canMove       = true,
        speed         = 96,
        turnRate      = 3200,
        movementClass = "Tank2",
        footprintX    = 2,
        footprintZ    = 2,
        weapons = {
            [1] = { name = "scout_gun", maxAngleDif = 220 },
        },
        explodeAs = "noweapon",
        selfDestructAs = "noweapon",
    },
}
```

Минимальный `WeaponDef` (справочник — [WeaponDef reference](weapondefs/reference.md)):

```lua
-- weapons/scout_gun.lua
return {
    scout_gun = {
        name = "Scout Gun",
        weaponType = "LaserCannon",
        turret = true,
        range = 300,
        weaponVelocity = 500,
        reloadTime = 1.2,
        damage = { default = 30 },
    },
}
```

Связи: имя ключа `scout` — внутреннее имя юнита; `weapons[1].name = "scout_gun"` ссылается на ключ `scout_gun` в `weapons/*.lua`; `movementClass = "Tank2"` — на `name = "Tank2"` в `MoveDefs`; `objectName` — файл в `objects3d/`.

## Как проверить определения в игре

```lua
-- Synced-гаджет: вывод загруженных определений и их ключевых полей.
function gadget:GameStart()
    for id, ud in pairs(UnitDefs) do
        if ud.name == "scout" then
            Spring.Echo("UnitDefID", id, "humanName", ud.humanName, "health", ud.health)
            local move = ud.moveDef
            Spring.Echo("moveDef:", move and move.name, "smClass:", move and move.smClass)
            break
        end
    end
    for id, wd in pairs(WeaponDefs) do
        if wd.name == "scout_gun" then
            Spring.Echo("WeaponDefID", id, "type", wd.type, "range", wd.range)
            break
        end
    end
end
```

- В игре: `/cheat` + `/give scout` (после того как создана модель и определения загрузились без ошибок) — юнит появляется и может двигаться/атаковать.
- Из Lua: проверьте `UnitDefs`, `UnitDefNames`, `WeaponDefs`, `FeatureDefs`, а также `Spring.IsEditDefsEnabled()` перед попыткой записи в прокси-таблицы.
- В логе (`infolog.txt`) ищите ошибки `removed ... unitDef`, `Couldn't find a MoveClass`, `Couldn't find WeaponDef` и т. п.

## Основные отличия имён def ↔ Lua

Входные ключи в файлах определений и поля Lua-прокси часто различаются. Ниже — самые важные случаи; подробности — в руководствах [UnitDefs](unitdefs/index.md), [WeaponDefs](weapondefs/index.md), [FeatureDefs](featuredefs/index.md), [MoveDefs](movedefs/index.md).

| Объект | Входной ключ (файл) | Поле Lua / примечание |
|---|---|---|
| UnitDef | ключ таблицы | `UnitDefs[id].name` — внутреннее имя в нижнем регистре; `humanName` — отображаемое |
| UnitDef | `name` / `humanName` | входной `name` попадает в `humanName`, если `humanName` не задан |
| UnitDef | `objectName` / `objectname` | обязателен; модель в `objects3d/`; в Lua `modelname`/`modelpath`/`model` |
| UnitDef | `health` (legacy `maxDamage`) | `health` |
| UnitDef | `metalCost`/`energyCost` (legacy `buildCostMetal`/`buildCostEnergy`) | `metalCost`/`energyCost` |
| UnitDef | `workerTime` | `buildSpeed` |
| UnitDef | `sightDistance`/`airSightDistance` | `losRadius`/`airLosRadius` (есть legacy-алиас `sightDistance`) |
| UnitDef | `cruiseAltitude`/`cruiseAlt` | `wantedHeight` (есть alias `cruiseAltitude`) |
| UnitDef | `canSelfDestruct` | `canSelfD` |
| UnitDef | `armorType` | входной ключ **не читается**; броня определяется по имени юнита в `armor.txt`; Lua-поле — числовой ID |
| UnitDef | `maxSlope` | входной ключ только для `maxHeightDif` зданий; в Lua `UnitDefs[id].maxSlope` — deprecated-функция, возвращающая `-1` |
| UnitDef | `extractRange` | входной ключ **игнорируется**: перезаписывается `mapInfo->map.extractorRadius * (extractsMetal > 0)` |
| UnitDef | `maxRepairSpeed` | в Lua-прокси `2026.11.11` привязан к `ud.repairSpeed` (особенность `LuaUnitDefs.cpp#L762`) |
| UnitDef | `weapons` / `weaponDefs` | `weapons` — ссылки на `WeaponDef`; `weaponDefs` — встроенные определения с именами `<unitName>_<weaponName>`; `turret` — тег `WeaponDef` |
| UnitDef | `builder=true` | Lua-поле `builder` устарело и возвращает `false`; используйте getter `isBuilder` |
| WeaponDef | `name` | `description` (отображаемое имя) |
| WeaponDef | `weaponType` | `type` (по умолчанию `Cannon`) |
| WeaponDef | `areaOfEffect` | **диаметр**, при загрузке ×0.5 → радиус `damageAreaOfEffect` |
| WeaponDef | `shield = { ... }` | плоские поля `shieldRepulser`, `shieldRadius`, ... (fallback); `rechargeDelay` — верхнеуровневый ключ |
| FeatureDef | `description` | `tooltip` |
| FeatureDef | `health` / `damage` | `maxHealth` |
| FeatureDef | `indestructible` | `destructable` (инверсия при загрузке) |
| FeatureDef | `noselect` | Lua-ключ `noSelect` привязан к `fd.selectable` без инверсии — см. предупреждение в [FeatureDefs](featuredefs/index.md) |
| FeatureDef | `object` | getter `model`/`modelname`/`modelpath`/... |
| FeatureDef | `featureDead` | `deathFeatureID` (числовой ID) |
| FeatureDef | `footprintX`/`footprintZ` | `xsize`/`zsize` (уже ×2) |
| MoveDef | `speedModClass` | `UnitDefs[id].moveDef.smClass` |
| MoveDef | `maxSlope` | вход в градусах; в Lua `moveDef.maxSlope` — внутреннее значение `1 - cos(clamp(deg,0,60)*1.5°)` |
| MoveDef | `subMarine` | `moveDef.isSubmarine` |
| MoveDef | `footprintX`/`footprintZ` | `moveDef.xsize`/`zsize` (приведены к нечётным) |
| MoveDef | `depthMod` | `moveDef.depthMod` (линейный коэффициент `depthModParams.linearCoeff`) |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `removed <name> unitDef, missing objectname param` / `missing model file` | Нет `objectName` или файла модели в `objects3d/` | Добавьте модель и поле `objectName` без пути к папке |
| `Couldn't find a MoveClass named ...` | `movementClass` не совпадает с `MoveDef.name` | Сверьте имена (в нижнем регистре); добавьте `MoveDef` |
| `Couldn't find WeaponDef NOWEAPON` | У юнита нет `explodeAs`/`selfDestructAs` и заглушки `noweapon` | Добавьте `weapons/noweapon.lua` или укажите существующий `WeaponDef` |
| Lua-поле `UnitDefs[id].maxSlope` возвращает `-1` | Это deprecated-функция; наклон задаётся `MoveDef.maxSlope` | Используйте `UnitDefs[id].moveDef.maxSlope` |
| `UnitDefs[id].builder` всегда `false` | Устаревшее поле; проверка через getter | Используйте `UnitDefs[id].isBuilder` |
| `UnitDefs[id].maxRepairSpeed` равен `repairSpeed` | Особенность прокси в `2026.11.11` | Не используйте для чтения; сверяйтесь с конфигом/`maxRepairSpeed` цели в C++ |
| `extractRange` в `UnitDef` не меняет радиус добычи | Перезаписывается из `mapInfo->map.extractorRadius` | Настройте карту или `Spring.SetUnitMetalExtraction` |
| Запись в `UnitDefs[id].field` — ошибка `Attempt to write ...` | `editDefs` выключен или поле — getter | Меняйте входной файл; `editDefs` — только для разработки |
| `FeatureDefs[id].noSelect` ведёт себя наоборот | Известная особенность привязки к `selectable` | Для проверки используйте `not FeatureDefs[id].noSelect` или `Spring.GetFeatureNoSelect(featureID)` |

## Дополнительные определения и конфигурации

- [MapInfo](../maps/mapinfo.md) — параметры карты (`mapinfo.lua`).
- [ModInfo](../configuration/modinfo.md) — метаданные игры (`modinfo.lua`).
- [ModOptions](../configuration/modoptions.md) и [ModRules](../configuration/modrules.md).
- [Start scripts](../configuration/start-scripts.md) — сценарий запуска матча.
- [SoundDefs](../audio/sounddefs.md) — описания звуков.
- [Springsettings / Engine Config](../configuration/engine-config.md) — 348 переменных конфигурации движка.
- [Файловые форматы](../file-formats/index.md) — форматы и VFS.

## Технические подробности

??? note "Внутреннее устройство движка (C++): конвейер загрузки"
    1. `LuaParser` читает `gamedata/unitdefs.lua` (или эквивалентные файлы игры; точная схема загрузки зависит от `basecontent`/`gamedata` и описана в [Структуре проекта](../project-structure/index.md) и руководствах). `gamedata/defs.lua` последовательно вызывает `LoadDefs('unitDefs')`, `featureDefs`, `weaponDefs`, `armorDefs`, `moveDefs` и `defs_post` ([`defs.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/defs.lua)).
    2. `CUnitDefHandler`, `CWeaponDefHandler`, `CFeatureDefHandler`, `CMoveDefHandler` разбирают таблицы и заполняют C++-структуры.
    3. Метаданные `WeaponDefs` (описания, значения по умолчанию, fallback/scale) регистрируются через `DEFTAG`/`WEAPONTAG` в `rts/Sim/Weapons/WeaponDef.cpp` и доступны через `spring --list-def-tags` (182 тега в runtime 2026.11.11).
    4. Lua-прокси-таблицы (`UnitDefs[id]`, `WeaponDefs[id]`, `FeatureDefs[id]`) формируются в `rts/Lua/LuaUnitDefs.cpp`, `LuaWeaponDefs.cpp`, `LuaFeatureDefs.cpp`. Часть полей — вычисляемые getter'ы, недоступные для записи; обычные поля можно изменять при включённом `editDefs`.
    5. `MoveDef` доступен как `UnitDefs[id].moveDef` (Lua-таблица из `MoveDefTable()`).

    Особенности конкретных семейств (legacy-поля, `noSelect`, `maxSlope`, `extractRange`, `weaponDefs`, конвейер `WEAPONTAG`) подробно разобраны в руководствах и сгенерированных справочниках.

??? info "Статусы и проверка достоверности"
    Все записи в индексах получены из pinned исходников и/или официального бинарника 2026.11.11 (`VERIFIED_SOURCE` / `VERIFIED_RUNTIME`). Если поле не описано в doc-комментарии, это явно указано в сгенерированных таблицах; значения по умолчанию для `UnitDefs`/`FeatureDefs` требуют чтения парсеров (`UnitDef.cpp`, `FeatureDef.cpp`), поскольку движок не публикует для них машинно-читаемые метаданные через `--list-def-tags`.

    - [UnitDefs: загрузка и парсинг](unitdefs/index.md) · [WeaponDefs](weapondefs/index.md) · [FeatureDefs](featuredefs/index.md) · [MoveDefs](movedefs/index.md)
    - [Сгенерированные справочники](unitdefs/reference.md): `UnitDefs`, `WeaponDefs`, `FeatureDefs`, `MoveDefs` — редактируются генератором (`scripts/generate_docs.py`), не вручную.
    - Примеры `scout`/`scout_gun` иллюстративные, не запускались; поля сверены с `UnitDef.cpp`/`WeaponDef.cpp`.

## Связанные материалы

- [Юниты](../units/index.md) · [Оружие](../weapons/index.md) · [Фичи](../features/index.md) · [Модели](../models/index.md)
- [Структура проекта](../project-structure/index.md) · [CustomParams](../configuration/customparams.md) · [ModRules](../configuration/modrules.md)
- [Урок 02. Первый юнит](../tutorials/02-first-unit.md) · [Проект 03-first-unit](../projects/03-first-unit.md)

## Следующий шаг

Изучите [UnitDefs — определения юнитов](unitdefs/index.md), затем [модели](../models/index.md).

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Features](../features/index.md){ .md-button }

[Далее: модели →](../models/index.md){ .md-button .md-button--primary .lesson-next }

</div>
