# Drag-and-drop

??? info "Источники и проверка достоверности"

    **Статус:** `PARTIAL`. В движке нет отдельного Lua API drag-and-drop для LuaUI; паттерн реализуется через захват мыши виджетом (`VERIFIED_SOURCE` для механики мыши). RmlUi содержит события `drag*`, но их практическое поведение через Sol2-биндинги в движке не проверялось (`PARTIAL`).

Страница объясняет, как сделать перетаскиваемую панель или элемент в `LuaUI` через `MousePress`/`MouseMove`/`MouseRelease`, как устроен `mouseOwner` и чем отличаются события drag-and-drop в RmlUi.

## LuaUI-паттерн: перетаскивание через `MousePress`/`MouseMove`/`MouseRelease`

Механика захвата мыши в `cont/LuaUI/widgets.lua`:

1. `MousePress(x, y, button)` возвращает `true` — менеджер записывает виджет в `mouseOwner` и направляет ему `MouseMove`/`MouseRelease` ([`widgets.lua#L1553`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1553)).
2. `MouseMove`/`MouseRelease` доставляются **только** `mouseOwner` ([`widgets.lua#L1585`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1585), [`widgets.lua#L1600`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1600)).
3. `DisownMouse()` / `widget.widgetHandler:DisownMouse()` освобождает захват; `IsMouseOwner()` проверяет его ([`widgets.lua#L517`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L517)).
4. RmlUi получает ввод раньше LuaUI: если ваш элемент — RmlUi-документ, LuaUI `MousePress` может не сработать над ним ([`MouseHandler.cpp#L343`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/MouseHandler.cpp#L343)).

**Координаты LuaUI:** `MousePress`/`MouseMove`/`MouseRelease` и `Spring.GetMouseState()` уже используют координаты OpenGL (начало в левом нижнем углу, `y` растёт вверх), поэтому пересчёт `vsy - y` не нужен.

### Пример: перетаскиваемая панель

```lua
local panel = { x = 40, y = 120, w = 220, h = 120 }
local dragging = false
local dragDX, dragDY = 0, 0

function widget:GetInfo()
    return { name = "Drag Panel", desc = "Перетаскиваемая панель", author = "Me", layer = 10, enabled = true }
end

local function InsidePanel(x, y)
    return x >= panel.x and x <= panel.x + panel.w
       and y >= panel.y and y <= panel.y + panel.h
end

function widget:IsAbove(x, y)
    return InsidePanel(x, y)
end

function widget:MousePress(x, y, button)
    if button ~= 1 then
        return false
    end
    if InsidePanel(x, y) then
        dragging = true
        dragDX, dragDY = x - panel.x, y - panel.y
        return true -- захватить мышь
    end
    return false
end

function widget:MouseMove(x, y, dx, dy, button)
    if dragging then
        panel.x = x - dragDX
        panel.y = y - dragDY
    end
end

function widget:MouseRelease(x, y, button)
    dragging = false
end

function widget:Shutdown()
    if widget.widgetHandler and widget.widgetHandler.DisownMouse then
        widget.widgetHandler:DisownMouse()
    end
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

- `MouseMove(x, y, dx, dy, button)` в C++ передаёт `dx, -dy` (дельта по `y` инвертирована), но мы пересчитываем позицию от абсолютных `x, y`, поэтому это неважно ([`LuaHandle.cpp#L3660`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3660)).
- Если кнопку отпустили вне панели, `MouseRelease` всё равно придёт владельцу; в `RemoveWidget` legacy-менеджер не сбрасывает `mouseOwner` явно, поэтому вызывайте `DisownMouse()` в `Shutdown`, если это критично.
- Для drag-and-drop между слотами/списками храните состояние в `WG` или своём модуле; при отпускании проверяйте цель через `IsAbove`-геометрию и выполняйте действие.
- `Shutdown` в legacy-менеджере также вызывается при ошибке в call-in; `DisownMouse` безопасно проверять на наличие.

## RmlUi drag-and-drop

В RmlUi определены события `dragstart`, `dragover`, `dragdrop`, `dragout`, `dragend`, `handledrag` (ID 20–25 в `RmlUi.EventID`, [`Global.cpp#L190`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L190)), а также `mousedown`/`mouseup`/`mousemove`/`click` и т. п. Теоретически можно назначить `on dragstart="..."`/`AddEventListener("dragstart", fn)` на элементы, однако:

- RmlUi требует явных стилей/настроек для drag-элементов (по документации RmlUi);
- биндинги SolLua пробрасывают события по имени, но встроенный drag-and-drop RmlUi не тестировался в движке (`PARTIAL`);
- для надёжного результата используйте LuaUI-паттерн выше или RmlUi-события мыши с ручным состоянием (`onmousedown`/`onmousemove`/`onmouseup` + сохранение смещения).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Панель «улетает» от курсора при перетаскивании | К координатам мыши применён пересчёт `vsy - y`, хотя LuaUI уже работает в GL-координатах | Используйте `x, y` напрямую; панель и мышь в одной системе |
| Панель не двигается | `MousePress` вернул `false` или `MouseMove` не доставляется | Возвращайте `true` при попадании; проверяйте `widgetHandler:IsMouseOwner()` |
| Другие виджеты не получают клики после закрытия/удаления панели | `mouseOwner` не освобождён | Вызывайте `DisownMouse()` в `Shutdown` и при отмене перетаскивания |
| RmlUi-элементы перехватывают drag у LuaUI | RmlUi получает ввод раньше LuaUI | Не размещайте интерактивный RmlUi-элемент поверх зоны drag LuaUI или обрабатывайте drag внутри RmlUi-документа |
| Панель уходит за край экрана | Нет ограничения координат | Ограничивайте `panel.x/panel.y` в пределах `0..vsx-w`, `0..vsy-h` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `widgetHandler:MousePress` сохраняет `self.mouseOwner = w` только для первого виджета, вернувшего `true`; при наличии `mouseOwner` новые нажатия передаются ему; `MouseMove`/`MouseRelease` вызывают методы только у `mouseOwner` ([`widgets.lua#L1553`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1553), [`widgets.lua#L1585`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1585)).
    - `CLuaHandle::MouseMove` передаёт `dx` и `-dy`; координаты `x`/`y` пересчитываются из оконных в GL-координаты viewport ([`LuaHandle.cpp#L3660`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3660)).
    - `RmlGui::ProcessMousePress/Move/Release` вызываются из `CMouseHandler` до `luaInputReceiver`; если RmlUi вернул `true`, LuaUI событие не получает ([`MouseHandler.cpp#L331`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/MouseHandler.cpp#L331), [`MouseHandler.cpp#L343`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/MouseHandler.cpp#L343)).
    - Список `RmlUi.EventID` в `rts/Rml/SolLua/bind/Global.cpp` включает `Dragstart` (20), `Dragover` (21), `Dragdrop` (22), `Dragout` (23), `Dragend` (24), `Handledrag` (25); `RmlSDLRecoil::EventMouse*` в бэкенде транслирует SDL-события в RmlUi ([`Global.cpp#L190`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L190), [`RmlUi_Backend.cpp#L450`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L450)).

??? info "Источники и проверка достоверности"
    - `VERIFIED_SOURCE`: захват мыши и маршрутизация событий в `widgets.lua`/`LuaHandle.cpp` сверены с исходниками на коммите `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.
    - `PARTIAL`: RmlUi drag-события и пример перетаскивания не запускались в движке; проверяйте в обычном (не headless) запуске.
    - [`cont/LuaUI/widgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1553) (`VERIFIED_SOURCE`).

## Связанные материалы

- [Обзор UI](index.md) · [События и ввод виджетов](../widgets/events-and-input.md) · [RmlUi](rmlui.md)
- [Подсказки и контекстные меню](tooltips-context-menus.md) · [Панель команд](command-panel.md)
- [Проект 16-custom-widget](../projects/16-custom-widget.md)

## Следующий шаг

Изучите [подсказки и контекстные меню](tooltips-context-menus.md), чтобы добавить действие по правому клику на панель или юнит.

<div class="lesson-nav" markdown>

[← HUD](hud.md){ .md-button }

[Далее: Подсказки и контекстные меню →](tooltips-context-menus.md){ .md-button .md-button--primary .lesson-next }

</div>
