# Алгоритмы HAPFS и QTPFS

Страница подробно разбирает два алгоритма поиска пути Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): `HAPFS` (по умолчанию) и `QTPFS`. Это технический справочник: сначала — краткое сравнение и практическая проверка, затем — уровни, лимиты, кэш, heat map, quadtree и path repair.

## Что это такое

Оба алгоритма реализуют интерфейс `IPathManager` и ищут путь для наземного юнита (`MoveDef`):

- **HAPFS** — иерархический A* по трём фиксированным сеткам (низкое/среднее/максимальное разрешение) с оценщиками, кэшем путей и heat map.
- **QTPFS** — поиск по quadtree-слоям (по одному на `MoveDef`) с двунаправленным A*/Dijkstra, частичными поисками, переиспользованием путей и ремонтом после изменения рельефа.

## Зачем это нужно

Выбор и настройка алгоритма влияют на:

- скорость поиска и память на больших картах и больших армиях;
- качество маршрутов в узких проходах и на разнородном рельефе;
- доступность расширений: heat map, extra costs (`SetPathNodeCosts`) и направленной стоимости работают только в HAPFS; `preferShortestPath` — только в QTPFS;
- поведение при деформации рельефа (в QTPFS — инкрементальное обновление и path repair).

## Практическая проверка

### Переключить алгоритм

`system.pathFinderSystem` в `gamedata/modrules.lua`: `0` — HAPFS (по умолчанию), `1` — QTPFS, `-1` — null/редактор. Можно также использовать команду/настройку лобби, если мод её пробрасывает.

```lua
return {
    system = {
        pathFinderSystem = 1, -- 1 = QTPFS
    },
}
```

### Проверить путь и лимиты из Lua

```lua
-- Прямой синхронный запрос пути (иллюстрация, PARTIAL)
local path = Spring.RequestPath("ground_small", 512, 100, 512, 2048, 100, 2048, 16)
if path then
    local pts = path:GetPathWayPoints()
    Spring.Echo("waypoints:", #pts)
else
    Spring.Echo("path not found")
end

-- Extra costs работают только под HAPFS
local ok = Spring.SetPathNodeCosts(0) -- overlay 0
Spring.Echo("SetPathNodeCosts(0):", ok)
```

Ожидаемое поведение: под HAPFS `SetPathNodeCosts` возвращает `true` (если оверлей 0 инициализирован/поддерживается), под QTPFS — `false`, а `Spring.GetPathNodeCost` возвращает `0`. Подробный тест достижимости — через `GetUnitEstimatedPath(unitID)` для движущегося наземного юнита.

### Проверить в игре

1. Запустите карту с препятствиями, создайте наземный юнит и отдайте приказ за препятствие.
2. Сравните поведение при `pathFinderSystem = 0` и `1`: маршруты могут отличаться (HAPFS учитывает направленную стоимость при `allowDirectionalPathing`, QTPFS — `preferShortestPath`).
3. Деформируйте рельеф на пути (`Spring.AdjustHeightMap`) и проверьте, что путь перестраивается без зависаний; в `infolog.txt` не должно быть ошибок/гонок pathfinder.

## HAPFS (по умолчанию)

### Три уровня разрешения

`CPathManager` (HAPFS) держит три уровня:

| Уровень | Класс | Блок (клеток heightmap) | Дистанция поиска | Лимит узлов |
|---|---|---:|---:|---:|
| `PATH_MAX_RES` (max) | `CPathFinder` | 1 | `MAXRES_SEARCH_DISTANCE = 50` клеток | `MAX_SEARCHED_NODES_PF = 65536` |
| `PATH_MED_RES` (med) | `CPathEstimator` | 16 (`MEDRES_PE_BLOCKSIZE`) | `MEDRES_SEARCH_DISTANCE = 200` клеток | `MAX_SEARCHED_NODES_PE = 65536` |
| `PATH_LOW_RES` (low) | `CPathEstimator` | 32 (`LOWRES_PE_BLOCKSIZE`) | без ограничения (fallback) | `MAX_SEARCHED_NODES_PE = 65536` |

- Узлы сетки расположены с шагом `PATH_NODE_SPACING = 2` клетки heightmap (16 эльмов); узлы имеют до 8 направлений; при `allowDirectionalPathing` стоимость перехода зависит от направления (хранятся все 8 направлений), иначе — симметричные 4 (`GetBlockVertexOffset`).

### Выбор уровня и уточнение

`IssuePathRequest` → `ArrangePath`:

1. `heurGoalDist2D = Heuristic(старт) + |goal.y - start.y| / SQUARE_SIZE` (эвристика 2D + перепад высоты).
2. Если `heurGoalDist2D <= MAXRES_SEARCH_DISTANCE * modInfo.pfRawDistMult` (`pfRawDistMult = 1.25` → ~62.5 клетки) — делается **raw path search** (`cpfDef.AllowRawPathSearch(true)`), прямой поиск `DoRawSearch` в `CPathFinder` (обходит стены по прямой, `MoveDef::DoRawSearch`).
3. Если raw не дал `IPath::Ok`, перебираются уровни от max к low, пропуская те, чья дистанция меньше `heurGoalDist2D`:
   - max: дистанция ≤ 50; med ≤ 200; low — всегда.
   - берётся лучший результат (`GEQ` предпочтительнее).
   - Для каждого уровня `nodeLimits[n] = MAX_SEARCHED_NODES_* >> 3` (8192 узла) при поиске `ArrangePath`; глобальный массив — 65536, фактический лимит на запрос — 8192.
4. Если полного пути нет и `heurGoalDist2D > 200`, выполняется финальная fallback-поиск на med-уровне без ограничений дистанции.
5. `MultiPath` хранит `lowResPath`, `medResPath`, `maxResPath`; `ArrangePath` уточняет сегменты: `LowRes2MaxRes` отрезает нижние точки, пока расстояние до следующей точки `< MAXRES_SEARCH_DISTANCE_EXT = 50*0.4*SQUARE_SIZE = 20*SQUARE_SIZE`, и запускает max-res поиск до оставшейся цели с лимитом `MAX_SEARCHED_NODES_ON_REFINE = 8000`.
6. `NextWayPoint`:
   - если `searchResult == Unitialized` — возвращает временную точку впереди юнита с `y = -1`;
   - ест точки `maxResPath.path` (с конца, т.к. путь хранится в обратном порядке), пока следующая точка ближе `radius` к `callerPos`;
   - при необходимости уточнения (`extendMaxResPath && !synced`) — синхронное уточнение; при `synced` — ставит в очередь фоновое расширение (`PathSearch` + `PathExtension`).

### Очередь запросов и кэш

- `RequestPath` с `synced && !immediateResult`: если у `caller` уже есть активный `PathSearch`, новый `MultiPath` заменяет существующий и использует тот же `pathID`; иначе создаётся `PathSearch` и путь со статусом `Unitialized` (юнит получает временную точку). `immediateResult` или `!synced` — `IssuePathRequest` сразу.
- `Update()`: отдельно обновляет heat map, выбирает приоритетный путь обновления состояния (`pathStateWorkloadRatio`) и в многопоточной секции выполняет все `PathSearch` (через `IssuePathRequest` или `ExpandCurrentPath`), затем удаляет сущности поиска.
- `CPathCache` — кэш путей по блокам (`pathCache[synced]`) для med/low-оценщиков; `PathingState` поддерживает кэш и (в `SavePathCacheForPathId`) продвигает пути текущего кадра; файлы кэша лежат в `cache/paths/<map>.<pe|pe2>-<hash>.zip`.
- `TerrainChange` вызывает `MapChanged` у med/low оценщиков; `Update` пересчитывает блоки порциями (`SQUARES_TO_UPDATE = 8000`) и обновляет вершины/heat.

### Heat map (только HAPFS, только max-res PF)

- Размер heat map — `mapDims.hmapx × mapDims.hmapy` (1 запись на 2×2 клетки heightmap, `xscale = zscale = 1`).
- `PathManager::UpdatePath(owner, pathID)` каждый кадр вызывает `pathHeatMap->AddHeat(owner, this, pathID)`.
- `AddHeat`:
  - если `!owner->moveDef->heatMapping` (default **false**) — выход;
  - получает `pathSquares` детального пути (узлы с шагом 2 клетки);
  - распределяет heat: i-й точке (от начала к концу) `((N-i)/N) * heatProduced`; в клетку пишется максимум (`value > текущего`), запоминается `ownerID`.
  - `heatProduced` default `GAME_SPEED*2 = 60`, `heatMod` default `(1/(GAME_SPEED*2))*0.25 = 1/240 ≈ 0.004167`.
- `GetHeatCost(x, z, md, ownerID)`: если `!md.heatMapping` → 0; если `heatMap[idx].ownerID != ownerID` → `md.heatMod * value`, иначе 0 (свой след не мешает). Затухание: `PathHeatMap::Update()` делает `++heatMapOffset`, значение хранится как `heat + offset`; `GetHeatCost` вычисляет `val = (offset >= storedValue) ? 0 : storedValue - offset`. Эффективный heat уменьшается на 1 за вызов `Update` (раз в кадр из `CPathManager::Update`), поэтому `heatProduced = 60` даёт след ~60 кадров (2 с).
- В `CPathFinder::PathNode::GetCost` heatCost применяется только если `pfDef.testMobile`: множитель `(1 + heatCost) * directionCost / speedMod + extraCost`.
- В PE (`PathEstimator.cpp`) heatCost не используется, только `extraCost`.

### Flow map (фактически отключён)

- `PathFlowMap` инициализируется (`PATH_FLOWMAP_XSCALE = 32`, масштаб 1/32 карты), но `PathFlowMap::Update()` сразу `return;` (остальной код в `#if 0`).
- В `PathManager::Update`/`UpdatePath` вызовы `pathFlowMap->Update()`/`AddFlow` закомментированы; в `PathFinder.cpp` и `PathEstimator.cpp` `flowCost` закомментирован.
- `MoveDef.flowMapping`/`flowMod` парсятся, но на стоимость пути в pinned commit не влияют. Статус: `VERIFIED_SOURCE` (поля существуют, логика отключена).

### Extra costs / Lua overlay

- `SetNodeExtraCosts(costs, sizex, sizez, synced)` проверяет `1 <= sizex <= mapDims.mapx`, `1 <= sizez <= mapDims.mapy`, затем устанавливает оверлей во всех копиях max-res PF и в общих med/low буферах через `PathNodeStateBuffer::SetNodeExtraCosts`.
- `GetNodeExtraCost(x,z,synced)` читает из max-res буфера текущего потока; координаты — клетки heightmap (`xhm/zhm`), внутри буфера индекс масштабируется по `dsf = mr/er[synced]` или `ps`.
- `GetNodeExtraCosts(synced)` возвращает сам указатель активного оверлея (не копию).
- Стоимость в PF: `nodeCost = (1 + heatCost) * dirCost / speedMod + extraCost`; в PE: `nodeCost = vertexCost + extraCost`.

## QTPFS

### Слои и quadtree

- На каждый `MoveDef` создаётся `NodeLayer`: `pathCache.Init(numMoveDefs); nodeLayers.resize(numMoveDefs)`.
- Корневой размер выбирается как наибольшая степень двойки ≤ `QTPFS_MAX_NODE_SIZE = 64`, делящая размеры карты; минимум `QTPFS_BAD_ROOT_NODE_SIZE = 32` (если нет — предупреждение).
- Параметры `mapinfo.lua` `pfs.qtpfsConstants`:
  - `minNodeSizeX = 8`, `minNodeSizeZ = 8` — минимальный размер листа (в клетках; `QTNode::InitStatic` clamp ≥ 1);
  - `maxNodeDepth = 16` — максимальная глубина quadtree (`MAX_DEPTH`);
  - `numSpeedModBins = 10`, `minSpeedModVal = 0`, `maxSpeedModVal = 2` — бины средней скорости для стоимости узла;
  - `layersPerUpdate = 5`, `maxTeamSearches = 25` — читаются в `PathManager::InitStatic` в статические `LAYERS_PER_UPDATE`/`MAX_TEAM_SEARCHES`, но в pinned commit эти переменные больше нигде не используются (фактически не влияют на алгоритм — `VERIFIED_SOURCE` по grep);
  - `maxNodesSearched = 0`, `maxRelativeNodesSearched = 0` — дополнительные лимиты (по умолчанию 0 → используются modrule-значения);
  - `QTPFS_MAP_DAMAGE_SIZE = 16` клеток — размер блока изменений карты.
- Узел дробится, если разброс проходимости/скорости внутри превышает допустимый; `needSplit |= (xsize() > QTPFS_MAP_DAMAGE_SIZE)`; `wantSplit &= (xsize() > 16) && !UseShortestPath()`.
- `preferShortestPath` включается в `NodeLayer::Init`: `useShortestPath = md->preferShortestPath` (QTPFS `AllowShortestPath() = true`).
- `AllowDirectionalPathing()` QTPFS не переопределяет → `false`; `MoveDef.allowDirectionalPathing` сбрасывается в `MoveDefHandler::PostSimInit`.
- `QTNode` хранит `moveCostAvg`, бины скорости, флаги open/closed/exit-only; полностью закрытый узел получает `QTPFS_POSITIVE_INFINITY`, частично закрытый — `QTPFS_CLOSED_NODE_COST * (numClosedSquares / area)`.

### Поиск пути

- Типы поиска: `PATH_SEARCH_ASTAR = 0`, `PATH_SEARCH_DIJKSTRA = 1`; `QueueSearch` создаёт поиск с `PATH_SEARCH_ASTAR` (эвристика с учётом max/mean speed modifier слоя через `PathSpeedModInfoSystem`).
- **Двунаправленный поиск** (`SEARCH_FORWARD`/`SEARCH_BACKWARD`, `fwd`/`bwd` в `PathSearch`), с ранним выходом при встрече; `nodeSearchLimit`:
  - если есть `pathOwner` (юнит): `absoluteLimit = max(MAP_MAX_NODES_SEARCHED, modInfo.qtMaxNodesSearched)`, `relativeLimit = nodeLayer->GetNumOpenNodes() * max(MAP_RELATIVE_MAX_NODES_SEARCHED, modInfo.qtMaxNodesSearchedRelativeToMapOpenNodes)`, `nodeSearchLimit = max(absoluteLimit, relativeLimit) >> 1` на каждое направление;
  - если `pathOwner == nullptr` (например, `Spring.RequestPath`): `nodeSearchLimit = INT_MAX` — без ограничения.
- **Partial searches** (`#define QTPFS_SUPPORT_PARTIAL_SEARCHES`): если полный путь не найден, возвращается частичный до ближайшего достижимого узла; `CurrentWaypointIsUnreachable`/`NextWayPointIsUnreachable` сообщают об этом (`IsFullPath() == false`).
- **Path repair**: при изменении рельефа путь не пересчитывается с нуля, если можно сохранить «чистую» часть (`GetFirstNodeIdOfCleanPath`), поиск ограничивается областью повреждения; `doPathRepair` проверяет длину оставшегося пути ≥ `modInfo.qtRefreshPathMinDist` (default `512`).
- **Path sharing**: полные пути с одинаковым хешем (source/target quad) разделяются через `SharedPathChain`/`sharedPaths`; частичные — через `PartialSharedPathChain`/`partialSharedPaths` (`QTPFS_SHARE_PATH_MIN_SIZE = 2`, `MAX_SIZE = 16`, partial max 32).
- **Сглаживание**: при `QTPFS_SMOOTH_PATHS` после трассировки вызывается `SmoothPath` (не более `QTPFS_MAX_SMOOTHING_ITERATIONS = 1` итерации, точки сдвигаются к середине сегментов).
- **Raw path**: при коротких запросах может выполняться прямой тест (`rawPathCheck`), без обычного поиска; при успехе путь создаётся из 2 точек; иначе выполняется обычный поиск.
- **Временные точки**: пока запрос в `PendingPathRequestDetails` (внешний registry, т.е. запрос на фоне) или путь помечен `PathIsTemp`, `NextWayPoint` возвращает точку на `SQUARE_SIZE` в сторону цели с `y = -1`; после готовности живого пути `NextWayPoint` пропускает точки, если юнит уже продвинулся (`nextPointIndex == 1` и точки впереди/позади), и срабатывает `repathTrigger` при приближении к повреждённому участку.

### Запросы, очередь, кэш и dirty paths

- `RequestPath` → `QueueSearch`; если `immediateResult` и `pathID != 0` — `ExecuteImmediateSearch` (поиск выполняется сразу, `object == nullptr` обязателен, `assert(object == nullptr)`), затем возвращает `pathID` (или `0` при неудаче).
- Обычный синхронизированный запрос от юнита идёт в `externalRegistry` как `PendingPathRequestDetails`/`PathIsTemp`, а затем `RequestPathInternalSystem` и фоновые задачи (`for_mt_background`) выполняют `ProcessPathSearch`; результат синхронизируется через `SyncUpdatedPathsSystem`.
- `TerrainChange` → `MapChanged`: для каждого слоя помечает блоки `DAMAGE_MAP_BLOCK_SIZE` (16 клеток) в `damageQueue`; в `Update` обновляется до 16 блоков на слой за кадр (`progressiveUpdates` с `modInfo.pfUpdateRateScale`); затем `pathCache.MarkDeadPaths(re, nodeLayer)` помечает затронутые пути (`PathIsDirty`), удаляет их из sharing, ставит auto-repath trigger; `QueueDeadPathSearches` перезапрашивает dirty-пути, распределяя их по `pathsToUpdate / GAME_SPEED` за кадр.
- `PathUpdated(pathID)` возвращает `path->GetNumPathUpdates() > 0`; `ClearPathUpdated` сбрасывает счётчик (вызывается `CGroundMoveType` при обработке `PathUpdated`).
- `GetPathWayPoints` QTPFS возвращает `points = path->GetPoint(0..n-1)`, а `starts` — три нуля (`resize(3,0)`), чтобы сохранить совместимость с tri-layer форматом; `LuaPathFinder::PushPathNodes` прибавляет 1 к `starts`.
- Extra costs: `QTPFS::PathManager` не переопределяет `SetNodeExtraCosts`/`SetNodeExtraCost`/`GetNodeExtraCost(s)` → base `IPathManager` возвращает `false`/`0.0f`/`nullptr`.

## Сравнение и ограничения

| Аспект | HAPFS | QTPFS |
|---|---|---|
| Точность | Сетка 2 клетки; три уровня | Адаптивный quadtree; узлы до 8×8 или крупнее |
| Предсказуемость | Фиксированные лимиты 8192 узлов на запрос (в `ArrangePath`), 65536 массив | Лимит зависит от `maxNodesSearched`/`maxRelativeNodesSearched` и числа открытых узлов слоя |
| Динамические препятствия | Перестраивает вершины/блоки по `TerrainChange` | Обновляет узлы блоками 16×16 и помечает пути dirty |
| Extra costs | Да (HAPFS-only) | Нет (base no-op) |
| Heat/Flow | Heat только max-res при `heatMapping = true`; flow отключён | Нет |
| Дорогие карты | Память O(map cells) × PFS-копии; evaluation кэш | Память O(MoveDef × узлы); может быть большой при многих `MoveDef`/сложном рельефе |
| Потоки | `ThreadPool::GetNumThreads()` копий pathfinder'ов, каждый поток имеет свои буферы | ThreadPool `for_mt_background`, слои обновляются параллельно |

- `VERIFIED_SOURCE`: HAPFS `pathFinderGroups = ThreadPool::GetNumThreads()`; QTPFS тоже использует `ThreadPool::GetNumThreads()` в `Init/Update`, а `CONFIG(int, PathingThreadCount)` и локальная `GetNumThreads()` в `QTPFS/PathManager.cpp` объявлены, но в этом commit не используются. Т.е. `PathingThreadCount` в pinned commit не влияет на QTPFS (вероятно, наследие/незавершённая настройка) — `PARTIAL`.
- HAPFS `PathCache` использует zip-файлы в каталоге кэша; их можно удалить для сброса (`RemoveCacheFile`), но формат/версия завязаны на `PATHESTIMATOR_VERSION` и хеш движка. `PARTIAL` — конкретные условия инвалидации не проверялись полностью.
- QTPFS `PathSearch` — сложная система с partial/path repair/path sharing; некоторые ветки в коде помечены комментариями об известных проблемах/гонках (`race condition`, например `tryPathRepair` в `BeginSearch`) — поведение может отличаться в редких случаях (`PARTIAL`).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `Spring.SetPathNodeCosts` возвращает `false`, `GetPathNodeCost` = 0 | Включён QTPFS — extra costs не реализованы | Переключитесь на HAPFS (`pathFinderSystem = 0`) |
| `allowDirectionalPathing` не действует | QTPFS сбрасывает флаг в `PostSimInit`; он поддерживается только HAPFS | Используйте HAPFS |
| `preferShortestPath` не действует | HAPFS не поддерживает shortest path (`AllowShortestPath() = false`) | Используйте QTPFS |
| `layersPerUpdate`/`maxTeamSearches` не влияют на QTPFS | Переменные читаются, но в pinned commit не используются | Настраивайте `pfUpdateRateScale`, `minNodeSizeX/Z`, лимиты узлов |
| `PathingThreadCount` не меняет потоки | Настройка объявлена, но не используется | Управляйте `WorkerThreadCount` (ThreadPool) |
| QTPFS-поиск из `Spring.RequestPath` подвешивает игру на большой карте | `owner == nullptr` → `nodeSearchLimit = INT_MAX`, поиск синхронный | Не вызывайте `RequestPath` каждый кадр; кэшируйте; для юнитов пути идут через синхронный/фоновый механизм с лимитами |
| Heat map не влияет на путь | `heatMapping` выключен у `MoveDef` (default `false`) или используется QTPFS/PE | Включите `heatMapping = true` для HAPFS; помните, что heat действует только в max-res PF |
| Пути «зависают» после изменения карты | QTPFS обновляет блоки порциями, HAPFS пересчитывает оценщики; кэш может быть устаревшим | Подождите; проверьте `pfUpdateRateScale`; при необходимости очистите кэш HAPFS вне игры |

## Технические подробности

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - HAPFS: [PathConstants.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathConstants.h#L11-L121), [PathManager.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.h#L115-L177), [PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L44-L1050), [PathFinder.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathFinder.cpp#L380-L412), [PathEstimator.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathEstimator.cpp#L486-L502), [PathHeatMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathHeatMap.cpp#L22-L112), [PathFlowMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathFlowMap.cpp#L36-L84), [PathCache.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathCache.cpp#L18-L139), [PathingState.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathingState.cpp#L49-L57), [PathDataTypes.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathDataTypes.h#L178-L231).
    - QTPFS: [PathManager.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.h#L51-L96), [PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L64-L2032), [PathEnums.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathEnums.h#L39-L42), [PathDefines.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathDefines.h#L7-L40), [PathSearch.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathSearch.cpp#L167-L571), [Node.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/Node.cpp#L202-L657), [NodeLayer.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/NodeLayer.cpp#L40-L84), [PathCache.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathCache.cpp#L47-L90).
    - Общее: [IPathManager.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/IPathManager.h#L16-L184), [ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L131-L145), [MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L169-L176), [MapInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L460-L480), [LuaPathFinder.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L118-L458).

    Статус: алгоритмы, лимиты и поведение — `VERIFIED_SOURCE` по коду pinned commit; примеры — `PARTIAL`.

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Lua/LuaPathFinder.cpp#L76-L113`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L76-L113)
    - [`rts/Map/MapInfo.cpp#L478-L479`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L478-L479)
    - [`rts/Sim/Misc/ModInfo.cpp#L137-L139`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L137-L139)
    - [`rts/Sim/Misc/ModInfo.cpp#L138`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L138)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L257-L271`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L257-L271)
    - [`rts/Sim/Path/HAPFS/PathConstants.h#L11-L41`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathConstants.h#L11-L41)
    - [`rts/Sim/Path/HAPFS/PathConstants.h#L173-L190`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathConstants.h#L173-L190)
    - [`rts/Sim/Path/HAPFS/PathConstants.h#L23-L28`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathConstants.h#L23-L28)
    - [`rts/Sim/Path/HAPFS/PathConstants.h#L35-L36`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathConstants.h#L35-L36)
    - [`rts/Sim/Path/HAPFS/PathConstants.h#L38-L39`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathConstants.h#L38-L39)
    - [`rts/Sim/Path/HAPFS/PathConstants.h#L40-L41`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathConstants.h#L40-L41)
    - [`rts/Sim/Path/HAPFS/PathConstants.h#L44-L121`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathConstants.h#L44-L121)
    - [`rts/Sim/Path/HAPFS/PathDataTypes.h#L195-L210`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathDataTypes.h#L195-L210)
    - [`rts/Sim/Path/HAPFS/PathDataTypes.h#L226-L231`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathDataTypes.h#L226-L231)
    - [`rts/Sim/Path/HAPFS/PathEstimator.cpp#L486-L498`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathEstimator.cpp#L486-L498)
    - [`rts/Sim/Path/HAPFS/PathEstimator.cpp#L496`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathEstimator.cpp#L496)
    - [`rts/Sim/Path/HAPFS/PathEstimator.cpp#L497-L498`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathEstimator.cpp#L497-L498)
    - [`rts/Sim/Path/HAPFS/PathFinder.cpp#L405-L412`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathFinder.cpp#L405-L412)
    - [`rts/Sim/Path/HAPFS/PathFinder.cpp#L406`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathFinder.cpp#L406)
    - [`rts/Sim/Path/HAPFS/PathFinder.cpp#L409-L410`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathFinder.cpp#L409-L410)
    - [`rts/Sim/Path/HAPFS/PathFlowMap.cpp#L36-L46`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathFlowMap.cpp#L36-L46)
    - [`rts/Sim/Path/HAPFS/PathFlowMap.cpp#L81-L84`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathFlowMap.cpp#L81-L84)
    - [`rts/Sim/Path/HAPFS/PathHeatMap.cpp#L71-L73`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathHeatMap.cpp#L71-L73)
    - [`rts/Sim/Path/HAPFS/PathHeatMap.cpp#L88-L112`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathHeatMap.cpp#L88-L112)
    - [`rts/Sim/Path/HAPFS/PathHeatMap.h#L30-L42`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathHeatMap.h#L30-L42)
    - [`rts/Sim/Path/HAPFS/PathManager.cpp#L1011-L1035`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L1011-L1035)
    - [`rts/Sim/Path/HAPFS/PathManager.cpp#L1037-L1050`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L1037-L1050)
    - [`rts/Sim/Path/HAPFS/PathManager.cpp#L195-L210`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L195-L210)
    - [`rts/Sim/Path/HAPFS/PathManager.cpp#L281-L403`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L281-L403)
    - [`rts/Sim/Path/HAPFS/PathManager.cpp#L288-L299`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L288-L299)
    - [`rts/Sim/Path/HAPFS/PathManager.cpp#L431-L479`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L431-L479)
    - [`rts/Sim/Path/HAPFS/PathManager.cpp#L44-L50`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L44-L50)
    - [`rts/Sim/Path/HAPFS/PathManager.cpp#L481-L526`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L481-L526)
    - [`rts/Sim/Path/HAPFS/PathManager.cpp#L528-L574`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L528-L574)
    - [`rts/Sim/Path/HAPFS/PathManager.cpp#L601-L608`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L601-L608)
    - [`rts/Sim/Path/HAPFS/PathManager.cpp#L629-L695`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L629-L695)
    - [`rts/Sim/Path/HAPFS/PathManager.cpp#L638-L645`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L638-L645)
    - [`rts/Sim/Path/HAPFS/PathManager.cpp#L697-L730`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L697-L730)
    - [`rts/Sim/Path/HAPFS/PathManager.cpp#L765-L816`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L765-L816)
    - [`rts/Sim/Path/HAPFS/PathManager.cpp#L779-L854`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L779-L854)
    - [`rts/Sim/Path/HAPFS/PathManager.cpp#L785`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L785)
    - [`rts/Sim/Path/HAPFS/PathManager.cpp#L856-L864`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L856-L864)
    - [`rts/Sim/Path/HAPFS/PathManager.cpp#L862`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L862)
    - [`rts/Sim/Path/HAPFS/PathManager.cpp#L867-L940`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L867-L940)
    - [`rts/Sim/Path/HAPFS/PathManager.cpp#L87-L92`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L87-L92)
    - [`rts/Sim/Path/IPathManager.h#L176-L179`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/IPathManager.h#L176-L179)
    - [`rts/Sim/Path/IPathManager.h#L29`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/IPathManager.h#L29)
    - [`rts/Sim/Path/QTPFS/Node.cpp#L202-L207`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/Node.cpp#L202-L207)
    - [`rts/Sim/Path/QTPFS/Node.cpp#L598-L610`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/Node.cpp#L598-L610)
    - [`rts/Sim/Path/QTPFS/Node.cpp#L612-L621`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/Node.cpp#L612-L621)
    - [`rts/Sim/Path/QTPFS/NodeLayer.cpp#L78-L79`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/NodeLayer.cpp#L78-L79)
    - [`rts/Sim/Path/QTPFS/PathDefines.h#L10-L21`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathDefines.h#L10-L21)
    - [`rts/Sim/Path/QTPFS/PathDefines.h#L26-L27`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathDefines.h#L26-L27)
    - [`rts/Sim/Path/QTPFS/PathDefines.h#L31-L32`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathDefines.h#L31-L32)
    - [`rts/Sim/Path/QTPFS/PathDefines.h#L31-L38`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathDefines.h#L31-L38)
    - [`rts/Sim/Path/QTPFS/PathDefines.h#L34-L36`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathDefines.h#L34-L36)
    - [`rts/Sim/Path/QTPFS/PathDefines.h#L7-L8`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathDefines.h#L7-L8)
    - [`rts/Sim/Path/QTPFS/PathManager.cpp#L1000-L1039`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L1000-L1039)
    - [`rts/Sim/Path/QTPFS/PathManager.cpp#L1159-L1170`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L1159-L1170)
    - [`rts/Sim/Path/QTPFS/PathManager.cpp#L129-L133`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L129-L133)
    - [`rts/Sim/Path/QTPFS/PathManager.cpp#L1357-L1401`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L1357-L1401)
    - [`rts/Sim/Path/QTPFS/PathManager.cpp#L1440-L1467`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L1440-L1467)
    - [`rts/Sim/Path/QTPFS/PathManager.cpp#L1757-L1814`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L1757-L1814)
    - [`rts/Sim/Path/QTPFS/PathManager.cpp#L1816-L1848`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L1816-L1848)
    - [`rts/Sim/Path/QTPFS/PathManager.cpp#L1850-L1862`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L1850-L1862)
    - [`rts/Sim/Path/QTPFS/PathManager.cpp#L1881-L1975`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L1881-L1975)
    - [`rts/Sim/Path/QTPFS/PathManager.cpp#L1979-L2009`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L1979-L2009)
    - [`rts/Sim/Path/QTPFS/PathManager.cpp#L2012-L2032`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L2012-L2032)
    - [`rts/Sim/Path/QTPFS/PathManager.cpp#L397-L411`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L397-L411)
    - [`rts/Sim/Path/QTPFS/PathManager.cpp#L434`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L434)
    - [`rts/Sim/Path/QTPFS/PathManager.cpp#L489`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L489)
    - [`rts/Sim/Path/QTPFS/PathManager.cpp#L605-L638`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L605-L638)
    - [`rts/Sim/Path/QTPFS/PathManager.cpp#L64`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L64)
    - [`rts/Sim/Path/QTPFS/PathManager.cpp#L788-L824`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L788-L824)
    - [`rts/Sim/Path/QTPFS/PathManager.cpp#L826-L837`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L826-L837)
    - [`rts/Sim/Path/QTPFS/PathManager.cpp#L868-L932`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L868-L932)
    - [`rts/Sim/Path/QTPFS/PathManager.h#L45-L104`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.h#L45-L104)
    - [`rts/Sim/Path/QTPFS/PathManager.h#L60`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.h#L60)
    - [`rts/Sim/Path/QTPFS/PathSearch.cpp#L1634-L1641`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathSearch.cpp#L1634-L1641)
    - [`rts/Sim/Path/QTPFS/PathSearch.cpp#L1642-L1650`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathSearch.cpp#L1642-L1650)
    - [`rts/Sim/Path/QTPFS/PathSearch.cpp#L167-L195`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathSearch.cpp#L167-L195)
    - [`rts/Sim/Path/QTPFS/PathSearch.cpp#L2214-L2225`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathSearch.cpp#L2214-L2225)
    - [`rts/Sim/Path/QTPFS/PathSearch.cpp#L557-L571`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathSearch.cpp#L557-L571)

## Связанные материалы

- [index.md](index.md) — обзор pathfinding, выбор алгоритма и практические примеры.
- [movemath.md](movemath.md) — стоимость клеток и проходимость.
- [performance.md](performance.md) — производительность и настройка.
- [maps/mapinfo.md](../maps/mapinfo.md#константы-qtpfs-pfsqtpfsconstants) — константы QTPFS.

## Следующий шаг

[Производительность pathfinding →](performance.md)
