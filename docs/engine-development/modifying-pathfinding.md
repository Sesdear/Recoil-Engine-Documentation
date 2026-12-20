# Изменение pathfinding

Страница объясняет архитектуру поиска пути в Recoil Engine (HAPFS и QTPFS), точки интеграции `IPathManager` и правила безопасного изменения pathfinding и его кэша. Она нужна разработчику движка, который меняет алгоритмы поиска/стоимость прохода, формат кэша или поведение движения юнитов, и хочет сохранить детерминизм и совместимость сетевых матчей.

Версия движка: `2026.11.11`, pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## 1. Архитектура pathfinding

```mermaid
flowchart TB
  MOD["gamedata/modrules.lua<br/>system.pathFinderSystem (HAPFS=0, QTPFS=1)"] --> MI["CModInfo::pathFinderSystem"]
  MI --> IPM["IPathManager::GetInstance(type)"]
  IPM --> HAPFS["HAPFS::CPathManager<br/>PathingState / PathEstimator / PathFinder<br/>кэш на диске (.pe/.pe2)"]
  IPM --> QTPFS["QTPFS::PathManager<br/>квадродерево, ECS-системы, фоновый поиск"]
  UNIT["CUnit / AMoveType (CGroundMoveType)"] --> IPM
  LUA["LuaPathFinder / LuaSyncedCtrl"] --> IPM
  SIM["CGame::SimFrame → pathManager->Update()"] --> IPM
  FIN["CGame::LoadFinalize → Finalize()/GetPathCheckSum()"] --> IPM
  NET["NETMSG_PATH_CHECKSUM"] -->|"сверка checksum"| IPM
```

- `IPathManager` (`rts/Sim/Path/IPathManager.h:18`) — абстрактный интерфейс: `GetPathFinderType()`,
  `GetPathCheckSum()`, `Finalize()`, `PostFinalizeRefresh()`, `Update()`, `UpdatePath()`, `DeletePath()`,
  `RequestPath()`, `NextWayPoint()`, `GetPathWayPoints()`, `TerrainChange()`, `SetNodeExtraCost(s)`,
  `GetNumQueuedUpdates()`, `RemoveCacheFiles()`, `SavePathCacheForPathId()`.
- `PFSTypes.h`: `NOPFS_TYPE = -1`, `HAPFS_TYPE = 0`, `QTPFS_TYPE = 1`, `PFS_TYPE_MAX = 1`. В `CModInfo`
  по умолчанию `pathFinderSystem = HAPFS_TYPE`, значение читается из `modrules.lua` `system.pathFinderSystem`
  и clamp'ится `[NOPFS_TYPE, PFS_TYPE_MAX]`; `IPathManager::GetInstance(type)` создаёт `HAPFS::CPathManager` или
  `QTPFS::PathManager` (при `NOPFS_TYPE` остаётся `nullPathManager`) ([IPathManager.cpp:11](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/IPathManager.cpp#L11), [ModInfo.cpp:131](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L131), [ModInfo.cpp:193](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L193), [PFSTypes.h:6](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/PFSTypes.h#L6) — `VERIFIED_SOURCE`).
- `MoveDef`/`MoveDefHandler` (`rts/Sim/MoveTypes/MoveDef.h`, `MoveDefHandler.*`) описывают классы подвижности
  (радиус/габариты, `maxSlope`, `slopeMod`, `depth`, `depthMod`, `crushStrength`, `pathType`, `speedModClass`,
  `heatMapping` и т.д.) и создаются из `gamedata/movedefs.lua` (`moveDefHandler.Init(defsParser)` в
  `CGame::PreLoadSimulation`, `PostSimInit` в `PostLoadSimulation`). `UnitDef::pathType` ссылается на MoveDef.
  ([Game.cpp:657](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L657), [Game.cpp:672](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L672) — `VERIFIED_SOURCE`).

## 2. HAPFS

- `HAPFS::CPathManager` (`rts/Sim/Path/HAPFS/PathManager.h:31`) — иерархический A* (multi-resolution
  `PathEstimator`/`PathFinder`, `PathingState[PATH_LOW_RES/MED_RES/...]`) с кэшированием блоков на диске
  (`Finalize()` инициализирует `PathingState` и загружает/строит кэш; `PostFinalizeRefresh()` обновляет после
  изменений; `GetPathCheckSum()` возвращает контрольную сумму; `RemoveCacheFiles()` удаляет кэш)
  ([HAPFS/PathManager.cpp:179](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L179), [HAPFS/PathManager.cpp:190](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L190) — `VERIFIED_SOURCE`).
- Параллельные участки: `HAPFS/PathingState.cpp` использует `for_mt` для инициализации MoveDef-ов, обновления
  блоков/вершин (`PathingState.cpp:149`, `:245`, `:714`, `:735`); `cacheAccessLock` и `pathMapUpdate` (`std::mutex`)
  защищают кэш/карты путей ([HAPFS/PathingState.h:156](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathingState.h#L156), [HAPFS/PathManager.h:270](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.h#L270) — `VERIFIED_SOURCE`).
- Изменение формата кэша/алгоритма должно учитывать существующие файлы кэша (`PathEstimator-cache`), проверку
  `GetPathCheckSum()` и `NETMSG_PATH_CHECKSUM`: клиент при несовпадении checksum пишет `[DESYNC WARNING]` и
  вызывает `pathManager->RemoveCacheFiles()` ([NetCommands.cpp:559](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L559) — `VERIFIED_SOURCE`).

## 3. QTPFS

- `QTPFS::PathManager` (`rts/Sim/Path/QTPFS/PathManager.h`) — квадродерево (`nodeLayers`), ECS-регистры
  (`QTPFS::registry`/`externalRegistry`), компоненты `PathSearch`/`Path`/`...`, системы (`Systems/*`: `SyncUpdatedPathsSystem`,
  `RemoveDeadPathsSystem`, `PathSpeedModInfoSystem`, `RequeuePathsSystem`, `RequestPathInternalSystem`, ...).
- `Update()` вызывает системы, `Load()`/`Finalize()`/`PostFinalizeRefresh()` инициализируют слои/кэш;
  `InitNodeLayersThreaded`/`Update` используют `for_mt(0, nodeLayers.size(), ...)` для параллельного обновления
  слоёв ([QTPFS/PathManager.cpp:826](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L826), [QTPFS/PathManager.cpp:303](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L303) — `VERIFIED_SOURCE`).
- Фоновый поиск: `ExecuteQueuedSearches()` → `for_mt_background(0, pathSearchView.size(), ...)`, результат
  сохраняется в `SyncUpdatedPathsComponent.backgroundTask`, а `SyncUpdatedPathsSystem::Update()`/`Shutdown()`
  вызывает `wait_for_mt_background(...)` перед применением результатов ([QTPFS/PathManager.cpp:1117](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L1117), [QTPFS/PathManager.cpp:1166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L1166), [SyncUpdatedPathsSystem.cpp:32](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/Systems/SyncUpdatedPathsSystem.cpp#L32) — `VERIFIED_SOURCE`).
- `PathingThreadCount` (QTPFS, default `0`, `safemodeValue=1`, min 0) — дополнительная настройка числа потоков
  QTPFS ([QTPFS/PathManager.cpp:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L64) — `VERIFIED_SOURCE`).
- `modrules.lua` также задаёт `pfRawDistMult`, `pfUpdateRateScale`, `pfRepathDelayInFrames`,
  `pfRepathMaxRateInFrames`, `pfRawMoveSpeedThreshold`, `qtMaxNodesSearched`, `qtMaxNodesSearchedRelativeToMapOpenNodes`
  ([ModInfo.cpp:193](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L193) — `VERIFIED_SOURCE`).

## 4. Правила изменения

1. **Не ломайте синхронность**: pathfinding влияет на движение юнитов → изменения должны быть детерминированными и
   одинаковыми на всех клиентах. Если результат поиска зависит от планировщика/потоков, агрегируйте/сортируйте
   результаты детерминированно до возврата пути; не используйте `for_mt_background` для задач, читающих изменяемое
   состояние других подсистем (комментарий в `ThreadPool.h`: сейчас подходит только QTPFS).
2. **Интерфейс `IPathManager`**: новые методы/изменения сигнатур требуют реализации в HAPFS и QTPFS (и проверки
   `NOPFS`/заглушки `nullPathManager`); не меняйте `synced`-семантику `RequestPath`/`NextWayPoint` без анализа
   вызовов из `CGroundMoveType` и Lua `Spring.RequestPath`/Path-userdata (`:Next`, `:GetPathWayPoints`).
3. **Кэш/контрольная сумма**: если меняется формат кэша HAPFS/QTPFS или алгоритм, обновите версию/контрольную
   сумму и очистите устаревшие файлы (`RemoveCacheFiles`/новая версия кэша), иначе старые `.pe`/кэш дадут
   несовпадение/некорректные пути. `GetPathCheckSum()` участвует в `NETMSG_PATH_CHECKSUM` и логах
   `[PreGame]`/`[Game::LoadFinalize]`.
4. **Потоки**: если добавляете `for_mt`/`for_mt_background`, соблюдайте [../multithreading/task-scheduling.md](../multithreading/task-scheduling.md):
   воркеры не вызывают Lua/GL/симуляционные API, результаты синхронизируются через `wait_for_mt_background`.
   `SyncUpdatedPathsSystem::Shutdown()` должен дождаться фоновой задачи, иначе возможен UAF при выгрузке.
5. **Lua API**: pathfinding доступен Lua через `LuaPathFinder::PushEntries` (вызывается из `LuaSyncedRead::PushEntries`, `LuaSyncedRead.cpp:419`): `Spring.RequestPath(moveID|pathType, startX,startY,startZ, endX,endY,endZ, radius=8.0)` возвращает Path-userdata с методами `:Next(...)` и `:GetPathWayPoints()`; там же регистрируются `Spring.InitPathNodeCostsArray`, `Spring.FreePathNodeCostsArray`, `Spring.SetPathNodeCosts`, `Spring.GetPathNodeCosts`, `Spring.SetPathNodeCost`, `Spring.GetPathNodeCost` (см. `rts/Lua/LuaPathFinder.cpp`). Отдельного `Spring.SetPathFinder`/`Spring.NextWayPoint` в pinned commit **нет**: выбор pathfinder задаётся в `modrules.lua` (`system.pathFinderSystem`) и применяется при загрузке. Для юнита путь можно прочитать через `Spring.GetUnitEstimatedPath`. При изменении поведения обновляйте документацию Lua и `docs/lua-api`.
6. **Тесты**: unit-тесты для pathfinding ограничены; проверяйте через `synctest`/ручной сценарий с движением юнитов
   (включите QTPFS/HAPFS в `modrules.lua`, сравните реплеи/`DumpState`), `test_QuadField`/`test_QueuedBuildOverlap`
   не покрывают пути. Убедитесь, что `PATH_CHECKSUM` совпадает у клиентов.

## 5. Типичные ошибки

| Симптом | Причина | Где смотреть |
|---|---|---|
| `[DESYNC WARNING] path-checksum ... does not match local checksum` | Разные кэши/версии pathfinder/карта/`modrules` или несовместимый кэш | `NetCommands.cpp:559`, `pathManager->RemoveCacheFiles()`, пересоздать кэш |
| `path-checksum ... is 0; non-writable PathEstimator-cache?` | Нет прав на запись/кэш не создан | `HAPFS` кэш, data-dir |
| Долгая загрузка карты | Построение слоёв QTPFS/HAPFS (`InitNodeLayersThreaded`, `Finalize`) | `LoadFinalize`, `QTPFS::PathManager::Finalize` |
| Юниты «застревают» после изменения `MoveDef` | `MoveDef`/`pathType` не совпадает с картой или кэшем | `MoveDefHandler`, `modrules.lua`, `UnitDef::pathType` |
| Нестабильность/падение при reload | Фоновые задачи QTPFS не дождались завершения | `SyncUpdatedPathsSystem::Shutdown`, `IPathManager::FreeInstance` |
| Долгий/зависший поиск | `qtMaxNodesSearched`/`PathingThreadCount`/сложная карта | `ModInfo`, `PathManager` |

> **Статус:** архитектура/конфиги/вызовы — `VERIFIED_SOURCE`; рекомендации по тестированию — `DOCUMENTED`
> (тестов pathfinding в `test/` нет или они косвенные — проверьте `test/CMakeLists.txt`). Сборка/запуск не
> выполнялись.

## 6. Связанные материалы

- [../pathfinding/index.md](../pathfinding/index.md), [../pathfinding/movemath.md](../pathfinding/movemath.md) — пользовательское описание поиска пути и проходимости.
- [../engine-internals/simulation-loop.md](../engine-internals/simulation-loop.md) — где вызывается `pathManager->Update()` и `LoadFinalize()`.
- [../multithreading/task-scheduling.md](../multithreading/task-scheduling.md) — `for_mt`/`for_mt_background` и `wait_for_mt_background`.
- [modifying-simulation.md](modifying-simulation.md) — детерминизм и проверка `synctest`.
- [../lua-api/index.md](../lua-api/index.md) — справочник `Spring.RequestPath` и связанных функций.
- [build-and-test.md](build-and-test.md) — сборка и запуск проверок.

## Следующий шаг

[Изменить рендеринг →](modifying-rendering.md)

??? info "Источники и проверка достоверности"
    Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`2026.11.11`).

    Файлы-источники: `rts/Sim/Path/IPathManager.{h,cpp}`, `PFSTypes.h`, `rts/Sim/Path/QTPFS/PathManager.{h,cpp}`, `rts/Sim/Path/QTPFS/Systems/*`, `rts/Sim/Path/HAPFS/PathManager.{h,cpp}`, `HAPFS/PathingState.{h,cpp}`, `rts/Sim/MoveTypes/MoveDef.h`, `MoveDefHandler.{h,cpp}`, `rts/Sim/Misc/ModInfo.cpp`, `rts/Game/Game.cpp` (`LoadFinalize`, `SimFrame`), `rts/Net/NetCommands.cpp` (`NETMSG_PATH_CHECKSUM`), `rts/Net/GameServer.cpp`, `rts/System/Threading/ThreadPool.h`, `rts/Lua/LuaPathFinder.cpp`, `rts/Lua/LuaSyncedRead.cpp`.

    Ключевые ссылки: [IPathManager.cpp:11](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/IPathManager.cpp#L11), [ModInfo.cpp:131](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L131), [ModInfo.cpp:193](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L193), [PFSTypes.h:6](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/PFSTypes.h#L6), [Game.cpp:657](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L657), [Game.cpp:672](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L672), [HAPFS/PathManager.cpp:179](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L179), [HAPFS/PathManager.cpp:190](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L190), [HAPFS/PathingState.h:156](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathingState.h#L156), [HAPFS/PathManager.h:270](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.h#L270), [NetCommands.cpp:559](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L559), [QTPFS/PathManager.cpp:826](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L826), [QTPFS/PathManager.cpp:303](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L303), [QTPFS/PathManager.cpp:1117](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L1117), [QTPFS/PathManager.cpp:1166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L1166), [SyncUpdatedPathsSystem.cpp:32](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/Systems/SyncUpdatedPathsSystem.cpp#L32), [QTPFS/PathManager.cpp:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L64), [LuaSyncedRead.cpp:419](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L419), [LuaPathFinder.cpp:215](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L215).

    Статус: архитектура, конфиги, вызовы и Lua API — `VERIFIED_SOURCE`; рекомендации по тестированию — `DOCUMENTED`; сборка/запуск не выполнялись. Уточнено: в pinned commit нет `Spring.SetPathFinder`; `Spring.RequestPath` возвращает `Path`-userdata с методами `:Next`/`:GetPathWayPoints`, плюс есть `Spring.*PathNodeCost*` и `Spring.GetUnitEstimatedPath`.
