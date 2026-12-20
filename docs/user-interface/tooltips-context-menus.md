# Подсказки, tooltip'ы и контекстные меню

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для call-in'ов/API; примеры не запускались (`PARTIAL`).

Страница описывает, как в `LuaUI` показать всплывающую подсказку над элементом или объектом мира (`IsAbove`, `GetTooltip`, `WorldTooltip`) и как сделать контекстное меню по правому клику мыши, поскольку встроенного API контекстных меню в движке нет.

## Tooltip'ы

| Механизм | Как работает | Источник |
|---|---|---|
| `IsAbove(x, y)` + `GetTooltip(x, y)` | `IsAbove` определяет, находится ли курсор над элементом; `GetTooltip` возвращает строку; первый непустой ответ используется движком | [`LuaHandle.cpp#L3724`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3724), [`LuaHandle.cpp#L3753`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3753) |
| `WorldTooltip(type, ...)` | `"unit"`+`unitID`, `"feature"`+`featureID`, `"ground"`+`x,y,z`, `"selection"`; возвращает строку | [`LuaHandle.cpp#L4068`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4068) |
| `Spring.GetCurrentTooltip()` | Текущая строка tooltip'а, вычисленная движком | [`LuaUnsyncedRead.cpp#L4304`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4304) |
| RmlUi | Встроенного свойства RCSS `tooltip` нет (`PARTIAL`); делайте собственный элемент с `data-if`/`data-class` и событиями `mousedown`/`mouseover`/`data-mouseover` или `AddEventListener` | [rmlui.md](rmlui.md) |

В legacy `widgets.lua` `GetTooltip` перебирает виджеты из `GetTooltipList`, проверяя `w:IsAbove(x, y)`; `ValidateWidget` требует, чтобы `GetTooltip` был только вместе с `IsAbove` ([`widgets.lua#L1683`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1683), [`widgets.lua#L606`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L606)).

Координаты `IsAbove`/`GetTooltip` — те же GL-координаты LuaUI (начало в левом нижнем углу), что и для `MousePress`/`gl`:

```lua
local rect = { x = 20, y = 120, w = 140, h = 32 }

function widget:IsAbove(x, y)
    return x >= rect.x and x <= rect.x + rect.w
       and y >= rect.y and y <= rect.y + rect.h
end

function widget:GetTooltip(x, y)
    return "Это подсказка кнопки"
end
```

- Возвращайте `""` (или `nil`), если подсказки нет: менеджер ищет непустую строку.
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

1. **Открытие:** в `MousePress(x, y, button)` при `button == 2` (ПКМ) проверьте цель (например, `Spring.TraceScreenRay` — см. [../lua-api/unsynced-read/spring-02.md](../lua-api/unsynced-read/spring-02.md)) и откройте меню; верните `true`, чтобы захватить мышь (`mouseOwner`) и не дать двигать камеру/выдавать приказ ([`widgets.lua#L1553`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1553)).
2. **Отрисовка:** `DrawScreen` — фон, пункты, подсветка под курсором (`Spring.GetMouseState()`).
3. **Закрытие:** `MousePress` по пункту/вне меню, `KeyPress` ESC; `MouseRelease` освобождает захват.
4. **RmlUi-вариант:** документ `.rml` с `position: absolute`, показ по `doc:Show()`, скрытие по `doc:Hide()`, пункты — `<button onclick="widget:Action(id)">`; RmlUi сам обработает клик и не пропустит его в мир ([`MouseHandler.cpp#L343`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/MouseHandler.cpp#L343)).

Пример контекстного меню LuaUI (все координаты — GL-координаты LuaUI, начало в левом нижнем углу):

```lua
local menu = {
    open = false,
    x = 0, y = 0,
    w = 160,
    itemH = 26,
    items = { "Move", "Stop", "Self-Destruct" },
}

local function InsideRect(x, y, x1, y1, x2, y2)
    return x >= x1 and x <= x2 and y >= y1 and y <= y2
end

-- Пункт i расположен ниже точки открытия: y от menu.y - i*itemH до menu.y - (i-1)*itemH
local function ItemRect(i)
    local y2 = menu.y - (i - 1) * menu.itemH
    local y1 = y2 - menu.itemH
    return menu.x, y1, menu.x + menu.w, y2
end

function widget:MousePress(x, y, button)
    if menu.open then
        for i, label in ipairs(menu.items) do
            local x1, y1, x2, y2 = ItemRect(i)
            if InsideRect(x, y, x1, y1, x2, y2) then
                Spring.Echo("Selected:", label)
                menu.open = false
                return true
            end
        end
        menu.open = false
        return true
    end

    if button == 2 then -- ПКМ
        menu.open = true
        menu.x, menu.y = x, y
        return true -- захватить мышь
    end
    return false
end

function widget:KeyPress(key)
    if key == Spring.GetKeyCode("escape") and menu.open then
        menu.open = false
        if widget.widgetHandler and widget.widgetHandler.DisownMouse then
            widget.widgetHandler:DisownMouse()
        end
        return true
    end
    return false
end

function widget:MouseRelease(x, y, button)
    return menu.open
end

function widget:DrawScreen()
    if not menu.open then
        return
    end

    local mx, my = Spring.GetMouseState()
    local top = menu.y
    local bottom = menu.y - #menu.items * menu.itemH
    gl.Color(0.05, 0.07, 0.10, 0.92)
    gl.Rect(menu.x, bottom, menu.x + menu.w, top)

    for i, label in ipairs(menu.items) do
        local x1, y1, x2, y2 = ItemRect(i)
        local hover = InsideRect(mx, my, x1, y1, x2, y2)
        if hover then
            gl.Color(0.20, 0.35, 0.55, 0.90)
            gl.Rect(x1, y1, x2, y2)
        end
        gl.Color(1, 1, 1, 1)
        gl.Text(label, x1 + 8, (y1 + y2) * 0.5, 12, "v")
    end
end

function widget:Shutdown()
    menu.open = false
end
```

**Ограничения:**

- Координаты `MousePress`/`GetMouseState` и `gl` в LuaUI совпадают (начало в левом нижнем углу); преобразование `vsy - y` не требуется. Координаты `Spring.GetViewGeometry()` нужны только для ограничения меню краями экрана (`viewSizeX/viewSizeY`).
- Если меню закрывается программно (ESC, выбор пункта), освободите захват через `DisownMouse()`, иначе `mouseOwner` останется указывать на виджет до следующего `MouseRelease`.
- При использовании `TraceScreenRay` передавайте координаты прямо из `Spring.GetMouseState()` (так же, как в официальных примерах `camera_smooth_move.lua`/`gui_hilight_unit.lua`).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `GetTooltip` не вызывается | Определён без `IsAbove` | Добавьте `IsAbove(x, y)`; иначе `ValidateWidget` отклонит виджет |
| Подсказка показывается всегда | `IsAbove` возвращает `true` без проверки координат | Проверяйте прямоугольник в GL-координатах (начало снизу) |
| Меню появляется не там, где курсор/пункты смещены | Применено преобразование `vsy - y` к LuaUI-координатам | Уберите преобразование: мышь и `gl` уже в одной системе |
| Меню не открывается по ПКМ | Кнопка мыши не `2` или RmlUi перехватил ввод | Проверьте `button == 2`; если поверх RmlUi-элемент, обрабатывайте клик в RmlUi |
| После закрытия меню камера/мир не реагируют на мышь | Не освобождён `mouseOwner` | Вызовите `DisownMouse()` при закрытии по ESC/выбору пункта |
| `Spring.TraceScreenRay` возвращает не то | Переданы координаты в неверной системе | Передавайте `x, y` из `Spring.GetMouseState()` напрямую |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `CLuaHandle::IsAbove(x, y)` и `GetTooltip(x, y)` пересчитывают входные координаты из оконных в GL-координаты (`x - viewPosX`, `viewSizeY - y - 1`) перед вызовом Lua ([`LuaHandle.cpp#L3724`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3724), [`LuaHandle.cpp#L3753`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3753)).
    - `WorldTooltip` формирует аргументы по типу (`unit`, `feature`, `ground`, `selection`) и вызывает глобальный `WorldTooltip` с ожиданием строки; при отсутствии call-in возвращает пустую строку ([`LuaHandle.cpp#L4068`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4068)).
    - `widgetHandler:GetTooltip` в legacy проверяет `w:IsAbove(x, y)` и возвращает первую непустую строку; `ValidateWidget` запрещает `GetTooltip` без `IsAbove` ([`widgets.lua#L1683`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1683), [`widgets.lua#L606`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L606)).
    - `CMouseHandler::GetCurrentTooltip` вызывает `luaInputReceiver->IsAbove(GetTooltip)` раньше остальных `CInputReceiver`; координаты `lastx/lasty` преобразуются в `CLuaHandle` ([`MouseHandler.cpp#L720`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/MouseHandler.cpp#L720), [`LuaHandle.cpp#L3724`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3724)).
    - `RmlGui::ProcessMousePress` вызывается до `luaInputReceiver`; обработанное RmlUi событие не доходит до LuaUI ([`MouseHandler.cpp#L343`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/MouseHandler.cpp#L343)).

??? info "Источники и проверка достоверности"
    - `VERIFIED_SOURCE`: call-in'ы подсказок, проверка `IsAbove+GetTooltip`, координатные преобразования и перехват ввода RmlUi сверены с исходниками на коммите `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.
    - `PARTIAL`: примеры меню/подсказок не запускались в движке; RmlUi-механизм tooltip'ов не является встроенным свойством RCSS.
    - [`doc/site/content/docs/guides/wupget.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/wupget.md) (`DOCUMENTED`).

## Связанные материалы

- [Обзор UI](index.md) · [HUD](hud.md) · [Панель команд](command-panel.md) · [Drag-and-drop](drag-and-drop.md)
- [События и ввод виджетов](../widgets/events-and-input.md) · [RmlUi](rmlui.md)
- [Справочник unsynced-read](../lua-api/unsynced-read/spring-02.md) — `TraceScreenRay`, `GetMouseState`

## Следующий шаг

Изучите [выделение юнитов](unit-selection.md), чтобы связать контекстные меню с выбранными объектами.

<div class="lesson-nav" markdown>

[← Drag-and-drop](drag-and-drop.md){ .md-button }

[Далее: Выделение юнитов →](unit-selection.md){ .md-button .md-button--primary .lesson-next }

</div>
