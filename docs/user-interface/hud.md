# HUD: ресурсы, выбранные юниты, команды, мини-карта

**Статус:** `VERIFIED_SOURCE` для API и порядка отрисовки; примеры не запускались в движке (`PARTIAL`).

HUD в Recoil строится LuaUI-виджетами (OpenGL `gl.*` или RmlUi). Встроенный C++ HUD движка (`DrawInterfaceWidgets`, resource bar, minimap, command panel) можно дополнять или заменять; при `Spring.IsGUIHidden()` (скрытие по F5/`HideInterface`) LuaUI `DrawScreen` не вызывается ([`Game.cpp#L1618`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1618), [`LuaUnsyncedRead.cpp#L2868`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2868)).

## Источники данных HUD (LuaUI, unsynced)

| Данные | API | Источник |
|---|---|---|
| Своя команда/игрок/альянс | `Spring.GetMyTeamID()`, `Spring.GetMyAllyTeamID()`, `Spring.GetMyPlayerID()` (алиасы `GetLocal*`) | [`LuaUnsyncedRead.cpp#L2733`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2733) |
| Ресурсы команды | `Spring.GetTeamResources(teamID, "metal"|"energy")` → `current, storage, pull, income, expense, share, sent, received, excess` | [`LuaSyncedRead.cpp#L1831`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1831) |
| Время игры | `Spring.GetGameSeconds()`, `Spring.GetGameFrame()`, `Spring.GetGameSecondsInterpolated()` | [`LuaSyncedRead.cpp#L937`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L937) |
| Выделение | `Spring.GetSelectedUnits()`, `GetSelectedUnitsCount/Sorted/Counts` | [`LuaUnsyncedRead.cpp#L2791`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2791) |
| Команды | `Spring.GetActiveCmdDescs()`, `GetActiveCmdDesc(i)`, `GetActiveCommand()`, `GetDefaultCommand()` | [`LuaUnsyncedRead.cpp#L3867`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3867), [`LuaUnsyncedRead.cpp#L3925`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3925) |
| Мини-карта | `Spring.GetMiniMapGeometry()`, `IsAboveMiniMap(x,y)` | [`LuaUnsyncedRead.cpp#L1094`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1094), [`LuaUnsyncedRead.cpp#L1214`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1214) |
| Геометрия view | `Spring.GetViewGeometry()` → `viewSizeX, viewSizeY, viewPosX, viewPosY` | [`LuaUnsyncedRead.cpp#L946`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L946) |
| Настройки | `Spring.GetConfigInt/Float/String` | [`LuaUnsyncedRead.cpp#L4975`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4975) |

> `Spring.GetTeamResources` — функция `LuaSyncedRead`, зарегистрированная и в LuaUI ([`LuaUI.cpp#L128`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L128)); возвращаемые значения могут быть `nil` до инициализации команды/ресурсов.

## Минимальный HUD на OpenGL

```lua
function widget:GetInfo()
    return { name = "Simple HUD", desc = "Ресурсы, время и выделение", author = "Me",
             layer = 0, enabled = true }
end

local font

function widget:Initialize()
    font = gl.LoadFont("fonts/FreeSansBold.otf", 14, 2, 15.0)
end

function widget:Shutdown()
    if font then gl.DeleteFont(font) end
end

function widget:DrawScreen()
    if Spring.IsGUIHidden() then return end
    local vsx, vsy = Spring.GetViewGeometry()
    local team = Spring.GetMyTeamID()

    local metal, mStore = Spring.GetTeamResources(team, "metal")
    local energy, eStore = Spring.GetTeamResources(team, "energy")
    local secs = Spring.GetGameSeconds() or 0
    local selected = Spring.GetSelectedUnitsCount()

    -- панель сверху
    gl.Color(0.06, 0.08, 0.12, 0.78)
    gl.Rect(0, vsy - 42, vsx, vsy)
    gl.Color(0.3, 0.7, 1.0, 1.0)
    gl.Rect(0, vsy - 44, vsx, vsy - 42)

    font:Begin()
    font:SetTextColor({ 1, 1, 1, 0.95 })
    font:Print(string.format("M %.0f/%.0f   E %.0f/%.0f   t %.0f s   selected %d",
        metal or 0, mStore or 0, energy or 0, eStore or 0, secs, selected),
        16, vsy - 27, 14, "v")
    font:End()
end
```

Точные сигнатуры: `gl.Rect(x1,y1,x2,y2)` ([`LuaOpenGL.cpp#L2988`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L2988)), `gl.LoadFont` ([`LuaFonts.cpp#L195`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L195)), `LuaFont:Print/SetTextColor` ([`LuaFonts.cpp#L278`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L278), [`LuaFonts.cpp#L572`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L572)). Загружайте шрифт один раз в `Initialize`, не в `DrawScreen`.

## HUD на RmlUi

См. подробный пример в [examples/rml-hud/](examples/rml-hud/README.md): `widget.lua` создаёт контекст, модель (`metal`, `energy`, `time`, `selected`, `expanded`), загружает `hud.rml`, а в `Update(dt)` обновляет поля модели только при изменении. RmlUi автоматически рендерит документ после LuaUI `DrawScreen` ([`Game.cpp#L1588`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1588)); RmlUi перехватывает мышь над интерактивными элементами раньше LuaUI ([`MouseHandler.cpp#L343`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/MouseHandler.cpp#L343)).

## Панели и компоновка

- **Верхняя панель ресурсов**: `Spring.GetTeamResources` + `DrawScreen` (пример выше) или RmlUi data model.
- **Панель выбранных юнитов**: `Spring.GetSelectedUnits()`, `GetSelectedUnitsSorted()` (группировка по `unitDefID`), `GetSelectedUnitsCounts()`; отрисовка портретов/моделей через `gl.UnitShape` или `gl.Texture` + `gl.TexRect`; см. [unit-selection.md](unit-selection.md) и [../widgets/drawing.md](../widgets/drawing.md).
- **Панель команд**: встроенная `layout.lua` (`LayoutButtons`/`CommandsChanged`) либо собственная отрисовка по `Spring.GetActiveCmdDescs()`; подробно — [command-panel.md](command-panel.md).
- **Мини-карта**: встроенная или slave-режим + `gl.DrawMiniMap`; подробно — [minimap.md](minimap.md).
- **Скрытие стандартного HUD**: `/hideinterface` (F5) скрывает встроенный HUD и не вызывает LuaUI `DrawScreen` ([`Game.cpp#L1618`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1618)); `Spring.SetDrawSelectionInfo(false)` отключает встроенную плашку «Selected Units» ([`LuaUnsyncedCtrl.cpp#L2952`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2952)), `Spring.SetDrawSky/Ground/Water` управляют отрисовкой мира ([`LuaUnsyncedCtrl.cpp#L4516`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4516)).

## Производительность

- Кэшируйте шрифты, display lists, текстуры; не вызывайте `gl.LoadFont`/`gl.CreateList` в `DrawScreen`.
- Не запрашивайте `GetSelectedUnits()`/`GetTeamResources()` чаще одного раза за кадр; в RmlUi обновляйте только изменившиеся поля.
- Проверяйте `Spring.IsGUIHidden()` и `Spring.GetConfigInt("MiniMapRenderToTexture")`-зависимые настройки (см. [minimap.md](minimap.md)).

## Ссылки

- [../widgets/drawing.md](../widgets/drawing.md) · [../widgets/events-and-input.md](../widgets/events-and-input.md)
- [rmlui.md](rmlui.md) · [minimap.md](minimap.md) · [command-panel.md](command-panel.md) · [unit-selection.md](unit-selection.md)
- [examples/gl-hud/README.md](examples/gl-hud/README.md) · [examples/rml-hud/README.md](examples/rml-hud/README.md)
