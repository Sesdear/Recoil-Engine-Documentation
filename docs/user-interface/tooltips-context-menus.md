# Подсказки, tooltip'ы и контекстные меню

**Статус:** `VERIFIED_SOURCE` для call-in'ов/API; примеры не запускались (`PARTIAL`).

## Tooltip'ы

| Механизм | Как работает | Источник |
|---|---|---|
| `IsAbove(x, y)` + `GetTooltip(x, y)` | `IsAbove` определяет, находится ли курсор над элементом; `GetTooltip` возвращает строку; первый непустой ответ используется движком | [`LuaHandle.cpp#L3724`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3724), [`LuaHandle.cpp#L3753`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3753) |
| `WorldTooltip(type, ...)` | `"unit"`+`unitID`, `"feature"`+`featureID`, `"ground"`+`x,y,z`, `"selection"`; возвращает строку | [`LuaHandle.cpp#L4068`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4068) |
| `Spring.GetCurrentTooltip()` | Текущая строка tooltip'а, вычисленная движком | [`LuaUnsyncedRead.cpp#L4304`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4304) |
| RmlUi | Нативные `title`/`data-tooltip`? В RmlUi tooltip'ы не являются встроенным свойством RCSS; делайте собственный tooltip-элемент с `data-if`/`data-class` и `data-mouseover`/`data-mouseout` | `PARTIAL` (проверьте документацию RmlUi для конкретных data-event; биндинги поддерживают `Element:AddEventListener` и inline-события) |

В legacy `widgets.lua` `GetTooltip` перебирает виджеты из `GetTooltipList`, проверяя `w:IsAbove(x, y)`; `ValidateWidget` требует, чтобы `GetTooltip` был только вместе с `IsAbove` ([`widgets.lua#L1683`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1683), [`widgets.lua#L606`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L606)).

```lua
local rect = { x = 20, y = 20, w = 140, h = 32 }

function widget:IsAbove(x, y)
    local vsx, vsy = Spring.GetViewGeometry()
    local y1 = vsy - rect.y - rect.h
    return x >= rect.x and x <= rect.x + rect.w and y >= y1 and y <= y1 + rect.h
end

function widget:GetTooltip(x, y)
    return "Это подсказка кнопки"
end
```

- Возвращайте `""` (или `nil`), если подсказки нет: менеджер ищет непустую строку ([`widgets.lua#L1683`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1683)).
- Для мировых объектов используйте `WorldTooltip` в дополнение к `GetTooltip`; в `widgets.lua` он передаётся всем виджетам, первый непустой string — результат ([`widgets.lua#L1822`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1822)).

## Контекстные меню

В движке **нет встроенного API контекстного меню** (`UNSUPPORTED` как отдельная сущность). Реализуйте его как обычный виджет/HUD-оверлей:

```mermaid
stateDiagram-v2
    [*] --> Closed
    Closed --> Open: MousePress (RMB) по цели
    Open --> Open: MouseMove / IsAbove
    Open --> Closed: выбор пункта / клик вне / ESC
```

1. **Открытие**: в `MousePress(x, y, button)` при `button == 2` (ПКМ) проверьте цель (например, `Spring.TraceScreenRay` — см. `../lua-api` для точной сигнатуры) и откройте меню; верните `true`, чтобы захватить мышь (`mouseOwner`) и не дать двигать камеру/выдавать приказ ([`widgets.lua#L1553`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1553)).
2. **Отрисовка**: `DrawScreen` — фон, пункты, подсветка под курсором (`GetMouseState`).
3. **Закрытие**: `MousePress` по пункту/вне меню, `KeyPress` ESC; `MouseRelease` освобождает захват.
4. **RmlUi-вариант**: документ `.rml` с `position: absolute`, показ по `doc:Show()`, скрытие по `doc:Hide()`, пункты — `<button onclick="widget:Action(id)">`; RmlUi сам обработает клик и не пропустит его в мир ([`MouseHandler.cpp#L343`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/MouseHandler.cpp#L343)).

Пример LuaUI-контекстного меню:

```lua
local menu = { open = false, x = 0, y = 0, w = 160, itemH = 26, items = { "Move", "Stop", "Self-Destruct" } }

-- Координаты мыши приходят сверху вниз; gl рисует снизу вверх.
local function ToGl(x, y)
    local _, vsy = Spring.GetViewGeometry()
    return x, vsy - y
end

local function ItemRect(i)
    -- menu.x/menu.y хранятся в GL-координатах, пункты идут вниз от menu.y
    return menu.x, menu.y - i * menu.itemH, menu.w, menu.itemH
end

function widget:MousePress(x, y, button)
    local gx, gy = ToGl(x, y)
    if menu.open then
        for i = 1, #menu.items do
            local ix, iy, iw, ih = ItemRect(i)
            if gx >= ix and gx <= ix + iw and gy >= iy and gy <= iy + ih then
                Spring.Echo("Selected:", menu.items[i])
                menu.open = false
                return true
            end
        end
        menu.open = false
        return true
    end
    if button == 2 then -- ПКМ
        menu.open = true
        menu.x, menu.y = gx, gy
        return true
    end
    return false
end

function widget:KeyPress(key)
    if key == Spring.GetKeyCode("escape") and menu.open then
        menu.open = false
        return true
    end
    return false
end

function widget:MouseRelease() return true end

function widget:DrawScreen()
    if not menu.open then return end
    local vsx, vsy = Spring.GetViewGeometry()
    local mx, my = Spring.GetMouseState()
    local gmx, gmy = mx, vsy - my
    gl.Color(0.05, 0.07, 0.1, 0.92)
    gl.Rect(menu.x, menu.y - #menu.items * menu.itemH, menu.x + menu.w, menu.y)
    for i, label in ipairs(menu.items) do
        local ix, iy, iw, ih = ItemRect(i)
        local hover = gmx >= ix and gmx <= ix + iw and gmy >= iy and gmy <= iy + ih
        if hover then
            gl.Color(0.2, 0.35, 0.55, 0.9)
            gl.Rect(ix, iy, ix + iw, iy + ih)
        end
        gl.Color(1, 1, 1, 1)
        gl.Text(label, ix + 8, iy + ih * 0.5, 12, "v")
    end
end
```

**Ограничения:** координаты `MousePress`/`GetMouseState` — сверху вниз; `gl` — снизу вверх, поэтому в примере координаты меню и курсора преобразуются через `vsy - y`. При отрисовке учитывайте `viewPosX/viewPosY` при использовании `Spring.GetViewGeometry()`. Не забудьте `widget.widgetHandler:DisownMouse()` при принудительном закрытии меню, если мышь осталась захвачена ([`widgets.lua#L518`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L518)).

## Ссылки

- [hud.md](hud.md) · [command-panel.md](command-panel.md) · [drag-and-drop.md](drag-and-drop.md)
- [../widgets/events-and-input.md](../widgets/events-and-input.md)
