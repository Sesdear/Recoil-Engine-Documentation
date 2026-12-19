# Pathfinding (`IPathManager`)

Обзор подсистемы поиска пути Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Исходники: `rts/Sim/Path/IPathManager.*`, `rts/Sim/Path/PFSTypes.h`, `HAPFS/*`, `QTPFS/*`, `rts/Sim/MoveTypes/MoveDefHandler.*`, `rts/Sim/MoveTypes/MoveMath/*`, `rts/Lua/LuaPathFinder.cpp`.

## Два алгоритма и выбор

`IPathManager::GetInstance(type)` создаёт один глобальный менеджер (`extern IPathManager* pathManager`): `NOPFS_TYPE=-1` (null, редактор), `HAPFS_TYPE=0`, `QTPFS_TYPE=1` ([IPathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/IPathManager.cpp#L11-L25), [PFSTypes.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/PFSTypes.h#L6-L11)).

- **По умолчанию в `CModInfo` — `HAPFS_TYPE`** (`pathFinderSystem = HAPFS_TYPE`) ([ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L131)).
- Переопределяется modrule `system.pathFinderSystem` (`0` — HAPFS, `1` — QTPFS; clamp `[-1, 1]`) ([ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L193), [ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L411)).

| Свойство | HAPFS | QTPFS |
|---|---|---|
| Структура | 3 фиксированных уровня сетки: low (блок 32), med (16), max (1 клетка) | Quadtree-слои по одному на каждый `MoveDef` (`NodeLayer`) |
| Поиск | A* по сетке (8 направлений/направленные стоимости) + оценка/уточнение | Двунаправленный A*/Dijkstra по quadtree-узлам, partial searches/path repair |
| `AllowDirectionalPathing()` | `true` | `false` (base) |
| `AllowShortestPath()` | `false` (base) | `true` |
| `MoveDef.allowDirectionalPathing` | учитывается | принудительно `false` (`PostSimInit`) |
| `MoveDef.preferShortestPath` | принудительно `false` | учитывается (`useShortestPath`) |
| Extra node costs (Lua `SetPathNodeCosts`) | поддерживаются | **не реализовано** (base `IPathManager` возвращает `false`) |
| Heat map | да (только max-res PF) | нет |
| Flow map | поля есть, фактически отключён | нет |
| Кэш путей | `PathCache` + файлы `cache/paths/*.zip` | `PathCache` в памяти, dirty/dead paths |
| Потоки | `ThreadPool::GetNumThreads()` копий pathfinder'ов (`pathFinderGroups`) | фоновые задачи `for_mt_background` в ThreadPool |

Источники: [HAPFS/PathManager.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.h#L115-L177), [QTPFS/PathManager.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.h#L51-L96), [QTPFS/PathEnums.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathEnums.h#L39-L42), [MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L169-L176), [IPathManager.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/IPathManager.h#L29-L30), [IPathManager.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/IPathManager.h#L176-L179).

> Важно (`VERIFIED_SOURCE`): `Spring.SetPathNodeCosts(overlayIndex)` вызывает `pathManager->SetNodeExtraCosts(...)`; под QTPFS этот метод не переопределён и возвращает `false`, а `Spring.GetPathNodeCost` возвращает `0`. Под HAPFS оверлеи работают (`GetNodeExtraCost` читает активный overlay). См. [LuaPathFinder.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L342-L369), [LuaPathFinder.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L444-L458), [HAPFS/PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L1011-L1050).

## Интерфейс `IPathManager`

([IPathManager.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/IPathManager.h#L16-L184))

| Метод | Назначение |
|---|---|
| `RequestPath(caller, moveDef, startPos, goalPos, goalRadius, synced, immediateResult=false)` | Запрос пути; `caller` — юнит/фича-владелец (или `nullptr` для Lua/временного); `goalRadius` — радиус области цели; возвращает `pathID >= 1` или `0` при ошибке |
| `NextWayPoint(owner, pathID, numRetries, callerPos, radius, synced)` | Следующая точка пути; возвращает `(-1,-1,-1)` если пути нет; временные точки имеют `y=-1` |
| `GetPathWayPoints(pathID, points, starts)` | Все точки и индексы начала сегментов (для разных уровней разрешения) |
| `DeletePath(pathID, force=false)` | Освободить путь (вызывается `~CGroundMoveType`, `Path` __gc, `DeletePath`) |
| `UpdatePath(owner, pathID)` | Уведомление о прогрессе (heat map HAPFS) |
| `TerrainChange(x1,z1,x2,z2,type)` | Уведомление об изменении рельефа/блокировки |
| `PathUpdated(pathID)`, `ClearPathUpdated(pathID)` | Флаг, что путь был перестроен/изменён |
| `CurrentWaypointIsUnreachable`, `NextWayPointIsUnreachable` | Признак недостижимой цели/частичного пути |
| `SetNodeExtraCosts`, `SetNodeExtraCost`, `GetNodeExtraCost(s)`, `SavePathCacheForPathId` | Extra costs и сохранение кэша (HAPFS; QTPFS — base no-op) |
| `Update()` | Периодическое обновление (heat, обработка очередей поиска, node updates) |
| `AllowDirectionalPathing()`, `AllowShortestPath()` | Возможности PFS для `MoveDefHandler::PostSimInit` |

`synced` важен: синхронизированные запросы (`synced=true`, `caller != nullptr`) идут через фоновый/ленивый механизм и могут менять состояние менеджера; несинхронизированные (`Spring.RequestPath` в unsynced-скрипте, `synced=false`) не должны влиять на будущие synced-пути (комментарий в интерфейсе). `NextWayPoint(... synced=false)` не должен менять состояние (например, heat-mapping) ([IPathManager.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/IPathManager.h#L44-L86)).

## Как MoveType использует путь

- `CGroundMoveType` запрашивает путь `pathManager->RequestPath(owner, owner->moveDef, owner->pos, goalPos, goalRadius + extraRadius, true)` и хранит `pathID`/`nextPathId`; `UpdatePreCollisions` вызывает `pathManager->UpdatePath(owner, pathID)`; `NextWayPoint` — в `SetNextWayPoint` ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L579-L580), [GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L663), [GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L2320-L2365)).
- Пока путь не готов, менеджер может возвращать временную точку впереди юнита с `y = -1` (HAPFS `createTempWaypoint`, QTPFS `makeTempWaypoint`); `GroundMoveType` распознаёт `y == -1` ([HAPFS/PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L601-L608), [QTPFS/PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L1881-L1891)).
- Перезапрос пути: `SlowUpdate` считает «idling» (юнит не сдвигается, упёрся), при `numIdlingUpdates > SPRING_MAX_HEADING/turnRate` или отсутствии пути вызывает `ReRequestPath`, а при слишком долгом idling (`numIdlingSlowUpdates >= MAX_IDLING_SLOWUPDATES=16`) — `Fail` ([GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L772-L890)). Modrules `pfRepathDelayInFrames=60`, `pfRepathMaxRateInFrames=150` ([ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L134-L135)).
- Авиация (`CStrafeAirMoveType`, `CHoverAirMoveType`) pathfinding не использует; статические юниты — тоже.

## Lua-интеграция (кратко)

`Spring.RequestPath(moveID|moveDefName, sx,sy,sz, ex,ey,ez[, radius=8])` создаёт `Path` userdata с методами `Next(x,y,z[, minDist])` и `GetPathWayPoints()`; `__gc` вызывает `DeletePath` ([LuaPathFinder.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L118-L260)). Запрос выполняется с `immediateResult=true` и `caller=nullptr`; под QTPFS это значит, что лимит узлов не применяется (`owner == nullptr`) и поиск выполняется немедленно в вызывающем потоке ([LuaPathFinder.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L249-L250), [QTPFS/PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L1783-L1788), [QTPFS/PathSearch.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathSearch.cpp#L562-L571)). Под HAPFS `RequestPath` с `immediateResult=true` выполняет `IssuePathRequest` синхронно и возвращает готовый `MultiPath` ([HAPFS/PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L445-L478)).

## Разделы

- [algorithms.md](algorithms.md) — HAPFS (3 уровня, refinement, heat map, extra costs) и QTPFS (quadtree, A*/Dijkstra, partial searches, path sharing, smoothing, cache), общие лимиты.
- [movemath.md](movemath.md) — `CMoveMath`: скорость на клетке, уклон/глубина/тип местности, вода, `BlockTypes`, footprint, `TestMoveSquare`, `IsNonBlocking`, `CrushResistant`.
- [performance.md](performance.md) — стоимость, лимиты, потоки, размеры карт, практические рекомендации.
- [movement/ground.md](../movement/ground.md) — как `CGroundMoveType` запрашивает и использует путь.
