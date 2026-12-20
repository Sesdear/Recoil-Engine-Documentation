# Heightmap и рельеф

Страница объясняет, как устроен рельеф карты в Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): сетка высот, производные карты, `CGround`, `SmoothHeightMesh`, уклоны и типы местности. Сначала — практическое чтение рельефа из Lua и проверка, затем — детали представления и формул.

## Что это такое

Рельеф — одна **heightmap-сетка** высот: `mapx × mapy` клеток, вершины (`corner heightmap`) — `(mapx+1) × (mapy+1)` значений `float`. Шаг сетки `SQUARE_SIZE = 8` эльмов; каждая клетка 8×8 эльмов делится диагональю TL→BR на два треугольника, внутри которых высота интерполируется линейно.

Вода — плоскость `y = 0`. Всё ниже 0 — под водой; локальных уровней воды нет.

## Зачем это нужно

- Движение наземных юнитов зависит от уклона (`slopeMap`), глубины (`-height`), типа местности (`typeMap`, `terrainTypes[].moveSpeeds`).
- Снаряды и трассы (`LineGroundCol`) сталкиваются с поверхностью по треугольникам heightmap.
- Авиация и Lua могут использовать сглаженную сетку `SmoothHeightMesh` (`Spring.GetSmoothMeshHeight`).
- Взрывы и строители меняют высоты и запускают пересчёт производных карт.

## Практическая проверка

```lua
-- Чтение высот, нормали и типа местности (иллюстрация, PARTIAL)
local x, z = 1024, 1024
local h = Spring.GetGroundHeight(x, z)
local hOrig = Spring.GetGroundOrigHeight(x, z)
local nx, ny, nz, slope = Spring.GetGroundNormal(x, z) -- smoothed=false по умолчанию → GetSmoothNormal
local smoothH = Spring.GetSmoothMeshHeight(x, z)
local initMin, initMax, currMin, currMax = Spring.GetGroundExtremes()

Spring.Echo(("x=%d z=%d h=%.2f orig=%.2f slope=%.3f smooth=%.2f extremes(curr)=%.1f..%.1f (init)=%.1f..%.1f")
    :format(x, z, h, hOrig, slope, smoothH, currMin, currMax, initMin, initMax))

local ix, iz, typeIdx, name, metalExtraction, hardness,
      tankSpeed, kbotSpeed, hoverSpeed, shipSpeed, receiveTracks = Spring.GetGroundInfo(x, z)
Spring.Echo(("type %d (%s): tank=%s kbot=%s hover=%s ship=%s hardness=%s tracks=%s")
    :format(typeIdx, tostring(name), tostring(tankSpeed), tostring(kbotSpeed),
            tostring(hoverSpeed), tostring(shipSpeed), tostring(hardness), tostring(receiveTracks)))
```

Что проверить в игре:

1. `Spring.GetGroundHeight` совпадает с визуальной высотой (с учётом деформаций), `GetGroundOrigHeight` остаётся исходным после кратеров.
2. `Spring.GetGroundNormal(x, z)` возвращает `nx, ny, nz, slope`; третий аргумент `smoothed` по умолчанию `false` и в pinned commit выбирает `GetSmoothNormal` (интерполяция 4 соседних нормалей), а `smoothed = true` — `GetNormal` (нормаль клетки). Название аргумента неочевидно — проверяйте результат (`PARTIAL`/особенность кода).
3. `GetGroundInfo` возвращает тип местности и множители скорости; изменение типа через `Spring.SetMapSquareTerrainType`/`SetTerrainTypeData` видно в следующем вызове и уведомляет pathfinder.

## Представление высот

- Сетка `mapx × mapy` клеток, вершины — `(mapx+1) × (mapy+1)` значений `float` (synced/unsynced).
- Шаг `SQUARE_SIZE = 8` эльмов; клетка — квадрат 8×8, разделённый на два треугольника диагональю TL→BR. `VERIFIED_SOURCE`.
- Производные карты, пересчитываемые в `CReadMap::UpdateHeightMapSynced`:
  - `centerHeightMap`: среднее 4 углов клетки (`mapx*mapy`);
  - `maxHeightMap`: максимум 4 углов клетки (нужен кораблям/ховерам у берегов);
  - `faceNormals`: 2 нормали треугольников на клетку;
  - `centerNormals`: нормализованная сумма нормалей, `centerNormals2D` — проекция на XZ;
  - `slopeMap`: `(mapx/2)*(mapy/2)`, значение `1 - смешанный_y_нормалей`, где смешивание сглаживает точечные ямы;
  - `mipCenterHeightMaps`: 6 дополнительных мипов (всего `numHeightMipMaps = 7`) для рендера/LOD/карт.
- Карта хранит два варианта вершин: synced (обновляется при деформации) и unsynced (для рендера, обновляется отложенно через `UnsyncedHeightMapUpdate` и digest-счётчики).
- `mapFileHeightMap` — исходные высоты из SMF, `originalHeightMap` — «оригинал» для сброса деформаций (`Spring.GetGroundOrigHeight`, `RevertHeightMap`).

## `CGround`: выборка высот, нормалей, уклонов

| Функция | Поведение | Статус |
|---|---|---|
| `CGround::GetHeightReal(x,z,synced)` | Интерполяция по треугольникам corner heightmap; вне карты координаты клампятся | `VERIFIED_SOURCE` |
| `GetHeightAboveWater` | `max(0, GetHeightReal - GetWaterLevel)` (уровень воды 0) | `VERIFIED_SOURCE` |
| `GetOrigHeight` | Интерполяция по `originalHeightMap` | `VERIFIED_SOURCE` |
| `GetApproximateHeight` | Ближайшая клетка `centerHeightMap` (без интерполяции) | `VERIFIED_SOURCE` |
| `GetNormal` | Нормаль клетки `centerNormals`; `GetSmoothNormal` — интерполяция 4 соседних нормалей | `VERIFIED_SOURCE` |
| `GetSlope` | Значение `slopeMap` для half-res клетки (`x/(2*SQUARE_SIZE)`); 0 — плоско, больше — круче | `VERIFIED_SOURCE` |
| `GetWaterPlaneLevel` / `GetWaterLevel` | Всегда `0.0f` (плоская вода, hardcoded) | `VERIFIED_SOURCE` |
| `LineGroundCol` | Пересечение луча с террейном по треугольникам (возвращает дистанцию, `-1` — нет попадания, `0` — старт под землёй) | `VERIFIED_SOURCE` |
| `LineGroundWaterCol` | Минимум из пересечения с землёй и с плоскостью воды (`GetWaterPlaneLevel`) | `VERIFIED_SOURCE` |

Lua-обёртки: `Spring.GetGroundHeight(x,z)` → `CGround::GetHeightReal`, `GetGroundOrigHeight`, `GetGroundNormal(x,z,smoothed)` (возвращает `normalX/Y/Z` и `slope`), `GetSmoothMeshHeight`, `GetWaterLevel`/`GetWaterPlaneLevel`, `GetGroundExtremes`. `VERIFIED_SOURCE`.

## `SmoothHeightMesh`

- Сглаженная сетка высот с пониженным разрешением (по умолчанию делитель `2`, т.е. шаг 16 эльмов) и радиусом сглаживания `40`.
- Хранит `origMesh`, `mesh`, `maximaMesh`; используется авиацией (`useSmoothMesh`) и Lua (`Spring.GetSmoothMeshHeight`, `LevelSmoothMesh`, `SetSmoothMeshFunc`, `RebuildSmoothMesh`).
- `GetHeight` — билинейная интерполяция; `GetHeightSmooth` — бикубическая C1-интерполяция.
- Деформации рельефа помечают область в `MapChanged`; обновление сглаженной сетки отложено (в коде константа `SMOOTH_MESH_UPDATE_DELAY = GAME_SPEED`, а в документации Lua API указано «до 25 с» для распространения — фактически зависит от очереди обновлений). `Spring.RebuildSmoothMesh()` вызывает `MakeSmoothMesh()` немедленно. `VERIFIED_SOURCE` с оговоркой `PARTIAL` к комментарию про 25 с.

## Уклон, глубина и скорость движения

`CMoveMath::GetPosSpeedMod(moveDef, xSquare, zSquare[, moveDir])` берёт:

- `height = maxHeightMap[accurateSquare]` (максимум из 4 вершин клетки);
- `slope = slopeMap[half-res square]`;
- `terrainType = typeMap[half-res square]`;
- нормаль клетки при направленном варианте (`dirSlopeMod = -moveDir.dot(normalXZ)`).

Далее применяется `GroundSpeedMod`/`HoverSpeedMod`/`ShipSpeedMod`:

- **Tank/KBot** (`GroundSpeedMod`): если `slope > maxSlope` или `-height > depth` → 0 (непроходимо); иначе `1/(1 + slope*slopeMod)` (в направленном варианте учитывается только подъём `max(0, slope*dirSlopeMod)`), множитель `waterDamageCost` под водой, `GetDepthMod(height)`, и множитель `terrainType.(tank|kbot)Speed`.
- **Hover**: над водой (`height < 0`) скорость `1` (если `noHoverWaterMove` выключен), на суше `1/(1 + slope*slopeMod)`, `slope > maxSlope` → 0.
- **Ship**: если `-height < depth` (глубина меньше `minWaterDepth`) → 0; в направленном варианте также блокируется выход на берег/мелководье; иначе `1`.

`GetDepthMod(height)`: для положительных высот `1`; при глубине меньше `depthModParams.minHeight` — `1`; глубже `maxHeight` — `0`; иначе `1 / clamp(a*d² + b*d + c, 0.01, maxScale)`. Параметры `depthModParams.{minHeight,maxHeight,maxScale,quadraticCoeff,linearCoeff,constantCoeff}` и legacy `depthMod` задаются в `MoveDef`. Максимальный уклон `MoveDef` задаётся в градусах `maxSlope` (у Tank/KBot по умолчанию 60°, Hover 15°), преобразуется в `1 - cos(deg*1.5)` с ограничением угла `[0, 90°]`. Подробнее — [pathfinding/movemath.md](../pathfinding/movemath.md).

## Террейн-типы и `Spring.GetGroundInfo`

`Spring.GetGroundInfo(x,z)` возвращает `ix, iz` (в half-res координатах), индекс типа, имя, `metalExtraction` (через `GetMetalAmount`), `hardness`, `tankSpeed`, `kbotSpeed`, `hoverSpeed`, `shipSpeed`, `receiveTracks`. Изменение типа клетки/параметров типа в runtime: `Spring.SetMapSquareTerrainType`, `Spring.SetTerrainTypeData` — вызывают `pathManager->TerrainChange` для перепатчивания. `VERIFIED_SOURCE`.

## Границы и высоты

- `float3::maxxpos = mapx * 8 - 1`, `maxzpos = mapy * 8 - 1`; `boundingRadius` — половина диагонали карты.
- `GetInitMinHeight/MaxHeight` — границы heightmap до деформаций, `GetCurrMinHeight/MaxHeight` — текущие (пересчитываются инкрементально за `GAME_SPEED` кадров).
- `IsUnderWater()` — `currMaxHeight < 0`; `IsAboveWater()` — `currMinHeight >= 0`.

## Пример кода

Проверка высоты и нормали вдоль линии (иллюстрация, `PARTIAL`):

```lua
for dx = -200, 200, 50 do
    local x, z = 1024 + dx, 1024
    local h = Spring.GetGroundHeight(x, z)
    local nx, ny, nz, slope = Spring.GetGroundNormal(x, z)
    Spring.Echo(("x=%d h=%.1f slope=%.3f"):format(x, h, slope))
end
```

## Описание параметров

| Параметр | Где | Тип | По умолчанию | Назначение | Пример |
|---|---|---|---|---|---|
| `squareSize` | `SMFHeader` | int | `8` | Эльмов на клетку heightmap (проверяется `== 8`) | — |
| `minHeight` / `maxHeight` | `SMFHeader`/`mapinfo.smf` | float | из SMF | Диапазон высот heightmap | `smf = { maxHeight = 300 }` |
| `terrainTypes[i].moveSpeeds.*` | `mapinfo.lua` | float | `1.0` | Множители скорости по типам местности | `tank = 0.5` |
| `terrainTypes[i].hardness` | `mapinfo.lua` | float | `1.0` | Жёсткость типа (влияет на кратеры) | `hardness = 0.5` |
| `smoothMesh` (делитель/радиус) | modrules | int | `2` / `40` | Параметры сглаженной сетки | — |
| `Spring.GetGroundNormal(x,z,smoothed)` | Lua | bool | `false` | `false` → `GetSmoothNormal` (сглаженная), `true` → `GetNormal` (нормаль клетки) — см. особенность кода | `GetGroundNormal(x,z,true)` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Высота в Lua отличается от визуальной | `GetGroundHeight` интерполирует по треугольникам, `GetApproximateHeight` берёт центр клетки; для pathfinding используется `maxHeightMap` | Используйте нужную функцию; помните о half-res `slopeMap`/`typeMap` |
| `GetGroundNormal` возвращает не то, что ожидалось | Третий аргумент `smoothed` по умолчанию `false` → `GetSmoothNormal` (сглаженная), а `true` → `GetNormal` (нормаль клетки); функция возвращает 4 значения (включая `slope`) | Учитывайте инвертированное на вид имя флага; забирайте 4 значения |
| Вода/дно ведут себя неожиданно | Вода — плоскость `y=0`; под водой `GetGroundHeight` возвращает отрицательную глубину дна | Учитывайте `-height`; локальных водоёмов нет |
| Авиация садится/летит по «сглаженному» рельефу | `useSmoothMesh = true` использует `SmoothHeightMesh`, обновляемый с задержкой | Вызывайте `Spring.RebuildSmoothMesh()` после деформаций или отключайте `useSmoothMesh` |
| Смена типа местности не влияет сразу | `SetMapSquareTerrainType` меняет half-res клетку и уведомляет pathfinder | Проверьте `GetGroundInfo`; подождите перестройки путей |
| `GetWaterLevel` всегда 0 | Уровень воды захардкожен (`CGround::GetWaterLevel` = 0) | Используйте `GetWaterLevel` только как проверку плоскости; локальные уровни не поддержаны |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    - **Файлы:** `rts/Map/ReadMap.*`, `rts/Map/Ground.*`, `rts/Sim/Misc/SmoothHeightMesh.*`, `rts/Map/MapInfo.*`, `rts/Sim/MoveTypes/MoveMath/*`, `rts/Lua/LuaSyncedRead.cpp`, `LuaSyncedCtrl.cpp`.
    - **`CReadMap::UpdateHeightMapSynced`:** пересчитывает `centerHeightMap`, `maxHeightMap`, `faceNormals`, `centerNormals`, `centerNormals2D`, `slopeMap` (half-res, `1 - смешанный_y_нормалей`), `mipCenterHeightMaps` (7 уровней). Synced/unsynced массивы обновляются раздельно; `mapFileHeightMap`/`originalHeightMap` хранят исходник.
    - **`CGround`:** `GetHeightReal` интерполирует по диагонали TL→BR, клампит координаты вне карты; `GetHeightAboveWater = max(0, h)`; `GetWaterPlaneLevel`/`GetWaterLevel` — `consteval 0.0f`; `LineGroundCol` — пересечение с треугольниками; `LineGroundWaterCol` — минимум с плоскостью воды.
    - **`SmoothHeightMesh`:** пониженное разрешение (делитель 2), радиус сглаживания 40, `origMesh`/`mesh`/`maximaMesh`, `GetHeight` (билинейная) / `GetHeightSmooth` (бикубическая C1), `MapChanged` + отложенный `UpdateSmoothMesh()`, `MakeSmoothMesh()`.
    - **`CMoveMath::GetPosSpeedMod`:** `height = maxHeightMapSynced[x + z*mapx]`, `hmapIdx = (x>>1) + (z>>1)*hmapx`, `slope = slopeMap[hmapIdx]`, `type = terrainTypes[typeMap[hmapIdx]]`, `SpeedMod(...) * tt.*Speed`.
    - **Границы:** `float3::maxxpos = mapx*8 - 1`, `maxzpos = mapy*8 - 1`; `boundingRadius` — половина диагонали; `IsUnderWater() = currMaxHeight < 0`, `IsAboveWater() = currMinHeight >= 0`; extremes пересчитываются за `GAME_SPEED` кадров.

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [ReadMap.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.h#L206-L280), [ReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L305-L781) — heightmap, производные карты, extremes.
    - [Ground.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.h#L10-L65), [Ground.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L18-L553) — `CGround`, вода, `LineGroundCol`.
    - [SmoothHeightMesh.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SmoothHeightMesh.h#L15-L91), [SmoothHeightMesh.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SmoothHeightMesh.cpp#L38-L497) — сглаженная сетка.
    - [MoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L81-L142), [GroundMoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/GroundMoveMath.cpp#L12-L53), [HoverMoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/HoverMoveMath.cpp#L12-L38), [ShipMoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/ShipMoveMath.cpp#L11-L29) — скорость на рельефе.
    - [MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L84-L95), [MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L219-L245), [MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L744-L771) — `maxSlope`, `depthModParams`, `GetDepthMod`.
    - [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7850-L7988), [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8071-L8143) — Lua-обёртки рельефа.
    - [LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6938-L6950), [LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7189-L7263) — `RebuildSmoothMesh`, смена типов местности.

    Статус: представление, формулы и значения — `VERIFIED_SOURCE`; пример — `PARTIAL`.

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Game/Game.cpp#L662-L663`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L662-L663)
    - [`rts/Lua/LuaSyncedRead.cpp#L488-L506`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L488-L506)
    - [`rts/Lua/LuaSyncedRead.cpp#L7850-L7946`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7850-L7946)
    - [`rts/Lua/LuaSyncedRead.cpp#L7949-L7988`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7949-L7988)
    - [`rts/Lua/LuaSyncedRead.cpp#L8129-L8143`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8129-L8143)
    - [`rts/Map/Ground.cpp#L18-L71`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L18-L71)
    - [`rts/Map/Ground.cpp#L215-L330`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L215-L330)
    - [`rts/Map/Ground.cpp#L400-L434`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L400-L434)
    - [`rts/Map/Ground.cpp#L437-L460`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L437-L460)
    - [`rts/Map/Ground.cpp#L462-L466`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L462-L466)
    - [`rts/Map/Ground.cpp#L468-L472`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L468-L472)
    - [`rts/Map/Ground.cpp#L474-L478`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L474-L478)
    - [`rts/Map/Ground.cpp#L481-L553`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L481-L553)
    - [`rts/Map/Ground.cpp#L501-L509`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L501-L509)
    - [`rts/Map/Ground.cpp#L74-L148`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L74-L148)
    - [`rts/Map/Ground.h#L23-L38`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.h#L23-L38)
    - [`rts/Map/ReadMap.cpp#L305-L314`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L305-L314)
    - [`rts/Map/ReadMap.cpp#L421-L429`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L421-L429)
    - [`rts/Map/ReadMap.cpp#L519-L563`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L519-L563)
    - [`rts/Map/ReadMap.cpp#L566-L614`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L566-L614)
    - [`rts/Map/ReadMap.cpp#L616-L781`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L616-L781)
    - [`rts/Map/ReadMap.h#L206-L226`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.h#L206-L226)
    - [`rts/Map/ReadMap.h#L214-L218`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.h#L214-L218)
    - [`rts/Map/ReadMap.h#L246-L279`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.h#L246-L279)
    - [`rts/Map/ReadMap.h#L253-L255`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.h#L253-L255)
    - [`rts/Map/ReadMap.h#L258-L263`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.h#L258-L263)
    - [`rts/Sim/Misc/GlobalConstants.h#L19-L24`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L19-L24)
    - [`rts/Sim/Misc/ModInfo.cpp#L141-L145`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L141-L145)
    - [`rts/Sim/Misc/SmoothHeightMesh.cpp#L147-L166`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SmoothHeightMesh.cpp#L147-L166)
    - [`rts/Sim/Misc/SmoothHeightMesh.cpp#L38-L82`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SmoothHeightMesh.cpp#L38-L82)
    - [`rts/Sim/Misc/SmoothHeightMesh.cpp#L467-L497`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SmoothHeightMesh.cpp#L467-L497)
    - [`rts/Sim/Misc/SmoothHeightMesh.h#L15-L18`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SmoothHeightMesh.h#L15-L18)
    - [`rts/Sim/Misc/SmoothHeightMesh.h#L20-L91`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SmoothHeightMesh.h#L20-L91)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L219-L234`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L219-L234)

## Связанные материалы

- [maps/index.md](index.md) — обзор карт и загрузка.
- [terrain-deformation.md](terrain-deformation.md) — изменение высот, кратеры, Lua API.
- [texture-maps-water-lighting.md](texture-maps-water-lighting.md) — текстуры, вода, свет.
- [terrain/index.md](../terrain/index.md) — учебный обзор рельефа.
- [pathfinding/movemath.md](../pathfinding/movemath.md) — проходимость и скорость на клетках.

## Следующий шаг

[Текстуры карты, вода и освещение →](texture-maps-water-lighting.md)
