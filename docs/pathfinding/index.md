# Pathfinding (`IPathManager`)

Поиск пути отвечает за маршрут до точки, а класс движения — за то, по какой местности вообще можно пройти. Прежде чем менять алгоритм, отдайте одному юниту две команды: по прямой на ровной карте и в обход одного препятствия.

В этом разделе объясняется, как наземные юниты Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) находят путь вокруг препятствий и рельефа. Вы узнаете, чем отличаются алгоритмы `HAPFS` и `QTPFS`, как настроить `MoveDef` и карту, как проверить маршрут из Lua и какие ограничения производительности учитывать.

## Что это такое

**Pathfinding** — поиск последовательности точек (waypoint'ов) от текущей позиции юнита к цели с учётом проходимости клеток, уклонов, воды, зданий и других юнитов. В Recoil Engine этим занимается глобальный менеджер `IPathManager` (`rts/Sim/Path/IPathManager.*`), один на игру.

Pathfinding используют **только наземные юниты** (`CGroundMoveType`, то есть юниты с `MoveDef`). Самолёты (`CStrafeAirMoveType`), ганшипы (`CHoverAirMoveType`) и здания (`CStaticMoveType`) путь не запрашивают — они летят/стоят напрямую к цели.

## Зачем это нужно

В RTS без pathfinding танк не смог бы обойти скалу, стену или здание фабрики:

- приказ движения на другую часть карты превращается в цепочку waypoint'ов, которую `CGroundMoveType` проходит с ускорением, торможением и поворотами;
- при постройке здания или взрыве кратера проходимость клеток меняется, и путь перестраивается;
- `avoidMobilesOnPath`, `heatMapping`, `extraCosts` позволяют влиять на выбор маршрута (обходить пробки, предпочитать определённые зоны).

## Как это работает

Движок ищет маршрут с учётом класса движения и препятствий. Найденный маршрут может обновиться, если путь перекрыли. Lua-коду не нужно прокладывать путь для каждого юнита вручную.

??? note "Подробности реализации"

    1. **`CGroundMoveType` запрашивает путь** у `pathManager`: `RequestPath(owner, owner->moveDef, owner->pos, goalPos, goalRadius + extraRadius, true)` и запоминает `pathID`/`nextPathId`.
    2. **Менеджер выбирает алгоритм** (`HAPFS` по умолчанию или `QTPFS` по modrule `system.pathFinderSystem`) и выполняет поиск по сетке/quadtree с учётом стоимости клеток из `CMoveMath::GetPosSpeedMod`.
    3. **Пока путь не готов**, менеджер возвращает временную точку впереди юнита с `y = -1`; `GroundMoveType` распознаёт её и продолжает ехать в направлении цели.
    4. **`NextWayPoint`** выдаёт следующую точку; `UpdatePreCollisions` вызывает `pathManager->UpdatePath(owner, pathID)` для учёта прогресса (heat map в HAPFS).
    5. **Перезапрос пути**: `SlowUpdate` считает «idling» (юнит не сдвигается, упёрся). При `numIdlingUpdates > SPRING_MAX_HEADING/turnRate` или отсутствии пути вызывается `ReRequestPath`, а при долгом idling (`numIdlingSlowUpdates >= MAX_IDLING_SLOWUPDATES = 16`) — `Fail`. Modrules: `pfRepathDelayInFrames = 60`, `pfRepathMaxRateInFrames = 150`.
    6. **`TerrainChange`** уведомляет pathfinder об изменении рельефа/блокировки (взрывы, стройка, `RecalcArea`, `SetMapSquareTerrainType`).

### Алгоритмы `HAPFS` и `QTPFS`

Оставьте алгоритм по умолчанию, пока не получили повторяемую проблему. При сравнении меняйте только алгоритм, а карту, юниты и приказы оставьте прежними.

??? note "Подробности реализации"

    `IPathManager::GetInstance(type)` создаёт один глобальный менеджер: `NOPFS_TYPE = -1` (null, редактор), `HAPFS_TYPE = 0`, `QTPFS_TYPE = 1`. По умолчанию в `CModInfo` — `HAPFS_TYPE`; переопределяется modrule `system.pathFinderSystem` (`0` — HAPFS, `1` — QTPFS, clamp `[-1, 1]`).

    | Свойство | HAPFS | QTPFS |
    |---|---|---|
    | Структура | 3 фиксированных уровня сетки: low (блок 32), med (16), max (1 клетка) | Quadtree-слои по одному на каждый `MoveDef` (`NodeLayer`) |
    | Поиск | A* по сетке (8 направлений/направленные стоимости) + оценка/уточнение | Двунаправленный A*/Dijkstra по quadtree-узлам, partial searches/path repair |
    | `AllowDirectionalPathing()` | `true` | `false` (base) |
    | `AllowShortestPath()` | `false` (base) | `true` |
    | `MoveDef.allowDirectionalPathing` | учитывается | принудительно `false` (`PostSimInit`) |
    | `MoveDef.preferShortestPath` | принудительно `false` | учитывается (`useShortestPath`) |
    | Extra node costs (Lua `SetPathNodeCosts`) | поддерживаются | **не реализовано** (base `IPathManager` возвращает `false`) |
    | Heat map | да (только max-res PF, при `MoveDef.heatMapping=true`) | нет |
    | Flow map | поля есть, фактически отключён | нет |
    | Кэш путей | `PathCache` + файлы `cache/paths/*.zip` | `PathCache` в памяти, dirty/dead paths |
    | Потоки | `ThreadPool::GetNumThreads()` копий pathfinder'ов (`pathFinderGroups`) | фоновые задачи `for_mt_background` в ThreadPool |

    > Важно (`VERIFIED_SOURCE`): `Spring.SetPathNodeCosts(overlayIndex)` вызывает `pathManager->SetNodeExtraCosts(...)`; под QTPFS этот метод не переопределён и возвращает `false`, а `Spring.GetPathNodeCost` возвращает `0`. Под HAPFS оверлеи работают.

### Интерфейс `IPathManager`

Это внутренний интерфейс C++, не список Lua-вызовов. Ниже показываем, как проверить маршрут из Lua.

??? note "Подробности реализации"

    | Метод | Назначение |
    |---|---|
    | `RequestPath(caller, moveDef, startPos, goalPos, goalRadius, synced, immediateResult=false)` | Запрос пути; `caller` — юнит/фича-владелец (или `nullptr` для Lua/временного); `goalRadius` — радиус области цели; возвращает `pathID >= 1` или `0` при ошибке |
    | `NextWayPoint(owner, pathID, numRetries, callerPos, radius, synced)` | Следующая точка пути; возвращает `(-1,-1,-1)` если пути нет; временные точки имеют `y=-1` |
    | `GetPathWayPoints(pathID, points, starts)` | Все точки и индексы начала сегментов (для разных уровней разрешения) |
    | `DeletePath(pathID, force=false)` | Освободить путь (вызывается `~CGroundMoveType`, `Path` `__gc`, `DeletePath`) |
    | `UpdatePath(owner, pathID)` | Уведомление о прогрессе (heat map HAPFS) |
    | `TerrainChange(x1,z1,x2,z2,type)` | Уведомление об изменении рельефа/блокировки |
    | `PathUpdated(pathID)`, `ClearPathUpdated(pathID)` | Флаг, что путь был перестроен/изменён |
    | `CurrentWaypointIsUnreachable`, `NextWayPointIsUnreachable` | Признак недостижимой цели/частичного пути |
    | `SetNodeExtraCosts`, `SetNodeExtraCost`, `GetNodeExtraCost(s)`, `SavePathCacheForPathId` | Extra costs и сохранение кэша (HAPFS; QTPFS — base no-op) |
    | `Update()` | Периодическое обновление (heat, обработка очередей поиска, node updates) |
    | `AllowDirectionalPathing()`, `AllowShortestPath()` | Возможности PFS для `MoveDefHandler::PostSimInit` |

    `synchronized`-режим важен: синхронизированные запросы (`synced=true`, `caller != nullptr`) идут через фоновый/ленивый механизм и могут менять состояние менеджера; несинхронизированные (`synced=false`) не должны влиять на будущие synced-пути. `NextWayPoint(..., synced=false)` не должен менять состояние (например, heat-mapping).

## Практическая реализация

### Шаг 1. Проверьте `MoveDef` юнита

Pathfinding зависит от `MoveDef` (`gamedata/movedefs.lua`). Минимальный наземный `MoveDef`:

```lua
return {
    {
        name                 = "ground_small",
        footprintX           = 2,
        footprintZ           = 2,
        speedModClass        = 0,     -- Tank
        maxSlope             = 30,    -- градусы
        maxWaterDepth        = 12,
        crushStrength        = 0,
        avoidMobilesOnPath   = true,  -- обходить движущихся/простаивающих юнитов
        allowRawMovement     = false, -- разрешить прямой поиск при короткой дистанции
        allowDirectionalPathing = false, -- работает только в HAPFS
        preferShortestPath   = false, -- работает только в QTPFS
        heatMapping          = false, -- heat map только в HAPFS (max-res)
    },
}
```

Для простых карт и стандартного поведения оставьте значения по умолчанию. Включайте `heatMapping` только с HAPFS и подбирайте `heatProduced`/`heatMod`; `flowMapping` в этой версии фактически отключён. Если вы используете `QTPFS`, помните, что `allowDirectionalPathing` будет сброшен в `false`, а `preferShortestPath`, наоборот, начнёт учитываться.

### Шаг 2. Выберите алгоритм (modrule) и параметры карты

По умолчанию используется `HAPFS`. Сменить алгоритм можно правилом мода в `gamedata/modrules.lua`:

```lua
return {
    system = {
        pathFinderSystem = 1, -- 0 = HAPFS (по умолчанию), 1 = QTPFS
    },
}
```

В `mapinfo.lua` для QTPFS доступны константы `pfs.qtpfsConstants` (подробный список — в [maps/mapinfo.md](../maps/mapinfo.md#константы-qtpfs-pfsqtpfsconstants)):

```lua
pfs = {
    qtpfsConstants = {
        minNodeSizeX = 8,
        minNodeSizeZ = 8,
        maxNodeDepth = 16,
        numSpeedModBins = 10,
        minSpeedModVal = 0.0,
        maxSpeedModVal = 2.0,
        maxNodesSearched = 0,
        maxRelativeNodesSearched = 0.0,
    },
},
```

Для HAPFS параметры поиска (`MAX_SEARCHED_NODES = 65536`, `MAXRES_SEARCH_DISTANCE = 50`, `MEDRES_SEARCH_DISTANCE = 200`, `pfRawDistMult = 1.25`, `pfRawMoveSpeedThreshold = 0.0`) заданы константами, а `pfRepathDelayInFrames`/`pfRepathMaxRateInFrames` — modrules.

### Шаг 3. Проверьте путь из Lua

Самый простой способ убедиться, что pathfinding работает для вашего `MoveDef`, — запросить путь вручную через `Spring.RequestPath` и вывести waypoint'ы:

```lua
-- Иллюстрация API (PARTIAL): запрос пути для MoveDef "ground_small"
local path = Spring.RequestPath("ground_small", 512, 100, 512, 2048, 100, 2048, 16)
if not path then
    Spring.Echo("Путь не найден или неверный MoveDef")
    return
end

local waypoints = path:GetPathWayPoints() -- массив {x,y,z}
Spring.Echo("Точек в пути:", #waypoints)
for i = 1, math.min(5, #waypoints) do
    local p = waypoints[i]
    Spring.Echo(("wp[%d] = %.1f, %.1f, %.1f"):format(i, p[1], p[2], p[3]))
end

-- Следующая точка в направлении движения; minDist — радиус достижения
local nx, ny, nz = path:Next(512, 100, 512)
Spring.Echo("next:", nx, ny, nz)
```

`Spring.RequestPath(moveID|moveDefName, sx,sy,sz, ex,ey,ez[, radius=8])` возвращает userdata `Path` с методами `Next(x,y,z[, minDist])` и `GetPathWayPoints()`; `__gc` освобождает путь через `DeletePath`. Запрос выполняется с `immediateResult = true` и `caller = nullptr`. Под `QTPFS` это значит, что лимит узлов не применяется (`owner == nullptr`) и поиск выполняется немедленно в вызывающем потоке — не вызывайте `RequestPath` каждый кадр для больших карт. Под `HAPFS` такой запрос выполняется синхронно и возвращает готовый `MultiPath`.

Для уже существующего наземного юнита можно прочитать оценочный путь, который он сейчас использует: `Spring.GetUnitEstimatedPath(unitID)` (работает только для `CGroundMoveType`).

### Шаг 4. Проверьте в игре

1. Запустите карту с препятствиями (например, учебный проект или любую карту с водой/скалами), создайте танк с вашим `MoveDef` (`/give ...`).
2. Отдайте приказ движения за препятствие или через узкий проход. Танк должен объехать препятствие, а не упираться в него.
3. Вызовите `GetUnitEstimatedPath(unitID)` у движущегося юнита или приведённый выше `Spring.RequestPath` из Lua-консоли/отладочного виджета.
4. Постройте здание на пути или взорвите кратер: путь должен перестроиться (в `infolog.txt` не должно быть ошибок pathfinder).

## Пример кода

Synced-гаджет для проверки достижимости цели для выбранного юнита и логирования первых точек (иллюстрация, `PARTIAL`):

```lua
-- LuaRules/Gadgets/path_probe.lua (фрагмент)
-- Вызовите probePaths(unitID, x, z) из своего гаджета по событию/команде,
-- а не каждый кадр: RequestPath синхронен и может быть дорогим.
function gadget:probePaths(unitID, gx, gz)
    local ud = Spring.GetUnitDefID(unitID)
    local def = UnitDefs[ud]
    local md = def and def.moveDef
    if not md then
        Spring.Echo("Юнит не использует MoveDef (авиация/здание)")
        return
    end
    local x, y, z = Spring.GetUnitPosition(unitID)
    local gy = Spring.GetGroundHeight(gx, gz)
    local path = Spring.RequestPath(md.id, x, y, z, gx, gy, gz, 16)
    if not path then
        Spring.Echo("Путь не найден")
        return
    end
    local points = path:GetPathWayPoints()
    Spring.Echo(("MoveDef %s: точек пути %d"):format(md.name, #points))
end

return gadget
```

Лучше вызывать `testPath` по событию (например, из команды или отладочного виджета), а не каждый кадр: `RequestPath` синхронен и на больших картах дорог. В `QTPFS` запрос без `caller` (`owner == nullptr`) вообще не ограничен лимитом узлов.

## Описание параметров

| Параметр | Где | Тип | По умолчанию | Назначение | Пример |
|---|---|---|---|---|---|
| `system.pathFinderSystem` | `gamedata/modrules.lua` | int | `0` (HAPFS) | Выбор PFS: `0` HAPFS, `1` QTPFS, `-1` null | `pathFinderSystem = 1` |
| `system.pfRepathDelayInFrames` | modrules | int | `60` | Задержка перед перезапросом пути | `pfRepathDelayInFrames = 90` |
| `system.pfRepathMaxRateInFrames` | modrules | int | `150` | Максимальная частота перезапросов | `pfRepathMaxRateInFrames = 150` |
| `MoveDef.avoidMobilesOnPath` | `movedefs.lua` | bool | `true` | Обходить движущихся/простаивающих юнитов | `avoidMobilesOnPath = true` |
| `MoveDef.allowRawMovement` | `movedefs.lua` | bool | `false` | Разрешить прямой raw-поиск | `allowRawMovement = true` |
| `MoveDef.allowDirectionalPathing` | `movedefs.lua` | bool | `false` | Направленная стоимость (только HAPFS) | `allowDirectionalPathing = true` |
| `MoveDef.preferShortestPath` | `movedefs.lua` | bool | `false` | Кратчайший путь (только QTPFS) | `preferShortestPath = true` |
| `MoveDef.heatMapping` | `movedefs.lua` | bool | `false` | Heat map для HAPFS max-res | `heatMapping = true` |
| `MoveDef.heatProduced` / `heatMod` | `movedefs.lua` | int/float | `60` / `~0.00417` | Скорость и вес теплового следа | `heatProduced = 60` |
| `MoveDef.flowMapping` / `flowMod` | `movedefs.lua` | bool/float | `true` / `1.0` | Flow map (фактически отключён) | — |
| `pfs.qtpfsConstants.minNodeSizeX/Z` | `mapinfo.lua` | int | `8` | Минимальный размер листа quadtree (клетки) | `minNodeSizeX = 16` |
| `pfs.qtpfsConstants.maxNodeDepth` | `mapinfo.lua` | int | `16` | Максимальная глубина quadtree | `maxNodeDepth = 12` |
| `pfs.qtpfsConstants.maxNodesSearched` | `mapinfo.lua` | int | `0` | Доп. абсолютный лимит узлов QTPFS (0 → modrule) | `maxNodesSearched = 16384` |
| `pfs.qtpfsConstants.maxRelativeNodesSearched` | `mapinfo.lua` | float | `0.0` | Доп. относительный лимит (0 → modrule) | `maxRelativeNodesSearched = 0.5` |
| `qtMaxNodesSearched` | modrules | int | `8192` | Абсолютный лимит узлов на направление | `qtMaxNodesSearched = 12000` |
| `qtMaxNodesSearchedRelativeToMapOpenNodes` | modrules | float | `0.25` | Относительный лимит `0.25 * openNodes` | `... = 0.25` |
| `qtRefreshPathMinDist` | modrules | float | `512` | Мин. длина остатка пути для path repair (эльмы) | `qtRefreshPathMinDist = 512` |
| `pathFinderUpdateRateScale` / `pfUpdateRateScale` | modrules | float | `1.0` | Масштаб скорости обновления блоков QTPFS | `pfUpdateRateScale = 0.5` |
| `MAX_MOVE_DEFS` | константа движка | int | `256` | Максимум `MoveDef` в моде | — |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `Spring.RequestPath` возвращает `nil` | Неверное имя/ID `MoveDef`, нет пути или координаты вне карты | Проверьте имя в `gamedata/movedefs.lua`; подставьте корректные XZ и `radius`; вызовите из контекста, где доступен `Spring.RequestPath` (LuaSyncedRead) |
| `Spring.SetPathNodeCosts` возвращает `false`, `GetPathNodeCost` = `0` | Включён `QTPFS`: extra costs не реализованы | Переключитесь на `HAPFS` (`pathFinderSystem = 0`) или не используйте оверлеи стоимости |
| Танк едет напрямик, pathfinding «не работает» | Юнит не ground-типа (авиация/здание) или путь короткий/raw | Проверьте `GetUnitMoveTypeData(id).name == "ground"`; `allowRawMovement`; для коротких дистанций HAPFS может сработать raw-поиск |
| После деформации рельефа юниты застревают | `TerrainChange` не успел обработаться или путь ещё перестраивается | Подождите несколько кадров; в QTPFS обновление порционное (`pfUpdateRateScale`); не деформируйте карту каждый кадр |
| QTPFS тормозит на большой карте/многих `MoveDef` | На каждый `MoveDef` создаётся отдельный quadtree; `Spring.RequestPath` без лимита узлов | Сократите число `MoveDef`, увеличьте `minNodeSizeX/Z`, настройте `maxNodesSearched`/`maxRelativeNodesSearched`, кэшируйте пути в Lua |
| `allowDirectionalPathing = true` не работает | Под QTPFS флаг принудительно сбрасывается в `PostSimInit` | Используйте HAPFS; в QTPFS directional pathing недоступен |
| Юнит не запрашивает путь, `GetUnitEstimatedPath` пуст | У юнита нет `MoveDef`/он не движется; либо запросы ещё в очереди | Убедитесь, что юнит ground и получил приказ движения; проверьте `pfRepathDelayInFrames` |
| `PathingThreadCount` не меняет число потоков | В pinned commit настройка не используется QTPFS (объявлена, но не читается) | Управляйте потоками через `WorkerThreadCount` (ThreadPool); HAPFS создаёт копии pathfinder'ов на поток (растёт память) |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **HAPFS — три уровня разрешения:**

    | Уровень | Класс | Блок (клеток heightmap) | Дистанция поиска | Лимит узлов |
    |---|---|---:|---:|---:|
    | `PATH_MAX_RES` (max) | `CPathFinder` | 1 | `MAXRES_SEARCH_DISTANCE = 50` клеток | `MAX_SEARCHED_NODES_PF = 65536` |
    | `PATH_MED_RES` (med) | `CPathEstimator` | 16 (`MEDRES_PE_BLOCKSIZE`) | `MEDRES_SEARCH_DISTANCE = 200` клеток | `MAX_SEARCHED_NODES_PE = 65536` |
    | `PATH_LOW_RES` (low) | `CPathEstimator` | 32 (`LOWRES_PE_BLOCKSIZE`) | без ограничения (fallback) | `MAX_SEARCHED_NODES_PE = 65536` |

    Узлы сетки расположены с шагом `PATH_NODE_SPACING = 2` клетки heightmap (16 эльмов); узлы имеют до 8 направлений; при `allowDirectionalPathing` стоимость перехода зависит от направления, иначе — симметричные 4.

    **Выбор уровня и уточнение (`IssuePathRequest` → `ArrangePath`):**

    1. `heurGoalDist2D = Heuristic(старт) + |goal.y - start.y| / SQUARE_SIZE` (эвристика 2D + перепад высоты).
    2. Если `heurGoalDist2D <= MAXRES_SEARCH_DISTANCE * modInfo.pfRawDistMult` (`pfRawDistMult = 1.25` → ~62.5 клетки) — делается **raw path search** (`AllowRawPathSearch(true)`), прямой поиск `DoRawSearch` в `CPathFinder` (`MoveDef::DoRawSearch`).
    3. Если raw не дал `IPath::Ok`, перебираются уровни от max к low, пропуская те, чья дистанция меньше `heurGoalDist2D`; берётся лучший результат (`GEQ` предпочтительнее). Для каждого уровня `nodeLimits[n] = MAX_SEARCHED_NODES_* >> 3` (8192 узла) при поиске `ArrangePath` (глобальный массив 65536, фактический лимит на запрос — 8192).
    4. Если полного пути нет и `heurGoalDist2D > 200`, выполняется fallback-поиск на med-уровне без ограничения дистанции.
    5. `MultiPath` хранит `lowResPath`, `medResPath`, `maxResPath`; `ArrangePath` уточняет сегменты: `LowRes2MaxRes` отрезает нижние точки, пока расстояние до следующей точки `< MAXRES_SEARCH_DISTANCE_EXT = 50*0.4*SQUARE_SIZE = 20*SQUARE_SIZE`, и запускает max-res поиск с лимитом `MAX_SEARCHED_NODES_ON_REFINE = 8000`.
    6. `NextWayPoint`: при `searchResult == Unitialized` возвращает временную точку с `y=-1`; ест точки `maxResPath.path` (с конца, путь хранится в обратном порядке), пока следующая точка ближе `radius` к `callerPos`; при необходимости уточнения (`extendMaxResPath && !synced`) — синхронное уточнение, при `synced` — фоновая задача `PathSearch` + `PathExtension`.

    **Очередь и кэш HAPFS:** `RequestPath` с `synced && !immediateResult` переиспользует активный `PathSearch`/`pathID` для того же `caller`; `immediateResult` или `!synced` вызывают `IssuePathRequest` сразу. `Update()` обновляет heat map, выполняет `PathSearch` в многопоточной секции и удаляет сущности поиска. `CPathCache` кэширует пути по блокам (`pathCache[synced]`), файлы лежат в `cache/paths/<map>.<pe|pe2>-<hash>.zip`. `TerrainChange` вызывает `MapChanged` у med/low оценщиков; `Update` пересчитывает блоки порциями (`SQUARES_TO_UPDATE = 8000`).

    **Heat map (только HAPFS, только max-res PF):** размер `mapDims.hmapx × mapDims.hmapy` (1 запись на 2×2 клетки). `UpdatePath` каждый кадр вызывает `AddHeat(owner, this, pathID)`; при `!owner->moveDef->heatMapping` (default `false`) — выход. Heat распределяется по точкам пути с весом `((N-i)/N) * heatProduced` (`heatProduced = GAME_SPEED*2 = 60`), в клетку пишется максимум; `heatMod` default `(1/(GAME_SPEED*2))*0.25 = 1/240`. `GetHeatCost` возвращает `md.heatMod * value` для чужих следов (свой след не мешает); затухание — `++heatMapOffset` каждый `Update`, эффективный heat уменьшается на 1 за кадр (~60 кадров = 2 с). В `CPathFinder::PathNode::GetCost` heatCost применяется только если `pfDef.testMobile`: `(1 + heatCost) * directionCost / speedMod + extraCost`. PE heatCost не использует.

    **Flow map:** `PathFlowMap` инициализируется (`PATH_FLOWMAP_XSCALE = 32`), но `PathFlowMap::Update()` сразу `return;` (остальной код в `#if 0`); в `PathManager::Update`/`UpdatePath` вызовы `AddFlow` закомментированы; `flowCost` в `PathFinder`/`PathEstimator` закомментирован. Поля `MoveDef.flowMapping`/`flowMod` парсятся, но на стоимость не влияют.

    **Extra costs HAPFS:** `SetNodeExtraCosts(costs, sizex, sizez, synced)` проверяет `1 <= sizex <= mapDims.mapx`, `1 <= sizez <= mapDims.mapy`, затем устанавливает оверлей во всех копиях max-res PF и в общих med/low буферах через `PathNodeStateBuffer::SetNodeExtraCosts`. `GetNodeExtraCost(x,z,synced)` читает из max-res буфера текущего потока; координаты — клетки heightmap, индекс масштабируется по `dsf = mr/er[synced]` или `ps`. `GetNodeExtraCosts(synced)` возвращает указатель активного оверлея. Стоимость: `nodeCost = (1 + heatCost) * dirCost / speedMod + extraCost` (PF), `vertexCost + extraCost` (PE).

    **QTPFS:** на каждый `MoveDef` создаётся `NodeLayer`; корневой размер — наибольшая степень двойки ≤ `QTPFS_MAX_NODE_SIZE = 64`, делящая размеры карты; минимум `QTPFS_BAD_ROOT_NODE_SIZE = 32`. Параметры `mapinfo.lua` `pfs.qtpfsConstants`: `minNodeSizeX/Z = 8` (clamp ≥1), `maxNodeDepth = 16`, `numSpeedModBins = 10`, `minSpeedModVal = 0`, `maxSpeedModVal = 2`, `layersPerUpdate = 5` и `maxTeamSearches = 25` (читаются в статические `LAYERS_PER_UPDATE`/`MAX_TEAM_SEARCHES`, но в pinned commit дальше не используются), `maxNodesSearched = 0`, `maxRelativeNodesSearched = 0` (0 → modrule-значения). `QTPFS_MAP_DAMAGE_SIZE = 16` клеток. Узел дробится, если разброс проходимости/скорости превышает допустимый; `needSplit |= (xsize() > QTPFS_MAP_DAMAGE_SIZE)`; `wantSplit &= (xsize() > 16) && !UseShortestPath()`. `preferShortestPath` включается в `NodeLayer::Init` (`useShortestPath = md->preferShortestPath`). `AllowDirectionalPathing()` QTPFS не переопределяет → `false`. `QTNode` хранит `moveCostAvg`, бины скорости, флаги open/closed/exit-only; полностью закрытый узел получает `QTPFS_POSITIVE_INFINITY`, частично закрытый — `QTPFS_CLOSED_NODE_COST * (numClosedSquares / area)`.

    **Поиск QTPFS:** `PATH_SEARCH_ASTAR = 0`, `PATH_SEARCH_DIJKSTRA = 1`; `QueueSearch` создаёт A* с эвристикой `PathSpeedModInfoSystem`. Двунаправленный поиск (`SEARCH_FORWARD`/`SEARCH_BACKWARD`); если есть `pathOwner` (юнит): `absoluteLimit = max(MAP_MAX_NODES_SEARCHED, modInfo.qtMaxNodesSearched)`, `relativeLimit = nodeLayer->GetNumOpenNodes() * max(MAP_RELATIVE_MAX_NODES_SEARCHED, modInfo.qtMaxNodesSearchedRelativeToMapOpenNodes)`, `nodeSearchLimit = max(absoluteLimit, relativeLimit) >> 1` на направление; если `pathOwner == nullptr` (например, `Spring.RequestPath`) — `nodeSearchLimit = INT_MAX`. Partial searches (`QTPFS_SUPPORT_PARTIAL_SEARCHES`) возвращают частичный путь до ближайшего достижимого узла; `CurrentWaypointIsUnreachable`/`NextWayPointIsUnreachable` сообщают об этом. Path repair при изменении рельефа сохраняет «чистую» часть (`GetFirstNodeIdOfCleanPath`), проверяет длину остатка ≥ `qtRefreshPathMinDist` (512). Path sharing — `SharedPathChain`/`sharedPaths`, partial — `PartialSharedPathChain`/`partialSharedPaths` (`QTPFS_SHARE_PATH_MIN_SIZE = 2`, `MAX_SIZE = 16`, partial max 32). Сглаживание (`QTPFS_SMOOTH_PATHS`) — не более `QTPFS_MAX_SMOOTHING_ITERATIONS = 1`. Raw path — прямой тест для коротких запросов; временные точки — `SQUARE_SIZE` в сторону цели с `y=-1`.

    **Запросы QTPFS:** `RequestPath` → `QueueSearch`; при `immediateResult` и `pathID != 0` — `ExecuteImmediateSearch` (`assert(object == nullptr)`). Обычный synced-запрос юнита идёт в `externalRegistry` (`PendingPathRequestDetails`/`PathIsTemp`), затем `RequestPathInternalSystem` и `for_mt_background` выполняют `ProcessPathSearch`; результат синхронизируется через `SyncUpdatedPathsSystem`. `TerrainChange` → `MapChanged`: помечает блоки 16×16 в `damageQueue`, за кадр обновляется до 16 блоков на слой (`progressiveUpdates` с `modInfo.pfUpdateRateScale`), затем `pathCache.MarkDeadPaths` помечает затронутые пути (`PathIsDirty`), удаляет их из sharing, `QueueDeadPathSearches` перезапрашивает dirty-пути. `PathUpdated(pathID)` = `path->GetNumPathUpdates() > 0`; `ClearPathUpdated` сбрасывает счётчик. `GetPathWayPoints` QTPFS возвращает точки пути и `starts = {0,0,0}` (совместимость с tri-layer; `LuaPathFinder::PushPathNodes` прибавляет 1).

    **Потоки:** HAPFS `pathFinderGroups = ThreadPool::GetNumThreads()`, создаётся `PATH_ALL_LEVELS * groups` объектов (`CPathFinder` + 2×`CPathEstimator` на поток), у каждого потока свои буферы состояния/heat/extra costs. QTPFS использует `ThreadPool::GetNumThreads()` в `Init/Update`; `CONFIG(int, PathingThreadCount)` и локальная `GetNumThreads()` объявлены, но в pinned commit не используются. `WorkerThreadCount` (default `-1`, авто; 0 = main thread) задаёт число потоков ThreadPool.

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [IPathManager.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/IPathManager.h#L16-L184), [IPathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/IPathManager.cpp#L11-L25), [PFSTypes.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/PFSTypes.h#L6-L11).
    - [ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L131-L145), [ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L193-L237) — modrules PFS.
    - [HAPFS/PathManager.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.h#L115-L177), [HAPFS/PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L281-L574), [HAPFS/PathConstants.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathConstants.h#L11-L121) — HAPFS.
    - [QTPFS/PathManager.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.h#L51-L96), [QTPFS/PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L788-L1071), [QTPFS/PathEnums.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathEnums.h#L39-L42), [QTPFS/PathDefines.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathDefines.h#L7-L40) — QTPFS.
    - [MapInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L460-L480) — `pfs.qtpfsConstants`.
    - [MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L169-L176), [MoveDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L257-L271) — `PostSimInit` и heat/flow.
    - [GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L579-L580), [GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L772-L890), [GroundMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L2320-L2365) — использование пути.
    - [LuaPathFinder.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L118-L260), [LuaPathFinder.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L342-L458) — Lua API путей и overlay-стоимости.

    Статус: архитектура, лимиты и поведение — `VERIFIED_SOURCE` по коду pinned commit; примеры Lua — `PARTIAL` (иллюстрация API, не запускались). Подробные алгоритмы и производительность — в [algorithms.md](algorithms.md), [movemath.md](movemath.md), [performance.md](performance.md).

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Lua/LuaPathFinder.cpp#L249-L250`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L249-L250)
    - [`rts/Lua/LuaPathFinder.cpp#L342-L369`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L342-L369)
    - [`rts/Lua/LuaPathFinder.cpp#L444-L458`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaPathFinder.cpp#L444-L458)
    - [`rts/Sim/Misc/ModInfo.cpp#L131`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L131)
    - [`rts/Sim/Misc/ModInfo.cpp#L134-L135`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L134-L135)
    - [`rts/Sim/Misc/ModInfo.cpp#L193`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L193)
    - [`rts/Sim/Misc/ModInfo.cpp#L411`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L411)
    - [`rts/Sim/MoveTypes/GroundMoveType.cpp#L663`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L663)
    - [`rts/Sim/Path/HAPFS/PathManager.cpp#L1011-L1050`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L1011-L1050)
    - [`rts/Sim/Path/HAPFS/PathManager.cpp#L445-L478`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L445-L478)
    - [`rts/Sim/Path/HAPFS/PathManager.cpp#L601-L608`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L601-L608)
    - [`rts/Sim/Path/IPathManager.h#L176-L179`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/IPathManager.h#L176-L179)
    - [`rts/Sim/Path/IPathManager.h#L29-L30`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/IPathManager.h#L29-L30)
    - [`rts/Sim/Path/IPathManager.h#L44-L86`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/IPathManager.h#L44-L86)
    - [`rts/Sim/Path/QTPFS/PathManager.cpp#L1783-L1788`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L1783-L1788)
    - [`rts/Sim/Path/QTPFS/PathManager.cpp#L1881-L1891`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L1881-L1891)
    - [`rts/Sim/Path/QTPFS/PathSearch.cpp#L562-L571`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathSearch.cpp#L562-L571)

## Связанные материалы

- [algorithms.md](algorithms.md) — HAPFS (3 уровня, refinement, heat map, extra costs) и QTPFS (quadtree, A*/Dijkstra, partial searches, path sharing, smoothing, cache).
- [movemath.md](movemath.md) — `CMoveMath`: скорость на клетке, уклон/глубина/тип местности, вода, `BlockTypes`, футпринт, `TestMoveSquare`, `IsNonBlocking`, `CrushResistant`.
- [performance.md](performance.md) — стоимость, лимиты, потоки, размеры карт, практические рекомендации.
- [movement/ground.md](../movement/ground.md) — как `CGroundMoveType` запрашивает и использует путь.
- [maps/mapinfo.md](../maps/mapinfo.md#константы-qtpfs-pfsqtpfsconstants) — константы QTPFS в `mapinfo.lua`.
- [maps/terrain-deformation.md](../maps/terrain-deformation.md) — влияние деформации на пути.

## Следующий шаг

[Перейти к разделу «Карты» →](../maps/index.md)

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Движение юнитов](../movement/index.md){ .md-button }

[Далее: Карты →](../maps/index.md){ .md-button .md-button--primary .lesson-next }

</div>
