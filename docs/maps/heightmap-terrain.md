# Heightmap и рельеф

Как устроен рельеф в Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).

## Представление высот

- Сетка `mapx × mapy` клеток, вершины (`corner heightmap`) — `(mapx+1)×(mapy+1)` значений `float` ([ReadMap.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.h#L246-L279)).
- Шаг сетки `SQUARE_SIZE = 8` эльмов; клетка — квадрат 8×8 эльмов, разделённый на два треугольника диагональю TL→BR ([GlobalConstants.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L19-L24), [Ground.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L18-L71)). Статус `VERIFIED_SOURCE`.
- Производные карты, пересчитываемые в `CReadMap::UpdateHeightMapSynced`:
  - `centerHeightMap`: среднее 4 углов клетки (размер `mapx*mapy`);
  - `maxHeightMap`: максимум 4 углов клетки (нужен кораблям/ховерам у берегов);
  - `faceNormals`: 2 нормали треугольников на клетку;
  - `centerNormals`: нормализованная сумма нормалей, `centerNormals2D` — проекция на XZ;
  - `slopeMap`: `(mapx/2)*(mapy/2)`, значение `1 - смешанный_y_нормалей`, где смешивание сглаживает точечные ямы;
  - `mipCenterHeightMaps`: 6 дополнительных мипов (всего `numHeightMipMaps = 7`) для рендера/LOD/карт ([ReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L616-L781), [ReadMap.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.h#L246-L279)). `VERIFIED_SOURCE`.
- Карта хранит два варианта вершин: synced (обновляется при деформации) и unsynced (для рендера, обновляется отложенно через `UnsyncedHeightMapUpdate` и digest-счётчики) ([ReadMap.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.h#L253-L255), [ReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L519-L563)). `VERIFIED_SOURCE`.
- `mapFileHeightMap` — исходные высоты из SMF, `originalHeightMap` — «оригинал» для сброса деформаций (`Spring.GetGroundOrigHeight`, `RevertHeightMap`) ([ReadMap.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.h#L258-L263), [ReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L421-L429)). `VERIFIED_SOURCE`.

## `CGround`: выборка высот, нормалей, уклонов

| Функция | Поведение | Источник |
|---|---|---|
| `CGround::GetHeightReal(x,z,synced)` | Интерполяция по треугольникам corner heightmap; вне карты координаты клампятся | `VERIFIED_SOURCE` [Ground.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L18-L71), [Ground.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L468-L472) |
| `GetHeightAboveWater` | `max(0, GetHeightReal - GetWaterLevel)` (уровень воды 0) | `VERIFIED_SOURCE` [Ground.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L462-L466), [Ground.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.h#L23-L38) |
| `GetOrigHeight` | Интерполяция по `originalHeightMap` | `VERIFIED_SOURCE` [Ground.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L474-L478) |
| `GetApproximateHeight` | Ближайшая клетка `centerHeightMap` (без интерполяции) | `VERIFIED_SOURCE` [Ground.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L437-L460) |
| `GetNormal` | Нормаль клетки `centerNormals`; `GetSmoothNormal` — интерполяция 4 соседних нормалей | `VERIFIED_SOURCE` [Ground.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L481-L553) |
| `GetSlope` | Значение `slopeMap` для half-res клетки (`x/(2*SQUARE_SIZE)`); 0 — плоско, больше — круче | `VERIFIED_SOURCE` [Ground.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L501-L509) |
| `GetWaterPlaneLevel` / `GetWaterLevel` | Всегда `0.0f` (плоская вода, hardcoded) | `VERIFIED_SOURCE` [Ground.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.h#L23-L38) |
| `LineGroundCol` | Пересечение луча с террейном по треугольникам (возвращает дистанцию, `-1` — нет попадания, `0` — старт под землёй) | `VERIFIED_SOURCE` [Ground.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L74-L148), [Ground.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L215-L330) |
| `LineGroundWaterCol` | Минимум из пересечения с землёй и с плоскостью воды (`GetWaterPlaneLevel`) | `VERIFIED_SOURCE` [Ground.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L400-L434) |

Lua-обёртки: `Spring.GetGroundHeight(x,z)` → `CGround::GetHeightReal`, `GetGroundOrigHeight`, `GetGroundNormal(x,z,smoothed)` (возвращает normalX/Y/Z и slope), `GetSmoothMeshHeight`, `GetWaterLevel`/`GetWaterPlaneLevel`, `GetGroundExtremes` ([LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7850-L7946), [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8071-L8143)). Статус `VERIFIED_SOURCE`.

## `SmoothHeightMesh`

- Сглаженная сетка высот с пониженным разрешением (по умолчанию делитель `2`, т.е. шаг 16 эльмов) и радиусом сглаживания `40` ([ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L141-L145), [Game.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L662-L663)).
- Хранит `origMesh`, `mesh`, `maximaMesh`; используется авиацией (`useSmoothMesh`) и Lua (`Spring.GetSmoothMeshHeight`, `LevelSmoothMesh`, `SetSmoothMeshFunc`, `RebuildSmoothMesh`) ([SmoothHeightMesh.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SmoothHeightMesh.h#L20-L91), [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8129-L8143)).
- `GetHeight` — билинейная интерполяция; `GetHeightSmooth` — бикубическая C1-интерполяция ([SmoothHeightMesh.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SmoothHeightMesh.cpp#L38-L82), [SmoothHeightMesh.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SmoothHeightMesh.cpp#L147-L166)).
- Деформации рельефа помечают область в `MapChanged`; обновление сглаженной сетки отложено (в коде константа `SMOOTH_MESH_UPDATE_DELAY = GAME_SPEED`, а в документации Lua API указано «до 25с» для распространения — фактически зависит от очереди обновлений) ([SmoothHeightMesh.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SmoothHeightMesh.h#L15-L18), [SmoothHeightMesh.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SmoothHeightMesh.cpp#L467-L497)). `Spring.RebuildSmoothMesh()` вызывает `MakeSmoothMesh()` немедленно ([LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6938-L6950)). `VERIFIED_SOURCE` с оговоркой `PARTIAL` к комментарию про 25с.

## Уклон, глубина и скорость движения

`CMoveMath::GetPosSpeedMod(moveDef, xSquare, zSquare[, moveDir])` берёт:
- `height = maxHeightMap[accurateSquare]` (максимум из 4 вершин клетки);
- `slope = slopeMap[half-res square]`;
- `terrainType = typeMap[half-res square]`;
- нормаль клетки при направленном варианте (`dirSlopeMod = -moveDir.dot(normalXZ)`).

Далее применяется `GroundSpeedMod`/`HoverSpeedMod`/`ShipSpeedMod`:

- **Tank/KBot** (`GroundSpeedMod`): если `slope > maxSlope` или `-height > depth` → 0 (непроходимо); иначе `1/(1 + slope*slopeMod)` (в направленном варианте учитывается только подъём `max(0, slope*dirSlopeMod)`), множитель `waterDamageCost` под водой, `GetDepthMod(height)`, и множитель `terrainType.(tank|kbot)Speed` ([GroundMoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/GroundMoveMath.cpp#L12-L53), [MoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L81-L142)).
- **Hover**: над водой (`height < 0`) скорость `1` (если `noHoverWaterMove` выключен), на суше `1/(1+slope*slopeMod)`, `slope > maxSlope` → 0 ([HoverMoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/HoverMoveMath.cpp#L12-L38)).
- **Ship**: если `-height < depth` (глубина меньше `minWaterDepth`) → 0; в направленном варианте также блокируется выход на берег/мелководье; иначе `1` ([ShipMoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/ShipMoveMath.cpp#L11-L29)).

`GetDepthMod(height)`: для положительных высот `1`; при глубине меньше `depthModParams.minHeight` — `1`; глубже `maxHeight` — `0`; иначе `1 / clamp(a*d^2 + b*d + c, 0.01, maxScale)`. Параметры `depthModParams.{minHeight,maxHeight,maxScale,quadraticCoeff,linearCoeff,constantCoeff}` и legacy `depthMod` задаются в MoveDef ([MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L219-L234), [MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L744-L771)). Максимальный уклон MoveDef задаётся в градусах `maxSlope` (у Tank/KBot по умолчанию 60°, Hover 15°), преобразуется в `1 - cos(deg*1.5)` с ограничением угла `[0, 90°]` ([MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L84-L95), [MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L219-L245)). Подробнее — [pathfinding/movemath.md](../pathfinding/movemath.md).

## Терраин-типы и `Spring.GetGroundInfo`

`Spring.GetGroundInfo(x,z)` возвращает `ix, iz` (в half-res координатах), индекс типа, имя, `metalExtraction` (через `GetMetalAmount`), `hardness`, `tankSpeed`, `kbotSpeed`, `hoverSpeed`, `shipSpeed`, `receiveTracks` ([LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7949-L7988), [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L488-L506)). Изменение типа клетки/параметров типа в runtime: `Spring.SetMapSquareTerrainType`, `Spring.SetTerrainTypeData` — вызывают `pathManager->TerrainChange` для перепатчивания ([LuaSyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7189-L7263)). `VERIFIED_SOURCE`.

## Границы и высоты

- `float3::maxxpos = mapx * 8 - 1`, `maxzpos = mapy * 8 - 1`; `boundingRadius` — половина диагонали карты ([ReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L305-L314)).
- `GetInitMinHeight/MaxHeight` — границы heightmap до деформаций, `GetCurrMinHeight/MaxHeight` — текущие (пересчитываются инкрементально за `GAME_SPEED` кадров) ([ReadMap.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.h#L206-L226), [ReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L566-L614)).
- `IsUnderWater()` — `currMaxHeight < 0`; `IsAboveWater()` — `currMinHeight >= 0` ([ReadMap.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.h#L214-L218)).
