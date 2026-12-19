# События и ввод в Widgets

**Статус:** `VERIFIED_SOURCE` (маршрутизация в `cont/LuaUI/widgets.lua`, `rts/Lua/LuaHandle.cpp`, `rts/Game/UI/MouseHandler.cpp`, `rts/Game/GameInputReceiver.cpp`, `rts/System/EventHandler.cpp`). Поведение в запущенном матче не проверялось.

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

- Ввод мыши сначала попадает в `CMouseHandler`: `RmlGui::ProcessMousePress` вызывается до `luaInputReceiver->MousePress`; при `true` событие поглощается ([`MouseHandler.cpp#L331`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/MouseHandler.cpp#L331)). Для клавиатуры порядок: `RmlGui::ProcessKeyPressed`, затем `gameTextInput`, затем `luaInputReceiver` ([`GameInputReceiver.cpp#L27`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameInputReceiver.cpp#L27)).
- `luaInputReceiver` (`CLuaInputReceiver`) — адаптер, который превращает вызовы C++ в `eventHandler.*` ([`LuaInputReceiver.cpp#L27`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInputReceiver.cpp#L27)). Движок вызывает глобальные функции `LuaUI` (`KeyPress`, `MousePress`, ...), а legacy `main.lua` перенаправляет их в `widgetHandler` ([`main.lua#L136`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L136)).
- Координаты в Lua-событиях и в `Spring.GetMouseState` — **относительно viewport**, с началом в левом верхнем углу (x = `x - viewPosX`, y = `viewSizeY - y - 1`) ([`LuaHandle.cpp#L3608`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3608), [`LuaUnsyncedRead.cpp#L4098`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4098)). `Spring.GetViewGeometry()` возвращает `(viewSizeX, viewSizeY, viewPosX, viewPosY)` ([`LuaUnsyncedRead.cpp#L946`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L946)).

## Мышь

### `IsAbove(x, y)` и `MousePress`

- `IsAbove(x, y)` вызывается для проверки попадания; в legacy-менеджере перебирает `IsAboveList` в порядке `ipairs` (низкий `layer` → высокий) и возвращает `true` на первом виджете, вернувшем truthy ([`widgets.lua#L1535`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1535), [`widgets.lua#L1675`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1675)).
- `MousePress(x, y, button)` перебирает `MousePressList` в том же порядке; **первый** виджет, вернувший `true`, становится `mouseOwner` и получает последующие `MouseMove`/`MouseRelease` ([`widgets.lua#L1553`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1553)). Пока `mouseOwner` установлен, новые `MousePress` уходят только ему.
- Если `MousePress` вернул `false`, виджет не получит `MouseRelease` (документировано в [`LuaHandle.cpp#L3635`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3635)). `MouseRelease` очищает `mouseOwner`, когда `Spring.GetMouseState()` сообщает, что все три кнопки отпущены ([`widgets.lua#L1600`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1600)).
- `MouseMove(x, y, dx, dy, button)` доставляется только `mouseOwner` ([`widgets.lua#L1585`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1585)); координатные дельты преобразуются C++: `dx`, `-dy` ([`LuaHandle.cpp#L3660`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3660)).
- `MouseWheel(up, value)` — перебор всех виджетов, первый вернувший `true` останавливает цепочку ([`widgets.lua#L1621`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1621)).
- `Spring.GetMouseState()` → `x, y, lmb, mmb, rmb, offscreen, mmbScroll` ([`LuaUnsyncedRead.cpp#L4087`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4087)); `Spring.GetModKeyState()` → `alt, ctrl, meta, shift` ([`LuaUnsyncedRead.cpp#L4366`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4366)).
- `widget.widgetHandler:IsMouseOwner()` / `DisownMouse()` позволяют проверить/освободить захват ([`widgets.lua#L517`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L517)).

Пример простой кнопки на экране:

```lua
function widget:GetInfo()
    return { name = "ClickableBox", desc = "Пример IsAbove/MousePress", author = "Me", layer = 0, enabled = true }
end

local box = { x = 20, y = 20, w = 180, h = 36 }

local function Inside(mx, my)
    local vsx, vsy = Spring.GetViewGeometry()
    local x1 = box.x
    local y1 = vsy - box.y - box.h -- экранные y растут вверх, мышь — вниз
    return mx >= x1 and mx <= x1 + box.w and my >= y1 and my <= y1 + box.h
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
    local vsx, vsy = Spring.GetViewGeometry()
    local y = vsy - box.y - box.h
    gl.Color(0.1, 0.15, 0.2, 0.85)
    gl.Rect(box.x, y, box.x + box.w, y + box.h)
    gl.Color(1, 1, 1, 1)
    gl.Text("Click me", box.x + box.w * 0.5, y + box.h * 0.5, 14, "cv")
end
```

### Tooltip'ы и мировые подсказки

- `GetTooltip(x, y)` вызывается для виджетов, у которых есть `IsAbove`; первый непустой string возвращается движку ([`widgets.lua#L1683`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1683), [`LuaHandle.cpp#L3753`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3753)).
- `WorldTooltip(type, ...)`: `type` равен `"unit"` (+ `unitID`), `"feature"` (+ `featureID`), `"ground"` (+ `x, y, z`) или `"selection"`; возвращает строку (пустую строку, если call-in не определён) ([`LuaHandle.cpp#L4068`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4068)). В legacy-менеджере `widgetHandler:WorldTooltip` перебирает виджеты по порядку слоёв до первого непустого ответа ([`widgets.lua#L1822`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1822)).

### Мини-карта

- `Spring.GetMiniMapGeometry()` → `posX, posY, sizeX, sizeY, minimized, maximized` ([`LuaUnsyncedRead.cpp#L1094`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1094)).
- `Spring.IsAboveMiniMap(x, y)` проверяет попадание с учётом `viewPosX/viewPosY`, `minimized` и `hideInterface` ([`LuaUnsyncedRead.cpp#L1214`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1214)).
- Подробнее — [../user-interface/minimap.md](../user-interface/minimap.md).

## Клавиатура и текст

`KeyPress(keyCode, mods, isRepeat, label, unicode, scanCode, actionList)` ([`LuaHandle.cpp#L3426`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3426)):

- `keyCode` — код клавиши (SDL-совместимый; для символов `Spring.GetKeyCode("u")`); `mods` — `{alt, ctrl, meta, shift}`; `isRepeat` — повтор при удержании; `label` — имя клавиши; `unicode` (5-й аргумент) устарел и всегда `0`; `scanCode` — скан-код; `actionList` — текущие привязанные действия `{ {command, extra, boundWith}, ... }`.
- Возврат `true` останавливает дальнейшую обработку события другими виджетами и движком ([`LuaHandle.cpp#L3417`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3417)).
- `KeyRelease(keyCode, mods, label, unicode, scanCode, actionList)` — аналогично для отпускания.
- `TextInput(utf8, ...)` и `TextEditing(utf8, ...)` — ввод текста; в C++ `TextInput` получает UTF-8 строку ([`LuaHandle.cpp#L3568`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3568)).
- В legacy `widgetHandler:KeyPress` сначала вызывает `actionHandler:KeyAction(...)`, затем перебирает `KeyPressList`; при возврате `true` цепочка останавливается ([`widgets.lua#L1456`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1456)).

Пример обработки клавиши с учётом модификаторов:

```lua
local KEY_U = Spring.GetKeyCode("u")

function widget:KeyPress(key, mods)
    if key ~= KEY_U or mods.ctrl or mods.alt then
        return false
    end
    Spring.Echo("U pressed", mods.shift and "with shift" or "")
    return true
end
```

## Привязанные действия и текстовые команды

- `widget.widgetHandler:AddAction(cmd, func, data, types)` / `RemoveAction(cmd, types)`: регистрирует обработчик действия, привязанного к клавише (`bind ... cmd`) или текстовой команды. `types` — строка из `t` (текст), `p` (key press), `R` (key repeat), `r` (key release); по умолчанию `"tpRr"` ([`actions.lua#L25`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/actions.lua#L25), [`actions.lua#L59`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/actions.lua#L59)). Регистрировать нужно после `Initialize` (проверяется наличие `widget.whInfo`).
- Сигнатура функции-обработчика действия: `func(cmd, optLine, optWords, data, isRepeat, release, actions, ...)`; возврат `true` означает «обработано».
- Текстовые команды `/luaui foo bar` попадают в `ConfigureLayout(command)`; legacy менеджер сначала вызывает `actionHandler:TextAction(command)`, затем `widget:TextCommand(command)` ([`widgets.lua#L1135`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1135), [`actions.lua#L236`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/actions.lua#L236)). В `LuaHandler` текстовые команды называются `TextCommand` и также поддерживают `AddAction`.
- `Spring.GetKeyBindings(keyset1?, keyset2?)` возвращает массив `{command, extra, boundWith}` ([`LuaUnsyncedRead.cpp#L4522`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4522)); изменить привязки можно командами `bind`/`unbind` через `Spring.SendCommands` ([`doc/uikeys.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/uikeys.txt)). Отдельного `Spring.SetKeyBinding` в `2026.11.11` нет (`UNSUPPORTED`; проверено по `inventory/lua-api.json`).

## Команды, раскладка панели и меню

- `CommandNotify(cmdID, params, options)`: вызывается при выдаче команды перед отправкой; возврат `true` удаляет команду и не передаёт её дальше ([`LuaHandle.cpp#L3946`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3946), [`GuiHandler.cpp#L993`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/GuiHandler.cpp#L993)).
- `ActiveCommandChanged(id, cmdType)`, `DefaultCommand(...)` — выбор активной/команды по умолчанию; `DefaultCommand` возвращает `cmdIndex` (или `nil`, чтобы использовать стандартную команду) ([`widgets.lua#L1856`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1856)).
- `CommandsChanged()` вызывается при изменении доступных команд; в этот момент разрешено добавлять custom-команды через `widget.widgetHandler:AddLayoutCommand(cmd)` (вне `CommandsChanged` будет ошибка) ([`widgets.lua#L545`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L545), [`widgets.lua#L1238`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1238)).
- Глобальная `LayoutButtons(xIcons, yIcons, cmdCount, commands)` и таблица `widgetHandler.commands` формируют панель команд; `layout.lua` реализует `DefaultHandler`/`DummyHandler` и `ConfigLayoutHandler(data)` ([`layout.lua#L62`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/layout.lua#L62), [`layout.lua#L74`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/layout.lua#L74)). Настройка своей панели описана в [../user-interface/command-panel.md](../user-interface/command-panel.md).
- `MapDrawCmd(playerID, type, pos...)` — события рисования на карте; в legacy `widgets.lua` передаётся всем, `true` означает «событие обработано» ([`widgets.lua#L1833`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1833)).

## Кэширование и частые ошибки

- `IsAbove` вызывается очень часто (при движении мыши и для tooltip); не делайте в нём тяжёлых вычислений, кэшируйте прямоугольники и размеры.
- В `MousePress` возвращайте `true` только если действительно захватываете мышь; иначе перехватит другой виджет/движок.
- Не путайте экранные координаты OpenGL (снизу вверх) и координаты мыши (сверху вниз): преобразование `y_gl = viewSizeY - y_mouse`.
- `KeyPress` вызывается повторно при удержании (`isRepeat == true`); для однократных действий проверяйте `not isRepeat`.
- `Spring.GetKeyCode` принимает имя клавиши в нижнем регистре (`"u"`, `"space"`, `"f11"`); символические константы `KEYSYMS` доступны только в LuaUI (`cont/LuaUI/Headers/keysym.h.lua`, подключается `include("keysym.h.lua")` в legacy manager).

## Ссылки

- [../user-interface/hotkeys-and-input.md](../user-interface/hotkeys-and-input.md)
- [../user-interface/camera.md](../user-interface/camera.md)
- [../user-interface/drag-and-drop.md](../user-interface/drag-and-drop.md)
- [`doc/site/content/docs/guides/wupget.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/wupget.md) — практики обмена и ввода (`DOCUMENTED`)
