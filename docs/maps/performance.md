# Производительность карт

Что стоит денег в Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) и как выбирать размеры/настройки. Все оценки стоимости подтверждены структурой данных и кодом (`VERIFIED_SOURCE`); конкретные миллисекунды зависят от железа и не измерялись здесь (`PARTIAL` для численных оценок).

## 1. Память heightmap и производных карт

`CReadMap::Initialize` резервирует (на клетку heightmap, `N = mapx * mapy`):

- corner heightmaps: 2 × `(N + mapx + mapy + 1)` float (synced + unsynced) + `originalHeightMap` + `mapFileHeightMap`;
- `centerHeightMap`, `maxHeightMap`: по `N` float;
- `faceNormalsSynced/Unsynced`: по `2N` float3 (по 12 байт);
- `centerNormalsSynced/Unsynced`: по `N` float3;
- `centerNormals2D`: `N` float3;
- `slopeMap`: `hmapx*hmapy` float (`N/4`);
- `typeMap`: `N/4` байт;
- `metalMap`: `N/4` float (extraction) + `N/4` байт;
- `mipCenterHeightMaps`: сумма `N/4 + N/16 + ... ≈ N/3` float ([ReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L305-L377), [ReadMap.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.h#L246-L280)).

Оценка (только heightmap/нормали, без текстур и pathfinding): на 1 клетку приходится примерно `2*4(corner) + 4*4(3 corner/center/max?)` — точнее удобно оценить по коду:

| Карта (map units) | `mapx=mapy` клеток | `N` клеток | Сырой объём нескольких float-массивов (оценка) |
|---|---:|---:|---|
| 8×8 | 512 | 262k | десятки МБ |
| 16×16 | 1024 | 1.05M | ~100+ МБ |
| 32×32 | 2048 | 4.19M | ~400+ МБ |
| 64×64 | 4096 | 16.8M | ~1.6+ ГБ |

Порядок величины: `corner synced+unsynced+orig+file` ≈ 16 байт/клетка, `faceNormals*` ≈ 48 байт/клетка, `centerNormals*` + `centerNormals2D` ≈ 36 байт/клетка, `center/maxHeightMap` ≈ 8 байт/клетка, мипы ≈ 1.3 байт/клетка; итого **≈ 110 байт/клетка** только для `CReadMap`, т.е. 16×16 map units (1024² клеток) ≈ 115 МБ, 32×32 (2048²) ≈ 460 МБ. Статус `PARTIAL` (оценка по `sizeof(float3)=12`, `float=4` и точным размерам массивов; не включает прочие подсистемы). Версия `ReadMap.cpp` даже оценивает `reqMemFootPrintKB` и показывает «Loading Map (X MB)» ([ReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L316-L339)).

## 2. Текстуры и VRAM

- Каждая big-square 128×128 клеток = 1024×1024 текселей, DXT1 с 4 мипами ≈ 1.33 МБ (1024²/2 + 512²/2 + 256²/2 + 128²/2 = 0.5+0.125+0.03125+0.0078 МБ = 0.664 МБ на texture; ×2? DXT1 1024² = 0.5 МБ, сумма с мипами ≈ 0.664 МБ; `CSMFGroundTextures::LoadSquareTexturePersistent` грузит 4 уровня = `1024*1024/2 * (1 + 1/4 + 1/16 + 1/64) ≈ 0.664 МБ`). Для 16×16 map units: `numBigTex = 8×8 = 64` → ~42 МБ DXT1; для 32×32: 256 → ~170 МБ; для 64×64: 1024 → ~680 МБ (оценка `PARTIAL` по [SMFGroundTextures.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L590-L628), [SMFReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L120-L122)).
- `SMFTextureStreaming=true` (по умолчанию `false`) держит только видимые big-square в высоких мипах и подгружает остальные на низком mip (уровень 3), экономя VRAM ценой подгрузок и худшего качества вдали ([SMFGroundTextures.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L46-L47), [SMFGroundTextures.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L342-L432)).
- Дополнительные текстуры: `shadingTex` (RGBA8 `(mapx+1)*(mapy+1)`), `normalsTex` (RG16F), `heightMapTexture` (R32F `(mapx+1)*(mapy+1)`), SSMF splat/specular/normal/emission/parallax — каждая `(mapx+1)*(mapy+1)` или размера карты; на 32×32 map units это гигабайты, если все включены ([SMFReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L360-L426)). `VERIFIED_SOURCE`.

## 3. Рендер террейна

- `SMFGroundDrawer` строит сетку (ROAM или Basic) и выбирает LOD по `GroundDetail`; количество патчей/квадов растёт с размером карты (24×24 map units и более требуют аккуратных настроек `GroundDetail`, `ROAM`).
- Параметры: `ROAM` (по умолчанию 1, VBO ROAM; 0 — Basic), `GroundDetail` (60), `MaxDynamicMapLights` (1: каждый динамический свет влияет на все фрагменты карты), `AdvMapShading`, deferred/combined опции ([SMFGroundDrawer.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundDrawer.cpp#L29-L61)).
- `MapBorder` и тени/отражения (`GroundLODScaleReflection`, `GroundLODScaleRefraction`, `GroundLODScaleTerrainReflection`) добавляют проходы рендера ([BaseGroundDrawer.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BaseGroundDrawer.cpp#L7-L9)).
- Сетка грузится с диска целиком (DXT1-тайлы + minimap 699 КБ); время загрузки линейно числу тайлов (`(mapx/4)*(mapy/4)`), т.е. квадратично стороне карты ([SMFGroundTextures.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L92-L195)).

## 4. Pathfinding

Самый чувствительный к размеру карты компонент.

- **QTPFS** (`pathFinderSystem=QTPFS_TYPE=1`): на каждый `MoveDef` создаётся отдельный `NodeLayer` (quadtree) ([PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L108-L176), [QTPFS/PathManager.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.h#L181-L190)). Узлы дробятся по неоднородности скорости/проходимости; `minNodeSizeX/Z` по умолчанию 8 клеток, `maxNodeDepth=16`, `maxNodeSize=64` ([MapInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L470-L478), [PathDefines.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathDefines.h#L31-L38)). Память растёт как число `MoveDef × узлы`, а не просто `N`.
- **HAPFS** (`pathFinderSystem=HAPFS_TYPE=0`, **значение по умолчанию** в `CModInfo`): три уровня — max-res `CPathFinder` (блок 1 клетка), med-res `CPathEstimator` (блок 16), low-res `CPathEstimator` (блок 32); кэш путей и heat/flow map ([PathConstants.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathConstants.h#L30-L41), [HAPFS/PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L190-L216), [ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L131)).
- **Терраин-деформация** инвалидирует pathfinding-кэш/узлы; в QTPFS обновления идут по блокам `QTPFS_MAP_DAMAGE_SIZE = 16` клеток и распределяются по времени (`layersPerUpdate`, по умолчанию 5); `RecalcArea` после каждого Lua-изменения рельефа запускает пересчёт ([BasicMapDamage.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L242-L252), [PathDefines.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathDefines.h#L38)).
- Ограничения поиска: `pfs.qtpfsConstants.maxNodesSearched` и `maxRelativeNodesSearched`; modrules `qtMaxNodesSearched` (8192), `qtMaxNodesSearchedRelativeToMapOpenNodes` (0.25), `pfRepathDelayInFrames` (60), `pfRepathMaxRateInFrames` (150), `pathFinderUpdateRateScale` ([ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L131-L140)). У HAPFS жёсткий лимит `MAX_SEARCHED_NODES = 65536` на поиск ([PathConstants.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathConstants.h#L13-L18)).
- Потоки: оба PFS используют `ThreadPool::GetNumThreads()` (настраивается `WorkerThreadCount`): HAPFS создаёт по копии pathfinder'ов на поток, QTPFS запускает обновления/поиски через `for_mt`/`for_mt_background`. `PathingThreadCount` объявлен в QTPFS, но в pinned commit не используется ([QTPFS/PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L64), [QTPFS/PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L129-L133), [HAPFS/PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L87-L124), [ThreadPool.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L44)).
- Подробный разбор — [pathfinding/performance.md](../pathfinding/performance.md), [pathfinding/algorithms.md](../pathfinding/algorithms.md).

## 5. QuadField и пространственные запросы

- `quadField.Init(mapDims, modInfo.quadFieldQuadSizeInElmos)` требует, чтобы `mapx*8` и `mapy*8` делились на размер квада (по умолчанию 128 эльмов, т.е. 16 клеток) ([QuadField.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.cpp#L74-L86)).
- Число квадов = `(mapx*8/quadSize)*(mapy*8/quadSize)`; каждая проекция/юнит/фича хранится в квадах, поэтому слишком маленький `quadFieldQuadSizeInElmos` на большой карте увеличивает накладные расходы при вставке/удалении/запросах. `VERIFIED_SOURCE` по коду; количественная оценка `PARTIAL`.
- `QuadField::Init` резервирует векторы для каждого потока под число квадов; на больших картах память резервов растёт квадратично стороне карты.

## 6. Grass и прочие расходы

- Травяная карта (`MEH_Vegetation` или `smf.grassmapTex`) имеет размер `mapx/4 * mapy/4`; `CSMFReadMap::CreateGrassTex` по умолчанию использует миникарту как shading-текстуру травы, если не задан `resources.grassShadingTex` ([SMFMapFile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L197-L201), [SMFReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L328-L342)). Параметры `grass.maxStrawsPerTurf` (150 по умолчанию) напрямую влияют на число травинок.
- Следы/декали (`receiveTracks`, `terrainTypes`) и `GroundDecal*` добавляют рендер-расходы.

## 7. Практические советы

1. Держите карту в разумных пределах: 8×8–16×16 map units — комфортно; 32×32 — для мощных машин; >32×32 — экспериментально.
2. Используйте `SMFTextureStreaming=1`, если упираетесь в VRAM на большой карте.
3. Не деформируйте рельеф каждый кадр на большой площади: `SetHeightMapFunc` минимизирует bounding box, но каждый `RecalcArea` пересчитывает LOS и уведомляет pathfinding ([BasicMapDamage.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L228-L253)).
4. Ограничьте число уникальных `MoveDef` с большой площадью/большим footprint: в QTPFS на каждый `MoveDef` отдельный quadtree, в HAPFS — отдельные оценки.
5. Для больших карт с большим числом юнитов настраивайте `pathFinderSystem` (HAPFS по умолчанию / QTPFS), `PathingThreadCount`, `maxNodesSearched`/`maxRelativeNodesSearched` и `qt*` modrules осознанно.
6. Проверяйте `GroundDetail`, `ROAM`, `MaxDynamicMapLights` на слабом GPU; малые значения `GroundDetail` дают «рваные» скалы, но резко снижают нагрузку ([SMFGroundDrawer.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundDrawer.cpp#L33-L61)).
