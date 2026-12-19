# Производительность pathfinding

Что стоит денег в Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) при поиске пути и как настраивать. Численные оценки без измерений помечены `PARTIAL`; факты о лимитах/структурах — `VERIFIED_SOURCE`.

## 1. Выбор PFS

- `HAPFS` — по умолчанию (`modInfo.pathFinderSystem = HAPFS_TYPE`), три фиксированных уровня сетки, кэш оценок и heat map; соответствует классическому Spring-поведению ([ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L131-L139)).
- `QTPFS` — включается modrule `system.pathFinderSystem = 1` (значение читается как целое `GetInt`: `0` — HAPFS, `1` — QTPFS; `NOPFS=-1` для редактора) ([ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L193), [ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L411), [PFSTypes.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/PFSTypes.h#L6-L11)).

## 2. Лимиты поиска

| Параметр | Где | Default | Эффект |
|---|---|---|---|
| `MAX_SEARCHED_NODES` | HAPFS `PathConstants.h` | `65536` | Размер буфера узлов на поиск |
| `nodeLimits[n]` в `ArrangePath` | HAPFS `PathManager.cpp` | `65536 >> 3 = 8192` | Фактический лимит узлов на запрос в `ArrangePath` (все уровни) |
| `MAX_SEARCHED_NODES_ON_REFINE` | HAPFS `PathConstants.h` | `8000` | Лимит при уточнении `LowRes2MaxRes` |
| `MAXRES_SEARCH_DISTANCE` | HAPFS | `50` клеток | Макс. дистанция для max-res |
| `MEDRES_SEARCH_DISTANCE` | HAPFS | `200` клеток | Макс. дистанция для med-res |
| `pfRawDistMult` | HAPFS `ModInfo` | `1.25` | Raw path при `dist <= 50*1.25 = 62.5` клеток |
| `pfRawMoveSpeedThreshold` | HAPFS | `0.0` | Минимальный `speedMod` для raw-клеток |
| `qtMaxNodesSearched` | QTPFS `ModInfo` | `8192` | Абсолютный лимит узлов на направление поиска (вместе с map `maxNodesSearched`) |
| `qtMaxNodesSearchedRelativeToMapOpenNodes` | QTPFS `ModInfo` | `0.25` | Относительный лимит: `0.25 * openNodes` |
| `qtRefreshPathMinDist` | QTPFS `ModInfo` | `512` эльмов | Минимальная длина оставшегося пути для path repair |
| `pfs.qtpfsConstants.maxNodesSearched` | mapinfo | `0` | Доп. лимит из карты; берётся `max(с modInfo)` |
| `pfs.qtpfsConstants.maxRelativeNodesSearched` | mapinfo | `0` | Доп. относительный лимит; берётся `max(с modInfo)` |
| `pfRepathDelayInFrames` | ModInfo | `60` | Задержка перед перезапросом пути (`GroundMoveType::SlowUpdate`) |
| `pfRepathMaxRateInFrames` | ModInfo | `150` | Максимальная частота перезапросов |
| `pfUpdateRateScale` | ModInfo | `1.0` | Масштаб скорости обновления блоков QTPFS (`progressiveUpdates`) |
| `layersPerUpdate` | mapinfo QTPFS | `5` | Читается в `PathManager::InitStatic` в `LAYERS_PER_UPDATE`, но эта переменная в pinned commit нигде не используется (фактически мёртвая настройка — `VERIFIED_SOURCE`) |
| `maxTeamSearches` | mapinfo QTPFS | `25` | Читается в `MAX_TEAM_SEARCHES`, но переменная в pinned commit нигде не используется (`VERIFIED_SOURCE`) |

Источники: [HAPFS/PathConstants.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathConstants.h#L13-L36), [HAPFS/PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L281-L299), [ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L131-L139), [MapInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L460-L480), [QTPFS/PathSearch.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathSearch.cpp#L562-L571), [QTPFS/PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L360-L365), [QTPFS/PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L843-L866).

> Ключевой нюанс QTPFS (`VERIFIED_SOURCE`): лимит применяется только если `pathOwner != nullptr` (путь запрошен для юнита/фикчи). Для `Spring.RequestPath` (`caller == nullptr`, `immediateResult=true`) `nodeSearchLimit = INT_MAX`, т.е. Lua-запрос может обойти лимит и выполняться синхронно в вызывающем потоке — на большой карте это потенциально дорого ([QTPFS/PathSearch.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathSearch.cpp#L562-L571), [LuaPathFinder.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L249-L250)).

## 3. Потоки

- **HAPFS**: `pathFinderGroups = ThreadPool::GetNumThreads()`; создаётся `PATH_ALL_LEVELS * groups` объектов (`CPathFinder`+2×`CPathEstimator` на поток); каждый поток использует свои буферы состояния/heat/extra costs ([HAPFS/PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L87-L129), [HAPFS/PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L190-L210)). Число потоков ThreadPool задаётся `WorkerThreadCount` (default `-1`, авто; 0 = safemode/main thread) ([ThreadPool.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L44), [ThreadPool.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L109-L135)).
- **QTPFS**: `Update` выполняет обновление слоёв (`for_mt`) и фоновые поиски (`for_mt_background`); число потоков — также `ThreadPool::GetNumThreads()` ([QTPFS/PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L826-L866), [QTPFS/PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L1159-L1170)).
- **`PathingThreadCount`** (`CONFIG(int, PathingThreadCount).defaultValue(0)`) объявлен в `QTPFS/PathManager.cpp`, но в pinned commit **не используется**: локальная функция `GetNumThreads()` (читающая его) нигде не вызывается, а все места используют `ThreadPool::GetNumThreads()`. `VERIFIED_SOURCE` по grep; настройка является «мёртвой» (`PARTIAL` — возможно, будет задействована в других версиях). Для управления числом потоков используйте `WorkerThreadCount` ThreadPool.
- `pathFinderUpdateRateScale`/`pfUpdateRateScale` (modrule) масштабирует число обновляемых блоков QTPFS за кадр ([QTPFS/PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L843-L866)).

## 4. Память

- **HAPFS**:
  - `CPathEstimator` хранит массивы `nodeMask`, `nodeLinksObsoleteFlags`, `fCost`, `gCost`, `extraCosts` на блоки; `CPathFinder` — на клетки/узлы. Точный объём зависит от размера карты и числа потоков (`pathFinderGroups`), т.к. у каждого потока свой набор `maxResPF`/`medResPE`/`lowResPE` (`GetMemFootPrint` у `PathNodeStateBuffer`, [HAPFS/PathDataTypes.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathDataTypes.h#L178-L190), [HAPFS/PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L96-L124)). Оценка `PARTIAL`.
  - Heat map: `hmapx * hmapy` записей (`{value, ownerID}`), т.е. ~1/4 клеток heightmap ([HAPFS/PathHeatMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathHeatMap.cpp#L22-L43)).
  - Flow map: `mapx/32 * mapy/32` ячеек (при создании), но обновление отключено → память выделяется минимально/фиктивно (`PARTIAL`; векторы в `#if 0`).
  - Кэш путей `CPathCache` (2 шт. — synced/unsynced) + zip-файлы в `cache/paths` ([HAPFS/PathingState.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathingState.cpp#L49-L57), [HAPFS/PathingState.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathingState.cpp#L263-L264)).
- **QTPFS**:
  - `nodeLayers` — по одному quadtree на каждый `MoveDef`; `POOL_TOTAL_SIZE = (1024*1024)/2 = 524288` — размер массива `nodeIndcs` (пула индексов узлов) на слой ([QTPFS/PathDefines.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathDefines.h#L40), [QTPFS/NodeLayer.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/NodeLayer.cpp#L55-L84)).
  - Каждый узел хранит `moveCostAvg`/бины/индексы; `curSpeedMods`/`curSpeedBins` временные на слой (`QTPFS_MAX_NODE_SIZE² = 4096` записей) ([QTPFS/NodeLayer.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/NodeLayer.cpp#L75-L76)).
  - Память растёт как `O(numMoveDefs × узлы × потоки)`; число потоков влияет на временные структуры. Оценка `PARTIAL`.
  - `pathCache.dirtyPaths` и `nodeLayersMapDamageTrack.damageQueue` — пропорционально изменениям карты и числу путей.
  - `PathManager::GetMemFootPrint` суммирует память (можно использовать для диагностики) — см. [QTPFS/PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L510-L530) (ориентировочно; точный расчёт в коде).

## 5. Что дороже всего на практике

1. **Число уникальных `MoveDef`**: в QTPFS на каждый — свой слой и quadtree; в HAPFS — оценки/буферы на все MoveDef. Большие футпринты (большие `footprintX/Z`) увеличивают проверяемую область и число блокирующих клеток ([QTPFS/PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L397-L425)).
2. **Частые `TerrainChange`**: взрывы/строительство/создание фич вызывают `TerrainChange`; QTPFS помечает блоки 16×16 и пересчитывает узлы порциями, HAPFS — блоки оценщиков. Частый `RecalcArea` в Lua на большой площади — самый простой способ получить просадки. См. [maps/terrain-deformation.md](../maps/terrain-deformation.md), [maps/performance.md](../maps/performance.md#4-pathfinding).
3. **Одновременные запросы многих юнитов**: в HAPFS синхронизированные запросы обрабатываются пачкой в `CPathManager::Update` (многопоточно, с общим `pathMapUpdate`); в QTPFS фоновые поиски идут через `for_mt_background`. Массовые приказы большой армии в один кадр создают пик.
4. **`Spring.RequestPath` в Lua**: синхронный `immediateResult`; в QTPFS без лимита узлов. Не вызывайте его каждый кадр для каждого юнита — кэшируйте пути/интервал.
5. **QTPFS path sharing/repair**: ключи хешируются по source/target квадам; повреждение пути сдвигает `autoRepathTrigger` и перестраивает только нужную часть, что дешевле полного поиска, но на большом числе путей всё равно затратно ([QTPFS/PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L1000-L1039), [QTPFS/PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L868-L932)).

## 6. Практические рекомендации

- Оставляйте **HAPFS по умолчанию** для обычных карт: фиксированные лимиты и проверенная экстраполяция; heat map можно включить (`heatMapping=true` для MoveDef + `heatProduced`/`heatMod`), но помните, что heat влияет только на max-res PF HAPFS.
- **QTPFS** выбирайте для карт с разнородным рельефом/узкими проходами и большими армиями, но следите за `numMoveDefs` и `maxNodesSearched`; `preferShortestPath=true` у MoveDef отключает дробление узлов ниже 16 клеток (`wantSplit &= !UseShortestPath()`) и меняет качество/стоимость ([QTPFS/Node.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/Node.cpp#L616-L620)).
- Настраивайте `pfs.qtpfsConstants.minNodeSizeX/Z` (8 по умолчанию): увеличение до 16 уменьшает число узлов, но ухудшает точность проходимости для мелких футпринтов ([MapInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L472-L479), [QTPFS/Node.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/Node.cpp#L202-L207)).
- Увеличивайте `WorkerThreadCount` осознанно: HAPFS создаёт по копии pathfinder'ов на поток (память линейно растёт); QTPFS параллелит обновления и поиски через ThreadPool. `PathingThreadCount` в этой версии не работает для QTPFS (`VERIFIED_SOURCE`).
- Уменьшайте частоту `pfRepathDelayInFrames`/`pfRepathMaxRateInFrames` с осторожностью: меньшее значение = быстрее реакция на препятствия, но больше запросов; `pfUpdateRateScale` < 1 замедляет обновление карты QTPFS (меньше нагрузка, дольше устаревшие узлы) ([ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L134-L135), [QTPFS/PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L843-L857)).
- `Spring.SetPathNodeCosts` — только HAPFS. Проверяйте результат (`boolean`) и не рассчитывайте на оверлеи под QTPFS.
- Для Lua-скриптов: `Spring.RequestPath` вызывайте не каждый кадр; кэшируйте результат или используйте `Spring.GetUnitEstimatedPath(unitID)` для чтения уже существующего пути ground-юнита (работает только для `CGroundMoveType`) ([LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5893-L5910)).

## 7. Чего здесь нет

- Нет публичных счётчиков производительности pathfinding в Lua (`Spring.GetPathFinder*` отсутствуют; `GetNumQueuedUpdates` — внутренний вызов для отладки/оверлея) (`UNSUPPORTED` для Lua-метрик). `PARTIAL` — проверка по `inventory/lua-api.json` и `LuaSyncedRead.cpp`.
- Нет официального API для очистки кэша PFS; файлы кэша HAPFS можно удалить вручную из каталога `cache/paths` (путь зависит от платформы, см. `FileSystem::GetCacheDir()`), но это не рекомендуется делать во время игры (`PARTIAL`).
- Время поиска/обновления не измерялось в рамках этой документации; все оценки производительности — качественные (`PARTIAL`).
