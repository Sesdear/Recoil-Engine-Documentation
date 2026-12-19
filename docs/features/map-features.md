# Фичи на карте

**Статус:** `VERIFIED_SOURCE` (`FeatureHandler.cpp#L64-L104`, `FeatureDefHandler.cpp#L160-L265`, `Feature.cpp#L650-L733`, `mod-info`/`ModInfo.cpp`, `Map/ReadMap`).

## Загрузка фич из карты

`CFeatureHandler::LoadFeaturesFromMap()` вызывается при инициализации симуляции:

```mermaid
flowchart LR
  A[SMF/SMD: GetNumFeatures / GetFeatureInfo] --> B[MapFeatureInfo: pos, rotation, featureType]
  B --> C[readMap->GetFeatureTypeName -> FeatureDef]
  C --> D[FeatureLoadParams: pos.y=GetHeightReal, facing=SOUTH, team=-1]
  D --> E[LoadFeature -> CFeature::Initialize]
```

- `ReadMap` возвращает `numFeatures` и массив `MapFeatureInfo` (`float2 pos; int rotation; int featureType;`). Для каждой записи `pos.y = CGround::GetHeightReal(pos.x, pos.z)`.
- `FeatureDef` ищется по имени типа `readMap->GetFeatureTypeName(mfi[a].featureType)` через `featureDefHandler->GetFeatureDef(name, true)`; если не найден — предупреждение и пропуск.
- `FeatureLoadParams`: `parentObj=nullptr`, `unitDef=nullptr`, `featureDef=def`, `pos`, `speed=ZeroVector`, `featureID=-1`, `teamID=-1`, `allyTeamID=-1`, `heading = (short)mfi.rotation`, `facing = FACING_SOUTH`, `wreckLevels=0`, `smokeTime=0`.
- `LoadFeature` создаёт фичу; `CFeature::Initialize` выставляет `heading = rotation`, `buildFacing = SOUTH`; `noSelect`/`blocking`/модель — из `FeatureDef`.

### Дефолтные `FeatureDef` для типов карты

`CFeatureDefHandler::LoadFeatureDefsFromMap()` ([`FeatureDefHandler.cpp#L160-L259`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureDefHandler.cpp#L160)):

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
- Здания с требованием геотермальной площадки: `yardMap` содержит `g` или `j` → `UnitDef::needGeo = true` (`UnitDef.cpp#L859-L860`); `g` — геотермальная площадка, `j` — геотермальная + stackable. См. [unit-types-resource-extractors.md](../units/unit-types-resource-extractors.md) и [unit-types-buildings-factories.md](../units/unit-types-buildings-factories.md).

## Плавающие и прочие фичи

- `FeatureDef.floating=true`: в `CFeature::UpdateVelocity` вертикальное ускорение в воде умножается на `(1 - def->floating)` (при `1` фича не тонет под действием гравитации; более сложная плавучесть — на стороне Lua).
- Движение фич без `udef`: `moveCtrl.SetMovementMask(UpVector)`, `velocityMask(UpVector)` (XZ-скорость гасится); для деревьев (`drawType >= DRAWTYPE_TREE`) `velocityMask` включает XZ, чтобы импульс давал анимацию падения; явное управление — `Spring.SetFeatureVelocity`/`SetFeaturePosition`/`SetFeatureMoveCtrl`.
- Камни, обломки, растительность: обычные `FeatureDef` с `object`, `blocking`, `footprintX/Z`, `mass`, `reclaimable`, `health`, `metal`/`energy`.
- Декорации/особые фичи: `Spring.CreateFeature(defNameOrID, x, y, z, heading?, teamID?, featureID?)`; `Spring.SetFeaturePosition`, `SetFeatureMass`, `SetFeatureBlocking`, `SetFeatureNoSelect`, `SetFeatureAlwaysVisible`, `SetFeatureUseAirLos`, `SetFeatureCollisionVolumeData`, `SetFeatureRadiusAndHeight`, `SetFeatureMidAndAimPos`. `Spring.PreloadFeatureDefModel(featureDefID)` (unsynced, `LuaUnsyncedCtrl.cpp#L4910`) предзагружает модель фичи по ID; без явной предзагрузки модель загружается при первом использовании.

## Ссылки

- [`rts/Sim/Features/FeatureHandler.cpp#L64-L104`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L64)
- [`rts/Sim/Features/FeatureDefHandler.cpp#L160-L259`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureDefHandler.cpp#L160)
- [`rts/Sim/Features/Feature.cpp#L650-L733`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.cpp#L650)
- [Жизненный цикл](feature-lifecycle.md) · [FeatureDef](featuredefs.md) · [Определения FeatureDefs](../definitions/featuredefs/index.md)
