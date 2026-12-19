# Features (фичи)

**Статус:** `VERIFIED_SOURCE` (`FeatureDef.h/.cpp`, `Feature.h/.cpp`, `FeatureDefHandler.cpp`, `FeatureHandler.cpp`, `LuaFeatureDefs.cpp`). Фича — статический объект карты/мира (`CFeature`): деревья, камни, геотермальные источники, обломки юнитов, декорации.

## Что такое фича

- **`FeatureDef`** (`rts/Sim/Features/FeatureDef.h#L19`) — определение типа фичи: здоровье, масса, модель, `reclaimTime`, `resurrectable`, `deathFeatureDefID` (цепочка `featureDead`), `destructable`, `reclaimable`, `burnable`, `floating`, `geoThermal`, `drawType`, габариты, `customParams`. Загружается `CFeatureDefHandler` (`FeatureDef.cpp` — конструктор; парсинг в `FeatureDefHandler.cpp#L88`).
- **`CFeature`** (`rts/Sim/Features/Feature.h#L25`) — экземпляр: пул `featureMemPool`, ID из `CFeatureHandler::idPool` (`MAX_FEATURES = 32000`), `def`, `udef` (тип юнита для ресёрректа), `health/maxHealth`, `reclaimLeft` (1 → 0), `resources`/`defResources`, `resurrectProgress`, `reclaimTime`, `smokeTime`, `fireTime`, `team`, `heading`, `buildFacing`, `xsize/zsize`, `collisionVolume`/`selectionVolume`, `localModel` (если модель), `moveCtrl` (Lua), `solidOnTop` (для `geoThermal`).
- **`CFeatureHandler`** (`FeatureHandler.h#L33`) — реестр, пул ID, update-очередь `updateFeatures`, `deletedFeatureIDs`, `activeFeatureIDs`, загрузка фич карты, создание обломков.

## Карта раздела

| Тема | Страница |
|---|---|
| Жизненный цикл: создание, обновление, удаление | [feature-lifecycle.md](feature-lifecycle.md) |
| `FeatureDef`: поля, парсинг, Lua-прокси | [featuredefs.md](featuredefs.md) |
| Обломки (wrecks), цепочка `featureDead`, `resurrectable` | [wrecks.md](wrecks.md) |
| Реклейм, ресёррект, огонь/дым | [reclaim-resurrect.md](reclaim-resurrect.md) |
| Фичи на карте: деревья, геовенты, `LoadFeaturesFromMap` | [map-features.md](map-features.md) |
| Примеры `FeatureDef`/Lua | [examples.md](examples.md) |

## Ключевые исходники

- [`rts/Sim/Features/FeatureDef.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureDef.h#L19)
- [`rts/Sim/Features/FeatureDefHandler.cpp#L19`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureDefHandler.cpp#L19)
- [`rts/Sim/Features/Feature.cpp#L158`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.cpp#L158)
- [`rts/Sim/Features/FeatureHandler.cpp#L157`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L157)

## Связанные разделы

- [Определения FeatureDef](../definitions/featuredefs/index.md) · [Сгенерированный справочник](../definitions/featuredefs/reference.md)
- [Юниты: смерть и обломки](../units/wrecks-and-death.md) · [Юниты: реклейм/ресёррект](../units/repair-reclaim-capture.md)
- [Огонь и эффекты](../projectiles/damage-explosions.md)
