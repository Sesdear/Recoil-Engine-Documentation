# Выделение юнитов

**Статус:** `VERIFIED_SOURCE` для API и C++-логики; примеры не запускались (`PARTIAL`).

## API LuaUI (unsynced)

| Функция | Возвращает/принимает | Источник |
|---|---|---|
| `Spring.GetSelectedUnits()` | `UnitID[]` | [`LuaUnsyncedRead.cpp#L2796`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2796) |
| `Spring.GetSelectedUnitsCount()` | `integer` | [`LuaUnsyncedRead.cpp#L2838`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2838) |
| `Spring.GetSelectedUnitsSorted()` | `table<UnitDefID, UnitID[]>, countDefs` | [`LuaUnsyncedRead.cpp#L2808`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2808) |
| `Spring.GetSelectedUnitsCounts()` | `table<UnitDefID, integer>, countDefs` | [`LuaUnsyncedRead.cpp#L2824`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2824) |
| `Spring.IsUnitSelected(unitID)` | `boolean?` | [`LuaUnsyncedRead.cpp#L1390`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1390) |
| `Spring.SelectUnit(unitID?, append?)` | заменяет или добавляет выделение | [`LuaUnsyncedCtrl.cpp#L1534`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1534) |
| `Spring.SelectUnitArray(unitIDs, append?)` | таблица `{ [1]=id, ... }` | [`LuaUnsyncedCtrl.cpp#L1622`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1622) |
| `Spring.SelectUnitMap(unitIDsMap, append?)` | ключи `[unitID]=true` | [`LuaUnsyncedCtrl.cpp#L1634`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1634) |
| `Spring.DeselectUnit(unitID)`, `DeselectUnitArray(ids)`, `DeselectUnitMap(map)` | убрать из выделения | [`LuaUnsyncedCtrl.cpp#L1557`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1557), [`LuaUnsyncedCtrl.cpp#L1599`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1599) |
| `Spring.GetSelectionBox()` | `left, top, right, bottom` в экранных координатах или `nil` если рамка не активна | [`LuaUnsyncedRead.cpp#L1172`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1172) |
| `Spring.GetBoxSelectionByEngine()` / `Spring.SetBoxSelectionByEngine(bool)` | включена ли рамка выделения силами движка | [`LuaUnsyncedRead.cpp#L2853`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2853), [`LuaUnsyncedCtrl.cpp#L2967`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2967) |
| `Spring.GetDrawSelectionInfo()` / `Spring.SetDrawSelectionInfo(bool)` | встроенная плашка «Selected Units» | [`LuaUnsyncedRead.cpp#L1198`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1198), [`LuaUnsyncedCtrl.cpp#L2958`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2958) |
| `Spring.GetGroupUnits(groupID)` и др. | состав групп | [`LuaUnsyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4600) |

В `LuaUI` также доступны `Spring.GetVisibleUnits`, `IsUnitSelected`, `Spring.GetUnitDefID`, `Spring.GetUnitPosition`, `Spring.GetUnitHealth` (через `LuaSyncedRead` с учётом прав чтения LuaUI; см. [../gadgets/synced-vs-unsynced.md](../gadgets/synced-vs-unsynced.md)). `Spring.GetSelectedUnits` не принимает аргументов и возвращает новый массив ID; **не сохраняйте его надолго** — ID могут быть переиспользованы после уничтожения юнита.

## События выделения

- В движке нет отдельного call-in `SelectionChanged` в списке `Callins`; в `LuaHandler` есть **кастомный** call-in `SelectionChanged(selection) -> newSelection`, который вызывается из `specialCallinHandlers.lua` при обновлении выделения (его регистрирует `handler:AddNewCallIn("SelectionChanged", ...)`), но он не входит в стандартный движковый `Callins` и в legacy `widgets.lua` отсутствует ([`handler.lua#L201`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L201), [`specialCallinHandlers.lua#L345`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/specialCallinHandlers.lua#L345)). Для legacy-виджета проще проверять `Spring.GetSelectedUnits()` в `Update` или реагировать на `GroupChanged`/`UnitDestroyed`/`GameFrame` (с кэшированием).
- `GroupChanged(groupID)` — событие изменения контрольной группы ([`LuaHandle.cpp#L4023`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4023)).

## Рамка выделения

- По умолчанию движок сам обрабатывает прямоугольное выделение мышью; `Spring.GetBoxSelectionByEngine()` возвращает `true`, пока рамка обрабатывается движком ([`LuaUnsyncedRead.cpp#L2846`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2846)).
- Если вы рисуете свою рамку (виджет перехватывает `MousePress` и возвращает `true`), отключите встроенную обработку через `Spring.SetBoxSelectionByEngine(false)` и используйте `Spring.GetSelectionBox()` для текущих вершин или собственные координаты ([`LuaUnsyncedCtrl.cpp#L2967`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2967)).
- `Spring.SetDrawSelectionInfo(false)` скрывает стандартную плашку «Selected Units x», если вы рисуете свою.

## Пример: фильтр и выбор строителей

```lua
local function SelectIdleBuilders()
    local team = Spring.GetMyTeamID()
    local candidates = Spring.GetTeamUnits(team) or {}
    local idle = {}
    for _, unitID in ipairs(candidates) do
        local udid = Spring.GetUnitDefID(unitID)
        local ud = udid and UnitDefs[udid]
        local cmdCount = Spring.GetUnitCommands(unitID, 0) or 0
        if ud and ud.isBuilder and cmdCount == 0 then
            idle[#idle + 1] = unitID
        end
    end
    Spring.SelectUnitArray(idle, false)
end
```

`Spring.GetUnitCommands(unitID, 0)` возвращает число команд в очереди (перегрузка `count=0`), а `Spring.GetUnitCommands(unitID, -1)` — массив команд ([`LuaSyncedRead.cpp#L6444`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6444), [`LuaSyncedRead.cpp#L6455`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6455)). 

## Пример: подсветка выделенных юнитов в мире

```lua
function widget:DrawWorld()
    local selected = Spring.GetSelectedUnits()
    if #selected == 0 then return end
    gl.DepthTest(false)
    for _, unitID in ipairs(selected) do
        local x, y, z = Spring.GetUnitPosition(unitID)
        if x then
            local r = UnitDefs[Spring.GetUnitDefID(unitID)].radius or 20
            gl.Color(0.2, 0.9, 1.0, 0.6)
            gl.DrawGroundCircle(x, y, z, r, 16)
        end
    end
    gl.DepthTest(true)
end
```

`gl.DrawGroundCircle(posX, posY, posZ, radius, resolution)` — пятый аргумент (`resolution`, число сегментов) обязателен; перегрузка с `slope`/`gravity`/`weaponDefID` требует 6-й числовой аргумент ([`LuaOpenGL.cpp#L2233`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L2233)).

## Ограничения

- `SelectUnitArray`/`SelectUnitMap`/`DeselectUnit*` — **unsynced-контроль**, меняют только локальное выделение игрока; для приказов из synced используйте `Spring.GiveOrderToUnit`.
- `SelectUnit` не работает для чужих/невидимых юнитов; для собственной команды ограничения задаются движком.
- В `LuaUI` выбор ограничен правами чтения (LOS); в `LuaRules/draw.lua` (`FullRead=true`) доступны все ID, но это не значит, что их можно выделить.

## Ссылки

- [hud.md](hud.md) · [command-panel.md](command-panel.md) · [../units/groups-and-selection.md](../units/groups-and-selection.md)
- [../lua-api/unsynced-read/spring-03.md](../lua-api/unsynced-read/spring-03.md) · [../lua-api/unsynced-control/spring-02.md](../lua-api/unsynced-control/spring-02.md)
