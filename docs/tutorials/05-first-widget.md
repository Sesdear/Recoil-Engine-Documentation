---
hide:
  - footer
---

# Урок 05. Первый виджет

**Цели:** написать LuaUI-виджет, понять разницу между legacy `widgets.lua` и `LuaHandler`, нарисовать простой HUD через `gl`, проверить `/luaui reload`.  
**Статус:** сверено с `LuaUI.cpp`, `cont/LuaUI/widgets.lua`, `LuaHandler/handler.lua`, `LuaOpenGL.cpp`; **в движке не запускалось** (`PARTIAL`).

## Предварительные знания

- Урок [01-first-game.md](01-first-game.md).
- Основы `gl`/HUD: [../widgets/drawing.md](../widgets/drawing.md), [../user-interface/hud.md](../user-interface/hud.md).

## Два менеджера виджетов

| Менеджер | Точка входа | Особенности |
|---|---|---|
| Legacy `cont/LuaUI/widgets.lua` | `cont/luaui.lua` → `LuaUI/main.lua` | `GetInfo()` поля, `widget.widgetHandler` ограничен; `DrawScreen` вызывается **без аргументов** ([`widgets.lua#L1282`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1282)) |
| `LuaHandler/handler.lua` из basecontent | например, `LuaUI/main.lua` шаблона `minimal-game` (`examples/templates/minimal-game/LuaUI/main.lua` в репозитории документации) | rev1/rev2 API; call-in'ы пробрасываются как есть, поэтому `DrawScreen` получает `(viewSizeX, viewSizeY)` ([`specialCallinHandlers.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/specialCallinHandlers.lua), [`handler.lua#L988`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L988)) |

Чтобы виджет работал в обоих случаях, берите размеры через `Spring.GetViewGeometry()` (или `widgetHandler:GetViewSizes()`), а не полагайтесь только на аргументы.

## Шаги

### 1. Создайте `LuaUI/Widgets/tutorial_hud.lua`

```lua
-- LuaUI/Widgets/tutorial_hud.lua
function widget:GetInfo()
    return {
        name    = "Tutorial HUD",
        desc    = "Простой HUD: ресурсы, время, число выделенных",
        author  = "Me",
        date    = "2026",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

local font

function widget:Initialize()
    -- LoadFont можно вызывать вне Draw; рисовать шрифтом — только в DrawScreen
    font = gl.LoadFont("fonts/FreeSansBold.otf", 14, 2, 15.0)
end

function widget:Shutdown()
    if font then
        gl.DeleteFont(font)
        font = nil
    end
end

function widget:DrawScreen()
    if Spring.IsGUIHidden() then
        return
    end
    local vsx, vsy = Spring.GetViewGeometry()
    local team = Spring.GetMyTeamID()
    local metal, mMax = Spring.GetTeamResources(team, "metal")
    local energy, eMax = Spring.GetTeamResources(team, "energy")
    local selected = #Spring.GetSelectedUnits()
    local seconds = math.floor(Spring.GetGameSeconds() or 0)

    gl.Color(0.05, 0.07, 0.11, 0.8)
    gl.Rect(10, vsy - 52, 430, vsy - 10)
    gl.Color(0.25, 0.65, 1.0, 1.0)
    gl.Rect(10, vsy - 52, 14, vsy - 10)

    if not font then
        font = gl.LoadFont("fonts/FreeSansBold.otf", 14, 2, 15.0)
    end
    font:Begin()
    font:SetTextColor({ 1, 1, 1, 1 })
    font:Print(string.format("M %.0f/%.0f  E %.0f/%.0f  t %ds  sel %d",
        metal or 0, mMax or 0, energy or 0, eMax or 0, seconds, selected),
        22, vsy - 31, 14, "v")
    font:End()
end
```

### 2. Запустите и проверьте

1. Запустите игру с `minimal-game` (в шаблоне уже есть `LuaUI/main.lua`, подключающий `LuaHandler`).
2. В логе найдите загрузку `Tutorial HUD`.
3. В верхнем левом углу появится панель с ресурсами, временем и числом выделенных юнитов.
4. Измените текст/цвет, выполните `/luaui reload` (перезагружает весь `LuaUI` и RmlUi; [#LuaUIActionExecutor](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L2945)).

## Ожидаемый результат

- `Tutorial HUD` в списке загруженных виджетов; панель видна вверху слева.
- При F5 (`HideInterface`) панель скрывается (LuaUI `DrawScreen` не вызывается движком, [`Game.cpp#L1618`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1618)); при `Spring.IsGUIHidden()` виджет тоже выходит сразу.
- `Shutdown` удаляет шрифт; при `/luaui reload` старый виджет выгружается и создаётся заново.

## Как проверить без движка

```bash
luac -p LuaUI/Widgets/tutorial_hud.lua
```

## Типичные ошибки

| Проблема | Причина | Решение |
|---|---|---|
| `Failed to load ... (no GetInfo() call)` | нет `widget:GetInfo` | определите функцию (legacy-менеджер требует) |
| HUD не рисуется | вызов `gl` вне Draw-callin'а | перенесите `gl.Text/Rect` в `DrawScreen` ([`LuaFonts.cpp#L95`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L95)) |
| ошибка `widgetHandler:GetViewSizes` | не тот менеджер/нет такого метода | используйте `Spring.GetViewGeometry()` |
| шрифт не найден | путь `fonts/FreeSansBold.otf` отсутствует в вашей сборке | проверьте файл или положите свой шрифт и путь |
| виджет удалён после ошибки | safe-wrap удаляет виджет при ошибке в call-in | проверьте `infolog.txt`: `Error in DrawScreen(): ... Removed widget` ([`widgets.lua#L630`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L630)) |

## Ссылки

- [../widgets/index.md](../widgets/index.md) · [../widgets/lifecycle.md](../widgets/lifecycle.md) · [../widgets/events-and-input.md](../widgets/events-and-input.md) · [../widgets/drawing.md](../widgets/drawing.md)
- [../user-interface/rmlui.md](../user-interface/rmlui.md) — альтернативный HUD на RmlUi.

<div class="lesson-nav" markdown>

[← Первый гаджет](04-first-gadget.md){ .md-button }

[Далее: HUD и команды →](06-hud-and-commands.md){ .md-button .md-button--primary .lesson-next }

</div>
