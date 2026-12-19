# Деформация рельефа

Страница описывает, как в Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) меняется рельеф карты: кратеры от взрывов, терраформация строителями и Lua API высот. Сначала — когда деформация включена, практический пример и проверка, затем — формулы, пересчёт и ограничения.

## Что это такое

Деформация — изменение высот heightmap. Бывает трёх видов:

- **взрывы** — кратеры по формулам `CGameHelper::Explosion` и `CBasicMapDamage::Explosion` (изменение применяется порциями за 10 кадров);
- **терраформация строителями** — выравнивание земли под зданием (`levelGround`) и восстановление `CMD.RESTORE`;
- **Lua API** — `Spring.LevelHeightMap`, `AdjustHeightMap`, `RevertHeightMap`, `SetHeightMapFunc` и др.

После изменения высот движок пересчитывает нормали/уклоны/LOS/пути (`RecalcArea`).

## Зачем это нужно

- Артиллерия оставляет кратеры и меняет ландшафт (если оружие не `impactOnly` и у карты разрешена деформация).
- Строители выравнивают площадку под фабрику; `CMD.RESTORE` возвращает исходный рельеф.
- Скрипты/миссии могут поднимать плато, копать траншеи, менять карту в runtime.

## Практическая реализация

### Шаг 1. Проверьте, разрешена ли деформация

```lua
Spring.Echo("mapDamage:", Game.mapDamage)
Spring.Echo("before:", Spring.GetGroundHeight(1024, 1024), "orig:", Spring.GetGroundOrigHeight(1024, 1024))
```

`Game.mapDamage` равен `false`, если в `mapinfo.lua` стоит `notDeformable = true` или в старт-скрипте `[GAME\ModOptions] DisableMapDamage=1`. В этом случае все функции деформации возвращают без изменений.

### Шаг 2. Измените рельеф пакетно

`Spring.SetHeightMapFunc` выполняет колбэк в пакетном режиме и один раз вызывает `RecalcArea` по bounding box изменённых клеток:

```lua
-- Поднять плато 400x400 эльмов вокруг (2048, 2048) до высоты 180 (иллюстрация, PARTIAL)
local cx, cz, half, target = 2048, 2048, 200, 180
local changed = Spring.SetHeightMapFunc(function()
    for z = cz - half, cz + half, Game.squareSize do
        for x = cx - half, cx + half, Game.squareSize do
            local h = Spring.GetGroundHeight(x, z)
            local t = 1.0 - math.min(1.0, math.sqrt((x - cx)^2 + (z - cz)^2) / half)
            Spring.SetHeightMap(x, z, target, t * 0.5) -- плавный подъём за один вызов
        end
    end
end)
Spring.Echo("heightmap changed by", changed)
```

`SetHeightMapFunc` сам вызывает `mapDamage->RecalcArea` по минимальному прямоугольнику изменённых клеток, поэтому отдельный `RecalcArea` не нужен.

### Шаг 3. Проверьте результат

1. Запустите игру с деформируемой картой (`Game.mapDamage == true`).
2. Выполните пример в synced-гаджете. `changed` больше нуля; `Spring.GetGroundHeight(2048, 2048)` изменилась, `Spring.GetGroundOrigHeight` осталась прежней.
3. Проверьте, что юниты/транспорт на изменённой земле обновились, LOS/pathfinding перестроились (в `infolog.txt` нет ошибок).
4. Для возврата к оригиналу в точке используйте `Spring.RevertHeightMap(x, z, 1.0)` (третий аргумент — доля оригинала `0..1`, а не целевая высота).

## Когда деформация включена

`IMapDamage::InitMapDamage()` выбирает реализацию:

1. `mapInfo->map.notDeformable == true` → `CDummyMapDamage` (`Disabled() == true`).
2. `ModOptions.DisableMapDamage = 1` (`GAME\ModOptions\DisableMapDamage` в старт-скрипте) → `CDummyMapDamage`.
3. Иначе — `CBasicMapDamage`.

`Game.mapDamage` (`VERIFIED_SOURCE`) сообщает Lua, включена ли деформация. При `mapDamage->Disabled()` все Lua-функции деформации (`LevelHeightMap`, `AdjustHeightMap`, `RevertHeightMap`, `SetHeightMapFunc`, `LevelOriginalHeightMap`, ...) немедленно возвращаются, ничего не меняя. `UNSUPPORTED`: обходного пути отключить `notDeformable` в runtime нет — флаг выбирает `IMapDamage` при загрузке.

## Взрывы и кратеры

### Условия в `CGameHelper::Explosion`

Кратер создаётся только если:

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

Теги `WeaponDef`: `craterMult` (по умолчанию `1`, fallback `impulseFactor`), `craterBoost` (`0`), `craterAreaOfEffect` (fallback `areaOfEffect`, default `8.0`, `scaleValue(0.5)`). Описание тега: `craterAreaOfEffect` — диаметр зоны деформации; внутренняя половина — яма, внешняя — поднятый вал. `impulseOnly`/`impactOnly` отключает кратер. Статус `VERIFIED_SOURCE`.

### `CBasicMapDamage::Explosion`

- Ранние выходы: `!pos.IsInMap()`, `strength < 10.0f`, `radius < 8.0f`.
- `EXPLOSION_LIFETIME = 10` кадров: изменение применяется не мгновенно, а добавляется порциями `explDif` в течение 10 кадров, после чего вызывается `RecalcArea`.
- Форма кратера задаётся `craterTable[201]` — «полусрезанная шляпа сомбреро»: `c1*(1-r)*(0.5+0.5*c2)` с косинусами, где `r = 0..1`.
- Базовая сила: `baseStrength = -pow(strength, 0.6f) * 3.0f` (отрицательная — вниз). Для каждой клетки в радиусе берётся `relDist = min(1, dist2D/radius)`, `explDif = baseStrength * craterTable[idx] / sumRawHardness`, где `sumRawHardness` — свёртка 3×3 соседних ячеек typemap с весами 1-2-1/16 (`rawHardness[type] = mapHardness * terrainType.hardness`).
- Повторное углубление в том же направлении ослабляется делением на `|prevDif| / 10 + 1`.
- Клетки с юнитом/фичей, у которого `blockHeightChanges == true` (например, здания с `levelGround`), не деформируются; здания в радиусе приподнимаются/опускаются вместе с выровненной землёй под ними.
- При `explDif < -0.3 && strength > 200` трава удаляется в клетке (`grassDrawer->RemoveGrass`).
- Пул `explosionSquaresPool` фиксированного размера `4 * 1024 * 1024` float; очередь `explosionUpdateQueue` растёт, но чистится по завершении всех взрывов. Если одновременно активных кратеров слишком много, кольцевой буфер перезаписывает старые данные (`PARTIAL`/ограничение).

## Пересчёт после изменения высот

`CBasicMapDamage::RecalcArea(x1,x2,y1,y2)`:

1. Если `!readMap->GetHeightMapUpdated()` (не было реальных изменений) — выход.
2. `readMap->UpdateHeightMapSynced(updRect)` — обновляет `centerHeightMap`, мипы, нормали, `slopeMap`, генерирует synced/unsynced digest-обновления.
3. `featureHandler.TerrainChanged` — фичи на изменённой земле переставляются/обновляются.
4. `smoothGround.MapChanged` — планирует обновление `SmoothHeightMesh`.
5. `losHandler->UpdateHeightMapSynced` — пересчёт видимости (LOS).
6. `pathManager->TerrainChange(..., TERRAINCHANGE_DAMAGE_RECALCULATION)` — уведомление pathfinding (QTPFS/HAPFS обновляют стоимость/кэш путей).

Статус `VERIFIED_SOURCE`.

## Штатная терраформация строителями

- Если у здания `levelGround = true` (по умолчанию) и деформация разрешена, при постройке (`CBuilder::StartBuild`) земля под футпринтом выравнивается под `buildee->pos.y` со сглаживанием границ (`SmoothBorders`, радиус `TERRA_SMOOTHING_RADIUS`), постепенно по `terraformSpeed` юнита (`workerTime`/`terraformSpeed` в `UnitDef`).
- Стоимость выравнивания считается по разнице высот и расстоянию до оригинального рельефа (`CalculateBuildTerraformCost`).
- `CMD_RESTORE`/`canRestore` возвращает землю к `originalHeightMap` (`Terraform_Restore`) со сглаживанием.
- Событие Lua `TerraformComplete(unit, build)` вызывается по завершении; если вернуть `true`, строитель прекращает постройку.

## Lua API деформации

Все перечисленные функции — **synced** (`Spring.*` в `LuaSyncedCtrl`); координаты X/Z в мировых эльмах, квантуются по `SQUARE_SIZE = 8` и клампятся; форма вызова — либо точка `(x, z, value)`, либо прямоугольник `(x1, z1, x2, z2, value)`.

| Функция | Действие |
|---|---|
| `Spring.LevelHeightMap(x, z, h)` / `(x1,z1,x2,z2,h)` | Установить абсолютную высоту в области; `RecalcArea` |
| `Spring.AdjustHeightMap(...)` | Прибавить высоту; `RecalcArea` |
| `Spring.RevertHeightMap(x, z, origFactor)` / `(x1,z1,x2,z2,origFactor)` | Смешивает `original * factor + current * (1-factor)`; `factor == 1` полностью возвращает оригинал. **Несмотря на `@param height` в комментарии, третий/пятый аргумент — это доля оригинала** (`VERIFIED_SOURCE` (код) / `PARTIAL` (doc-комментарий)) |
| `Spring.SetHeightMapFunc(func, ...)` | Батч-режим: внутри `func` можно вызывать `Spring.SetHeightMap(x,z,h[,t])` и `Spring.AddHeightMap(x,z,h)`; после вызова один `RecalcArea` по bounding box изменённых клеток. Возвращает суммарное `abs(heightDiff)`. Рекурсия запрещена; при `Disabled` — no-op |
| `Spring.SetHeightMap(x,z,h[,t])` | Только внутри `SetHeightMapFunc`; без `t` — установить `h`, с `t` — `old + (h-old)*t` (terraform-коэффициент); возвращает `heightDiff`; вне диапазона возвращает 0 без ошибки |
| `Spring.AddHeightMap(x,z,h)` | Только внутри `SetHeightMapFunc`; возвращает новую высоту |
| `Spring.LevelOriginalHeightMap`, `AdjustOriginalHeightMap`, `RevertOriginalHeightMap`, `SetOriginalHeightMapFunc` / `SetOriginalHeightMap` / `AddOriginalHeightMap` | Редактирование `originalHeightMap` (кэш «оригинала» для сброса/восстановления; не меняет текущий рельеф). `RevertOriginalHeightMap` смешивает `mapFileHeightMap` и `originalHeightMap` |
| `Spring.LevelSmoothMesh`, `AdjustSmoothMesh`, `RevertSmoothMesh`, `SetSmoothMeshFunc` / `SetSmoothMesh` / `AddSmoothMesh`, `RebuildSmoothMesh` | Прямое редактирование сглаженной сетки (координаты в её разрешении) и её пересборка |
| `Spring.SetMapSquareTerrainType(x,z,newType)` | Меняет terrain type клетки (half-res) и уведомляет pathfinder (`TERRAINCHANGE_SQUARE_TYPEMAP_INDEX`) |
| `Spring.SetTerrainTypeData(typeIndex, tank, kbot, hover, ship, hardness, receiveTracks, name)` | Меняет параметры типа; при изменении скоростей перепатчивает все клетки этого типа (медленно); hardness без repath |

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

Статус примера `PARTIAL` (иллюстрация API).

## Пересчёт `SmoothHeightMesh` и LOS

- `RecalcArea` вызывает `smoothGround.MapChanged(x1,y1,x2,y2)`; очередь повреждений и сглаживание выполняются в `SmoothHeightMesh::UpdateSmoothMesh()` (вызывается каждый кадр из `CGame::SimFrame`).
- `LosHandler` получает обновлённые высоты и обновляет LOS-карты, чтобы видимость учитывала новые препятствия.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `LevelHeightMap`/`AdjustHeightMap`/`SetHeightMapFunc` ничего не делают и возвращают 0 | `Game.mapDamage == false` (`notDeformable` или `DisableMapDamage=1`) | Проверьте `mapinfo.notDeformable` и `[GAME\ModOptions] DisableMapDamage`; включите деформацию на этапе загрузки |
| `SetHeightMap`/`AddHeightMap` вне `SetHeightMapFunc` не работают | Это вспомогательные функции только для батч-колбэка | Оберните в `Spring.SetHeightMapFunc(function() ... end)` |
| `RevertHeightMap(x, z, 100)` не поднимает/не возвращает высоту | Третий аргумент — доля оригинала `0..1`, а не высота | Используйте `1.0` для полного возврата к оригиналу; `0.5` — смешивание |
| Кратер не появляется | `impactOnly`, `damageGround = false`, `craterMult = 0`, `craterAOE <= altitude`, `strength < 10`, `radius < 8` или карта недеформируемая | Проверьте теги оружия и `Game.mapDamage`; поднимите `craterMult`/`craterAreaOfEffect` |
| После взрыва рельеф меняется рывками/с задержкой | `CBasicMapDamage::Explosion` применяет изменение 10 кадров (`EXPLOSION_LIFETIME`) | Это штатное поведение; для мгновенного изменения используйте Lua API |
| Авиация/видимость не сразу учитывают новый рельеф | `SmoothHeightMesh`/LOS обновляются отложенно/порционно | Вызовите `Spring.RebuildSmoothMesh()`; LOS/pathfinding обновляются через `RecalcArea`/`TerrainChange` |
| Частые вызовы `RecalcArea` на большой площади дают лаги | Каждый пересчёт обновляет нормали, LOS и уведомляет pathfinder | Батчите изменения (`SetHeightMapFunc`), уменьшайте площадь/частоту |
| Здание «проваливается»/не выравнивает землю | `blockHeightChanges`/`notDeformable` или нет `levelGround`/`terraformSpeed` | Проверьте `levelGround` у здания и `blockHeightChanges` у других объектов |
| Высота NaN или огромная — физика ломается | Нет проверки диапазона высот | Валидируйте значения в Lua; движок не ограничивает `float` |

## Ограничения и подводные камни

- **Нет ограничения по высоте**: `SetHeightMap`/`LevelHeightMap` могут задать любую `float` высоту (включая огромные значения и NaN не проверяются) — следите за физикой и рендером. `CReadMap::SetHeightValue` просто записывает значение и выставляет `hmUpdated`. Статус `VERIFIED_SOURCE`.
- **Края карты**: `ParseParams` клампит координаты в `0..mapx`/`0..mapy`; крайние вершины угловой сетки `mapx`/`mapy` валидны.
- **Один проход на кадр**: кратеры применяются 10 кадров, большие батчи Lua сразу вызывают тяжёлый `RecalcArea` (LOS, pathing, нормали) — на больших картах и частых вызовах это дорого. `VERIFIED_SOURCE`.
- **`RevertHeightMap` не восстанавливает высоту «в секунду»**: третий/пятый аргумент — коэффициент смешивания с оригиналом, а не целевая высота (см. таблицу). `PARTIAL` из-за расхождения с doc-комментарием.
- **`notDeformable`/`DisableMapDamage`** полностью отключают и взрывные кратеры, и Lua-деформацию, и терраформацию строителей; `Game.mapDamage = false`.
- **Сохранение игры**: `CReadMap::Serialize` сериализует отличия heightmap через XOR (`mapFileHeightMap ^ originalHeightMap` и `originalHeightMap ^ cornerHeightMap`) и typemap через XOR, поэтому деформации сохраняются в демо/сейвах компактно. `VERIFIED_SOURCE`.
- **Производительность**: деформация инвалидирует pathfinding-узлы; при частой деформации дорогих карт возможны просадки (см. [pathfinding/performance.md](../pathfinding/performance.md)).

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Файлы:** `rts/Map/BasicMapDamage.cpp/.h`, `MapDamage.cpp`, `NoMapDamage.h`, `rts/Game/GameHelper.cpp`, `rts/Lua/LuaSyncedCtrl.cpp`, `rts/Sim/Units/UnitTypes/Builder.cpp`.

    **Выбор реализации:** `InitMapDamage` → `CDummyMapDamage` при `notDeformable` или `ModOptions.DisableMapDamage=1`, иначе `CBasicMapDamage`. `CBasicMapDamage::Explosion`: ранние выходы, `EXPLOSION_LIFETIME = 10`, `craterTable[201]`, `baseStrength = -pow(strength, 0.6f) * 3.0f`, `explDif = baseStrength * craterTable[idx] / sumRawHardness`, ослабление повторов `|prevDif|/10 + 1`, `blockHeightChanges`, удаление травы при `explDif < -0.3 && strength > 200`, кольцевой пул `4*1024*1024` float. `CGameHelper::Explosion`: условия и формулы `craterDepth`/`damageDepth`/`craterStrength`/`craterRadius` (`GameHelper.cpp#L303-L318`).

    **`RecalcArea` (`BasicMapDamage.cpp#L228-L253`):** проверка `GetHeightMapUpdated`, `UpdateHeightMapSynced`, `featureHandler.TerrainChanged`, `smoothGround.MapChanged`, `losHandler->UpdateHeightMapSynced`, `pathManager->TerrainChange(..., TERRAINCHANGE_DAMAGE_RECALCULATION)`.

    **Терраформация (`Builder.cpp#L146-L266`, `#L846-L913`):** `levelGround`, `SmoothBorders` (`TERRA_SMOOTHING_RADIUS`), `terraformSpeed`/`workerTime`, `CalculateBuildTerraformCost`, `Terraform_Restore`, `TerraformComplete` (`LuaHandleSynced.cpp#L1419-L1428`).

    **Lua API (`LuaSyncedCtrl.cpp#L6304-L7263`):** `ParseParams` (кламп/квантование по `SQUARE_SIZE`), `LevelHeightMap`, `AdjustHeightMap`, `RevertHeightMap` (смешивание `orig*factor + cur*(1-factor)`), `SetHeightMapFunc` (`inHeightMap`, запрет рекурсии, один `RecalcArea`), `SetHeightMap`/`AddHeightMap`, `*OriginalHeightMap*`, `*SmoothMesh*`, `SetMapSquareTerrainType`, `SetTerrainTypeData`. `CReadMap::Serialize` — XOR-дельты высот и typemap (`ReadMap.cpp#L185-L259`).

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [MapDamage.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapDamage.cpp#L18-L32), [NoMapDamage.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/NoMapDamage.h#L10-L21), [BasicMapDamage.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.h#L64-L66), [BasicMapDamage.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L21-L310) — `IMapDamage` и кратеры.
    - [GameHelper.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L303-L318), [WeaponDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L67-L97) — условия и теги кратера.
    - [Builder.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L146-L266), [Builder.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L846-L913) — терраформация.
    - [LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6304-L7263) — Lua API деформации.
    - [LuaConstGame.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L83-L85), [GameSetup.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L636-L639) — `Game.mapDamage`/`DisableMapDamage`.
    - [ReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L185-L259), [ReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L519-L563) — XOR-сериализация и `UpdateHeightMapSynced`.
    - [Game.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1827), [ReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L784-L800) — обновление `SmoothHeightMesh` и LOS.

    Статус: условия, формулы и API — `VERIFIED_SOURCE`; примеры — `PARTIAL`.

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Lua/LuaHandleSynced.cpp#L1419-L1428`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1419-L1428)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L6304-L6347`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6304-L6347)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L6335-C6340`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6335-C6340)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L6356-L6392`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6356-L6392)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L6375-L6392`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6375-L6392)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L6395-L6434`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6395-L6434)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L6436-L6490`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6436-L6490)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L6493-L6653`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6493-L6653)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L6501-L6535`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6501-L6535)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L6551-L6594`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6551-L6594)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L6616-C6649`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6616-C6649)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L6647-L6652`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6647-L6652)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L6661-L6924`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6661-L6924)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L6938-L7179`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6938-L7179)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L7189-L7217`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7189-L7217)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L7219-L7263`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7219-L7263)
    - [`rts/Map/BasicMapDamage.cpp#L114-L163`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L114-L163)
    - [`rts/Map/BasicMapDamage.cpp#L120-L128`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L120-L128)
    - [`rts/Map/BasicMapDamage.cpp#L157-L166`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L157-L166)
    - [`rts/Map/BasicMapDamage.cpp#L168-L169`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L168-L169)
    - [`rts/Map/BasicMapDamage.cpp#L179-L225`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L179-L225)
    - [`rts/Map/BasicMapDamage.cpp#L21-L33`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L21-L33)
    - [`rts/Map/BasicMapDamage.cpp#L228-L253`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L228-L253)
    - [`rts/Map/BasicMapDamage.cpp#L242-L248`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L242-L248)
    - [`rts/Map/BasicMapDamage.cpp#L245-L248`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L245-L248)
    - [`rts/Map/BasicMapDamage.cpp#L256-L310`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L256-L310)
    - [`rts/Map/BasicMapDamage.cpp#L299-L310`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L299-L310)
    - [`rts/Map/BasicMapDamage.cpp#L35-L69`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L35-L69)
    - [`rts/Map/BasicMapDamage.cpp#L51-L59`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L51-L59)
    - [`rts/Map/BasicMapDamage.cpp#L88-L95`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L88-L95)
    - [`rts/Map/ReadMap.h#L318-L334`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.h#L318-L334)
    - [`rts/Sim/Units/Unit.cpp#L212`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L212)
    - [`rts/Sim/Units/UnitDef.cpp#L395`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L395)
    - [`rts/Sim/Units/UnitTypes/Builder.cpp#L146-L238`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L146-L238)
    - [`rts/Sim/Units/UnitTypes/Builder.cpp#L230-L236`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L230-L236)
    - [`rts/Sim/Units/UnitTypes/Builder.cpp#L240-L266`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L240-L266)
    - [`rts/Sim/Units/UnitTypes/Builder.cpp#L846-L873`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L846-L873)
    - [`rts/Sim/Units/UnitTypes/Builder.cpp#L889-L913`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L889-L913)
    - [`rts/Sim/Weapons/WeaponDef.cpp#L67-L73`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L67-L73)
    - [`rts/Sim/Weapons/WeaponDef.cpp#L92-L97`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L92-L97)

## Связанные материалы

- [index.md](index.md) — обзор карт.
- [heightmap-terrain.md](heightmap-terrain.md) — heightmap, `CGround`, `SmoothHeightMesh`.
- [terrain/index.md](../terrain/index.md) — учебный обзор рельефа.
- [performance.md](performance.md) — стоимость деформации и больших карт.
- [pathfinding/performance.md](../pathfinding/performance.md) — влияние `TerrainChange` на поиск пути.

## Следующий шаг

[Вернуться к разделу «Карты» →](index.md)
