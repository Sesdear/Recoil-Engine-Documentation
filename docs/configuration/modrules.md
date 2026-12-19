# Mod rules (`gamedata/modrules.lua`)

`gamedata/modrules.lua` задаёт глобальные правила движка на матч. Читается
`CModInfo::Init` из VFS (`SPRING_VFS_MOD_BASE`, `SPRING_VFS_ZIP`); значения
хранятся в классе `CModInfo` (`rts/Sim/Misc/ModInfo.h/.cpp`). В отличие от
`modoptions`, это **не** произвольные данные игры — набор жёстко заданных
ключей, которые движок реально читает.

## Как загружается

- `CModInfo::Init` открывает `LuaParser parser("gamedata/modrules.lua",
  SPRING_VFS_MOD_BASE, SPRING_VFS_ZIP)`, добавляет в окружение
  `Spring.GetModOptions` и исполняет файл. Ошибка исполнения/валидации —
  `content_error("Failed to load gamedata/modrules.lua: ...")`
  ([`ModInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L175-L188)).
  Changelog 2026.07 отмечает, что ошибки загрузки modrules теперь показывают
  ошибку/попап, а не молча игнорируются.
- Basecontent-файл [`cont/base/springcontent/gamedata/modrules.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/modrules.lua)
  — загрузчик legacy TDF: если в VFS есть `gamedata/modrules.tdf` и/или
  `gamedata/sensors.tdf`, он парсит их через `gamedata/parse_tdf.lua` и
  возвращает таблицу (иначе `{}`). Игры могут поставлять собственный
  `gamedata/modrules.lua`, возвращающий Lua-таблицу секций напрямую; он
  перекроет basecontent-версию (режим `MOD_BASE` — игра раньше base).
- Значения по умолчанию задаются в `CModInfo::ResetState`; при отсутствии
  ключа используется дефолт. Часть значений жёстко проверяется/зажимается
  после чтения ([`ModInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L25-L155),
  [`ModInfo.cpp:384-413`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L384-L413)).

## Секции и ключи

Ниже перечислены **фактически читаемые** ключи с типами и значениями по
умолчанию (из `ResetState`/`Init`). «Жёсткая проверка» — `content_error`,
«clamp» — тихое ограничение диапазона.

### `system`

| Ключ | Тип | Default | Ограничения / примечание |
|---|---|---|---|
| `pathFinderSystem` | int | `0` (`HAPFS_TYPE`) | `-1` NOP, `0` HAPFS, `1` QTPFS; clamp к `[NOPFS_TYPE, PFS_TYPE_MAX]` |
| `pathFinderRawDistMult` | float | `1.25` | множитель raw-дистанции |
| `pathFinderUpdateRateScale` | float | `1.0` | масштаб частоты обновления |
| `pfRepathDelayInFrames` | int | `60` | clamp 0–300 |
| `pfRepathMaxRateInFrames` | int | `150` | clamp 0–3600 |
| `pfRawMoveSpeedThreshold` | float | `0.0` | минимум 0 |
| `qtMaxNodesSearched` | int | `8192` | минимум 1024 |
| `qtMaxNodesSearchedRelativeToMapOpenNodes` | float | `0.25` | минимум 0 |
| `qtRefreshPathMinDist` | float | `512.0` | минимум 0 |
| `enableSmoothMesh` | bool | `true` | сглаженный меш высот |
| `forcedMapGravityStrength` | number (optional) | unset (`nil`) | читается только если тип NUMBER; переопределяет гравитацию карты (2026.09) |
| `smoothMeshResDivider` | int | `2` | минимум 1 |
| `smoothMeshSmoothRadius` | int | `40` | минимум 1 |
| `quadFieldQuadSizeInElmos` | int | `128` | **должен быть степенью двойки** (иначе `content_error`), clamp 8–1024 |
| `LuaAllocLimit` | int (MB) | `1536` | умножается на `1<<20`; общий лимит Lua-памяти (см. [../lua/memory-gc.md](../lua/memory-gc.md)) |
| `nativeExcessSharing` | bool | `true` | нативное распределение избытка ресурсов |
| `allowTake` | bool | `true` | разрешить `/take` |
| `allowEnginePlayerlist` | bool | `true` | разрешить встроенный playerlist |
| `useStartPositionSelecter` | bool | `true` | выбор стартовой позиции кликом (2025.06) |

Источник: [`ModInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L190-L225),
[`ModInfo.cpp:384-413`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L384-L413).

### `movement`

| Ключ | Тип | Default | Примечание |
|---|---|---|---|
| `allowAirPlanesToLeaveMap` | bool | `true` | (в C++ поле `allowAircraftToLeaveMap`) |
| `allowAircraftToHitGround` | bool | `true` | |
| `allowPushingEnemyUnits` | bool | `false` | |
| `allowCrushingAlliedUnits` | bool | `false` | |
| `allowUnitCollisionDamage` | bool | `false` | |
| `allowUnitCollisionOverlap` | bool | `true` | |
| `allowSepAxisCollisionTest` | bool | `false` | |
| `allowGroundUnitGravity` | bool | `false` | |
| `allowHoverUnitStrafing` | bool | `false` | |
| `maxCollisionPushMultiplier` | float | `+inf` | |
| `unitQuadPositionUpdateRate` | int | `3` | clamp 1–15 |
| `groundUnitCollisionAvoidanceUpdateRate` | int | `3` | clamp 1–15 |

Источник: [`ModInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L230-L249).

### `guard`

| Ключ | Тип | Default | Примечание |
|---|---|---|---|
| `guardRecalculateThreshold` | float | `100` | при чтении возводится в квадрат |
| `guardStoppedProximityGoal` | float | `50` | возводится в квадрат |
| `guardMovingProximityGoal` | float | `150` | возводится в квадрат |
| `guardStoppedExtraDistance` | float | `100` | |
| `guardMovingIntervalMultiplier` | float | `0` | меньше — точнее и дороже |
| `guardInterceptionLimit` | float | `0` | |

Источник: [`ModInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L110-L124),
[`ModInfo.cpp:252-268`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L252-L268).

### `construction`

| Ключ | Тип | Default | Примечание |
|---|---|---|---|
| `constructionDecay` | bool | `true` | |
| `constructionDecayTime` | float (сек) | `6.66` | хранится как `int(sec * GAME_SPEED)` |
| `constructionDecaySpeed` | float | `0.03` | минимум `0.01` |
| `insertBuiltUnitMoveCommand` | bool | `true` | выдавать Move при выходе из фабрики |
| `useYardmapsForQueuedBuildOverlap` | bool | `false` | проверка очереди по yardmap |

### `damage`

| Ключ | Тип | Default |
|---|---|---|
| `debris` | float | `50.0` |

### `reclaim`

| Ключ | Тип | Default | Примечание |
|---|---|---|---|
| `multiReclaim` | int | `0` | 0 = один reclaimer на фичу |
| `reclaimMethod` | int | `1` | 0 gradual, 1 all at end, иначе chunks |
| `unitMethod` | int | `1` | 0 wireframe/gradual, 1 subtract HP |
| `unitEnergyCostFactor` | float | `0.0` | читается только energy-компонент `reclaimUnitCostFactor`; metal остаётся 0.0 |
| `unitEfficiency` | float | `1.0` | metal-компонент `reclaimUnitEfficiency`; energy остаётся 0.0 |
| `featureEnergyCostFactor` | float | `0.0` | energy-компонент `reclaimFeatureCostFactor`; metal = 0.0 |
| `unitDrainHealth` | bool | `true` | |
| `allowEnemies` | bool | `true` | |
| `allowAllies` | bool | `true` | |

> В `reclaimUnitCostFactor`, `reclaimFeatureCostFactor` и
> `reclaimUnitEfficiency` некоторые компоненты в текущем коде не читаются из
> Lua (`SResourcePack{metal, energy}` с дефолтными 0.0) — это особенность
> pinned commit (`VERIFIED_SOURCE`).

### `repair`, `resurrect`, `capture`

| Секция | Ключ | Default | Примечание |
|---|---|---|---|
| `repair` | `energyCostFactor` | `0.0` | metal-компонент не читается (0.0) |
| `resurrect` | `energyCostFactor` | `0.5` | metal = 0.0 |
| `capture` | `energyCostFactor` | `0.0` | metal = 0.0 |

### `paralyze`

| Ключ | Тип | Default |
|---|---|---|
| `paralyzeDeclineRate` | float | `40.0` |
| `paralyzeOnMaxHealth` | bool | `true` |

### `fireAtDead`

| Ключ | Тип | Default |
|---|---|---|
| `fireAtKilled` | bool | `false` |
| `fireAtCrashing` | bool | `false` |

### `transportability`

| Ключ | Тип | Default |
|---|---|---|
| `transportGround` | bool | `true` |
| `transportHover` | bool | `false` |
| `transportShip` | bool | `false` |
| `transportAir` | bool | `false` |
| `targetableTransportedUnits` | bool | `0` (false) |

### `experience`

| Ключ | Тип | Default |
|---|---|---|
| `experienceMult` | float | `1.0` |
| `powerScale` | float | `1.0` |
| `healthScale` | float | `0.7` |
| `reloadScale` | float | `0.4` |
| `experienceGrade` | float | `0.0` |

### `flankingBonus`

| Ключ | Тип | Default |
|---|---|---|
| `defaultMode` | int | `1` |
| `defaultMax` | float | `1.9` |
| `defaultMin` | float | `0.9` |

### `featureLOS`

| Ключ | Тип | Default | Примечание |
|---|---|---|---|
| `featureVisibility` | int | `3` (`FEATURELOS_ALL`) | clamp 0–3 (`NONE=0`, `GAIAONLY=1`, `GAIAALLIED=2`, `ALL=3`) |

### `sensors` и `sensors.los`

| Ключ | Тип | Default | Примечание |
|---|---|---|---|
| `sensors.requireSonarUnderWater` | bool | `true` | |
| `sensors.alwaysVisibleOverridesCloaked` | bool | `false` | |
| `sensors.decloakRequiresLineOfSight` | bool | `false` | |
| `sensors.separateJammers` | bool | `true` | |
| `sensors.los.losMipLevel` | int | `1` | проверка диапазона `0..numHeightMipMaps-1`, иначе `content_error("Sensors\\Los\\LosMipLevel out of bounds ...")` |
| `sensors.los.airMipLevel` | int | `1` | `0..30`, иначе `content_error` |
| `sensors.los.radarMipLevel` | int | `2` | проверка диапазона `0..numHeightMipMaps-1` |

Источник: [`ModInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L360-L384).

### `misc`

| Ключ | Тип | Default | Примечание |
|---|---|---|---|
| `windChangeReportPeriod` | float (сек) | `15.0` | при чтении умножается на `GAME_SPEED`; по умолчанию `15 * GAME_SPEED` |

Источник: [`ModInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L150-L154),
[`ModInfo.cpp:355-360`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L355-L360).

## Пример `gamedata/modrules.lua`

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

## Влияние на синхронизацию и совместимость

- Modrules читаются один раз при загрузке игры и являются частью правил
  матча: у всех игроков и в реплее должны быть одинаковыми.
- Изменение `pathFinderSystem`, частот обновления, mip-уровней сенсоров и
  т.п. меняет симуляцию и может делать старые реплеи несовместимыми.
- Ошибки загрузки `modrules.lua` в 2026.07+ приводят к ошибке/попапу; в
  собственных скриптах, которые могут отсутствовать, используйте `pcall` при
  необходимости (changelog 2026.07).

## Связанные разделы

- [modoptions.md](modoptions.md), [modinfo.md](modinfo.md),
  [customparams.md](customparams.md)
- [../performance/level3-engine-settings.md](../performance/level3-engine-settings.md)
- [../performance/techniques-simd-ecs-dod.md](../performance/techniques-simd-ecs-dod.md)
- [../lua/memory-gc.md](../lua/memory-gc.md)

## Источники

`rts/Sim/Misc/ModInfo.h`, `rts/Sim/Misc/ModInfo.cpp`,
`cont/base/springcontent/gamedata/modrules.lua`,
`doc/site/content/articles/modrules-and-others.markdown`,
`doc/site/content/changelogs/changelog-2026-07.markdown`.
