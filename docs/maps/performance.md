# Производительность карт

Страница разбирает, что стоит денег в Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) при выборе размеров и настроек карты: память heightmap, VRAM текстур, рендер террейна, pathfinding, QuadField и трава. Все оценки стоимости подтверждены структурой данных и кодом (`VERIFIED_SOURCE`); конкретные миллисекунды зависят от железа и не измерялись здесь (`PARTIAL` для численных оценок).

## Зачем это нужно

Размер карты и число `MoveDef` влияют на память и FPS сильнее, чем многие ожидают: карта 32×32 map units требует сотен мегабайт на heightmap/нормали и VRAM, а pathfinding и LOS растут квадратично стороне. Понимание статей расходов помогает выбрать размер и настройки (`SMFTextureStreaming`, `GroundDetail`, `pathFinderSystem`, число `MoveDef`).

## Практическая проверка

1. Запустите карту и отслеживайте память процесса/VRAM; в логе ищите строку `Loading Map (X MB)` — движок сам оценивает часть памяти (`ReadMap.cpp#L316-L339`).
2. Сравните FPS при `SMFTextureStreaming=0/1`, разных `GroundDetail` и `ROAM`.
3. Сравните частоту кадров при `system.pathFinderSystem=0` (HAPFS) и `1` (QTPFS), а также при разном числе уникальных `MoveDef`.
4. Измеряйте Lua-деформации: `Spring.SetHeightMapFunc` с большим bounding box вызывает тяжёлый `RecalcArea` (LOS, нормали, pathfinding).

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
- `mipCenterHeightMaps`: сумма `N/4 + N/16 + ... ≈ N/3` float.

Оценка (только heightmap/нормали, без текстур и pathfinding): на 1 клетку приходится примерно `2*4(corner) + 4*4(3 corner/center/max?)` — точнее удобно оценить по коду:

| Карта (map units) | `mapx = mapy` клеток | `N` клеток | Сырой объём нескольких float-массивов (оценка) |
|---|---:|---:|---|
| 8×8 | 512 | 262k | десятки МБ |
| 16×16 | 1024 | 1.05M | ~100+ МБ |
| 32×32 | 2048 | 4.19M | ~400+ МБ |
| 64×64 | 4096 | 16.8M | ~1.6+ ГБ |

Порядок величины: `corner synced+unsynced+orig+file` ≈ 16 байт/клетка, `faceNormals*` ≈ 48 байт/клетка, `centerNormals*` + `centerNormals2D` ≈ 36 байт/клетка, `center/maxHeightMap` ≈ 8 байт/клетка, мипы ≈ 1.3 байт/клетка; итого **≈ 110 байт/клетка** только для `CReadMap`, т.е. 16×16 map units (1024² клеток) ≈ 115 МБ, 32×32 (2048²) ≈ 460 МБ. Статус `PARTIAL` (оценка по `sizeof(float3) = 12`, `float = 4` и точным размерам массивов; не включает прочие подсистемы). Версия `ReadMap.cpp` даже оценивает `reqMemFootPrintKB` и показывает «Loading Map (X MB)».

## 2. Текстуры и VRAM

- Каждая big-square 128×128 клеток = 1024×1024 текселей, DXT1 с 4 мипами ≈ 0.664 МиБ (`1024²/2 * (1 + 1/4 + 1/16 + 1/64)` байт ≈ 696 КБ; базовая текстура DXT1 1024² = 0.5 МиБ). Для 16×16 map units: `numBigTex = 8×8 = 64` → ~42 МБ; для 32×32: 256 → ~170 МБ; для 64×64: 1024 → ~680 МБ (оценка `PARTIAL` по `SMFGroundTextures.cpp#L46-L47`, `#L590-L628`, `SMFReadMap.cpp#L120-L122`).
- `SMFTextureStreaming = true` (по умолчанию `false`) держит только видимые big-square в высоких мипах и подгружает остальные на низком mip (уровень 3), экономя VRAM ценой подгрузок и худшего качества вдали.
- Дополнительные текстуры: `shadingTex` (RGBA8 `(mapx+1)*(mapy+1)`), `normalsTex` (RG16F), `heightMapTexture` (R32F `(mapx+1)*(mapy+1)`), SSMF splat/specular/normal/emission/parallax — каждая `(mapx+1)*(mapy+1)` или размера карты; на 32×32 map units это гигабайты, если все включены. `VERIFIED_SOURCE`.

## 3. Рендер террейна

- `SMFGroundDrawer` строит сетку (ROAM или Basic) и выбирает LOD по `GroundDetail`; количество патчей/квадов растёт с размером карты (24×24 map units и более требуют аккуратных настроек `GroundDetail`, `ROAM`).
- Параметры: `ROAM` (по умолчанию `1`, VBO ROAM; `0` — Basic), `GroundDetail` (`60`), `MaxDynamicMapLights` (`1`: каждый динамический свет влияет на все фрагменты карты), `AdvMapShading`, deferred/combined опции.
- `MapBorder` и тени/отражения (`GroundLODScaleReflection`, `GroundLODScaleRefraction`, `GroundLODScaleTerrainReflection`) добавляют проходы рендера.
- Сетка грузится с диска целиком (DXT1-тайлы + minimap 699 КБ); время загрузки линейно числу тайлов (`(mapx/4)*(mapy/4)`), т.е. квадратично стороне карты.

## 4. Pathfinding

Самый чувствительный к размеру карты компонент.

- **QTPFS** (`pathFinderSystem = QTPFS_TYPE = 1`): на каждый `MoveDef` создаётся отдельный `NodeLayer` (quadtree). Узлы дробятся по неоднородности скорости/проходимости; `minNodeSizeX/Z` по умолчанию 8 клеток, `maxNodeDepth = 16`, `maxNodeSize = 64`. Память растёт как число `MoveDef × узлы`, а не просто `N`.
- **HAPFS** (`pathFinderSystem = HAPFS_TYPE = 0`, **значение по умолчанию** в `CModInfo`): три уровня — max-res `CPathFinder` (блок 1 клетка), med-res `CPathEstimator` (блок 16), low-res `CPathEstimator` (блок 32); кэш путей и heat/flow map.
- **Терраин-деформация** инвалидирует pathfinding-кэш/узлы; в QTPFS обновления идут по блокам `QTPFS_MAP_DAMAGE_SIZE = 16` клеток и распределяются по времени (`layersPerUpdate`, по умолчанию 5); `RecalcArea` после каждого Lua-изменения рельефа запускает пересчёт.
- Ограничения поиска: `pfs.qtpfsConstants.maxNodesSearched` и `maxRelativeNodesSearched`; modrules `qtMaxNodesSearched` (`8192`), `qtMaxNodesSearchedRelativeToMapOpenNodes` (`0.25`), `pfRepathDelayInFrames` (`60`), `pfRepathMaxRateInFrames` (`150`), `pathFinderUpdateRateScale`. У HAPFS жёсткий лимит `MAX_SEARCHED_NODES = 65536` на поиск (фактический на запрос в `ArrangePath` — `8192`).
- Потоки: оба PFS используют `ThreadPool::GetNumThreads()` (настраивается `WorkerThreadCount`): HAPFS создаёт по копии pathfinder'ов на поток, QTPFS запускает обновления/поиски через `for_mt`/`for_mt_background`. `PathingThreadCount` объявлен в QTPFS, но в pinned commit не используется.
- Подробный разбор — [pathfinding/performance.md](../pathfinding/performance.md), [pathfinding/algorithms.md](../pathfinding/algorithms.md).

## 5. QuadField и пространственные запросы

- `quadField.Init(mapDims, modInfo.quadFieldQuadSizeInElmos)` требует, чтобы `mapx*8` и `mapy*8` делились на размер квада (по умолчанию 128 эльмов, т.е. 16 клеток).
- Число квадов = `(mapx*8/quadSize)*(mapy*8/quadSize)`; каждая проекция/юнит/фича хранится в квадах, поэтому слишком маленький `quadFieldQuadSizeInElmos` на большой карте увеличивает накладные расходы при вставке/удалении/запросах. `VERIFIED_SOURCE` по коду; количественная оценка `PARTIAL`.
- `QuadField::Init` резервирует векторы для каждого потока под число квадов; на больших картах память резервов растёт квадратично стороне карты.

## 6. Grass и прочие расходы

- Травяная карта (`MEH_Vegetation` или `smf.grassmapTex`) имеет размер `mapx/4 * mapy/4`; `CSMFReadMap::CreateGrassTex` по умолчанию использует миникарту как shading-текстуру травы, если не задан `resources.grassShadingTex`. Параметры `grass.maxStrawsPerTurf` (`150` по умолчанию) напрямую влияют на число травинок.
- Следы/декали (`receiveTracks`, `terrainTypes`) и `GroundDecal*` добавляют рендер-расходы.

## 7. Практические советы

1. Держите карту в разумных пределах: 8×8–16×16 map units — комфортно; 32×32 — для мощных машин; >32×32 — экспериментально.
2. Используйте `SMFTextureStreaming=1`, если упираетесь в VRAM на большой карте.
3. Не деформируйте рельеф каждый кадр на большой площади: `SetHeightMapFunc` минимизирует bounding box, но каждый `RecalcArea` пересчитывает LOS и уведомляет pathfinding.
4. Ограничьте число уникальных `MoveDef` с большой площадью/большим footprint: в QTPFS на каждый `MoveDef` отдельный quadtree, в HAPFS — отдельные оценки.
5. Для больших карт с большим числом юнитов настраивайте `pathFinderSystem` (HAPFS по умолчанию / QTPFS), `WorkerThreadCount`, `maxNodesSearched`/`maxRelativeNodesSearched` и `qt*` modrules осознанно (помните: `PathingThreadCount` не работает в pinned commit).
6. Проверяйте `GroundDetail`, `ROAM`, `MaxDynamicMapLights` на слабом GPU; малые значения `GroundDetail` дают «рваные» скалы, но резко снижают нагрузку.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| OOM/долгая загрузка на большой карте | Квадратичный рост памяти heightmap/нормалей и VRAM текстур | Уменьшите размер карты; включите `SMFTextureStreaming=1`; проверьте `Loading Map (X MB)` |
| Просадки после каждого взрыва/деформации | `RecalcArea` пересчитывает LOS, нормали и уведомляет pathfinding | Батчите изменения, уменьшайте площадь/частоту |
| QTPFS тормозит при многих `MoveDef` | Отдельный quadtree на каждый `MoveDef` | Сократите число `MoveDef`; увеличьте `minNodeSizeX/Z`; настройте лимиты |
| HAPFS потребляет много памяти при многих потоках | Копии pathfinder'ов на каждый поток ThreadPool | Уменьшите `WorkerThreadCount` |
| `QuadField::Init` падает с assert | `mapx*8`/`mapy*8` не делятся на `quadFieldQuadSizeInElmos` | Сделайте размеры карты кратными 16 клеткам или измените размер квада |
| Трава/декали сильно снижают FPS | Большое `maxStrawsPerTurf`, травяная карта, `GroundDecal*` | Уменьшите `maxStrawsPerTurf`, отключите лишние декали/grass map |
| Свет «съедает» FPS на большой карте | `MaxDynamicMapLights` (каждый источник влияет на все фрагменты) | Уменьшите число динамических источников/настройку |
| `SMFTextureStreaming=true` даёт мыло вдали | Экономия VRAM ценой низкого mip вдали и подгрузок | Настройте под свой GPU или отключите стриминг |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    - **Память heightmap:** `CReadMap::Initialize` (`ReadMap.cpp#L305-L377`), поля `ReadMap.h#L246-L280`; `reqMemFootPrintKB` (`ReadMap.cpp#L316-L339`).
    - **Текстуры:** `CSMFGroundTextures::LoadSquareTexturePersistent` (`SMFGroundTextures.cpp#L46-L47`, `#L590-L628`), `numBigTexX/Y`/`tileCount` (`SMFReadMap.cpp#L120-L125`), `SMFReadMap.cpp#L360-L426` (RGBA8 shading, RG16F normals, R32F height, SSMF).
    - **Рендер:** `SMFGroundDrawer.cpp#L29-L61` (`ROAM`, `GroundDetail`, `AdvMapShading`, deferred/combined, `MaxDynamicMapLights`), `BaseGroundDrawer.cpp#L7-L9` (LOD-масштабы отражений/преломления).
    - **Pathfinding:** `QTPFS/PathManager.cpp#L108-L176`, `PathManager.h#L181-L190`, `QTPFS/NodeLayer.cpp#L40-L84`, `MapInfo.cpp#L470-L478`, `PathDefines.h#L31-L38`; HAPFS `PathConstants.h#L30-L41`, `HAPFS/PathManager.cpp#L190-L216`; `ModInfo.cpp#L131-L140`; `ThreadPool.cpp#L44`.
    - **QuadField:** `QuadField.cpp#L74-L86`, резервирование векторов на потоки.
    - **Трава:** `SMFMapFile.cpp#L197-L201`, `SMFReadMap.cpp#L328-L342`.

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`: `rts/Map/ReadMap.cpp/.h`, `rts/Map/SMF/SMFReadMap.cpp/.h`, `SMFGroundTextures.cpp`, `SMFGroundDrawer.cpp`, `SMFMapFile.cpp`, `BaseGroundDrawer.cpp`, `rts/Sim/Path/QTPFS/*`, `HAPFS/*`, `rts/Map/MapInfo.cpp`, `rts/Sim/Misc/ModInfo.cpp`, `rts/Sim/Misc/QuadField.cpp`, `rts/System/Threading/ThreadPool.cpp`; ссылки на строки — в C++-блоке и тексте выше.

    Статус: структуры и факты — `VERIFIED_SOURCE`; численные оценки памяти/VRAM и производительности — `PARTIAL`.

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Map/BaseGroundDrawer.cpp#L7-L9`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BaseGroundDrawer.cpp#L7-L9)
    - [`rts/Map/BasicMapDamage.cpp#L228-L253`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L228-L253)
    - [`rts/Map/BasicMapDamage.cpp#L242-L252`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L242-L252)
    - [`rts/Map/MapInfo.cpp#L470-L478`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L470-L478)
    - [`rts/Map/ReadMap.cpp#L305-L377`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L305-L377)
    - [`rts/Map/ReadMap.cpp#L316-L339`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L316-L339)
    - [`rts/Map/ReadMap.h#L246-L280`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.h#L246-L280)
    - [`rts/Map/SMF/SMFGroundDrawer.cpp#L29-L61`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundDrawer.cpp#L29-L61)
    - [`rts/Map/SMF/SMFGroundDrawer.cpp#L33-L61`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundDrawer.cpp#L33-L61)
    - [`rts/Map/SMF/SMFGroundTextures.cpp#L342-L432`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L342-L432)
    - [`rts/Map/SMF/SMFGroundTextures.cpp#L46-L47`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L46-L47)
    - [`rts/Map/SMF/SMFGroundTextures.cpp#L590-L628`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L590-L628)
    - [`rts/Map/SMF/SMFGroundTextures.cpp#L92-L195`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L92-L195)
    - [`rts/Map/SMF/SMFMapFile.cpp#L197-L201`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L197-L201)
    - [`rts/Map/SMF/SMFReadMap.cpp#L120-L122`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L120-L122)
    - [`rts/Map/SMF/SMFReadMap.cpp#L328-L342`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L328-L342)
    - [`rts/Map/SMF/SMFReadMap.cpp#L360-L426`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L360-L426)
    - [`rts/Sim/Misc/ModInfo.cpp#L131`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L131)
    - [`rts/Sim/Misc/ModInfo.cpp#L131-L140`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L131-L140)
    - [`rts/Sim/Misc/QuadField.cpp#L74-L86`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.cpp#L74-L86)
    - [`rts/Sim/Path/HAPFS/PathConstants.h#L13-L18`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathConstants.h#L13-L18)
    - [`rts/Sim/Path/HAPFS/PathConstants.h#L30-L41`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathConstants.h#L30-L41)
    - [`rts/Sim/Path/HAPFS/PathManager.cpp#L190-L216`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L190-L216)
    - [`rts/Sim/Path/HAPFS/PathManager.cpp#L87-L124`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L87-L124)
    - [`rts/Sim/Path/QTPFS/PathDefines.h#L31-L38`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathDefines.h#L31-L38)
    - [`rts/Sim/Path/QTPFS/PathDefines.h#L38`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathDefines.h#L38)
    - [`rts/Sim/Path/QTPFS/PathManager.cpp#L108-L176`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L108-L176)
    - [`rts/Sim/Path/QTPFS/PathManager.cpp#L129-L133`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L129-L133)
    - [`rts/Sim/Path/QTPFS/PathManager.cpp#L64`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L64)
    - [`rts/Sim/Path/QTPFS/PathManager.h#L181-L190`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.h#L181-L190)
    - [`rts/System/Threading/ThreadPool.cpp#L44`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L44)

## Связанные материалы

- [maps/index.md](index.md) — обзор карт.
- [terrain-boundaries.md](terrain-boundaries.md) — требования к размерам и лимиты.
- [pathfinding/performance.md](../pathfinding/performance.md) — детальная производительность pathfinding.
- [terrain-deformation.md](terrain-deformation.md) — стоимость деформации и пересчётов.
- [heightmap-terrain.md](heightmap-terrain.md) — heightmap и `SmoothHeightMesh`.

## Следующий шаг

[Текстуры карты, вода и освещение →](texture-maps-water-lighting.md)
