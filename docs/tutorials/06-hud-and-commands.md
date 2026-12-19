---
hide:
  - footer
---

# Урок 06. HUD и панель команд

**Цели:** вывести выбранных юнитов и доступные команды, научиться переключать активную команду и перехватывать выдачу команд.  
**Статус:** API сверены с `LuaUnsyncedRead.cpp`, `LuaUnsyncedCtrl.cpp`, `LuaHandle.cpp`; **в движке не запускалось** (`PARTIAL`).

## Предварительные знания

- Уроки [02-first-unit.md](02-first-unit.md), [05-first-widget.md](05-first-widget.md).
- [../user-interface/command-panel.md](../user-interface/command-panel.md), [../user-interface/unit-selection.md](../user-interface/unit-selection.md).

## Шаги

### 1. Создайте `LuaUI/Widgets/tutorial_commands.lua`

Виджет рисует HUD с ресурсами, списком выбранных юнитов и таблицей активных команд (`Spring.GetActiveCmdDescs()`), а по клику вызывает `Spring.SetActiveCommand`. Вторая часть — перехват команды `CommandNotify`.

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

### 2. Проверьте в игре

1. Запустите игру с юнитом `light_turret` (урок 02) или `pulse_tank` (урок 03) и выделите его.
2. В левой части экрана появятся кнопки активных команд; клик ЛКМ по кнопке активирует команду, ПКМ — активирует правый вариант (если движок его поддерживает).
3. Попробуйте `/cheat`, `/give light_turret`, затем командой `Self-Destruct` (или кнопкой) — виджет должен заблокировать команду и напечатать сообщение.

## Пояснения

- `Spring.GetActiveCmdDescs()` возвращает **текущую панель** `CGuiHandler` (а не все возможные команды юнита); индексация 1-based при `CMD_INDEX_OFFSET=1` ([`LuaUnsyncedRead.cpp#L3930`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3930), [`GuiHandler.cpp#L758`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/GuiHandler.cpp#L758)).
- `Spring.SetActiveCommand` с аргументом-индексом принимает индекс в этой панели и опциональные состояния кнопок/модификаторов ([`LuaUnsyncedCtrl.cpp#L2830`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2830), [`LuaUnsyncedCtrl.cpp#L2875`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2875)).
- `CommandNotify(cmdID, params, options)` вызывается до отправки команды; `return true` отменяет её ([`LuaHandle.cpp#L3946`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3946)).
- `Spring.GetUnitHealth(unitID)` возвращает `health, maxHealth, paralyze, capture, buildProgress` ([`LuaSyncedRead.cpp#L4182`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4182)); `UnitDefs[udid]` — прокси-таблица, кэшируйте поля при необходимости.
- Если вы хотите заменить встроенную раскладку, используйте legacy `layout.lua` (`LayoutButtons`/`CommandsChanged` + `ConfigLayoutHandler`) — см. [../user-interface/command-panel.md](../user-interface/command-panel.md). В `LuaHandler` rev2 `AddLayoutCommand` в текущей версии закомментирован ([`addonRevisions.lua#L148`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/addonRevisions.lua#L148)), поэтому собственная панель, как в этом уроке, переносима между менеджерами.

## Как проверить статически

```bash
luac -p LuaUI/Widgets/tutorial_commands.lua
```

## Типичные ошибки

- `GetActiveCmdDescs()` возвращает пустую таблицу без выделения — это нормально (у пустого выделения нет команд).
- Попытка вызвать `InsertUnitCmdDesc` из LuaUI — функция зарегистрирована только в synced (`LuaSyncedCtrl`) и требует `FullCtrl`; делайте это в synced-гаджете ([`LuaSyncedCtrl.cpp#L8071`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L8071)).
- Забыть преобразование координат `vsy - y` — кнопки рисуются/ловятся зеркально.
- Возврат `true` из `MousePress` без проверки попадания — виджет перехватывает всю мышь.

## Ссылки

- [../user-interface/hud.md](../user-interface/hud.md) · [../user-interface/command-panel.md](../user-interface/command-panel.md) · [../user-interface/unit-selection.md](../user-interface/unit-selection.md)

<div class="lesson-nav" markdown>

[← Первый виджет](05-first-widget.md){ .md-button }

[Далее: Своя экономика →](07-custom-economy.md){ .md-button .md-button--primary .lesson-next }

</div>
