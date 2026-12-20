# Добавить пользовательскую команду (кнопку) юниту

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для `InsertUnitCmdDesc`, `CommandDescription`, `AllowCommand`, `CommandFallback`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Добавить юниту (или классу юнитов) собственную кнопку в панель команд и обработать её нажатие в synced-логике: включить режим, активировать способность, потратить ресурс.

## Контекст

- `Spring.InsertUnitCmdDesc` / `EditUnitCmdDesc` / `RemoveUnitCmdDesc` доступны только в **synced** `LuaRules`/`LuaGaia` и требуют `FullCtrl` ([`LuaSyncedCtrl.cpp#L8056`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L8056)).
- Описание команды (`CommandDescription`) содержит поля `id`, `type`, `name`, `action`, `tooltip`, `texture`, `cursor`, `queueing`, `hidden`, `disabled`, `showUnique`, `onlyTexture`, `params` ([`LuaSyncedCtrl.cpp#L7984`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7984)).
- Нажатие кнопки создаёт команду с указанным `id`; движок передаёт её в `AllowCommand`, затем в `CommandFallback` (для неизвестных/неочередных команд) или в очередь `CommandAI`.
- В примере используется юнит `pulse_tank` из [урока 03](../tutorials/03-first-weapon.md); замените `UNIT_NAME` на имя своего `UnitDef`, если оно другое.

## Минимальный пример

```lua
-- LuaRules/Gadgets/overdrive_command.lua
function gadget:GetInfo()
    return {
        name    = "Overdrive Command",
        desc    = "Добавляет кнопку Overdrive юнитам pulse_tank",
        author  = "Me",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

if not gadgetHandler:IsSyncedCode() then
    return false
end

local CMD_OVERDRIVE = 5001 -- уникальный ID, не совпадающий со встроенными CMD.*
local UNIT_NAME = "pulse_tank"
local COST_METAL = 50

local function IsTargetDef(unitDefID)
    local ud = UnitDefs[unitDefID]
    return ud and ud.name == UNIT_NAME
end

function gadget:UnitCreated(unitID, unitDefID, unitTeam)
    if not IsTargetDef(unitDefID) then
        return
    end
    Spring.InsertUnitCmdDesc(unitID, {
        id       = CMD_OVERDRIVE,
        type     = CMDTYPE.ICON,
        name     = "Overdrive",
        action   = "custom_overdrive",
        tooltip  = "Временно ускоряет юнита (50 metal)",
        texture  = "icons/overdrive.png", -- положите иконку в игру или замените на существующую
        cursor   = "Move",
        queueing = false,
        hidden   = false,
        disabled = false,
        params   = {},
    })
end

function gadget:CommandFallback(unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag)
    if cmdID ~= CMD_OVERDRIVE then
        return false -- не наша команда; пусть обработают другие гаджеты/движок
    end
    if not IsTargetDef(unitDefID) then
        return true
    end
    local metal = Spring.GetTeamResources(unitTeam, "metal") or 0
    if metal < COST_METAL then
        Spring.Echo("[overdrive] not enough metal")
        return true
    end
    Spring.UseTeamResource(unitTeam, "metal", COST_METAL)
    Spring.SetUnitRulesParam(unitID, "overdrive", 1, { public = true })
    Spring.MoveCtrl.SetGroundMoveTypeData(unitID, "maxSpeed", 140)
    Spring.Echo("[overdrive] enabled for unit", unitID)
    return true
end
```

`UnitCreated` вызывается при появлении каждого юнита; если это `pulse_tank`, гаджет добавляет ему описание кнопки. Нажатие кнопки создаёт команду `CMD_OVERDRIVE`, которую ловит `CommandFallback`: он проверяет металл команды, списывает 50 metal, публикует `RulesParam` и временно меняет `maxSpeed` наземного move type.

## Проверка результата

1. Скопируйте файл в `games/<ваша игра>.sdd/LuaRules/Gadgets/` (в игре должны быть подключены `LuaRules/main.lua` и `draw.lua` с обработчиком `luagadgets/gadgets.lua`, а также существовать `pulse_tank`).
2. Запустите матч с картой. В `infolog.txt` должны появиться строки загрузки гаджета; ошибок `Failed to load` быть не должно.
3. Включите cheat-режим и создайте юнита: `/cheat`, затем `/give pulse_tank`. Выделите танк — в панели команд должна появиться кнопка `Overdrive` (если `icons/overdrive.png` отсутствует, кнопка может выглядеть без иконки или не отрисоваться).
4. Нажмите кнопку. При достаточном запасе металла в логе появится `[overdrive] enabled for unit <id>`, а команда исчезнет из очереди (возврат `true` удаляет её). При металле меньше 50 — сообщение `[overdrive] not enough metal`.

## Пояснение

### Описание команды

```lua
local cmdDesc = {
    id       = 5001,               -- integer: ID команды (для build-команд отрицательный: -unitDefID)
    type     = CMDTYPE.ICON,       -- CMDTYPE.ICON | ICON_MODE | ICON_MAP | ... (см. LuaConstCMDTYPE.cpp)
    name     = "Overdrive",        -- отображаемое имя
    action   = "custom_overdrive", -- строковое имя действия (для биндингов/UI)
    tooltip  = "Описание",
    texture  = "icons/my_icon.png",-- путь к иконке в VFS; файл должен существовать
    cursor   = "Move",             -- курсор для команды
    queueing = false,              -- false: не хранить в очереди
    hidden   = false,
    disabled = false,
    params   = {},                 -- подписи параметров (для отображения)
}
```

`InsertUnitCmdDesc(unitID, index?, cmdDesc)` вставляет описание в `possibleCommands` юнита; можно передать `index` (1-based) перед `cmdDesc`, иначе команда добавляется в конец ([`LuaSyncedCtrl.cpp#L8056`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L8056), [`CommandAI.cpp#L422`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L422)). Для обновления или удаления используйте `FindUnitCmdDesc` / `EditUnitCmdDesc` / `RemoveUnitCmdDesc`:

```lua
local idx = Spring.FindUnitCmdDesc(unitID, CMD_OVERDRIVE) -- 1-based или nil
if idx then
    Spring.RemoveUnitCmdDesc(unitID, idx)
end
-- или изменить поля:
-- Spring.EditUnitCmdDesc(unitID, idx, { disabled = true })
```

### Обработка нажатия

- `AllowCommand` вызывается в synced-контексте до изменения очереди; возврат `false` запрещает команду. Сигнатура в C++: `AllowCommand(unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag, playerID, fromSynced, fromLua)` ([`LuaHandleSynced.cpp#L608`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L608)).
- Для неизвестных команд с `queueing = false` движок добавляет ID в `nonQueingCommands`; `ExecuteStateCommand` вызывает `CommandFallback` и считает команду обработанной ([`CommandAI.cpp#L941`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L941)).
- Для очереди (`queueing = true`) `SlowUpdate` вызывает `CommandFallback`; возврат `true` завершает команду, `false` оставляет её в начале очереди для повторной попытки ([`CommandAI.cpp#L1544`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L1544), [`LuaHandleSynced.cpp#L577`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L577)).
- Программно ту же команду можно выдать `Spring.GiveOrderToUnit(unitID, CMD_OVERDRIVE, {}, {})`; она также пройдёт через `AllowCommand`/`CommandFallback`.

### Динамическое включение/отключение кнопки

Чтобы показать/скрыть кнопку при изменении состояния (например, после исследования), храните индекс или ищите `FindUnitCmdDesc` и вызывайте `EditUnitCmdDesc(unitID, idx, { disabled = true/false, hidden = true/false })`. Не вставляйте дубликат с тем же `id`: сначала проверьте `FindUnitCmdDesc`.

??? note "Внутреннее устройство движка (C++): путь команды"
    - `Spring.InsertUnitCmdDesc` проверяет `FullCtrl(L)` и `ParseUnit`, затем `ParseCommandDescription` разбирает поля; при передаче индекса он 1-based и преобразуется в `cmdDescIdx = index - 1`; без индекса команда добавляется в конец (`LuaSyncedCtrl.cpp` L8056–L8110).
    - `CommandDescription` разбирает ключи `id`, `type`, `name`, `action`, `tooltip`, `texture` (в `cd.iconname`), `cursor` (в `cd.mouseicon`), `queueing`, `hidden`, `disabled`, `showUnique`, `onlyTexture`, `params` (вектор строк); неизвестный ключ вызывает Lua-ошибку (`LuaSyncedCtrl.cpp` L7984–L8023).
    - Для неизвестной неочередной команды `CommandAI::ExecuteStateCommand` вызывает `CommandFallback`; для очереди — `SlowUpdate`; возврат `true` означает удаление команды (`CommandAI.cpp` L941, L1544; `LuaHandleSynced.cpp` L575–L640).
    - `AllowCommand` передаёт в Lua 10 аргументов: `unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag, playerNum, fromSynced, fromLua` и трактует возврат как `allowCmd` (`LuaHandleSynced.cpp` L608–L650).
    - Статус: `VERIFIED_SOURCE`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Кнопка не появляется у юнита | `UnitCreated` не сработал для нужного `UnitDef`, неверное имя `UNIT_NAME` или гаджет не synced | Проверьте `UnitDefs[unitDefID].name`, наличие `IsSyncedCode()` и загрузку гаджета в логе |
| Кнопка видна, но нажатие ничего не делает | `CommandFallback` возвращает `false` для этого `cmdID` или команда не дошла из-за `AllowCommand` | Сверьте `CMD_OVERDRIVE` с `id` в `InsertUnitCmdDesc`; проверьте возврат `CommandFallback` и логи |
| Кнопка без иконки | Файл `icons/overdrive.png` отсутствует в VFS или путь неверный | Положите иконку в `icons/` игры или замените `texture` на существующую |
| Ошибка `Unknown cmdDesc parameter` | В таблице описания опечатка в имени поля | Используйте только перечисленные поля `CommandDescription` |
| Команда не списывает металл / списывает неправильно | Проверка и списание идут не в synced или металла недостаточно | Выполняйте `GetTeamResources`/`UseTeamResource` в synced-гаджете; проверьте `COST_METAL` и запас команды |
| ID конфликтует с другой командой | `CMD_OVERDRIVE` совпадает с `CMD.*`, build-ID или другим гаджетом | Выберите уникальный положительный ID и проверьте `FindUnitCmdDesc` перед вставкой |

## Ограничения

- Все функции `*UnitCmdDesc` требуют synced-контекста и `FullCtrl`; из LuaUI их вызвать нельзя. Для UI-кнопок, не меняющих `CommandAI` (например, кнопки собственного HUD), используйте виджет и `Spring.SendLuaRulesMsg`.
- ID пользовательской команды должен быть уникальным и не пересекаться с `CMD.*` (включая служебные значения и отрицательные build-ID). Не используйте `CMD.INTERNAL` для обычной кнопки без `type = CMDTYPE.CUSTOM` и соответствующей отрисовки.
- Текстура иконки должна существовать в VFS игры; иначе кнопка может выглядеть пустой. Проверьте путь к файлу.
- `AllowCommand` вызывается и для команд, отданных из Lua (`fromLua=true`), и для сетевых — не делайте в нём дорогих операций.

## Связанные разделы

- [../units/commands.md](../units/commands.md) · [../user-interface/command-panel.md](../user-interface/command-panel.md) · [../lua-api/constants/cmdtype.md](../lua-api/constants/cmdtype.md)
- [../gadgets/gadget-api.md](../gadgets/gadget-api.md) · [../lua-api/synced-control/spring-01.md](../lua-api/synced-control/spring-01.md)

??? info "Источники и проверка достоверности"
    - `LuaSyncedCtrl.cpp` L7984–L8110 (`InsertUnitCmdDesc`, `CommandDescription`); `CommandAI.cpp` L422, L941, L1544; `LuaHandleSynced.cpp` L575–L650 (`AllowCommand`, `CommandFallback`). Статус: `VERIFIED_SOURCE`.
    - Пример проверен статически (`luac -p`); запуск в движке с `pulse_tank` не выполнялся (`PARTIAL`).
