# Drag-and-drop

**Статус:** `PARTIAL`. В движке нет отдельного Lua API drag-and-drop для LuaUI; паттерн реализуется через захват мыши виджетом (`VERIFIED_SOURCE` для механики мыши). RmlUi содержит события drag-*, но их практическое поведение через Sol2-биндинги в движке не проверялось (`PARTIAL`).

## LuaUI-паттерн: перетаскивание через `MousePress/MouseMove/MouseRelease`

Механика захвата мыши в `cont/LuaUI/widgets.lua`:

1. `MousePress(x, y, button)` возвращает `true` — менеджер записывает виджет в `mouseOwner` и направляет ему `MouseMove`/`MouseRelease` ([`widgets.lua#L1553`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1553)).
2. `MouseMove`/`MouseRelease` доставляются **только** `mouseOwner` ([`widgets.lua#L1585`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1585), [`widgets.lua#L1600`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1600)).
3. `DisownMouse()` / `widget.widgetHandler:DisownMouse()` освобождает захват; `IsMouseOwner()` проверяет его ([`widgets.lua#L517`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L517)).
4. RmlUi получает ввод раньше LuaUI: если ваш элемент — RmlUi-документ, LuaUI `MousePress` может не сработать над ним ([`MouseHandler.cpp#L343`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/MouseHandler.cpp#L343)).

### Пример: перетаскиваемая панель

```lua
local panel = { x = 40, y = 40, w = 220, h = 120 }
local dragging = false
local dragDX, dragDY = 0, 0

local function ToGl(x, y)
    local vsx, vsy = Spring.GetViewGeometry()
    return x, vsy - y
end

function widget:GetInfo()
    return { name = "Drag Panel", desc = "Перетаскиваемая панель", author = "Me", layer = 10, enabled = true }
end

function widget:IsAbove(x, y)
    local gx, gy = ToGl(x, y)
    return gx >= panel.x and gx <= panel.x + panel.w and gy >= panel.y and gy <= panel.y + panel.h
end

function widget:MousePress(x, y, button)
    if button ~= 1 then return false end
    local gx, gy = ToGl(x, y)
    if gx >= panel.x and gx <= panel.x + panel.w and gy >= panel.y and gy <= panel.y + panel.h then
        dragging = true
        dragDX, dragDY = gx - panel.x, gy - panel.y
        return true -- захватить мышь
    end
    return false
end

function widget:MouseMove(x, y, dx, dy, button)
    if dragging then
        local gx, gy = ToGl(x, y)
        panel.x = gx - dragDX
        panel.y = gy - dragDY
    end
end

function widget:MouseRelease(x, y, button)
    dragging = false
end

function widget:DrawScreen()
    gl.Color(0.08, 0.12, 0.18, 0.92)
    gl.Rect(panel.x, panel.y, panel.x + panel.w, panel.y + panel.h)
    gl.Color(0.4, 0.75, 1.0, 1.0)
    gl.Rect(panel.x, panel.y + panel.h - 18, panel.x + panel.w, panel.y + panel.h)
    gl.Color(1, 1, 1, 1)
    gl.Text("Drag me", panel.x + 8, panel.y + panel.h - 13, 12, "v")
end
```

**Пояснения:**
- `MouseMove(x, y, dx, dy, button)` в C++ передаёт `dx, -dy` (дельта по y инвертирована), но мы пересчитываем позицию от абсолютных `x, y`, поэтому это неважно ([`LuaHandle.cpp#L3660`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3660)).
- Если кнопку отпустили вне виджета, `MouseRelease` всё равно придёт владельцу; если виджет удалён во время drag, захват очищается при удалении? При `RemoveWidget` проверяется/сбрасывается? В legacy `RemoveWidget` не сбрасывает `mouseOwner` явно — вызывайте `DisownMouse()` в `Shutdown`, если это критично.
- Для drag-and-drop между слотами/списками храните состояние в `WG` или своём модуле; при отпускании проверяйте цель через `IsAbove`-геометрию и выполняйте действие.

## RmlUi drag-and-drop

В RmlUi определены события `dragstart`, `dragover`, `dragdrop`, `dragout`, `dragend`, `handledrag` (ID 20–25 в `RmlUi.EventID`, [`Global.cpp#L190`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L190)) и события `mousedown/mouseup/mousemove/click` и т. п. Теоретически можно назначить `on dragstart="..."`/`AddEventListener("dragstart", fn)` на элементы; однако:

- RmlUi требует явных стилей/настроек для drag-элементов (по документации RmlUi);
- биндинги SolLua пробрасывают события по имени, но встроенный drag-and-drop RmlUi не тестировался в движке (`PARTIAL`);
- для надёжного результата используйте LuaUI-паттерн выше или RmlUi-события мыши с ручным состоянием (`onmousedown`/`onmousemove`/`onmouseup` + `context:ProcessMouse...` не нужны, т. к. бэкенд уже шлёт события).

## Ограничения и советы

- Не захватывайте мышь на долго без необходимости: пока `mouseOwner` установлен, другие виджеты не получают `MousePress`.
- Проверяйте `Spring.IsAboveMiniMap(x,y)`: клики по мини-карте должны уходить движку, если вы не перехватываете их осознанно.
- RmlUi-элементы с `pointer-events: auto`/интерактивные потомки поглощают мышь до LuaUI; для перетаскивания самого RmlUi-дока можно слушать события на документе и двигать `document`/`element.style`.
- В `DrawScreen` соблюдайте преобразование координат (мышь — сверху вниз, OpenGL — снизу вверх).

## Ссылки

- [../widgets/events-and-input.md](../widgets/events-and-input.md) · [rmlui.md](rmlui.md) · [tooltips-context-menus.md](tooltips-context-menus.md)
- [`cont/LuaUI/widgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1553) (`VERIFIED_SOURCE`)
