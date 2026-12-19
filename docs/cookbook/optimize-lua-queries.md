# Оптимизировать Lua-запросы (кэш, пространственные выборки, watch-фильтры)

**Статус:** `VERIFIED_SOURCE` для используемых API; рекомендации по производительности основаны на исходниках, **замеров в движке не проводилось** (`PARTIAL`/`UNVERIFIED` для численного выигрыша).

## Задача

Уменьшить нагрузку Lua-кода в synced-гаджетах и LuaUI-виджетах: убрать лишние создания таблиц, полные переборы юнитов каждый кадр и дорогие call-in'ы.

## Контекст

- Synced-код выполняется на каждом клиенте каждый sim-кадр (`GameFrame`), поэтому тяжёлые операции в нём напрямую снижают скорость симуляции и могут влиять на сетевую игру.
- LuaUI-код выполняется каждый draw-frame (часто чаще 30 раз/с), поэтому `DrawScreen`/`Update` должны быть максимально дешёвыми.
- Основные инструменты: пространственные выборки (`Spring.GetUnitsInCylinder`/`Rectangle`), кэширование таблиц/полей, троттлинг по `GameFrame`, фильтры `Script.SetWatch*`, локальные ссылки на функции, замеры через `Spring.GetTimer`/`GetFPS`.

## Минимальный пример: было / стало

### Было (дорого каждый кадр)

```lua
function gadget:GameFrame(frame)
    local enemiesNearBase = {}
    local allUnits = Spring.GetAllUnits()          -- новая таблица всех юнитов
    for _, unitID in ipairs(allUnits) do
        local ud = UnitDefs[Spring.GetUnitDefID(unitID)] -- прокси-таблица на каждое обращение
        if ud and ud.canAttack then
            local x, y, z = Spring.GetUnitPosition(unitID)
            if x and math.abs(x - 1000) < 300 and math.abs(z - 1000) < 300 then
                enemiesNearBase[#enemiesNearBase + 1] = unitID
            end
        end
    end
end
```

### Стало (пространственная выборка + троттлинг)

```lua
-- LuaRules/Gadgets/optimized_query.lua
function gadget:GetInfo()
    return {
        name    = "Optimized Query",
        desc    = "Пример пространственной выборки и кэширования",
        author  = "Me",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

if not gadgetHandler:IsSyncedCode() then
    return false
end

local BASE_TEAM = 0
local BASE_X, BASE_Z = 1000, 1000
local RADIUS = 300
local TICK = 15 -- раз в 15 кадров (0.5 с при 30 Гц)

function gadget:GameFrame(frame)
    if frame % TICK ~= 0 then
        return
    end
    -- Пространственный запрос через QuadField вместо перебора всех юнитов
    local units = Spring.GetUnitsInCylinder(BASE_X, BASE_Z, RADIUS)
    local attackers = 0
    for i = 1, #units do
        local unitID = units[i]
        local unitTeam = Spring.GetUnitTeam(unitID)
        -- проверка принадлежности/вражды по уже известным полям
        if unitTeam and not Spring.AreTeamsAllied(unitTeam, BASE_TEAM) then
            attackers = attackers + 1
        end
    end
    -- используйте attackers по назначению
end
```

> `BASE_TEAM` — команда, чью базу мы защищаем (в примере это команда 0). В synced-контексте нет «команды локального игрока» (`Spring.GetMyTeamID` — unsynced API), поэтому сравнивайте с конкретным TeamID/AllyTeamID из логики игры. Пример показывает структуру запроса, а не готовую игровую логику.

## Приёмы

### 1. Пространственные выборки вместо `GetAllUnits`

- `Spring.GetUnitsInCylinder(x, z, radius)` возвращает `UnitID[]` юнитов в радиусе (2D-цилиндр) через `QuadField` ([`LuaSyncedRead.cpp#L3086`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3086)).
- `Spring.GetUnitsInRectangle(xmin, zmin, xmax, zmax)` — прямоугольная выборка ([`LuaSyncedRead.cpp#L2996`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2996)).
- `Spring.GetUnitsInSphere(x, y, z, radius)` — сферическая выборка ([`LuaSyncedRead.cpp#L3127`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3127)).
- `Spring.GetTeamUnits(teamID)` возвращает таблицу юнитов команды; `GetAllUnits()` — **все** активные (в LuaUI — ещё и радарные призраки) ([`LuaSyncedRead.cpp#L2431`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2431)). Для «кто рядом с точкой» используйте пространственный запрос.

### 2. Кэшируйте `UnitDefs`-поля

`UnitDefs[unitDefID]` — прокси-таблица с метатаблицей `__index`, которая на каждое чтение строкового поля ищет его в `ParamMap` ([`LuaUnitDefs.cpp#L95`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L95)). Если поле нужно в горячем цикле, вынесите его в обычную таблицу один раз:

```lua
local unitSpeed = {}
for unitDefID, ud in pairs(UnitDefs) do
    unitSpeed[unitDefID] = ud.speed or 0
end
-- в цикле: local speed = unitSpeed[Spring.GetUnitDefID(unitID)] or 0
```

Аналогично кэшируйте `WeaponDefs`, `FeatureDefs`, `UnitDefs[id].radius` и т. п.

### 3. Троттлинг по `GameFrame`

Не выполняйте периодическую логику каждый кадр:

```lua
local SLOW_INTERVAL = 30 -- 1 секунда при 30 Гц
function gadget:GameFrame(frame)
    if frame % SLOW_INTERVAL ~= 0 then
        return
    end
    -- тяжёлая проверка/обход здесь
end
```

Для LuaUI, наоборот, привязывайте игровую логику к `GameFrame`, а не к `Update`/`DrawScreen`; тяжёлое обновление можно делать по таймеру (`Spring.GetTimer`/`DiffTimers`) или при изменении состояния.

### 4. Фильтры `Script.SetWatch*` для дорогих call-in'ов

Движок не рассылает некоторые дорогие call-in'ы для всех юнитов/оружий, пока вы не зарегистрируете defID:

- `Script.SetWatchUnit(unitDefID, true)` — включает `UnitUnitCollision`, `UnitFeatureCollision`, `UnitMoveFailed` для данного `UnitDefID` ([`LuaHandleSynced.cpp#L2279`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2279));
- `Script.SetWatchFeature(featureDefID, true)` — для feature-коллизий;
- `Script.SetWatchProjectile(weaponDefID, true)` — `ProjectileCreated`/`ProjectileDestroyed`;
- `Script.SetWatchExplosion(weaponDefID, true)` — explosion call-in'ы;
- `Script.SetWatchWeapon(weaponDefID, true)` — эквивалент трёх предыдущих (projectile + explosion + allow-target); лучше регистрировать только нужное ([`LuaHandleSynced.cpp#L2307`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2307));
- `Script.SetWatchAllowTarget(weaponDefID, true)` — `AllowWeaponTarget`/`AllowWeaponTargetCheck`.

Регистрируйте только те defID, которые реально отслеживаете, и снимайте watch в `Shutdown` (если гаджет может перезагружаться).

### 5. Локальные ссылки на API и переиспользование таблиц

```lua
local spGetUnitsInCylinder = Spring.GetUnitsInCylinder
local spGetUnitPosition = Spring.GetUnitPosition
local spGetUnitTeam = Spring.GetUnitTeam
local spEcho = Spring.Echo
```

- Глобальные таблицы `Spring.*` индексируются каждый вызов; локальная ссылка экономит поиск.
- Не создавайте новые таблицы в `GameFrame`/`DrawScreen`, если можно переиспользовать одну (например, `local cache = {}; cache[#cache+1] = ...; затем очищать`).
- В LuaUI не вызывайте `Spring.GetSelectedUnits()`, `GetTeamResources()` по нескольку раз за кадр: сохраните результат в локальную переменную/поле виджета.
- Не вызывайте `Spring.Echo`/`Spring.Log` в горячем цикле — запись в лог дорогая и засоряет `infolog.txt`.

### 6. Избегайте копирования `SYNCED` и тяжёлых `SendToUnsynced`

- `SYNCED` в unsynced `LuaRules`/`LuaGaia` при каждом обращении копирует значение/таблицу; в LuaUI его нет ([`LuaSyncedTable.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedTable.cpp)). Не используйте `SYNCED` в цикле по кадру; предпочтите `RulesParam` или локальную копию.
- `SendToUnsynced` с большой таблицей каждый кадр — дорогая операция (рекурсивное копирование); отправляйте дельты/события и не дублируйте данные, которые UI может прочитать через `RulesParam`.

### 7. Измеряйте

```lua
local timer = Spring.GetTimer()
local frames = 0

function widget:Update()
    frames = frames + 1
    if frames >= 120 then
        local elapsed = Spring.DiffTimers(Spring.GetTimer(), timer)
        Spring.Echo(string.format("[perf] %.3f ms/frame", elapsed * 1000 / 120))
        timer = Spring.GetTimer()
        frames = 0
    end
end
```

- `Spring.GetTimer()`/`Spring.DiffTimers` — время в секундах; `Spring.GetFPS()`, `Spring.GetDrawSeconds()`, `Spring.GetDisplayTiming()` — показатели рендера ([`LuaUnsyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp)).
- Tracy-профилирование и встроенные таймеры — [../performance/index.md](../performance/index.md), [../performance/profiling.md](../performance/profiling.md).
- Сравнивайте «до/после» на одинаковой сцене/карте и количестве юнитов; не оптимизируйте без профиля.

## Ограничения

- Кэш `UnitID` устаревает после уничтожения юнита (ID переиспользуются): проверяйте `Spring.ValidUnitID` или обновляйте кэш в `UnitCreated`/`UnitDestroyed`.
- `GetUnitsInCylinder`/`GetUnitsInRectangle` возвращают новую таблицу при каждом вызове; не вызывайте их для каждого юнита в цикле — один запрос на область/радиус.
- Оптимизация synced-кода не должна менять порядок/результат симуляции; троттлинг `GameFrame` и кэши должны быть детерминированными у всех клиентов.
- Численные выигрыши не измерялись в рамках этого рецепта (`PARTIAL`/`UNVERIFIED` для производительности); проверяйте на своей нагрузке.

## Связанные разделы

- [../widgets/performance.md](../widgets/performance.md) · [../gadgets/performance.md](../gadgets/performance.md) · [../performance/index.md](../performance/index.md) · [../performance/level2-lua.md](../performance/level2-lua.md)
- [shot-event.md](shot-event.md) · [diagnose-desync.md](diagnose-desync.md) · [../lua-api/namespaces/script.md](../lua-api/namespaces/script.md)
