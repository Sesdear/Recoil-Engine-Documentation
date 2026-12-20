# Ресурсодобывающие здания и генераторы

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`UnitDef.cpp`, `ExtractorBuilding.cpp`, `Unit.cpp#L1150-L1185`, `EnergyResourceHandler`/`EnvResourceHandler`).

Ресурсодобывающие здания дают команде металл и энергию: экстракторы качают металл из металлокарты, солнечные/ветровые/приливные генераторы вырабатывают энергию, а хранилища увеличивают лимит. Страница объясняет, какими полями `UnitDef` и `yardMap` задаются эти здания, как проверить добычу из Lua и какие есть подводные камни.

## Металлоэкстракторы (`CExtractorBuilding`)

`UnitDef::IsExtractorUnit()` = `extractsMetal > 0 && extractRange > 0` (`UnitDef.h#L73`). `CExtractorBuilding` создаётся в `CUnitHandler::NewUnit` для `IsBuildingUnit() && IsExtractorUnit()` ([`UnitHandler.cpp#L73`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L73)). Для этого нужны:

- `canMove=false` (без `speed`) и `canFly=false` → `IsImmobileUnit()`; `builder` не обязателен;
- непустой `yardMap` → `IsBuildingUnit()`; для экстрактора `needGeo` не обязателен (он появляется только при `g`/`j` в `yardMap`);
- `extractsMetal > 0` — глубина/интенсивность извлечения (`extractionDepth`); `extractRange` — радиус зоны контроля, который **не читается из входного ключа** `UnitDef`: `UnitDef.cpp#L591` перезаписывает его значением `mapInfo->map.extractorRadius * int(extractsMetal > 0)`. `extractorRadius` берётся из `mapinfo.lua` (по умолчанию `500` элмо, `MapInfo.cpp#L107`). Поэтому изменить радиус в конфиге юнита нельзя — только через карту (`extractorRadius`) или в рантайме `Spring.SetUnitMetalExtraction(unitID, depth, range?)`;
- Lua-чтение: `UnitDefs[id].isExtractor`, `extractsMetal`, `extractRange`.

### Логика добычи

`CExtractorBuilding::Activate()` ([`ExtractorBuilding.cpp#L190`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/ExtractorBuilding.cpp#L190)) вызывает `SetExtractionRangeAndDepth(extractionRange, extractionDepth)`:

- Находит соседние экстракторы: круг радиусом `extractionRange` пересекается с кругом другого (`SqDistance2D < (range1 + range2)^2`) → добавляет в `neighbours` взаимно.
- Для каждого квадрата металлокарты в радиусе `extractionRange` (центр квадрата в пределах окружности) вызывает `metalMap.RequestExtraction(x, z, depth)` — движок делит металл между перекрывающимися экстракторами (чем больше `extractionDepth`, тем большую долю требует экстрактор); `metalExtract` = сумма `extractionDepth * metalMap.GetMetalAmount(x,z)` по контролируемым квадратам. Суммарная скорость добычи попадает в `CUnit::metalExtract` и затем начисляется команде в `CUnit::SlowUpdate` (`AddResources({metalExtract * 0.5f, 0})` каждый slow-update; `Unit.cpp#L1146-L1170` — фактически `metalExtract * 0.5` за 15 кадров, то есть `metalExtract` в единицах металла/сек).
- `ExtractionRateChanged(metalExtract)` вызывает скриптовый callin: COB `SetSpeed(metalExtract * 500)`, Lua `ExtractionRateChanged(speed)` (см. [animations/events-callins.md](../animations/events-callins.md)).
- `Deactivate()`/`ResetExtraction()` освобождает квадраты (`metalMap.RemoveExtraction`), уведомляет соседей (`ReCalculateMetalExtraction`) — они пересчитывают добычу. `~CExtractorBuilding` также вызывает `ResetExtraction`.
- `maxExtractionRange` — статический максимум радиуса среди активированных экстракторов, используется для поиска соседей в `QuadField` (радиус поиска `extractionRange + maxExtractionRange`).
- `Spring.SetUnitMetalExtraction(unitID, depth, range?)` — вызывает `extractionRange = max(range, 0.001f)`, `extractionDepth = max(depth, 0)`, затем `SetExtractionRangeAndDepth(range, depth)` и пересчёт соседей/добычи (`LuaSyncedCtrl.cpp#L3201-L3220`); `Spring.GetUnitMetalExtraction(unitID)` возвращает `unit->metalExtract` (только для юнита с `extractsMetal > 0`, иначе `nil`/0).
  > Аргументы именно `(unitID, depth, range?)`. В doc-комментарии `depth` описан как «metal extraction rate», `range` — «similar to extractsMetal»; по коду `depth` идёт в `extractionDepth`, `range` — в `extractionRange`.

## Геотермальные и «needgeo» здания

- `needGeo` выставляется автоматически, если в `yardMap` есть символы `g` или `j` (`UnitDef.cpp#L859-L860`), а не отдельным полем. `g` — геотермальная площадка (нельзя строить вне геотермальных источников/geovent), `j` — геотермальная + stackable.
- Геотермальные источники на карте — фичи `geovent` (создаются `CFeatureDefHandler::LoadFeatureDefsFromMap`/`CreateDefaultGeoFeatureDef`), `def.geoThermal=true`. `CFeature::EmitGeoSmoke` скрывает дым, если сверху стоит юнит с `needGeo` (`Feature.cpp#L697-L710`). См. [features/map-features.md](../features/map-features.md).
- `UnitDef.needGeo` в Lua (`UnitDefs[id].needGeo`) — только чтение/вычисляемое поле; в `UnitDef` как входной ключ оно не читается (в `UnitDef.cpp` `needGeo=false`, затем `CreateYardMap` может выставить `true`).

## Генераторы энергии и ресурсов

Эти поля читаются в `UnitDef.cpp#L296-L326` и используются в `CUnit::SlowUpdate` (`Unit.cpp#L1146-L1180`; вызывается раз в `UNIT_SLOWUPDATE_RATE=15` кадров, поэтому множитель `0.5` переводит секундные величины в прирост за 15 кадров при `GAME_SPEED=30`):

| Поле `UnitDef` | Поведение |
|---|---|
| `energyMake` | Безусловная выработка энергии (`resourceMake.energy`): `AddResources(resourceMake * 0.5f)` каждый `SlowUpdate`, независимо от `activated` (`Unit.cpp#L1152`). |
| `metalMake` | То же для металла (`resourceMake.metal`). |
| `makesMetal` | Условная выработка металла (`makesResources.metal`): внутри `if (activated)` и только если `UseResources(positiveUpkeep * 0.5f)` успешно (положительный upkeep оплачен), добавляется `makesResources * 0.5f`; если `extractsMetal > 0`, дополнительно `{metalExtract * 0.5f, 0}` (`Unit.cpp#L1158-L1169`). |
| `windGenerator` | Только при `activated`: `AddResources(SResourcePack(envResHandler.GetCurrentWindStrength()).cap_at(unitDef->windGenerator) * 0.5f)`. Ветер зависит от состояния карты/других генераторов (`envResHandler`). |
| `tidalGenerator` | `AddResources(unitDef->tidalGenerator * (envResHandler.GetCurrentTidalStrength() * 0.5f))` — **вне** `if (activated)` (в коде рядом оставлен комментарий о том, что блок следовало бы поместить под `if (activated)`); то есть в `2026.11.11` начисляется безусловно. |
| `energyStorage`/`metalStorage` | Вклад в командное хранилище (`storage`), применяется в `FinishedBuilding` через `SetStorage(unitDef->storage)`; при смене команды переносится. |
| `harvestMetalStorage`, `harvestEnergyStorage` | Индивидуальное хранилище добычи (`harvestStorage`) для юнитов-сборщиков; см. `UnitHarvestStorageFull`. |
| `energyUpkeep`/`metalUpkeep` (legacy `energyUse`/`metalUse`) | Разделяются `SplitResourcePackIntoPositiveNegative`: положительная часть — `positiveUpkeep` (списывается `UseResources(positiveUpkeep * 0.5f)` при `activated`, и только при успехе работают `makesResources`/`metalExtract`); отрицательная часть — `negativeUpkeep` (добавляется как выработка `AddResources(negativeUpkeep * 0.5f)` при `activated`). `resourcesUncondUse`/`resourcesUncondMake` относятся к безусловным составляющим, вычисляемым из upkeep. |
| `energyCost`/`metalCost` | Стоимость постройки; `power = metalCost + energyCost/60` (или `power`), clamp минимум `1e-3`. |

### Пример: солнечная станция и металлоэкстрактор

```lua
-- units/solar.lua (иллюстративно, не запускалось)
local solar = {
    name        = "solar",
    objectName  = "solar.s3o",
    footprintX  = 3,
    footprintZ  = 3,
    yardMap     = "yyy yyy yyy",   -- low-res: (xsize/2)x(zsize/2) = 3x3 = 9 символов при footprintX/Z=3 (xsize=6)
    health      = 400,
    metalCost   = 100,
    energyCost  = 0,
    buildTime   = 12,
    energyMake  = 20,             -- безусловная выработка энергии
    energyStorage = 0,
    activateWhenBuilt = false,
    customParams = { role = "energy" },
}

local mex = {
    name        = "metal_extractor",
    objectName  = "mex.s3o",
    footprintX  = 2,
    footprintZ  = 2,
    yardMap     = "yy yy",
    health      = 500,
    metalCost   = 60,
    energyCost  = 20,
    buildTime   = 10,
    extractsMetal = 0.001,        -- глубина добычи (extractionDepth)
    -- extractRange берётся из mapinfo.extractorRadius (по умолчанию 500), не из UnitDef
    activateWhenBuilt = true,
    customParams = { role = "metal" },
}
return { solar = solar, metal_extractor = mex }
```

*Примечание к `yardMap`:* для `footprintX=3` значение `xsize = 3*2 = 6`; низкое разрешение требует `(6/2)*(6/2)=9` символов (строки можно разделять пробелами). Для `footprintX=2` — `xsize=4`, нужно `2x2=4` символа (`"yy yy"` = 4). В примере `solar` строка `"yyy yyy yyy"` содержит 9 символов, что соответствует `footprintX/Z=3` при низком разрешении (3×3), корректно; проверяйте предупреждения `CreateYardMap` в логе.

### Проверка добычи из Lua

```lua
function gadget:GameStart()
    -- Создать экстрактор и через некоторое время проверить добычу
    local x, _, z = Spring.GetTeamStartPosition(0)
    local y = Spring.GetGroundHeight(x, z)
    local mexID = Spring.CreateUnit("metal_extractor", x, y, z, 0, 0, false, true)
    if mexID then
        -- depth — интенсивность (extractionDepth), range — радиус в элмо (необязателен)
        Spring.SetUnitMetalExtraction(mexID, 0.01, 500)
        Spring.Echo("metalExtract:", Spring.GetUnitMetalExtraction(mexID))
    end
    Spring.Echo("team metal:", Spring.GetTeamResources(0, "metal"))
end
```

`Spring.GetUnitMetalExtraction(unitID)` возвращает текущую скорость добычи (`unit->metalExtract`), а `Spring.GetTeamResources(teamID, "metal")` — запас/доход команды. Помните, что фактическая добыча зависит от квадратов металлокарты под экстрактором и перекрытия с соседними экстракторами.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Экстрактор не создаётся как `CExtractorBuilding` | Не выполнено `IsBuildingUnit() && IsExtractorUnit()`: нет `yardMap`, `extractsMetal <= 0` или юнит подвижный | Проверьте `UnitDefs[id].isExtractor`, `extractsMetal`, `isBuilding`; задайте `canMove=false`, `yardMap` |
| `extractRange` в `UnitDef` не меняет радиус | Поле перезаписывается `mapInfo->map.extractorRadius * (extractsMetal > 0)` | Настройте `extractorRadius` в `mapinfo.lua` или вызывайте `Spring.SetUnitMetalExtraction(unitID, depth, range)` |
| Экстрактор добывает мало/ноль | Квадраты металлокарты под ним пусты или его перекрывают соседи с большим `depth` | Проверьте `GetUnitMetalExtraction` и металлокарту; измените `extractsMetal`/`depth` |
| `needGeo` не работает | В `yardMap` нет `g`/`j`; отдельный ключ `needGeo` не читается | Добавьте `g` в `yardMap` (например `"g g g g"` для 2×2) |
| `tidalGenerator` даёт энергию при выключенном здании | В `2026.11.11` начисление идёт вне `if (activated)` | Это подтверждённая особенность кода; учитывайте в балансе/гаджетах |
| `windGenerator` не даёт энергии | Здание не активировано (`CMD_ONOFF`/`activateWhenBuilt`) или ветра нет | Проверьте `activated`/`onoffable`; `windGenerator` работает только при `activated` |
| `energyMake`/`metalMake` идут, даже если здание выключено | Это безусловная выработка вне `if (activated)` | Используйте `makesMetal`/`windGenerator` для условной выработки или гаджет |
| Хранилище не увеличивает лимит | Стройка не завершена (`FinishedBuilding` применяет `storage`) | Дождитесь `UnitFinished`; проверьте `energyStorage`/`metalStorage` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `UnitDef::IsExtractorUnit()` = `extractsMetal > 0 && extractRange > 0`; `extractRange` перезаписывается после чтения таблицы: `extractRange = mapInfo->map.extractorRadius * int(extractsMetal > 0.0f)` (`UnitDef.cpp#L591`); `extractorRadius` default `500` (`MapInfo.cpp#L107`).
    - `CExtractorBuilding` (`ExtractorBuilding.cpp#L43`, `#L190`): `SetExtractionRangeAndDepth` ищет соседей в `QuadField` радиусом `extractionRange + maxExtractionRange`, для квадратов металлокарты вызывает `metalMap.RequestExtraction(x, z, depth)`, суммирует `metalExtract`; `Deactivate`/`ResetExtraction` вызывают `metalMap.RemoveExtraction` и `ReCalculateMetalExtraction` соседей; `~CExtractorBuilding` также `ResetExtraction`; `ExtractionRateChanged` → COB `SetSpeed(metalExtract * 500)` / Lua `ExtractionRateChanged(speed)`.
    - `CUnit::SlowUpdate` (`Unit.cpp#L1146-L1180`): `AddResources(metalExtract * 0.5f)` при `extractsMetal > 0` внутри ветки `makesResources`/`activated` (см. исходник `#L1158-L1169`); `energyMake`/`metalMake` — безусловно; `windGenerator` — только `activated`, `cap_at(unitDef->windGenerator)`; `tidalGenerator` — вне `if (activated)` (комментарий в коде); `energyUpkeep`/`metalUpkeep` делятся `SplitResourcePackIntoPositiveNegative`; `storage` применяется в `FinishedBuilding` через `SetStorage`.
    - `Spring.SetUnitMetalExtraction` (`LuaSyncedCtrl.cpp#L3201-L3220`): `range = max(range, 0.001f)`, `depth = max(depth, 0)`, затем `SetExtractionRangeAndDepth`; `GetUnitMetalExtraction` возвращает `unit->metalExtract` только для `extractsMetal > 0`.
    - `CreateYardMap` (`UnitDef.cpp#L859-L860`): `needGeo = true` при символах `g`/`j`; `CFeature::EmitGeoSmoke` (`Feature.cpp#L697-L710`) скрывает дым под юнитом с `needGeo`; geovent — фича по умолчанию `CreateDefaultGeoFeatureDef`.

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Units/UnitTypes/ExtractorBuilding.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/ExtractorBuilding.cpp#L43)
    - [`rts/Sim/Units/Unit.cpp#L1146-L1180` — ресурсы в `SlowUpdate`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1146)
    - [`rts/Sim/Units/UnitDef.cpp#L296-L326` — resource-поля](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L296)
    - [`rts/Sim/Units/UnitDef.cpp#L591` — `extractRange` по умолчанию](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L591)
    - [Здания и фабрики](unit-types-buildings-factories.md) · [Определения UnitDef](../definitions/unitdefs/index.md)
    - [Экономика: ресурсы и доход](../economy/index.md) · [Хранилища](../economy/storage-and-income.md)
    - Примеры `solar`/`metal_extractor` и гаджет добычи иллюстративные, не запускались; `rts-starter` generator (energymake/metalmake/storage) проверен headless-загрузкой.

## Связанные материалы

- [Здания и фабрики](unit-types-buildings-factories.md) · [Строители и фабрики](builders-and-factories.md) · [Жизненный цикл](lifecycle.md)
- [Экономика: ресурсы и доход](../economy/index.md) · [Хранилища и доход](../economy/storage-and-income.md) · [Features: map features](../features/map-features.md)
- [UnitDef reference](../definitions/unitdefs/reference.md) · [Примеры для юнитов](examples.md)

## Следующий шаг

Изучите [примеры для юнитов](examples.md) или вернитесь к [карте раздела](index.md).
