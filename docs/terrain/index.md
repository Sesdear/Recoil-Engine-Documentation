# Рельеф (terrain)

Высота, проходимость и распределение ресурсов — разные данные. Когда юнит не может попасть в точку, начните с высоты и класса движения; когда не добывается металл, проверьте карту металла.

В этом разделе объясняется, как устроен рельеф Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): heightmap, высоты и уклоны, вода, деформация взрывами и из Lua. Вы попробуете прочитать и изменить высоту рельефа в тестовой игре, проверите результат и узнаете, какие ограничения важно учитывать.

## Что это такое

**Рельеф** — это поверхность земли, заданная одной **heightmap-сеткой**: массивом высот в вершинах с шагом `SQUARE_SIZE = 8` эльмов. Каждая клетка 8×8 эльмов делится на два треугольника диагональю TL→BR, внутри которых высота интерполируется линейно (`CGround::GetHeightReal`). Сетка `mapx × mapy` клеток имеет `(mapx+1) × (mapy+1)` вершин.

**Вода** — одна горизонтальная плоскость на `y = 0` эльмов. Всё, что ниже 0, находится под водой; локальных водоёмов с разными уровнями нет.

**Деформация** — изменение высот heightmap взрывами (кратеры) или скриптами/строителями (`Spring.LevelHeightMap`, `AdjustHeightMap`, `SetHeightMapFunc`, терраформация). После изменения пересчитываются нормали, уклоны, видимость (LOS) и pathfinding.

Основные материалы по рельефу находятся в [docs/maps](../maps/index.md); здесь — карта понятий и практический вход.

## Зачем это нужно

Рельеф влияет почти на все подсистемы RTS:

- **Движение** — уклон и глубина воды меняют скорость наземных юнитов и определяют проходимость (`CMoveMath::GetPosSpeedMod`).
- **Бой** — снаряды и трассы сталкиваются с heightmap; взрывы оставляют кратеры, если карта деформируемая.
- **Строительство** — здание с `levelGround` выравнивает землю под собой; `CMD.RESTORE` возвращает исходный рельеф.
- **Видимость и монументы** — высоты влияют на LOS, обзор и посадку авиации (`SmoothHeightMesh`).

## Как это работает

| Тема | Где описано | Ключевой исходник |
|---|---|---|
| Heightmap, `CGround`, `SmoothHeightMesh`, slope/water depth | [heightmap-terrain.md](../maps/heightmap-terrain.md) | `rts/Map/Ground.*`, `SmoothHeightMesh.cpp` |
| Деформация рельефа (кратеры, Lua, терраформация) | [terrain-deformation.md](../maps/terrain-deformation.md) | `BasicMapDamage.cpp`, `LuaSyncedCtrl.cpp` |
| Текстуры поверхности, info-map'ы, вода, свет | [texture-maps-water-lighting.md](../maps/texture-maps-water-lighting.md) | `SMFReadMap.cpp`, `MapInfo.cpp` |
| Формат SMF/SMT | [smf-format.md](../maps/smf-format.md) | `SMFFormat.h`, `SMFMapFile.cpp` |
| `mapinfo.lua` | [mapinfo.md](../maps/mapinfo.md) | `MapInfo.cpp` |
| Фичи, старт-позиции, старт-боксы | [features-start-positions.md](../maps/features-start-positions.md) | `FeatureHandler.cpp`, `MapParser.cpp` |
| Границы/лимиты | [terrain-boundaries.md](../maps/terrain-boundaries.md) | `ReadMap.cpp`, `GlobalConstants.h` |
| Нестандартный рельеф (тоннели, мосты и т.п.) | [custom-terrain.md](../maps/custom-terrain.md) | `Ground.h`, `MoveMath.cpp` |
| Производительность | [performance.md](../maps/performance.md) | `ReadMap.cpp`, `QTPFS/PathManager.cpp` |

Последовательность изменения рельефа:

1. `mapinfo.lua` задаёт `notDeformable` (или modoption `DisableMapDamage=1`). Если деформация отключена, создаётся `CDummyMapDamage`, и все функции деформации ничего не делают.
2. `CReadMap` хранит `mapFileHeightMap` (исходный SMF), `originalHeightMap` (оригинал для отмены) и рабочие `cornerHeightMapSynced/Unsynced`.
3. `CBasicMapDamage::Explosion` (кратер) или Lua-функции меняют высоты.
4. `RecalcArea` вызывает `UpdateHeightMapSynced` (пересчёт `centerHeightMap`, нормалей, `slopeMap`, мипов), `featureHandler.TerrainChanged`, `smoothGround.MapChanged`, обновление LOS и `pathManager->TerrainChange`.

```mermaid
flowchart LR
    A[Взрыв / Lua SetHeightMap] --> B[cornerHeightMapSynced]
    B --> C[RecalcArea]
    C --> D[UpdateHeightMapSynced: center/max/normals/slope]
    C --> E[SmoothHeightMesh]
    C --> F[LOS update]
    C --> G[pathManager.TerrainChange]
```

### Ключевые факты (`VERIFIED_SOURCE`)

- Рельеф — одна heightmap-сетка с шагом 8 эльмов; клетка делится на 2 треугольника диагональю TL→BR.
- Вода — плоскость на `y = 0`; локальных уровней воды нет.
- Проходимость и скорость наземных юнитов зависят от slope, глубины, типа местности и `MoveDef`.
- `notDeformable` или `ModOptions.DisableMapDamage=1` полностью отключают деформацию; `Game.mapDamage` отражает это.
- Тоннели, пещеры и проходимые мосты нативно не поддерживаются — см. [custom-terrain.md](../maps/custom-terrain.md).

## Практическая реализация

### Шаг 1. Прочитайте рельеф в игре

Запустите любую карту, откройте Lua-консоль или отладочный виджет и выполните:

```lua
local x, z = 1024, 1024
local h = Spring.GetGroundHeight(x, z)
local orig = Spring.GetGroundOrigHeight(x, z)
local nx, ny, nz, slope = Spring.GetGroundNormal(x, z)
Spring.Echo(("height=%.2f orig=%.2f normal=(%.2f, %.2f, %.2f) slope=%.2f mapDamage=%s")
    :format(h, orig, nx, ny, nz, slope, tostring(Game.mapDamage)))
```

`Spring.GetGroundHeight` возвращает текущую высоту (для воды — отрицательную глубину дна), `GetGroundOrigHeight` — высоту из оригинала карты, `GetGroundNormal` — нормаль и уклон (`4` значения; третий аргумент `smoothed` по умолчанию `false` вызывает `GetSmoothNormal`, а `true` — `GetNormal` (нормаль клетки); название неочевидно, проверяйте результат). `Game.mapDamage` показывает, разрешена ли деформация.

### Шаг 2. Измените высоту через Lua

В synced-гаджете (или в тестовом synced-скрипте) поднимите плато вокруг точки. Функция `Spring.SetHeightMapFunc` выполняет переданный колбэк в пакетном режиме и после него один раз пересчитывает затронутую область — это эффективнее, чем вызывать `LevelHeightMap`/`AdjustHeightMap` по одной клетке.

```lua
-- LuaRules/Gadgets/raise_plateau.lua (иллюстрация, PARTIAL)
local function raisePlateau(cx, cz, half, target)
    local changed = Spring.SetHeightMapFunc(function()
        local step = Game.squareSize
        for z = cz - half, cz + half, step do
            for x = cx - half, cx + half, step do
                local cur = Spring.GetGroundHeight(x, z)
                local dist = math.sqrt((x - cx)^2 + (z - cz)^2)
                local falloff = 1.0 - math.min(1.0, dist / half)
                local newH = cur + (target - cur) * falloff
                Spring.SetHeightMap(x, z, newH) -- h — абсолютная высота
            end
        end
    end)
    Spring.Echo("Суммарное изменение высоты:", changed)
end

function gadget:Initialize()
    raisePlateau(1024, 1024, 200, 180)
end

return gadget
```

Внутри `SetHeightMapFunc` работают `Spring.SetHeightMap(x, z, h)` (абсолютная высота) и `Spring.AddHeightMap(x, z, delta)`; вне колбэка они возвращают 0/ошибку. Если нужно смешать с оригиналом, используйте `Spring.RevertHeightMap(x, z, origFactor)` — третий аргумент задаёт долю оригинала (0..1), а не целевую высоту.

### Шаг 3. Проверьте результат

Запустите игру, проверьте `Game.mapDamage == true`, затем повторите чтение высоты в центре плато и рядом с ним:

- в центре `Spring.GetGroundHeight(1024, 1024)` должно вырасти до ~180;
- `Spring.GetGroundOrigHeight(1024, 1024)` останется прежней (оригинал карты не меняется);
- `Spring.GetGroundNormal` в зоне плавного перехода изменится;
- в `infolog.txt` не должно быть ошибок.

Для проверки через виджет выведите высоту по сетке:

```lua
for dx = -200, 200, 100 do
    local h = Spring.GetGroundHeight(1024 + dx, 1024)
    Spring.Echo(("x=%d h=%.1f"):format(1024 + dx, h))
end
```

## Пример кода

Готовый пример пакетной деформации из [terrain-deformation.md](../maps/terrain-deformation.md#пример-пакетной-деформации) поднимает плато с радиальным затуханием; выше показан его вариант с более понятным расчётом `falloff`. Для проверки отката к оригиналу:

```lua
-- Вернуть исходный рельеф в точке (PARTIAL, иллюстрация API)
local x, z = 1024, 1024
Spring.RevertHeightMap(x, z, 1.0) -- 1.0 = полностью оригинал, 0.0 = текущая высота
Spring.Echo("after revert:", Spring.GetGroundHeight(x, z), Spring.GetGroundOrigHeight(x, z))
```

`Spring.RevertHeightMap` смешивает `originalHeightMap` и текущую высоту по формуле `orig*factor + current*(1-factor)`; для прямоугольника есть перегрузка `(x1,z1,x2,z2,origFactor)`.

## Описание параметров

| Параметр | Где | Тип | По умолчанию | Назначение | Пример |
|---|---|---|---|---|---|
| `notDeformable` | `mapinfo.lua` | bool | `false` | Полностью отключает деформацию и кратеры | `notDeformable = true` |
| `ModOptions.DisableMapDamage` | старт-скрипт | int/bool | `0` | Отключает деформацию для конкретной игры | `[GAME\ModOptions] DisableMapDamage=1` |
| `mapHardness` | `mapinfo.lua` | number | `100.0` | Базовая жёсткость грунта | `mapHardness = 100` |
| `terrainTypes[i].hardness` | `mapinfo.lua` | number | `1.0` | Множитель жёсткости типа местности | `hardness = 0.5` |
| `Spring.GetGroundHeight(x,z)` | Lua synced read | number | — | Текущая высота (м) в мировых эльмах | `local h = Spring.GetGroundHeight(x, z)` |
| `Spring.GetGroundOrigHeight(x,z)` | Lua synced read | number | — | Исходная высота карты | `Spring.GetGroundOrigHeight(x, z)` |
| `Spring.GetGroundNormal(x,z[,smoothed])` | Lua synced read | 4 numbers | `smoothed=false` | Нормаль (`nx,ny,nz`) и уклон; `false` → `GetSmoothNormal`, `true` → `GetNormal` (нормаль клетки) | `local nx,ny,nz,slope = Spring.GetGroundNormal(x,z)` |
| `Spring.LevelHeightMap(...)` | Lua synced ctrl | number | — | Установить абсолютную высоту в точке/прямоугольнике | `Spring.LevelHeightMap(x, z, 120)` |
| `Spring.AdjustHeightMap(...)` | Lua synced ctrl | number | — | Прибавить высоту к текущей | `Spring.AdjustHeightMap(x, z, -10)` |
| `Spring.RevertHeightMap(...)` | Lua synced ctrl | number | — | Смешать с оригиналом (доля оригинала) | `Spring.RevertHeightMap(x, z, 1.0)` |
| `Spring.SetHeightMapFunc(fn, ...)` | Lua synced ctrl | number | — | Пакетное изменение с одним `RecalcArea` | `Spring.SetHeightMapFunc(function() ... end)` |
| `Spring.RebuildSmoothMesh()` | Lua synced ctrl | — | — | Немедленно пересобрать `SmoothHeightMesh` | `Spring.RebuildSmoothMesh()` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `LevelHeightMap`/`AdjustHeightMap` возвращают 0, рельеф не меняется | `Game.mapDamage == false` (`notDeformable=true` или `DisableMapDamage=1`) | Проверьте `Game.mapDamage` и `mapinfo.notDeformable`; уберите запрет |
| `SetHeightMap`/`AddHeightMap` вне `SetHeightMapFunc` не работают | Эти функции разрешены только внутри колбэка `SetHeightMapFunc` | Оберните вызовы в `Spring.SetHeightMapFunc(function() ... end)` |
| `RevertHeightMap(x,z, expectedHeight)` не даёт нужную высоту | Третий аргумент — доля оригинала (0..1), а не целевая высота | Передавайте `1.0` для полного возврата к оригиналу; для относительного смешивания — `0..1` |
| Трава/видимость/пути не обновились сразу | `SmoothHeightMesh` обновляется отложенно; LOS/pathfinding пересчитываются через `RecalcArea` | Для сглаженной сетки вызовите `Spring.RebuildSmoothMesh()`; LOS/pathfinding обновляются асинхронно/порционно |
| Авиация пролетает сквозь холм или садится странно | Авиация использует `SmoothHeightMesh` (`useSmoothMesh`), а не точную heightmap | Учитывайте сглаженную высоту (`Spring.GetSmoothMeshHeight`) и `RebuildSmoothMesh` |
| Частые вызовы деформации вызывают лаги | Каждый `RecalcArea` пересчитывает LOS, нормали и уведомляет pathfinder | Батчите изменения в `SetHeightMapFunc`, уменьшайте площадь/частоту |
| Высота задана NaN/огромным числом — физика ломается | `SetHeightMap`/`LevelHeightMap` не проверяют диапазон `float` | Валидируйте значения в Lua до вызова; нет встроенного ограничения высоты |
| Локальный водоём/тоннель не получается | Вода — плоскость `y=0`, рельеф — одна поверхность | См. [custom-terrain.md](../maps/custom-terrain.md); нужны Lua-имитации или патч C++ |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Представление высот.** `cornerHeightMapSynced/Unsynced` — `(mapx+1)*(mapy+1)` float; `mapFileHeightMap`, `originalHeightMap` — исходники. Производные: `centerHeightMap` (среднее 4 углов), `maxHeightMap` (максимум 4 углов), `faceNormalsSynced/Unsynced` (2 нормали на клетку), `centerNormalsSynced/Unsynced`, `centerNormals2D`, `slopeMap` (`(mapx/2)*(mapy/2)`), `mipCenterHeightMaps` (6 доп. мипов, всего 7). `CReadMap::UpdateHeightMapSynced` пересчитывает их после деформации.

    **`CGround`:** `GetHeightReal(x,z,synced)` интерполирует по треугольникам heightmap, вне карты клампит координаты; `GetHeightAboveWater` = `max(0, height - 0)`; `GetWaterPlaneLevel`/`GetWaterLevel` всегда `0.0f`; `LineGroundCol` — пересечение луча с треугольниками (`-1` — нет попадания, `0` — старт под землёй); `LineGroundWaterCol` — минимум из земли и плоскости воды.

    **`SmoothHeightMesh`:** сглаженная сетка пониженного разрешения (делитель `2` → шаг 16 эльмов, радиус сглаживания `40`); хранит `origMesh`, `mesh`, `maximaMesh`; `GetHeight` — билинейная интерполяция, `GetHeightSmooth` — бикубическая C1. Обновление отложенное (`SMOOTH_MESH_UPDATE_DELAY = GAME_SPEED` кадров, очередь повреждений в `UpdateSmoothMesh()` каждый кадр); `Spring.RebuildSmoothMesh()` вызывает `MakeSmoothMesh()` немедленно.

    **Деформация.** `IMapDamage::InitMapDamage()` выбирает `CDummyMapDamage` при `notDeformable`/`DisableMapDamage=1`, иначе `CBasicMapDamage`. Кратер в `CGameHelper::Explosion` создаётся при `!impactOnly && damageGround && !Disabled() && craterAOE > altitude && craterMult > 0`; формулы: `craterDepth = damageDefault * (1 - altitude/craterAOE)`, `damageDepth = min(craterAOE*10, craterDepth)`, `craterStrength = (damageDepth + craterBoost) * craterMult`, `craterRadius = craterAOE - altitude`. `CBasicMapDamage::Explosion` выходит при `!pos.IsInMap()`, `strength < 10`, `radius < 8`; изменение применяется порциями за `EXPLOSION_LIFETIME = 10` кадров через `craterTable[201]` («сомбреро»), базовая сила `-pow(strength, 0.6) * 3`, каждый пиксель делится на `sumRawHardness` (свёртка 3×3 по typemap с весами 1-2-1/16), повторное углубление ослабляется делением на `|prevDif|/10 + 1`; клетки с `blockHeightChanges` не деформируются, здания рядом приподнимаются/опускаются. Пул `explosionSquaresPool` — `4*1024*1024` float (кольцевой буфер).

    **`RecalcArea`:** если высоты менялись (`GetHeightMapUpdated`), вызывает `UpdateHeightMapSynced(updRect)`, `featureHandler.TerrainChanged`, `smoothGround.MapChanged`, `losHandler->UpdateHeightMapSynced` и `pathManager->TerrainChange(..., TERRAINCHANGE_DAMAGE_RECALCULATION)`.

    **Терраформация строителями:** здание с `levelGround = true` (по умолчанию) при постройке выравнивает землю под футпринтом (`SmoothBorders`, радиус `TERRA_SMOOTHING_RADIUS`) постепенно по `terraformSpeed`/`workerTime`; `CMD_RESTORE`/`canRestore` возвращает `originalHeightMap` через `Terraform_Restore`. Call-in `TerraformComplete(unit, build)` может вернуть `true`, чтобы прекратить постройку.

    **Lua API деформации:** координаты X/Z в мировых эльмах, квантуются по `SQUARE_SIZE = 8` и клампятся; перегрузки «точка `(x,z,value)`» и «прямоугольник `(x1,z1,x2,z2,value)`». `SetHeightMapFunc` запрещает рекурсию, возвращает суммарный `abs(heightDiff)` и сам вызывает `RecalcArea` по bounding box. `LevelOriginalHeightMap`/`AdjustOriginalHeightMap`/`RevertOriginalHeightMap`/`SetOriginalHeightMapFunc` редактируют `originalHeightMap` (кэш оригинала, не текущий рельеф). `SetMapSquareTerrainType` меняет тип half-res клетки с уведомлением `TERRAINCHANGE_SQUARE_TYPEMAP_INDEX`; `SetTerrainTypeData` меняет параметры типа и при изменении скоростей перепатчивает все клетки типа.

    **Ограничения:** высоты не ограничиваются (NaN/огромные значения возможны); сериализация карты хранит XOR-дельты `mapFileHeightMap ^ originalHeightMap` и `originalHeightMap ^ cornerHeightMap` + typemap; `notDeformable` нельзя включить/выключить в runtime; деформация инвалидирует узлы pathfinding.

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [Ground.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.h#L10-L65), [Ground.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L18-L553) — `CGround`.
    - [ReadMap.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.h#L206-L280), [ReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L305-L781) — heightmap, производные карты, `UpdateHeightMapSynced`.
    - [SmoothHeightMesh.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SmoothHeightMesh.h#L15-L91), [SmoothHeightMesh.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SmoothHeightMesh.cpp#L38-L497) — сглаженная сетка.
    - [MapDamage.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapDamage.cpp#L18-L32), [BasicMapDamage.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L21-L310), [NoMapDamage.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/NoMapDamage.h#L10-L21) — деформация и кратеры.
    - [GameHelper.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L303-L354) — условия создания кратера.
    - [LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6304-L7263) — Lua API высот, типов местности и сглаженной сетки.
    - [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7850-L8143) — `GetGroundHeight`, `GetGroundNormal`, `GetGroundExtremes`, `GetSmoothMeshHeight`.
    - [LuaConstGame.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L83-L99) — `Game.mapDamage`, `Game.mapSizeX/Z`, `Game.squareSize`.
    - [MoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L81-L142), [GroundMoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/GroundMoveMath.cpp#L12-L53) — влияние рельефа на движение.

    Статус: факты о рельефе и API — `VERIFIED_SOURCE`; примеры деформации — `PARTIAL` (иллюстрация API, не запускались в движке в рамках документации).

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Lua/LuaConstGame.cpp#L83-L85`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L83-L85)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L6349-L7263`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6349-L7263)
    - [`rts/Map/BasicMapDamage.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp)
    - [`rts/Map/Ground.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp)
    - [`rts/Map/Ground.cpp#L18-L71`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L18-L71)
    - [`rts/Map/Ground.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.h)
    - [`rts/Map/Ground.h#L23-L38`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.h#L23-L38)
    - [`rts/Map/MapInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp)
    - [`rts/Map/MapParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapParser.cpp)
    - [`rts/Map/ReadMap.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp)
    - [`rts/Map/SMF/SMFFormat.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFFormat.h)
    - [`rts/Map/SMF/SMFMapFile.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp)
    - [`rts/Map/SMF/SMFReadMap.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp)
    - [`rts/Sim/Features/FeatureHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp)
    - [`rts/Sim/Misc/GlobalConstants.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h)
    - [`rts/Sim/Misc/GlobalConstants.h#L19-L24`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L19-L24)
    - [`rts/Sim/Misc/SmoothHeightMesh.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SmoothHeightMesh.cpp)
    - [`rts/Sim/MoveTypes/MoveMath/MoveMath.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp)
    - [`rts/Sim/Path/QTPFS/PathManager.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp)

## Связанные материалы

- [maps/heightmap-terrain.md](../maps/heightmap-terrain.md) — подробное устройство heightmap, `CGround`, `SmoothHeightMesh`, типы местности.
- [maps/terrain-deformation.md](../maps/terrain-deformation.md) — кратеры, `CMapDamage`, Lua API, терраформация и ограничения.
- [maps/custom-terrain.md](../maps/custom-terrain.md) — что нативно невозможно (тоннели, мосты, локальные водоёмы).
- [maps/performance.md](../maps/performance.md) — стоимость деформации и больших карт.
- [collision/index.md](../collision/index.md) — коллизии снарядов с рельефом.
- [pathfinding/index.md](../pathfinding/index.md) — перестройка путей после изменения рельефа.

## Следующий шаг

[Перейти к разделу «Экономика» →](../economy/index.md)

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Карты](../maps/index.md){ .md-button }

[Далее: Экономика →](../economy/index.md){ .md-button .md-button--primary .lesson-next }

</div>
