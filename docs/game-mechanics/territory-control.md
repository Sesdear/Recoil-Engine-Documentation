# Территориальный контроль и зоны влияния

**Статус:** нативной системы территориального контроля, зон влияния и «захвата секторов» в Recoil Engine `2026.11.11` **нет** — `UNSUPPORTED`. В движке есть примитивы для запросов юнитов в области, правила (`RulesParams`) и механизм захвата конкретных юнитов (`CMD_CAPTURE`); всё остальное — Lua-логика мода (`EXPERIMENTAL`, примеры не запускались в движке).

## Что есть нативно, а чего нет

| Возможность | Статус | Примечание |
|---|---|---|
| Захват конкретного юнита строителем | `VERIFIED_SOURCE` | `CMD_CAPTURE`, `CBuilder::UpdateCapture`, `CUnit::ChangeTeam` — см. [../construction/capture.md](../construction/capture.md) |
| Захват здания/территории по «очкам влияния» | `UNSUPPORTED` | Нет ни структуры «сектор», ни владельца клетки, ни накопления влияния |
| Запрос юнитов в радиусе/прямоугольнике/сфере/боксе | `VERIFIED_SOURCE` | `Spring.GetUnitsInCylinder/Rectangle/Sphere/Box` |
| Хранение владельца сектора/прогресса | `VERIFIED_SOURCE` (примитив) | `Spring.SetGameRulesParam`/`SetTeamRulesParam` или Lua-таблицы; сохраняется в `.ssf` как состояние LuaRules |
| Отрисовка границ/зон | Не в движке | Рисуется LuaUI (`gl.*`/шейдеры/декали) или отдельными юнитами-маркерами; нативного API зон нет |
| Модификаторы дохода/скорости по территории | `UNSUPPORTED` (нативно) | Реализуется через `AllowUnitBuildStep`/`GameFrame`/ресурсы или `UnitRulesParam`, либо через `UnitDef`-террейны/`MoveDef` |

## Примитивы для запросов

| API | Параметры | Возврат / особенности | Источник | Статус |
|---|---|---|---|---|
| `Spring.GetUnitsInCylinder(x, z, radius [, allegiance])` | Центр в плоскости XZ, радиус; `allegiance` — см. ниже | Массив `UnitID[]`; фильтрация по `QuadField` + 2D-проверка | [`LuaSyncedRead.cpp#L3079-L3115`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3079-L3115) | `VERIFIED_SOURCE` |
| `Spring.GetUnitsInRectangle(xmin, zmin, xmax, zmax [, allegiance])` | Прямоугольник в плоскости XZ | `UnitID[]`; без `FullRead` к области применяется radar error | [`LuaSyncedRead.cpp#L2988-L3035`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2988-L3035) | `VERIFIED_SOURCE` |
| `Spring.GetUnitsInSphere(x, y, z, radius [, allegiance])` | 3D-сфера | `UnitID[]` | [`LuaSyncedRead.cpp#L3120-L3165`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3120-L3165) | `VERIFIED_SOURCE` |
| `Spring.GetUnitsInBox(xmin, ymin, zmin, xmax, ymax, zmax [, allegiance])` | 3D AABB | `UnitID[]` | [`LuaSyncedRead.cpp#L3037-L3077`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3037-L3077) | `VERIFIED_SOURCE` |
| `Spring.GetUnitPosition(unitID [, midPos, aimPos])` | Позиция юнита (при `midPos`/`aimPos` — дополнительные координаты) | `x, y, z [, mx,my,mz, ax,ay,az]` | [`LuaSyncedRead.cpp#L4474-L4494`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4474-L4494) | `VERIFIED_SOURCE` |
| `Spring.GetUnitTeam(unitID)` / `GetUnitAllyTeam(unitID)` | Владелец юнита | `teamID` / `allyTeamID` | [`LuaSyncedRead.cpp#L4113-L4140`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4113-L4140) | `VERIFIED_SOURCE` |
| `Spring.SetTeamRulesParam` / `SetGameRulesParam` / `SetUnitRulesParam` | Хранение скалярных значений | Синхронизируется, видно LuaUI (с учётом access-флагов) | [`LuaSyncedCtrl.cpp#L1557-L1765`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1557-L1765) | `VERIFIED_SOURCE` |

### Значения `allegiance`

`LuaUtils::ParseAllegiance` ([`LuaUtils.h#L80-L90`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.h#L80-L90), [`LuaUtils.cpp#L1837-L1856`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L1837-L1856), `VERIFIED_SOURCE`):

| Значение | Константа | Смысл |
|---|---|---|
| нет аргумента / `nil` | `AllUnits = -1` | Все юниты |
| `-2` | `MyUnits` | Только свои (для `FullRead` отрицательные значения превращаются в `AllUnits`) |
| `-3` | `AllyUnits` | Свои + союзники |
| `-4` | `EnemyUnits` | Враги |
| `>= 0` | `TeamID` | Только юниты указанной команды |

В `LuaRules` (`FullRead`) отрицательные значения фактически дают `AllUnits`, то есть фильтр «враги/союзники» работает в не-FullRead контекстах (например, LuaUI) и при явном `teamID`. Проверяйте `Spring.GetUnitTeam`/`GetUnitAllyTeam`, если нужна точная фильтрация.

## Паттерны реализации территории в Lua

### Вариант A: Grid ownership (сетка секторов)

Сектор — прямоугольник фиксированного размера (например, `sectorSize = 1024` эльмов). Владелец сектора — команда/альянс, у которой есть юниты/здания в секторе, либо накоплен «вес влияния». Состояние хранится в Lua-таблице и дублируется в `RulesParams` для UI.

```lua
-- Иллюстративно; не запускалось в движке. LuaRules (synced).
local SECTOR_SIZE = 1024
local CAPTURE_RADIUS = 512
local UPDATE_EVERY = 60             -- 2 секунды при GAME_SPEED = 30

local sectorOwner = {}              -- key "sx:sz" -> teamID or nil
local sectorProgress = {}           -- key "sx:sz" -> { [teamID] = influence }

local function sectorKey(x, z)
    return math.floor(x / SECTOR_SIZE) .. ":" .. math.floor(z / SECTOR_SIZE)
end

local function sectorCenter(sx, sz)
    return (sx + 0.5) * SECTOR_SIZE, (sz + 0.5) * SECTOR_SIZE
end

local function updateSectors()
    -- Сбрасываем накопленное влияние за прошедший интервал.
    for k in pairs(sectorProgress) do sectorProgress[k] = {} end
    local function bucketFor(key)
        local bucket = sectorProgress[key]
        if not bucket then
            bucket = {}
            sectorProgress[key] = bucket
        end
        return bucket
    end

    -- Вес: боевые юниты и здания дают разное влияние.
    for _, unitID in ipairs(Spring.GetAllUnits()) do
        local teamID = Spring.GetUnitTeam(unitID)
        local defID = Spring.GetUnitDefID(unitID)
        local ud = defID and UnitDefs[defID]
        if teamID and ud then
            local x, _, z = Spring.GetUnitPosition(unitID)
            if x and z then
                local key = sectorKey(x, z)
                local weight = ud.isBuilding and 2 or 1
                local bucket = bucketFor(key)
                bucket[teamID] = (bucket[teamID] or 0) + weight
            end
        end
    end

    for key, bucket in pairs(sectorProgress) do
        local bestTeam, bestScore = nil, 0
        local secondTeam, secondScore = nil, 0
        for teamID, score in pairs(bucket) do
            if score > bestScore then
                secondTeam, secondScore = bestTeam, bestScore
                bestTeam, bestScore = teamID, score
            elseif score > secondScore then
                secondTeam, secondScore = teamID, score
            end
        end

        if bestTeam and bestScore > secondScore then
            if sectorOwner[key] ~= bestTeam then
                local oldOwner = sectorOwner[key]
                sectorOwner[key] = bestTeam
                -- Публикуем для UI (player-specific лучше через TeamRulesParam).
                Spring.SetGameRulesParam("sector:" .. key, bestTeam)
            end
        end
    end
end

function GameFrame(frame)
    if frame % UPDATE_EVERY == 0 then
        updateSectors()
    end
end

-- Чтение владельца сектора из любого synced-контекста:
function GetSectorOwner(x, z)
    return sectorOwner[sectorKey(x, z)]
end
```

Проблемы этого примера, которые нужно учесть в реальном моде:

- `Spring.GetAllUnits()` каждый интервал — дорого при десятках тысяч юнитов; лучше обновлять список по call-in'ам `UnitCreated`/`UnitFinished`/`UnitDestroyed` или поддерживать `UnitRulesParam`/позиции через кэш.
- Нет нативного «влияния»: веса, радиусы, требования к зданиям — полностью ваша логика.
- `sectorProgress[key]` создаётся через `bucketFor(key)`; не обращайтесь к `sectorProgress[key]` напрямую до создания.
- `Spring.SetGameRulesParam` виден всем (с учётом access-флагов); для скрытой информации используйте `SetTeamRulesParam`/`SetUnitRulesParam` с `access` (см. [../economy/custom-resources.md](../economy/custom-resources.md)).

### Вариант B: Зоны вокруг зданий/юнитов (aura-контроль)

Вместо сетки можно считать зону контроля от конкретных объектов:

1. При `UnitFinished(unitID, unitDefID, teamID)` проверять `UnitDefs[unitDefID].customParams.controlRadius` (число) и добавлять запись `{unitID, x, z, radius, teamID}`.
2. В `GameFrame` (раз в секунду) проверять, какие вражеские юниты находятся в зоне (`Spring.GetUnitsInCylinder(x, z, radius, enemyTeamID)`), и либо применять эффект, либо накапливать `controlProgress`.
3. При `UnitDestroyed`/`UnitGiven`/`UnitTaken` удалять/пересчитывать запись. **Важно:** при захвате/передаче Lua получает `UnitTaken`/`UnitGiven` (а не `UnitDestroyed`), поэтому подписывайтесь и на них.

Нативного «захвата здания без строителя» нет: `CUnit::ChangeTeam` вызывается из `CMD_CAPTURE` (`CBuilder::UpdateCapture`), `Spring.TransferUnit`, при передаче всех юнитов команды (`CTeam::GiveEverythingTo`, в т. ч. по сети/`/give`) и т. п. ([`Unit.cpp#L1600-L1676`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1600-L1676), [`NetCommands.cpp#L1182-L1195`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L1182-L1195), `VERIFIED_SOURCE`). Если нужен «территориальный» переход здания, вызывайте `Spring.TransferUnit(buildingID, newTeam, false, true)` из Lua при выполнении условия (или отправляйте `CMD_CAPTURE` строителем).

### Вариант C: ресурсные/экономические территории

Территория может давать экономический эффект без изменения рельефа:

- `TeamRulesParam` хранит число секторов/бонус;
- в `GameFrame` раз в секунду начисляется доход через `Spring.AddTeamResource(teamID, "metal", bonus)` (учитывает `incomeMultiplier`, идёт в статистику как производство — см. [../economy/storage-and-income.md](../economy/storage-and-income.md));
- либо модифицируется `SetUnitResourcing` для конкретных юнитов-добытчиков.

Помните о производительности: `AddTeamResource` каждую секунду для многих команд дёшев, но `GetUnitsInCylinder`/`GetAllUnits` каждый кадр — нет.

## Типичные ошибки

| Ошибка | Последствие / как правильно |
|---|---|
| Искать нативные `Spring.SetTerritoryOwner` / `Game.territories` | Отсутствуют (`UNSUPPORTED`); храните состояние в Lua/`RulesParams` |
| Хранить сложную таблицу в `RulesParam` | Поддерживаются только `bool`/`number`/`string`; таблица не сохранится/не прочитается как ожидается |
| Использовать `GetAllUnits()` каждый кадр | Дорого; используйте события и интервал ≥ 30 кадров, кэшируйте |
| Забыть про `FullRead` и `allegiance` | В `LuaRules` отрицательные значения `allegiance` трактуются как `AllUnits`; проверяйте команду вручную |
| Считать, что `SetGameRulesParam` скрывает данные | Он доступен всем в пределах access-правил; для приватности используйте `TeamRulesParam`/`UnitRulesParam` с `access` |
| Ожидать сохранение в `.slsf` без кода | Lua-таблицы не сериализуются в `.slsf`; нужны `Callins:Save/Load` или `.ssf` (см. [missions-campaigns-save.md](missions-campaigns-save.md)) |
| Считать `UnitDestroyed` единственным событием смены владельца | При захвате/передаче приходят `UnitTaken`/`UnitGiven` (и `UnitCaptured` для AI); обрабатывайте их тоже |

## Связанные разделы

- [index.md](index.md), [support-matrix.md](support-matrix.md).
- [../construction/capture.md](../construction/capture.md) — нативный захват юнитов и `ChangeTeam`.
- [teams-allies-diplomacy.md](teams-allies-diplomacy.md) — команды и альянсы.
- [visibility-fog-of-war-los-radar-sonar.md](visibility-fog-of-war-los-radar-sonar.md) — видимость и `losStatus`.
- [../economy/custom-resources.md](../economy/custom-resources.md) — `RulesParams` и пользовательские ресурсы.
- [../performance/level2-lua.md](../performance/level2-lua.md) — производительность Lua.
