---
hide:
  - footer
---

# Урок 06. HUD и панель команд

**Результат:** вы расширите HUD: покажете ресурсы, список выбранных юнитов и активные команды, научитесь активировать команду кликом и перехватывать её через `CommandNotify`.

Продолжайте работать с `minimal-game.sdd` после [урока 02](02-first-unit.md) и [урока 05](05-first-widget.md).

??? info "Источники и проверка достоверности"

    **Статус:** API сверены с `LuaUnsyncedRead.cpp`, `LuaUnsyncedCtrl.cpp`, `LuaHandle.cpp`; **в движке не запускалось** (`PARTIAL`).

## Что это такое

**HUD** (heads-up display) — информация поверх игрового мира: ресурсы, здоровье выделенных юнитов, время. **Панель команд** — набор доступных действий для текущего выделения: двигаться, атаковать, строить, самоуничтожиться.

В этом уроке виджет одновременно рисует собственный HUD и создаёт поверх экрана простую панель команд. Он читает данные через `Spring.*` в LuaUI и может перехватить команду до того, как она уйдёт в симуляцию.

## Зачем это нужно

Стандартный интерфейс Recoil умеет показывать ресурсы и команды, но собственной игре часто нужен свой стиль и дополнительные сведения:

- компактная сводка металла, энергии и выбранных юнитов;
- список только нужных команд или кнопки с собственной логикой;
- запрет опасных команд в учебном сценарии;
- быстрый доступ к действиям без стандартной панели.

Перехват `CommandNotify` полезен для валидации: например, можно не дать игроку случайно уничтожить важного юнита.

## Как это работает

1. `Spring.GetActiveCmdDescs()` возвращает **текущую панель** `CGuiHandler`, а не все возможные команды юнита. Индексация начинается с 1 при `CMD_INDEX_OFFSET = 1`.
2. Виджет раскладывает видимые команды в сетку прямоугольников и запоминает их геометрию в `widget.lastLayout`.
3. При `MousePress` координаты переводятся из экранных (сверху вниз) в GL-координаты (`glY = vsy - y`). Левый клик вызывает `Spring.SetActiveCommand(r.index, 1, true, false, false, false, false, false)`, правый — вариант `2`.
4. `Spring.SetActiveCommand` принимает индекс в текущей панели и опциональные состояния кнопок/модификаторов.
5. `CommandNotify(cmdID, params, options)` вызывается до отправки команды. Возврат `true` отменяет её; в примере так блокируется `CMD.SELFD`.
6. `Spring.GetUnitHealth(unitID)` возвращает `health, maxHealth, paralyze, capture, buildProgress`. `UnitDefs[udid]` — прокси-таблица; если поле нужно каждый кадр, кэшируйте его.

??? note "Внутреннее устройство движка (C++)"
    - [`LuaUnsyncedRead.cpp` L3930](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3930) и [`GuiHandler.cpp` L758](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/GuiHandler.cpp#L758) — источник `GetActiveCmdDescs()` и индексация `CMD_INDEX_OFFSET`.
    - [`LuaUnsyncedCtrl.cpp` L2830](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2830) и [L2875](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2875) — `Spring.SetActiveCommand` с индексом панели и состояниями кнопок.
    - [`LuaHandle.cpp` L3946](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3946) — вызов `CommandNotify` перед отправкой команды.
    - [`LuaSyncedRead.cpp` L4182](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4182) — возвращаемые значения `Spring.GetUnitHealth`.
    - [`addonRevisions.lua` L148](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/addonRevisions.lua#L148) — в `LuaHandler` rev2 `AddLayoutCommand` закомментирован, поэтому собственная панель переносима между менеджерами.
    - [`LuaSyncedCtrl.cpp` L8071](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L8071) — `InsertUnitCmdDesc` зарегистрирован только в synced (`LuaSyncedCtrl`) и требует `FullCtrl`.

## Практическая реализация

1. Создайте `LuaUI/Widgets/tutorial_commands.lua` с кодом из раздела [«Пример кода»](#пример-кода).
2. Запустите игру с юнитом `light_turret` (урок 02) или `pulse_tank` (урок 03) и выделите его.
3. В левой части экрана появятся кнопки активных команд: клик ЛКМ активирует команду, ПКМ — правый вариант, если движок его поддерживает.
4. Выполните `/cheat`, затем `/give light_turret`.
5. Попробуйте команду `Self-Destruct` (кнопкой или через стандартную панель) — виджет должен заблокировать её и напечатать сообщение.

Если вы хотите заменить встроенную раскладку, используйте legacy `layout.lua` (`LayoutButtons`/`CommandsChanged` + `ConfigLayoutHandler`) — см. [панель команд](../user-interface/command-panel.md). В `LuaHandler` rev2 `AddLayoutCommand` в текущей версии закомментирован, поэтому собственная панель, как в этом уроке, переносима между менеджерами.

### Как проверить без движка

```bash
luac -p LuaUI/Widgets/tutorial_commands.lua
```

## Пример кода

### `LuaUI/Widgets/tutorial_commands.lua`

```lua
-- LuaUI/Widgets/tutorial_commands.lua
function widget:GetInfo()
    return {
        name    = "Tutorial Commands HUD",
        desc    = "HUD + список активных команд + CommandNotify",
        author  = "Me",
        date    = "2026",
        license = "GPL-3.0-or-later",
        layer   = 1,
        enabled = true,
    }
end

local font

local function GetCommandRects(cmds, vsx, vsy)
    local rects = {}
    local x, y = 16, 150
    local w, h, gap = 122, 26, 4
    local idx = 0
    for i, cmd in ipairs(cmds) do
        if not cmd.hidden then
            local col = idx % 3
            local row = math.floor(idx / 3)
            local rx = x + col * (w + gap)
            local ry = y - row * (h + gap)
            rects[#rects + 1] = { index = i, cmd = cmd, x = rx, y = ry, w = w, h = h }
            idx = idx + 1
        end
    end
    return rects
end

function widget:Initialize()
    font = gl.LoadFont("fonts/FreeSansBold.otf", 14, 2, 15.0)
    widget.lastLayout = { rects = {}, vsx = 0, vsy = 0, commandsVersion = -1 }
end

function widget:Shutdown()
    if font then
        gl.DeleteFont(font)
        font = nil
    end
end

function widget:CommandsChanged()
    widget.lastLayout.commandsVersion = -1
end

function widget:Update()
    -- список команд меняется не каждый кадр; пересчёт делаем в DrawScreen только при изменении
end

function widget:DrawScreen()
    if Spring.IsGUIHidden() then return end
    local vsx, vsy = Spring.GetViewGeometry()
    if not font then
        font = gl.LoadFont("fonts/FreeSansBold.otf", 14, 2, 15.0)
    end

    local team = Spring.GetMyTeamID()
    local metal, mMax = Spring.GetTeamResources(team, "metal")
    local energy, eMax = Spring.GetTeamResources(team, "energy")
    local selected = Spring.GetSelectedUnits()

    -- фон HUD
    gl.Color(0.05, 0.07, 0.11, 0.78)
    gl.Rect(10, vsy - 60, 430, vsy - 10)

    font:Begin()
    font:SetTextColor({ 1, 1, 1, 1 })
    font:Print(string.format("M %.0f/%.0f  E %.0f/%.0f  selected %d",
        metal or 0, mMax or 0, energy or 0, eMax or 0, #selected), 20, vsy - 28, 14, "v")

    -- первые 5 выбранных юнитов
    local y = vsy - 80
    for i = 1, math.min(#selected, 5) do
        local unitID = selected[i]
        local udid = Spring.GetUnitDefID(unitID)
        local ud = udid and UnitDefs[udid]
        local h, hMax = Spring.GetUnitHealth(unitID)
        local name = ud and (ud.humanName or ud.name) or ("unit " .. unitID)
        font:Print(string.format("%s  HP %.0f/%.0f", name, h or 0, hMax or 0), 20, y, 12, "v")
        y = y - 18
    end
    font:End()

    -- панель команд
    local cmds = Spring.GetActiveCmdDescs()
    local rects = GetCommandRects(cmds, vsx, vsy)
    widget.lastLayout.rects = rects

    local mx, my = Spring.GetMouseState()
    local glMy = vsy - my

    for _, r in ipairs(rects) do
        local hover = mx >= r.x and mx <= r.x + r.w and glMy >= r.y and glMy <= r.y + r.h
        gl.Color(hover and 0.28 or 0.16, hover and 0.46 or 0.26, hover and 0.72 or 0.38, 0.95)
        gl.Rect(r.x, r.y, r.x + r.w, r.y + r.h)
        gl.Color(1, 1, 1, 1)
        font:Begin()
        font:Print(r.cmd.name or ("cmd " .. r.index), r.x + r.w * 0.5, r.y + r.h * 0.5, 11, "cv")
        font:End()
    end
end

function widget:MousePress(x, y, button)
    local vsx, vsy = Spring.GetViewGeometry()
    local glY = vsy - y
    for _, r in ipairs(widget.lastLayout.rects or {}) do
        if x >= r.x and x <= r.x + r.w and glY >= r.y and glY <= r.y + r.h then
            if button == 1 then
                Spring.SetActiveCommand(r.index, 1, true, false, false, false, false, false)
            elseif button == 2 then
                Spring.SetActiveCommand(r.index, 2, false, true, false, false, false, false)
            end
            return true
        end
    end
    return false
end

-- Перехват команды: например, запрещаем CMD.SELFD в учебной игре
function widget:CommandNotify(cmdID, params, options)
    if cmdID == CMD.SELFD then
        Spring.Echo("[tutorial] Self-Destruct disabled by widget")
        return true -- удалить команду, не отправлять её
    end
    return false
end
```

### Как устроен код

- `GetCommandRects` превращает список команд в прямоугольники для клика. Скрытые команды (`cmd.hidden`) пропускаются. Координаты `y` отсчитываются сверху вниз, как в GL.
- `Initialize` загружает шрифт и создаёт `widget.lastLayout` для хранения прямоугольников между `DrawScreen` и `MousePress`.
- `DrawScreen` рисует HUD, первые пять выбранных юнитов с здоровьем и кнопки команд. При наведении меняется цвет кнопки.
- `MousePress` проверяет попадание курсора в прямоугольник и вызывает `Spring.SetActiveCommand`. Возврат `true` означает, что клик обработан.
- `CommandNotify` получает `cmdID, params, options` до отправки команды. Для `CMD.SELFD` он выводит сообщение и возвращает `true`, отменяя команду.
- `CommandsChanged` сбрасывает `commandsVersion`; в примере пересчёт и так происходит в `DrawScreen`, но hook полезен для будущего кэширования.

## Описание параметров

### Ключевые вызовы API

| Параметр / аргумент | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `Spring.GetActiveCmdDescs()` | возвращает table | — | Текущие команды панели `CGuiHandler` | `local cmds = Spring.GetActiveCmdDescs()` |
| `Spring.SetActiveCommand(index, button, ...)` | number, number, bool... | — | Активировать команду по индексу панели | `Spring.SetActiveCommand(r.index, 1, true, false, ...)` |
| `CommandNotify(cmdID, params, options)` | number, table, table | — | Перехват команды до отправки; `true` отменяет | `if cmdID == CMD.SELFD then return true end` |
| `Spring.GetUnitHealth(unitID)` | number | — | Возвращает `health, maxHealth, paralyze, capture, buildProgress` | `local h, hMax = Spring.GetUnitHealth(unitID)` |
| `Spring.GetMouseState()` | возвращает `x, y, ...` | — | Позиция курсора в экранных координатах | `local mx, my = Spring.GetMouseState()` |
| `Spring.IsGUIHidden()` | bool | — | Скрыт ли интерфейс (F5) | `if Spring.IsGUIHidden() then return end` |
| `widget.lastLayout.rects` | table | пустая таблица в `Initialize` | Прямоугольники кнопок для обработки клика | `widget.lastLayout.rects = rects` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `GetActiveCmdDescs()` возвращает пустую таблицу | нет выделения | это нормально: у пустого выделения нет команд |
| `InsertUnitCmdDesc` не работает из LuaUI | функция зарегистрирована только в synced (`LuaSyncedCtrl`) и требует `FullCtrl` | добавляйте команды в synced-гаджете |
| Кнопки рисуются или ловятся зеркально | забыто преобразование координат `vsy - y` | переводите экранный `y` в GL-координаты перед сравнением |
| Виджет перехватывает всю мышь | `MousePress` возвращает `true` без проверки попадания | возвращайте `true` только при попадании в кнопку, иначе `false` |
| Самоуничтожение не блокируется | `CommandNotify` не возвращает `true` или не сравнивает `CMD.SELFD` | проверьте условие `cmdID == CMD.SELFD` и возврат `true` |

## Технические подробности

??? info "Источники и проверка достоверности"
    - API сверены с `LuaUnsyncedRead.cpp`, `LuaUnsyncedCtrl.cpp`, `LuaHandle.cpp`.
    - Запуск в движке не выполнялся (`PARTIAL`).
    - Дополнительно: [HUD](../user-interface/hud.md), [Панель команд](../user-interface/command-panel.md), [Выделение юнитов](../user-interface/unit-selection.md).

## Связанные материалы

- [HUD](../user-interface/hud.md)
- [Панель команд](../user-interface/command-panel.md)
- [Выделение юнитов](../user-interface/unit-selection.md)
- [Команды и CommandAI](../units/commands.md)
- [Добавить пользовательскую команду (кнопку) юниту](../cookbook/add-custom-command.md)

## Следующий шаг

Добавьте собственный ресурс, который считается в synced-гаджете и показывается в HUD: переходите к [уроку 07 «Своя экономика»](07-custom-economy.md).

<div class="lesson-nav" markdown>

[← Первый виджет](05-first-widget.md){ .md-button }

[Далее: Своя экономика →](07-custom-economy.md){ .md-button .md-button--primary .lesson-next }

</div>
