# Фичи на карте

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`FeatureHandler.cpp`, `FeatureDefHandler.cpp`, `Feature.cpp`, `mod-info`/`ModInfo.cpp`, `Map/ReadMap`).

Страница объясняет, как движок загружает фичи из файла карты, какие определения создаются автоматически для деревьев и геотермальных источников и как работают плавающие и декоративные фичи. Если вы создаёте свою фичу, начните с [Features: как создать объект окружения](index.md).

## Загрузка фич из карты

`CFeatureHandler::LoadFeaturesFromMap()` вызывается при инициализации симуляции:

```mermaid
flowchart LR
  A["SMF/SMD: GetNumFeatures / GetFeatureInfo"] --> B["MapFeatureInfo: pos, rotation, featureType"]
  B --> C["readMap->GetFeatureTypeName → FeatureDef"]
  C --> D["FeatureLoadParams: pos.y=GetHeightReal, facing=SOUTH, team=-1"]
  D --> E["LoadFeature → CFeature::Initialize"]
```

- `ReadMap` возвращает `numFeatures` и массив `MapFeatureInfo` (`float2 pos; int rotation; int featureType;`). Для каждой записи `pos.y = CGround::GetHeightReal(pos.x, pos.z)`.
- `FeatureDef` ищется по имени типа `readMap->GetFeatureTypeName(mfi[a].featureType)` через `featureDefHandler->GetFeatureDef(name, true)`; если не найден — предупреждение и пропуск.
- `FeatureLoadParams`: `parentObj=nullptr`, `unitDef=nullptr`, `featureDef=def`, `pos`, `speed=ZeroVector`, `featureID=-1`, `teamID=-1`, `allyTeamID=-1`, `heading = (short)mfi.rotation`, `facing = FACING_SOUTH`, `wreckLevels=0`, `smokeTime=0`.
- `LoadFeature` создаёт фичу; `CFeature::Initialize` выставляет `heading = rotation`, `buildFacing = SOUTH`; `noSelect`/`blocking`/модель — из `FeatureDef`.

### Дефолтные `FeatureDef` для типов карты

`CFeatureDefHandler::LoadFeatureDefsFromMap()`:

- Перебирает типы фич карты (`readMap->GetFeatureTypeName(i)`), нормализует к lower-case. Если `FeatureDefs[name]` уже есть — ничего не делает.
- Если имя содержит подстроку `treetype` → `CreateDefaultTreeFeatureDef(name)`:
  - `collidable=true`, `burnable=true`, `destructable=true`, `reclaimable=true`;
  - `drawType = DRAWTYPE_TREE + atoi(name.substr(8))` (процедурное дерево, не модель);
  - `cost = {0, 250}` (metal 0, energy 250), `reclaimTime=1500`, `health=5`, `xsize=zsize=2`, `mass=20`, сферический `collisionVolume`;
  - `description="Tree"`.
- Если имя содержит `geovent` → `CreateDefaultGeoFeatureDef(name)`:
  - `collidable=false`, `burnable=false`, `destructable=false`, `reclaimable=false`, `geoThermal=true`, `drawType=DRAWTYPE_NONE`, `cost={0,0}`, `reclaimTime=0`, `health=0`, `xsize=zsize=0`, `mass=DEFAULT_MASS`, сфера.
- Если тип не распознан — ошибка `unknown map default feature-type ... (only "treetype" and "geovent" are recognized)`.
- В конце, если `geovent` всё ещё не определён, создаётся дефолтный `geovent`.

## Деревья

- Дефолтные деревья рисуются процедурно (`drawType >= DRAWTYPE_TREE`), `CFeature::Initialize` выставляет `radius=20`, `height=40`, `midPos/aimPos = UpVector*20`, `localModel` не создаётся.
- `reclaimable=true`, `reclaimTime=1500`, `cost={0,250}` → при реклейме дерево даёт энергию (по правилам `reclaimMethod`); `burnable=true`, при возгорании (`StartFire`) горит `200..200+GAME_SPEED` кадров и удаляется; `autoreclaim=true` (из дефолта `reclaimable`).
- Движение: `moveCtrl.movementMask = UpVector`, но `velocityMask` для деревьев включает XZ (`def->drawType >= DRAWTYPE_TREE`), чтобы импульс от взрыва/выстрела давал горизонтальное падение/анимацию (в `DoDamage` `impulseMult = 1` для `drawType >= DRAWTYPE_TREE`). Для обычных фич без `udef` XZ-скорость гасится.
- Свои деревья в моде: `features/*.lua` с `object = "tree.s3o"` (тогда `drawType = DRAWTYPE_MODEL`, обычная модель, а не процедурное дерево) либо `drawType = 1..N` для процедурного рендера; `blocking`, `flammable`, `reclaimable`, `metal`/`energy`, `reclaimTime`.

## Геотермальные источники (`geovent`)

- `FeatureDef.geoThermal=true`: `AddFeatureDef` выставляет `collisionVolume.SetIgnoreHits(true)` — геотермальные фичи не получают попаданий снарядов/лучей; обычно `blocking=false`, `destructable=false`, `reclaimable=false`, `health=0`, `drawType=-1`.
- `CFeature::EmitGeoSmoke` (вызывается каждый `Update` для `geoThermal`):
  - раз в 5 кадров ищет ближайший `CSolidObject` в `QuadField` в точке `pos` (`GetSolidsExact(..., pos, 0.0f, ...)`), обновляет `solidOnTop` и зависимость `DEPENDENCE_SOLIDONTOP`;
  - если `solidOnTop` — `CUnit` с `unitDef->needGeo`, дым не спавнится (юнит-геотермалка «накрыла» вент);
  - иначе при насыщенности частиц ниже порога (`1.0` или `0.7` в зависимости от кадра) создаёт `CGeoThermSmokeProjectile`.
- Здания с требованием геотермальной площадки: `yardMap` содержит `g` или `j` → `UnitDef::needGeo = true` (`UnitDef.cpp`); `g` — геотермальная площадка, `j` — геотермальная + stackable. См. [unit-types-resource-extractors.md](../units/unit-types-resource-extractors.md) и [unit-types-buildings-factories.md](../units/unit-types-buildings-factories.md).

## Плавающие и прочие фичи

- `FeatureDef.floating=true`: в `CFeature::UpdateVelocity` вертикальное ускорение в воде умножается на `(1 - def->floating)` (при `1` фича не тонет под действием гравитации; более сложная плавучесть — на стороне Lua).
- Движение фич без `udef`: `moveCtrl.SetMovementMask(UpVector)`, `velocityMask(UpVector)` (XZ-скорость гасится); для деревьев (`drawType >= DRAWTYPE_TREE`) `velocityMask` включает XZ, чтобы импульс давал анимацию падения; явное управление — `Spring.SetFeatureVelocity`/`SetFeaturePosition`/`SetFeatureMoveCtrl`.
- Камни, обломки, растительность: обычные `FeatureDef` с `object`, `blocking`, `footprintX/Z`, `mass`, `reclaimable`, `health`, `metal`/`energy`.
- Декорации/особые фичи: `Spring.CreateFeature(defNameOrID, x, y, z, heading?, teamID?, featureID?)`; `Spring.SetFeaturePosition`, `SetFeatureMass`, `SetFeatureBlocking`, `SetFeatureNoSelect`, `SetFeatureAlwaysVisible`, `SetFeatureUseAirLos`, `SetFeatureCollisionVolumeData`, `SetFeatureRadiusAndHeight`, `SetFeatureMidAndAimPos`. `Spring.PreloadFeatureDefModel(featureDefID)` (unsynced, `LuaUnsyncedCtrl.cpp`) предзагружает модель фичи по ID; без явной предзагрузки модель загружается при первом использовании.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| В логе `unknown map default feature-type ...` | Тип фичи карты не содержит `treetype`/`geovent` и отсутствует в `FeatureDefs` | Добавить `FeatureDef` с именем типа карты или использовать поддерживаемый тип |
| Дерево с карты не отображается или выглядит не так | Дефолтное дерево процедурное (`drawType >= 1`) без модели; для своей модели нужен `FeatureDef` с `object` | Задать `object = "tree.s3o"` в `FeatureDef` с тем же именем типа карты |
| Геовент не даёт геотермальной площадке работать | У здания нет `needGeo` (в `yardMap` нет `g`/`j`) или вент перекрыт другим `CSolidObject` | Проверить `yardmap` и `FeatureDef.geoThermal`; дым/вент скрывается под юнитом с `needGeo` |
| Геовент получает урон/уничтожается | `geoThermal = false` или `drawType`/коллизия настроены вручную | Задать `geoThermal = true` (движок выставит `SetIgnoreHits(true)`) |
| Плавающая фича тонет | `floating = false` или движение отключено/переопределено | Задать `floating = true`; помнить, что это только множитель гравитации в воде |
| Импульс не двигает дерево по горизонтали | Фича не дерево (`drawType < DRAWTYPE_TREE`) и без `udef` | Для декоративного дерева задать `drawType >= 1`; учитывать маски осей |
| `SetFeaturePosition` не двигает фичу | `moveCtrl`/маски не настроены или фича не в очереди обновления | Использовать `SetFeatureMoveCtrl`/`SetFeaturePosition` и учитывать `Update`-очередь |
| Модель фичи не видна до первого появления | Модель загружается лениво при первом использовании | Предзагрузить через `Spring.PreloadFeatureDefModel(featureDefID)` (unsynced) |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `CFeatureHandler::LoadFeaturesFromMap` (`FeatureHandler.cpp#L64-L104`): `readMap->GetNumFeatures()`, `GetFeatureInfo`, `GetFeatureTypeName`, `GetHeightReal`, `GetFeatureDef(name, true)`; `MapFeatureInfo { float2 pos; int rotation; int featureType; }`; `FeatureLoadParams` с `teamID=-1`, `allyTeamID=-1`, `featureID=-1`, `wreckLevels=0`, `smokeTime=0`.
    - `CFeatureDefHandler::LoadFeatureDefsFromMap` (`FeatureDefHandler.cpp#L160-L259`): `CreateDefaultTreeFeatureDef` (`collidable=true`, `burnable=true`, `destructable=true`, `reclaimable=true`, `drawType = DRAWTYPE_TREE + atoi(name.substr(8))`, `cost={0,250}`, `reclaimTime=1500`, `health=5`, `xsize=zsize=2`, `mass=20`), `CreateDefaultGeoFeatureDef` (`collidable=false`, `burnable=false`, `destructable=false`, `reclaimable=false`, `geoThermal=true`, `drawType=DRAWTYPE_NONE`, `cost={0,0}`, `reclaimTime=0`, `health=0`, `xsize=zsize=0`, `mass=DEFAULT_MASS`), ошибка для неизвестного типа, финальный `geovent`.
    - `CFeature::Initialize` для деревьев: `radius=20`, `height=40`, `midPos/aimPos = UpVector*20`; `velocityMask` включает XZ при `drawType >= DRAWTYPE_TREE`; `DoDamage` `impulseMult = 1` для деревьев.
    - `CFeature::UpdateVelocity`/`UpdatePosition`/`Update` (`Feature.cpp#L650-L733`): гравитация в воде `(1 - def->floating)`; `StartFire` (`fireTime = 200 + rng.NextInt(GAME_SPEED)`); `EmitGeoSmoke` (`GetSolidsExact`, `solidOnTop`, `GetParticleSaturation`, `CGeoThermSmokeProjectile`).
    - `UnitDef.cpp#L859-L860`: `needGeo = true` при `yardmap` с `g`/`j`; `LuaUnsyncedCtrl.cpp#L4910` — `Spring.PreloadFeatureDefModel`.

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Features/FeatureHandler.cpp#L64-L104`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L64)
    - [`rts/Sim/Features/FeatureDefHandler.cpp#L160-L259`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureDefHandler.cpp#L160)
    - [`rts/Sim/Features/Feature.cpp#L650-L733`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.cpp#L650)
    - Статус: `VERIFIED_SOURCE`.

## Связанные материалы

- [Features: как создать объект окружения](index.md) · [FeatureDef](featuredefs.md) · [Жизненный цикл фичи](feature-lifecycle.md)
- [Обломки](wrecks.md) · [Реклейм и ресёррект](reclaim-resurrect.md) · [Примеры фич](examples.md)
- [Карты: фичи и стартовые позиции](../maps/features-start-positions.md) · [Карты](../maps/index.md)
- [Юниты: добывающие здания](../units/unit-types-resource-extractors.md)

## Следующий шаг

Научитесь реклеймить и ресёрректить фичи — переходите к [Реклейму и ресёрректу](reclaim-resurrect.md).
