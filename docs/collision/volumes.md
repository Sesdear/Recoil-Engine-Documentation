# `CollisionVolume`: задание объёмов юнитов и фич

Страница описывает, как задать и изменить объём столкновений (`collisionVolume`) юнита или фичи в Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Сначала — практический формат `UnitDef`/`FeatureDef` и проверка из Lua, затем — Lua API, ограничения и внутреннее устройство.

## Быстрый старт

Объём задаётся **плоскими тегами** в определении юнита или фичи:

```lua
local unitDef = {
    -- ...
    collisionVolumeType    = "cylY",          -- цилиндр вдоль Y
    collisionVolumeScales  = {40, 80, 40},    -- диаметр 40, высота 80 (полные длины осей)
    collisionVolumeOffsets = {0, 10, 0},      -- центр на 10 эльмов выше midPos
    -- selectionVolume* при отсутствии наследуются от collisionVolume*
    usePieceCollisionVolumes = false,
    useFootPrintCollisionVolume = false,
}
```

Статус примера — `PARTIAL` (иллюстрация синтаксиса, не запускался в движке в рамках документации).

Проверка выполняется из Lua после спавна юнита (`Spring.GetUnitCollisionVolumeData` требует LOS):

```lua
local unitID = Spring.GetSelectedUnits()[1]
if unitID then
    local sx, sy, sz, ox, oy, oz, vType, tType, axis, ignoreHits =
        Spring.GetUnitCollisionVolumeData(unitID)
    if sx then
        Spring.Echo(("type=%d cont=%d axis=%d scales=%g,%g,%g offsets=%g,%g,%g ignore=%s")
            :format(vType, tType, axis, sx, sy, sz, ox, oy, oz, tostring(ignoreHits)))
    end
end
```

Ожидаемый вывод для примера: `type=1 cont=1 axis=1 scales=40,80,40 offsets=0,10,0 ignore=false`.

## Формат в `UnitDef` / `FeatureDef`

`UnitDef::UnitDef` и `CFeatureDefHandler::CreateFeatureDef` вызывают `ParseCollisionVolume(odTable)` и `ParseSelectionVolume(odTable)` ([UnitDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L709-L712), [FeatureDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureDefHandler.cpp#L129-L136)).

### Рабочий формат — плоские теги

| Тег | Тип | По умолчанию | Назначение |
|---|---|---|---|
| `collisionVolumeType` | string | `""` → сфера | Первая буква задаёт тип: `e` ellipsoid, `c` cylinder, `b` box, `s` sphere; последняя буква — ось цилиндра `X`/`Y`/`Z` (например `"cylY"`, `"ellipsoid"`, `"box"`). См. `CollisionVolume(char, char, ...)` ([SolidObjectDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObjectDef.cpp#L99-L114), [CollisionVolume.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionVolume.cpp#L70-L87)). |
| `collisionVolumeScales` | float3 | `{0,0,0}` → кламп к `{1,1,1}` → сфера по умолчанию | Полные размеры осей (длины), не полуоси. Для сферы используется максимальная компонента как диаметр (`FixTypeAndScale`) ([CollisionVolume.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionVolume.cpp#L99-L142), [CollisionVolume.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionVolume.cpp#L198-L228)). |
| `collisionVolumeOffsets` | float3 | `{0,0,0}` | Смещение центра объёма относительно `midPos` в осях объекта (object-space) ([CollisionVolume.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionVolume.cpp#L232-L236)). |
| `useFootPrintCollisionVolume` | bool | `false` | Если `true`, при создании инстанса объём заменяется боксом размера футпринта (`xsize*8 × height × zsize*8`, `InitDefault`), а дискретный тест использует блокировочную карту ([CollisionVolume.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionVolume.h#L57-L64), [Unit.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L244-L249)). |
| `usePieceCollisionVolumes` | bool | `false` | Если `true`, основной объём помечается `defaultToPieceTree` и `ignoreHits = true`; проверяются объёмы деталей модели ([SolidObjectDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObjectDef.cpp#L117-L122)). |
| `selectionVolumeType`, `selectionVolumeScales`, `selectionVolumeOffsets`, `usePieceSelectionVolumes`, `useFootPrintSelectionVolume` | — | наследуются от `collisionVolume*`, если не заданы | Отдельный объём для выбора мышью (`GuiTraceRay` использует `selectionVolume`) ([SolidObjectDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObjectDef.cpp#L125-L150), [TraceRay.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/TraceRay.cpp#L455-L463)). |

> `PARTIAL`/баг pinned commit: подтабличный вариант `collisionVolume = { type = "...", axis = "...", scales = {...}, offsets = {...} }` (и `selectionVolume`) читается через `cvTable.GetInt("type", 's')` и `GetInt("axis", 'z')`. Для строковых значений `lua_tointeger` возвращает `0`, поэтому получается `char(0)` → тип по умолчанию sphere/axis Z. Используйте плоские теги `collisionVolumeType`/`collisionVolumeScales`/`collisionVolumeOffsets` (они работают, т.к. читаются как строки и `float3`) ([SolidObjectDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObjectDef.cpp#L101-L115), [LuaParser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaParser.cpp#L1484-L1496)). `collisionVolumeTest` из старых changelog в этом commit не читается — `UNSUPPORTED` как тег `UnitDef`.

### Семантика значений по умолчанию

- `collisionVolumeScales` после `InitShape` клампится снизу к `{1,1,1}` ([CollisionVolume.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionVolume.cpp#L109-L115)).
- Если итоговые `scales` равны `{1,1,1}` (`DefaultToSphere()`), при создании юнита/фичи `InitDefault` заменяет объём сферой радиуса модели (`model->radius`) ([CollisionVolume.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionVolume.h#L57-L69), [CollisionVolume.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionVolume.h#L119), [Unit.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L244-L249)).
- Если `useFootPrintCollisionVolume = true`, объём принудительно становится боксом футпринта (`xsize*8, height, zsize*8`) даже при кастомных `scales` ([CollisionVolume.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionVolume.h#L60-L64)).
- Для юнитов `xsize/zsize` задаются `UnitDef` (в TA-футпринтах, умножаются на `SPRING_FOOTPRINT_SCALE = 2`, т.е. 16 эльмов на клетку футпринта) ([GlobalConstants.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L9-L17)); для фич `footprintX/Z` из `FeatureDef` ([FeatureDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureDefHandler.cpp#L139-L142)).
- `usePieceCollisionVolumes = true` выставляет основной объём в `ignoreHits = true`, поэтому `CCollisionHandler::DetectHit` для юнита/фичи идёт в `IntersectPieceTree`: сначала общий bounding box модели (`localModel.GetBoundingVolume()`), затем перебор видимых деталей (`LocalModelPiece::GetCollisionVolume()`) и выбор ближайшего пересечения ([CollisionHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L261-L331)). Для фич `defaultToPieceTree` снимается, если `FeatureDef` дефолтный (`treetype*`/`geovent*`) ([FeatureDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureDefHandler.cpp#L62-L73)).
- Геометрические параметры (`scales`, `offsets`) — **размеры осей**, а не радиусы. Для цилиндра `scales[primaryAxis]` — полная длина, два других — диаметры поперечного сечения (после `FixTypeAndScale` равны между собой).
- `offsets` задаются в осях объекта: `CollisionVolume::GetWorldSpacePos` переводит их через `CSolidObject::GetObjectSpaceVec` и прибавляет к `midPos` ([CollisionVolume.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionVolume.cpp#L232-L236), [SolidObject.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.h#L231-L233)). Ось X в object-space инвертирована относительно world-space (`WORLD_TO_OBJECT_SPACE = {-1,1,1}`) ([CollisionVolume.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionVolume.h#L9-L12)).
- `useFootPrintCollisionVolume` влияет только на дискретный тест (`CollisionFootPrint`); непрерывный `Intersect` для бокса проверяет сам бокс без учёта yardmap ([CollisionHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L118-L139), [CollisionHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionHandler.cpp#L391-L397)).

## Lua API: чтение и изменение объёмов

### Юнит и фича

| Функция | Назначение | Примечания |
|---|---|---|
| `Spring.SetUnitCollisionVolumeData(unitID, scaleX, scaleY, scaleZ, offsetX, offsetY, offsetZ, vType, tType, Axis)` | Изменяет `unit->collisionVolume` | `vType` 0..3 (ellipsoid/cylinder/box/sphere), `tType` 0 = DISC, 1 = CONT, `Axis` 0..2 (`X/Y/Z`) ([LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3886-L3924), [LuaUtils.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L896-L913)) |
| `Spring.SetFeatureCollisionVolumeData(featureID, ...)` | То же для фичи | [LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L5388-L5407) |
| `Spring.SetUnitPieceCollisionVolumeData(unitID, pieceIndex, enable, scaleX, scaleY, scaleZ, offsetX, offsetY, offsetZ[, volumeType[, primaryAxis]])` | Задаёт объём детали модели (1-based `pieceIndex`) | Всегда `COLVOL_HITTEST_CONT`, `ignoreHits = !enable` ([LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3928-L3946), [LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L819-L841)). Аналогично `SetFeaturePieceCollisionVolumeData` |
| `Spring.GetUnitCollisionVolumeData(unitID)` / `GetFeatureCollisionVolumeData(featureID)` | Возвращает 10 значений: `scaleX, scaleY, scaleZ, offsetX, offsetY, offsetZ, volumeType(int), testType(int 0/1), primaryAxis(int), ignoreHits(bool)` | Для юнита требуется LOS (иначе нет значений) ([LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5944-L5978), [LuaUtils.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L881-L893)) |
| `Spring.GetUnitPieceCollisionVolumeData(unitID, pieceIndex)` / `GetFeaturePieceCollisionVolumeData` | Те же 10 значений для детали | [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L474-L485), [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5960-L5978) |
| `UnitDefs[id].collisionVolume` и `FeatureDefs[id].collisionVolume` | Read-only Lua-таблицы с полями `type` (`"ellipsoid"|"cylinder"|"box"|"sphere"`), `scaleX/Y/Z`, `offsetX/Y/Z`, `boundingRadius`, `defaultToSphere`, `defaultToFootPrint`, `defaultToPieceTree` | [LuaUtils.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L849-L879), [LuaUnitDefs.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L603-L604), [LuaFeatureDefs.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L334) |
| `Spring.SetUnitSelectionVolumeData(unitID, ...)` / `SetFeatureSelectionVolumeData(...)` | Те же 10 параметров, но для `selectionVolume` (unsynced ctrl) | [LuaUnsyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2360-L2382), [LuaUnsyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2475-L2496) |

### Щиты

Щит (`CPlasmaRepulser`, оружие с `weaponType = "Shield"`) создаёт свой `collisionVolume` как сферу радиуса `weaponDef->shieldRadius` при `CPlasmaRepulser::Init` ([PlasmaRepulser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/PlasmaRepulser.cpp#L107-L119)). Его объём не задаётся через `collisionVolume*` `UnitDef`; параметры щита — `shieldRadius`, `shieldInterceptType`, `shield.exterior`, `shield.smart`, `shield.repulser`, `shield.power` и т.д. ([WeaponDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L179-L219)).

### История изменения размеров

После `SetUnitCollisionVolumeData` пересчитываются `halfAxisScales`, `boundingRadius` и пр. (`InitShape`), но `CCollisionHandler` не кэширует их отдельно — новые значения применяются сразу ([CollisionVolume.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionVolume.cpp#L99-L142)). Однако `QuadField::GetUnitsAndFeaturesColVol` использует `collisionVolume.GetBoundingRadius()` как broad-phase радиус; после изменения объёма новые запросы это учтут, но старые записи в квадах остаются привязанными к `pos`/`midPos` объекта ([QuadField.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.cpp#L1015-L1081)).

## Минимальный и практический примеры Lua

```lua
-- Увеличить hitbox юнита и включить непрерывный тест (ray) с цилиндром вдоль Y
local unitID = Spring.GetSelectedUnits()[1]
if unitID then
    -- scales: 60x100x60 (полные длины), offsets 0,0,0,
    -- vType = 1 (cylinder), tType = 1 (continuous), axis = 1 (Y)
    Spring.SetUnitCollisionVolumeData(unitID, 60, 100, 60, 0, 0, 0, 1, 1, 1)
    local sx, sy, sz, ox, oy, oz, vt, tt, ax, ign = Spring.GetUnitCollisionVolumeData(unitID)
    Spring.Echo(("vol type=%d test=%d axis=%d scales=%g,%g,%g"):format(vt, tt, ax, sx, sy, sz))
end
```

Статус примера `PARTIAL` (иллюстрация API; требует, чтобы юнит был виден (LOS) для чтения).

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `collisionVolumeType` | string | `""` | Тип (`e`/`c`/`b`/`s`) и ось цилиндра | `collisionVolumeType = "cylY"` |
| `collisionVolumeScales` | float3 | `{0,0,0}` | Полные длины осей, эльмы | `collisionVolumeScales = {40, 80, 40}` |
| `collisionVolumeOffsets` | float3 | `{0,0,0}` | Смещение центра от `midPos` в осях объекта | `collisionVolumeOffsets = {0, 10, 0}` |
| `useFootPrintCollisionVolume` | bool | `false` | Заменить объём боксом футпринта | `useFootPrintCollisionVolume = true` |
| `usePieceCollisionVolumes` | bool | `false` | Проверять объёмы деталей модели | `usePieceCollisionVolumes = true` |
| `SetUnitCollisionVolumeData` | 9 аргументов | — | Изменить объём юнита в runtime | `SetUnitCollisionVolumeData(id, 60, 100, 60, 0, 0, 0, 1, 1, 1)` |
| `SetUnitPieceCollisionVolumeData` | 9–11 аргументов | — | Объём детали (1-based индекс) | `SetUnitPieceCollisionVolumeData(id, 1, true, 20, 20, 20, 0, 0, 0)` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Объём не меняется после задания `scales` | Использован тег `collisionVolume = { type = "..." }` (подтаблица) | Используйте плоские `collisionVolumeType`/`collisionVolumeScales`/`collisionVolumeOffsets` |
| Сфера вместо цилиндра/бокса | Неверная первая буква типа, все оси `{1,1,1}` или строка `type` не распознана | Проверьте `GetUnitCollisionVolumeData`; тип цилиндра — `c`, ось в последней букве (`cylY`) |
| `GetUnitCollisionVolumeData` возвращает `nil` | Юнит вне LOS или неверный ID | Убедитесь, что юнит виден вашей команде; передайте корректный `unitID` |
| Изменение `SetUnitCollisionVolumeData` не влияет на выбор мышью | Это hitbox, а не `selectionVolume` | Меняйте `SetUnitSelectionVolumeData` (unsynced) для GUI-выбора |
| После изменения объёма старые попадания «странные» | Broad-phase QuadField использует `boundingRadius`, записи в квадах привязаны к позиции | Новые запросы учитывают новый радиус; дождитесь обновления `QuadField`/позиции |
| `SetUnitPieceCollisionVolumeData` не действует | Не включён `usePieceCollisionVolumes`/`defaultToPieceTree`, либо неверный индекс детали | Индекс 1-based; для per-piece проверок включите `usePieceCollisionVolumes = true` |
| `collisionVolumeTest` в `UnitDef` игнорируется | Тег не читается в этой версии (`UNSUPPORTED`) | Задайте тест через Lua `SetUnitCollisionVolumeData` (`tType` 0/1) |

## Ограничения

| Ограничение | Статус | Источник |
|---|---|---|
| Только 4 примитива, без произвольных мешей | `VERIFIED_SOURCE` | [CollisionVolume.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionVolume.h#L25-L30) |
| Нет отрицательных/нулевых осей (кламп к `>= 1`) | `VERIFIED_SOURCE` | [CollisionVolume.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CollisionVolume.cpp#L109-L115) |
| Подтаблица `collisionVolume = {type=...}` не разбирает строковые `type/axis` | `PARTIAL` (баг/особенность pinned commit) | [SolidObjectDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObjectDef.cpp#L101-L115), [LuaParser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaParser.cpp#L1484-L1496) |
| `collisionVolumeTest` `UnitDef`-тег не читается | `UNSUPPORTED` | [SolidObjectDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObjectDef.cpp#L95-L123) |
| `selectionVolume` используется только для mouse/GUI-трассировки и радар-иконок, но не для снарядов | `VERIFIED_SOURCE` | [TraceRay.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/TraceRay.cpp#L455-L463), [ProjectileHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L458) |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    - `CollisionVolume` хранит `fullAxisScales`, `halfAxisScales`, `axisOffsets`, `volumeAxes`, `primaryAxis`, `volumeType`, `testType` (`COLVOL_TEST_DISC = 0`, `COLVOL_TEST_CONT = 1`), `ignoreHits`, `defaultToSphere`, `defaultToFootPrint`, `defaultToPieceTree`.
    - `InitShape(scales, offsets, vType, tType, pAxis)` клампит масштабы к `>= 1`, выравнивает вторичные оси цилиндра, пересчитывает `boundingRadius`.
    - `FixTypeAndScale` для сферы берёт максимальную компоненту как диаметр; при равенстве всех компонент включает `defaultToSphere`.
    - `ParseCollisionVolume` в `SolidObjectDef` читает либо подтаблицу `collisionVolume`, либо плоские `collisionVolumeType`/`collisionVolumeScales`/`collisionVolumeOffsets`. Для `selectionVolume` fallback берётся из `collisionVolume*`.
    - `SetSolidObjectCollisionVolumeData` вызывает `LuaUtils::ParseColVolData(L, 2, &o->collisionVolume)`; `ParseColVolData` читает 10 значений и вызывает `InitShape`.
    - `LuaUtils::PushColVolData` возвращает 10 значений: 3 scale, 3 offset, volume type, `int(UseContHitTest())`, primary axis, `IgnoreHits()`.
    - `QuadField::GetUnitsAndFeaturesColVol` использует `collisionVolume.GetBoundingRadius()` для broad-phase отбора.

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`: `rts/Sim/Objects/SolidObjectDef.cpp/.h`, `rts/Sim/Misc/CollisionVolume.*`, `rts/Sim/Units/Unit.cpp`, `rts/Sim/Features/Feature.cpp`, `rts/Lua/LuaSyncedCtrl.cpp`, `LuaSyncedRead.cpp`, `LuaUtils.cpp`. Полные ссылки на строки — в таблицах и списках выше.

    Статус: формат и поведение — `VERIFIED_SOURCE`; примеры — `PARTIAL`.

## Связанные материалы

- [collision/index.md](index.md) — обзор коллизий, форм и флагов оружия.
- [detection.md](detection.md) — как `DetectHit`, `TraceRay` и снаряды используют объёмы.
- [spatial-queries.md](spatial-queries.md) — `CQuadField` и запросы областей.
- [physics/index.md](../physics/index.md) — физика, импульсы и гравитация.

## Следующий шаг

[Как работает обнаружение столкновений →](detection.md)
