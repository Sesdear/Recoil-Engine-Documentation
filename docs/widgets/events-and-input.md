# События и ввод в Widgets

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (маршрутизация в `cont/LuaUI/widgets.lua`, `rts/Lua/LuaHandle.cpp`, `rts/Game/UI/MouseHandler.cpp`, `rts/Game/GameInputReceiver.cpp`, `rts/System/EventHandler.cpp`). Поведение в запущенном матче не проверялось (`PARTIAL`).

Страница описывает, как виджеты `LuaUI` получают события мыши, клавиатуры, команды и раскладку панели, как работает захват мыши (`mouseOwner`), как вводится текст и чем маршрутизация RmlUi отличается от LuaUI.

## Как устроена доставка событий

```mermaid
sequenceDiagram
    participant SDL as SDL / Input
    participant Rml as RmlGui
    participant Game as GameInputReceiver / MouseHandler
    participant Lua as LuaInputReceiver (eventHandler)
    participant WH as widgetHandler
    SDL->>Game: клавиша / мышь
    Game->>Rml: ProcessKeyPressed / ProcessMousePress
    Note over Rml: если RmlUi обработал — LuaUI не получает событие
    Game->>Lua: KeyPress/MousePress (eventHandler)
    Lua->>WH: глобальный call-in
    WH->>WH: actionHandler -> виджеты по порядку
```

- `luaInputReceiver` (`CLuaInputReceiver`) — адаптер, превращающий вызовы C++ в `eventHandler.*` ([`LuaInputReceiver.cpp#L27`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInputReceiver.cpp#L27)). Движок вызывает глобальные функции `LuaUI` (`KeyPress`, `MousePress`, ...), а legacy `main.lua` перенаправляет их в `widgetHandler` ([`main.lua#L136`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L136)).
- Ввод мыши сначала попадает в `CMouseHandler`: `RmlGui::ProcessMousePress` вызывается до `luaInputReceiver->MousePress`; при `true` событие поглощается ([`MouseHandler.cpp#L331`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/MouseHandler.cpp#L331)). Для клавиатуры порядок: `RmlGui::ProcessKeyPressed`, затем `gameTextInput`, затем `luaInputReceiver` ([`GameInputReceiver.cpp#L27`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameInputReceiver.cpp#L27)).
- `Spring.GetViewGeometry()` возвращает `(viewSizeX, viewSizeY, viewPosX, viewPosY)` ([`LuaUnsyncedRead.cpp#L946`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L946)).

**Система координат LuaUI:** в call-in'ах мыши (`IsAbove`, `GetTooltip`, `MousePress`, `MouseMove`, `MouseRelease`, `MouseWheel`) и в `Spring.GetMouseState()` координаты заданы **относительно viewport**, с началом в **левом нижнем углу** (как у `gl`):

- `x = mouse.x - viewPosX`, `y = viewSizeY - mouse.y - 1` ([`LuaHandle.cpp#L3608`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3608), [`LuaHandle.cpp#L3485`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3485), [`LuaUnsyncedRead.cpp#L4098`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4098));
- преобразование `viewSizeY - y` для LuaUI **не нужно**: мышь и `gl` уже в одной системе координат;
- исключение — события RmlUi: они приходят в оконных координатах (начало сверху, как в SDL).

## Мышь

### `IsAbove(x, y)` и `MousePress`

- `IsAbove(x, y)` вызывается для проверки попадания; в legacy-менеджере перебирает `IsAboveList` в порядке `ipairs` (низкий `layer` → высокий) и возвращает `true` на первом виджете, вернувшем truthy ([`widgets.lua#L1535`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1535), [`widgets.lua#L1675`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1675)).
- `MousePress(x, y, button)` перебирает `MousePressList` в том же порядке; **первый** виджет, вернувший `true`, становится `mouseOwner` и получает последующие `MouseMove`/`MouseRelease` ([`widgets.lua#L1553`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1553)). Пока `mouseOwner` установлен, новые `MousePress` уходят только ему.
- Если `MousePress` вернул `false`, виджет не получит `MouseRelease` ([`LuaHandle.cpp#L3635`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3635)). `MouseRelease` очищает `mouseOwner`, когда `Spring.GetMouseState()` сообщает, что все три кнопки отпущены ([`widgets.lua#L1600`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1600)).
- `MouseMove(x, y, dx, dy, button)` доставляется только `mouseOwner`; координатные дельты преобразуются C++: `dx`, `-dy` ([`LuaHandle.cpp#L3660`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3660)).
- `MouseWheel(up, value)` — перебор всех виджетов, первый вернувший `true` останавливает цепочку ([`widgets.lua#L1621`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1621)).
- `Spring.GetMouseState()` → `x, y, lmb, mmb, rmb, offscreen, mmbScroll`; `Spring.GetModKeyState()` → `alt, ctrl, meta, shift`.
- `widget.widgetHandler:IsMouseOwner()` / `DisownMouse()` позволяют проверить/освободить захват ([`widgets.lua#L517`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L517)).

Пример простой кнопки на экране (координаты `gl` и мыши совпадают — начало в левом нижнем углу):

```lua
function widget:GetInfo()
    return { name = "ClickableBox", desc = "Пример IsAbove/MousePress", author = "Me", layer = 0, enabled = true }
end

local box = { x = 20, y = 20, w = 180, h = 36 }

local function Inside(mx, my)
    return mx >= box.x and mx <= box.x + box.w
       and my >= box.y and my <= box.y + box.h
end

function widget:IsAbove(x, y)
    return Inside(x, y)
end

function widget:MousePress(x, y, button)
    if button == 1 and Inside(x, y) then
        Spring.Echo("Clicked")
        return true -- захватить мышь до MouseRelease
    end
    return false
end

function widget:MouseRelease(x, y, button)
    return true
end

function widget:DrawScreen()
    gl.Color(0.10, 0.15, 0.20, 0.85)
    gl.Rect(box.x, box.y, box.x + box.w, box.y + box.h)
    gl.Color(1, 1, 1, 1)
    gl.Text("Click me", box.x + box.w * 0.5, box.y + box.h * 0.5, 14, "cv")
end
```

### Tooltip'ы и мировые подсказки

- `GetTooltip(x, y)` вызывается для виджетов, у которых есть `IsAbove`; первый непустой string возвращается движку ([`widgets.lua#L1683`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1683), [`LuaHandle.cpp#L3753`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3753)).
- `WorldTooltip(type, ...)`: `type` равен `"unit"` (+ `unitID`), `"feature"` (+ `featureID`), `"ground"` (+ `x, y, z`) или `"selection"`; возвращает строку (пустую строку, если call-in не определён) ([`LuaHandle.cpp#L4068`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4068)). В legacy-менеджере `widgetHandler:WorldTooltip` перебирает виджеты по порядку слоёв до первого непустого ответа ([`widgets.lua#L1822`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1822)).
- Подробнее — [../user-interface/tooltips-context-menus.md](../user-interface/tooltips-context-menus.md).

### Мини-карта

- `Spring.GetMiniMapGeometry()` → `posX, posY, sizeX, sizeY, minimized, maximized` ([`LuaUnsyncedRead.cpp#L1094`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1094)).
- `Spring.IsAboveMiniMap(x, y)` проверяет попадание с учётом `viewPosX/viewPosY`, `minimized` и `hideInterface` ([`LuaUnsyncedRead.cpp#L1214`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1214)).
- Подробнее — [../user-interface/minimap.md](../user-interface/minimap.md).

## Клавиатура и текст

| Call-in / API | Аргументы и назначение |
|---|---|
| `KeyPress(keyCode, mods, isRepeat, label, unicode, scanCode, actionList)` | Нажатие клавиши; `keyCode` — SDL-совместимый код (`Spring.GetKeyCode("u")`), `mods` — `{alt, ctrl, meta, shift}`, `isRepeat` — повтор при удержании, `actionList` — текущие действия `{ {command, extra, boundWith}, ... }`. `return true` останавливает цепочку ([`LuaHandle.cpp#L3426`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3426)) |
| `KeyRelease(keyCode, mods, label, unicode, scanCode, actionList)` | Отпускание клавиши ([`LuaHandle.cpp#L3485`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3485)) |
| `TextInput(utf8, ...)`, `TextEditing(utf8, ...)` | Ввод/редактирование текста в UTF-8 ([`LuaHandle.cpp#L3568`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3568)) |
| `widgetHandler:KeyPress` (legacy) | Сначала `actionHandler:KeyAction(...)`, затем `KeyPressList`; `return true` останавливает цепочку ([`widgets.lua#L1456`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1456)) |

Пример обработки клавиши с учётом модификаторов:

```lua
local KEY_U = Spring.GetKeyCode("u")

function widget:KeyPress(key, mods, isRepeat)
    if key ~= KEY_U or mods.ctrl or mods.alt or isRepeat then
        return false
    end
    Spring.Echo("U pressed", mods.shift and "with shift" or "")
    return true
end
```

## Привязанные действия и текстовые команды

- `widget.widgetHandler:AddAction(cmd, func, data, types)` / `RemoveAction(cmd, types)` регистрирует обработчик действия, привязанного к клавише (`bind ... cmd`), или текстовой команды.
  - `types` — строка из `t` (текст), `p` (key press), `R` (key repeat), `r` (key release); по умолчанию `"tpRr"` ([`actions.lua#L25`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/actions.lua#L25), [`actions.lua#L59`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/actions.lua#L59)).
  - Регистрируйте внутри `widget:Initialize()` (обработчик проверяет наличие `widget.whInfo`).
- Сигнатура функции-обработчика: `func(cmd, optLine, optWords, data, isRepeat, release, actions)`; возврат `true` означает «обработано».
- Текстовые команды `/luaui foo bar` попадают в `ConfigureLayout(command)`; legacy-менеджер сначала вызывает `actionHandler:TextAction(command)`, затем `widget:TextCommand(command)` ([`widgets.lua#L1135`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1135), [`actions.lua#L236`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/actions.lua#L236)). В `LuaHandler` текстовые команды называются `TextCommand` и также поддерживают `AddAction`.
- `Spring.SendCommands({"bind Any+f focus_selected"})` / `"unbind ..."` меняют привязки на лету; `Spring.GetKeyBindings(keyset1?, keyset2?)` возвращает массив `{command, extra, boundWith}`; отдельного `Spring.SetKeyBinding` в `2026.11.11` нет (`UNSUPPORTED`). Подробнее — [../user-interface/hotkeys-and-input.md](../user-interface/hotkeys-and-input.md).

## Команды, раскладка панели и меню

- `CommandNotify(cmdID, params, options)`: вызывается при выдаче команды перед отправкой; возврат `true` удаляет команду и не передаёт её дальше ([`LuaHandle.cpp#L3946`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3946), [`GuiHandler.cpp#L993`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/GuiHandler.cpp#L993)).
- `ActiveCommandChanged(id, cmdType)`, `DefaultCommand(...)` — выбор активной/команды по умолчанию; `DefaultCommand` возвращает `cmdIndex` (или `nil`, чтобы использовать стандартную команду) ([`widgets.lua#L1856`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1856)).
- `CommandsChanged()` вызывается при изменении доступных команд; в этот момент разрешено добавлять custom-команды через `widget.widgetHandler:AddLayoutCommand(cmd)` (вне `CommandsChanged` будет ошибка) ([`widgets.lua#L545`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L545), [`widgets.lua#L1238`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1238)).
- Глобальная `LayoutButtons(xIcons, yIcons, cmdCount, commands)` и таблица `widgetHandler.commands` формируют панель команд; `layout.lua` реализует `DefaultHandler`/`DummyHandler` и `ConfigLayoutHandler(data)` ([`layout.lua#L62`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/layout.lua#L62), [`layout.lua#L74`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/layout.lua#L74)). Настройка своей панели описана в [../user-interface/command-panel.md](../user-interface/command-panel.md).
- `MapDrawCmd(playerID, type, pos...)` — события рисования на карте; в legacy `widgets.lua` передаётся всем, `true` означает «событие обработано» ([`widgets.lua#L1833`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1833)).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Клики не попадают по нарисованной кнопке | К координатам мыши применили преобразование `vsy - y`, хотя LuaUI уже использует GL-координаты (снизу вверх) | Используйте `x, y` из `MousePress`/`GetMouseState` напрямую в `gl.Rect`/`gl.Text` |
| Кнопка перехватывает всю мышь | `MousePress` вернул `true` без проверки попадания | Возвращайте `true` только при попадании; иначе `false` |
| После открытия меню мир перестал получать клики | `mouseOwner` не освобождён (например, при закрытии меню по ESC) | Вызывайте `widget.widgetHandler:DisownMouse()` при принудительном закрытии |
| `IsAbove` вызывается слишком часто и тормозит | Тяжёлые вычисления в `IsAbove`/`GetTooltip` | Кэшируйте прямоугольники/размеры; возвращайте `false` быстро для далёких координат |
| `GetTooltip` не вызывается | Определён `GetTooltip` без `IsAbove` | Добавьте `IsAbove(x, y)`; менеджер валидирует эту пару |
| Действие `AddAction` не срабатывает | `AddAction` вызван не в `Initialize` (нет `whInfo`) или неверный `types` | Регистрируйте в `widget:Initialize()`; для однократных нажатий используйте `"p"` и проверяйте `isRepeat` |
| RmlUi перехватывает клик/клавишу, LuaUI их не видит | RmlUi обрабатывает ввод раньше LuaUI | Это штатное поведение: интерактивные элементы RmlUi поглощают событие; для глобальных клавиш используйте `KeyPress` вне фокуса RmlUi |
| `KeyPress` срабатывает многократно | Не проверяется `isRepeat` | Игнорируйте повторы: `if isRepeat then return false end` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `CLuaHandle::MousePress`/`MouseRelease`/`MouseMove`/`IsAbove`/`GetTooltip` принимают координаты из `CMouseHandler` (верхний левый угол окна) и преобразуют их: `x - viewPosX`, `viewSizeY - y - 1`; `Spring.GetMouseState` использует `mouse->lastx - viewPosX`, `viewSizeY - mouse->lasty - 1`. Поэтому координаты LuaUI совпадают с OpenGL ([`LuaHandle.cpp#L3608`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3608), [`LuaHandle.cpp#L3485`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3485), [`LuaUnsyncedRead.cpp#L4098`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4098)).
    - `CLuaHandle::KeyPress` в `LuaHandle.cpp` вызывает глобальный `KeyPress` с `(keyCode, mods table, isRepeat, label, unicode=0, scanCode, actionList)`; `unicode` устарел и всегда 0 ([`LuaHandle.cpp#L3426`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3426)).
    - Legacy `widgetHandler:MousePress`: если `mouseOwner` уже есть — вызывает его `MousePress` и возвращает `true`; иначе идёт по `MousePressList` (порядок слоёв: низкий layer первый), при первом `true` записывает `mouseOwner`; `MouseMove`/`MouseRelease` доставляются только владельцу; `MouseRelease` снимает владельца, когда `Spring.GetMouseState()` возвращает все кнопки отпущенными ([`widgets.lua#L1553`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1553), [`widgets.lua#L1575`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1575), [`widgets.lua#L1600`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1600)).
    - `SafeWrapWidget` оборачивает `KeyPress`/`MousePress`/`Draw*` в `pcall` при `SAFEWRAP=1`; ошибка удаляет виджет и логирует traceback ([`widgets.lua#L686`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L686)).
    - RmlUi обрабатывает ввод в `RmlGui::ProcessEvent`/`ProcessMousePress`/`ProcessKeyPressed`; при `true` `CMouseHandler`/`CGameInputReceiver` выходят до вызова `luaInputReceiver` ([`RmlUi_Backend.cpp#L431`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L431), [`MouseHandler.cpp#L343`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/MouseHandler.cpp#L343), [`GameInputReceiver.cpp#L27`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameInputReceiver.cpp#L27)).
    - В `LuaHandler` `RecvLuaMsg` обрабатывается отдельным хуком; `KeyPress`/`KeyRelease` сначала пробуют `actionHandler.KeyAction`, затем `KeyPressList`/`KeyReleaseList` ([`specialCallinHandlers.lua#L124`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/specialCallinHandlers.lua#L124)).

??? info "Источники и проверка достоверности"
    - `VERIFIED_SOURCE`: маршрутизация мыши/клавиатуры, преобразование координат и порядок RmlUi/LuaUI сверены с исходниками на коммите `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.
    - `PARTIAL`: примеры не запускались в движке; интерактивность проверяйте в обычном (не headless) запуске.
    - [`doc/site/content/docs/guides/wupget.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/wupget.md) — практики обмена и ввода (`DOCUMENTED`).

## Связанные материалы

- [Обзор Widgets](index.md) · [Жизненный цикл](lifecycle.md) · [Рисование](drawing.md) · [Производительность](performance.md)
- [Клавиши и ввод](../user-interface/hotkeys-and-input.md) · [Панель команд](../user-interface/command-panel.md) · [Подсказки и контекстные меню](../user-interface/tooltips-context-menus.md)
- [Drag-and-drop](../user-interface/drag-and-drop.md) · [Мини-карта](../user-interface/minimap.md) · [Камера](../user-interface/camera.md)
- [Проект 16-custom-widget](../projects/16-custom-widget.md)

## Следующий шаг

Изучите [рисование виджетов](drawing.md), чтобы отрисовать элементы, на которые реагируют события.

<div class="lesson-nav" markdown>

[← Жизненный цикл](lifecycle.md){ .md-button }

[Далее: Рисование →](drawing.md){ .md-button .md-button--primary .lesson-next }

</div>
