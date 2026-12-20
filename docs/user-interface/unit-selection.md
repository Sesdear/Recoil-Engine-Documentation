# Выделение юнитов

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для API и C++-логики; примеры не запускались (`PARTIAL`).

Страница описывает LuaUI-API для чтения и изменения локального выделения юнитов, отрисовки собственной рамки выделения, подсветки выбранных юнитов в мире и работы с группами.

## API LuaUI (unsynced)

| Функция | Возвращает/принимает | Источник |
|---|---|---|
| `Spring.GetSelectedUnits()` | `UnitID[]` (новый массив) | [`LuaUnsyncedRead.cpp#L2796`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2796) |
| `Spring.GetSelectedUnitsCount()` | `integer` | [`LuaUnsyncedRead.cpp#L2838`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2838) |
| `Spring.GetSelectedUnitsSorted()` | `table<UnitDefID, UnitID[]>, countDefs` | [`LuaUnsyncedRead.cpp#L2808`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2808) |
| `Spring.GetSelectedUnitsCounts()` | `table<UnitDefID, integer>, countDefs` | [`LuaUnsyncedRead.cpp#L2824`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2824) |
| `Spring.IsUnitSelected(unitID)` | `boolean?` | [`LuaUnsyncedRead.cpp#L1390`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1390) |
| `Spring.SelectUnit(unitID?, append?)` | заменяет или добавляет выделение (`append` по умолчанию `false`) | [`LuaUnsyncedCtrl.cpp#L1534`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1534) |
| `Spring.SelectUnitArray(unitIDs, append?)` | таблица `{ [1]=id, ... }` (ID — значения) | [`LuaUnsyncedCtrl.cpp#L1622`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1622) |
| `Spring.SelectUnitMap(unitIDsMap, append?)` | ключи `[unitID]=true` | [`LuaUnsyncedCtrl.cpp#L1634`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1634) |
| `Spring.DeselectUnit(unitID)`, `DeselectUnitArray(ids)`, `DeselectUnitMap(map)` | убрать из выделения | [`LuaUnsyncedCtrl.cpp#L1557`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1557), [`LuaUnsyncedCtrl.cpp#L1599`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1599) |
| `Spring.GetSelectionBox()` | `left, top, right, bottom` в экранных координатах или `nil`, если рамка не активна | [`LuaUnsyncedRead.cpp#L1172`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1172) |
| `Spring.GetBoxSelectionByEngine()` / `Spring.SetBoxSelectionByEngine(bool)` | включена ли рамка выделения силами движка | [`LuaUnsyncedRead.cpp#L2853`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2853), [`LuaUnsyncedCtrl.cpp#L2967`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2967) |
| `Spring.GetDrawSelectionInfo()` / `Spring.SetDrawSelectionInfo(bool)` | встроенная плашка «Selected Units» | [`LuaUnsyncedRead.cpp#L1198`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1198), [`LuaUnsyncedCtrl.cpp#L2958`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2958) |
| `Spring.GetGroupUnits(groupID)` и др. | состав групп (`GetGroupList`, `GetGroupUnitsSorted`, `GetGroupUnitsCounts`, `GetGroupUnitsCount`) | [`LuaUnsyncedRead.cpp#L4672`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4672) |

В `LuaUI` также доступны `Spring.GetVisibleUnits`, `IsUnitSelected`, `Spring.GetUnitDefID`, `Spring.GetUnitPosition`, `Spring.GetUnitHealth` (через `LuaSyncedRead` с учётом прав чтения LuaUI). `Spring.GetSelectedUnits` не принимает аргументов и возвращает новый массив ID; **не сохраняйте его надолго** — ID могут быть переиспользованы после уничтожения юнита.

**Контекст и ограничения:** все `Select*`/`Deselect*`/`SetBoxSelectionByEngine`/`SetDrawSelectionInfo` — unsynced-контроль. Они меняют только локальное выделение игрока и не отправляют приказ симуляции. Для приказов из synced используйте `Spring.GiveOrderToUnit`; для LuaUI — `Spring.GiveOrderToUnit`/`GiveOrderToUnitArray` (доступны и в UI).

## События выделения

- В движке нет отдельного call-in `SelectionChanged` в списке `Callins`.
  - В `LuaHandler` есть **кастомный** call-in `SelectionChanged(selection) -> newSelection`, который вызывается из `specialCallinHandlers.lua` при обновлении выделения (регистрируется `handler:AddNewCallIn("SelectionChanged", ...)`).
  - В стандартный движковый `Callins` и legacy `widgets.lua` он не входит ([`handler.lua#L201`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L201), [`specialCallinHandlers.lua#L345`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/specialCallinHandlers.lua#L345)).
- Для legacy-виджета проверяйте `Spring.GetSelectedUnits()` в `Update` или реагируйте на `GroupChanged`/`UnitDestroyed`/`GameFrame` (с кэшированием).
- `GroupChanged(groupID)` — событие изменения контрольной группы ([`LuaHandle.cpp#L4023`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4023)).

## Рамка выделения

- По умолчанию движок сам обрабатывает прямоугольное выделение мышью; `Spring.GetBoxSelectionByEngine()` возвращает `true`, пока рамка обрабатывается движком.
- Если вы рисуете свою рамку (виджет перехватывает `MousePress` и возвращает `true`), отключите встроенную обработку через `Spring.SetBoxSelectionByEngine(false)` и используйте `Spring.GetSelectionBox()` для текущих вершин или собственные координаты.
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
        local cmdCount = Spring.GetUnitCommandCount(unitID)
        if ud and ud.isBuilder and cmdCount == 0 then
            idle[#idle + 1] = unitID
        end
    end
    Spring.SelectUnitArray(idle, false)
end
```

`Spring.GetUnitCommandCount(unitID)` возвращает число команд в очереди (не создаёт таблицу и не является устаревшей перегрузкой; старый вызов `Spring.GetUnitCommands(unitID, 0)` помечен deprecated в `2026.11.11`). `Spring.GetUnitCommands(unitID, -1)` возвращает массив команд ([`LuaSyncedRead.cpp#L6444`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6444), [`LuaSyncedRead.cpp#L6544`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6544)).

## Пример: подсветка выделенных юнитов в мире

```lua
function widget:DrawWorld()
    local selected = Spring.GetSelectedUnits()
    if #selected == 0 then
        return
    end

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

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `SelectUnitArray` не выбирает юнитов | Передана карта `[unitID]=true` вместо массива ID или юнит не виден/не свой | Для карты используйте `SelectUnitMap`; для массива — `SelectUnitArray`; проверяйте права чтения |
| `SelectUnit` не работает для чужого юнита | Выбор ограничен `ParseSelectUnit` (`noSelect`, контроль команды, права чтения) | Выделяйте только доступных юнитов своей команды/спектируемых |
| `GetSelectedUnits()` вернул неактуальные ID | Массив сохранён надолго, юнит уничтожен и ID переиспользован | Перечитывайте `GetSelectedUnits()` по событию/кадру |
| Своя рамка выделения не рисуется или конфликтует с движком | Встроенная обработка рамки не отключена | Вызовите `Spring.SetBoxSelectionByEngine(false)` и рисуйте рамку в `DrawScreen` |
| `SelectionChanged` не вызывается | Call-in есть только в `LuaHandler`, в legacy его нет | В legacy проверяйте `GetSelectedUnits()` в `Update` или слушайте `GroupChanged` |
| `GetUnitCommands(unitID, 0)` пишет предупреждение deprecation | Устаревшая перегрузка | Используйте `Spring.GetUnitCommandCount(unitID)` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `GetSelectedUnits` копирует `selectedUnitsHandler.selectedUnits` в новую таблицу; `GetSelectedUnitsSorted`/`Counts` агрегируют по `UnitDefID` и возвращают `table, countDefs`; `GetSelectedUnitsCount` возвращает `size()` ([`LuaUnsyncedRead.cpp#L2796`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2796), [`LuaUnsyncedRead.cpp#L2808`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2808), [`LuaUnsyncedRead.cpp#L2824`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2824), [`LuaUnsyncedRead.cpp#L2838`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2838)).
    - `SelectUnit` при `append == false` вызывает `selectedUnitsHandler.ClearSelected()`, затем `ParseSelectUnit` проверяет `unit->noSelect` и `CanControlTeam`/`CanSelectTeam`; `SelectUnitArray`/`SelectUnitMap`/`DeselectUnit*` используют `TableSelectionCommonFunc` с ключами/значениями в зависимости от варианта ([`LuaUnsyncedCtrl.cpp#L1534`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1534), [`LuaUnsyncedCtrl.cpp#L450`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L450), [`LuaUnsyncedCtrl.cpp#L1568`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1568)).
    - `GetSelectionBox` возвращает `bottomLeft.x`, `topRight.y`, `topRight.x`, `bottomLeft.y` из `CalcViewPortCoordinates` (та же система координат viewport, что и `WorldToScreenCoords`) или `nil`, если рамка не активна ([`LuaUnsyncedRead.cpp#L1172`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1172)).
    - `Spring.GetUnitCommandCount` возвращает размер очереди команд выбранного типа (для фабрик — `newUnitCommands`, для остальных — `commandQue`); `GetUnitCommands(unitID, 0)` помечен `LOG_DEPRECATED` и делегирует ту же логику ([`LuaSyncedRead.cpp#L6444`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6444), [`LuaSyncedRead.cpp#L6544`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6544)).
    - `SelectionChanged` — custom call-in `LuaHandler` (`AddNewCallIn`), вызываемый из `specialCallinHandlers.lua`; в C++ `Callins` его нет ([`handler.lua#L201`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L201), [`specialCallinHandlers.lua#L345`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/specialCallinHandlers.lua#L345)).
    - `gl.DrawGroundCircle` использует 5-й аргумент как `divs`, дополнительная перегрузка принимает `slope`, `gravity`, `weaponDefID` ([`LuaOpenGL.cpp#L2233`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L2233)).

??? info "Источники и проверка достоверности"
    - `VERIFIED_SOURCE`: селекторы, проверки `ParseSelectUnit`, `GetSelectionBox`, `GetUnitCommandCount` и `DrawGroundCircle` сверены с исходниками на коммите `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.
    - `PARTIAL`: примеры не запускались в движке; примеры подсветки требуют обычного (не headless) запуска.
    - Официальный виджет с панелью выбора — [`cont/examples/Widgets/gui_selbuttons.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/examples/Widgets/gui_selbuttons.lua) (`DOCUMENTED`).

## Связанные материалы

- [Обзор UI](index.md) · [HUD](hud.md) · [Панель команд](command-panel.md) · [Мини-карта](minimap.md)
- [События и ввод виджетов](../widgets/events-and-input.md) · [Рисование виджетов](../widgets/drawing.md)
- [Справочник unsynced-read](../lua-api/unsynced-read/spring-02.md) · [Справочник unsynced-control](../lua-api/unsynced-control/spring-02.md)
- [Группы и выделение юнитов](../units/groups-and-selection.md)

## Следующий шаг

Изучите [HUD](hud.md), [подсказки](tooltips-context-menus.md) и [рисование виджетов](../widgets/drawing.md), чтобы отобразить выделение и команды на экране.

<div class="lesson-nav" markdown>

[← Мини-карта](minimap.md){ .md-button }

[Далее: HUD →](hud.md){ .md-button .md-button--primary .lesson-next }

</div>
