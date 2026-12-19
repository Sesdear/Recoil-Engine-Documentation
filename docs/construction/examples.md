# Примеры: строительство

**Статус:** `PARTIAL` — все примеры ниже **иллюстративные** (в движке `2026.11.11` они не запускались). API и константы сверены с pinned-исходниками (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`, `VERIFIED_SOURCE`); фактический результат зависит от `UnitDefs`, `modrules.lua`, `LuaRules`-гаджетов и состояния игры.

## 1. Фабрика: очередь производства и rally-точка

```lua
-- Иллюстративно; не запускалось в движке. LuaRules (synced).
local function queueFiveTanks(factoryID, tankDefID, rallyX, rallyZ)
    local fx, fy, fz = Spring.GetUnitPosition(factoryID)
    if not fx then return false end

    -- SHIFT умножает количество build-заказов на 5: один вызов = 5 заказов.
    Spring.GiveOrderToUnit(factoryID, -tankDefID, {}, CMD.OPT_SHIFT)

    -- CTRL умножает на 20 (пример: 20 заказов одним вызовом).
    -- Spring.GiveOrderToUnit(factoryID, -tankDefID, {}, CMD.OPT_CTRL)

    -- Rally для новых юнитов: идти в точку (0 заменяет newUnitCommands).
    Spring.GiveOrderToUnit(factoryID, CMD.MOVE, { rallyX, fy, rallyZ }, 0)

    -- Добавить патруль после движения (SHIFT сохраняет предыдущую команду).
    Spring.GiveOrderToUnit(factoryID, CMD.PATROL, { rallyX, fy, rallyZ }, CMD.OPT_SHIFT)

    return true
end
```

Фактическая семантика:

- очередь производства — `CFactoryCAI::commandQue`, rally-приказы — `newUnitCommands` ([`FactoryCAI.cpp#L57-L125`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L57-L125), `VERIFIED_SOURCE`);
- `SHIFT` умножает количество build-заказов на 5, `CTRL` — на 20, `RIGHT` уменьшает, `ALT` вставляет в начало очереди ([`FactoryCAI.cpp#L146-L294`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L146-L294), `VERIFIED_SOURCE`);
- `Spring.GiveOrderToUnit` в `LuaRules` — синхронизированная функция; для чтения очереди используйте `Spring.GetFactoryCommands(factoryID, -1)`, `Spring.GetFactoryCommandCount(factoryID)`, `Spring.GetFactoryCounts(factoryID)` ([`LuaSyncedCtrl.cpp#L6034-L6069`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6034-L6069), [`LuaSyncedRead.cpp#L6494-L6542`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6494-L6542), [`LuaSyncedRead.cpp#L6567-L6596`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6567-L6596), [`LuaSyncedRead.cpp#L6685-L6735`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6685-L6735), `VERIFIED_SOURCE`).

Отмена заказов и удаление из очереди:

```lua
-- Иллюстративно; не запускалось.
-- Отменить текущую стройку и очистить очередь производства (CMD.STOP).
Spring.GiveOrderToUnit(factoryID, CMD.STOP, {}, 0)

-- Удалить build-заказы конкретного типа из очереди производства фабрики:
-- ALT = фильтр по cmdID, CTRL = выбрать производственную очередь (commandQue).
Spring.GiveOrderToUnit(factoryID, CMD.REMOVE, { -tankDefID }, CMD.OPT_ALT + CMD.OPT_CTRL)
```

`CMD.STOP` у фабрики вызывает `CFactory::StopBuild`, который возвращает только металл `cost.metal * buildProgress` (без `useIncomeMultiplier`) и уничтожает нанофрейм ([`Factory.cpp#L337-L353`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L337-L353), `VERIFIED_SOURCE`). `CFactoryCAI::GiveCommandReal` для `CMD_REMOVE` выбирает `commandQue` только при `CTRL`; без него чистится `newUnitCommands` ([`CommandAI.cpp#L1220-L1295`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L1220-L1295), [`LuaConstCMD.cpp#L117-L145`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMD.cpp#L117-L145), `VERIFIED_SOURCE`).

## 2. Строитель: проверка площадки и постройка здания

```lua
-- Иллюстративно; не запускалось в движке. LuaRules (synced).
local function placeBuilding(builderID, buildingDefID, x, z, facing)
    local ud = UnitDefs[buildingDefID]
    if not ud or not ud.isBuilding then
        return false
    end

    -- Статусы: 0 BLOCKED, 1 OCCUPIED, 2 RECLAIMABLE, 3 OPEN.
    -- Нюанс: Spring.TestBuildOrder мапит 3 (OPEN) в 2 (RECLAIMABLE) для обратной
    -- совместимости, поэтому 2 без featureID означает свободную площадку.
    local blocking, featureID = Spring.TestBuildOrder(buildingDefID, x, 0, z, facing)
    if blocking == 0 or blocking == 1 then
        return false
    end
    if blocking == 2 and featureID then
        -- Площадку занимает reclaimable-фича; CBuilderCAI сам добавит реклейм,
        -- но можно и отказаться:
        return false
    end

    -- Привязка к строительной сетке (BUILD_SQUARE_SIZE = 16) и высоте площадки.
    local bx, by, bz = Spring.Pos2BuildPos(buildingDefID, x, 0, z, facing)

    -- BuildInfo::Parse ждёт минимум 3 параметра позиции и опциональный facing.
    Spring.GiveOrderToUnit(builderID, -buildingDefID, { bx, by, bz, facing }, 0)
    return true
end
```

Основания:

- `UnitDefs` в Lua индексируется по числовому `unitDefID`; `isBuilding` — функция-предикат `IsBuildingUnit()` ([`LuaUnitDefs.cpp#L66-L88`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L66-L88), [`LuaUnitDefs.cpp#L608-L612`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L608-L612), `VERIFIED_SOURCE`). Таблица имён `UnitDefNames[name]` создаётся базовым `setupdefs.lua` ([`cont/base/springcontent/LuaGadgets/setupdefs.lua#L40-L53`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/setupdefs.lua#L40-L53), `VERIFIED_SOURCE`).
- `BuildInfo::Parse` требует 3 координаты и опциональный `buildFacing % 4` ([`BuildInfo.cpp#L38-L69`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/BuildInfo.cpp#L38-L69), `VERIFIED_SOURCE`).
- `Spring.TestBuildOrder` возвращает `blocking, featureID`; `OPEN (3)` приводится к `RECLAIMABLE (2)` ([`LuaSyncedRead.cpp#L8228-L8296`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8228-L8296), `VERIFIED_SOURCE`).
- `Spring.Pos2BuildPos(def, x, y, z [, facing])` возвращает привязанную позицию `x, y, z` ([`LuaSyncedRead.cpp#L8342-L8372`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8342-L8372), `VERIFIED_SOURCE`).
- Если площадку занимает reclaimable-фича, `CBuilderCAI::ExecuteBuildCmd` автоматически добавляет `CMD_RECLAIM` на неё, а затем повторяет стройку; пример выше намеренно отказывается от такой площадки для наглядности ([`BuilderCAI.cpp#L573-L606`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L573-L606), `VERIFIED_SOURCE`).

## 3. Ассист: помощь строителю через `CMD.GUARD`

```lua
-- Иллюстративно; не запускалось. LuaRules (synced).
local function assistBuilder(helperIDs, mainBuilderID)
    for _, helperID in ipairs(helperIDs) do
        -- Guard на строителя заставит CBuilderCAI::ExecuteGuard помогать его curBuild.
        Spring.GiveOrderToUnit(helperID, CMD.GUARD, { mainBuilderID }, 0)
    end
end

-- Либо напрямую на конкретный недостроенный юнит (тот же CMD.REPAIR):
local function repairTarget(builderID, buildeeID)
    Spring.GiveOrderToUnit(builderID, CMD.REPAIR, { buildeeID }, 0)
end
```

`CBuilderCAI::ExecuteGuard` при охране строителя или фабрики добавляет внутренний `CMD_REPAIR` на текущий `curBuild` guardee, помогает терраформировать, реклеймить и ресёрректить ([`BuilderCAI.cpp#L897-L1007`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L897-L1007), `VERIFIED_SOURCE`). Отдельной команды `CMD.ASSIST` нет: при `canRepair` создаётся «Repair», иначе при `canAssist` — тот же `CMD_REPAIR` с названием «Assist» ([`BuilderCAI.cpp#L93-L130`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L93-L130), `VERIFIED_SOURCE`).

## 4. Ремонт, реклейм и ресёррект: команды

```lua
-- Иллюстративно; не запускалось. LuaRules (synced).
local function unitCommand(builderID, kind, targetID)
    if kind == "repair" then
        Spring.GiveOrderToUnit(builderID, CMD.REPAIR, { targetID }, 0)
    elseif kind == "reclaimUnit" then
        Spring.GiveOrderToUnit(builderID, CMD.RECLAIM, { targetID }, 0)
    elseif kind == "reclaimFeature" then
        -- ID фичи кодируется со смещением Game.maxUnits.
        Spring.GiveOrderToUnit(builderID, CMD.RECLAIM, { targetID + Game.maxUnits }, 0)
    elseif kind == "resurrectFeature" then
        -- Цель ресёрректа — фича-обломок с udef != nullptr.
        Spring.GiveOrderToUnit(builderID, CMD.RESURRECT, { targetID + Game.maxUnits }, 0)
    end
end
```

Проверено по исходникам: `CMD_REPAIR = 40`, `CMD_RECLAIM = 90`, `CMD_RESURRECT = 125`, `CMD_GUARD = 25`, `CMD_RESTORE = 110` ([`Command.h#L14-L52`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L14-L52), `VERIFIED_SOURCE`). `CMD_RECLAIM`/`CMD_RESURRECT` ожидают ID фичи со смещением `unitHandler.MaxUnits()`, которое в Lua равно `Game.maxUnits` ([`BuilderCAI.cpp#L1009-L1060`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L1009-L1060), [`BuilderCAI.cpp#L1162-L1190`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L1162-L1190), [`LuaConstGame.cpp#L72-L74`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L72-L74), `VERIFIED_SOURCE`). Для ресёрректа нужен `canResurrect` и фича с `udef != nullptr` ([`Builder.cpp#L390-L484`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L390-L484), `VERIFIED_SOURCE`).

## 5. Технологическое дерево: разблокировка кнопки фабрики и запрет заказа

```lua
-- Иллюстративно; не запускалось в движке. LuaRules (synced).
local TECH_GATES = {
    advancedTank = { defName = "advancedtank", techParam = "tech_advanced_tank" },
    missileMech  = { defName = "missilemech",  techParam = "tech_missiles" },
}

local defToTech = {}
for _, gate in pairs(TECH_GATES) do
    local ud = UnitDefNames[gate.defName]
    if ud then
        gate.defID = ud.id
        defToTech[ud.id] = gate
    end
end

local function refreshFactoryButtons(factoryID)
    local teamID = Spring.GetUnitTeam(factoryID)
    for _, gate in pairs(TECH_GATES) do
        if gate.defID then
            local unlocked = Spring.GetTeamRulesParam(teamID, gate.techParam) == true
            local cmdID = -gate.defID
            local existing = Spring.FindUnitCmdDesc(factoryID, cmdID)
            if unlocked and not existing then
                local ud = UnitDefs[gate.defID]
                Spring.InsertUnitCmdDesc(factoryID, {
                    id       = cmdID,
                    type     = CMDTYPE.ICON,
                    name     = ud.name,
                    action   = "buildunit_" .. string.lower(ud.name),
                    tooltip  = "Build " .. (ud.humanName or ud.name),
                    cursor   = ud.name,
                    queueing = true,
                })
            elseif not unlocked and existing then
                Spring.RemoveUnitCmdDesc(factoryID, existing)
            end
        end
    end
end

-- Серверная проверка на случай, если кнопка уже была в buildOptions:
function AllowCommand(unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions,
                      cmdTag, playerID, fromSynced, fromLua)
    if cmdID < 0 then
        local gate = defToTech[-cmdID]
        if gate and Spring.GetTeamRulesParam(unitTeam, gate.techParam) ~= true then
            return false
        end
    end
    return true
end
```

Пояснения:

- `Spring.InsertUnitCmdDesc`/`RemoveUnitCmdDesc` — синхронизированные, требуют `FullCtrl`; вставка описания с `id = -unitDefID` вызывает `HandleBuildOptionInsertion`, который добавляет `cmdID` в `CFactoryCAI::buildOptions` ([`LuaSyncedCtrl.cpp#L7984-L8128`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7984-L8128), [`CommandAI.cpp#L495-L560`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L495-L560), `VERIFIED_SOURCE`);
- `UnitDefNames` — таблица базового `setupdefs.lua` (`tbl[def.name] = def`), поэтому `UnitDefNames["advancedtank"].id` корректен ([`cont/base/springcontent/LuaGadgets/setupdefs.lua#L40-L53`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/setupdefs.lua#L40-L53), `VERIFIED_SOURCE`);
- нативной системы исследований/технологий нет (`UNSUPPORTED`); технология хранится в `TeamRulesParam` через `Spring.SetTeamRulesParam`; `refreshFactoryButtons` вызывайте при старте и при изменении параметра (см. [../game-mechanics/tech-tree-research-upgrades.md](../game-mechanics/tech-tree-research-upgrades.md));
- `AllowCommand` фактически получает **10** аргументов, включая `playerID` восьмым; doc-комментарий и `inventory/callins.json` перечисляют 9 ([`LuaHandleSynced.cpp#L610-L650`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L610-L650), [`LuaUtils.cpp#L970-L983`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L970-L983), `VERIFIED_SOURCE`; doc `PARTIAL`).

## 6. Терраформинг: поднять холм и вернуть рельеф

```lua
-- Иллюстративно; не запускалось. LuaRules (synced).
local function raiseHill(cx, cz, radius, height)
    if not Game.mapDamage then return 0 end   -- mapinfo.notDeformable / DisableMapDamage
    local changed = Spring.SetHeightMapFunc(function()
        local step = Game.squareSize
        for z = cz - radius, cz + radius, step do
            for x = cx - radius, cx + radius, step do
                local dx, dz = x - cx, z - cz
                local dist = math.sqrt(dx * dx + dz * dz)
                if dist <= radius then
                    local falloff = math.cos((dist / radius) * math.pi * 0.5) ^ 2
                    Spring.SetHeightMap(x, z, Spring.GetGroundHeight(x, z) + height * falloff)
                end
            end
        end
    end)
    Spring.RebuildSmoothMesh()
    return changed
end

local function restoreArea(builderID, cx, cz, radius)
    if radius > 200 then radius = 200 end   -- CBuilderCAI ограничивает радиус 200
    -- CMD.RESTORE принимает x, z, radius (Y вычисляется движком).
    Spring.GiveOrderToUnit(builderID, CMD.RESTORE, { cx, cz, radius }, 0)
end
```

`Spring.SetHeightMap` работает только внутри `Spring.SetHeightMapFunc` ([`LuaSyncedCtrl.cpp#L6551-L6558`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6551-L6558), `VERIFIED_SOURCE`). `CMD.RESTORE` у `CBuilderCAI` парсит 3 параметра: `x`, `z`, `radius` ([`BuilderCAI.cpp#L1358-L1378`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L1358-L1378), `VERIFIED_SOURCE`). Полный разбор — [terraforming.md](terraforming.md).

## 7. Запрет постройки для команды через `AllowUnitCreation`

```lua
-- Иллюстративно; не запускалось.
local restrictedDefs = {}   -- добавить unitDefID = true для запрещённых типов

function AllowUnitCreation(unitDefID, builderID, builderTeam, x, y, z, facing)
    if restrictedDefs[unitDefID] then
        -- dropOrder = true удалит заказ из очереди фабрики;
        -- false оставит заказ в очереди (он будет повторяться).
        return false, true
    end
    return true, true
end
```

`AllowUnitCreation` вызывается из `CFactory::QueueBuild` (3 аргумента: `unitDefID, builderID, builderTeam`) и `CBuilderCAI::ExecuteBuildCmd` (7 аргументов с координатами); возвращает `allow, dropOrder`; при отсутствии колбэка — `{true, true}` ([`LuaHandleSynced.cpp#L652-L700`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L652-L700), [`Factory.cpp#L313-L335`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L313-L335), [`BuilderCAI.cpp#L606-L720`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L606-L720), `VERIFIED_SOURCE`).

## Связанные разделы

- [index.md](index.md) — общий пайплайн и `Allow*` call-in'ы.
- [../economy/examples.md](../economy/examples.md) — примеры экономики (энергосеть, топливо, торговля).
- [buildpower-assist.md](buildpower-assist.md), [factories-and-queues.md](factories-and-queues.md), [repair-reclaim-assist.md](repair-reclaim-assist.md), [terraforming.md](terraforming.md).
- [../game-mechanics/index.md](../game-mechanics/index.md) — обзор игровых механик; примеры команд и событий см. в [../game-mechanics/custom-commands-and-events.md](../game-mechanics/custom-commands-and-events.md).
