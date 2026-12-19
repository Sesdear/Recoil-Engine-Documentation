# Получить и изменить выделение юнитов

**Статус:** `VERIFIED_SOURCE` для `Spring.GetSelectedUnits*`, `SelectUnit*`, `DeselectUnit*`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

В LuaUI-виджете получить выбранных игроком юнитов, сгруппировать их по типу, выделить или снять выделение программно.

## Контекст

- Функции выделения находятся в **unsynced** `LuaUnsyncedRead`/`LuaUnsyncedCtrl` и предназначены для `LuaUI` (виджетов). В synced `LuaRules` локальное выделение игрока недоступно/не имеет смысла.
- Выделение — локальное состояние клиента; изменение выделения не влияет на симуляцию и не синхронизируется с другими игроками.

## Минимальный пример

```lua
-- LuaUI/Widgets/selection_summary.lua
function widget:GetInfo()
    return {
        name    = "Selection Summary",
        desc    = "Показывает состав выделения и выделяет всех строителей",
        author  = "Me",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

function widget:DrawScreen()
    if Spring.IsGUIHidden() then
        return
    end
    local vsx, vsy = Spring.GetViewGeometry()
    local selected = Spring.GetSelectedUnits()
    local counts = Spring.GetSelectedUnitsCounts()
    local total = Spring.GetSelectedUnitsCount()

    local lines = { string.format("Selected: %d", total) }
    for unitDefID, count in pairs(counts) do
        local ud = UnitDefs[unitDefID]
        lines[#lines + 1] = string.format("  %s x%d", ud and ud.name or "?", count)
    end

    local y = vsy - 30
    gl.Color(1, 1, 1, 1)
    for i = 1, math.min(#lines, 8) do
        gl.Text(lines[i], 20, y, 12, "v")
        y = y - 16
    end
end

local function SelectIdleBuilders()
    local teamID = Spring.GetMyTeamID()
    local candidates = Spring.GetTeamUnits(teamID) or {}
    local builders = {}
    for _, unitID in ipairs(candidates) do
        local udid = Spring.GetUnitDefID(unitID)
        local ud = udid and UnitDefs[udid]
        local cmdCount = Spring.GetUnitCommands(unitID, 0) or 0
        if ud and ud.isBuilder and cmdCount == 0 then
            builders[#builders + 1] = unitID
        end
    end
    Spring.SelectUnitArray(builders, false) -- false = заменить выделение
    Spring.Echo("[selection] selected idle builders:", #builders)
end

function widget:KeyPress(key)
    -- пример: клавиша B выделяет простаивающих строителей
    if key == Spring.GetKeyCode("b") then
        SelectIdleBuilders()
        return true
    end
    return false
end
```

## Пояснение

### Чтение

| Функция | Возвращает | Источник |
|---|---|---|
| `Spring.GetSelectedUnits()` | `UnitID[]` (новый массив) | [`LuaUnsyncedRead.cpp#L2791`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2791) |
| `Spring.GetSelectedUnitsCount()` | число выделенных | [`LuaUnsyncedRead.cpp#L2833`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2833) |
| `Spring.GetSelectedUnitsSorted()` | `table<UnitDefID, UnitID[]>`, `countDefs` | [`LuaUnsyncedRead.cpp#L2808`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2808) |
| `Spring.GetSelectedUnitsCounts()` | `table<UnitDefID, integer>`, `countDefs` | [`LuaUnsyncedRead.cpp#L2824`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2824) |
| `Spring.IsUnitSelected(unitID)` | boolean | `LuaUnsyncedRead` |

`GetSelectedUnits()` создаёт новую Lua-таблицу при каждом вызове; не вызывайте её в цикле по кадру без необходимости. Если нужен только счётчик — используйте `GetSelectedUnitsCount()`.

### Изменение

```lua
Spring.SelectUnit(unitID, false)            -- заменить выделение одним юнитом
Spring.SelectUnit(unitID, true)             -- добавить к выделению
Spring.SelectUnitArray(unitIDs, false)      -- заменить массивом ID
Spring.DeselectUnit(unitID)                 -- убрать один юнит
Spring.DeselectUnitArray(unitIDs)           -- убрать несколько
```

Сигнатуры и поведение: `SelectUnitArray`/`SelectUnitMap` (`append = false` по умолчанию) в [`LuaUnsyncedCtrl.cpp#L1617`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1617), `SelectUnit`/`DeselectUnit*` — в том же файле. Для выделения юнитов, которые ещё не видны/не принадлежат игроку, движок может проигнорировать запрос.

### Перехват рамки выделения

Если виджет рисует собственную рамку и перехватывает мышь, отключите встроенную обработку `Spring.SetBoxSelectionByEngine(false)` и восстанавливайте её в `Shutdown`; подробнее — [../user-interface/unit-selection.md](../user-interface/unit-selection.md).

## Ограничения

- Выделение локально: в мультиплеере `SelectUnit*` из LuaUI не меняет выделение других игроков и не влияет на симуляцию.
- Для команд из LuaUI используйте `Spring.GiveOrderToUnit`/`GiveOrderToUnitArray` (unsynced-версии отправляют команду на сервер) или synced-логику; выделение само по себе приказов не отдаёт.
- Проверяйте `Spring.ValidUnitID(unitID)` или обновляйте список после `UnitDestroyed`: ID могут быть переиспользованы.

## Связанные разделы

- [../user-interface/unit-selection.md](../user-interface/unit-selection.md) · [../units/groups-and-selection.md](../units/groups-and-selection.md) · [../widgets/events-and-input.md](../widgets/events-and-input.md)
- [../user-interface/hud.md](../user-interface/hud.md) · [optimize-lua-queries.md](optimize-lua-queries.md)
