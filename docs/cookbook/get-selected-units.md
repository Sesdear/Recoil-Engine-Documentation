# Получить и изменить выделение юнитов

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для `Spring.GetSelectedUnits*`, `SelectUnit*`, `DeselectUnit*`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

В LuaUI-виджете получить выбранных игроком юнитов, сгруппировать их по типу, выделить или снять выделение программно.

## Контекст

- Функции чтения выделения (`GetSelectedUnits*`, `IsUnitSelected`) находятся в **unsynced** `LuaUnsyncedRead`; они доступны в `LuaUI` (и в unsynced-контекстах), но не в synced-части `LuaRules`.
- Изменение выделения (`SelectUnit*`, `DeselectUnit*`) зарегистрировано в `LuaUnsyncedCtrl`, предназначено для `LuaUI`; synced `LuaRules` не читает локальное выделение игрока.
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

`DrawScreen` раз в кадр получает агрегированные счётчики по типам и рисует до 8 строк в левом верхнем углу. `SelectIdleBuilders` перебирает юнитов своей команды, проверяет `isBuilder` и отсутствие очереди команд (`Spring.GetUnitCommands(unitID, 0)` возвращает число команд), затем заменяет выделение массивом через `SelectUnitArray(builders, false)`. Нажатие `B` обрабатывает `KeyPress`.

## Проверка результата

1. Запустите матч с виджетом и создайте/постройте строителя (юнит с `isBuilder = true`).
2. Выделите несколько юнитов — в левом верхнем углу появится строка `Selected: N` и строки `<unitname> x<count>`.
3. Нажмите клавишу `B`: в `infolog.txt` должно появиться `[selection] selected idle builders: <число>`, а выделение переключится на простаивающих строителей вашей команды.
4. Если у строителя есть приказ в очереди, он не попадёт в выборку; при отсутствии строителей выделение станет пустым (`0`).
5. В headless-режиме `DrawScreen`/`KeyPress` не вызываются; проверяйте в графическом клиенте.

## Пояснение

### Чтение

| Функция | Возвращает | Источник |
|---|---|---|
| `Spring.GetSelectedUnits()` | `UnitID[]` (новый массив) | [`LuaUnsyncedRead.cpp#L2791`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2791) |
| `Spring.GetSelectedUnitsCount()` | число выделенных | [`LuaUnsyncedRead.cpp#L2833`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2833) |
| `Spring.GetSelectedUnitsSorted()` | `table<UnitDefID, UnitID[]>`, `countDefs` | [`LuaUnsyncedRead.cpp#L2808`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2808) |
| `Spring.GetSelectedUnitsCounts()` | `table<UnitDefID, integer>`, `countDefs` | [`LuaUnsyncedRead.cpp#L2824`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2824) |
| `Spring.IsUnitSelected(unitID)` | boolean | `LuaUnsyncedRead` |

`GetSelectedUnits()` создаёт новую Lua-таблицу при каждом вызове; не вызывайте её в цикле по кадру без необходимости. Если нужен только счётчик — используйте `GetSelectedUnitsCount()`. В примере `GetSelectedUnitsCounts()` возвращает таблицу и второй результат `countDefs`; переменная принимает таблицу, а итерация идёт по парам `unitDefID, count`.

### Изменение

```lua
Spring.SelectUnit(unitID, false)            -- заменить выделение одним юнитом
Spring.SelectUnit(unitID, true)             -- добавить к выделению
Spring.SelectUnitArray(unitIDs, false)      -- заменить массивом ID
Spring.DeselectUnit(unitID)                 -- убрать один юнит
Spring.DeselectUnitArray(unitIDs)           -- убрать несколько
```

Сигнатуры и поведение: `SelectUnitArray`/`SelectUnitMap` (`append = false` по умолчанию) в [`LuaUnsyncedCtrl.cpp#L1617`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1617), `SelectUnit`/`DeselectUnit*` — в том же файле. Для выделения юнитов, которые ещё не видны/не принадлежат игроку, движок может проигнорировать запрос. `SelectUnit(nil)` / пустой массив с `append=false` снимают текущее выделение.

### Перехват рамки выделения

Если виджет рисует собственную рамку и перехватывает мышь, отключите встроенную обработку `Spring.SetBoxSelectionByEngine(false)` и восстанавливайте её в `Shutdown`; подробнее — [../user-interface/unit-selection.md](../user-interface/unit-selection.md).

??? note "Внутреннее устройство движка (C++)"
    - `GetSelectedUnits`/`GetSelectedUnitsSorted`/`GetSelectedUnitsCounts`/`GetSelectedUnitsCount` реализованы в `LuaUnsyncedRead.cpp` L2791–L2842; `GetSelectedUnitsSorted` вызывает `PushUnitListSortedByDef`, `GetSelectedUnitsCounts` — `PushSparseUnitTallyByDef`; оба возвращают таблицу и число ключей (`countDefs`). `GetSelectedUnits` создаёт новую таблицу через `PushUnitList`.
    - `SelectUnit`/`SelectUnitArray`/`SelectUnitMap`/`DeselectUnit`/`DeselectUnitArray` находятся в `LuaUnsyncedCtrl.cpp` (L1529–L1650); `TableSelectionCommonFunc` разбирает массив/карту ID и проверяет `ParseSelectUnit` (юнит должен существовать, не иметь `noSelect`, игрок должен контролировать или иметь право выбора).
    - Выделение хранится в локальном `selectedUnitsHandler`; synced-часть игры его не использует. В synced-обработчике `LuaUnsyncedRead` не регистрируется, поэтому `GetSelectedUnits` там отсутствует, хотя `LuaUnsyncedCtrl` технически добавляется и в synced-обработчик.
    - `Spring.GetUnitCommands(unitID, 0)` возвращает число команд (перегрузка с `count = 0`) из `LuaSyncedRead.cpp`; `Spring.GetTeamUnits(teamID)` возвращает массив юнитов команды.
    - Статус: `VERIFIED_SOURCE`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `attempt to call field 'GetSelectedUnits'` в synced-гаджете | Функция чтения выделения не регистрируется в synced-обработчике | Используйте её только в LuaUI/unsynced; для synced-логики передавайте выбор через команды/сообщения |
| Выделение не меняется | Юнит невидим/не принадлежит игроку или `noSelect` | Проверьте видимость/принадлежность; выделяйте только доступных юнитов |
| Клавиша `B` не срабатывает | `KeyPress` перехвачен другим виджетом/UI или неверный ключ | Проверьте `Spring.GetKeyCode("b")`, порядок виджетов и возврат `false` для необработанных клавиш |
| Список в HUD не обновляется | `DrawScreen` не вызывается (headless) или ошибка в `UnitDefs[unitDefID]` | Проверьте графический клиент и `infolog.txt`; обрабатывайте `ud == nil` |
| После нажатия выделение пропадает | `builders` пуст и вызван `SelectUnitArray({}, false)` | Проверьте `isBuilder`, `GetTeamUnits` и `cmdCount`; при необходимости не вызывайте выбор при пустом списке |
| `GetUnitCommands` возвращает таблицу вместо числа | Использована другая перегрузка/аргумент | Для подсчёта передайте `count = 0`: `Spring.GetUnitCommands(unitID, 0)` |

## Ограничения

- Выделение локально: в мультиплеере `SelectUnit*` из LuaUI не меняет выделение других игроков и не влияет на симуляцию.
- Для команд из LuaUI используйте `Spring.GiveOrderToUnit`/`GiveOrderToUnitArray` (unsynced-версии отправляют команду на сервер) или synced-логику; выделение само по себе приказов не отдаёт.
- Проверяйте `Spring.ValidUnitID(unitID)` или обновляйте список после `UnitDestroyed`: ID могут быть переиспользованы.
- `GetSelectedUnits*` создают таблицы; не вызывайте их несколько раз за один кадр в тяжёлом цикле.

## Связанные разделы

- [../user-interface/unit-selection.md](../user-interface/unit-selection.md) · [../units/groups-and-selection.md](../units/groups-and-selection.md) · [../widgets/events-and-input.md](../widgets/events-and-input.md)
- [../user-interface/hud.md](../user-interface/hud.md) · [optimize-lua-queries.md](optimize-lua-queries.md)

??? info "Источники и проверка достоверности"
    - `rts/Lua/LuaUnsyncedRead.cpp` L2791–L2842; `rts/Lua/LuaUnsyncedCtrl.cpp` L1529–L1650; `rts/Lua/LuaSyncedRead.cpp` (`GetTeamUnits`, `GetUnitCommands`); `rts/Game/SelectedUnitsHandler.*`.
    - Статус: `VERIFIED_SOURCE`; пример проверен статически (`luac -p`), в движке не запускался (`PARTIAL`).
