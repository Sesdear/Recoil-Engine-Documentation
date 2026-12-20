# Территориальный контроль и зоны влияния

Страница объясняет, как построить территориальный контроль или зоны влияния в Recoil Engine `2026.11.11`, где нативной системы нет: показывает примитивы запросов юнитов в области, правила `RulesParams`, нативный захват конкретных юнитов и три Lua-паттерна (сетка секторов, aura вокруг зданий, экономические территории). Практические примеры идут первыми, источники и технические детали — в закрытых блоках.

??? info "Источники и проверка достоверности"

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
                local weight = ud.isBuilding() and 2 or 1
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
- `ud.isBuilding()` — функция-предикат; вызов обязателен (в отличие от boolean-поля).
- Переменные `CAPTURE_RADIUS`, `sectorCenter`, `oldOwner` в заготовке демонстрируют точки расширения; для минимального примера их можно удалить.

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

## Пример кода: минимальная зона контроля вокруг здания

```lua
-- Иллюстративно; не запускалось. LuaRules (synced).
local zones = {} -- unitID -> { teamID = n, x = x, z = z, radius = r }

local function readRadius(defID)
    local ud = UnitDefs[defID]
    local v = ud and ud.customParams and tonumber(ud.customParams.controlRadius)
    return v or 0
end

function UnitFinished(unitID, unitDefID, teamID)
    local radius = readRadius(unitDefID)
    if radius > 0 then
        local x, _, z = Spring.GetUnitPosition(unitID)
        if x and z then
            zones[unitID] = { teamID = teamID, x = x, z = z, radius = radius }
        end
    end
end

function UnitDestroyed(unitID)
    zones[unitID] = nil
end

function UnitTaken(unitID, unitDefID, oldTeam, newTeam)
    -- До фактической смены команды; после смены придёт UnitGiven.
end

function UnitGiven(unitID, unitDefID, newTeam, oldTeam)
    local zone = zones[unitID]
    if zone then
        zone.teamID = newTeam
    end
end
```

При реальном использовании добавьте периодическую проверку врагов в зоне через `Spring.GetUnitsInCylinder(x, z, radius, teamID)` и обновляйте позиции/радиусы зданий (здания неподвижны, но команда может меняться). Для `.slsf` сохраняйте таблицу `zones` через `Callins:Save`/`Load`.

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `SECTOR_SIZE` | number | `1024` в примере | Размер сектора в эльмах | `math.floor(x / SECTOR_SIZE)` |
| `UPDATE_EVERY` | int | `60` в примере | Интервал обновления секторов в кадрах | `frame % UPDATE_EVERY == 0` |
| `weight` | number | `1`/`2` в примере | Вклад юнита/здания во влияние сектора | `ud.isBuilding() and 2 or 1` |
| `allegiance` | int | `-1` (`AllUnits`) | Фильтр команд в запросах области; отрицательные в FullRead → `AllUnits` | `Spring.GetUnitsInCylinder(x, z, r, enemyTeamID)` |
| `customParams.controlRadius` | string | — | Пользовательский радиус зоны контроля здания | `controlRadius = "600"` |
| `sectorOwner` key | string | — | Ключ сектора `"sx:sz"` | `sectorOwner[sectorKey(x, z)]` |
| `sector:<key>` (`GameRulesParam`) | number/string | — | Публикация владельца сектора для UI | `Spring.SetGameRulesParam("sector:" .. key, bestTeam)` |
| `TransferUnit(unitID, newTeam, given, adjustUnitLimit)` | bool | — | Передача здания по территории | `Spring.TransferUnit(buildingID, newTeam, false, true)` |
| `controlProgress` | number | — | Накопление прогресса захвата зоны (ваша логика) | хранить в `TeamRulesParam`/таблице |

## Проверка в игре

1. Добавьте тестовое здание с `customParams.controlRadius = "600"` и запустите локальный матч с читами.
2. Создайте здание (`/cheat` + `/give ...`) и проверьте, что `UnitFinished` добавляет запись в `zones`, а `UnitDestroyed` удаляет.
3. Вызовите `Spring.GetUnitsInCylinder(x, z, 600, enemyTeam)` и убедитесь, что возвращаются только юниты указанной команды; в LuaRules с отрицательным `allegiance` проверьте, что возвращаются все, и отфильтруйте вручную.
4. Передайте юнит/здание другой команде через `Spring.TransferUnit`: проверьте вызовы `UnitTaken`/`UnitGiven` и обновление владельца в вашей таблице.
5. Для варианта A выведите `GameRulesParam("sector:...")` в LuaUI и сравните с картой; проверьте, что `GetAllUnits` не вызывается каждый кадр.
6. Для `.slsf` добавьте `Save`/`Load` и проверьте восстановление `sectorOwner`/`zones`; `.ssf` восстанавливает Lua state автоматически.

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
| `ud.isBuilding` используется как boolean | В Lua это функция-предикат; вызывайте `ud.isBuilding()` (иначе условие всегда истинно) |
| `customParams.controlRadius` используется без `tonumber` | В `customParams` значения строковые; преобразуйте через `tonumber` с значением по умолчанию |
| Рисование границ через LuaUI каждый кадр | Кэшируйте геометрию и пересчитывайте по событиям/интервалу; для сложных зон используйте декали/шейдеры |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Захват и смена команды.** `CUnit::ChangeTeam` проверяет `maxThisUnit`, вызывает `AllowUnitTransfer`, уведомляет `UnitTaken`/`UnitGiven` (и внешние AI `eoh->UnitCaptured`/`UnitGiven`), переносит склад, меняет команду/альянс/LOS и при несоюзных командах вызывает `ChangeTeamReset()` ([`Unit.cpp#L1600-L1740`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1600-L1740), `VERIFIED_SOURCE`). Нативного владельца клетки/сектора в C++ нет: запросы `GetUnitsIn*` используют `QuadField` и фильтр `allegiance` ([`LuaSyncedRead.cpp#L2988-L3165`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2988-L3165), `VERIFIED_SOURCE`).

    **Состояние мода.** `RulesParams` хранят скаляры в `CTeam`/`CUnit`/`CGame`; в `.ssf` они сериализуются через `creg`, а Lua-таблицы вроде `sectorOwner`/`zones` — как состояние `LuaRules` (`creg::SerializeLuaState`). Для `.slsf` Lua-таблицы не сохраняются без `Callins:Save`/`Load` ([`LuaRulesParams.h#L10-L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRulesParams.h#L10-L35), `VERIFIED_SOURCE`).

??? info "Источники и проверка достоверности"

    - Примитивы запросов и `allegiance`: [`LuaSyncedRead.cpp#L2988-L3165`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2988-L3165), [`LuaSyncedRead.cpp#L4113-L4494`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4113-L4494), [`LuaUtils.h#L80-L90`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.h#L80-L90), [`LuaUtils.cpp#L1837-L1856`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L1837-L1856).
    - `RulesParams` и `ChangeTeam`: [`LuaSyncedCtrl.cpp#L1557-L1765`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1557-L1765), [`LuaRulesParams.h#L10-L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRulesParams.h#L10-L35), [`Unit.cpp#L1600-L1740`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1600-L1740), [`NetCommands.cpp#L1182-L1195`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L1182-L1195).
    - `VERIFIED_SOURCE`: примитивы запросов, захват и `RulesParams` подтверждены по pinned-исходникам; `UNSUPPORTED`: нативная система территорий отсутствует; `EXPERIMENTAL`: Lua-паттерны иллюстративные и в движке не запускались. Исправлен пример: `ud.isBuilding` заменено на `ud.isBuilding()`.

## Связанные материалы

- [index.md](index.md), [support-matrix.md](support-matrix.md).
- [../construction/capture.md](../construction/capture.md) — нативный захват юнитов и `ChangeTeam`.
- [teams-allies-diplomacy.md](teams-allies-diplomacy.md) — команды и альянсы.
- [visibility-fog-of-war-los-radar-sonar.md](visibility-fog-of-war-los-radar-sonar.md) — видимость и `losStatus`.
- [../economy/custom-resources.md](../economy/custom-resources.md) — `RulesParams` и пользовательские ресурсы.
- [../performance/level2-lua.md](../performance/level2-lua.md) — производительность Lua.
- [missions-campaigns-save.md](missions-campaigns-save.md) — сохранение состояния.

## Следующий шаг

[Технологии, исследования и улучшения (tech tree) →](tech-tree-research-upgrades.md)
