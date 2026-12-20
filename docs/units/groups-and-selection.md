# Группы и выделение

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`rts/Game/SelectedUnitsHandler.h/.cpp`, `rts/Game/UI/Groups/Group.h/.cpp`, `GroupHandler.h/.cpp`, `rts/Lua/LuaUnsyncedCtrl.cpp`, `LuaUnsyncedRead.cpp`, `rts/Sim/Units/Unit.cpp`, `rts/System/Events.def`). Выделение и UI-группы — клиентское (unsynced) состояние; они не входят в синхронную симуляцию и могут различаться у игроков. Для синхронной логики храните собственные Lua-таблицы/`modParams`.

Выделение (какие юниты сейчас выбраны игроком) и группы (горячие клавиши 0–9 и специальные группы) нужны для интерфейса и управления игроком. Страница описывает, как читать и менять их из LuaUI/LuaRules unsynced и как устроены группы.

## Практическая реализация

### 1. Прочитать и изменить выделение (unsynced)

```lua
-- Виджет или unsynced-часть LuaRules.
local selected = Spring.GetSelectedUnits()
Spring.Echo("selected units:", #selected)

for _, unitID in ipairs(selected) do
    local unitDefID = Spring.GetUnitDefID(unitID)
    if unitDefID and UnitDefs[unitDefID].name == "light_turret" then
        Spring.Echo("turret selected", unitID)
    end
end

-- Выбрать один юнит (append=false очищает текущее выделение)
Spring.SelectUnit(unitID)
-- Добавить юнит к выделению
Spring.SelectUnitArray({ unitID }, true)
-- Снять выделение
Spring.DeselectUnit(unitID)

local group = Spring.GetSelectedGroup() -- -1, если выбрана не группа
```

### 2. Запретить выбор или группу для юнита

```lua
-- Unsynced-контекст (или synced-гаджет, если логика должна быть общей)
Spring.SetUnitNoSelect(unitID, true) -- запретить выбор (снимает с выделения)
Spring.SetUnitNoGroup(unitID, true)  -- запретить добавление в группы
Spring.SetUnitNoDraw(unitID, true)
Spring.SetUnitNoMinimap(unitID, true)
```

### 3. Реакция на изменения групп

```lua
-- Виджет (unsynced): реагирует на изменение состава групп.
function widget:GroupChanged(groupID)
    local units = Spring.GetGroupUnits(groupID)
    if units then
        Spring.Echo("Group " .. groupID .. ": " .. #units .. " units")
    end
end
```

`GroupChanged` — **unsynced** call-in: он вызывается раз в кадр для изменившихся групп. Отдельного call-in на изменение выделения движок не вызывает — опрашивайте `Spring.GetSelectedUnits*`/`Spring.IsUnitSelected` в `Update`/`DrawScreen`.

### 4. Работа с группой

```lua
Spring.SetUnitGroup(unitID, 3)     -- группа должна существовать в uiGroupHandlers[myTeam]; -1 снимает
local g = Spring.GetUnitGroup(unitID)
local list = Spring.GetGroupUnits(3)
local counts = Spring.GetGroupList() -- { [groupID] = count }
```

Группы `0..9` — обычные группы горячих клавиш (`FIRST_SPECIAL_GROUP = 10`); группы `>= 10` — «специальные», создаются программно (AI/Lua) и автоматически удаляются при опустошении для локальной команды. Юнит может состоять максимум в одной группе.

## Выделение: API и правила

- **Чтение (unsynced, `LuaUnsyncedCtrl`/`LuaUnsyncedRead`):** `Spring.GetSelectedUnits()`, `Spring.GetSelectedUnitsSorted()`, `Spring.GetSelectedUnitsCounts()`, `Spring.GetSelectedUnitsCount()`, `Spring.IsUnitSelected(unitID)`, `Spring.GetSelectedGroup()`, `Spring.GetBoxSelectionByEngine()`.
- **Изменение выбора:** `Spring.SelectUnit(unitID?, append?)`, `Spring.SelectUnitArray(unitIDs, append?)` (таблица `UnitID`-значений), `Spring.SelectUnitMap(unitMap, append?)` (таблица `UnitID`-ключей), `Spring.DeselectUnit(unitID)`, `Spring.DeselectUnitArray(unitIDs)`, `Spring.DeselectUnitMap(unitMap)`; `append` по умолчанию `false` (очищает текущее выделение перед выбором).
- **Флаги/UI:** `Spring.SetBoxSelectionByEngine(bool)`, `Spring.SetUnitNoSelect(unitID, bool)` (запретить выбор; при `true` снимает юнит с выделения), `Spring.SetUnitNoGroup(unitID, bool)` (запретить группы; при `true` удаляет из группы), `Spring.SetUnitNoDraw(unitID, bool)`, `Spring.SetUnitNoMinimap(unitID, bool)`.

## Группы: управление с клавиатуры и из Lua

- Управление группой с клавиатуры (`CGroupHandler::GroupCommand(num)`): `Ctrl` — очистить группу и назначить выбранные; `Shift` — добавить выбранные; `Alt` — переключить (toggle) членов группы в выделении; без модификаторов — выделить группу, а если она уже выделена — переместить камеру к её центру. Строковые команды `/group <id> <set|add|select|focus|selectadd|selectclear|selecttoggle>` обрабатываются `GroupCommand(num, cmd, args, error)`.
- Lua (unsynced): `Spring.SetUnitGroup(unitID, groupID)` (`groupID = -1` снимает; группа должна существовать в `uiGroupHandlers[myTeam]`), `Spring.SetUnitNoGroup(unitID, bool)`, `Spring.GetUnitGroup(unitID)`, `Spring.GetSelectedGroup()`, `Spring.GetGroupList()` (таблица `groupID -> count`), `Spring.GetGroupUnits(groupID)`, `Spring.GetGroupUnitsSorted(groupID)`, `Spring.GetGroupUnitsCounts(groupID)`, `Spring.GetGroupUnitsCount(groupID)`. `Spring.SetUnitGroup` зарегистрирован в `LuaUnsyncedCtrl` — не используйте его для синхронной логики.
- Смена команды (`ChangeTeam`) вызывает `SetGroup(nullptr)` — юнит выходит из старой группы; при удалении `~CUnit` также вызывается `SetGroup(nullptr)` (`Unit.cpp#L142-L145`). `CSelectedUnitsHandler::DependentDied` удаляет умершего юнита из выделения.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `Spring.SetUnitGroup` или `Spring.SelectUnit` недоступны/не работают | Функции unsynced-only; вызов из synced-гаджета | Вызывайте из LuaUI/unsynced LuaRules; для синхронной логики храните свои таблицы |
| `GroupChanged` не приходит | Виджет/synced? `GroupChanged` — unsynced call-in; группа не менялась | Подключите обработчик в unsynced-контексте (widget), проверьте изменение состава |
| Группа `3` не назначается | Группа ещё не существует в `uiGroupHandlers[myTeam]` или юнит не принадлежит вашей команде | Создайте/назначьте группу или проверьте команду юнита; для новых групп используйте id с клавиатуры/существующий id |
| `SetUnitNoSelect(unitID, true)` не запрещает выбор | Вызывается из synced-контекста или юнит не виден клиенту | Вызывайте в unsynced; проверьте `Spring.GetUnitNoSelect` |
| Выделение расходится у игроков | Это клиентское состояние, а не synced | Не используйте выделение/группы для геймплейной логики; синхронизируйте через synced-гаджет/modParams |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **Выделение (`CSelectedUnitsHandler`).** `rts/Game/SelectedUnitsHandler.h` ([`SelectedUnitsHandler.h#L20`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsHandler.h#L20)):

    - Хранит `selectedUnits` (`unordered_set<int>` ID), `netSelected` (буферы для сети/игроков), `selectedGroup = -1`, `buildIconsFirst`, `ubHandledByEngine` (обрабатывает ли движок box-selection, по умолчанию `true`; геттер/сеттер — `GetBoxSelectionHandledByEngine()`/`SetBoxSelectionHandledByEngine(bool)`).
    - Методы: `AddUnit`/`RemoveUnit`/`ClearSelected`, `IsUnitSelected`, `HandleUnitBoxSelection` (прямоугольник в экранных плоскостях), `HandleSingleUnitClickSelection(unit, doInViewTest, selectType)`, `SelectGroup(num)`, `SetGroup(group, autoSelect)`, `GetAvailableCommands()` (команды выбранных юнитов с учётом страницы/доступности), `GiveCommand`/`SendCommandsToUnits`/`SendCommandsToUnitsPairwise` (локально/через сеть), `SelectUnits(line)` (консольный выбор по шаблону), `SelectCycle`.
    - `selectionChanged` и `possibleCommandsChanged` — флаги для UI. Юнит с `noSelect` блокируется при выборе (`AddUnit`/`HandleSingle...`), `noGroup` запрещает добавление в группы.
    - Движок не вызывает отдельный Lua call-in на каждое изменение выделения; для реакции в UI опрашивайте `Spring.GetSelectedUnits*`/`Spring.IsUnitSelected` в `Update`/`DrawScreen` (либо отслеживайте `GroupChanged` для групп).

    **Группы (`CGroup`, `CGroupHandler`).**

    - **Группы принадлежат команде**: `uiGroupHandlers[team]` (`CGroupHandler` с массивом `groups`). `GroupID` уникален в пределах команды/`CGroupHandler`.
    - Группы `0..9` (`FIRST_SPECIAL_GROUP = 10`) — обычные группы горячих клавиш. Группы `>= 10` — «специальные»: создаются программно (AI/Lua), автоматически удаляются при опустошении для локальной команды (`CGroup::RemoveIfEmptySpecialGroup`, `Group.cpp#L47`).
    - `CGroup` хранит `id`, `ghIndex` (индекс команды), `units` (`unordered_set<int>` ID юнитов), умеет `CalculateCenter()`. Юнит может состоять максимум в одной группе: `CGroupHandler` хранит `unitGroups: unitID -> groupID`; `CUnit::SetGroup(newGroup, autoSelect=true)` удаляет юнит из старой группы, добавляет в новую (с проверками `unit->team == ghIndex` и `!unit->noGroup`); если группа уже выделена (`selectedUnitsHandler.IsGroupSelected(newGroup->id)`) и `autoSelect=true`, юнит добавляется в выделение.
    - `GroupChanged(groupID)` — **unsynced Lua call-in** при изменении состава группы (`CGroup::AddUnit`/`RemoveUnit` → `PushGroupChange`, затем раз в кадр `CGroupHandler::Update` вызывает `eventHandler.GroupChanged(i)`, [`GroupHandler.cpp#L55-L69`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/Groups/GroupHandler.cpp#L55)). Изменения накапливаются и отправляются один раз на группу за тик (`Events.def`: `GroupChanged` — `MANAGED_BIT | UNSYNCED_BIT`).

??? info "Источники и проверка достоверности"
    - [`rts/Game/SelectedUnitsHandler.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsHandler.h#L20)
    - [`rts/Game/UI/Groups/Group.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/Groups/Group.cpp#L27)
    - [`rts/Game/UI/Groups/GroupHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/Groups/GroupHandler.cpp#L37)
    - [`rts/Lua/LuaUnsyncedCtrl.cpp` — выбор и группы](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1529)
    - [`rts/Lua/LuaUnsyncedRead.cpp` — `GetSelectedUnits`/`GetGroup*`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2793)
    - Примеры Lua-виджета иллюстративные, не запускались; имена функций сверены с `LuaUnsyncedCtrl.cpp`/`LuaUnsyncedRead.cpp`.

## Связанные материалы

- [Команды](commands.md) · [Жизненный цикл](lifecycle.md) · [Что такое юнит](what-is-unit.md)
- [Lua API](../lua-api/index.md) · [Widgets](../widgets/index.md) · [User Interface](../user-interface/index.md)
- [Примеры для юнитов](examples.md)

## Следующий шаг

Перейдите к [типовым классам юнитов](unit-types-infantry.md) или [примерам UnitDef/Lua](examples.md).
