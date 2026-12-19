# Mod rules (`gamedata/modrules.lua`)

`gamedata/modrules.lua` задаёт глобальные правила движка на матч: алгоритм
pathfinding, параметры коллизий и движения, дальность охраны, распад
строек, сенсоры, ремонт и т.п. В отличие от [modoptions](modoptions.md), это
**не** произвольные данные игры, а набор жёстко заданных ключей, которые
движок реально читает и хранит в классе `CModInfo`
(`rts/Sim/Misc/ModInfo.h/.cpp`).

## Что это такое

Файл читается `CModInfo::Init` из VFS (`SPRING_VFS_MOD_BASE`,
`SPRING_VFS_ZIP`) и должен вернуть Lua-таблицу секций (`system`, `movement`,
`guard`, `construction`, `sensors` и др.). Для отсутствующих ключей
используются значения по умолчанию из `CModInfo::ResetState`; часть
значений после чтения жёстко проверяется (`content_error`) или тихо
ограничивается (`clamp`).

Игра может не поставлять собственный `modrules.lua` — тогда работает
basecontent-версия, которая поддерживает legacy TDF-файлы
`gamedata/modrules.tdf` и `gamedata/sensors.tdf`. Если игра кладёт свой
`gamedata/modrules.lua`, он перекрывает basecontent-версию (режим `MOD_BASE`:
игра просматривается раньше base).

## Зачем это нужно

Представьте, что игра хочет:

- включить QTPFS вместо HAPFS в зависимости от опции матча `QTPFS`;
- уменьшить частоту обновления позиций юнитов в квадрадереве для
  производительности;
- запретить `allowPushingEnemyUnits` или разрешить `allowUnitCollisionOverlap`;
- ограничить `LuaAllocLimit` для Lua-памяти;
- изменить параметры сенсоров (`losMipLevel`/`airMipLevel`/`radarMipLevel`).

Всё это задаётся ключами `modrules.lua`. Так как значения влияют на
симуляцию, они считаются частью правил матча и должны совпадать у всех
игроков и в реплее.

## Как загружается

- `CModInfo::Init` открывает `LuaParser parser("gamedata/modrules.lua",
  SPRING_VFS_MOD_BASE, SPRING_VFS_ZIP)`, добавляет в окружение
  `Spring.GetModOptions` и исполняет файл. Ошибка исполнения/валидации —
  `content_error("Failed to load gamedata/modrules.lua: ...")`
  ([`ModInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L175-L188)).
  Changelog 2026.07 отмечает, что ошибки загрузки `modrules` теперь
  показывают ошибку/попап, а не молча игнорируются.
- Basecontent-файл
  [`cont/base/springcontent/gamedata/modrules.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/modrules.lua)
  — загрузчик legacy TDF: если в VFS есть `gamedata/modrules.tdf` и/или
  `gamedata/sensors.tdf`, он парсит их через `gamedata/parse_tdf.lua` и
  возвращает таблицу (иначе `{}`). Игры могут поставлять собственный
  `gamedata/modrules.lua`, возвращающий Lua-таблицу секций напрямую.
- Значения по умолчанию задаются в `CModInfo::ResetState`; при отсутствии
  ключа используется дефолт. Часть значений жёстко проверяется/зажимается
  после чтения
  ([`ModInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L25-L155),
  [`ModInfo.cpp:384-413`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L384-L413)).

## Секции и параметры

Ниже перечислены **фактически читаемые** ключи с типами и значениями по
умолчанию (из `ResetState`/`Init`). «Жёсткая проверка» — `content_error`,
«clamp» — тихое ограничение диапазона. В столбце «Пример» приведены значения
из демонстрационного `modrules.lua` ниже либо значение по умолчанию; `—`
означает, что ключ можно не указывать.

### `system`

| Параметр | Тип | По умолчанию | Назначение / ограничения | Пример |
|---|---|---|---|---|
| `pathFinderSystem` | int | `0` (`HAPFS_TYPE`) | `-1` NOP, `0` HAPFS, `1` QTPFS; clamp к `[NOPFS_TYPE, PFS_TYPE_MAX]` | `1` |
| `pathFinderRawDistMult` | float | `1.25` | Множитель raw-дистанции | `1.25` |
| `pathFinderUpdateRateScale` | float | `1.0` | Масштаб частоты обновления | `1.0` |
| `pfRepathDelayInFrames` | int | `60` | Задержка перестройки пути; clamp 0–300 | `60` |
| `pfRepathMaxRateInFrames` | int | `150` | Максимальная частота перестройки; clamp 0–3600 | `150` |
| `pfRawMoveSpeedThreshold` | float | `0.0` | Минимальная скорость; минимум 0 | `0.0` |
| `qtMaxNodesSearched` | int | `8192` | Лимит узлов QTPFS; минимум 1024 | `8192` |
| `qtMaxNodesSearchedRelativeToMapOpenNodes` | float | `0.25` | Относительный лимит QTPFS; минимум 0 | `0.25` |
| `qtRefreshPathMinDist` | float | `512.0` | Минимальная дистанция обновления QTPFS; минимум 0 | `512.0` |
| `enableSmoothMesh` | bool | `true` | Сглаженный меш высот | `true` |
| `forcedMapGravityStrength` | number (optional) | не задано (`nil`) | Читается только если тип NUMBER; переопределяет гравитацию карты (2026.09) | — |
| `smoothMeshResDivider` | int | `2` | Делитель; минимум 1 | `2` |
| `smoothMeshSmoothRadius` | int | `40` | Радиус сглаживания; минимум 1 | `40` |
| `quadFieldQuadSizeInElmos` | int | `128` | **Должен быть степенью двойки** (иначе `content_error`); clamp 8–1024 | `128` |
| `LuaAllocLimit` | int (MB) | `1536` | Умножается на `1<<20`; общий лимит Lua-памяти (см. [../lua/memory-gc.md](../lua/memory-gc.md)) | `1536` |
| `nativeExcessSharing` | bool | `true` | Нативное распределение избытка ресурсов | `true` |
| `allowTake` | bool | `true` | Разрешить `/take` | `true` |
| `allowEnginePlayerlist` | bool | `true` | Разрешить встроенный playerlist | `true` |
| `useStartPositionSelecter` | bool | `true` | Выбор стартовой позиции кликом (2025.06) | `true` |

Источник:
[`ModInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L190-L225),
[`ModInfo.cpp:384-413`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L384-L413).

### `movement`

| Параметр | Тип | По умолчанию | Назначение / примечание | Пример |
|---|---|---|---|---|
| `allowAirPlanesToLeaveMap` | bool | `true` | В C++ поле `allowAircraftToLeaveMap` | `true` |
| `allowAircraftToHitGround` | bool | `true` | | `true` |
| `allowPushingEnemyUnits` | bool | `false` | | `false` |
| `allowCrushingAlliedUnits` | bool | `false` | | `false` |
| `allowUnitCollisionDamage` | bool | `false` | | `false` |
| `allowUnitCollisionOverlap` | bool | `true` | | `true` |
| `allowSepAxisCollisionTest` | bool | `false` | | `false` |
| `allowGroundUnitGravity` | bool | `false` | | `false` |
| `allowHoverUnitStrafing` | bool | `false` | | `false` |
| `maxCollisionPushMultiplier` | float | `+inf` | | — |
| `unitQuadPositionUpdateRate` | int | `3` | clamp 1–15 | `3` |
| `groundUnitCollisionAvoidanceUpdateRate` | int | `3` | clamp 1–15 | `3` |

Источник:
[`ModInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L230-L249).

### `guard`

| Параметр | Тип | По умолчанию | Назначение / примечание | Пример |
|---|---|---|---|---|
| `guardRecalculateThreshold` | float | `100` | При чтении возводится в квадрат | `100` |
| `guardStoppedProximityGoal` | float | `50` | Возводится в квадрат | `50` |
| `guardMovingProximityGoal` | float | `150` | Возводится в квадрат | `150` |
| `guardStoppedExtraDistance` | float | `100` | | `100` |
| `guardMovingIntervalMultiplier` | float | `0` | Меньше — точнее и дороже | `0` |
| `guardInterceptionLimit` | float | `0` | | `0` |

Источник:
[`ModInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L110-L124),
[`ModInfo.cpp:252-268`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L252-L268).

### `construction`

| Параметр | Тип | По умолчанию | Назначение / примечание | Пример |
|---|---|---|---|---|
| `constructionDecay` | bool | `true` | Распад недостроенных зданий | `true` |
| `constructionDecayTime` | float (сек) | `6.66` | Хранится как `int(sec * GAME_SPEED)` | `6.66` |
| `constructionDecaySpeed` | float | `0.03` | Минимум `0.01` | `0.03` |
| `insertBuiltUnitMoveCommand` | bool | `true` | Выдавать Move при выходе из фабрики | `true` |
| `useYardmapsForQueuedBuildOverlap` | bool | `false` | Проверка очереди по yardmap | `false` |

### `damage`

| Параметр | Тип | По умолчанию | Назначение | Пример |
|---|---|---|---|---|
| `debris` | float | `50.0` | Урон/параметр обломков (C++ `debrisDamage`) | `50.0` |

### `reclaim`

| Параметр | Тип | По умолчанию | Назначение / примечание | Пример |
|---|---|---|---|---|
| `multiReclaim` | int | `0` | `0` = один reclaimer на фичу | `0` |
| `reclaimMethod` | int | `1` | `0` gradual, `1` all at end, иначе chunks | `1` |
| `unitMethod` | int | `1` | `0` wireframe/gradual, `1` subtract HP | `1` |
| `unitEnergyCostFactor` | float | `0.0` | Читается только energy-компонент `reclaimUnitCostFactor`; metal остаётся `0.0` | `0.0` |
| `unitEfficiency` | float | `1.0` | Metal-компонент `reclaimUnitEfficiency`; energy остаётся `0.0` | `1.0` |
| `featureEnergyCostFactor` | float | `0.0` | Energy-компонент `reclaimFeatureCostFactor`; metal = `0.0` | `0.0` |
| `unitDrainHealth` | bool | `true` | | `true` |
| `allowEnemies` | bool | `true` | | `true` |
| `allowAllies` | bool | `true` | | `true` |

> В `reclaimUnitCostFactor`, `reclaimFeatureCostFactor` и
> `reclaimUnitEfficiency` некоторые компоненты в текущем коде не читаются из
> Lua (`SResourcePack{metal, energy}` с дефолтными `0.0`) — это особенность
> pinned commit (`VERIFIED_SOURCE`).

### `repair`, `resurrect`, `capture`

| Секция | Параметр | По умолчанию | Примечание | Пример |
|---|---|---|---|---|
| `repair` | `energyCostFactor` | `0.0` | Metal-компонент не читается (`0.0`) | `0.0` |
| `resurrect` | `energyCostFactor` | `0.5` | Metal = `0.0` | `0.5` |
| `capture` | `energyCostFactor` | `0.0` | Metal = `0.0` | `0.0` |

### `paralyze`

| Параметр | Тип | По умолчанию | Назначение | Пример |
|---|---|---|---|---|
| `paralyzeDeclineRate` | float | `40.0` | Скорость снижения паралича | `40.0` |
| `paralyzeOnMaxHealth` | bool | `true` | Паралич при максимальном здоровье | `true` |

### `fireAtDead`

| Параметр | Тип | По умолчанию | Назначение | Пример |
|---|---|---|---|---|
| `fireAtKilled` | bool | `false` | Стрелять по погибшим юнитам | `false` |
| `fireAtCrashing` | bool | `false` | Стрелять по падающим самолётам | `false` |

### `transportability`

| Параметр | Тип | По умолчанию | Назначение | Пример |
|---|---|---|---|---|
| `transportGround` | bool | `true` | Транспорт наземных юнитов | `true` |
| `transportHover` | bool | `false` | Транспорт ховеров | `false` |
| `transportShip` | bool | `false` | Транспорт кораблей | `false` |
| `transportAir` | bool | `false` | Транспорт воздушных юнитов | `false` |
| `targetableTransportedUnits` | bool | `0` (`false`) | Можно ли атаковать перевозимые юниты | `false` |

### `experience`

| Параметр | Тип | По умолчанию | Назначение | Пример |
|---|---|---|---|---|
| `experienceMult` | float | `1.0` | Множитель опыта | `1.0` |
| `powerScale` | float | `1.0` | Масштаб урона от опыта | `1.0` |
| `healthScale` | float | `0.7` | Масштаб здоровья от опыта | `0.7` |
| `reloadScale` | float | `0.4` | Масштаб перезарядки от опыта | `0.4` |
| `experienceGrade` | float | `0.0` | Порог/градация опыта | `0.0` |

### `flankingBonus`

| Параметр | Тип | По умолчанию | Назначение | Пример |
|---|---|---|---|---|
| `defaultMode` | int | `1` | Режим флангового бонуса по умолчанию | `1` |
| `defaultMax` | float | `1.9` | Максимальный бонус | `1.9` |
| `defaultMin` | float | `0.9` | Минимальный бонус | `0.9` |

### `featureLOS`

| Параметр | Тип | По умолчанию | Назначение / примечание | Пример |
|---|---|---|---|---|
| `featureVisibility` | int | `3` (`FEATURELOS_ALL`) | clamp 0–3 (`NONE=0`, `GAIAONLY=1`, `GAIAALLIED=2`, `ALL=3`) | `3` |

### `sensors` и `sensors.los`

| Параметр | Тип | По умолчанию | Назначение / примечание | Пример |
|---|---|---|---|---|
| `sensors.requireSonarUnderWater` | bool | `true` | Требовать сонар под водой | `true` |
| `sensors.alwaysVisibleOverridesCloaked` | bool | `false` | Always visible перекрывает cloak | `false` |
| `sensors.decloakRequiresLineOfSight` | bool | `false` | Для рассекречивания нужна прямая видимость | `false` |
| `sensors.separateJammers` | bool | `true` | Раздельные глушители | `true` |
| `sensors.los.losMipLevel` | int | `1` | Проверка диапазона `0..numHeightMipMaps-1`, иначе `content_error("Sensors\\Los\\LosMipLevel out of bounds ...")` | `1` |
| `sensors.los.airMipLevel` | int | `1` | `0..30`, иначе `content_error` | `1` |
| `sensors.los.radarMipLevel` | int | `2` | Проверка диапазона `0..numHeightMipMaps-1` | `2` |

Источник:
[`ModInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L360-L384).

### `misc`

| Параметр | Тип | По умолчанию | Назначение / примечание | Пример |
|---|---|---|---|---|
| `windChangeReportPeriod` | float (сек) | `15.0` | При чтении умножается на `GAME_SPEED`; по умолчанию `15 * GAME_SPEED` | `15` |

Источник:
[`ModInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L150-L154),
[`ModInfo.cpp:355-360`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L355-L360).

## Практическая реализация

1. Создайте `gamedata/modrules.lua` в корне архива игры (или в `.sdd`).
   Файл должен вернуть таблицу секций; достаточно указать только те секции и
   ключи, которые нужно изменить, — остальные возьмут значения по умолчанию.
2. Если файла нет, используется basecontent-загрузчик legacy TDF
   (`modrules.tdf`/`sensors.tdf`). Если вы кладёте свой `modrules.lua`, он
   перекрывает basecontent-версию целиком и сам отвечает за разбор TDF (обычно
   это не нужно).
3. Запустите матч. Ошибка загрузки или недопустимое значение (например,
   `quadFieldQuadSizeInElmos` не степень двойки или mip-уровень вне
   диапазона) приводят к `content_error`; в 2026.07+ это показывается
   ошибкой/попапом.
4. Проверьте поведение и логи; помните, что изменение `modrules` меняет
   симуляцию и должно совпадать у всех участников матча.

### Пример `gamedata/modrules.lua`

```lua
-- Полный Lua-файл (не TDF-загрузчик basecontent).
-- Доступен Spring.GetModOptions().
local opts = Spring.GetModOptions()

return {
    system = {
        -- Включить QTPFS (0 = HAPFS по умолчанию, 1 = QTPFS)
        pathFinderSystem = (tonumber(opts.QTPFS or "0") == 1) and 1 or 0,
        pfRepathDelayInFrames = 60,
        qtMaxNodesSearched = 8192,
        quadFieldQuadSizeInElmos = 128, -- степень двойки!
        LuaAllocLimit = 1536,           -- MiB
    },
    movement = {
        unitQuadPositionUpdateRate = 3,
        groundUnitCollisionAvoidanceUpdateRate = 3,
        allowUnitCollisionOverlap = true,
    },
    sensors = {
        separateJammers = true,
        los = {
            losMipLevel = 1,
            airMipLevel = 1,
            radarMipLevel = 2,
        },
    },
    construction = {
        constructionDecay = true,
        constructionDecayTime = 6.66,
        constructionDecaySpeed = 0.03,
        insertBuiltUnitMoveCommand = true,
    },
    misc = {
        windChangeReportPeriod = 15,
    },
}
```

> Basecontent `gamedata/modrules.lua` **не** является таким Lua-файлом: он
> парсит `modrules.tdf`/`sensors.tdf` (если они есть) и возвращает `{}` при
> их отсутствии. Если вы кладёте свой `modrules.lua`, он должен возвращать
> таблицу секций в формате выше.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `Failed to load gamedata/modrules.lua: ...` или попап при старте | Синтаксическая ошибка Lua, файл не вернул таблицу или недопустимое значение | Проверьте конец файла (`return { ... }`) и значения обязательных/проверяемых ключей. С версии 2026.07 ошибки не подавляются |
| `quadFieldQuadSizeInElmos modrule has to be a power of 2` | Значение не степень двойки (например, 100) | Используйте 8, 16, 32, …, 1024 (`quadFieldQuadSizeInElmos = 128`) |
| `Sensors\Los\LosMipLevel out of bounds` / `AirLosMipLevel` | Mip-уровень вне допустимого диапазона | `los/radar` — `0..numHeightMipMaps-1`, `air` — `0..30` |
| Изменения `modrules` не действуют | Игра не перекрыла basecontent, либо ключ указан в неправильной секции/с неверным именем | Сверьте путь `gamedata/modrules.lua` и имена секций/ключей; помните, что `allowAirPlanesToLeaveMap` читается в секции `movement` |
| Пытаетесь задать игровую опцию через `modrules` | `modrules` — жёстко заданные ключи движка, произвольные поля игнорируются | Используйте `modoptions` + `Spring.GetModOptions()` |
| Десинк или несовместимость реплея | `modrules` изменяют симуляцию и должны быть одинаковыми у всех | Обеспечьте одинаковую версию архива игры/правил |

## Влияние на синхронизацию и совместимость

- `modrules` читаются один раз при загрузке игры и являются частью правил
  матча: у всех игроков и в реплее они должны быть одинаковыми.
- Изменение `pathFinderSystem`, частот обновления, mip-уровней сенсоров и
  т.п. меняет симуляцию и может делать старые реплеи несовместимыми.
- Ошибки загрузки `modrules.lua` в 2026.07+ приводят к ошибке/попапу; в
  собственных скриптах, которые могут отсутствовать, используйте `pcall` при
  необходимости (changelog 2026.07).

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    Поля `CModInfo` объявлены в `rts/Sim/Misc/ModInfo.h` и заполняются в
    `CModInfo::ResetState` (дефолты) и `CModInfo::Init` (чтение
    `root.SubTable("...")`). После чтения выполняются жёсткие проверки:
    диапазон `losMipLevel`/`radarMipLevel` (`CReadMap::numHeightMipMaps - 1`),
    `airMipLevel <= 30`, `std::has_single_bit(quadFieldQuadSizeInElmos)`;
    мягкие ограничения (`clamp`/`max`) применяются к pathfinding-параметрам,
    скоростям обновления, `constructionDecaySpeed`, `featureVisibility` и
    `smoothMesh*`. `LuaAllocLimit` преобразуется в байты сдвигом на 20 и
    записывается в `SLuaAllocLimit::MAX_ALLOC_BYTES`.

    `CModInfo::Init` также копирует в `humanName`, `shortName`, `version`,
    `mutator`, `description` значения из `ArchiveData` (метаданные
    `modinfo.lua`). Парсер `modrules.lua` получает таблицу `Spring` с
    функцией `GetModOptions`, поэтому файл может зависеть от `[MODOPTIONS]`.

??? info "Источники и проверка достоверности"
    Исходники pinned commit: `rts/Sim/Misc/ModInfo.h`,
    `rts/Sim/Misc/ModInfo.cpp`,
    `cont/base/springcontent/gamedata/modrules.lua`,
    `doc/site/content/articles/modrules-and-others.markdown`,
    `doc/site/content/changelogs/changelog-2026-07.markdown`.
    Значения по умолчанию, имена ключей и проверки подтверждены по
    исходникам (`VERIFIED_SOURCE`); появление попапа при ошибках `modrules`
    — по changelog 2026.07 (`DOCUMENTED`).

## Связанные материалы

- [modoptions.md](modoptions.md), [modinfo.md](modinfo.md),
  [customparams.md](customparams.md)
- [../performance/level3-engine-settings.md](../performance/level3-engine-settings.md)
- [../performance/techniques-simd-ecs-dod.md](../performance/techniques-simd-ecs-dod.md)
- [../lua/memory-gc.md](../lua/memory-gc.md)
