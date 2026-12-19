# Деформация рельефа

Источники: `rts/Map/BasicMapDamage.cpp/.h`, `MapDamage.cpp`, `NoMapDamage.h`, `GameHelper.cpp`, `LuaSyncedCtrl.cpp`, `Builder.cpp`; pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## Когда деформация включена

`IMapDamage::InitMapDamage()` выбирает реализацию ([MapDamage.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapDamage.cpp#L18-L32)):

1. `mapInfo->map.notDeformable == true` → `CDummyMapDamage` (`Disabled() == true`).
2. `ModOptions.DisableMapDamage = 1` (`GAME\ModOptions\DisableMapDamage` в старт-скрипте) → `CDummyMapDamage` ([GameSetup.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L636-L639), [NoMapDamage.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/NoMapDamage.h#L10-L21)).
3. Иначе — `CBasicMapDamage`.

`Game.mapDamage` (`VERIFIED_SOURCE`) сообщает Lua, включена ли деформация ([LuaConstGame.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L83-L85)). При `mapDamage->Disabled()` все Lua-функции деформации (`LevelHeightMap`, `AdjustHeightMap`, `RevertHeightMap`, `SetHeightMapFunc`, `LevelOriginalHeightMap`, ... ) немедленно возвращаются, ничего не меняя ([LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6375-L6392), [LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6616-C6649)). `UNSUPPORTED`: обходного пути отключить `notDeformable` в runtime нет — флаг выбирает `IMapDamage` при загрузке.

## Взрывы и кратеры

### Условия в `CGameHelper::Explosion`

Кратер создаётся только если ([GameHelper.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L303-L318)):

- взрыв не `impactOnly`;
- `damageGround == true`;
- `!mapDamage->Disabled()`;
- `craterAOE > altitude` (где `altitude` — высота точки взрыва над поверхностью);
- `damages.craterMult > 0`.

Формулы:
- `craterDepth = damageDefault * (1 - altitude / craterAOE)`
- `damageDepth = min(craterAOE * 10, craterDepth)`
- `craterStrength = (damageDepth + craterBoost) * craterMult`
- `craterRadius = craterAOE - altitude`
- `mapDamage->Explosion(pos, craterStrength, craterRadius, maxGroundDeformation)`

Теги `WeaponDef`: `craterMult` (по умолчанию 1, fallback `impulseFactor`), `craterBoost` (0), `craterAreaOfEffect` (fallback `areaOfEffect`, default 8.0, `scaleValue(0.5)`) ([WeaponDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L92-L97)). Описание тега: `craterAreaOfEffect` — диаметр зоны деформации; внутренняя половина — яма, внешняя — поднятый вал. `impulseOnly`/`impactOnly` отключает кратер ([WeaponDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L67-L73)). Статус `VERIFIED_SOURCE`.

### `CBasicMapDamage::Explosion`

- Ранние выходы: `!pos.IsInMap()`, `strength < 10.0f`, `radius < 8.0f` ([BasicMapDamage.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L88-L95)).
- `EXPLOSION_LIFETIME = 10` кадров: изменение применяется не мгновенно, а добавляется порциями `explDif` в течение 10 кадров, после чего вызывается `RecalcArea` ([BasicMapDamage.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.h#L64-L66), [BasicMapDamage.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L256-L310)).
- Форма кратера задаётся `craterTable[201]` — «полусрезанная шляпа сомбреро»: `c1*(1-r)*(0.5+0.5*c2)` с косинусами, где `r = 0..1` ([BasicMapDamage.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L21-L33)).
- Базовая сила: `baseStrength = -pow(strength, 0.6f) * 3.0f` (отрицательная — вниз). Для каждой клетки в радиусе берётся `relDist = min(1, dist2D/radius)`, `explDif = baseStrength * craterTable[idx] / sumRawHardness`, где `sumRawHardness` — свёртка 3×3 соседних ячеек typemap с весами 1-2-1/16 (`rawHardness[type] = mapHardness * terrainType.hardness`) ([BasicMapDamage.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L114-L163), [BasicMapDamage.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L35-L69)).
- Повторное углубление в том же направлении ослабляется делением на `|prevDif| / 10 + 1` ([BasicMapDamage.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L157-L166)).
- Клетки с юнитом/фичей, у которого `blockHeightChanges == true` (например, здания с `levelGround`), не деформируются; здания в радиусе приподнимаются/опускаются вместе с выровненной землёй под ними ([BasicMapDamage.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L120-L128), [BasicMapDamage.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L179-L225), [Unit.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L212)).
- При `explDif < -0.3 && strength > 200` трава удаляется в клетке (`grassDrawer->RemoveGrass`) ([BasicMapDamage.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L168-L169)).
- Пул `explosionSquaresPool` фиксированного размера `4 * 1024 * 1024` float; очередь `explosionUpdateQueue` растёт, но чистится по завершении всех взрывов ([BasicMapDamage.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L51-L59), [BasicMapDamage.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L299-L310)). Если одновременно активных кратеров слишком много, кольцевой буфер перезаписывает старые данные (`PARTIAL`/ограничение).

## Пересчёт после изменения высот

`CBasicMapDamage::RecalcArea(x1,x2,y1,y2)` ([BasicMapDamage.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L228-L253)):

1. Если `!readMap->GetHeightMapUpdated()` (не было реальных изменений) — выход.
2. `readMap->UpdateHeightMapSynced(updRect)` — обновляет `centerHeightMap`, мипы, нормали, `slopeMap`, генерирует synced/unsynced digest-обновления ([ReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L519-L563)).
3. `featureHandler.TerrainChanged` — фичи на изменённой земле переставляются/обновляются.
4. `smoothGround.MapChanged` — планирует обновление `SmoothHeightMesh`.
5. `losHandler->UpdateHeightMapSynced` — пересчёт видимости (LOS).
6. `pathManager->TerrainChange(..., TERRAINCHANGE_DAMAGE_RECALCULATION)` — уведомление pathfinding (QTPFS/HAPFS обновляют стоимость/кэш путей).

Статус `VERIFIED_SOURCE`.

## Штатная терраформация строителями

- Если у здания `levelGround = true` (по умолчанию) и деформация разрешена, при постройке (`CBuilder::StartBuild`) земля под футпринтом выравнивается под `buildee->pos.y` со сглаживанием границ (`SmoothBorders`, радиус `TERRA_SMOOTHING_RADIUS`), постепенно по `terraformSpeed` юнита (`workerTime`/`terraformSpeed` в UnitDef) ([Builder.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L146-L238), [Builder.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L846-L873)).
- Стоимость выравнивания считается по разнице высот и расстоянию до оригинального рельефа (`CalculateBuildTerraformCost`) ([Builder.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L889-L913)).
- `CMD_RESTORE`/`canRestore` возвращает землю к `originalHeightMap` (`Terraform_Restore`) со сглаживанием ([Builder.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L240-L266), [UnitDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L395)).
- Событие Lua `TerraformComplete(unit, build)` вызывается по завершении; если вернуть `true`, строитель прекращает постройку ([Builder.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L230-L236), [LuaHandleSynced.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1419-L1428)).

## Lua API деформации

Все перечисленные функции — **synced** (`Spring.*` в LuaSyncedCtrl); координаты X/Z в мировых эльмах, квантуются по `SQUARE_SIZE = 8` и клампятся; форма вызова — либо точка `(x, z, value)`, либо прямоугольник `(x1, z1, x2, z2, value)` ([LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6304-L6347)).

| Функция | Действие | Источник |
|---|---|---|
| `Spring.LevelHeightMap(x, z, h)` / `(x1,z1,x2,z2,h)` | Установить абсолютную высоту в области; `RecalcArea` | `VERIFIED_SOURCE` [LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6356-L6392) |
| `Spring.AdjustHeightMap(...)` | Прибавить высоту; `RecalcArea` | `VERIFIED_SOURCE` [LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6395-L6434) |
| `Spring.RevertHeightMap(x, z, origFactor)` / `(x1,z1,x2,z2,origFactor)` | Смешивает `original * factor + current * (1-factor)`; `factor == 1` полностью возвращает оригинал. **Несмотря на `@param height` в комментарии, третий/пятый аргумент — это доля оригинала** | `VERIFIED_SOURCE` (код) / `PARTIAL` (doc-комментарий) [LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6436-L6490) |
| `Spring.SetHeightMapFunc(func, ...)` | Батч-режим: внутри `func` можно вызывать `Spring.SetHeightMap(x,z,h[,t])` и `Spring.AddHeightMap(x,z,h)`; после вызова один `RecalcArea` по bounding box изменённых клеток. Возвращает суммарное `abs(heightDiff)`. Рекурсия запрещена; при `Disabled` — no-op | `VERIFIED_SOURCE` [LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6493-L6653) |
| `Spring.SetHeightMap(x,z,h[,t])` | Только внутри `SetHeightMapFunc`; без `t` — установить `h`, с `t` — `old + (h-old)*t` (terraform-коэффициент); возвращает `heightDiff`; вне диапазона возвращает 0 без ошибки | `VERIFIED_SOURCE` [LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6551-L6594) |
| `Spring.AddHeightMap(x,z,h)` | Только внутри `SetHeightMapFunc`; возвращает новую высоту | `VERIFIED_SOURCE` [LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6501-L6535) |
| `Spring.LevelOriginalHeightMap`, `AdjustOriginalHeightMap`, `RevertOriginalHeightMap`, `SetOriginalHeightMapFunc` / `SetOriginalHeightMap` / `AddOriginalHeightMap` | Редактирование `originalHeightMap` (кэш «оригинала» для сброса/восстановления; не меняет текущий рельеф). `RevertOriginalHeightMap` смешивает `mapFileHeightMap` и `originalHeightMap` | `VERIFIED_SOURCE` [LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6661-L6924) |
| `Spring.LevelSmoothMesh`, `AdjustSmoothMesh`, `RevertSmoothMesh`, `SetSmoothMeshFunc` / `SetSmoothMesh` / `AddSmoothMesh`, `RebuildSmoothMesh` | Прямое редактирование сглаженной сетки (координаты в её разрешении) и её пересборка | `VERIFIED_SOURCE` [LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6938-L7179) |
| `Spring.SetMapSquareTerrainType(x,z,newType)` | Меняет terrain type клетки (half-res) и уведомляет pathfinder (`TERRAINCHANGE_SQUARE_TYPEMAP_INDEX`) | `VERIFIED_SOURCE` [LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7189-L7217) |
| `Spring.SetTerrainTypeData(typeIndex, tank, kbot, hover, ship, hardness, receiveTracks, name)` | Меняет параметры типа; при изменении скоростей перепатчивает все клетки этого типа (медленно); hardness без repath | `VERIFIED_SOURCE` [LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7219-L7263) |

### Пример пакетной деформации

```lua
-- Поднять плато 400x400 эльмов вокруг точки (2048, 2048) до высоты 180
local cx, cz, half, target = 2048, 2048, 200, 180
local changed = Spring.SetHeightMapFunc(function()
    for z = cz - half, cz + half, Game.squareSize do
        for x = cx - half, cx + half, Game.squareSize do
            local h = Spring.GetGroundHeight(x, z)
            local t = 1.0 - math.min(1.0, math.sqrt((x-cx)^2 + (z-cz)^2) / half)
            Spring.SetHeightMap(x, z, target, t * 0.5) -- плавный подъём за один вызов
        end
    end
end)
Spring.Echo("heightmap changed by", changed)
```

`SetHeightMapFunc` сам вызывает `mapDamage->RecalcArea` по минимальному прямоугольнику изменённых клеток, поэтому отдельный `RecalcArea` не нужен ([LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6647-L6652)). Статус примера `PARTIAL` (иллюстрация API).

## Пересчёт `SmoothHeightMesh` и LOS

- `RecalcArea` вызывает `smoothGround.MapChanged(x1,y1,x2,y2)`; очередь повреждений и сглаживание выполняются в `SmoothHeightMesh::UpdateSmoothMesh()` (вызывается каждый кадр из `CGame::SimFrame`) ([BasicMapDamage.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L242-L248), [Game.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1827)).
- `LosHandler` получает обновлённые высоты и обновляет LOS-карты, чтобы видимость учитывала новые препятствия ([BasicMapDamage.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L245-L248), [ReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L784-L800)).

## Ограничения и подводные камни

- **Нет ограничения по высоте**: `SetHeightMap`/`LevelHeightMap` могут задать любую `float` высоту (включая огромные значения и NaN не проверяются) — следите за физикой и рендером. `CReadMap::SetHeightValue` просто записывает значение и выставляет `hmUpdated` ([ReadMap.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.h#L318-L334)). Статус `VERIFIED_SOURCE`.
- **Края карты**: `ParseParams` клампит координаты в `0..mapx`/`0..mapy`; крайние вершины угловой сетки `mapx`/`mapy` валидны ([LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6335-C6340)).
- **Один проход на кадр**: кратеры применяются 10 кадров, большие батчи Lua сразу вызывают тяжёлый `RecalcArea` (LOS, pathing, нормали) — на больших картах и частых вызовах это дорого ([BasicMapDamage.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L228-L253), [ReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L519-L563)). `VERIFIED_SOURCE`.
- **`RevertHeightMap` не восстанавливает высоту «в секунду»**: третий/пятый аргумент — коэффициент смешивания с оригиналом, а не целевая высота (см. таблицу). `PARTIAL` из-за расхождения с doc-комментарием.
- **`notDeformable`/`DisableMapDamage`** полностью отключают и взрывные кратеры, и Lua-деформацию, и терраформацию строителей; `Game.mapDamage` = false ([MapDamage.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapDamage.cpp#L18-L32), [LuaConstGame.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L83-L85)).
- **Сохранение игры**: `CReadMap::Serialize` сериализует отличия heightmap через XOR (`mapFileHeightMap ^ originalHeightMap` и `originalHeightMap ^ cornerHeightMap`) и typemap через XOR, поэтому деформации сохраняются в демо/сейвах компактно ([ReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L185-L259)). `VERIFIED_SOURCE`.
- **Производительность**: деформация инвалидирует pathfinding-узлы; при частой деформации дорогих карт возможны просадки (см. [pathfinding/performance.md](../pathfinding/performance.md)).
