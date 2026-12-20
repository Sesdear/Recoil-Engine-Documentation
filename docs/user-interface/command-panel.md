# Панель команд (command card)

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для API и логики движка; примеры не запускались (`PARTIAL`).

Панель команд показывает доступные выбранным юнитам команды (`CommandDescription`), активную команду и страницы. В Recoil есть встроенная панель (`CGuiHandler` + `cont/LuaUI/layout.lua`), которую можно перенастроить или заменить собственным виджетом.

## Модель команд

| Объект | Поля/значения | Где описано |
|---|---|---|
| `Command` (в Lua — таблица) | `id`, `params` (`number[]?`), `options` (`CommandOptions?`), `tag` | [`LuaSyncedRead.cpp#L6353`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6353) |
| `CMD.*` | `CMD.MOVE`, `CMD.ATTACK`, `CMD.GUARD`, `CMD.STOP`, `CMD.FIGHT`, `CMD.PATROL`, `CMD.SELFD`, `CMD.CLOAK`, `CMD.RECLAIM`, `CMD.REPAIR`, `CMD.CAPTURE`, `CMD.RESURRECT`, `CMD.STOCKPILE`, `CMD.ONOFF`, ... и опции `CMD.OPT_ALT/CTRL/SHIFT/META/RIGHT/INTERNAL` | [`LuaConstCMD.cpp#L12`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMD.cpp#L12), [../lua-api/constants/index.md](../lua-api/constants/index.md) |
| `CMDTYPE.*` | `ICON`, `ICON_MODE`, `ICON_MAP`, `ICON_AREA`, `ICON_UNIT`, `ICON_UNIT_OR_MAP`, `ICON_FRONT`, `ICON_UNIT_OR_AREA`, `NEXT`, `PREV`, `ICON_UNIT_FEATURE_OR_AREA`, `ICON_BUILDING`, `CUSTOM`, `ICON_UNIT_OR_RECTANGLE`, `NUMBER` | [`LuaConstCMDTYPE.cpp#L11`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstCMDTYPE.cpp#L11), [../lua-api/constants/index.md](../lua-api/constants/index.md) |
| `CommandDescription` | `id`, `type`, `name`, `action`, `tooltip`, `texture`, `cursor`, `queueing`, `hidden`, `disabled`, `showUnique`, `onlyTexture`, `params` | [`LuaSyncedRead.cpp#L6856`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6856), `inventory/lua-api.json` |

## API LuaUI (unsynced)

Все функции ниже зарегистрированы в `LuaUnsyncedRead` (кроме `SetActiveCommand`/`SetCustomCommandDrawData`/`CommandNotify`, которые относятся к unsynced-контролю/событиям) и доступны в `LuaUI`.

| Функция | Назначение и возврат | Источник |
|---|---|---|
| `Spring.GetActiveCmdDescs()` | Таблица `CommandDescription[]` текущих команд панели (индексация с `1` при `CMD_INDEX_OFFSET=1`) | [`LuaUnsyncedRead.cpp#L3930`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3930) |
| `Spring.GetActiveCmdDesc(cmdIndex)` | Описание одной команды по индексу 1-based; `nil`, если индекса нет | [`LuaUnsyncedRead.cpp#L3960`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3960) |
| `Spring.GetActiveCommand()` | `cmdIndex, cmdID, cmdType, cmdName` (или только `cmdIndex`, если активной команды нет) | [`LuaUnsyncedRead.cpp#L3875`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3875) |
| `Spring.GetDefaultCommand()` | Команда по умолчанию под курсором (`cmdIndex, cmdID, cmdType, cmdName`) | [`LuaUnsyncedRead.cpp#L3904`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3904) |
| `Spring.GetCmdDescIndex(cmdID)` | Индекс описания по `cmdID` или `nil` | [`LuaUnsyncedRead.cpp#L3984`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3984) |
| `Spring.SetActiveCommand(...)` | Активировать команду: по `action`/`actionExtra` или по `cmdIndex, button?, leftClick?, rightClick?, alt?, ctrl?, meta?, shift?`; `nil` снимает активную команду; возвращает boolean | [`LuaUnsyncedCtrl.cpp#L2830`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2830), [`LuaUnsyncedCtrl.cpp#L2893`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2893) |
| `Spring.GetUnitCmdDescs(unitID[, startIndex, endIndex])` | Возвращает таблицу `CommandDescription` возможных команд юнита (индексация результата с 1) | [`LuaSyncedRead.cpp#L6856`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6856) |
| `Spring.FindUnitCmdDesc(unitID, cmdID)` | Индекс `CommandDescription` по `cmdID` (1-based) | [`LuaSyncedRead.cpp#L6897`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6897) |
| `Spring.SetCustomCommandDrawData(...)` | Переопределить отображение custom-команды | [`LuaUnsyncedCtrl.cpp#L3141`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3141) |
| `CommandNotify(id, params, options)` | Перехват выдаваемой команды: `return true` отменяет команду | [`LuaHandle.cpp#L3946`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3946) |
| `ActiveCommandChanged(id, cmdType)` | Уведомление о смене активной команды | [`LuaHandle.cpp#L3787`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3787) |
| `DefaultCommand(...)` | Вернуть индекс команды по умолчанию или `nil` (стандартная команда) | [`LuaHandle.cpp#L2826`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2826) |

### Изменение описаний команд (только synced)

`Spring.InsertUnitCmdDesc`, `Spring.EditUnitCmdDesc`, `Spring.RemoveUnitCmdDesc` доступны в **synced** `LuaRules` (требуют `FullCtrl`) ([`LuaSyncedCtrl.cpp#L8025`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L8025), [`LuaSyncedCtrl.cpp#L8071`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L8071), [`LuaSyncedCtrl.cpp#L8110`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L8110)).

Из LuaUI их вызвать нельзя. Для кастомных кнопок используйте `CommandNotify` вместе с `GiveOrderToUnit` (доступна и в LuaUI) ([`LuaUnsyncedCtrl.cpp#L3593`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3593)) или `widgetHandler:AddLayoutCommand`.

### Встроенная раскладка (`layout.lua`)

- `layout.lua` задаёт глобальную `LayoutButtons(xIcons, yIcons, cmdCount, commands) -> menuName, xIcons, yIcons, removeCmds, customCmds, onlyTextures, reTextures, reNamed, reTooltips, reParams, iconList` ([`layout.lua#L74`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/layout.lua#L74), [`LuaUI.cpp#L353`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L353)).
- `DefaultHandler` вызывает `widgetHandler:CommandsChanged()`, наполняет `widgetHandler.commands`; виджеты в `CommandsChanged()` могут добавить свой значок через `widget.widgetHandler:AddLayoutCommand(cmd)` (только внутри `CommandsChanged`), а также изменить удаление/текстуры/имена/tooltip'ы/params ([`layout.lua#L74`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/layout.lua#L74), [`widgets.lua#L545`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L545)).
- `ConfigLayoutHandler(data)`: `true` — `DefaultHandler`, `false` — `DummyHandler`, function — своя функция, `nil` — встроенная панель движка ([`layout.lua#L208`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/layout.lua#L208)). Вызов из виджета: `widget.widgetHandler:ConfigLayoutHandler(fn)`.

Пример добавления кнопки в панель:

```lua
function widget:CommandsChanged()
    local cmd = {
        name = "My Action",
        texture = "LuaUI/Icons/star.png",
        tooltip = "Custom action (button 1)",
        action = "my_action",
        actions = { "my_action" },
    }
    widget.widgetHandler:AddLayoutCommand(cmd)
end
```

## Собственная панель команд

Если `LayoutButtons` не используется/возвращает пустой список (например, через `ConfigLayoutHandler(function(...) return "", xIcons, yIcons, {}, ... end)`), можно рисовать панель в `DrawScreen` по `Spring.GetActiveCmdDescs()`:

```lua
function widget:DrawScreen()
    if Spring.IsGUIHidden() then
        return
    end
    local cmds = Spring.GetActiveCmdDescs()
    local x, y = 16, 16
    local size = 48
    local idx = 1
    for i, cmd in ipairs(cmds) do
        if not cmd.hidden then
            local px = x + (idx - 1) % 8 * (size + 4)
            local py = y + math.floor((idx - 1) / 8) * (size + 4)
            gl.Color(cmd.disabled and 0.3 or 0.15, 0.2, 0.25, 0.9)
            gl.Rect(px, py, px + size, py + size)
            if cmd.texture and cmd.texture ~= "" then
                gl.Color(1, 1, 1, cmd.disabled and 0.4 or 1)
                gl.Texture(cmd.texture)
                gl.TexRect(px, py, px + size, py + size)
                gl.Texture(false)
            end
            gl.Color(1, 1, 1, 1)
            gl.Text(cmd.name or ("#" .. i), px + size * 0.5, py + 4, 10, "ct")
            idx = idx + 1
        end
    end
end

function widget:MousePress(mx, my, button)
    -- сопоставьте координаты с плитками и вызовите:
    -- Spring.SetActiveCommand(index, button, true, false, alt, ctrl, meta, shift)
end
```

**Ограничения:**

- `GetActiveCmdDescs()` возвращает таблицу с `CommandDescription` без `n`-поля (в `layout.lua` менеджер сам добавляет `commands.n = cmdCount` после получения); индексы начинаются с `1` (`CMD_INDEX_OFFSET=1`).
- `GetActiveCmdDescs()` отражает **текущую панель** `CGuiHandler`, а не все возможные команды юнита. `GetUnitCmdDescs` вызывается для конкретного юнита и возвращает возможные команды; панель формируется `CGuiHandler` с учётом выделения и страниц.
- `SetActiveCommand` по индексу ожидает индекс в текущей панели, а не просто индекс в `GetUnitCmdDescs`.
- Координаты мыши LuaUI и `gl` совпадают (начало в левом нижнем углу), поэтому для плиток достаточно сравнивать `mx, my` с `px..px+size`, `py..py+size`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `GetActiveCmdDescs()` возвращает пустую таблицу | Ничего не выбрано или у выделения нет команд | Выделите юнит; проверьте `#Spring.GetSelectedUnits()` |
| `AddLayoutCommand` пишет ошибку `can only be used in CommandsChanged()` | Вызов вне call-in'а `CommandsChanged` | Добавляйте кнопку только внутри `widget:CommandsChanged()` |
| `InsertUnitCmdDesc` недоступна/падает в LuaUI | Функция зарегистрирована только в synced LuaRules и требует `FullCtrl` | Делайте это в synced-гаджете; из UI используйте `CommandNotify`/`GiveOrderToUnit` |
| `SetActiveCommand` не активирует команду | Передан индекс не из текущей панели или неверный `button`/модификаторы | Берите индекс из `GetActiveCmdDescs()`/`GetCmdDescIndex`; проверяйте возврат boolean |
| Своя панель рисуется, но клики не работают | Не реализован `MousePress`/не сопоставлены координаты | Сопоставьте `mx,my` с плитками (координаты общие) и верните `true` при попадании |
| Кнопки перекрывают стандартную панель/выглядит двойной UI | Не отключена встроенная `LayoutButtons`/`CGuiHandler`-панель | Используйте `ConfigLayoutHandler(function(...) return "", ... end)` или настройте `layout.lua` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `GetActiveCmdDescs` создаёт таблицу из `guihandler->commands` и заполняет через `LuaUtils::PushCommandDesc` с ключами `i + CMD_INDEX_OFFSET`; `GetActiveCommand`/`GetDefaultCommand` возвращают индекс + поля `id/type/name` только если индекс валиден ([`LuaUnsyncedRead.cpp#L3875`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3875), [`LuaUnsyncedRead.cpp#L3930`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3930)).
    - `SetActiveCommand` имеет две перегрузки: по индексу (с `button` и флагами `lmb/rmb/alt/ctrl/meta/shift`) и по строке действия (`Action(text)` + опциональный keyset) ([`LuaUnsyncedCtrl.cpp#L2830`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2830), [`LuaUnsyncedCtrl.cpp#L2857`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2857)).
    - `GetLuaCmdDescList` парсит custom-команды из `AddLayoutCommand`: поля `id`, `type`, `name`, `action`, `texture`, `cursor`, `tooltip`, `nwtext/swtext/netext/setext` и таблицу `actions`; неизвестные ключи пишутся warning'ом ([`LuaUI.cpp#L591`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L591)).
    - `CLuaUI::LayoutButtons` вызывает глобальную Lua-функцию `LayoutButtons`, проверяет 11 возвращаемых значений и заполняет `removeCmds/customCmds/onlyTextureCmds/reTextureCmds/reNamedCmds/reTooltipCmds/reParamsCmds/buttonList/menuName` ([`LuaUI.cpp#L353`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L353)).
    - `layout.lua` `DefaultHandler` формирует `reTexCmds`/`reNamedCmds` с учётом `L10N/commands_<Language>.lua` и `cmd.id`; `DummyHandler` возвращает пустой список; `ConfigLayoutHandler` подменяет глобальную `LayoutButtons` ([`layout.lua#L62`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/layout.lua#L62), [`layout.lua#L208`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/layout.lua#L208)).
    - `CommandNotify` вызывается из `GuiHandler` до/при обработке выдачи приказа; возврат `true` отменяет команду ([`LuaHandle.cpp#L3946`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3946), [`GuiHandler.cpp#L993`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/GuiHandler.cpp#L993)).

??? info "Источники и проверка достоверности"
    - `VERIFIED_SOURCE`: API команд, формат `CommandDescription` и логика `layout.lua` сверены с исходниками на коммите `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.
    - `PARTIAL`: примеры не запускались в движке; внешний вид и интерактивность панели проверяйте в обычном запуске.
    - [`cont/LuaUI/layout.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/layout.lua#L74) — встроенная раскладка и переводы (`VERIFIED_SOURCE`).

## Связанные материалы

- [Обзор UI](index.md) · [HUD](hud.md) · [Выделение юнитов](unit-selection.md) · [Клавиши и ввод](hotkeys-and-input.md)
- [События и ввод виджетов](../widgets/events-and-input.md) · [Рисование виджетов](../widgets/drawing.md)
- [Справочник unsynced-read](../lua-api/unsynced-read/spring-01.md) · [Справочник unsynced-control](../lua-api/unsynced-control/spring-01.md) · [Synced control](../lua-api/synced-control/spring-03.md)
- [Проект 19-custom-command](../projects/19-custom-command.md) · [Урок 06. HUD и панель команд](../tutorials/06-hud-and-commands.md)

## Следующий шаг

Изучите [выделение юнитов](unit-selection.md) и [подсказки/контекстные меню](tooltips-context-menus.md), чтобы связать панель команд с выбором и действиями игрока.

<div class="lesson-nav" markdown>

[← Камера](camera.md){ .md-button }

[Далее: HUD →](hud.md){ .md-button .md-button--primary .lesson-next }

</div>
